#!/usr/bin/env python3
"""Verify the registered evidence for the equipment soul-face PARTIAL.

Phase 9 slice of U-0003: of the 24 genuine_partial items classified in
docs/replica-partials-classification.md (event-148 pair in Phase 6,
main-peak in Phase 7, ui-observation in Phase 8), this covers the
UI/visual item whose analysis report pin still matches the in-repo
file:

- native_equipment_soul_face_display   (PARTIAL_VISUAL_PARITY)

Read-only. It checks that the entry is still a genuine partial with
pixel parity still listed as remaining, that the recorded
report_sha256 still matches the current report file (a mismatch is a
failure, because the pin matched at registration time), that the
report still records its hash-pinned status, partially-modeled
prototype and known limits, that its seven raw slices are internally
consistent (lengths and nested copies), and that the
current-installed-save summary in the entry still agrees with its
evidence file. The report's historical ``sources`` pins for in-repo
files are reported (match/drift/missing) but not hard-checked: those
files legitimately evolved after the 2026-10-29 analysis. It does
not change any status and does not claim original-app or pixel
equivalence; see docs/replica-equipment-soul-face-evidence.md.

Usage:
    python3 scripts/verify_equipment_soul_face_partial_evidence.py [--json] [--root DIR]

Exit code 0 when every check passes; 1 otherwise.
Standard library only; no network access; never writes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

KEY = "native_equipment_soul_face_display"
EXPECTED_PARTIAL_TOKEN = "PARTIAL_VISUAL_PARITY"
EXPECTED_REPORT_STATUS = "PASS_HASH_PINNED_SOUL_FACE_GENERATION_AND_QUEUE"
FOCUSED_TESTS = (
    (
        "test/game.test.mjs",
        "dns.randomsoulface maps its selector code separately from "
        "the category-indexed save queue",
    ),
    (
        "test/ui.test.mjs",
        "equipment library previews only a mapped native soul face "
        "and closes the portrait dialog",
    ),
)
# Nested raw_slice locations that must agree with report["raw_slices"].
NESTED_SLICES = (
    ("dns.randomsoulface", ("dns_randomsoulface", "raw_slice")),
    ("person.addday.soul_face_branch", ("person_addday_completion", "raw_slice")),
    ("root.savenewequipface", ("native_save_queue", "raw_slice")),
    ("Dictionary`2.set_Item", ("runtime_face_dictionary", "raw_slice")),
    (
        "faceCamera.creatface.slot9_cloth_guard",
        (
            "equipment_detail_renderer_bridge",
            "native_renderer_slot9_guard",
            "raw_slice",
        ),
    ),
    (
        "faceCamera.creatface.base_cloth_assignment",
        (
            "equipment_detail_renderer_bridge",
            "native_renderer_slot9_sprite_guard",
            "separate_base_cloth_assignment_path",
        ),
    ),
    (
        "faceCamera.creatface.slot9_sprite_guard",
        (
            "equipment_detail_renderer_bridge",
            "native_renderer_slot9_sprite_guard",
            "slot9_guard",
        ),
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


def dig(data: dict, keys: tuple[str, ...]) -> object:
    node: object = data
    for key in keys:
        if not isinstance(node, dict):
            return None
        node = node.get(key)
    return node


def collect(root: Path) -> dict:
    problems: list[str] = []
    data = load_json(root / "replica-unknowns.md", problems, "replica-unknowns.md")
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
    if "pixel parity" not in str(entry.get("remaining", "")):
        problems.append(
            f"{KEY}: remaining no longer lists pixel parity; "
            "re-register before claiming it resolved"
        )

    # The report pin matched at registration; drift means the report
    # changed without re-registration.
    report_rel = entry.get("report")
    report_current = sha256_of(root / report_rel) if report_rel else None
    report_state = pin_state(entry.get("report_sha256"), report_current)
    if report_state != "match":
        problems.append(f"{KEY}: report pin is {report_state}, expected match")
    evidence = [
        {
            "field": "report",
            "path": report_rel,
            "exists": report_current is not None,
            "sha256_recorded": entry.get("report_sha256"),
            "sha256_current": report_current,
            "pin": report_state,
        }
    ]

    report = None
    if report_rel and (root / report_rel).is_file():
        report = load_json(root / report_rel, problems, "report")
    raw_slices: list[dict] = []
    source_pins: list[dict] = []
    known_limits_count = 0
    if report is not None:
        if report.get("status") != EXPECTED_REPORT_STATUS:
            problems.append(f"report status changed: {report.get('status')}")
        if dig(report, ("prototype", "status")) != "PARTIALLY_MODELED":
            problems.append("report prototype status is no longer PARTIALLY_MODELED")
        known_limits = report.get("known_limits") or []
        known_limits_count = len(known_limits)
        if not known_limits:
            problems.append("report known_limits missing or empty")

        slices = report.get("raw_slices") or {}
        for name, nested_keys in NESTED_SLICES:
            sl = slices.get(name)
            if not isinstance(sl, dict):
                problems.append(f"raw_slices missing {name}")
                continue
            sha = str(sl.get("sha256", ""))
            if not re.fullmatch(r"[0-9a-f]{64}", sha):
                problems.append(f"raw slice {name} sha256 is not a hex digest")
            try:
                length_ok = (
                    int(str(sl["end_exclusive"]), 16) - int(str(sl["start"]), 16)
                    == sl["length"]
                )
            except (KeyError, TypeError, ValueError):
                length_ok = False
            if not length_ok:
                problems.append(f"raw slice {name} length disagrees with its range")
            nested = dig(report, nested_keys)
            nested_sha = nested.get("sha256") if isinstance(nested, dict) else None
            if nested_sha != sha:
                problems.append(f"nested raw slice for {name} differs from raw_slices")
            raw_slices.append(
                {"name": name, "sha256": sha, "length": sl.get("length"),
                 "length_ok": length_ok, "nested_match": nested_sha == sha}
            )

        # Historical source pins: report state, do not hard-fail on
        # drift of files that evolved after the analysis.
        for source in report.get("sources") or []:
            if not isinstance(source, dict):
                continue
            rel = source.get("path")
            if not rel or not (root / rel).is_file():
                continue
            source_pins.append(
                {
                    "path": rel,
                    "sha256_recorded": source.get("sha256"),
                    "sha256_current": sha256_of(root / rel),
                    "pin": pin_state(source.get("sha256"), sha256_of(root / rel)),
                }
            )

    # Current-installed-save summary must still agree with its file.
    save = entry.get("current_installed_save") or {}
    save_rel = save.get("evidence")
    save_current = sha256_of(root / save_rel) if save_rel else None
    evidence.append(
        {
            "field": "current_installed_save_evidence",
            "path": save_rel,
            "exists": save_current is not None,
            "sha256_recorded": None,
            "sha256_current": save_current,
            "pin": "unrecorded" if save_current else "missing_file",
        }
    )
    if save_current is None:
        problems.append(f"{KEY}: current_installed_save evidence file missing")
    elif save_rel:
        save_doc = load_json(root / save_rel, problems, "current installed save")
        if save_doc is not None:
            faces = save_doc.get("native_equipment_faces") or {}
            pairs = (
                ("status", save.get("status"), save_doc.get("status")),
                ("http_status", save.get("http_status"), save_doc.get("http_status")),
                ("checked_at", save.get("checked_at"), save_doc.get("checked_at")),
                ("people_imported", save.get("people_imported"),
                 save_doc.get("people_imported")),
                ("equipment_imported", save.get("equipment_imported"),
                 save_doc.get("equipment_imported")),
                ("equipment_available", save.get("equipment_available"),
                 save_doc.get("equipment_available")),
                ("equipment_face_rows", save.get("equipment_face_rows"),
                 faces.get("records_available")),
                ("equipment_face_vectors_imported",
                 save.get("equipment_face_vectors_imported"),
                 faces.get("unique_vectors_imported")),
                ("equipment_face_duplicate_rows_collapsed",
                 save.get("equipment_face_duplicate_rows_collapsed"),
                 faces.get("duplicate_rows_collapsed")),
                ("equipment_face_conflicts", save.get("equipment_face_conflicts"),
                 faces.get("conflicting_ids_skipped")),
                ("equipment_face_orphans", save.get("equipment_face_orphans"),
                 faces.get("orphan_rows_skipped")),
                ("equipment_face_invalid_rows",
                 save.get("equipment_face_invalid_rows"),
                 faces.get("invalid_rows_skipped")),
                ("archive_records", save.get("archive_records"),
                 save_doc.get("archive_record_count")),
            )
            for field, entry_value, doc_value in pairs:
                if entry_value != doc_value:
                    problems.append(
                        f"current_installed_save {field} differs from evidence file"
                    )
            if not save_doc.get("limitations"):
                problems.append("current installed save limitations missing or empty")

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
        "evidence": evidence,
        "raw_slices": raw_slices,
        "source_pins": source_pins,
        "known_limits_count": known_limits_count,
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
        for item in result.get("source_pins", []):
            print(f"source {item['path']}: pin={item['pin']} (historical)")
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
