#!/usr/bin/env python3
"""Verify the registered evidence for the adday missing-face PARTIAL.

Phase 14 slice of U-0003: of the 24 genuine_partial items classified
in docs/replica-partials-classification.md (event-148 pair in
Phase 6, main-peak in Phase 7, ui-observation in Phase 8, equipment
soul-face in Phase 9, overview visual-revision in Phase 10, overview
order in Phase 11, exile showask in Phase 12, sect-master handover
in Phase 13), this covers the first face-route item:

- native_person_adday_missing_face_route
  (PARTIAL_MODEL_ON_HASH_PINNED_PERSONSFACE_PARENT_GATES)

Read-only. It checks that the entry is still a genuine partial, that
the analysis report and analyzer it references still exist (their
current SHA-256 values are returned and locked as registration pins
by the test), that the entry's recorded analysis_report_sha256 pin
is still present (it no longer matches the report's current hash;
that drift is registered, not silently rewritten), that the report
still records the pinned personsface parent-gate addresses, that the
entry still states the beanface/randomface routes and the unresolved
limitations, and that the focused adday face tests are still present
by name. The source_hashes inside the report refer to the installed
native app binary and research-cache dumps, which are not in this
repo, so they are reported but not hard-checked. It does not change
any status and does not claim original-app parity; see
docs/replica-adday-missing-face-evidence.md.

Usage:
    python3 scripts/verify_adday_missing_face_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_person_adday_missing_face_route"
EXPECTED_PARTIAL_TOKEN = (
    "PARTIAL_MODEL_ON_HASH_PINNED_PERSONSFACE_PARENT_GATES"
)
ANALYZER = "scripts/analyze_native_event81_113_prompts.py"
PINNED_ADDRESSES = (
    "0x00B0D07C",  # current person.id personsface probe
    "0x00B0D104",  # father personsface probe
    "0x00B0D13C",  # mother personsface probe
    "0x00B0D1CC",  # father vector retrieve
    "0x00B0D1F8",  # mother vector retrieve
    "0x00B0D214",  # beanface call
    "0x00B0D278",  # child ID written to slot 0
    "0x00B0D2F0",  # raw dns.randomface call
    "0x00B0D350",  # savenewface queue
)
FOCUSED_TESTS = (
    (
        "test/game.test.mjs",
        "native adday queues a missing disciple face using beanface "
        "when both parent faces exist",
    ),
    (
        "test/game.test.mjs",
        "native adday uses raw randomface and queues it when a "
        "parent face is absent",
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

    # Referenced report/analyzer existence is hard-checked here and
    # current hashes are locked as registration pins by the test.
    references = []
    for label, rel in (
        ("analysis_report", entry.get("analysis_report")),
        ("analyzer", ANALYZER),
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

    # The entry's recorded pin is historical: it must stay present so
    # the drift against the report's current hash stays visible.
    recorded_pin = entry.get("analysis_report_sha256")
    if not isinstance(recorded_pin, str) or not recorded_pin:
        problems.append(f"{KEY}: analysis_report_sha256 pin missing")
    report_current = next(
        (r["sha256_current"] for r in references if r["field"] == "analysis_report"),
        None,
    )
    pin_matches_current = recorded_pin == report_current

    # The report must still record the pinned parent-gate addresses.
    report = {}
    report_rel = entry.get("analysis_report")
    if isinstance(report_rel, str):
        try:
            report = json.loads((root / report_rel).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{KEY}: cannot parse analysis report: {exc}")
    report_text = json.dumps(report)
    missing_addresses = [a for a in PINNED_ADDRESSES if a not in report_text]
    if missing_addresses:
        problems.append(
            "analysis report no longer records pinned addresses: "
            + ", ".join(missing_addresses)
        )

    # Entry-level routes and boundary must stay explicit.
    route_text = " ".join(
        str(entry.get(field, ""))
        for field in (
            "current_person_face_lookup",
            "parent_face_lookup",
            "beanface_path",
            "randomface_path",
        )
    )
    for phrase in (
        "0x00B0D07C",
        "0x00B0D104",
        "0x00B0D13C",
        "0x00B0D214",
        "0x00B0D350",
        "0x00B0D2F0",
        "without root.beauty",
    ):
        if phrase not in route_text:
            problems.append(f"{KEY}: route fields no longer state {phrase!r}")
    limitations = " ".join(str(item) for item in entry.get("limitations") or [])
    for phrase in (
        "Malformed vectors present under a parent key are reported unresolved",
        "Missing/null-vector queue behavior in root.loadgame remains unresolved",
        "Unity RNG stream parity",
        "flush/reload acceptance remain unverified",
    ):
        if phrase not in limitations:
            problems.append(f"{KEY}: limitations no longer state {phrase!r}")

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
        "recorded_pin": recorded_pin,
        "pin_matches_current": pin_matches_current,
        "pinned_addresses": list(PINNED_ADDRESSES),
        "missing_addresses": missing_addresses,
        "unresolved_present": "remains unresolved" in limitations,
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
        if result.get("recorded_pin"):
            print(
                "recorded pin matches current: "
                f"{result['pin_matches_current']} "
                "(drift registered, not rewritten)"
            )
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
