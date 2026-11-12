#!/usr/bin/env python3
"""Verify person.addday's rare ancient-bloodline awakening branches."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_UNITY_SHA256,
    UNITY,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-rare-awakening-analysis.json"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_DUMP_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
PERSON_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
PERSON_LAYOUT_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
LOCALIZATION_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"

PERSON_ANCHORS = {
    "age_gate": (0x00B0DB34, "CMP W8, 0xF"),
    "onevent_gate": (0x00B0DB40, "TBNZ X8, 0x0, 0xB0D37C"),
    "leave_gate": (0x00B0DB48, "TBNZ X8, 0x0, 0xB0D37C"),
    "guest_path_selector": (0x00B0D910, "B.NE 0xB0DB30"),
    "tag4_contains": (0x00B0DEA8, "BL 0xD028EC"),
    "rare_roll": (0x00B0DEB4, "BL 0x16E6848"),
    "tag4_rate_select": (0x00B0DEC8, "FCSEL D1, D10, D9, NE"),
    "strict_rare_gate": (0x00B0DED0, "B.LE 0xB0E170"),
    "mixed_root_gate": (0x00B0DED8, "CMP W8, 0x7"),
    "tag7_contains": (0x00B0DEF8, "BL 0xD028EC"),
    "event99_strict_04": (0x00B0DF18, "B.PL 0xB0E2C4"),
    "event99_set_linggen": (0x00B0DF28, "BL 0xB3F3E4"),
    "event99_range_upper_499_low": (0x00B0DF94, "MOVZ W8, 0xAE14"),
    "event99_range_upper_499_high": (0x00B0DF98, "MOVK W8, 0x409F0000"),
    "event99_root_range": (0x00B0DFA8, "BL 0x16E6724"),
    "event99_add_tag7_value": (0x00B0DFE8, "MOVZ W1, 0x7"),
    "event99_add_tag7": (0x00B0DFF0, "BL 0xB3F434"),
    "event99_id": (0x00B0E01C, "MOVZ W8, 0x63"),
    "event99_person_history": (0x00B0E02C, "BL 0xB452A4"),
    "event99_sect_person_id": (0x00B0E078, "LDUR W8, [X19 + 0x28]"),
    "event99_sect_history": (0x00B0E08C, "BL 0xB72B70"),
    "event99_refresh_book": (0x00B0E098, "BL 0xB40B9C"),
    "event99_refresh_equipment": (0x00B0E0A4, "BL 0xB3F500"),
    "event99_refresh_legacy": (0x00B0E0B0, "BL 0xB3F8A8"),
    "tag8_contains": (0x00B0E2DC, "BL 0xD028EC"),
    "event100_strict_04": (0x00B0E2FC, "B.PL 0xB0E5F8"),
    "event100_set_linggen": (0x00B0E30C, "BL 0xB3F3E4"),
    "event100_range_upper_499_low": (0x00B0E378, "MOVZ W8, 0xAE14"),
    "event100_range_upper_499_high": (0x00B0E37C, "MOVK W8, 0x409F0000"),
    "event100_root_range": (0x00B0E38C, "BL 0x16E6724"),
    "event100_add_tag8_value": (0x00B0E3CC, "MOVZ W1, 0x8"),
    "event100_add_tag8": (0x00B0E3D4, "BL 0xB3F434"),
    "event100_id": (0x00B0E400, "MOVZ W8, 0x64"),
    "event100_person_history": (0x00B0E410, "BL 0xB452A4"),
    "event100_sect_person_id": (0x00B0E45C, "LDUR W8, [X19 + 0x28]"),
    "event100_sect_history": (0x00B0E470, "BL 0xB72B70"),
    "event100_refresh_book": (0x00B0E47C, "BL 0xB40B9C"),
    "event100_refresh_equipment": (0x00B0E488, "BL 0xB3F500"),
    "event100_refresh_legacy": (0x00B0E494, "BL 0xB3F8A8"),
    "event98_set_linggen": (0x00B0E604, "BL 0xB3F3E4"),
    "event98_range_upper_799_low": (0x00B0E670, "MOVZ W8, 0xAE14"),
    "event98_range_upper_799_high": (0x00B0E674, "MOVK W8, 0x40FF0000"),
    "event98_range_lower_5": (0x00B0E67C, "FMOV S0, 5"),
    "event98_root_range": (0x00B0E684, "BL 0x16E6724"),
    "event98_id": (0x00B0E6E8, "MOVZ W8, 0x62"),
    "event98_person_history": (0x00B0E6F8, "BL 0xB452A4"),
    "event98_sect_person_id": (0x00B0E744, "LDUR W8, [X19 + 0x28]"),
    "event98_sect_history": (0x00B0E758, "BL 0xB72B70"),
    "event98_refresh_book": (0x00B0E764, "BL 0xB40B9C"),
    "event98_refresh_equipment": (0x00B0E770, "BL 0xB3F500"),
    "event98_refresh_legacy": (0x00B0E77C, "BL 0xB3F8A8"),
}

ROOT_CALLS = {
    0x00BCEBD0: "BL 0xB0CDA8",
    0x00BCEE24: "BL 0xB0CDA8",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_pinned(path: Path, expected_hash: str) -> bytes:
    data = path.read_bytes()
    actual_hash = sha256(data)
    if actual_hash != expected_hash:
        raise SystemExit(f"hash mismatch for {path}: {actual_hash}")
    return data


def instruction_map(text: str) -> dict[int, str]:
    result = {}
    for line in text.splitlines():
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line)
        if match:
            result[int(match.group(1), 16)] = match.group(2).strip()
    return result


def verify_anchors(instructions: dict[int, str], anchors: dict[str, tuple[int, str]]) -> dict[str, dict[str, str]]:
    verified = {}
    for name, (address, expected) in anchors.items():
        actual = instructions.get(address)
        if actual != expected:
            raise SystemExit(f"instruction mismatch at {address:#x} ({name}): {actual!r}")
        verified[name] = {"address": f"0x{address:08X}", "instruction": actual}
    return verified


def constant_double(binary: bytes, segments: list[tuple[int, int, int, str]], address: int, expected: float) -> dict[str, object]:
    offset = file_offset_for_va(segments, address, 8)
    value = struct.unpack_from("<d", binary, offset)[0]
    if value != expected:
        raise SystemExit(f"constant mismatch at {address:#x}: {value!r} != {expected!r}")
    return {"address": f"0x{address:08X}", "value": value, "raw_hex": binary[offset:offset + 8].hex()}


def main() -> None:
    person_raw = read_pinned(PERSON_DUMP, PERSON_DUMP_SHA256)
    root_raw = read_pinned(ROOT_DUMP, ROOT_DUMP_SHA256)
    layout_raw = read_pinned(PERSON_LAYOUT, PERSON_LAYOUT_SHA256)
    localization_raw = read_pinned(LOCALIZATION, LOCALIZATION_SHA256)
    binary = read_pinned(UNITY, EXPECTED_UNITY_SHA256)
    person_text = person_raw.decode()
    root_text = root_raw.decode()
    layout_text = layout_raw.decode()
    localization = json.loads(localization_raw)

    person_instructions = instruction_map(person_text)
    root_instructions = instruction_map(root_text)
    person_anchors = verify_anchors(person_instructions, PERSON_ANCHORS)
    root_anchors = verify_anchors(
        root_instructions,
        {f"ctoday_call_{address:08X}": (address, instruction) for address, instruction in ROOT_CALLS.items()},
    )

    fields = {
        "age": ("_age", "0x6C"),
        "pet": ("ispet", "0x78"),
        "fly": ("_fly", "0x68"),
        "linggen": ("_linggen", "0x80"),
        "tags": ("tags", "0xC0"),
        "leave": ("_leave", "0x136"),
        "onevent": ("onevent", "0x13C"),
        "guest": ("_guest", "0x158"),
    }
    for name, (field, offset) in fields.items():
        if not re.search(rf"\b{re.escape(field)};\s*//Field offset: {re.escape(offset)}\b", layout_text):
            raise SystemExit(f"person layout mismatch for {name}")

    expected_localization = {
        "eventt980": "偶入秘境，在生死關頭覺醒了上古血脈，由雜靈根變為變異天靈根",
        "eventt990": "偶入秘境，在生死關頭覺醒了上古血脈，由雜靈根成為單靈根，並獲得了無垢靈體",
        "eventt1000": "偶入秘境，在生死關頭覺醒了上古血脈，由雜靈根成了為單靈根，並馴服了秘境異火",
        "tag4": "氣運之子",
        "tag4c": "容易觸發正面的修煉事件",
    }
    for key, expected in expected_localization.items():
        if localization.get(key) != expected:
            raise SystemExit(f"localization mismatch for {key}")

    segments = macho_segments(binary)
    constants = {
        "tag4_rate": constant_double(binary, segments, 0x01A9A520, 1 / 3600),
        "base_rate": constant_double(binary, segments, 0x01A9A530, 1 / 36000),
        "outcome_rate": constant_double(binary, segments, 0x01A4EC20, 0.4),
    }
    root_ctoday = root_text.split("Method: System.Void ctoday()", 1)[1].split("Method:", 1)[0]
    if root_ctoday.count("Call person.addday, X0") != 2:
        raise SystemExit("ctoday person.addday call count changed")

    evidence = {
        "target": {
            "app": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
        },
        "source_hashes": {
            "person_isil": {"path": str(PERSON_DUMP.relative_to(PROJECT)), "sha256": sha256(person_raw)},
            "root_isil": {"path": str(ROOT_DUMP.relative_to(PROJECT)), "sha256": sha256(root_raw)},
            "person_layout": {"path": str(PERSON_LAYOUT.relative_to(PROJECT)), "sha256": sha256(layout_raw)},
            "localization": {"path": str(LOCALIZATION.relative_to(PROJECT)), "sha256": sha256(localization_raw)},
        },
        "eligibility": {
            "ctoday_person_addday_call_count": 2,
            "guest_callsite": "0x00BCEBD0",
            "non_guest_callsite": "0x00BCEE24",
            "excludes_pets": "root.ctoday checks ispet at +0x78 before either addday call",
            "non_guest_path": "root.ctoday routes guest records through 0x00BCEBD0 and non-guests through 0x00BCEE24 after root-side fly/live/leave checks",
            "guest_path": "person.addday routes guest records through the event-time branch at +0x158, before the age-gated non-guest event logic",
            "person_addday_age_minimum": 15,
            "person_addday_skips_onevent": True,
            "person_addday_skips_leave": True,
            "guest_awakening_path": "guest branch returns before the rare awakening gate",
            "field_offsets": {name: offset for name, (_field, offset) in fields.items()},
        },
        "procedure": {
            "name": "person.addday()",
            "entry": "0x00B0CDA8",
            "gate_order": [
                "Random.value is drawn after the age/onevent/leave checks",
                "tag 4 selects 1/3600; otherwise 1/36000",
                "the strict rare gate is checked before _linggen == 7",
                "if tag 7 is absent, a strict Random.value < 0.4 selects event 99",
                "otherwise, if tag 8 is absent, a second strict Random.value < 0.4 selects event 100",
                "all remaining mixed-root outcomes select event 98",
            ],
            "constants": constants,
            "tag4_effect_assessment": {
                "trait_id": 4,
                "name": localization["tag4"],
                "description": localization["tag4c"],
                "rare_awakening_gate_multiplier": 10,
                "outcomes": [98, 99, 100],
                "assessment": "inference_from_localized_help_and_hash_pinned_native_branch",
                "interpretation": "The localized help says tag 4 makes positive cultivation events easier to trigger. In person.addday, tag 4 selects a 1/3600 gate instead of 1/36000 for events 98–100, whose localized outcomes improve the mixed-root character. This is consistent with the help text; it does not prove these are the only positive cultivation events affected by tag 4 or its exclusive purpose.",
            },
            "event_outputs": {
                "98": {"linggen_id": 0, "linggen_flags_range": "Random.Range(5.0f, 7.99f), truncate to 5..7", "added_tag": None, "refresh_order": ["book", "equipment", "legacy"]},
                "99": {"linggen_id": 3, "linggen_flags_range": "Random.Range(0.0f, 4.99f), truncate to 0..4", "added_tag": 7, "refresh_order": ["book", "equipment", "legacy"]},
                "100": {"linggen_id": 3, "linggen_flags_range": "Random.Range(0.0f, 4.99f), truncate to 0..4", "added_tag": 8, "refresh_order": ["book", "equipment", "legacy"]},
            },
            "history_writes": {
                "personal_method": "person.addhistory(System.Int32[]), call target 0xB452A4",
                "sect_method": "root.addhistorya(System.Int32[]), call target 0xB72B70",
                "sect_payload": "[event ID, person.id]",
                "personal_year_header": "root.ints['year'] is the shared person.addhistory header input; event-time refresh ordering remains unverified",
            },
            "anchors": person_anchors,
        },
        "trait_localization": {
            "tag4": localization["tag4"],
            "tag4c": localization["tag4c"],
        },
        "event_localization": expected_localization,
        "prototype_status": {
            "status": "IMPLEMENTED_WITH_EXPLICIT_NATIVE_INPUT_GATES",
            "details": [
                "The prototype applies events 98–100 inside the per-person xun loop for records with a known linggen ID, tags, age, and lifecycle flags.",
                "Known root vectors rebuild in native usedanlist order; unknown book, gear, or legacy inputs retain their saved vectors.",
                "Personal and sect history records are saved with events 98–100.",
            ],
            "unity_rng_parity": False,
            "remaining_unknowns": [
                "The global Unity RNG seed/state and full call-order parity are not reproduced.",
                "The adjacent rare auto-legacy creation path and all upstream event-path conditions are not fully integrated.",
                "Controlled original-app input/output behavior has not been observed.",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "output": str(OUTPUT.relative_to(PROJECT)), "event_ids": [98, 99, 100]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
