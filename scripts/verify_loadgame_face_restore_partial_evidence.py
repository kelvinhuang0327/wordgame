#!/usr/bin/env python3
"""Verify the registered evidence for the loadgame face-restore PARTIAL.

Phase 15 slice of U-0003: of the 24 genuine_partial items classified
in docs/replica-partials-classification.md (event-148 pair in
Phase 6, main-peak in Phase 7, ui-observation in Phase 8, equipment
soul-face in Phase 9, overview visual-revision in Phase 10, overview
order in Phase 11, exile showask in Phase 12, sect-master handover
in Phase 13, adday missing-face in Phase 14), this covers the
second face-route item:

- native_root_loadgame_face_restore_route
  (PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE)

Read-only. It checks that the entry is still a genuine partial, that
the analysis report and analyzer it references still exist (their
current SHA-256 values are returned and locked as registration pins
by the test), that the entry's recorded analysis_report_sha256 pin
is still present (it no longer matches the report's current hash;
that drift is registered, not silently rewritten), that the report
still records the pinned loadgame callsite addresses and the
untested-TryGetValue lookup semantics, that the entry still states
the dictionary/key/receiver fields and the unresolved limitations,
and that the focused native-save-import tests are still present by
name. The source_hashes inside the report refer to the installed
native app binary and research-cache dumps, which are not in this
repo, so they are reported but not hard-checked. It does not change
any status and does not claim original-app parity; see
docs/replica-loadgame-face-restore-evidence.md.

Usage:
    python3 scripts/verify_loadgame_face_restore_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_root_loadgame_face_restore_route"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE"
ANALYZER = "scripts/analyze_native_event81_113_prompts.py"
PINNED_ADDRESSES = (
    "0x00C07618",  # dictionary key: person ID from person +0x28
    "0x00C0762C",  # Dictionary<Int32, Int32[]>.TryGetValue
    "0x00C07630",  # guard checks X21 (dns.root0)
    "0x00C07634",  # loads the out-vector
    "0x00C07638",  # restores X0=X21 (root receiver)
    "0x00C07640",  # savenewface callsite
)
FOCUSED_TESTS = (
    (
        "test/native-save-import.test.mjs",
        "converts native people, roles, relations, equipment, books, "
        "legacies and maps losslessly where mapped",
    ),
    (
        "test/native-save-import.test.mjs",
        "native person face import rejects missing, null, and empty "
        "vectors before creating a partial game",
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
        .get("loadgame_face_restore_route", {})
    )
    if not isinstance(route, dict) or not route:
        problems.append("analysis report no longer records loadgame_face_restore_route")
        route = {}
    route_text = json.dumps(route)
    missing_addresses = [a for a in PINNED_ADDRESSES if a not in route_text]
    if missing_addresses:
        problems.append(
            "loadgame route no longer records pinned addresses: "
            + ", ".join(missing_addresses)
        )
    for phrase in (
        "dns.personsface at static +0x40",
        "dns.root0 at static +0x28",
        "The TryGetValue bool in X0 is not tested",
        "regardless of the TryGetValue bool result",
    ):
        if phrase not in route_text:
            problems.append(f"loadgame route no longer states {phrase!r}")
    if "remain unresolved" not in str(route.get("unresolved", "")):
        problems.append("loadgame route unresolved boundary no longer stated")

    entry_text = " ".join(
        str(entry.get(field, ""))
        for field in (
            "dictionary",
            "key",
            "root_receiver",
            "callsite",
            "prototype_behavior",
        )
    )
    for phrase in (
        "dns.personsface, static +0x40",
        "person +0x28",
        "dns.root0, static +0x28",
        "0x00C07640",
        "convertNativeSaveToGame",
        "nativeFaceSaveQueued",
    ):
        if phrase not in entry_text:
            problems.append(f"{KEY}: entry fields no longer state {phrase!r}")
    limitations = " ".join(str(item) for item in entry.get("limitations") or [])
    for phrase in (
        "without a visible success-result branch",
        "null/missing-key serialization is unresolved",
        "Native queue flush/reload and original-app acceptance are unverified",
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
        "unresolved_present": "unresolved" in limitations,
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
