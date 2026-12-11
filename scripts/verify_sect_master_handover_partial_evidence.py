#!/usr/bin/env python3
"""Verify the registered evidence for the sect-master handover PARTIAL.

Phase 13 slice of U-0003: of the 24 genuine_partial items classified
in docs/replica-partials-classification.md (event-148 pair in
Phase 6, main-peak in Phase 7, ui-observation in Phase 8, equipment
soul-face in Phase 9, overview visual-revision in Phase 10, overview
order in Phase 11, exile showask in Phase 12), this covers the
gameplay-model item:

- native_sect_master_handover (PARTIAL_STATIC_AND_PLAYABLE)

Read-only. It checks that the entry is still a genuine partial, that
the evidence report and analyzer it references still exist (their
current SHA-256 values are returned and locked as registration pins
by the test, since the entry itself records no pin for them), that
the evidence report still records the mapped gates (age >= 15,
30-row cap) and the unresolved boundaries (dictionary slot identity,
enumeration order, row text/layout, dayevent follow-up), and that
the focused sect-master test is still present by name. The
source_hashes inside the evidence report refer to the installed
native app binary and research-cache dumps, which are not in this
repo, so they are reported but not hard-checked. It does not change
any status and does not claim original-app parity; see
docs/replica-sect-master-handover-evidence.md.

Usage:
    python3 scripts/verify_sect_master_handover_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_sect_master_handover"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_STATIC_AND_PLAYABLE"
ANALYZER = "scripts/analyze_native_sect_master_handover.py"
FOCUSED_TESTS = (
    (
        "test/native-sect-master-handover.test.mjs",
        "hash-pinned sect-master analysis records native writes and "
        "unresolved boundaries",
    ),
)


def sha256_of(path: Path) -> str | None:
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    if EXPECTED_PARTIAL_TOKEN not in partial_tokens:
        problems.append(
            f"{KEY}: status no longer contains {EXPECTED_PARTIAL_TOKEN}"
        )

    # Referenced evidence/analyzer carry no pin in the entry;
    # existence is hard-checked here and current hashes are locked
    # as registration pins by the test.
    references = []
    for label, rel in (("evidence", entry.get("evidence")), ("analyzer", ANALYZER)):
        current = sha256_of(root / rel) if isinstance(rel, str) else None
        if current is None:
            problems.append(f"{KEY}: {label} missing: {rel}")
        references.append(
            {
                "field": label,
                "path": rel,
                "exists": current is not None,
                "sha256_current": current,
            }
        )

    # The evidence report must still record the mapped gates and the
    # unresolved boundaries, so neither silently disappears.
    report = {}
    evidence_rel = entry.get("evidence")
    if isinstance(evidence_rel, str):
        try:
            report = json.loads((root / evidence_rel).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{KEY}: cannot parse evidence report: {exc}")
    picker = report.get("native_picker") or {}
    row_limit = picker.get("row_limit") or {}
    handover = report.get("handover") or {}
    history = report.get("history") or {}
    if report.get("analysis") != "native-sect-master-handover":
        problems.append("evidence report analysis name differs")
    if picker.get("minimum_age") != 15:
        problems.append("evidence report minimum_age differs from 15")
    if row_limit.get("maximum_rows") != 30:
        problems.append("evidence report maximum_rows differs from 30")
    if handover.get("cancel_sentinel") != -1:
        problems.append("evidence report cancel_sentinel differs from -1")
    if history.get("sect_payload_layout") != [139, "selectedPersonId"]:
        problems.append("evidence report sect_payload_layout differs")
    if history.get("downstream_dayevent_effects") != "unresolved":
        problems.append("downstream_dayevent_effects no longer unresolved")
    limitations = " ".join(str(item) for item in report.get("limitations") or [])
    for phrase in (
        "declaring type/identity",
        "runtime enumeration order",
        "row text/layout",
        "root.dayevent follow-up effects",
        "Controlled interaction with the installed original app was unavailable",
    ):
        if phrase not in limitations:
            problems.append(f"evidence limitations no longer state {phrase!r}")

    # Entry-level boundary must stay explicit too.
    verified = str(entry.get("verified", ""))
    for phrase in ("age >=15", "30-row cap"):
        if phrase not in verified:
            problems.append(f"{KEY}: verified no longer states {phrase!r}")
    unresolved = " ".join(str(item) for item in entry.get("unresolved") or [])
    for phrase in (
        "static dictionary slot at +0x30",
        "Dictionary enumeration order",
        "row text/layout",
        "root.dayevent follow-up effects",
    ):
        if phrase not in unresolved:
            problems.append(f"{KEY}: unresolved no longer states {phrase!r}")

    # Installed-app / research-cache source pins: reported only,
    # never a hard check, because they are not part of this repo.
    source_hashes = {
        "recorded": report.get("source_hashes") or {},
        "pin": "external_not_in_repo",
    }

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
        "references": references,
        "minimum_age": picker.get("minimum_age"),
        "maximum_rows": row_limit.get("maximum_rows"),
        "cancel_sentinel": handover.get("cancel_sentinel"),
        "sect_payload_layout": history.get("sect_payload_layout"),
        "downstream_dayevent_effects": history.get("downstream_dayevent_effects"),
        "unresolved_present": "static dictionary slot at +0x30" in unresolved,
        "source_hashes": source_hashes,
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
        for item in result.get("references", []):
            print(f"{item['field']}: exists={item['exists']} path={item['path']}")
        if result.get("source_hashes"):
            print(
                "source_hashes pin: external_not_in_repo "
                "(registered, not hard-checked)"
            )
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
