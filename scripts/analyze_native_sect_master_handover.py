#!/usr/bin/env python3
"""Pin native sect-master handover writes and the replacement-picker gates."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_calendar import decode_global_string  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
    u32,
)

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
OUTPUT = PROJECT / "research/evidence/native-sect-master-handover-analysis.json"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "person_layout": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def require_fragments(body: str, fragments: tuple[str, ...], label: str) -> None:
    missing = [fragment for fragment in fragments if fragment not in body]
    if missing:
        raise ValueError(f"{label} evidence changed; missing {missing}")


def main() -> None:
    root_bytes = ROOT_ISIL.read_bytes()
    person_bytes = PERSON_ISIL.read_bytes()
    layout_bytes = PERSON_LAYOUT.read_bytes()
    root_text = root_bytes.decode("utf-8", errors="replace")
    person_text = person_bytes.decode("utf-8", errors="replace")
    layout_text = layout_bytes.decode("utf-8", errors="replace")
    source_hashes = {
        "root_isil": sha256(root_bytes),
        "person_isil": sha256(person_bytes),
        "person_layout": sha256(layout_bytes),
    }
    if source_hashes != EXPECTED_HASHES:
        raise ValueError(f"Cpp2IL source hash mismatch: {source_hashes}")

    for field in (
        "public bool _live; //Field offset: 0x60",
        "public bool _fly; //Field offset: 0x68",
        "public int _age; //Field offset: 0x6C",
        "public bool ispet; //Field offset: 0x78",
        "public int _job; //Field offset: 0x90",
        "public bool dojob1; //Field offset: 0x135",
        "public bool _leave; //Field offset: 0x136",
        "public bool onevent; //Field offset: 0x13C",
        "public bool _guest; //Field offset: 0x158",
    ):
        if field not in layout_text:
            raise ValueError(f"person layout is missing {field!r}")

    handover = method_body(root_text, "System.Void dischoosejob1(System.Int32 n)")
    picker = method_body(root_text, "System.Void showchoosejob1()")
    live_check = method_body(root_text, "System.Boolean checklivewithonevent(System.Int32 p0n)")
    row_setter = method_body(
        root_text,
        "System.Void setjobbts(UnityEngine.Transform t1, System.Collections.Generic.Dictionary`2<System.Int32, person> dd, System.Int32 type, System.Int32 num)",
    )
    assigned_rows = method_body(root_text, "System.Void show10job(System.Int32 type0)")
    setter = method_body(person_text, "System.Void set_job(System.Int32 value)")
    require_fragments(handover, (
        "0x00BA1D50 ADDS W31, W20, 0x1",
        "0x00BA1D54 B.EQ 0xBA2088",
        "0x00BA1E1C STRB W9, [X8 + 0x135]",
        "0x00BA1E34 BL 0xB3C924",
        "0x00BA1F04 BL 0xB9E28C",
        "0x00BA1F3C BL 0xB3F40C",
        "0x00BA1F84 BL 0xB3F40C",
        "0x00BA1FB8 STRB W9, [X8 + 0x135]",
        "0x00BA1FC0 BL 0xB6C758",
        "0x00BA2028 BL 0xB452A4",
        "0x00BA2060 BL 0xB72B70",
        "0x00BA2068 BL 0xB93298",
    ), "dischoosejob1")
    require_fragments(picker, (
        "0x00B9DD50 LDR X21, [X8 + 0x30]",
        "347 Move W3, 1",
        "348 Move W4, 0",
        "349 Call root.setjobbts, X0, X1, X2, X3, X4",
    ), "showchoosejob1")
    require_fragments(row_setter, (
        "Method: System.Void setjobbts(UnityEngine.Transform t1, System.Collections.Generic.Dictionary`2<System.Int32, person> dd, System.Int32 type, System.Int32 num)",
        "096 Call root.show10job, X0, X1",
    ), "setjobbts")
    require_fragments(live_check, (
        "0x00B7A464 LDRB W8, [X19 + 0x68]",
        "0x00B7A47C BL 0xB3F0C0",
        "0x00B7A480 LDRB W8, [X19 + 0x78]",
        "0x00B7A488 LDRB W8, [X19 + 0x60]",
        "0x00B7A494 LDRB W8, [X19 + 0x136]",
        "0x00B7A49C LDRB W8, [X19 + 0x158]",
    ), "checklivewithonevent")
    if "[X19 + 0x13C]" in live_check:
        raise ValueError("checklivewithonevent now reads person.onevent; review the candidate model")
    require_fragments(assigned_rows, (
        "0x00BB4CF0 MOVZ W20, 0x0",
        "0x00BB4D20 CCMP W20, 0x1E, 0x0, GE",
        "0x00BB4D24 B.GE 0xBB5FC0",
        "0x00BB4E44 BL 0xB7A388",
        "0x00BB4E4C LDR W8, [X31 + 0x3C]",
        "0x00BB4E50 CMP W8, 0x2",
        "0x00BB4E58 LDR W8, [X22 + 0x90]",
        "0x00BB4E64 LDR W8, [X22 + 0x6C]",
        "0x00BB4E68 CMP W8, 0xF",
        "0x00BB4E6C B.LT 0xBB5B0C",
        "0x00BB5B00 ADD W20, W20, 0x1",
    ), "show10job")
    require_fragments(setter, (
        "0x00B3F40C STR W1, [X0 + 0x90]",
    ), "person.set_job")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    binary_hash = sha256(binary)
    metadata_hash = sha256(metadata)
    if binary_hash != EXPECTED_UNITY_SHA256 or metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError("UnityFramework or global-metadata.dat hash changed")
    segments = macho_segments(binary)
    literal = decode_global_string(
        binary, metadata, segments, "job1",
        (0x00BA1BA4, 0x00BA1BA8, 0, 0x01E6D6C0, "job1"),
    )
    call_targets = {
        "old_master_set_job": (0x00BA1DD0, 0x00B3F40C),
        "native_role_release": (0x00BA1F04, 0x00B9E28C),
        "new_master_set_job": (0x00BA1F84, 0x00B3F40C),
        "showjob1": (0x00BA1FC0, 0x00B6C758),
        "personal_history": (0x00BA2028, 0x00B452A4),
        "sect_history": (0x00BA2060, 0x00B72B70),
        "dayevent": (0x00BA2068, 0x00B93298),
        "replacement_picker_checklive": (0x00BB4E44, 0x00B7A388),
    }
    for label, (site, expected) in call_targets.items():
        actual = branch_target(binary, segments, site)
        if actual != expected:
            raise ValueError(f"{label} target changed at {site:#x}: {actual:#x}")

    age_words = {
        0x00BB4E64: 0xB9406EC8,
        0x00BB4E68: 0x71003D1F,
        0x00BB4E6C: 0x5400650B,
    }
    raw_words = {}
    for address, expected in age_words.items():
        word = u32(binary, file_offset_for_va(segments, address, 4))
        if word != expected:
            raise ValueError(f"age-gate instruction changed at {address:#x}: {word:#010x}")
        raw_words[f"0x{address:08X}"] = f"0x{word:08X}"

    row_limit_words = {
        0x00BB4CF0: 0x52800014,
        0x00BB4D20: 0x7A5EAA80,
        0x00BB4D24: 0x540094EA,
        0x00BB5B00: 0x11000694,
    }
    raw_row_limit_words = {}
    for address, expected in row_limit_words.items():
        word = u32(binary, file_offset_for_va(segments, address, 4))
        if word != expected:
            raise ValueError(f"row-limit instruction changed at {address:#x}: {word:#010x}")
        raw_row_limit_words[f"0x{address:08X}"] = f"0x{word:08X}"

    evidence = {
        "analysis": "native-sect-master-handover",
        "analysis_version": 3,
        "source_hashes": {
            **source_hashes,
            "UnityFramework": binary_hash,
            "global_metadata": metadata_hash,
        },
        "native_picker": {
            "method": "root.showchoosejob1",
            "candidate_dictionary": "A Dictionary<Int32, person> loaded from a static-field slot at +0x30 and passed to setjobbts; the declaring type/field identity of that slot is unresolved.",
            "setjobbts_type": 1,
            "setjobbts_num": 0,
            "row_builder": "root.setjobbts calls root.show10job(type0)",
            "eligibility_order": [
                "root.checklivewithonevent(personId)",
                "person._job == 1 is excluded only when type0 >= 2; type 1 skips this role gate",
                "person._age >= 15",
            ],
            "checklivewithonevent_fields": {
                "fly": "person._fly at +0x68 triggers person.set_live(false)",
                "rejects": ["person.ispet at +0x78", "person._live != 1 at +0x60", "person._leave at +0x136", "person._guest == 1 at +0x158"],
                "onevent": "person.onevent at +0x13C is not read by this helper",
            },
            "row_limit": {
                "maximum_rows": 30,
                "counter_register": "W20",
                "counter_init": "0x00BB4CF0",
                "limit_check": "0x00BB4D20 compares W20 with 30 and 0x00BB4D24 exits to 0x00BB5FC0 when the cap is reached",
                "accepted_row_increment": "0x00BB5B00 increments W20 after the row-building path",
                "ordering": "The row builder iterates its supplied Dictionary<Int32, person>; the dictionary's declaring field identity and runtime enumeration order are unresolved. The local model preserves game.disciples array order before applying the 30-row cap.",
            },
            "age_field": "person._age",
            "age_offset": "0x6C",
            "minimum_age": 15,
            "age_gate_addresses": ["0x00BB4E64", "0x00BB4E68", "0x00BB4E6C"],
            "work_role_gate": "show10job only rejects _job == 1 when type0 >= 2; type 1 skips that gate",
            "row_population_and_visual_parity": "eligibility gates and 30-row cap are mapped; dictionary field identity/runtime ordering, row text/layout, and original visual behavior remain unresolved",
        },
        "handover": {
            "method": "root.dischoosejob1(System.Int32 n)",
            "job1_string_literal": literal,
            "cancel_sentinel": -1,
            "cancel_branch": "0x00BA1D50 -> 0x00BA2088",
            "old_master_job_setter": "person.set_job(0)",
            "new_master_previous_role_release": "root.setjob(previousNativeJob, -1) when previousNativeJob >= 2",
            "new_master_job_setter": "person.set_job(1)",
            "native_dojob1_stores": ["0x00BA1E1C", "0x00BA1FB8"],
            "job1_dictionary_set_item": "0x00BA1E34",
            "call_targets": {
                label: {"site": f"0x{site:08X}", "target": f"0x{target:08X}"}
                for label, (site, target) in call_targets.items()
            },
        },
        "history": {
            "event_id": 139,
            "personal_history_call": "0x00BA2028",
            "sect_history_call": "0x00BA2060",
            "sect_payload_layout": [139, "selectedPersonId"],
            "dayevent_call": "0x00BA2068",
            "downstream_dayevent_effects": "unresolved",
            "personal_history_year_and_display": "unresolved",
        },
        "raw_arm64_age_gate_words": raw_words,
        "raw_arm64_row_limit_words": raw_row_limit_words,
        "limitations": [
            "Static code and metadata establish direct writes but do not establish Unity RNG or scene timing.",
            "The dictionary's static-field declaring type/identity and runtime enumeration order, row text/layout, and original picker visual behavior remain partially mapped.",
            "root.dayevent follow-up effects and personal-history year/display formatting remain unresolved.",
            "Controlled interaction with the installed original app was unavailable during this increment.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {OUTPUT.relative_to(PROJECT)}")
    print(f"PASS: pinned {len(source_hashes) + 2} inputs; verified {len(call_targets)} ARM64 call targets, age-gate words, and the 30-row cap")


if __name__ == "__main__":
    main()
