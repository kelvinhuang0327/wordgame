#!/usr/bin/env python3
"""Verify the registered evidence for the UI-observation genuine PARTIAL.

Phase 8 slice of U-0003: of the 24 genuine_partial items classified in
docs/replica-partials-classification.md (event-148 pair covered in
Phase 6, main-peak in Phase 7), this covers the UI/visual item whose
three in-repo evidence files are present with matching SHA-256 pins:

- native_ui_observation_20261029   (PARTIAL_UI_COVERAGE)

Read-only. It checks that the entry is still a genuine partial with
the money-trend-arrow caller still unresolved, that the evidence
bundle / analysis / screenshot files it references still exist and
every recorded SHA-256 pin still matches the current file (a mismatch
is a failure, not registered drift, because all three pins matched at
registration time), that entry, analysis and bundle agree on the
evidence_id, operation, target version/build/architecture and the
external binary pins (those binaries are not in this repo, so only
cross-record consistency is checked, not file hashes), that the
limitations sections are still present, and that the focused
showfloats sidebar test is still present by name. It does not change
any status and does not claim original-app equivalence; see
docs/replica-ui-observation-evidence.md.

Usage:
    python3 scripts/verify_ui_observation_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_ui_observation_20261029"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_UI_COVERAGE"
EXPECTED_UNRESOLVED_TOKEN = "MONEY_TREND_ARROW_CALLER_UNRESOLVED"
EVIDENCE_FIELDS = (
    ("evidence_bundle", "evidence_bundle_sha256"),
    ("analysis", "analysis_sha256"),
)
FOCUSED_TESTS = (
    (
        "test/ui.test.mjs",
        "status sidebar uses native showfloats formatting for money "
        "and people ledgers",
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


def load_json(path: Path, problems: list[str], label: str) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        problems.append(f"{label} is not parseable JSON: {exc}")
        return None
    if not isinstance(data, dict):
        problems.append(f"{label} is not a JSON object")
        return None
    return data


def collect(root: Path) -> dict:
    problems: list[str] = []
    evidence_path = root / "replica-unknowns.md"
    data = load_json(evidence_path, problems, str(evidence_path))
    if data is None:
        return {"ok": False, "problems": problems}

    entry = data.get(KEY)
    if not isinstance(entry, dict):
        return {"ok": False, "problems": [f"{KEY}: entry missing or not an object"]}

    status = str(entry.get("status", ""))
    tokens = [t.strip() for t in status.split(";") if t.strip()]
    partial_tokens = [t for t in tokens if "PARTIAL" in t]
    if EXPECTED_PARTIAL_TOKEN not in partial_tokens:
        problems.append(f"{KEY}: status no longer contains {EXPECTED_PARTIAL_TOKEN}")
    if EXPECTED_UNRESOLVED_TOKEN not in tokens:
        problems.append(
            f"{KEY}: status no longer contains {EXPECTED_UNRESOLVED_TOKEN}; "
            "re-register before claiming it resolved"
        )
    if not entry.get("limitations"):
        problems.append(f"{KEY}: entry limitations missing or empty")

    # All three in-repo evidence pins matched at registration; any
    # drift means an evidence file changed without re-registration.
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

    screenshot = entry.get("screenshot") or {}
    shot_rel = screenshot.get("path")
    shot_current = sha256_of(root / shot_rel) if shot_rel else None
    shot_state = pin_state(screenshot.get("sha256"), shot_current)
    if shot_state != "match":
        problems.append(f"{KEY}: screenshot pin is {shot_state}, expected match")
    if (screenshot.get("width"), screenshot.get("height")) != (1060, 773):
        problems.append(f"{KEY}: screenshot dimensions changed: {screenshot}")
    evidence.append(
        {
            "field": "screenshot",
            "path": shot_rel,
            "exists": shot_current is not None,
            "sha256_recorded": screenshot.get("sha256"),
            "sha256_current": shot_current,
            "pin": shot_state,
        }
    )

    # Cross-record consistency: entry, analysis and bundle must agree
    # on identity and on the external binary pins. The binaries
    # themselves are not in this repo and are not hashed here.
    analysis = None
    analysis_rel = entry.get("analysis")
    if analysis_rel and (root / analysis_rel).is_file():
        analysis = load_json(root / analysis_rel, problems, "analysis")
    analysis_has_limitations = bool(analysis and analysis.get("limitations"))
    if analysis is not None:
        if not analysis_has_limitations:
            problems.append("analysis limitations section missing or empty")
        if analysis.get("evidence_id") != entry.get("evidence_id"):
            problems.append("analysis evidence_id differs from entry")
        if analysis.get("operation") != entry.get("operation"):
            problems.append("analysis operation differs from entry")
        target = analysis.get("target") or {}
        for entry_field, target_field in (
            ("target_version", "version"),
            ("target_build", "build"),
            ("target_architecture", "architecture"),
            ("unityframework_sha256", "unityframework_sha256"),
            ("main_executable_sha256", "main_executable_sha256"),
        ):
            if entry.get(entry_field) != target.get(target_field):
                problems.append(
                    f"analysis target {target_field} differs from entry {entry_field}"
                )
        analysis_shot = analysis.get("screenshot") or {}
        if analysis_shot.get("sha256") != screenshot.get("sha256"):
            problems.append("analysis screenshot pin differs from entry")

    bundle_evidence_id = None
    bundle_rel = entry.get("evidence_bundle")
    if bundle_rel and (root / bundle_rel).is_file():
        bundle = load_json(root / bundle_rel, problems, "evidence bundle")
        if bundle is not None:
            records = bundle.get("records") or []
            if records and isinstance(records[0], dict):
                bundle_evidence_id = records[0].get("evidence_id")
            if bundle_evidence_id != entry.get("evidence_id"):
                problems.append("bundle records[0] evidence_id differs from entry")
            artifacts = bundle.get("artifacts") or []
            digests = [
                (a.get("digest") or {}).get("sha256")
                for a in artifacts
                if isinstance(a, dict)
            ]
            if entry.get("main_executable_sha256") not in digests:
                problems.append(
                    "bundle artifacts do not carry the entry main_executable pin"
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
        "evidence_id": entry.get("evidence_id"),
        "evidence": evidence,
        "analysis_has_limitations": analysis_has_limitations,
        "bundle_evidence_id": bundle_evidence_id,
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
