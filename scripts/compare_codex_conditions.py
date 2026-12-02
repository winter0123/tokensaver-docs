# SPDX-License-Identifier: MIT
"""Compare redacted Codex rollout reports for conditions A-D.

The comparator accepts only reports with at least three independent,
completed sessions, the same model and CLI version, and the requested number
of turns per session. It emits aggregate medians and deltas only.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

CONDITIONS = ("A", "B", "C", "D")
METRICS = (
    "total_tokens", "input_tokens", "output_tokens",
    "reasoning_output_tokens", "cached_input_tokens",
)


def finite_nonnegative_number(value):
    return (
        isinstance(value, int) and not isinstance(value, bool) and value >= 0
        or isinstance(value, float) and math.isfinite(value) and value >= 0
    )


def reject_json_constant(value):
    raise ValueError(f"Non-standard JSON numeric constant: {value}")


def valid_token_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def median_value(report, metric, expected_count=None):
    value = report["summary"].get(metric)
    if not isinstance(value, dict) or (
            expected_count is not None and value.get("count") != expected_count):
        return None
    median = value.get("median")
    return median if finite_nonnegative_number(median) else None


def sample_count(value):
    count = value.get("count") if isinstance(value, dict) else None
    return count if isinstance(count, int) and not isinstance(count, bool) and count >= 0 else 0


def validate_report(report, condition, expected_turns):
    if not isinstance(report, dict) or report.get("schema_version") != 1:
        raise ValueError(f"Condition {condition}: unsupported report schema.")
    if report.get("condition") != condition:
        raise ValueError(f"Condition {condition}: report condition does not match.")
    summary = report.get("summary")
    runs = report.get("runs")
    if not isinstance(summary, dict) or not isinstance(runs, list):
        raise ValueError(f"Condition {condition}: report is incomplete.")
    if report.get("errors") or report.get("invalid_run_count"):
        raise ValueError(f"Condition {condition}: invalid rollout files are present.")
    run_count = report.get("run_count")
    eligible_count = summary.get("eligible_run_count")
    submitted_count = report.get("submitted_run_count")
    if (not isinstance(run_count, int) or isinstance(run_count, bool)
            or not isinstance(eligible_count, int) or isinstance(eligible_count, bool)
            or not isinstance(submitted_count, int) or isinstance(submitted_count, bool)
            or run_count != len(runs) or eligible_count != len(runs)):
        raise ValueError(f"Condition {condition}: report session counts are inconsistent.")
    if (summary.get("minimum_independent_runs_met") is not True
            or eligible_count < 3
            or len(runs) < 3
            or run_count != submitted_count):
        raise ValueError(f"Condition {condition}: at least three eligible sessions are required.")

    session_keys = []
    model_sets = set()
    cli_versions = set()
    for run in runs:
        if not isinstance(run, dict):
            raise ValueError(f"Condition {condition}: a session record is malformed.")
        exit_code = run.get("process_exit_code")
        if (run.get("evaluable") is not True or run.get("independent_session_verified") is not True
                or not isinstance(exit_code, int) or isinstance(exit_code, bool) or exit_code != 0):
            raise ValueError(f"Condition {condition}: an ineligible session is present.")
        key = run.get("session_key")
        if not isinstance(key, str) or not key:
            raise ValueError(f"Condition {condition}: a session key is missing.")
        session_keys.append(key)
        usage_fields = run.get("usage_fields_seen")
        if (not isinstance(usage_fields, list)
                or any(not isinstance(field, str) for field in usage_fields)
                or not {"total_tokens", "input_tokens"} <= set(usage_fields)):
            raise ValueError(f"Condition {condition}: required token counters are missing.")
        models = run.get("models")
        if (not isinstance(models, list) or len(models) != 1
                or not isinstance(models[0], str) or not models[0]):
            raise ValueError(f"Condition {condition}: every session must use exactly one model.")
        model_sets.add(tuple(models))
        version = run.get("cli_version")
        if not isinstance(version, str) or not version:
            raise ValueError(f"Condition {condition}: CLI version metadata is missing.")
        cli_versions.add(version)
        turns = run.get("turns")
        if not isinstance(turns, list) or len(turns) != expected_turns:
            raise ValueError(f"Condition {condition}: every session must contain {expected_turns} turns.")
        run_totals = run.get("totals")
        if not isinstance(run_totals, dict):
            raise ValueError(f"Condition {condition}: session token totals are missing.")
        for metric in ("total_tokens", "input_tokens"):
            if not valid_token_count(run_totals.get(metric)):
                raise ValueError(f"Condition {condition}: session {metric} is invalid.")
        for turn_index, turn in enumerate(turns, 1):
            usage_events = turn.get("usage_events") if isinstance(turn, dict) else None
            if (not isinstance(usage_events, int) or isinstance(usage_events, bool)
                    or usage_events < 1):
                raise ValueError(f"Condition {condition}: turn {turn_index} has no valid usage data.")
            turn_fields = turn.get("usage_fields_seen")
            usage = turn.get("usage")
            if (not isinstance(turn_fields, list)
                    or any(not isinstance(field, str) for field in turn_fields)
                    or not {"total_tokens", "input_tokens"} <= set(turn_fields)
                    or not isinstance(usage, dict)
                    or any(not valid_token_count(usage.get(metric))
                           for metric in ("total_tokens", "input_tokens"))):
                raise ValueError(f"Condition {condition}: turn {turn_index} lacks required token counters or contains invalid values.")
        for metric in ("total_tokens", "input_tokens"):
            if sum(turn["usage"][metric] for turn in turns) != run_totals[metric]:
                raise ValueError(f"Condition {condition}: session {metric} does not equal its per-turn total.")

    if len(session_keys) != len(set(session_keys)):
        raise ValueError(f"Condition {condition}: duplicate sessions are not independent runs.")
    if len(model_sets) != 1:
        raise ValueError(f"Condition {condition}: sessions used different models.")
    if len(cli_versions) != 1:
        raise ValueError(f"Condition {condition}: sessions used different CLI versions.")
    for metric in ("total_tokens", "input_tokens"):
        values = summary.get(metric)
        if not isinstance(values, dict) or values.get("count") != len(runs):
            raise ValueError(
                f"Condition {condition}: {metric} summary must cover every session."
            )
        if not finite_nonnegative_number(values.get("median")):
            raise ValueError(
                f"Condition {condition}: {metric} summary requires a finite non-negative median."
            )
        expected_median = statistics.median(run["totals"][metric] for run in runs)
        if values["median"] != expected_median:
            raise ValueError(
                f"Condition {condition}: {metric} summary must match every session's "
                "finite non-negative token totals."
            )

    per_turn = summary.get("per_turn")
    if not isinstance(per_turn, list) or len(per_turn) != expected_turns:
        raise ValueError(f"Condition {condition}: per-turn summary is incomplete.")
    for index, item in enumerate(per_turn, 1):
        if (not isinstance(item, dict) or item.get("turn") != index
                or item.get("run_count") != len(runs)):
            raise ValueError(f"Condition {condition}: turn {index} summary does not cover every session.")
        usage = item.get("usage")
        if not isinstance(usage, dict):
            raise ValueError(f"Condition {condition}: turn {index} usage summary is missing.")
        for metric in ("total_tokens", "input_tokens"):
            values = usage.get(metric)
            expected_median = statistics.median(
                run["turns"][index - 1]["usage"][metric] for run in runs
            )
            if not isinstance(values, dict) or values.get("count") != len(runs):
                raise ValueError(
                    f"Condition {condition}: turn {index} {metric} usage must cover every session."
                )
            if not finite_nonnegative_number(values.get("median")):
                raise ValueError(
                    f"Condition {condition}: turn {index} {metric} requires a finite non-negative median."
                )
            if values["median"] != expected_median:
                raise ValueError(
                    f"Condition {condition}: turn {index} {metric} summary must match "
                    "every session's finite non-negative token usage."
                )

    return {
        "model": next(iter(model_sets)),
        "cli_version": next(iter(cli_versions)),
    }


def load_report(path, condition, expected_turns):
    try:
        report = json.loads(
            Path(path).read_text(encoding="utf-8"),
            parse_constant=reject_json_constant,
        )
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"Condition {condition}: cannot read report JSON.") from exc
    metadata = validate_report(report, condition, expected_turns)
    return report, metadata


def delta(left, right):
    return left - right if left is not None and right is not None else None


def build_comparison(reports, expected_turns=10):
    metadata = [validate_report(reports[c], c, expected_turns) for c in CONDITIONS]
    session_keys_by_condition = {
        condition: {run["session_key"] for run in reports[condition]["runs"]}
        for condition in CONDITIONS
    }
    for index, condition in enumerate(CONDITIONS):
        for other in CONDITIONS[index + 1:]:
            if session_keys_by_condition[condition] & session_keys_by_condition[other]:
                raise ValueError("Conditions A-D must use disjoint independent sessions.")
    if len({item["model"] for item in metadata}) != 1:
        raise ValueError("Conditions A-D used different models.")
    if len({item["cli_version"] for item in metadata}) != 1:
        raise ValueError("Conditions A-D used different Codex CLI versions.")

    condition_summary = {}
    for condition in CONDITIONS:
        summary = reports[condition]["summary"]
        run_count = len(reports[condition]["runs"])
        condition_summary[condition] = {
            "eligible_runs": summary["eligible_run_count"],
            "metric_sample_counts": {
                metric: sample_count(summary.get(metric)) for metric in METRICS
            },
            **{
                metric: median_value(reports[condition], metric, run_count)
                for metric in METRICS
            },
        }

    contrasts = {}
    for label, left, right in (
        ("B_minus_A", "B", "A"),
        ("C_minus_B", "C", "B"),
        ("C_minus_D", "C", "D"),
    ):
        contrasts[label] = {
            metric: delta(condition_summary[left][metric], condition_summary[right][metric])
            for metric in METRICS
        }

    per_turn = []
    for index in range(expected_turns):
        values = {}
        usage_sample_counts = {}
        for condition in CONDITIONS:
            turn = reports[condition]["summary"]["per_turn"][index]
            run_count = len(reports[condition]["runs"])
            if turn.get("turn") != index + 1 or turn.get("run_count") != run_count:
                raise ValueError(f"Condition {condition}: turn {index + 1} is missing from one or more sessions.")
            usage = turn.get("usage", {})
            required_turn_usage = usage.get("total_tokens")
            if not isinstance(required_turn_usage, dict) or required_turn_usage.get("count") != run_count:
                raise ValueError(f"Condition {condition}: turn {index + 1} lacks total-token usage for all sessions.")
            usage_sample_counts[condition] = {
                metric: sample_count(usage.get(metric)) for metric in METRICS
            }
            values[condition] = {
                metric: median_value({"summary": usage}, metric, run_count)
                for metric in METRICS
            }
        per_turn.append({
            "turn": index + 1,
            "conditions": values,
            "usage_sample_counts": usage_sample_counts,
            "deltas": {
                "B_minus_A": {
                    metric: delta(values["B"][metric], values["A"][metric]) for metric in METRICS
                },
                "C_minus_B": {
                    metric: delta(values["C"][metric], values["B"][metric]) for metric in METRICS
                },
                "C_minus_D": {
                    metric: delta(values["C"][metric], values["D"][metric]) for metric in METRICS
                },
            },
        })

    return {
        "schema_version": 1,
        "comparison": "Codex rollout conditions A-D",
        "sessions_per_condition": {c: condition_summary[c]["eligible_runs"] for c in CONDITIONS},
        "turns_per_session": expected_turns,
        "model": list(metadata[0]["model"]),
        "cli_version": metadata[0]["cli_version"],
        "condition_medians": condition_summary,
        "contrasts": contrasts,
        "per_turn": per_turn,
        "interpretation": {
            "B_minus_A": "Plugin-installation-only median delta; positive means more tokens in B.",
            "C_minus_B": "Automatic document workflow median delta beyond plugin installation; positive means more tokens in C.",
            "C_minus_D": "TokenSaver hook/evidence-on versus off median delta; negative means fewer tokens in C.",
            "limitation": "These are differences between condition medians, not exact causal token attribution. Match effort, cache state, system settings, permissions and other skills manually. Cached input is a subset of input_tokens. Do not infer component-level usage from character counts.",
        },
        "privacy": "The comparison includes aggregate medians and turn-level values only; no session IDs, prompts, responses, filenames or local paths are copied.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for condition in CONDITIONS:
        parser.add_argument(f"--{condition.lower()}", required=True, type=Path,
                            help=f"Redacted condition {condition} JSON report")
    parser.add_argument("--turns", type=int, default=10, help="Expected turns in every session (default: 10)")
    parser.add_argument("--output", type=Path, help="Write comparison JSON here")
    args = parser.parse_args(argv)
    if args.turns < 1:
        parser.error("--turns must be positive")
    paths = {condition: getattr(args, condition.lower()) for condition in CONDITIONS}
    try:
        reports = {
            condition: load_report(path, condition, args.turns)[0]
            for condition, path in paths.items()
        }
        result = build_comparison(reports, args.turns)
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
