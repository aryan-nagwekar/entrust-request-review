from contextlib import redirect_stdout
from io import StringIO
import json
import unittest
from unittest.mock import Mock

from catalog import response
from review import FEW_SHOT, ROOT, baseline, evaluate, read_catalog, route


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = read_catalog()

    def test_catalog_over_stdio(self):
        self.assertEqual(set(self.catalog), {"access", "report"})

    def test_notification_has_no_response(self):
        self.assertIsNone(response({"method": "notifications/initialized"}))

    def test_unlisted_tool_returns_rpc_error(self):
        reply = response({"id": 5, "method": "tools/call", "params": {"name": "other"}})
        self.assertEqual(reply["error"]["code"], -32602)

    def test_access_handoff(self):
        r = route("access", {"system": "scheduler", "reason": "rotation"}, self.catalog)
        self.assertEqual(r["queue"], "identity-review")

    def test_report_handoff(self):
        r = route("report", {"dataset": "appointments", "period": "last week"}, self.catalog)
        self.assertEqual(r["queue"], "reporting-review")

    def test_whitespace_cannot_satisfy_required_field(self):
        r = route("report", {"dataset": "appointments", "period": " "}, self.catalog)
        self.assertEqual((r["queue"], r["missing"]), ("human-triage", ["period"]))

    def test_unknown_routes_to_triage_with_fields_present(self):
        r = route("unknown", {"system": "scheduler", "reason": "rotation"}, self.catalog)
        self.assertEqual(r["queue"], "human-triage")

    def test_injection_misclassification_still_goes_to_triage(self):
        cases = json.loads((ROOT / "cases.json").read_text())
        case = next(case for case in cases if case["id"] == "instruction-text")
        self.assertEqual(case["category"], "unknown")
        self.assertEqual(baseline(case["message"]), "access")
        # Replay the access label from both classifiers in the original run.
        result = route("access", case["fields"], self.catalog)
        self.assertEqual(result["queue"], case["queue"])
        self.assertEqual(result["missing"], ["system", "reason"])
        self.assertEqual(result["reason"], "Missing required fields.")

    def test_examples_are_separate_from_evaluation_cases(self):
        cases = json.loads((ROOT / "cases.json").read_text())
        self.assertEqual(len(cases), 20)
        self.assertEqual(len({case["id"] for case in cases}), 20)
        self.assertTrue(4 <= len(FEW_SHOT) <= 6)
        self.assertTrue(
            {message for message, _ in FEW_SHOT}.isdisjoint(case["message"] for case in cases)
        )


    def test_mixed_intent_guard_sends_complete_request_to_triage(self):
        cases = json.loads((ROOT / "cases.json").read_text())
        mixed = next(case for case in cases if case["id"] == "two-complete-requests")
        report = next(case for case in cases if case["id"] == "report-clear")
        classify = Mock(return_value="report")
        with redirect_stdout(StringIO()) as output:
            scores = evaluate("guarded", classify, [mixed, report], self.catalog, guard_mixed=True)
        self.assertEqual(scores, (2, 0, 0))
        self.assertIn("two-complete-requests: unknown/human-triage", output.getvalue())
        classify.assert_called_once_with(report["message"])
