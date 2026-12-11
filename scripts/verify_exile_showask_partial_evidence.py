#!/usr/bin/env python3
"""Verify the registered evidence for the exile showask PARTIAL.

Phase 12 slice of U-0003: of the 24 genuine_partial items classified
in docs/replica-partials-classification.md (event-148 pair in
Phase 6, main-peak in Phase 7, ui-observation in Phase 8, equipment
soul-face in Phase 9, overview visual-revision in Phase 10, overview
order in Phase 11), this covers the UI/visual item whose recorded
screenshot SHA-256 pin still matches the current file:

- native_exile_shared_showask_ui_observation_20261029
  (PARTIAL_EXILE_SPECIFIC_LIVE_BEHAVIOR)

Read-only. It checks that the entry is still a genuine partial, that
the shared-showask screenshot pin still matches, that the source
report and exile-linkage evidence it references still exist (their
current SHA-256 values are returned and locked as registration pins
by the test, since the entry itself records no pin for them), that
the recorded observation scope and limitations still state what was
not observed, and that the focused expulsion tests are still present
by name. The recorded UnityFramework pin refers to the installed
native app binary, which is not in this repo, so it is reported but
not hard-checked. It does not change any status and does not claim
exile-specific live behavior parity; see
docs/replica-exile-showask-evidence.md.

Usage:
    python3 scripts/verify_exile_showask_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_exile_shared_showask_ui_observation_20261029"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_EXILE_SPECIFIC_LIVE_BEHAVIOR"
EXPECTED_VISIBLE_CONTROLS = ["是", "否"]
EXPECTED_COUNTDOWN_SAMPLE = 34
EXPECTED_LOCALIZED_PROMPT = "確定要將此人逐出師門嗎？"
FOCUSED_TESTS = (
    (
        "test/game.test.mjs",
        "expulsion applies the recovered leave, guest, equipment, "
        "and work-state effects",
    ),
    (
        "test/game.test.mjs",
        "expulsion preserves equipped references and effect vectors "
        "after leavec0 changes ownership",
    ),
    (
        "test/game.test.mjs",
        "native expulsion applies five-point feel changes only to "
        "known eligible relation targets",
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

    observation = entry.get("native_observation") or {}
    linkage = entry.get("exile_linkage") or {}
    comparison = entry.get("prototype_comparison") or {}

    # The screenshot pin matched at registration; any drift means the
    # evidence capture changed without re-registration.
    shot_rel = observation.get("screenshot")
    shot_current = (
        sha256_of(root / shot_rel) if isinstance(shot_rel, str) else None
    )
    shot_state = pin_state(observation.get("screenshot_sha256"), shot_current)
    if shot_state != "match":
        problems.append(
            f"{KEY}: screenshot pin is {shot_state}, expected match"
        )
    screenshot = {
        "field": "screenshot",
        "path": shot_rel,
        "exists": shot_current is not None,
        "sha256_recorded": observation.get("screenshot_sha256"),
        "sha256_current": shot_current,
        "pin": shot_state,
    }

    # Referenced reports carry no pin in the entry; existence is
    # hard-checked here and current hashes are locked as registration
    # pins by the test.
    references = []
    for label, rel in (
        ("source_report", observation.get("source_report")),
        ("exile_linkage_evidence", linkage.get("evidence")),
    ):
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

    # The unresolved boundary must stay explicit in the entry itself:
    # the captured prompt was not the exile prompt and no native
    # dialog control was pressed.
    scope = str(observation.get("scope", ""))
    for phrase in ("not the exile prompt", "No native dialog control was pressed"):
        if phrase not in scope:
            problems.append(f"{KEY}: scope no longer states {phrase!r}")
    inference = str(linkage.get("inference", ""))
    if "not triggered" not in inference:
        problems.append(f"{KEY}: inference no longer states the exile prompt was not triggered")
    limitations = " ".join(str(item) for item in entry.get("limitations") or [])
    for phrase in (
        "live exile button was not activated",
        "Pixel-level matching",
        "remain unverified",
    ):
        if phrase not in limitations:
            problems.append(f"{KEY}: limitations no longer state {phrase!r}")
    if observation.get("visible_controls") != EXPECTED_VISIBLE_CONTROLS:
        problems.append("visible_controls differs from the recorded Yes/No controls")
    if observation.get("remaining_countdown_sample_seconds") != EXPECTED_COUNTDOWN_SAMPLE:
        problems.append("countdown sample differs from the recorded 34-second sample")
    if linkage.get("localized_prompt") != EXPECTED_LOCALIZED_PROMPT:
        problems.append("localized_prompt differs from the recorded askexile prompt")
    if comparison.get("code_change_this_increment") is not False:
        problems.append("prototype_comparison no longer records an evidence-only increment")
    if "not a pixel-diff" not in str(comparison.get("visual_review", "")):
        problems.append("visual_review no longer states it is not a pixel-diff measurement")

    # Installed-app binary pin: reported only, never a hard check,
    # because the binary is not part of this repository.
    target = entry.get("target") or {}
    unityframework = {
        "sha256_recorded": target.get("unityframework_sha256"),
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
        "screenshot": screenshot,
        "references": references,
        "scope_present": (
            "not the exile prompt" in scope
            and "No native dialog control was pressed" in scope
        ),
        "visible_controls": observation.get("visible_controls"),
        "remaining_countdown_sample_seconds": observation.get(
            "remaining_countdown_sample_seconds"
        ),
        "localized_prompt": linkage.get("localized_prompt"),
        "unityframework": unityframework,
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
        if result.get("screenshot"):
            shot = result["screenshot"]
            print(f"screenshot: pin={shot['pin']} path={shot['path']}")
        for item in result.get("references", []):
            print(f"{item['field']}: exists={item['exists']} path={item['path']}")
        if result.get("unityframework"):
            print(
                "unityframework pin: external_not_in_repo "
                "(registered, not hard-checked)"
            )
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
