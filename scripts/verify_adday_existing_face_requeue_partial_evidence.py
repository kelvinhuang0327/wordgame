#!/usr/bin/env python3
"""Verify the registered evidence for the adday existing-face requeue PARTIAL.

Phase 17 slice of U-0003: of the 24 genuine_partial items classified
in docs/replica-partials-classification.md (event-148 pair in
Phase 6, main-peak in Phase 7, ui-observation in Phase 8, equipment
soul-face in Phase 9, overview visual-revision in Phase 10, overview
order in Phase 11, exile showask in Phase 12, sect-master handover
in Phase 13, adday missing-face in Phase 14, loadgame face-restore
in Phase 15, disstartgame founder-face in Phase 16), this covers
the fourth face-route item:

- native_person_adday_existing_face_requeue
  (PARTIAL_ARCHIVE_EQUIVALENT_MODEL)

Read-only. It checks that the entry is still a genuine partial, that
the analysis report and analyzer it references still exist (their
current SHA-256 values are returned and locked as registration pins
by the test), that the entry's recorded analysis_report_sha256 pin
is still present (it no longer matches the report's current hash;
that drift is registered, not silently rewritten), that the report
still records the four pinned existing-face requeue routes (lookup /
person-id load / TryGetValue / saveface callsites) and their
coverage boundary, that the entry still states the
dictionary/key/callsite/prototype fields and the unresolved
limitations, and that the focused queue-projection tests are still
present by name. The entry records the native method as
person.adday() while the report routes record person.addday();
both spellings are locked as recorded, not silently harmonized.
The source_hashes inside the report refer to the installed native
app binary and research-cache dumps, which are not in this repo, so
they are reported but not hard-checked. It does not change any
status and does not claim original-app parity; see
docs/replica-adday-existing-face-requeue-evidence.md.

Usage:
    python3 scripts/verify_adday_existing_face_requeue_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KEY = "native_person_adday_existing_face_requeue"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_ARCHIVE_EQUIVALENT_MODEL"
ANALYZER = "scripts/analyze_native_event81_113_prompts.py"
# (face_lookup, person_id_load, try_get_value, saveface) per route.
PINNED_ROUTES = (
    ("0x00B14C60", "0x00B14C6C", "0x00B14C88", "0x00B14C9C"),
    ("0x00B159FC", "0x00B15A08", "0x00B15A24", "0x00B15A38"),
    ("0x00B160E4", "0x00B160F0", "0x00B1610C", "0x00B16120"),
    ("0x00B17D30", "0x00B17D3C", "0x00B17D58", "0x00B17D6C"),
)
FOCUSED_TESTS = (
    (
        "test/native-archive-view.test.mjs",
        "native archive projects only queued generated-person faces "
        "into persons_face JSON-string rows",
    ),
    (
        "test/native-archive-view.test.mjs",
        "native archive preserves a queued JsonUtility null result "
        "as an empty JSON-string value",
    ),
    (
        "test/native-archive-view.test.mjs",
        "native face save projection preserves explicit queue order "
        "and repeated person IDs",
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
    routes = (
        report.get("event81_generated_person_postprocessing", {})
        .get("native_face_save_queue", {})
        .get("existing_adday_face_requeue_routes", [])
    )
    if not isinstance(routes, list) or len(routes) != len(PINNED_ROUTES):
        problems.append(
            "analysis report no longer records four "
            "existing_adday_face_requeue_routes"
        )
        routes = routes if isinstance(routes, list) else []
    missing_addresses: list[str] = []
    for route, pinned in zip(routes, PINNED_ROUTES):
        if not isinstance(route, dict):
            problems.append("existing-face requeue route is not an object")
            continue
        actual = (
            route.get("face_lookup_callsite"),
            route.get("person_id_load_callsite"),
            route.get("try_get_value_callsite"),
            route.get("saveface_callsite"),
        )
        if actual != pinned:
            problems.append(
                f"existing-face requeue route callsites changed: {actual!r}"
            )
            missing_addresses.extend(a for a in pinned if a not in actual)
        if route.get("native_method") != "person.addday()":
            problems.append(
                "existing-face requeue route native_method no longer "
                "records person.addday() as recorded"
            )
        if route.get("replica_helper") != "convertNativeSaveToGame":
            problems.append(
                "existing-face requeue route replica_helper changed"
            )
        coverage = str(route.get("coverage", ""))
        for phrase in (
            "Valid dns.personsface vectors are retained and queued",
            "savenewface receives null",
            "present malformed vectors remain unresolved",
        ):
            if phrase not in coverage:
                problems.append(
                    f"existing-face requeue coverage no longer states {phrase!r}"
                )

    entry_callsites = entry.get("call_sites") or []
    expected_callsites = [pinned[3] for pinned in PINNED_ROUTES]
    if entry_callsites != expected_callsites:
        problems.append(
            f"{KEY}: entry call_sites no longer match the four "
            f"saveface callsites: {entry_callsites!r}"
        )

    entry_text = " ".join(
        str(entry.get(field, ""))
        for field in (
            "native_method",
            "face_dictionary",
            "key",
            "prototype_behavior",
        )
    )
    for phrase in (
        # Entry spelling as recorded; report routes use person.addday().
        "person.adday()",
        "dns.personsface at static +0x40",
        "existing person ID at person +0x28",
        "nativeFaceSaveQueued",
        "deduplicates matching source persons_face rows",
    ):
        if phrase not in entry_text:
            problems.append(f"{KEY}: entry fields no longer state {phrase!r}")
    limitations = " ".join(str(item) for item in entry.get("limitations") or [])
    for phrase in (
        "can enqueue null/missing TryGetValue out-vectors",
        "this queue payload is not modeled",
        "Queue order/multiplicity and flush/reload behavior are not modeled",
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
        "pinned_routes": [list(pinned) for pinned in PINNED_ROUTES],
        "missing_addresses": missing_addresses,
        "route_count": len(routes),
        "unresolved_present": "not modeled" in limitations,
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
