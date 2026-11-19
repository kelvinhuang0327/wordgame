#!/usr/bin/env python3
"""Verify the build-1.368 sect event-57 writer and history.re formatter."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from analyze_native_person_history_formatter import decode_halfword, decode_string_literal_handle, read_word
from extract_static_game_data import (
    UNITY,
    METADATA,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
LIST_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event57-sect-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    LIST_ISIL: "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

STRING_SITES = {
    "event0": (0x00AD853C, 0x00AD8540, 0x00AD8544),
    "event1": (0x00AD859C, 0x00AD85A0, 0x00AD85A4),
    "fami": (0x00AD85EC, 0x00AD85F0, 0x00AD85F4),
    "de": (0x00AD8638, 0x00AD863C, 0x00AD8640),
    "info": (0x00AD869C, 0x00AD86A0, 0x00AD86A4),
    "eventt550": (0x00AD9EE4, 0x00AD9EE8, 0x00AD9EEC),
    "name": (0x00AD9F28, 0x00AD9F2C, 0x00AD9F30),
    "eventt551": (0x00AD9F5C, 0x00AD9F60, 0x00AD9F64),
    "equip": (0x00AD9FBC, 0x00AD9FC0, 0x00AD9FC4),
}

HISTORY_ANCHORS = (
    "0x00AD84D8 ADRP X19, 0x135C000",
    "0x00AD84E4 MOVZ W1, 0x6",
    "0x00AD8500 LDR W8, [X22 + 0x24]!",
    "0x00AD8508 B.EQ 0xAD9DE0",
    "0x00AD86C0 B 0xAD9EC4",
    "0x00AD9F04 MOVZ W1, 0x2",
    "0x00AD9F44 MOVZ W1, 0x3",
    "0x00AD9F7C MOVZ W1, 0x4",
    "0x00AD9FE8 MOVZ W1, 0x5",
)

WRITER_ANCHORS = (
    "0x00B130E8 MOVZ W1, 0x6",
    "0x00B13100 MOVZ W9, 0x39",
    "0x00B13104 STR W9, [X1 + 0x20]",
    "0x00B13110 LDR W9, [X21 + 0x28]",
    "0x00B13114 STR W9, [X1 + 0x24]",
    "0x00B13120 LDR W9, [X19 + 0x94]",
    "0x00B13124 STR W9, [X1 + 0x28]",
    "0x00B13130 LDUR W9, [X19 + 0x28]",
    "0x00B13134 STR W9, [X1 + 0x2C]",
    "0x00B13140 LDR W9, [X23 + 0x2C]",
    "0x00B13144 STR W9, [X1 + 0x30]",
    "0x00B13150 LDR W8, [X23 + 0x10]",
    "0x00B13154 STR W8, [X1 + 0x34]",
    "0x00B13164 BL 0xB72B70",
    "0x00B1B58C MOVZ W1, 0x6",
    "0x00B1B5A4 MOVZ W9, 0x39",
    "0x00B1B5A8 STR W9, [X22 + 0x20]",
    "0x00B1B5B4 LDUR W9, [X19 + 0x28]",
    "0x00B1B5B8 STR W9, [X22 + 0x24]",
    "0x00B1B5C4 LDR W8, [X31 + 0xC]",
    "0x00B1B5C8 STR W8, [X22 + 0x28]",
    "0x00B1B5F8 LDR W9, [X31 + 0x10]",
    "0x00B1B5FC STR W9, [X22 + 0x2C]",
    "0x00B1B608 LDR W9, [X26 + 0x2C]",
    "0x00B1B60C STR W9, [X22 + 0x30]",
    "0x00B1B618 LDR W8, [X26 + 0x10]",
    "0x00B1B61C STR W8, [X22 + 0x34]",
    "0x00B1B630 BL 0xB72B70",
    "0x00B1B4B0 MOVN W8, 0x0",
    "0x00B1B4B4 STR W8, [X31 + 0xC]",
    "0x00B1B44C LDR X0, [X19 + 0x150]",
    "0x00B1B460 ADD X2, X31, 0x10",
    "0x00B1B464 MOV X1, X20",
    "0x00B1B468 BL 0xD0192C",
    "0x00B1B5F8 LDR W9, [X31 + 0x10]",
)

PERSONAL_CONTEXT_ANCHORS = (
    "0x00B130CC MOV X0, X21",
    "0x00B130D4 BL 0xB452A4",
    "0x00B1B3F4 LDRB W8, [X21 + 0x158]",
    "0x00B1B3F8 TBNZ X8, 0x0, 0xB1B4B8",
    "0x00B1B4A0 MOV X0, X21",
    "0x00B1B4AC BL 0xB452A4",
    "0x00B1B55C MOV X0, X19",
    "0x00B1B568 BL 0xB452A4",
    "0x00B1B630 BL 0xB72B70",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def require_anchors(path: Path, anchors: tuple[str, ...]) -> None:
    body = path.read_text(errors="replace")
    for anchor in anchors:
        require(anchor in body, f"{path.name} anchor missing: {anchor}")


def main() -> None:
    source_hashes = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path)
        require(actual == expected, f"{path} hash changed: {actual}")
        source_hashes[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)] = actual

    history = HISTORY_ISIL.read_text(errors="replace")
    person = PERSON_ISIL.read_text(errors="replace")
    root = ROOT_ISIL.read_text(errors="replace")
    person_cs = PERSON_CS.read_text(errors="replace")
    list_isil = LIST_ISIL.read_text(errors="replace")
    require_anchors(HISTORY_ISIL, HISTORY_ANCHORS)
    require_anchors(PERSON_ISIL, WRITER_ANCHORS)
    require_anchors(PERSON_ISIL, PERSONAL_CONTEXT_ANCHORS)
    require("0x00B72D1C BL 0xAD0C04" in root, "root.addhistorya no longer calls history.re synchronously")
    require("public int id; //Field offset: 0x28" in person_cs, "person.id field offset changed")
    require("public int _fami; //Field offset: 0x94" in person_cs, "person._fami field offset changed")
    require("public List<Int32> enemy; //Field offset: 0x150" in person_cs, "person.enemy field offset changed")
    require("public bool _guest; //Field offset: 0x158" in person_cs, "person._guest field offset changed")
    for anchor in (
        "Method: T get_Item(System.Int32 index)",
        "0x00D0192C STP X22, X21, [X31 - 0x30]!",
        "0x00D01940 MOV X21, X1",
        "0x00D01944 MOV X22, X0",
    ):
        require(anchor in list_isil, f"generic List<T>.get_Item anchor missing: {anchor}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    table_address = 0x001A99F40
    table_slot = table_address + (57 - 2) * 2
    halfword = decode_halfword(binary, segments, table_slot)
    branch_base = 0x00AD1D1C
    branch_target_va = branch_base + (halfword << 2)
    require(table_slot == 0x001A99FAE and halfword == 0x19EF and branch_target_va == 0x00AD84D8,
            f"history.re event-57 dispatch changed: slot={table_slot:#x}, halfword={halfword:#x}, target={branch_target_va:#x}")

    literal_bindings = {}
    for key, (adrp_pc, add_pc, load_pc) in STRING_SITES.items():
        slot = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
        handle = int.from_bytes(binary[file_offset_for_va(segments, slot, 8):file_offset_for_va(segments, slot, 8) + 8], "little")
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        require(literal == key, f"event-57 literal changed at {load_pc:#x}: {literal!r}")
        literal_bindings[key] = {
            "slot_va": hex(slot),
            "literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "load_pc": hex(load_pc),
        }

    resources = json.loads(RESOURCES.read_text())
    require(resources.get("eventt550") == "對", "eventt550 text changed")
    require(resources.get("eventt551") == "心生好感，贈送了法寶", "eventt551 text changed")
    require(resources.get("de") == "的", "de text changed")
    require(resources.get("fami") == "出身 ", "fami token text changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT57_SECT_WRITERS_AND_FORMATTER",
        "target": {"application_version": "1.368", "build": "4", "architecture": "arm64"},
        "source_hashes": source_hashes,
        "dispatch": {
            "table_va": hex(table_address),
            "entry_va": hex(table_slot),
            "halfword": hex(halfword),
            "branch_base_va": hex(branch_base),
            "branch_target_va": hex(branch_target_va),
        },
        "writers": {
            "root_addhistorya_calls": ["0x00B13164", "0x00B1B630"],
            "array_length": 6,
            "sect_writer_contexts": [
                {
                    "callsite": "0x00B13164",
                    "paired_person_addhistory_callsite": "0x00B130D4",
                    "personal_receiver_register": "X21",
                    "array_slots": [
                        "list[0]=57",
                        "list[1]=X21.id",
                        "list[2]=X19._fami",
                        "list[3]=X19.id",
                        "list[4]=X23.categoryId",
                        "list[5]=X23.nativeId",
                    ],
                },
                {
                    "callsite": "0x00B1B630",
                    "paired_person_addhistory_callsite": "0x00B1B568",
                    "personal_receiver_register": "X19",
                    "preceding_gated_person_addhistory_callsite": "0x00B1B4AC",
                    "array_slots": [
                        "list[0]=57",
                        "list[1]=X19.id",
                        "list[2]=-1; stored at 0x00B1B4B4 immediately before the second cluster continues",
                        "list[3]=person.enemy.get_Item(X20); X31+0x10 is the generic Int32 return buffer",
                        "list[4]=X26.categoryId",
                        "list[5]=X26.nativeId",
                    ],
                },
            ],
            "person_fields": {"id_offset": "0x28", "family_offset": "0x94"},
            "formatter_call": "root.addhistorya -> history.re at 0x00B72D1C",
            "personal_call_contexts": [
                {
                    "callsite": "0x00B130D4",
                    "receiver_register": "X21",
                    "payload_fields_after_event": ["X21.id", "X19._fami", "X19.id", "X23.categoryId", "X23.nativeId"],
                    "paired_sect_callsite": "0x00B13164",
                },
                {
                    "callsite": "0x00B1B4AC",
                    "receiver_register": "X21",
                    "gate": "X21._guest == false; a true value branches to 0x00B1B4B8 and skips this call",
                    "payload_fields_after_event": ["X19.id", "-1", "generated int at X31+0x10", "X26.categoryId", "X26.nativeId"],
                },
                {
                    "callsite": "0x00B1B568",
                    "receiver_register": "X19",
                    "payload_fields_after_event": ["X19.id", "local int at X31+0x0C", "generated int at X31+0x10", "X26.categoryId", "X26.nativeId"],
                    "paired_sect_callsite": "0x00B1B630",
                },
            ],
            "trigger_boundary": "The second cluster has multiple incoming person.adday branches; the pinned _guest gate only conditions the 0x00B1B4AC personal row and does not establish a unique event-57 expiry trigger.",
            "second_sect_list3_source": {
                "owner_field": "person.enemy : List<Int32> at +0x150",
                "index_register": "X20",
                "callsite": "0x00B1B468 BL 0xD0192C",
                "callee": "System.Collections.Generic.List<T>.get_Item(System.Int32 index)",
                "result_use": "the Int32 return value at X31+0x10 is stored as sect list[3] at 0x00B1B5FC",
                "source_hash": sha256(LIST_ISIL),
            },
        },
        "formatter": {
            "output_slot_count": 6,
            "output_slot_order": [
                "event0 + root.ints['year'] + event1 + fami{list[1]} + de",
                "info{list[2]}",
                "eventt550",
                "name{list[3]}",
                "eventt551",
                "equip{list[4]}_{list[5]}",
            ],
            "localized_text": {
                "eventt550": resources["eventt550"],
                "eventt551": resources["eventt551"],
                "fami": resources["fami"],
                "de": resources["de"],
            },
            "string_literals": literal_bindings,
            "negative_list1_branch": "0x00AD9DE0; not used by the two pinned writers whose list[1] is person.id",
        },
        "basis": "Hash-pinned primary history.re dispatch, ARM64 writer/output-store/call-context anchors, StringLiteral handles, Cpp2IL person field offsets, synchronous root.addhistorya call, and localized TextAsset values.",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("PASS: event-57 sect writer schema, formatter slots, StringLiterals, and localized text are hash-pinned")
    print(f"report: {OUTPUT.relative_to(PROJECT)} sha256={sha256(OUTPUT)}")


if __name__ == "__main__":
    main()
