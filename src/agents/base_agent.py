"""Base class and lifecycle for LLM-backed agents."""

from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any

from dotenv import load_dotenv
from litellm import completion

load_dotenv()


class BaseAgent(ABC):
    """Template Method implementation: load, process, then save."""

    def __init__(
        self,
        model: str | None = None,
        tools: list[dict[str, Any]] | None = None,
    ) -> None:
        self.model = model or os.getenv("LITELLM_MODEL")
        if not self.model:
            raise ValueError("Set LITELLM_MODEL or pass model= to the agent")
        self.tools = tools or []
        self.tool_functions: dict[str, Callable[..., Any]] = {}

    async def execute(self, input_path: str, output_path: str) -> dict[str, Any]:
        context = await self._load_context(input_path)
        result = await self._process(context)
        await self._save_result(result, output_path)
        return {
            "input_path": input_path,
            "output_path": output_path,
            "success": True,
            "result": result,
        }

    @abstractmethod
    async def _load_context(self, input_path: str) -> dict[str, Any]:
        """Load the input context."""

    @abstractmethod
    async def _process(self, context: dict[str, Any]) -> dict[str, Any]:
        """Transform the context."""

    @abstractmethod
    async def _save_result(self, result: dict[str, Any], output_path: str) -> None:
        """Persist an agent result."""

    def register_tool_function(self, name: str, function: Callable[..., Any]) -> None:
        self.tool_functions[name] = function

    def _call_llm(self, prompt: str, system: str | None = None) -> str:
        messages: list[dict[str, Any]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        response = completion(model=self.model, messages=messages)
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("LLM returned an empty response")
        return content

    def _call_llm_with_tools(self, prompt: str, system: str | None = None) -> str:
        messages: list[Any] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        for _ in range(10):
            response = completion(
                model=self.model,
                messages=messages,
                tools=self.tools or None,
            )
            message = response.choices[0].message
            tool_calls = getattr(message, "tool_calls", None)
            if not tool_calls:
                if not message.content:
                    raise RuntimeError("LLM returned no content")
                return message.content
            messages.append(
                message.model_dump() if hasattr(message, "model_dump") else message
            )
            for call in tool_calls:
                name = call.function.name
                if name not in self.tool_functions:
                    raise ValueError(f"Tool {name!r} is not registered")
                arguments = json.loads(call.function.arguments or "{}")
                result = self.tool_functions[name](**arguments)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "name": name,
                        "content": json.dumps(result),
                    }
                )
        raise RuntimeError("Tool-call loop exceeded 10 rounds")
