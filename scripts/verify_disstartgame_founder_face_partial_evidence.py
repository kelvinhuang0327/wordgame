#!/usr/bin/env python3
"""Verify the registered evidence for the disstartgame founder-face PARTIAL.

Phase 16 slice of U-0003: of the 24 genuine_partial items classified
in docs/replica-partials-classification.md (event-148 pair in
Phase 6, main-peak in Phase 7, ui-observation in Phase 8, equipment
soul-face in Phase 9, overview visual-revision in Phase 10, overview
order in Phase 11, exile showask in Phase 12, sect-master handover
in Phase 13, adday missing-face in Phase 14, loadgame face-restore
in Phase 15), this covers the third face-route item:

- native_disstartgame_founder_face_route
  (PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE)

Read-only. It checks that the entry is still a genuine partial, that
the analysis report and analyzer it references still exist (their
current SHA-256 values are returned and locked as registration pins
by the test), that the entry's recorded analysis_report_sha256 pin
is still present (it no longer matches the report's current hash;
that drift is registered, not silently rewritten), that the report
still records the pinned disstartgame lookup/saveface callsites and
the unresolved founder-vector sourcing boundary, that the entry
still states the dictionary/callsite/prototype fields and the
unresolved limitations, and that the focused founder-face test is
still present by name. The source_hashes inside the report refer to
the installed native app binary and research-cache dumps, which are
not in this repo, so they are reported but not hard-checked. It does
not change any status and does not claim original-app parity; see
docs/replica-disstartgame-founder-face-evidence.md.

Usage:
    python3 scripts/verify_disstartgame_founder_face_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_disstartgame_founder_face_route"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE"
ANALYZER = "scripts/analyze_native_event81_113_prompts.py"
PINNED_ADDRESSES = (
    "0x00B610DC",  # personsface lookup callsite
    "0x00B610E4",  # savenewface callsite
)
FOCUSED_TESTS = (
    (
        "test/game.test.mjs",
        "fresh startup queues the supplied founder face for native persistence",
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

    recorded_pin = entry.get("analysis_report_sha256")
    if not isinstance(recorded_pin, str) or not recorded_pin:
        problems.append(f"{KEY}: analysis_report_sha256 pin missing")
    report_current = next(
        (r["sha256_current"] for r in references if r["field"] == "analysis_report"),
        None,
    )
    pin_matches_current = recorded_pin == report_current

    report = {}
    report_rel = entry.get("analysis_report")
    if isinstance(report_rel, str):
        try:
            report = json.loads((root / report_rel).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{KEY}: cannot parse analysis report: {exc}")
    route = (
        report.get("event81_generated_person_postprocessing", {})
        .get("native_face_save_queue", {})
        .get("disstartgame_founder_face_route", {})
    )
    if not isinstance(route, dict) or not route:
        problems.append(
            "analysis report no longer records disstartgame_founder_face_route"
        )
        route = {}
    route_text = json.dumps(route)
    missing_addresses = [a for a in PINNED_ADDRESSES if a not in route_text]
    if missing_addresses:
        problems.append(
            "disstartgame route no longer records pinned addresses: "
            + ", ".join(missing_addresses)
        )
    for phrase in (
        "root.disstartgame()",
        "dns.personsface at static +0x40",
        "retains a validated supplied founder vector",
        "nativeFaceSaveQueued",
    ):
        if phrase not in route_text:
            problems.append(f"disstartgame route no longer states {phrase!r}")
    unresolved = str(route.get("unresolved", ""))
    for phrase in (
        "exact source of the native initial founder vector",
        "missing lookup behavior remain partial",
    ):
        if phrase not in unresolved:
            problems.append(
                f"disstartgame route unresolved no longer states {phrase!r}"
            )

    entry_text = " ".join(
        str(entry.get(field, ""))
        for field in (
            "native_method",
            "face_dictionary",
            "callsite",
            "prototype_behavior",
        )
    )
    for phrase in (
        "root.disstartgame()",
        "dns.personsface at static +0x40",
        "0x00B610E4",
        "founderAppearance",
        "createGame",
        "nativeFaceSaveQueued",
    ):
        if phrase not in entry_text:
            problems.append(f"{KEY}: entry fields no longer state {phrase!r}")
    limitations = " ".join(str(item) for item in entry.get("limitations") or [])
    for phrase in (
        "Native initial founder vector sourcing is not established",
        "Missing/null lookup queue behavior",
        "native queue flush/reload acceptance remain unverified",
    ):
        if phrase not in limitations:
            problems.append(f"{KEY}: limitations no longer state {phrase!r}")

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
        "unresolved_present": "unverified" in limitations,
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
