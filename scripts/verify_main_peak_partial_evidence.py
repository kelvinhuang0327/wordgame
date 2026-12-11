#!/usr/bin/env python3
"""Verify the registered evidence for the main-peak genuine PARTIAL.

Phase 7 slice of U-0003: of the 24 genuine_partial items classified in
docs/replica-partials-classification.md (event-148 pair covered in
Phase 6), this covers the gameplay-model item whose analyzer and all
three evidence files are present with matching SHA-256 pins:

- native_main_peak_upgrade   (PASS_HASH_PINNED_PARTIAL_MODEL)

Read-only. It checks that the entry is still a genuine partial, that
the analyzer / report / REA evidence files it references still exist,
that every recorded SHA-256 pin still matches the current file (a
mismatch is a failure, not registered drift, because all three pins
matched at registration time), that the report still carries its
pinned status, capacity-projection status and limitations, that the
original-app runtime comparison is still recorded as NOT RUN, and
that the focused main-peak tests are still present by name. It does
not change any status and does not claim original-app equivalence;
see docs/replica-main-peak-evidence.md.

Usage:
    python3 scripts/verify_main_peak_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_main_peak_upgrade"
EXPECTED_REPORT_STATUS = "PASS_HASH_PINNED_FUNDED_MAIN_PEAK_UPGRADE_CALLBACK"
EXPECTED_CAPACITY_STATUS = (
    "PASS_HASH_PINNED_NATIVE_WAIMENMAX_CAP_FORMULA_AND_CTODAY_ORDER"
)
EVIDENCE_FIELDS = (
    ("report", "report_sha256"),
    ("rea_evidence", "rea_evidence_sha256"),
    ("capacity_rea_evidence", "capacity_rea_evidence_sha256"),
)
FOCUSED_TESTS = (
    (
        "test/game.test.mjs",
        "native housecost and main-peak upgrade match the funded root callback",
    ),
    (
        "test/native-overview-ledgers.test.mjs",
        "native waimenmax uses a doubled work0lv cap term and preserves "
        "unknown values",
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

    entry = data.get(KEY)
    if not isinstance(entry, dict):
        return {"ok": False, "problems": [f"{KEY}: entry missing or not an object"]}

    status = str(entry.get("status", ""))
    partial_tokens = [t.strip() for t in status.split(";") if "PARTIAL" in t]
    if not partial_tokens:
        problems.append(f"{KEY}: status no longer contains a PARTIAL token")

    analyzer = entry.get("analyzer")
    analyzer_exists = bool(analyzer) and (root / analyzer).is_file()
    if not analyzer_exists:
        problems.append(f"{KEY}: analyzer missing: {analyzer}")

    # All three evidence pins matched at registration; any drift means
    # an evidence file changed without re-registration.
    evidence = []
    for field, sha_field in EVIDENCE_FIELDS:
        rel = entry.get(field)
        current = sha256_of(root / rel) if rel else None
        state = pin_state(entry.get(sha_field), current)
        if state != "match":
            problems.append(f"{KEY}: {field} pin is {state}, expected match")
        evidence.append(
            {
                "field": field,
                "path": rel,
                "exists": current is not None,
                "sha256_recorded": entry.get(sha_field),
                "sha256_current": current,
                "pin": state,
            }
        )

    # Report content sanity: pinned statuses and a limitations section,
    # so the unresolved boundary cannot silently disappear.
    report_status = None
    capacity_status = None
    report_has_limitations = False
    report_rel = entry.get("report")
    if report_rel and (root / report_rel).is_file():
        try:
            report_data = json.loads((root / report_rel).read_text(encoding="utf-8"))
            report_status = report_data.get("status")
            capacity_status = (report_data.get("capacity_projection") or {}).get(
                "status"
            )
            report_has_limitations = bool(report_data.get("limitations"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"report is not parseable JSON: {exc}")
    if report_status != EXPECTED_REPORT_STATUS:
        problems.append(f"report status is {report_status!r}, expected pinned status")
    if capacity_status != EXPECTED_CAPACITY_STATUS:
        problems.append(
            f"capacity status is {capacity_status!r}, expected pinned status"
        )
    if not report_has_limitations:
        problems.append("report limitations section missing or empty")
    if not entry.get("limitations"):
        problems.append(f"{KEY}: entry limitations missing or empty")

    # The original-app boundary must stay explicit until a controlled
    # comparison is actually run and re-registered.
    original_app = entry.get("original_app_runtime_comparison")
    if original_app != "NOT RUN":
        problems.append(
            f"original_app_runtime_comparison is {original_app!r}, "
            "expected 'NOT RUN' until re-registered"
        )

    focused = []
    for rel, name in FOCUSED_TESTS:
        path = root / rel
        present = path.is_file() and name in path.read_text(encoding="utf-8")
        if not present:
            problems.append(f"focused test not found: {rel}: {name}")
        focused.append({"file": rel, "name": name, "present": present})

    return {
        "ok": not problems,
        "problems": problems,
        "key": KEY,
        "status": status,
        "partial_tokens": partial_tokens,
        "analyzer": analyzer,
        "analyzer_exists": analyzer_exists,
        "evidence": evidence,
        "report_status": report_status,
        "capacity_status": capacity_status,
        "report_has_limitations": report_has_limitations,
        "original_app_runtime_comparison": original_app,
        "focused_tests": focused,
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
        for item in result.get("evidence", []):
            print(f"{item['field']}: pin={item['pin']} path={item['path']}")
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
