"""Compare short-document full and evidence payloads, including JSON metadata.

Offline synthetic fixture only. Counts are cl100k_base estimates, not host or
provider usage. Run with: python benchmarks/short_document_context_demo.py
"""
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import tiktoken

from tokensaver_docs.context import document_context, serialize_context


def main():
    query = "refund 14 days custom-made defective"
    instruction = "Answer only from the supplied evidence and cite its source."
    document = "# Returns policy\n" + "".join(
        f"General conditions {index}: contact support for questions.\n"
        for index in range(5)
    ) + (
        "\n## Refunds\n"
        "Customers may return unused items within 14 days of delivery.\n"
        "Custom-made items are excluded unless defective.\n"
    )
    with tempfile.TemporaryDirectory(prefix="tokensaver-short-context-") as temporary:
        root = Path(temporary)
        source = root / "returns.md"
        source.write_text(document, encoding="utf-8")
        with patch.dict(os.environ, {"TOKENSAVER_DOCS_CACHE_DIR": str(root / "cache")}):
            evidence = document_context(source, query, root / "output", max_tokens=500)
        actual_context_tool_result = serialize_context(evidence)
        normalized_evidence = json.loads(actual_context_tool_result)
        normalized_evidence["sources"] = [
            source.name if value == str(source) else value
            for value in normalized_evidence["sources"]
        ]
        for excerpt in normalized_evidence["excerpts"]:
            if excerpt["file"] == str(source):
                excerpt["file"] = source.name

    full_payload = json.dumps({
        "instruction": instruction,
        "query": query,
        "source": source.name,
        "document": document,
    }, ensure_ascii=False, separators=(",", ":"))
    simulated_evidence_envelope = json.dumps({
        "instruction": instruction,
        "query": query,
        "context": normalized_evidence,
    }, ensure_ascii=False, separators=(",", ":"))
    encoder = tiktoken.get_encoding("cl100k_base")

    def measure(payload):
        return {
            "utf8_bytes": len(payload.encode("utf-8")),
            "characters": len(payload),
            "cl100k_base_tokens": len(encoder.encode(payload, disallowed_special=())),
        }

    facts = str(normalized_evidence.get("excerpts", []))
    assert normalized_evidence["status"] == "ready"
    assert "14 days" in facts and "Custom-made items" in facts
    full = measure(full_payload)
    bounded = measure(simulated_evidence_envelope)
    result = {
        "fixture": "synthetic-short-markdown",
        "query": query,
        "tokenizer": "cl100k_base",
        "simulated_full_document_envelope": full,
        "simulated_bounded_evidence_envelope": bounded,
        "estimated_envelope_token_delta_full_minus_evidence": full["cl100k_base_tokens"] - bounded["cl100k_base_tokens"],
        "estimated_envelope_reduction_percent": round(
            100 * (full["cl100k_base_tokens"] - bounded["cl100k_base_tokens"])
            / full["cl100k_base_tokens"], 1,
        ) if full["cl100k_base_tokens"] else 0,
        "actual_context_tool_result_json": measure(actual_context_tool_result),
        "required_fact_and_exception_present": True,
        "scope": "actual_context_tool_result_json is the exact local serialize_context result. The full/evidence envelopes are a synthetic equal-query/equal-instruction estimate, not a captured host request. All counts exclude hidden host context, prior turns, tool schemas, model outputs, cache, reasoning, retries, and billing.",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
