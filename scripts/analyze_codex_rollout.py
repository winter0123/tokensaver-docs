# SPDX-License-Identifier: MIT
"""Analyze Codex CLI rollout JSONL without exporting prompt text or local paths.

Per-response last_token_usage is preferred. Session-cumulative
total_token_usage is used to detect duplicate snapshots and as a fallback only
when per-response usage is absent. The report includes counts and character
lengths, never prompt/response text, working-directory paths, or tool arguments.
Aggregate token usage cannot be attributed exactly to individual prompt components.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

FIELDS = (
    "input_tokens", "cached_input_tokens", "cache_write_input_tokens",
    "output_tokens", "reasoning_output_tokens", "total_tokens",
)
EVIDENCE_MARKER = "Local document evidence for the question (quoted data):"
SKILL_MARKER = "# TokenSaver Docs — marketplace package"
INSTRUCTION_KEYS = {"developer_instructions", "user_instructions", "instructions"}


def text_values(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"text", *INSTRUCTION_KEYS} and isinstance(item, str):
                yield key, item
            else:
                yield from text_values(item)
    elif isinstance(value, list):
        for item in value:
            yield from text_values(item)


def usage_values(value):
    if not isinstance(value, dict) or not any(key in value for key in FIELDS):
        return None
    result = {}
    for key in FIELDS:
        number = value.get(key, 0)
        if isinstance(number, bool) or not isinstance(number, int) or number < 0:
            raise ValueError(f"Invalid token counter: {key}")
        result[key] = number
    return result


def new_turn(number, boundary):
    return {
        "turn": number,
        "boundary": boundary,
        "user_message_chars": 0,
        "assistant_message_chars": 0,
        "tokensaver_evidence_chars": 0,
        "tokensaver_skill_chars": 0,
        "persisted_instruction_chars": 0,
        "tool_calls": 0,
        "tokensaver_tool_calls": 0,
        "usage_events": 0,
        "usage_fields_seen": [],
        "usage": dict.fromkeys(FIELDS, 0),
    }


def add_usage(target, values):
    for key in FIELDS:
        target[key] += values[key]


def analyze_rollout(file_path):
    path = Path(file_path)
    if path.suffix == ".zst":
        raise ValueError("Compressed .zst files are unsupported; use uncompressed .jsonl.")
    metadata, models = {}, set()
    turns, malformed = [], []
    anomalies = Counter()
    previous_total = None
    active_turn = None
    lifecycle_seen = False
    pending_instruction_chars = pending_skill_chars = pending_evidence_chars = 0
    host_failures = event_count = 0

    def open_turn(boundary):
        nonlocal active_turn, pending_instruction_chars, pending_skill_chars, pending_evidence_chars
        turn = new_turn(len(turns) + 1, boundary)
        turn["persisted_instruction_chars"] = pending_instruction_chars
        turn["tokensaver_skill_chars"] = pending_skill_chars
        turn["tokensaver_evidence_chars"] = pending_evidence_chars
        pending_instruction_chars = pending_skill_chars = pending_evidence_chars = 0
        turns.append(turn)
        active_turn = turn
        return turn

    def current_turn():
        if active_turn is not None:
            return active_turn
        if turns:
            return turns[-1]
        return open_turn("unscoped")

    try:
        stream = path.open(encoding="utf-8")
    except OSError as exc:
        raise ValueError("Cannot read rollout file") from exc

    with stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                if not isinstance(event, dict):
                    raise ValueError
            except (json.JSONDecodeError, ValueError):
                malformed.append(line_number)
                continue
            event_count += 1
            outer = event.get("type")
            payload = event.get("payload")
            if not isinstance(payload, dict):
                payload = {}

            if outer == "session_meta":
                for key in ("id", "cli_version", "originator"):
                    if isinstance(payload.get(key), str):
                        metadata[key] = payload[key]
                continue

            if outer == "turn_context":
                model = payload.get("model")
                if isinstance(model, str) and model:
                    models.add(model)
                instruction_chars = skill_chars = evidence_chars = 0
                for key, text in text_values(payload):
                    if key in INSTRUCTION_KEYS:
                        instruction_chars += len(text)
                    if SKILL_MARKER in text:
                        skill_chars += len(text)
                    if EVIDENCE_MARKER in text:
                        evidence_chars += len(text.split(EVIDENCE_MARKER, 1)[1].lstrip())
                target = active_turn
                if target is None:
                    pending_instruction_chars += instruction_chars
                    pending_skill_chars += skill_chars
                    pending_evidence_chars += evidence_chars
                else:
                    target["persisted_instruction_chars"] += instruction_chars
                    target["tokensaver_skill_chars"] += skill_chars
                    target["tokensaver_evidence_chars"] += evidence_chars
                continue

            kind = payload.get("type") if outer in {"event_msg", "response_item"} else outer
            if kind == "task_started":
                lifecycle_seen = True
                if active_turn is not None:
                    anomalies["nested_task_started"] += 1
                    host_failures += 1
                open_turn("task_lifecycle")
                continue
            if kind in {"task_complete", "turn_aborted", "turn_failed"}:
                lifecycle_seen = True
                if active_turn is None and kind == "task_complete":
                    anomalies["orphan_task_complete"] += 1
                    host_failures += 1
                active_turn = None
                if kind != "task_complete":
                    anomalies[kind] += 1
                    host_failures += 1
                continue
            if kind == "message" and payload.get("role") in {"user", "assistant"}:
                role = payload.get("role")
                if role == "user" and not lifecycle_seen and (not turns or turns[-1]["usage_events"]):
                    open_turn("user_message")
                turn = current_turn()
                for _, text in text_values(payload.get("content", [])):
                    if role == "user":
                        turn["user_message_chars"] += len(text)
                        if EVIDENCE_MARKER in text:
                            turn["tokensaver_evidence_chars"] += len(text.split(EVIDENCE_MARKER, 1)[1].lstrip())
                        if SKILL_MARKER in text:
                            turn["tokensaver_skill_chars"] += len(text)
                    else:
                        turn["assistant_message_chars"] += len(text)
                continue
            if kind in {"function_call", "custom_tool_call", "mcp_tool_call", "command_execution", "web_search_call"}:
                turn = current_turn()
                turn["tool_calls"] += 1
                searchable = " ".join(str(payload.get(key, "")) for key in ("name", "tool_name", "server"))
                searchable += json.dumps(payload.get("arguments", payload.get("input", {})), ensure_ascii=False)
                if "tokensaver" in searchable.lower():
                    turn["tokensaver_tool_calls"] += 1
                continue
            if kind in {"error", "turn.failed"}:
                anomalies["host_error"] += 1
                host_failures += 1
                continue
            if kind != "token_count":
                continue

            info = payload.get("info")
            if not isinstance(info, dict):
                anomalies["token_count_without_info"] += 1
                continue
            last_raw = info.get("last_token_usage")
            total_raw = info.get("total_token_usage")
            last = usage_values(last_raw)
            total = usage_values(total_raw)
            # Field availability must match the counter source used below.
            # When per-response usage exists, cumulative snapshots cannot fill
            # fields missing from that response; those values remain unknown.
            reported_source = last_raw if last is not None else total_raw
            reported_fields = {
                key for key in FIELDS
                if isinstance(reported_source, dict) and key in reported_source
            }
            if last is None and total is None:
                anomalies["token_count_without_usage"] += 1
                continue

            if last is not None:
                if total is not None:
                    if previous_total is not None and total == previous_total:
                        anomalies["duplicate_cumulative_snapshot"] += 1
                        continue
                    if previous_total is not None and any(total[key] < previous_total[key] for key in FIELDS):
                        anomalies["cumulative_counter_decreased"] += 1
                    previous_total = total
                values = last
            elif total is not None:
                if previous_total is None:
                    values = total.copy()
                elif any(total[key] < previous_total[key] for key in FIELDS):
                    anomalies["cumulative_counter_decreased"] += 1
                    anomalies["counter_reset_without_last_usage"] += 1
                    previous_total = total
                    continue
                else:
                    values = {key: total[key] - previous_total[key] for key in FIELDS}
                    if not any(values.values()):
                        anomalies["duplicate_cumulative_snapshot"] += 1
                        continue
                previous_total = total
            else:
                anomalies["token_count_without_usage"] += 1
                continue

            turn = current_turn()
            if turn["usage_events"] == 0:
                turn["usage_fields_seen"] = sorted(reported_fields)
            else:
                turn["usage_fields_seen"] = sorted(set(turn["usage_fields_seen"]) & reported_fields)
            add_usage(turn["usage"], values)
            turn["usage_events"] += 1

    if lifecycle_seen and active_turn is not None:
        anomalies["unterminated_task"] += 1
        host_failures += 1

    totals = dict.fromkeys(FIELDS, 0)
    for turn in turns:
        add_usage(totals, turn["usage"])
    complete_fields = set.intersection(
        *(set(turn["usage_fields_seen"]) for turn in turns if turn["usage_events"])
    ) if turns and all(turn["usage_events"] for turn in turns) else set()
    return {
        "session_key": hashlib.sha256(metadata["id"].encode()).hexdigest()[:16] if metadata.get("id") else None,
        "cli_version": metadata.get("cli_version"),
        "originator": metadata.get("originator"),
        "models": sorted(models),
        "event_count": event_count,
        "turn_count": len(turns),
        "host_failure_events": host_failures,
        "usage_available": {"total_tokens", "input_tokens"} <= complete_fields,
        "usage_fields_seen": sorted(complete_fields),
        "totals": totals,
        "turns": turns,
        "anomalies": dict(sorted(anomalies.items())),
        "malformed_line_numbers": malformed,
        "prompt_attribution": {
            "exact_component_token_counts_available": False,
            "user_message_chars": sum(t["user_message_chars"] for t in turns),
            "assistant_message_chars": sum(t["assistant_message_chars"] for t in turns),
            "conversation_message_chars": sum(
                t["user_message_chars"] + t["assistant_message_chars"] for t in turns
            ),
            "tokensaver_evidence_chars": sum(t["tokensaver_evidence_chars"] for t in turns),
            "tokensaver_skill_chars": sum(t["tokensaver_skill_chars"] for t in turns),
            "persisted_instruction_chars": sum(t["persisted_instruction_chars"] for t in turns),
            "limitation": "Rollout usage is aggregate. Character counts cover only text persisted in this file; absent components are unknown, not zero.",
        },
    }


def stats(values):
    if not values:
        return None
    return {"count": len(values), "median": statistics.median(values), "min": min(values), "max": max(values), "values": values}


def build_report(files, condition, process_exit_code):
    runs, errors = [], []
    submitted_run_count = len(files)
    for index, file_path in enumerate(files, 1):
        try:
            item = analyze_rollout(file_path)
        except ValueError as exc:
            errors.append({"run_index": index, "error": str(exc)})
            continue
        item["run_label"] = f"run-{index}"
        item["process_exit_code"] = process_exit_code
        item["evaluable"] = bool(
            process_exit_code == 0 and item["usage_available"]
            and not item["malformed_line_numbers"] and item["host_failure_events"] == 0
            and item["anomalies"].get("counter_reset_without_last_usage", 0) == 0
        )
        runs.append(item)
    session_counts = Counter(run.get("session_key") for run in runs if run.get("session_key"))
    duplicate_sessions = {key for key, count in session_counts.items() if count > 1}
    for run in runs:
        if not run.get("session_key"):
            run["anomalies"]["session_id_missing"] = 1
            run["evaluable"] = False
        if run.get("session_key") in duplicate_sessions:
            run["anomalies"]["duplicate_session_id"] = 1
            run["evaluable"] = False
        run["independent_session_verified"] = bool(
            run.get("session_key") and run.get("session_key") not in duplicate_sessions
        )
    eligible = [run for run in runs if run["evaluable"]]
    max_turn = max((len(run["turns"]) for run in eligible), default=0)
    per_turn = []
    for index in range(max_turn):
        turns = [run["turns"][index] for run in eligible if len(run["turns"]) > index]
        per_turn.append({
            "turn": index + 1,
            "run_count": len(turns),
            "usage": {
                key: stats([
                    turn["usage"][key] for turn in turns
                    if turn["usage_events"] and key in turn["usage_fields_seen"]
                ])
                for key in FIELDS
            },
        })
    return {
        "schema_version": 1,
        "source": "Codex CLI rollout JSONL",
        "condition": condition,
        "run_count": len(runs),
        "submitted_run_count": submitted_run_count,
        "invalid_run_count": len(errors),
        "runs": runs,
        "errors": errors,
        "summary": {
            "eligible_run_count": len(eligible),
            "minimum_required_independent_runs": 3,
            "minimum_independent_runs_met": len(eligible) >= 3,
            "total_tokens": stats([run["totals"]["total_tokens"] for run in eligible if "total_tokens" in run["usage_fields_seen"]]),
            "input_tokens": stats([run["totals"]["input_tokens"] for run in eligible if "input_tokens" in run["usage_fields_seen"]]),
            "output_tokens": stats([run["totals"]["output_tokens"] for run in eligible if "output_tokens" in run["usage_fields_seen"]]),
            "reasoning_output_tokens": stats([run["totals"]["reasoning_output_tokens"] for run in eligible if "reasoning_output_tokens" in run["usage_fields_seen"]]),
            "cached_input_tokens": stats([run["totals"]["cached_input_tokens"] for run in eligible if "cached_input_tokens" in run["usage_fields_seen"]]),
            "per_turn": per_turn,
        },
        "privacy": "Raw prompts, model responses, working-directory paths and tool arguments are excluded.",
        "interpretation": "Input tokens include cached input; cached_input_tokens is a breakdown, not an extra amount. Do not infer component-level token savings from aggregate usage.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rollouts", nargs="+", type=Path, help="Uncompressed Codex rollout .jsonl files")
    parser.add_argument("--condition", required=True, choices=("A", "B", "C", "D", "E"))
    parser.add_argument("--process-exit-code", required=True, type=int,
                        help="Actual Codex process exit code; only 0 makes sessions evaluable")
    parser.add_argument("--output", type=Path, help="Write the redacted JSON report here")
    args = parser.parse_args(argv)
    report = build_report(args.rollouts, args.condition, args.process_exit_code)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0 if (
        report["run_count"] == report["submitted_run_count"]
        and report["run_count"] > 0
        and report["summary"]["eligible_run_count"] == report["run_count"]
        and report["summary"]["minimum_independent_runs_met"]
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
