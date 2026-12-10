#!/usr/bin/env python3
"""Pin event-79's no-family personal-history formatter and same-build text."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-infohistory-event79-personal-analysis.json"

EXPECTED_HASHES = {
    "infohistory_isil": "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    "resource_export": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

sys.path.insert(0, str(PROJECT / "scripts"))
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
    sign_extend,
)
from analyze_native_infohistory_high_dispatch import (  # noqa: E402
    adr_target,
    instructions_by_address,
    read_pinned,
)
from analyze_native_person_history_formatter import (  # noqa: E402
    decode_halfword,
    decode_string_literal_handle,
)


def read_word(binary: bytes, segments, address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def conditional_branch_target(binary: bytes, segments, pc: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not an AArch64 B.cond: {word:#010x}")
    immediate = (word >> 5) & 0x7FFFF
    return pc + (sign_extend(immediate, 19) << 2)


def main() -> None:
    inputs = {
        "unityframework": (UNITY, EXPECTED_UNITY_SHA256),
        "metadata": (METADATA, EXPECTED_METADATA_SHA256),
        "infohistory_isil": (INFOHISTORY_ISIL, EXPECTED_HASHES["infohistory_isil"]),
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
    instructions = instructions_by_address(loaded["infohistory_isil"].decode("utf-8"))

    dispatch_instructions = {
        0x00AF89C0: "SUB W9, W8, 0x4E",
        0x00AF89C4: "CMP W9, 0x40",
        0x00AF89C8: "B.HI 0xB00B9C",
        0x00AF89CC: "ADRP X10, 0xFA2000",
        0x00AF89D0: "ADD X10, X10, 0x452",
        0x00AF89D4: "ADR X11, 0x10",
        0x00AF89D8: "LDRH W12, [X10, X9, LSL #1]",
        0x00AF89DC: "ADD X11, X11, X12, 0x2, LSL",
        0x00AF89E0: "BR X11",
    }
    if any(instructions.get(address) != expected
           for address, expected in dispatch_instructions.items()):
        raise ValueError("infohistory.re event 78..142 dispatch shape changed")

    table = add_target(binary, 0x00AF89D0, 10, adrp_target(binary, 0x00AF89CC, 10))
    branch_base = adr_target(binary, segments, 0x00AF89D4, 11)
    if (table, branch_base) != (0x001A9A452, 0x00AF89E4):
        raise ValueError(f"event-79 dispatch table changed: {table:#x}, {branch_base:#x}")
    entry = table + (79 - 78) * 2
    halfword = decode_halfword(binary, segments, entry)
    target = branch_base + (halfword << 2)
    if (entry, halfword, target) != (0x001A9A454, 0x103B, 0x00AFCAD0):
        raise ValueError(f"event-79 branch changed: entry={entry:#x}, target={target:#x}")

    expected_flow = {
        0x00AFCAD0: "ADRP X21, 0x1338000",
        0x00AFCAE0: "BL 0xA549C4",
        0x00AFCAF8: "LDR W8, [X22 + 0x28]!",
        0x00AFCAFC: "ADDS W31, W8, 0x1",
        0x00AFCB00: "B.EQ 0xB00F04",
        0x00B00F58: "ADD X0, X19, 0x20",
        0x00B00FA0: "LDR X23, [X31 + 0x18]",
        0x00B00FB4: "ADD X2, X31, 0x18",
        0x00B00FB8: "BL 0xCC027C",
        0x00B00FC0: "MOV X0, X21",
        0x00B00FD0: "BL 0xE00DC8",
        0x00B00FF4: "ADD X0, X19, 0x2C",
        0x00B01014: "BL 0xDF466C",
        0x00B01024: "BL 0x9465BC",
        0x00B01080: "B 0xAF9B94",
    }
    if any(instructions.get(address) != expected
           for address, expected in expected_flow.items()):
        raise ValueError("event-79 no-family formatter data flow changed")
    if conditional_branch_target(binary, segments, 0x00AFCB00) != 0x00B00F04:
        raise ValueError("event-79 familyCode=-1 branch target changed")
    if decode_movz_w(binary, segments, target + 0x0C, 1) != 3:
        raise ValueError("event-79 output array length changed")
    if branch_target(binary, segments, 0x00B00FD0) != 0x00E00DC8:
        raise ValueError("event-79 no-family String.Concat call changed")

    resource_sites = [
        {"key": "event0", "adrp": 0x00B00F2C, "add": 0x00B00F30, "load": 0x00B00F34,
         "call": 0x00B00F48, "reg": 8, "destination": 1, "slot": 0x01E6AF30, "helper": 0x00CC027C},
        {"key": "event1", "adrp": 0x00B00F78, "add": 0x00B00F7C, "load": 0x00B00F80,
         "call": 0x00B00F8C, "reg": 8, "destination": 1, "slot": 0x01E6AF40, "helper": 0x00CC027C},
        {"key": "eventt780", "adrp": 0x00B00FA4, "add": 0x00B00FA8, "load": 0x00B00FAC,
         "call": 0x00B00FB8, "reg": 8, "destination": 1, "slot": 0x01E6B878, "helper": 0x00CC027C},
        {"key": "name", "adrp": 0x00B01004, "add": 0x00B01008, "load": 0x00B0100C,
         "call": 0x00B01014, "reg": 8, "destination": 0, "slot": 0x01E6E478, "helper": 0x00DF466C},
        {"key": "ieventt790", "adrp": 0x00B01050, "add": 0x00B01054, "load": 0x00B01058,
         "call": 0x00B0106C, "reg": 8, "destination": 1, "slot": 0x01E6CE10, "helper": 0x00CC027C},
    ]
    bindings = []
    resources = json.loads(loaded["resource_export"])
    expected_text = {
        "event0": "第",
        "event1": "年 ",
        "eventt780": "和",
        "ieventt790": "日久生情，意欲結為道侶，卻為掌門所阻，心中鬱結，突破機率減少5%",
    }
    if any(resources.get(key) != value for key, value in expected_text.items()):
        raise ValueError("same-build event-79 resource text changed")

    for site in resource_sites:
        slot = add_target(binary, site["add"], site["reg"], adrp_target(binary, site["adrp"], site["reg"]))
        if slot != site["slot"] or ldr_base(binary, segments, site["load"], site["destination"]) != site["reg"]:
            raise ValueError(f"event-79 {site['key']} StringLiteral slot/load changed")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        helper = branch_target(binary, segments, site["call"])
        if literal != site["key"] or helper != site["helper"]:
            raise ValueError(f"event-79 {site['key']} resolver binding changed")
        bindings.append({
            "key": literal,
            "role": "dynamic-name-token" if literal == "name" else "localized-resource-key",
            "global_string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "call_site_va": hex(site["call"]),
            "helper_target_va": hex(helper),
            **({"resource_text": resources[literal]} if literal in resources and literal != "name" else {}),
        })

    expected_order = ["event0", "event1", "eventt780", "name", "ieventt790"]
    if [binding["key"] for binding in bindings] != expected_order:
        raise ValueError("event-79 no-family StringLiteral order changed")

    result = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_INFOHISTORY_EVENT79_NO_FAMILY_PERSONAL_FORMATTER",
        "method": "infohistory.re(System.Int32[] list)",
        "authority": "hash-pinned UnityFramework bytes, IL2CPP metadata, Cpp2IL ISIL, and same-build TextAsset",
        "source_hashes": source_hashes,
        "dispatch": {
            "range": [78, 142],
            "index_expression": "eventId - 78",
            "table_va": hex(table),
            "branch_base_va": hex(branch_base),
            "event79": {
                "entry_va": hex(entry),
                "entry_halfword": hex(halfword),
                "formatter_target_va": hex(target),
            },
        },
        "event79_no_family": {
            "native_input": ["nativeYear", 79, "familyCode=-1", "partnerPersonId"],
            "family_sentinel_read": {"instruction_va": "0x00afcaf8", "payload_offset": 2, "comparison": "familyCode + 1 == 0"},
            "fallback_target_va": "0x00b00f04",
            "output_array_length": 3,
            "ordered_segments": [
                "event0 + list[0].ToString() + event1 + eventt780",
                "name{list[3]}",
                "ieventt790",
            ],
            "input_reads": {
                "year": {"instruction_va": "0x00b00f58", "array_index": 0},
                "partnerPersonId": {"instruction_va": "0x00b00ff4", "array_index": 3},
            },
            "output_store_calls": ["0x00b00fe4", "0x00b01024", "0x00b0107c"],
            "resource_bindings": bindings,
            "resource_text": expected_text,
        },
        "limitations": [
            "This pins the native no-family branch and localized segments; it does not execute the original app.",
            "Controlled build 1.368 save/reload and rendered-history comparison remain unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event 79 familyCode=-1 resolves to its three-segment personal-history formatter")


if __name__ == "__main__":
    main()
