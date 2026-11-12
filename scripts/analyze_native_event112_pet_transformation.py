#!/usr/bin/env python3
"""Pin the event-112 pet-transformation writer and personal-history branch."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from analyze_native_person_history_formatter import decode_halfword
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
PERSONAL_FORMATTER = PROJECT / "research/evidence/native-person-history-formatter-analysis.json"
TOKEN_RESOLUTION = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-event112-pet-transformation-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    RESOURCE_EXPORT: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_hash(path: Path, expected: str) -> str:
    actual = sha256(path)
    if actual != expected:
        raise ValueError(f"pinned source hash changed for {path}: {actual}")
    return actual


def require_anchors(source: str, anchors: tuple[str, ...], label: str) -> None:
    missing = [anchor for anchor in anchors if anchor not in source]
    if missing:
        raise ValueError(f"{label} instruction anchors changed: {missing}")


def main() -> None:
    source_hashes = {
        str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): require_hash(path, digest)
        for path, digest in EXPECTED_HASHES.items()
    }
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    person = PERSON_ISIL.read_text(encoding="utf-8")
    infohistory = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    history = HISTORY_ISIL.read_text(encoding="utf-8")
    resources = json.loads(RESOURCE_EXPORT.read_text(encoding="utf-8"))
    personal_formatter = json.loads(PERSONAL_FORMATTER.read_text(encoding="utf-8"))
    token_resolution = json.loads(TOKEN_RESOLUTION.read_text(encoding="utf-8"))

    if resources.get("eventt1120") != "的靈寵成功化形為":
        raise ValueError("pinned eventt1120 text changed")
    if personal_formatter.get("status") != "PASS_HASH_PINNED_PERSONAL_HISTORY_FORMATTER_AND_EVENT_TEXT_KEYS":
        raise ValueError("base personal-history formatter report is not hash-pinned")
    if token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION":
        raise ValueError("native name-token resolver report is not hash-pinned")

    # person.adday's pet-age gate enters this writer before its event-113 draw.
    producer_anchors = (
        "0x00B1E1B4 MOV X0, X19",
        "0x00B1E1B8 MOVZ W1, 0x1",
        "0x00B1E1C0 BL 0xB40178",
        "0x00B1E1D0 MOVZ W1, 0x4",
        "0x00B1E1F0 STR W9, [X1 + 0x24]",
        "0x00B1E1FC LDUR W9, [X19 + 0x28]",
        "0x00B1E200 STR W9, [X1 + 0x28]",
        "0x00B1E20C LDR W8, [X19 + 0xDC]",
        "0x00B1E210 STR W8, [X1 + 0x2C]",
        "0x00B1E21C BL 0xB452A4",
        "0x00B1E240 MOVZ W1, 0x3",
        "0x00B1E258 MOVZ W9, 0x70",
        "0x00B1E268 LDUR W9, [X19 + 0x28]",
        "0x00B1E26C STR W9, [X1 + 0x24]",
        "0x00B1E278 LDR W8, [X19 + 0xDC]",
        "0x00B1E27C STR W8, [X1 + 0x28]",
        "0x00B1E28C BL 0xB72B70",
    )
    require_anchors(person, producer_anchors, "person.adday event112 writer")
    for call_site, expected_target in (
        (0x00B1E1C0, 0x00B40178),
        (0x00B1E21C, 0x00B452A4),
        (0x00B1E28C, 0x00B72B70),
    ):
        if branch_target(binary, segments, call_site) != expected_target:
            raise ValueError(f"event112 writer call changed at {call_site:#x}")

    # infohistory.re dispatches event 112 through the 78..142 table.
    table = add_target(binary, 0x00AF89D0, 10, adrp_target(binary, 0x00AF89CC, 10))
    if table != 0x001A9A452:
        raise ValueError(f"personal-history second dispatch table changed: {table:#x}")
    entry = table + (112 - 78) * 2
    halfword = decode_halfword(binary, segments, entry)
    target = 0x00AF89E4 + (halfword << 2)
    if (entry, halfword, target) != (0x001A9A496, 0x1850, 0x00AFEB24):
        raise ValueError(f"event112 personal formatter dispatch changed: {entry:#x}, {halfword:#x}, {target:#x}")

    # Sect history.re has a separate high-range jump table for IDs 67..135.
    # The low-range 0..66 switch cannot be indexed with event 112.
    require_anchors(history, (
        "0x00AD1CFC CMP W8, 0x42",
        "0x00AD1D00 B.HI 0xAD93E0",
        "0x00AD93E0 SUB W9, W8, 0x43",
        "0x00AD93E4 CMP W9, 0x44",
        "0x00AD93E8 B.HI 0xAE1B74",
        "0x00AD93EC ADRP X10, 0xFC0000",
        "0x00AD93F0 ADD X10, X10, 0xFC6",
        "0x00AD93F4 ADR X11, 0x10",
        "0x00AD93F8 LDRH W12, [X10, X9, LSL #1]",
        "0x00AD93FC ADD X11, X11, X12, 0x2, LSL",
        "0x00AD9400 BR X11",
        "0x00ADC698 ADRP X8, 0x1358000",
        "0x00ADC6A4 MOVZ W1, 0x4",
        "0x00ADC6EC BL 0xCC027C",
        "0x00ADC73C BL 0xE00B40",
        "0x00ADC750 BL 0x9465BC",
        "0x00ADC760 ADD X0, X24, 0x24",
        "0x00ADC780 BL 0xDF466C",
        "0x00ADC790 BL 0x9465BC",
        "0x00ADC7A4 ADRP X8, 0x138F000",
        "0x00ADC7B8 BL 0xCC027C",
        "0x00ADC7C8 BL 0x9465BC",
        "0x00ADC7D8 ADD X0, X24, 0x28",
        "0x00ADC7F0 BL 0xDF466C",
        "0x00ADC800 BL 0x9465BC",
    ), "history.re high-range event dispatch")
    sect_table = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    sect_entry = sect_table + (112 - 0x43) * 2
    sect_halfword = decode_halfword(binary, segments, sect_entry)
    sect_target = 0x00AD9404 + (sect_halfword << 2)
    if sect_table != 0x01A99FC6:
        raise ValueError(f"event112 sect dispatch table changed: {sect_table:#x}")
    if (sect_table, sect_entry, sect_halfword, sect_target) != (
        0x01A99FC6, 0x01A9A020, 0x0CA5, 0x00ADC698
    ):
        raise ValueError(
            f"event112 sect dispatch changed: table={sect_table:#x}, entry={sect_entry:#x}, "
            f"halfword={sect_halfword:#x}, target={sect_target:#x}"
        )
    for event_id, expected_target in ((110, 0x00ADB2EC), (111, 0x00ADB0D0)):
        entry_for_known_event = sect_table + (event_id - 0x43) * 2
        halfword_for_known_event = decode_halfword(binary, segments, entry_for_known_event)
        mapped_target = 0x00AD9404 + (halfword_for_known_event << 2)
        if mapped_target != expected_target:
            raise ValueError(
                f"high-range sect table coordinate cross-check failed for event {event_id}: "
                f"{mapped_target:#x} != {expected_target:#x}"
            )
    for call_site, expected_target in (
        (0x00ADC6A8, 0x00A549C4),
        (0x00ADC6EC, 0x00CC027C),
        (0x00ADC6FC, 0x00F5955C),
        (0x00ADC728, 0x00CC027C),
        (0x00ADC73C, 0x00E00B40),
        (0x00ADC750, 0x009465BC),
        (0x00ADC768, 0x00F5955C),
        (0x00ADC780, 0x00DF466C),
        (0x00ADC790, 0x009465BC),
        (0x00ADC7B8, 0x00CC027C),
        (0x00ADC7C8, 0x009465BC),
        (0x00ADC7E0, 0x00F5955C),
        (0x00ADC7F0, 0x00DF466C),
        (0x00ADC800, 0x009465BC),
    ):
        if branch_target(binary, segments, call_site) != expected_target:
            raise ValueError(f"event112 sect formatter call changed at {call_site:#x}")

    formatter_anchors = (
        "0x00AFEB30 MOVZ W1, 0x4",
        "0x00AFEB34 BL 0xA549C4",
        "0x00AFEB64 ADRP X8, 0x136C000",
        "0x00AFEB68 ADD X8, X8, 0xF30",
        "0x00AFEB80 BL 0xCC027C",
        "0x00AFEB90 ADD X0, X19, 0x20",
        "0x00AFEBB0 ADRP X8, 0x136C000",
        "0x00AFEBB4 ADD X8, X8, 0xF40",
        "0x00AFEBC4 BL 0xCC027C",
        "0x00AFEBD8 BL 0xE00B40",
        "0x00AFEBEC BL 0x9465BC",
        "0x00AFEBFC ADD X0, X19, 0x28",
        "0x00AFEC1C BL 0xDF466C",
        "0x00AFEC2C BL 0x9465BC",
        "0x00AFEC40 ADRP X8, 0x136D000",
        "0x00AFEC44 ADD X8, X8, 0x38",
        "0x00AFEC54 BL 0xCC027C",
        "0x00AFEC64 BL 0x9465BC",
        "0x00AFEC74 ADD X0, X19, 0x2C",
        "0x00AFEC8C BL 0xDF466C",
        "0x00AFEC9C BL 0x9465BC",
    )
    require_anchors(infohistory, formatter_anchors, "infohistory.re event112 formatter")
    for call_site, expected_target in (
        (0x00AFEB34, 0x00A549C4),
        (0x00AFEB80, 0x00CC027C),
        (0x00AFEBD8, 0x00E00B40),
        (0x00AFEBEC, 0x009465BC),
        (0x00AFEC1C, 0x00DF466C),
        (0x00AFEC2C, 0x009465BC),
        (0x00AFEC54, 0x00CC027C),
        (0x00AFEC64, 0x009465BC),
        (0x00AFEC8C, 0x00DF466C),
        (0x00AFEC9C, 0x009465BC),
    ):
        if branch_target(binary, segments, call_site) != expected_target:
            raise ValueError(f"event112 formatter call changed at {call_site:#x}")

    output = {
        "schema_version": 1,
        "status": "PARTIAL_HASH_PINNED_EVENT112_PERSONAL_AND_SECT_FORMATTERS",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": source_hashes[str(UNITY)],
            "global_metadata_sha256": source_hashes[str(METADATA)],
        },
        "source_hashes": source_hashes,
        "producer": {
            "method": "person.adday()",
            "pet_age_gate_target": "0x00B1E1B4",
            "input_payload": ["year", 112, "ownerPersonId", "petId"],
            "personal_writer_call": "0x00B1E21C -> person.addhistory",
            "sect_payload": [112, "ownerPersonId", "petId"],
            "sect_writer_call": "0x00B1E28C -> root.addhistorya",
            "owner_id_source": "person.id at +0x28",
            "pet_id_source": "person._pet at +0xDC",
            "owner_flag": 1,
        },
        "personal_formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "dispatch": {
                "table_va": hex(table),
                "entry_va": hex(entry),
                "halfword": hex(halfword),
                "branch_base_va": "0x00AF89E4",
                "branch_target_va": hex(target),
            },
            "output_array_length": 4,
            "payload_indexes": {"year": 0, "owner_person_id": 2, "pet_id": 3},
            "ordered_output": [
                ["event0", "year", "event1"],
                ["name", "ownerPersonId"],
                ["eventt1120"],
                ["name", "petId"],
            ],
            "event_text": {
                "key": "eventt1120",
                "text": resources["eventt1120"],
                "lookup_field_va": "0x00136D038",
                "mapping_basis": "The event branch performs one event-specific help-dictionary lookup; eventt1120 is the sole event-112 text candidate in the same-build TextAsset.",
                "mapping_confidence": "derived",
            },
            "name_token_resolution": token_resolution.get("token_resolvers", {}).get("name", {}).get("token_format"),
            "date_resource_keys": ["event0", "event1"],
            "date_key_basis": "The same infohistory resource dictionary uses event0/event1 as the native year prefix/unit in hash-pinned personal branches.",
        },
        "sect_dispatch": {
            "method": "history.re(System.Int32[] list)",
            "low_range": {"first_event_id": 0, "last_event_id": 66, "out_of_range_target": "0x00AD93E0"},
            "high_range": {
                "first_event_id": 67,
                "last_event_id": 135,
                "table_va": hex(sect_table),
                "isil_table_address": "0x00FC0FC6",
                "coordinate_note": "The ISIL listing shows an RVA-style table address; raw ARM64 ADRP/ADD resolution yields the Mach-O virtual address pinned here.",
            },
            "event_id": 112,
            "table_entry_va": hex(sect_entry),
            "halfword": hex(sect_halfword),
            "branch_base_va": "0x00AD9404",
            "branch_target_va": hex(sect_target),
            "output_array_length": 4,
            "payload_indexes": {"owner_person_id": 1, "pet_id": 2},
            "ordered_output": [
                ["event0", "year", "event1"],
                ["name", "ownerPersonId"],
                ["eventt1120"],
                ["name", "petId"],
            ],
            "event_text": {
                "key": "eventt1120",
                "text": resources["eventt1120"],
                "mapping_basis": "The branch performs one event-specific localized lookup; eventt1120 is the sole event-112-specific text candidate in the same-build resource export.",
                "mapping_confidence": "derived",
            },
            "date_resource_keys": ["event0", "event1"],
            "date_key_basis": "The same sect history formatter uses event0/event1 for the year prefix and unit in hash-pinned event-110/111 branches.",
            "name_token_resolution": token_resolution.get("token_resolvers", {}).get("name", {}).get("token_format"),
            "semantic_status": "PARTIAL_HASH_PINNED_ISIL_BRANCH_AND_DISPATCH",
            "note": "The branch stores four ordered output slots. Date and name-token mappings reuse hash-pinned shared formatters; eventt1120 is the sole event-112-specific text candidate. REA/Ghidra dossier and original-app rendering comparison remain unavailable.",
        },
        "limitations": [
            "Sect event112 segment ordering is derived from hash-pinned ISIL instruction flow and shared resource mappings, not a completed REA/Ghidra dossier.",
            "A focused REA/Ghidra analyze_function request timed out after the 450-second client deadline; no function dossier was returned.",
            "Original-app personal-history wrapping and refresh timing were not dynamically compared.",
            "Shared person.adday RNG order outside the verified event-112 early return remains incomplete.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(PROJECT)}; event112 personal and sect formatters map to four ordered segments.")


if __name__ == "__main__":
    main()
