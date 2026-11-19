#!/usr/bin/env python3
"""Pin event-67's personal-history formatter and its same-build resources."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-infohistory-event67-personal-analysis.json"

EXPECTED_HASHES = {
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "infohistory_isil": "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    "string_isil": "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    "resource_export": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_movz_w,
    file_offset_for_va,
    ldr_base,
    macho_segments,
)
from analyze_native_infohistory_high_dispatch import (  # noqa: E402
    adr_target,
    instructions_by_address,
    read_pinned,
    sha256,
)
from analyze_native_person_history_formatter import (  # noqa: E402
    decode_halfword,
    decode_string_literal_handle,
    read_word,
)


def main() -> None:
    inputs = {
        "unityframework": (UNITY, EXPECTED_UNITY_SHA256),
        "metadata": (METADATA, EXPECTED_METADATA_SHA256),
        "person_isil": (PERSON_ISIL, EXPECTED_HASHES["person_isil"]),
        "infohistory_isil": (INFOHISTORY_ISIL, EXPECTED_HASHES["infohistory_isil"]),
        "string_isil": (STRING_ISIL, EXPECTED_HASHES["string_isil"]),
        "resource_export": (RESOURCE_EXPORT, EXPECTED_HASHES["resource_export"]),
    }
    loaded = {name: read_pinned(path, expected) for name, (path, expected) in inputs.items()}
    source_hashes = {
        str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): expected
        for path, expected in inputs.values()
    }

    binary = loaded["unityframework"]
    metadata = loaded["metadata"]
    segments = macho_segments(binary)
    infohistory = loaded["infohistory_isil"].decode("utf-8")
    instructions = instructions_by_address(infohistory)

    dispatch_instructions = {
        0x00AF170C: "LDR W8, [X19 + 0x24]",
        0x00AF1710: "SUB W9, W8, 0x2",
        0x00AF1714: "CMP W9, 0x4B",
        0x00AF1718: "B.HI 0xAF89C0",
        0x00AF1728: "LDRH W12, [X10, X9, LSL #1]",
        0x00AF172C: "ADD X11, X11, X12, 0x2, LSL",
        0x00AF1730: "BR X11",
    }
    if any(instructions.get(address) != expected
           for address, expected in dispatch_instructions.items()):
        raise ValueError("infohistory.re event 2..77 dispatch shape changed")

    table = add_target(binary, 0x00AF1720, 10, adrp_target(binary, 0x00AF171C, 10))
    branch_base = adr_target(binary, segments, 0x00AF1724, 11)
    if (table, branch_base) != (0x001A9A3BA, 0x00AF1734):
        raise ValueError(f"event-67 dispatch changed: table={table:#x}, base={branch_base:#x}")
    entry = table + (67 - 2) * 2
    halfword = decode_halfword(binary, segments, entry)
    formatter_target = branch_base + (halfword << 2)
    if (entry, halfword, formatter_target) != (0x001A9A43C, 0x125B, 0x00AF60A0):
        raise ValueError("event-67 jump-table cell no longer targets its pinned formatter")
    if instructions.get(formatter_target) != "ADRP X8, 0x133E000":
        raise ValueError("event-67 formatter entry instruction changed")

    expected_flow = {
        0x00AF60AC: "MOVZ W1, 0x1",
        0x00AF60B0: "BL 0xA549C4",
        0x00AF610C: "ADD X0, X19, 0x20",
        0x00AF6114: "BL 0xF5955C",
        0x00AF6170: "MOV X0, X21",
        0x00AF6174: "MOV X1, X22",
        0x00AF6178: "MOV X2, X23",
        0x00AF617C: "MOV X3, X23",
    }
    # The final concatenation's fourth input is loaded from the stack into X3
    # immediately before the register moves.
    expected_flow.pop(0x00AF617C)
    expected_flow[0x00AF6170] = "LDR X3, [X31 + 0x18]"
    expected_flow[0x00AF6174] = "MOV X0, X21"
    expected_flow[0x00AF6178] = "MOV X1, X22"
    expected_flow[0x00AF617C] = "MOV X2, X23"
    expected_flow[0x00AF6180] = "MOVZ X4, 0x0"
    if any(instructions.get(address) != expected
           for address, expected in expected_flow.items()):
        raise ValueError("event-67 year/concat argument flow changed")
    if branch_target(binary, segments, 0x00AF6184) != 0x00E00DC8:
        raise ValueError("event-67 four-string concatenation call changed")
    if (instructions.get(0x00AF6190) != "MOV X0, X20"
        or instructions.get(0x00AF6194) != "MOVZ X1, 0x0"
        or branch_target(binary, segments, 0x00AF6198) != 0x009465BC):
        raise ValueError("event-67 result is no longer stored in String[] slot 0")

    string_isil = loaded["string_isil"].decode("utf-8")
    concat_signature = (
        "Method: System.String Concat(System.String str0, System.String str1, "
        "System.String str2, System.String str3)"
    )
    if concat_signature not in string_isil or "0x00E00DC8 CBZ X0" not in string_isil:
        raise ValueError("four-string Concat method binding changed")
    if decode_movz_w(binary, segments, formatter_target + 0x0C, 1) != 1:
        raise ValueError("event-67 output array is no longer length one")

    resource_sites = [
        {"key": "event0", "adrp": 0x00AF60E0, "add": 0x00AF60E4,
         "load": 0x00AF60E8, "call": 0x00AF60FC, "slot": 0x01E6AF30},
        {"key": "event1", "adrp": 0x00AF612C, "add": 0x00AF6130,
         "load": 0x00AF6134, "call": 0x00AF6140, "slot": 0x01E6AF40},
        {"key": "eventt670", "adrp": 0x00AF6158, "add": 0x00AF615C,
         "load": 0x00AF6160, "call": 0x00AF616C, "slot": 0x01E6B7E0},
    ]
    bindings = []
    for site in resource_sites:
        slot = add_target(binary, site["add"], 8, adrp_target(binary, site["adrp"], 8))
        if slot != site["slot"] or ldr_base(binary, segments, site["load"], 1) != 8:
            raise ValueError(f"event-67 {site['key']} StringLiteral slot/load changed")
        call_target = branch_target(binary, segments, site["call"])
        if call_target != 0x00CC027C:
            raise ValueError(f"event-67 {site['key']} resource resolver changed")
        offset = file_offset_for_va(segments, slot, 8)
        handle = int.from_bytes(binary[offset:offset + 8], "little")
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != site["key"]:
            raise ValueError(f"event-67 slot {slot:#x} resolves to {literal!r}")
        bindings.append({
            "key": literal,
            "global_string_literal_slot_va": hex(slot),
            "metadata_string_literal_index": literal_index,
            "call_site_va": hex(site["call"]),
            "helper_target_va": hex(call_target),
        })

    resources = json.loads(loaded["resource_export"])
    expected_text = {
        "event0": "第",
        "event1": "年 ",
        "eventt670": "在外遊歷時不知所蹤，宗門內魂燈未滅，想來至少尚在人間",
    }
    if any(resources.get(key) != value for key, value in expected_text.items()):
        raise ValueError("same-build event-67 personal formatter resources changed")

    result = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_INFOHISTORY_EVENT67_PERSONAL_FORMATTER",
        "method": "infohistory.re(System.Int32[] list)",
        "authority": "hash-pinned UnityFramework, IL2CPP metadata, Cpp2IL ISIL, mscorlib ISIL, and same-build TextAsset",
        "source_hashes": source_hashes,
        "dispatch": {
            "range": [2, 77],
            "index_expression": "eventId - 2",
            "table_va": hex(table),
            "branch_base_va": hex(branch_base),
            "event67_entry_va": hex(entry),
            "entry_halfword": hex(halfword),
            "formatter_target_va": hex(formatter_target),
        },
        "event67": {
            "writer_input": ["nativeYear", 67],
            "formatter_input": ["nativeYear", 67],
            "year_read_instruction": "0x00AF610C ADD X0, X19, 0x20",
            "year_to_string_helper": "0x00F5955C",
            "output_array_length": 1,
            "output_store_index": 0,
            "ordered_segments": ["event0 + list[0].ToString() + event1 + eventt670"],
            "concatenation_method": concat_signature,
            "resource_bindings": bindings,
            "resource_text": expected_text,
        },
        "writer_evidence": "research/evidence/reports/20261113-native-event67-personal-history-export.md",
        "limitations": [
            "Static writer and formatter evidence does not execute the original app.",
            "Original event-67 personal-history screen rendering, save/reload acceptance, and click behavior remain unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event 67 resolves to its single-segment personal-history formatter")


if __name__ == "__main__":
    main()
