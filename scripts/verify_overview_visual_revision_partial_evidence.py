#!/usr/bin/env python3
"""Verify the registered evidence for the overview visual-revision PARTIAL.

Phase 10 slice of U-0003: of the 24 genuine_partial items classified in
docs/replica-partials-classification.md (event-148 pair in Phase 6,
main-peak in Phase 7, ui-observation in Phase 8, equipment soul-face
in Phase 9), this covers the UI/visual item whose five recorded
screenshot SHA-256 pins all still match the current files:

- prototype_native_overview_visual_revision_20261101
  (PARTIAL_FULL_GAMEPLAY_AND_PIXEL_PARITY)

Read-only. It checks that the entry is still a genuine partial, that
all five screenshot pins (native window, prototype overview, and the
three event-34 prompt captures) still match, that the report and the
native evidence bundle it references still exist (their current
SHA-256 values are returned and locked as registration pins by the
test, since the entry itself records no pin for them), that the
scope note still states what remains unverified, that the nine-route
responsive smoke record is internally consistent, and that the
focused overview / event-34 tests are still present by name. The
recorded source_files pins are reported but not hard-checked: those
files legitimately evolved after the 2026-11-01 capture, so drift is
registered, not claimed as a match. It does not change any status
and does not claim pixel parity; see
docs/replica-overview-visual-revision-evidence.md.

Usage:
    python3 scripts/verify_overview_visual_revision_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "prototype_native_overview_visual_revision_20261101"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_FULL_GAMEPLAY_AND_PIXEL_PARITY"
# (label, path field path inside entry, sha field path inside entry)
SCREENSHOT_PINS = (
    ("native_window_screenshot", ("native_window_screenshot",),
     ("native_window_screenshot_sha256",)),
    ("prototype_screenshot", ("prototype_screenshot",),
     ("prototype_screenshot_sha256",)),
    ("event34_native_screenshot",
     ("native_event34_prompt_visual_check", "native_observation_screenshot"),
     ("native_event34_prompt_visual_check", "native_screenshot_sha256")),
    ("event34_prototype_screenshot",
     ("native_event34_prompt_visual_check", "prototype_screenshot"),
     ("native_event34_prompt_visual_check", "prototype_screenshot_sha256")),
    ("event34_punctuation_wrap_screenshot",
     ("native_event34_prompt_visual_check", "punctuation_wrap_screenshot"),
     ("native_event34_prompt_visual_check",
      "punctuation_wrap_screenshot_sha256")),
)
EXPECTED_ROUTES = [
    "overview", "production", "disciples", "library", "settings",
    "exploration", "market", "battle", "chronicle",
]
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
    (
        "test/ui.test.mjs",
        "event34 renders a resumable relationship decision and "
        "persists the partner callback",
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


def dig(entry: dict, keys: tuple[str, ...]):
    node = entry
    for key in keys:
        if not isinstance(node, dict):
            return None
        node = node.get(key)
    return node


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

    # All five screenshot pins matched at registration; any drift means
    # an evidence capture changed without re-registration.
    screenshots = []
    for label, path_keys, sha_keys in SCREENSHOT_PINS:
        rel = dig(entry, path_keys)
        recorded = dig(entry, sha_keys)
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

    # Report and native evidence bundle carry no pin in the entry;
    # existence is hard-checked here and the current hashes are locked
    # as registration pins by the test.
    unpinned = []
    for field in ("report", "native_evidence_bundle"):
        rel = entry.get(field)
        current = sha256_of(root / rel) if isinstance(rel, str) else None
        if current is None:
            problems.append(f"{KEY}: {field} missing: {rel}")
        unpinned.append(
            {"field": field, "path": rel, "exists": current is not None,
             "sha256_current": current}
        )

    # The unresolved boundary must stay explicit in the entry itself.
    scope_note = str(entry.get("scope_note", ""))
    if "remain unverified" not in scope_note:
        problems.append(f"{KEY}: scope_note no longer states the unverified scope")
    if entry.get("native_interaction") != "none":
        problems.append(
            f"native_interaction is {entry.get('native_interaction')!r}, "
            "expected 'none' until re-registered"
        )
    if entry.get("browser_page_errors") != []:
        problems.append("browser_page_errors is not the recorded empty list")

    smoke = entry.get("responsive_route_smoke") or {}
    if smoke.get("routes") != EXPECTED_ROUTES:
        problems.append("responsive_route_smoke routes differ from the nine recorded")
    if smoke.get("routes_checked") != len(EXPECTED_ROUTES):
        problems.append("responsive_route_smoke routes_checked is not 9")
    if smoke.get("overflow_routes") != [] or smoke.get("page_errors") != []:
        problems.append("responsive_route_smoke overflow/page errors not empty")

    # Historical source pins: report state only, never a hard check.
    source_files = []
    for rel, recorded in sorted((entry.get("source_files") or {}).items()):
        current = sha256_of(root / rel)
        if current is None:
            problems.append(f"{KEY}: source file missing: {rel}")
        source_files.append(
            {"path": rel, "exists": current is not None,
             "sha256_recorded": recorded, "sha256_current": current,
             "pin": pin_state(recorded, current)}
        )
    if not source_files:
        problems.append(f"{KEY}: source_files record missing or empty")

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
        "unpinned_evidence": unpinned,
        "scope_note_present": "remain unverified" in scope_note,
        "native_interaction": entry.get("native_interaction"),
        "responsive_routes": smoke.get("routes"),
        "source_files": source_files,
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
        for item in result.get("unpinned_evidence", []):
            print(f"{item['field']}: exists={item['exists']} path={item['path']}")
        for item in result.get("source_files", []):
            print(f"source {item['path']}: pin={item['pin']} (registered, not hard-checked)")
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
