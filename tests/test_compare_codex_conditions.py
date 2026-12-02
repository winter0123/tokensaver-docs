import copy
import json
import tempfile
import unittest
from pathlib import Path

from scripts.compare_codex_conditions import build_comparison, load_report, main


def usage(value):
    return {
        "count": 3,
        "median": value,
        "min": value - 2,
        "max": value + 2,
        "values": [value - 2, value, value + 2],
    }


def make_report(condition, total, *, cli_version="0.172.0", model="gpt-6"):
    runs = []
    for index in range(3):
        runs.append({
            "session_key": f"{condition}-{index}",
            "evaluable": True,
            "independent_session_verified": True,
            "process_exit_code": 0,
            "models": [model],
            "cli_version": cli_version,
            "usage_fields_seen": ["total_tokens", "input_tokens"],
            "totals": {"total_tokens": total, "input_tokens": total // 2},
            "turns": [{
                "usage_events": 1,
                "usage_fields_seen": ["total_tokens", "input_tokens"],
                "usage": {"total_tokens": total // 10, "input_tokens": total // 20},
            } for _ in range(10)],
        })
    per_turn = []
    for turn in range(1, 11):
        per_turn.append({
            "turn": turn,
            "run_count": 3,
            "usage": {
                "total_tokens": usage(total // 10),
                "input_tokens": usage(total // 20),
                "output_tokens": usage(total // 40),
                "reasoning_output_tokens": usage(total // 80),
                "cached_input_tokens": usage(total // 100),
            },
        })
    return {
        "schema_version": 1,
        "condition": condition,
        "run_count": 3,
        "submitted_run_count": 3,
        "invalid_run_count": 0,
        "errors": [],
        "runs": runs,
        "summary": {
            "eligible_run_count": 3,
            "minimum_independent_runs_met": True,
            "total_tokens": usage(total),
            "input_tokens": usage(total // 2),
            "output_tokens": usage(total // 4),
            "reasoning_output_tokens": usage(total // 8),
            "cached_input_tokens": usage(total // 10),
            "per_turn": per_turn,
        },
    }


class CodexConditionComparisonTests(unittest.TestCase):
    def test_compares_condition_medians_and_per_turn_deltas(self):
        reports = {
            "A": make_report("A", 1000),
            "B": make_report("B", 1100),
            "C": make_report("C", 1300),
            "D": make_report("D", 1400),
        }
        result = build_comparison(reports)
        self.assertEqual(result["sessions_per_condition"], {"A": 3, "B": 3, "C": 3, "D": 3})
        self.assertEqual(result["contrasts"]["B_minus_A"]["total_tokens"], 100)
        self.assertEqual(result["contrasts"]["C_minus_B"]["total_tokens"], 200)
        self.assertEqual(result["contrasts"]["C_minus_D"]["total_tokens"], -100)
        self.assertEqual(result["per_turn"][0]["deltas"]["C_minus_D"]["total_tokens"], -10)
        self.assertEqual(len(result["per_turn"]), 10)

    def test_rejects_reports_with_fewer_than_three_independent_runs(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["C"]["runs"].pop()
        reports["C"]["run_count"] = 2
        reports["C"]["submitted_run_count"] = 2
        reports["C"]["summary"]["eligible_run_count"] = 2
        reports["C"]["summary"]["minimum_independent_runs_met"] = False
        with self.assertRaisesRegex(ValueError, "three eligible sessions"):
            build_comparison(reports)

    def test_rejects_duplicate_session_ids(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["B"]["runs"][1]["session_key"] = reports["B"]["runs"][0]["session_key"]
        with self.assertRaisesRegex(ValueError, "duplicate sessions"):
            build_comparison(reports)

    def test_rejects_a_session_that_switched_models_mid_run(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["C"]["runs"][1]["models"] = ["gpt-6", "gpt-6-mini"]
        with self.assertRaisesRegex(ValueError, "exactly one model"):
            build_comparison(reports)

    def test_rejects_mismatched_model_or_cli_version(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["D"] = make_report("D", 1000, model="gpt-6-mini")
        with self.assertRaisesRegex(ValueError, "different models"):
            build_comparison(reports)
        reports["D"] = make_report("D", 1000, cli_version="0.173.0")
        with self.assertRaisesRegex(ValueError, "different Codex CLI versions"):
            build_comparison(reports)

    def test_rejects_the_same_session_reused_across_conditions(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["B"]["runs"][0]["session_key"] = reports["A"]["runs"][0]["session_key"]
        with self.assertRaisesRegex(ValueError, "disjoint independent sessions"):
            build_comparison(reports)

    def test_rejects_a_turn_without_three_total_token_measurements(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["C"]["summary"]["per_turn"][4]["usage"]["total_tokens"]["count"] = 2
        with self.assertRaisesRegex(ValueError, "turn 5 total_tokens usage"):
            build_comparison(reports)

    def test_rejects_sessions_missing_required_input_usage(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["D"]["runs"][0]["usage_fields_seen"] = ["total_tokens"]
        with self.assertRaisesRegex(ValueError, "required token counters"):
            build_comparison(reports)

    def test_rejects_a_turn_missing_input_token_measurements(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["C"]["summary"]["per_turn"][4]["usage"]["input_tokens"]["count"] = 2
        with self.assertRaisesRegex(ValueError, "turn 5 input_tokens usage"):
            build_comparison(reports)

    def test_rejects_a_session_turn_missing_input_token_counter(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["B"]["runs"][1]["turns"][3]["usage_fields_seen"] = ["total_tokens"]
        with self.assertRaisesRegex(ValueError, "turn 4 lacks required token counters"):
            build_comparison(reports)

    def test_rejects_summary_input_usage_with_incomplete_session_count(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["A"]["summary"]["input_tokens"]["count"] = 2
        with self.assertRaisesRegex(ValueError, "input_tokens summary must cover every session"):
            build_comparison(reports)

    def test_rejects_inconsistent_summary_session_count(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["D"]["summary"]["eligible_run_count"] = 2
        with self.assertRaisesRegex(ValueError, "report session counts are inconsistent"):
            build_comparison(reports)

    def test_rejects_session_totals_that_do_not_match_turn_usage(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["B"]["runs"][0]["turns"][0]["usage"]["input_tokens"] = 99
        with self.assertRaisesRegex(ValueError, "does not equal its per-turn total"):
            build_comparison(reports)

    def test_rejects_aggregate_median_inconsistent_with_session_totals(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["D"]["summary"]["total_tokens"]["median"] = 999
        with self.assertRaisesRegex(ValueError, "summary must match every session"):
            build_comparison(reports)

    def test_rejects_per_turn_median_inconsistent_with_session_usage(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["A"]["summary"]["per_turn"][0]["usage"]["input_tokens"]["median"] = 999
        with self.assertRaisesRegex(ValueError, "summary must match every session"):
            build_comparison(reports)

    def test_rejects_non_object_session_records_cleanly(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["B"]["runs"][0] = "not-a-session-object"
        with self.assertRaisesRegex(ValueError, "session record is malformed"):
            build_comparison(reports)

    def test_rejects_non_string_usage_field_entries_cleanly(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["C"]["runs"][0]["usage_fields_seen"] = [["total_tokens"], "input_tokens"]
        with self.assertRaisesRegex(ValueError, "required token counters"):
            build_comparison(reports)

    def test_rejects_boolean_usage_event_counts(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["D"]["runs"][0]["turns"][0]["usage_events"] = True
        with self.assertRaisesRegex(ValueError, "no valid usage data"):
            build_comparison(reports)

    def test_rejects_boolean_required_token_medians(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["B"]["summary"]["input_tokens"]["median"] = True
        with self.assertRaisesRegex(ValueError, "finite non-negative median"):
            build_comparison(reports)

    def test_rejects_non_finite_per_turn_token_medians(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["D"]["summary"]["per_turn"][2]["usage"]["total_tokens"]["median"] = float("nan")
        with self.assertRaisesRegex(ValueError, "finite non-negative median"):
            build_comparison(reports)

    def test_load_report_rejects_non_standard_json_numbers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "condition-A.json"
            path.write_text('{"median": NaN}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "cannot read report JSON"):
                load_report(path, "A", 10)

    def test_optional_metric_medians_are_hidden_when_sample_count_is_incomplete(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["B"]["summary"]["output_tokens"]["count"] = 2
        reports["B"]["summary"]["per_turn"][0]["usage"]["reasoning_output_tokens"]["count"] = 1

        result = build_comparison(reports)

        self.assertIsNone(result["condition_medians"]["B"]["output_tokens"])
        self.assertEqual(
            result["condition_medians"]["B"]["metric_sample_counts"]["output_tokens"], 2,
        )
        self.assertIsNone(
            result["per_turn"][0]["conditions"]["B"]["reasoning_output_tokens"],
        )
        self.assertEqual(
            result["per_turn"][0]["usage_sample_counts"]["B"]["reasoning_output_tokens"], 1,
        )
        self.assertIsNone(result["contrasts"]["B_minus_A"]["output_tokens"])

    def test_rejects_a_session_with_the_wrong_turn_count(self):
        reports = {c: make_report(c, 1000) for c in "ABCD"}
        reports["A"]["runs"][0]["turns"].pop()
        with self.assertRaisesRegex(ValueError, "must contain 10 turns"):
            build_comparison(reports)

    def test_load_report_checks_the_requested_condition(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "condition-A.json"
            path.write_text(json.dumps(make_report("B", 1000)), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not match"):
                load_report(path, "A", 10)


if __name__ == "__main__":
    unittest.main()
