"""Golden-dataset evaluation for the news-filtering agent."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.agents.news_filter_agent import NewsFilterAgent


class FilterEvaluator:
    def __init__(
        self,
        golden_dataset_path: str | Path,
        agent: NewsFilterAgent | None = None,
        relevance_threshold: int = 6,
    ) -> None:
        self.golden_dataset_path = Path(golden_dataset_path)
        self.agent = agent or NewsFilterAgent()
        self.relevance_threshold = relevance_threshold

    async def evaluate(self) -> dict[str, Any]:
        dataset = json.loads(self.golden_dataset_path.read_text(encoding="utf-8"))
        results: list[dict[str, Any]] = []
        for test_case in dataset["test_cases"]:
            judgment = self.agent._judge_relevance(
                {"title": test_case["title"], "summary": test_case["summary"]}
            )
            predicted = bool(
                judgment["relevant"]
                and judgment["relevance_score"] >= self.relevance_threshold
            )
            expected = bool(test_case["expected_relevant"])
            results.append(
                {
                    "test_case_id": test_case["id"],
                    "title": test_case["title"],
                    "expected": expected,
                    "predicted": predicted,
                    "correct": predicted == expected,
                    "score": judgment["relevance_score"],
                    "reasoning": judgment["reasoning"],
                }
            )
        return {
            "results": results,
            "metrics": self._calculate_metrics(results),
            "test_cases": len(results),
        }

    @staticmethod
    def _calculate_metrics(results: list[dict[str, Any]]) -> dict[str, Any]:
        total = len(results)
        correct = sum(result["correct"] for result in results)
        true_positives = sum(r["expected"] and r["predicted"] for r in results)
        false_positives = sum(not r["expected"] and r["predicted"] for r in results)
        false_negatives = sum(r["expected"] and not r["predicted"] for r in results)
        precision = (
            true_positives / (true_positives + false_positives)
            if true_positives + false_positives
            else 0.0
        )
        recall = (
            true_positives / (true_positives + false_negatives)
            if true_positives + false_negatives
            else 0.0
        )
        f1 = (
            2 * precision * recall / (precision + recall) if precision + recall else 0.0
        )
        return {
            "accuracy": correct / total if total else 0.0,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "correct": correct,
            "total": total,
        }

    async def save_report(
        self, evaluation: dict[str, Any], output_path: str | Path
    ) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        metrics = evaluation["metrics"]
        lines = [
            "# News Filter Agent - Evaluation Report",
            "",
            "## Overall Metrics",
            "",
            f"- **Accuracy:** {metrics['accuracy']:.1%}",
            f"- **Precision:** {metrics['precision']:.1%}",
            f"- **Recall:** {metrics['recall']:.1%}",
            f"- **F1 Score:** {metrics['f1_score']:.3f}",
            f"- **Test Cases:** {metrics['correct']}/{metrics['total']} correct",
            "",
            "## Test Results",
            "",
        ]
        for result in evaluation["results"]:
            lines.extend(
                [
                    f"### [{result['test_case_id']}] {'PASS' if result['correct'] else 'FAIL'}",
                    "",
                    f"**Title:** {result['title']}",
                    "",
                    f"- Expected: {'Relevant' if result['expected'] else 'Not Relevant'}",
                    f"- Predicted: {'Relevant' if result['predicted'] else 'Not Relevant'} (score: {result['score']})",
                    f"- Reasoning: {result['reasoning']}",
                    "",
                ]
            )
        path.write_text("\n".join(lines), encoding="utf-8")
        return path


async def run_evaluation() -> dict[str, Any]:
    evaluator = FilterEvaluator("data/evaluation/golden_dataset.json")
    evaluation = await evaluator.evaluate()
    await evaluator.save_report(evaluation, "data/evaluation/evaluation_report.md")
    return evaluation


if __name__ == "__main__":
    import asyncio

    print(asyncio.run(run_evaluation())["metrics"])
