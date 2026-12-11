#!/usr/bin/env python3
"""Verify the registered evidence for the two event-148 genuine PARTIALs.

Phase 6 slice of U-0003: of the 24 genuine_partial items classified in
docs/replica-partials-classification.md, this covers the gameplay-model
pair that shares one analyzer and one evidence report:

- native_event148_history_analysis   (PARTIAL_FIRST_D11_REACHING_VALUE)
- native_event148_threshold_audit    (PARTIAL_D11_REACHING_VALUE_UNRESOLVED)

Read-only. It checks that both entries are still genuine partials, that
the analyzer / report / corrected prompt report they reference still
exist, how the recorded SHA-256 pins compare with the current files
(match vs. registered drift), that the report still carries its pinned
status and limitations, and that the focused event-148 tests are still
present by name. It does not change any status and does not claim the
D11 reaching value is resolved; see docs/replica-event148-evidence.md.

Usage:
    python3 scripts/verify_event148_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every structural check passes (registered hash drift
is reported, not a failure); 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEYS = ("native_event148_history_analysis", "native_event148_threshold_audit")
EXPECTED_REPORT_STATUS = (
    "PASS_HASH_PINNED_EVENT148_WRITER_DISPATCH_FORMATTER_AND_THRESHOLD_AUDIT"
)
FOCUSED_TESTS = (
    (
        "test/game.test.mjs",
        "native event 148 personal and sect history rows preserve "
        "source/candidate payload order in saves",
    ),
    (
        "test/ui.test.mjs",
        "sect chronicle renders event-148 discovery and pact-breaking "
        "history from native payload order",
    ),
)


def sha256_of(path: Path) -> str | None:
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pin_state(recorded: str | None, current: str | None) -> str:
    if recorded is None:
        return "unrecorded"
    if current is None:
        return "missing_file"
    return "match" if recorded == current else "drift"


def collect(root: Path) -> dict:
    problems: list[str] = []
    evidence_path = root / "replica-unknowns.md"
    try:
        data = json.loads(evidence_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "problems": [f"cannot parse {evidence_path}: {exc}"]}

    items = []
    for key in KEYS:
        entry = data.get(key)
        if not isinstance(entry, dict):
            problems.append(f"{key}: entry missing or not an object")
            continue
        status = str(entry.get("status", ""))
        partial_tokens = [t.strip() for t in status.split(";") if "PARTIAL" in t]
        if not partial_tokens:
            problems.append(f"{key}: status no longer contains a PARTIAL token")
        analyzer = entry.get("analyzer")
        report = entry.get("report")
        for label, rel in (("analyzer", analyzer), ("report", report)):
            if not rel or not (root / rel).is_file():
                problems.append(f"{key}: {label} missing: {rel}")
        current = sha256_of(root / report) if report else None
        items.append(
            {
                "key": key,
                "status": status,
                "partial_tokens": partial_tokens,
                "analyzer": analyzer,
                "analyzer_exists": bool(analyzer) and (root / analyzer).is_file(),
                "report": report,
                "report_exists": bool(report) and (root / report).is_file(),
                "report_sha256_recorded": entry.get("report_sha256"),
                "report_sha256_current": current,
                "report_pin": pin_state(entry.get("report_sha256"), current),
            }
        )

    # The threshold-audit entry pins the current report version; if that
    # pin stops matching, the report changed without re-registration.
    threshold = next(
        (i for i in items if i["key"] == "native_event148_threshold_audit"), None
    )
    if threshold is not None and threshold["report_pin"] != "match":
        problems.append(
            "native_event148_threshold_audit: report pin is "
            f"{threshold['report_pin']}, expected match"
        )

    # Corrected prompt report referenced by the threshold audit.
    prompt = None
    audit_entry = data.get("native_event148_threshold_audit") or {}
    prompt_rel = audit_entry.get("prompt_report_corrected")
    if prompt_rel:
        prompt_current = sha256_of(root / prompt_rel)
        if prompt_current is None:
            problems.append(f"prompt report missing: {prompt_rel}")
        prompt = {
            "path": prompt_rel,
            "exists": prompt_current is not None,
            "sha256_recorded": audit_entry.get("prompt_report_sha256"),
            "sha256_current": prompt_current,
            "pin": pin_state(audit_entry.get("prompt_report_sha256"), prompt_current),
        }

    # Report content sanity: pinned status and a limitations section, so
    # the unresolved boundary cannot silently disappear from the report.
    report_status = None
    report_has_limitations = False
    if threshold is not None and threshold["report_exists"]:
        try:
            report_data = json.loads(
                (root / threshold["report"]).read_text(encoding="utf-8")
            )
            report_status = report_data.get("status")
            report_has_limitations = bool(report_data.get("limitations"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"report is not parseable JSON: {exc}")
    if report_status != EXPECTED_REPORT_STATUS:
        problems.append(f"report status is {report_status!r}, expected pinned status")
    if not report_has_limitations:
        problems.append("report limitations section missing or empty")

    focused = []
    for rel, name in FOCUSED_TESTS:
        path = root / rel
        present = path.is_file() and name in path.read_text(encoding="utf-8")
        if not present:
            problems.append(f"focused test not found: {rel}: {name}")
        focused.append({"file": rel, "name": name, "present": present})

    drifts = [
        {
            "key": item["key"],
            "path": item["report"],
            "recorded": item["report_sha256_recorded"],
            "current": item["report_sha256_current"],
        }
        for item in items
        if item["report_pin"] == "drift"
    ]
    if prompt is not None and prompt["pin"] == "drift":
        drifts.append(
            {
                "key": "native_event148_threshold_audit:prompt_report",
                "path": prompt["path"],
                "recorded": prompt["sha256_recorded"],
                "current": prompt["sha256_current"],
            }
        )

    return {
        "ok": not problems,
        "problems": problems,
        "items": items,
        "prompt_report": prompt,
        "report_status": report_status,
        "report_has_limitations": report_has_limitations,
        "focused_tests": focused,
        "registered_drifts": drifts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parent.parent),
        help="repository root (default: parent of scripts/)",
    )
    args = parser.parse_args()
    result = collect(Path(args.root))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for item in result.get("items", []):
            print(
                f"{item['key']}: pin={item['report_pin']} "
                f"analyzer_exists={item['analyzer_exists']} "
                f"report_exists={item['report_exists']}"
            )
        for drift in result.get("registered_drifts", []):
            print(f"registered drift: {drift['key']} {drift['path']}")
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
