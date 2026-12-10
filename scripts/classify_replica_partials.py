#!/usr/bin/env python3
"""Classify the PARTIAL items in replica-unknowns.md (Phase 5, U-0003).

Read-only: parses the JSON evidence file (despite its .md name) and groups
every top-level item whose status contains PARTIAL into one of:

- aggregate_snapshot: rollup records (latest/previous/current) that restate
  underlying items; not independent gaps.
- row_partial_only: the only PARTIAL token is ROW<n>_REMAIN(S)_PARTIAL, i.e.
  the item's own checks passed but its matrix row is still partial.
- genuine_partial: a PARTIAL token describes the item itself (partial model,
  coverage, visual parity, unresolved route, ...).

Usage:
    python3 scripts/classify_replica_partials.py [--json] [PATH]

Default PATH is replica-unknowns.md at the repository root.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

AGGREGATE_KEYS = {
    "latest_incremental_validation",
    "previous_incremental_validation",
    "latest_evidence_increment",
    "current_working_tree_change",
}

ROW_PARTIAL_RE = re.compile(r"^ROW\d+(_ROW\d+)?_REMAIN(S)?_PARTIAL$")


def classify(key: str, status: str) -> tuple[str, list[str]]:
    partial_tokens = [t.strip() for t in status.split(";") if "PARTIAL" in t]
    if key in AGGREGATE_KEYS:
        return "aggregate_snapshot", partial_tokens
    if partial_tokens and all(ROW_PARTIAL_RE.match(t) for t in partial_tokens):
        return "row_partial_only", partial_tokens
    return "genuine_partial", partial_tokens


def collect(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    items = []
    for key, value in data.items():
        if not isinstance(value, dict):
            continue
        status = str(value.get("status", ""))
        if "PARTIAL" not in status:
            continue
        category, tokens = classify(key, status)
        report = value.get("report") or None
        items.append(
            {
                "key": key,
                "category": category,
                "partial_tokens": tokens,
                "full_suite_not_run": "FULL_SUITE_NOT_RUN" in status,
                "original_app_unverified": "ORIGINAL_APP" in status
                and "UNVERIFIED" in status,
                "report": report,
                "report_exists": bool(report) and (path.parent / report).exists(),
            }
        )
    counts: dict[str, int] = {}
    for item in items:
        counts[item["category"]] = counts.get(item["category"], 0) + 1
    return {"total": len(items), "counts": counts, "items": items}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument(
        "path",
        nargs="?",
        default=str(Path(__file__).resolve().parent.parent / "replica-unknowns.md"),
    )
    args = parser.parse_args()
    result = collect(Path(args.path))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(f"PARTIAL items: {result['total']}")
    for category in ("aggregate_snapshot", "row_partial_only", "genuine_partial"):
        print(f"- {category}: {result['counts'].get(category, 0)}")
    print()
    print("| Key | Category | PARTIAL token(s) |")
    print("| --- | --- | --- |")
    for item in result["items"]:
        tokens = "; ".join(f"`{t}`" for t in item["partial_tokens"])
        print(f"| `{item['key']}` | {item['category']} | {tokens} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
