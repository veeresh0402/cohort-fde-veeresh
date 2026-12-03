import json

import pytest

from src.evaluation.evaluator import FilterEvaluator


class KeywordAgent:
    def _judge_relevance(self, article):
        relevant = "AI" in article["title"]
        return {
            "relevant": relevant,
            "relevance_score": 9 if relevant else 1,
            "reasoning": "keyword",
        }


@pytest.mark.asyncio
async def test_evaluator_and_report(tmp_path):
    dataset = tmp_path / "golden.json"
    dataset.write_text(
        json.dumps(
            {
                "test_cases": [
                    {
                        "id": 1,
                        "title": "AI news",
                        "summary": "x",
                        "expected_relevant": True,
                    },
                    {
                        "id": 2,
                        "title": "Cooking",
                        "summary": "y",
                        "expected_relevant": False,
                    },
                ]
            }
        )
    )
    evaluator = FilterEvaluator(dataset, agent=KeywordAgent())
    result = await evaluator.evaluate()
    assert result["metrics"]["accuracy"] == 1
    assert result["metrics"]["f1_score"] == 1
    report = await evaluator.save_report(result, tmp_path / "report.md")
    assert "Accuracy:** 100.0%" in report.read_text()


def test_metrics_handle_empty_and_false_positives():
    assert FilterEvaluator._calculate_metrics([])["accuracy"] == 0
    metrics = FilterEvaluator._calculate_metrics(
        [
            {"expected": False, "predicted": True, "correct": False},
            {"expected": True, "predicted": False, "correct": False},
        ]
    )
    assert metrics["precision"] == 0
    assert metrics["recall"] == 0
