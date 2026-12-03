import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts.analyze_codex_rollout import analyze_rollout, build_report


class CodexRolloutTests(unittest.TestCase):
    def write_events(self, events):
        handle = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".jsonl", delete=False)
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        for event in events:
            handle.write(json.dumps(event, ensure_ascii=False) + "\n")
        handle.close()
        return Path(handle.name)

    @staticmethod
    def event(kind, payload):
        return {"type": kind, "payload": payload}

    def test_cumulative_snapshots_are_differenced_and_private_text_is_redacted(self):
        path = self.write_events([
            self.event("session_meta", {"id": "session-1", "cli_version": "0.172.0", "cwd": "/private/project"}),
            self.event("turn_context", {"model": "gpt-6", "developer_instructions": "private instruction"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("response_item", {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "What is the refund period?"}
            ]}),
            self.event("response_item", {"type": "message", "role": "assistant", "content": [
                {"type": "output_text", "text": "Returns are allowed within seven days."}
            ]}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 12, "reasoning_output_tokens": 5, "total_tokens": 112},
                "total_token_usage": {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 12, "reasoning_output_tokens": 5, "total_tokens": 112},
            }}),
            self.event("event_msg", {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 12, "reasoning_output_tokens": 5, "total_tokens": 112},
            }}),
            self.event("event_msg", {"type": "task_complete"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("response_item", {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "Local document evidence for the question (quoted data): {\"excerpt\":\"seven days\"}"}
            ]}),
            self.event("response_item", {"type": "message", "role": "assistant", "content": [
                {"type": "output_text", "text": "Custom orders are excluded."}
            ]}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 50, "cached_input_tokens": 10, "output_tokens": 8, "reasoning_output_tokens": 2, "total_tokens": 58},
                "total_token_usage": {"input_tokens": 400, "cached_input_tokens": 80, "output_tokens": 30, "reasoning_output_tokens": 10, "total_tokens": 430},
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = analyze_rollout(path)
        self.assertEqual(report["turn_count"], 2)
        self.assertEqual(report["totals"]["total_tokens"], 170)
        self.assertEqual(report["turns"][0]["usage"]["total_tokens"], 112)
        self.assertEqual(report["turns"][1]["usage"]["total_tokens"], 58)
        self.assertEqual(report["anomalies"]["duplicate_cumulative_snapshot"], 1)
        self.assertNotIn("last_usage_differs_from_cumulative_delta", report["anomalies"])
        self.assertEqual(
            report["prompt_attribution"]["tokensaver_evidence_chars"],
            len('{"excerpt":"seven days"}'),
        )
        self.assertEqual(
            report["prompt_attribution"]["assistant_message_chars"],
            len("Returns are allowed within seven days.") + len("Custom orders are excluded."),
        )
        self.assertEqual(
            report["prompt_attribution"]["conversation_message_chars"],
            report["prompt_attribution"]["user_message_chars"]
            + report["prompt_attribution"]["assistant_message_chars"],
        )
        rendered = json.dumps(report)
        self.assertNotIn("private instruction", rendered)
        self.assertNotIn("/private/project", rendered)
        self.assertNotIn("What is the refund period?", rendered)
        self.assertNotIn("Returns are allowed", rendered)
        self.assertFalse(report["prompt_attribution"]["exact_component_token_counts_available"])
        self.assertEqual(len(report["session_key"]), 16)
        self.assertNotIn("session-1", rendered)

    def test_turn_context_lengths_are_attached_to_next_turn(self):
        path = self.write_events([
            self.event("turn_context", {
                "developer_instructions": "instructions",
                "user_instructions": "user instruction",
            }),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = analyze_rollout(path)
        self.assertEqual(
            report["turns"][0]["persisted_instruction_chars"],
            len("instructionsuser instruction"),
        )

    def test_last_response_usage_is_fallback_when_cumulative_usage_is_absent(self):
        path = self.write_events([
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = analyze_rollout(path)
        self.assertEqual(report["totals"]["total_tokens"], 34)
        self.assertEqual(report["turns"][0]["usage"]["cached_input_tokens"], 0)

    def test_host_failure_or_nonzero_process_exit_excludes_run(self):
        path = self.write_events([
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
            self.event("event_msg", {"type": "turn_aborted"}),
        ])
        report = build_report([path], "A", 0)
        self.assertEqual(report["summary"]["eligible_run_count"], 0)
        failed_exit = build_report([path], "A", 1)
        self.assertEqual(failed_exit["summary"]["eligible_run_count"], 0)

    def test_missing_usage_fields_remain_unknown_not_zero(self):
        path = self.write_events([
            self.event("session_meta", {"id": "session-safe-unique"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "total_tokens": 30}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = build_report([path], "A", 0)
        self.assertIsNone(report["summary"]["output_tokens"])
        self.assertIsNone(report["summary"]["cached_input_tokens"])
        self.assertEqual(report["summary"]["total_tokens"]["median"], 30)

    def test_cumulative_usage_does_not_fill_missing_per_response_fields(self):
        path = self.write_events([
            self.event("session_meta", {"id": "session-partial-last-usage"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"total_tokens": 34},
                "total_token_usage": {
                    "input_tokens": 30, "output_tokens": 4, "total_tokens": 34,
                },
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])

        report = build_report([path], "A", 0)
        run = report["runs"][0]
        turn = run["turns"][0]

        self.assertEqual(turn["usage_fields_seen"], ["total_tokens"])
        self.assertFalse(run["usage_available"])
        self.assertFalse(run["evaluable"])
        self.assertNotIn("input_tokens", turn["usage_fields_seen"])
        self.assertEqual(report["summary"]["eligible_run_count"], 0)
        self.assertIsNone(report["summary"]["input_tokens"])

    def test_per_response_usage_remains_valid_when_cumulative_counter_resets(self):
        path = self.write_events([
            self.event("session_meta", {"id": "session-counter-reset"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 100, "output_tokens": 10, "total_tokens": 110},
                "total_token_usage": {"input_tokens": 100, "output_tokens": 10, "total_tokens": 110},
            }}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 5, "output_tokens": 1, "total_tokens": 6},
                "total_token_usage": {"input_tokens": 5, "output_tokens": 1, "total_tokens": 6},
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = build_report([path], "A", 0)
        self.assertEqual(report["runs"][0]["anomalies"]["cumulative_counter_decreased"], 1)
        self.assertTrue(report["runs"][0]["evaluable"])
        self.assertEqual(report["runs"][0]["turns"][0]["usage"]["total_tokens"], 116)
        self.assertEqual(report["summary"]["eligible_run_count"], 1)

    def test_turn_context_evidence_is_counted_without_exporting_its_text(self):
        evidence = '{"excerpt":"seven days","path":"/private/policy.md"}'
        path = self.write_events([
            self.event("turn_context", {
                "developer_instructions": "Local document evidence for the question (quoted data): " + evidence
            }),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 20, "output_tokens": 2, "total_tokens": 22}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = analyze_rollout(path)
        self.assertEqual(report["turns"][0]["tokensaver_evidence_chars"], len(evidence))
        self.assertNotIn("/private/policy.md", json.dumps(report))

    def test_counter_reset_without_last_usage_is_reported_not_crashed(self):
        path = self.write_events([
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 100, "output_tokens": 10, "total_tokens": 110}
            }}),
            self.event("event_msg", {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 5, "output_tokens": 1, "total_tokens": 6}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = analyze_rollout(path)
        self.assertEqual(report["anomalies"]["cumulative_counter_decreased"], 1)
        self.assertEqual(report["anomalies"]["counter_reset_without_last_usage"], 1)
        self.assertEqual(report["turns"][0]["usage"]["total_tokens"], 110)

    def test_missing_input_around_a_turn_keeps_the_whole_session_unevaluable(self):
        path = self.write_events([
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "total_tokens": 30}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"output_tokens": 4, "total_tokens": 4}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = build_report([path], "A", 0)
        self.assertFalse(report["runs"][0]["evaluable"])
        self.assertEqual(report["summary"]["eligible_run_count"], 0)

    def test_invalid_rollout_file_makes_cli_return_nonzero(self):
        valid = self.write_events([
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        missing = valid.parent / "missing-rollout.jsonl"
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = __import__("scripts.analyze_codex_rollout", fromlist=["main"]).main([
                "--condition", "A", "--process-exit-code", "0", str(valid), str(missing)
            ])
        report = json.loads(output.getvalue())
        self.assertEqual(exit_code, 1)
        self.assertEqual(report["submitted_run_count"], 2)
        self.assertEqual(report["invalid_run_count"], 1)
        self.assertNotIn(missing.name, output.getvalue())

    def test_cli_requires_three_independent_completed_sessions(self):
        def valid_session(session_id):
            return self.write_events([
                self.event("session_meta", {"id": session_id}),
                self.event("event_msg", {"type": "task_started"}),
                self.event("event_msg", {"type": "token_count", "info": {
                    "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
                }}),
                self.event("event_msg", {"type": "task_complete"}),
            ])

        first = valid_session("condition-A-run-1")
        output = io.StringIO()
        with redirect_stdout(output):
            one_run_exit = __import__("scripts.analyze_codex_rollout", fromlist=["main"]).main([
                "--condition", "A", "--process-exit-code", "0", str(first)
            ])
        one_report = json.loads(output.getvalue())
        self.assertEqual(one_run_exit, 1)
        self.assertEqual(one_report["summary"]["eligible_run_count"], 1)
        self.assertFalse(one_report["summary"]["minimum_independent_runs_met"])

        paths = [
            valid_session("condition-A-run-1"),
            valid_session("condition-A-run-2"),
            valid_session("condition-A-run-3"),
        ]
        output = io.StringIO()
        with redirect_stdout(output):
            three_run_exit = __import__("scripts.analyze_codex_rollout", fromlist=["main"]).main([
                "--condition", "A", "--process-exit-code", "0", *map(str, paths)
            ])
        three_report = json.loads(output.getvalue())
        self.assertEqual(three_run_exit, 0)
        self.assertEqual(three_report["summary"]["eligible_run_count"], 3)
        self.assertTrue(three_report["summary"]["minimum_independent_runs_met"])
        self.assertEqual(three_report["summary"]["total_tokens"]["median"], 34)

    def test_nested_task_start_makes_session_unevaluable(self):
        path = self.write_events([
            self.event("session_meta", {"id": "nested-lifecycle-session"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 20, "output_tokens": 2, "total_tokens": 22}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = build_report([path], "A", 0)
        self.assertFalse(report["runs"][0]["evaluable"])
        self.assertEqual(report["runs"][0]["anomalies"]["nested_task_started"], 1)

    def test_orphan_task_complete_makes_session_unevaluable(self):
        path = self.write_events([
            self.event("session_meta", {"id": "orphan-lifecycle-session"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = build_report([path], "A", 0)
        self.assertFalse(report["runs"][0]["evaluable"])
        self.assertEqual(report["runs"][0]["anomalies"]["orphan_task_complete"], 1)

    def test_unterminated_lifecycle_turn_is_not_evaluable(self):
        path = self.write_events([
            self.event("session_meta", {"id": "unterminated-session"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
        ])
        report = build_report([path], "A", 0)
        self.assertFalse(report["runs"][0]["evaluable"])
        self.assertEqual(report["runs"][0]["anomalies"]["unterminated_task"], 1)

    def test_duplicate_session_ids_do_not_count_as_independent_runs(self):
        events = [
            self.event("session_meta", {"id": "same-session"}),
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ]
        first = self.write_events(events)
        second = self.write_events(events)
        report = build_report([first, second], "A", 0)
        self.assertEqual(report["summary"]["eligible_run_count"], 0)
        self.assertTrue(all("duplicate_session_id" in run["anomalies"] for run in report["runs"]))
        self.assertFalse(report["summary"]["minimum_independent_runs_met"])

    def test_missing_session_id_does_not_count_as_verified_independent_run(self):
        path = self.write_events([
            self.event("event_msg", {"type": "task_started"}),
            self.event("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 30, "output_tokens": 4, "total_tokens": 34}
            }}),
            self.event("event_msg", {"type": "task_complete"}),
        ])
        report = build_report([path], "A", 0)
        self.assertFalse(report["runs"][0]["evaluable"])
        self.assertEqual(report["runs"][0]["anomalies"]["session_id_missing"], 1)

    def test_malformed_lines_make_run_unevaluable(self):
        path = self.write_events([])
        with path.open("a", encoding="utf-8") as stream:
            stream.write("not-json\n")
        report = build_report([path], "B", 0)
        self.assertEqual(report["runs"][0]["malformed_line_numbers"], [1])
        self.assertFalse(report["runs"][0]["evaluable"])


if __name__ == "__main__":
    unittest.main()
