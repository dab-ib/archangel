import unittest

from archangel.git_utils import split_diff_into_review_units
from archangel.review_processing import aggregate_review_findings, coerce_review_items


SAMPLE_DIFF = "\n".join([
    "diff --git a/app.py b/app.py",
    "index 1111111..2222222 100644",
    "--- a/app.py",
    "+++ b/app.py",
    "@@ -1,3 +1,4 @@",
    " import os",
    "+import sys",
    ' print("hello")',
    "@@ -10,2 +11,3 @@",
    " def run():",
    "-    pass",
    "+    value = 1",
    "+    return value",
    "diff --git a/service.py b/service.py",
    "index 3333333..4444444 100644",
    "--- a/service.py",
    "+++ b/service.py",
    "@@ -5,1 +5,2 @@",
    "-return None",
    "+result = compute()",
    "+return result",
])


class SplitDiffIntoReviewUnitsTests(unittest.TestCase):
    def test_splits_each_hunk_into_a_review_unit(self):
        units = split_diff_into_review_units(SAMPLE_DIFF)

        self.assertEqual(3, len(units))
        self.assertEqual("app.py", units[0]["file"])
        self.assertEqual("app.py#2", units[1]["display_name"])
        self.assertEqual("service.py", units[2]["file"])
        self.assertIn("@@ -10,2 +11,3 @@", units[1]["diff"])

    def test_respects_file_and_hunk_limits(self):
        units = split_diff_into_review_units(SAMPLE_DIFF, max_files=1, max_hunks=1)

        self.assertEqual(1, len(units))
        self.assertEqual("app.py", units[0]["file"])


class AggregateReviewFindingsTests(unittest.TestCase):
    def test_coerces_wrapped_issue_lists(self):
        wrapped = {"issues": [{"title": "A", "severity": "warning"}]}
        self.assertEqual(1, len(coerce_review_items(wrapped)))

    def test_dedupes_and_sorts_by_severity(self):
        review_results = [
            {
                "unit": {"file": "app.py"},
                "response": {
                    "issues": [
                        {
                            "category": "maintainability",
                            "severity": "warning",
                            "title": "Large method",
                            "file": "app.py",
                            "line": 12,
                            "explanation": "Method is doing too much.",
                            "suggested_improvement": "Split responsibilities.",
                        }
                    ]
                },
            },
            {
                "unit": {"file": "service.py"},
                "response": [
                    {
                        "category": "tests",
                        "severity": "risk",
                        "title": "Missing regression test",
                        "file": "service.py",
                        "line": 5,
                        "explanation": "Behavior changes without a test.",
                        "suggested_improvement": "Add a focused regression test.",
                    },
                    {
                        "category": "maintainability",
                        "severity": "warning",
                        "title": "Large method",
                        "file": "app.py",
                        "line": 12,
                        "explanation": "Method is doing too much.",
                        "suggested_improvement": "Split responsibilities.",
                    },
                ],
            },
        ]

        aggregated = aggregate_review_findings(review_results, top_n=10)

        self.assertEqual(2, len(aggregated["issues"]))
        self.assertEqual("risk", aggregated["issues"][0]["severity"])
        self.assertEqual("service.py", aggregated["file_summaries"][1]["file"])


if __name__ == "__main__":
    unittest.main()
