#!/usr/bin/env python3
"""Pin the native sect-history formatter for guest event 56."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)
from analyze_native_person_history_formatter import (
    decode_string_literal_handle,
    read_word,
)


PROJECT = Path(__file__).resolve().parents[1]
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
OUTPUT = PROJECT / "research/evidence/native-guest-event56-history-analysis.json"

EXPECTED_SHA256 = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
}

DISPATCH = {
    "table_base": 0x001A99F40,
    "branch_base": 0x00AD1D1C,
    "event_id": 56,
    "entry_va": 0x001A99FB0,
    "halfword": 0x0282,
    "branch_target": 0x00AD2724,
}

KEY_SITES = {
    "event0": (0x00AD2760, 0x00AD2764, 0x001E6AF30, 9620, 8),
    "event1": (0x00AD27A4, 0x00AD27A8, 0x001E6AF40, 9622, 8),
    "name": (0x00AD2804, 0x00AD2808, 0x001E6E478, 11325, 19),
    "eventt560": (0x00AD2864, 0x00AD2868, 0x001E6B6C8, 9863, 8),
    "fami": (0x00AD28A8, 0x00AD28AC, 0x001E6BD40, 10070, 8),
    "de": (0x00AD28E8, 0x00AD28EC, 0x001E6A4F0, 9292, 8),
    "info": (0x00AD2948, 0x00AD294C, 0x001E6CF80, 10654, 8),
    "eventt561": (0x00ADA270, 0x00ADA274, 0x001E6B6D0, 9864, 8),
}

OUTPUT_STORE_CALLS = {
    0: 0x00AD27E0,
    1: 0x00AD2824,
    2: 0x00AD2920,
    3: 0x00AD2968,
    4: 0x00ADA294,
}

REQUIRED_ANCHORS = (
    "0x00AD0C04 SUB X31, X31, 0x90",
    "0x00AD2724 ADRP X8, 0x1362000",
    "0x00AD2838 LDR W9, [X22 + 0x28]!",
    "0x00AD2934 ADD X0, X8, 0x2C",
    "0x00AD2964 MOVZ W1, 0x3",
    "0x00ADA248 MOVZ W1, 0x3",
    "0x00ADA290 MOVZ W1, 0x4",
    "0x00ADA298 B 0xADA76C",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    source_hashes = {
        str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): sha256(path)
        for path in EXPECTED_SHA256
    }
    for path, expected in EXPECTED_SHA256.items():
        require(sha256(path) == expected, f"SHA-256 mismatch for {path}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    resource_text = json.loads(RESOURCES.read_text(encoding="utf-8"))
    history_isil = HISTORY_ISIL.read_text(encoding="utf-8")
    method = history_isil.split("Method: System.String[] re(System.Int32[] list)", 1)
    require(len(method) == 2, "history.re method anchor is missing")
    method = method[1].split("\nMethod: ", 1)[0]
    for anchor in REQUIRED_ANCHORS:
        require(anchor in method, f"history.re event 56 anchor changed: {anchor}")

    table_base = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    require(table_base == DISPATCH["table_base"], f"primary dispatch table moved: {table_base:#x}")
    table_entry = table_base + DISPATCH["event_id"] * 2
    halfword = struct.unpack_from("<H", binary, file_offset_for_va(segments, table_entry, 2))[0]
    target = DISPATCH["branch_base"] + (halfword << 2)
    require(table_entry == DISPATCH["entry_va"] and halfword == DISPATCH["halfword"]
            and target == DISPATCH["branch_target"], "event 56 primary jump-table target changed")

    literal_bindings = {}
    for key, (adrp_pc, add_pc, expected_slot, expected_index, register) in KEY_SITES.items():
        slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        require(slot == expected_slot, f"{key} StringLiteral slot changed: {slot:#x}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, decoded_key = decode_string_literal_handle(metadata, handle)
        require(decoded_key == key and literal_index == expected_index,
                f"StringLiteral changed at {slot:#x}: {decoded_key}[{literal_index}]")
        localized_text = resource_text.get(key) if key.startswith("event") else None
        if key.startswith("event"):
            require(isinstance(localized_text, str), f"localized resource {key} is absent")
        literal_bindings[key] = {
            "slot_va": hex(slot),
            "literal_index": literal_index,
            "role": "localized-text" if localized_text is not None else "dynamic-reference-token-prefix",
            **({"localized_text": localized_text} if localized_text is not None else {}),
        }

    output_stores = {}
    for index, call_pc in OUTPUT_STORE_CALLS.items():
        word = read_word(binary, segments, call_pc - 4)
        immediate = (word >> 5) & 0xFFFF
        require((word & 0x7F80001F) in (0x52800001, 0xD2800001) and immediate == index,
                f"history.re event 56 output index {index} changed at {call_pc - 4:#x}")
        require(read_word(binary, segments, call_pc) == 0x94000000 | ((0x009465BC - call_pc) >> 2 & 0x03FFFFFF),
                f"history.re event 56 output setter call changed at {call_pc:#x}")
        output_stores[str(index)] = {"index_instruction_va": hex(call_pc - 4), "set_item_call_va": hex(call_pc)}

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT56_SECT_HISTORY_FORMATTER",
        "target": {
            "application": "/Applications/建立门派.app",
            "architecture": "arm64",
            "unityframework_sha256": sha256(UNITY),
            "metadata_sha256": sha256(METADATA),
        },
        "source_hashes": source_hashes,
        "dispatch": {
            "method": "history.re(System.Int32[] list)",
            "event_value_source": "list[0]",
            "table_base_va": hex(table_base),
            "table_entry_va": hex(table_entry),
            "table_halfword": hex(halfword),
            "branch_base_va": hex(DISPATCH["branch_base"]),
            "branch_target_va": hex(target),
        },
        "formatter": {
            "payload_layout": [56, "victimPersonId", "attackerFamilyCode", "attackerPersonId"],
            "payload_reads": {
                "victimPersonId": "list[1] at 0x00AD27F4",
                "attackerFamilyCode": "list[2] at 0x00AD2838",
                "attackerPersonId": "list[3] at 0x00AD2934",
            },
            "ordered_output_segments": [
                "event0 + root.ints['year'].ToString() + event1",
                "name{list[1]} (victim person)",
                "eventt560 + fami + fami{list[2]} + de",
                "info{list[3]} (attacker person)",
                "eventt561",
            ],
            "output_array_store_indexes": output_stores,
            "resource_bindings": literal_bindings,
            "dynamic_tokens": {
                "name": "root.showtextwithbt name lookup; missing person renders String.Empty; includes native censor/on-star behavior",
                "info": "root.showtextwithbt info lookup; missing person renders String.Empty and omits the name-star suffix",
                "fami": "dynamic family token prefix; family label is fami{attackerFamilyCode}",
            },
        },
        "limitations": [
            "The source root.addhistorya writer and event-time root.ints['year'] refresh order are outside this focused formatter slice.",
            "Original-app event replay, chronicle wrapping, and click-through behavior remain unverified.",
        ],
        "basis": "Pinned UnityFramework and metadata, primary history.re halfword dispatch, Cpp2IL method anchors, StringLiteral slots, five output-list indexes, and localized TextAsset strings.",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS event 56 history.re -> {target:#x}; 5 ordered segments; 8 literal bindings")


if __name__ == "__main__":
    main()
