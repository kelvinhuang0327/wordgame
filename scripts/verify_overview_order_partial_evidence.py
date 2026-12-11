#!/usr/bin/env python3
"""Verify the registered evidence for the overview-order PARTIAL.

Phase 11 slice of U-0003: of the 24 genuine_partial items classified
in docs/replica-partials-classification.md (event-148 pair in
Phase 6, main-peak in Phase 7, ui-observation in Phase 8, equipment
soul-face in Phase 9, overview visual-revision in Phase 10), this
covers the UI/visual item whose three recorded screenshot SHA-256
pins all still match the current files:

- prototype_native_overview_order_20261101
  (PARTIAL_SAME_SAVE_AND_BLOCK0_POSITION_UNVERIFIED)

Read-only. It checks that the entry is still a genuine partial, that
all three screenshot pins (native overview, prototype overview, and
prototype gate-open) still match, that the report it references
still exists (its current SHA-256 is returned and locked as a
registration pin by the test, since the entry itself records no pin
for it), that the recorded DOM order and synthetic gate state are
unchanged, that the scope note still states what remains unknown,
and that the focused overview tests are still present by name. The
recorded source pin is reported but not hard-checked: src/main.mjs
legitimately evolved after the 2026-11-01 capture, so drift is
registered, not claimed as a match. It does not change any status
and does not claim same-save or block0-position parity; see
docs/replica-overview-order-evidence.md.

Usage:
    python3 scripts/verify_overview_order_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "prototype_native_overview_order_20261101"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_SAME_SAVE_AND_BLOCK0_POSITION_UNVERIFIED"
EXPECTED_DOM_ORDER = [
    "home-master-overview",
    "native-championship-entry-panel (when gate available)",
    "home-combat-panel",
    "native-action-scene",
]
EXPECTED_GATE_STATE = {
    "nativeSaveMaps.ints.waimen": 3,
    "nativeSaveMaps.ints.championtime": 1,
}
FOCUSED_TESTS = (
    (
        "test/ui.test.mjs",
        "overview reproduces the native leader and hunt actions, "
        "including direct roster entry",
    ),
    (
        "test/ui.test.mjs",
        "overview reproduces the observed block0 main-peak values "
        "and native controls",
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
    if EXPECTED_PARTIAL_TOKEN not in partial_tokens:
        problems.append(
            f"{KEY}: status no longer contains {EXPECTED_PARTIAL_TOKEN}"
        )

    # All three screenshot pins matched at registration; any drift
    # means an evidence capture changed without re-registration.
    pin_specs = [(
        "native_screenshot",
        entry.get("native_screenshot"),
        entry.get("native_screenshot_sha256"),
    )]
    for index, shot in enumerate(entry.get("prototype_screenshots") or []):
        if isinstance(shot, dict):
            pin_specs.append((
                f"prototype_screenshot_{index}",
                shot.get("path"),
                shot.get("sha256"),
            ))
    if len(pin_specs) != 3:
        problems.append(
            f"{KEY}: expected 3 screenshot pins, found {len(pin_specs)}"
        )
    screenshots = []
    for label, rel, recorded in pin_specs:
        current = sha256_of(root / rel) if isinstance(rel, str) else None
        state = pin_state(recorded, current)
        if state != "match":
            problems.append(f"{KEY}: {label} pin is {state}, expected match")
        screenshots.append(
            {
                "field": label,
                "path": rel,
                "exists": current is not None,
                "sha256_recorded": recorded,
                "sha256_current": current,
                "pin": state,
            }
        )

    # The report carries no pin in the entry; existence is
    # hard-checked here and the current hash is locked as a
    # registration pin by the test.
    report_rel = entry.get("report")
    report_current = (
        sha256_of(root / report_rel) if isinstance(report_rel, str) else None
    )
    if report_current is None:
        problems.append(f"{KEY}: report missing: {report_rel}")
    report = {
        "field": "report",
        "path": report_rel,
        "exists": report_current is not None,
        "sha256_current": report_current,
    }

    # The unresolved boundary must stay explicit in the entry itself.
    scope_note = str(entry.get("scope_note", ""))
    for phrase in ("not the native save", "remains unknown"):
        if phrase not in scope_note:
            problems.append(
                f"{KEY}: scope_note no longer states {phrase!r}"
            )
    if entry.get("interaction") != "none in native app; prototype screenshot only":
        problems.append(
            f"interaction is {entry.get('interaction')!r}, expected the "
            "recorded passive-observation boundary"
        )
    if entry.get("overview_dom_order") != EXPECTED_DOM_ORDER:
        problems.append("overview_dom_order differs from the four recorded sections")
    if entry.get("synthetic_gate_state") != EXPECTED_GATE_STATE:
        problems.append("synthetic_gate_state differs from the recorded gate state")

    # Historical source pin: report state only, never a hard check.
    source_rel = entry.get("source")
    source_current = (
        sha256_of(root / source_rel) if isinstance(source_rel, str) else None
    )
    if source_current is None:
        problems.append(f"{KEY}: source file missing: {source_rel}")
    source = {
        "path": source_rel,
        "exists": source_current is not None,
        "sha256_recorded": entry.get("source_sha256"),
        "sha256_current": source_current,
        "pin": pin_state(entry.get("source_sha256"), source_current),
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
        "screenshots": screenshots,
        "report": report,
        "scope_note_present": (
            "not the native save" in scope_note
            and "remains unknown" in scope_note
        ),
        "interaction": entry.get("interaction"),
        "overview_dom_order": entry.get("overview_dom_order"),
        "synthetic_gate_state": entry.get("synthetic_gate_state"),
        "source": source,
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
        for item in result.get("screenshots", []):
            print(f"{item['field']}: pin={item['pin']} path={item['path']}")
        if result.get("report"):
            print(
                f"report: exists={result['report']['exists']} "
                f"path={result['report']['path']}"
            )
        if result.get("source"):
            print(
                f"source {result['source']['path']}: "
                f"pin={result['source']['pin']} (registered, not hard-checked)"
            )
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
