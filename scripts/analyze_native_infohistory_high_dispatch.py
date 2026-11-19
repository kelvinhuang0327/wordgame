#!/usr/bin/env python3
"""Pin the high infohistory.re dispatch cells and event-147 formatter."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
LIFESPAN_ANALYSIS = PROJECT / "research/evidence/native-lifespan-pill-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-infohistory-high-dispatch-analysis.json"

EXPECTED_HASHES = {
    "unityframework": (None, "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"),
    "metadata": (None, "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"),
    "infohistory_isil": (INFOHISTORY_ISIL, "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14"),
    "resource_export": (RESOURCE_EXPORT, "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"),
    "lifespan_analysis": (LIFESPAN_ANALYSIS, "c66eb026b5c6f4c1ca3895604f8bce2bd189b6881791fb80dfa0ea3841c8aa96"),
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
from analyze_native_person_history_formatter import (  # noqa: E402
    decode_halfword,
    decode_string_literal_handle,
    read_word,
)

EXPECTED_HASHES["unityframework"] = (UNITY, EXPECTED_UNITY_SHA256)
EXPECTED_HASHES["metadata"] = (METADATA, EXPECTED_METADATA_SHA256)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def adr_target(binary: bytes, segments, pc: int, expected_reg: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0x9F000000 != 0x10000000 or word & 31 != expected_reg:
        raise ValueError(f"{pc:#x} is not ADR X{expected_reg}: {word:#010x}")
    immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
    return pc + sign_extend(immediate, 21)


def instructions_by_address(text: str) -> dict[int, str]:
    return {
        int(address, 16): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", text, flags=re.MULTILINE
        )
    }


def read_pinned(path: Path, expected: str) -> bytes:
    data = path.read_bytes()
    actual = sha256(data)
    if actual != expected:
        raise ValueError(f"{path} SHA-256 changed: {actual}")
    return data


def main() -> None:
    loaded: dict[str, bytes] = {}
    source_hashes: dict[str, str] = {}
    for name, (path, expected) in EXPECTED_HASHES.items():
        assert path is not None
        loaded[name] = read_pinned(path, expected)
        source_hashes[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)] = expected

    binary = loaded["unityframework"]
    metadata = loaded["metadata"]
    segments = macho_segments(binary)
    isil = loaded["infohistory_isil"].decode("utf-8")
    instructions = instructions_by_address(isil)

    # Third infohistory.re range: eventId 143..179, indexed from 143.
    table = add_target(binary, 0x00B00BB8, 9, adrp_target(binary, 0x00B00BB4, 9))
    branch_base = adr_target(binary, segments, 0x00B00BBC, 10)
    if (table, branch_base) != (0x001A9A4D4, 0x00AF9B94):
        raise ValueError(f"high dispatch changed: table={table:#x}, base={branch_base:#x}")

    expected_targets = {
        143: 0x00B00BCC,
        144: 0x00B041C0,
        145: 0x00B03E14,
        146: 0x00B04530,
        147: 0x00B03C5C,
        148: 0x00B04008,
        179: 0x00B01E60,
    }
    dispatches = {}
    for event_id, expected_target in expected_targets.items():
        entry = table + (event_id - 143) * 2
        halfword = decode_halfword(binary, segments, entry)
        target = branch_base + (halfword << 2)
        if target != expected_target or target not in instructions:
            raise ValueError(f"event {event_id} target changed: {target:#x}")
        dispatches[str(event_id)] = {
            "entry_va": hex(entry),
            "entry_halfword": hex(halfword),
            "branch_target_va": hex(target),
            "target_instruction": instructions[target],
        }

    resources = json.loads(loaded["resource_export"])
    expected_resource_text = {
        "event0": "第",
        "event1": "年 ",
        "eventt1470": "從長久的沉眠中醒來，發現自己的道侶",
        "eventt1471": "已經另覓他人，一番傷心之後決定放手，去尋找屬於自己的人生",
        "eventt1790": "贈送了恩人",
    }
    if any(resources.get(key) != value for key, value in expected_resource_text.items()):
        raise ValueError("same-build event-147 resource values changed")

    target = expected_targets[147]
    output_length = decode_movz_w(binary, segments, target + 0x0C, 1)
    if output_length != 5 or branch_target(binary, segments, target + 0x10) != 0x00A549C4:
        raise ValueError("event-147 output array allocation changed")

    resource_sites = [
        {"key": "event0", "adrp": 0x00B03C9C, "add": 0x00B03CA0, "load": 0x00B03CA4,
         "call": 0x00B03CB8, "reg": 8, "destination": 1, "slot": 0x01E6AF30, "helper": 0x00CC027C},
        {"key": "event1", "adrp": 0x00B03CE8, "add": 0x00B03CEC, "load": 0x00B03CF0,
         "call": 0x00B03CFC, "reg": 8, "destination": 1, "slot": 0x01E6AF40, "helper": 0x00CC027C},
        {"key": "name", "adrp": 0x00B03D44, "add": 0x00B03D48, "load": 0x00B03D4C,
         "call": 0x00B03D54, "reg": 21, "destination": 0, "slot": 0x01E6E478, "helper": 0x00DF466C},
        {"key": "eventt1470", "adrp": 0x00B03D78, "add": 0x00B03D7C, "load": 0x00B03D80,
         "call": 0x00B03D8C, "reg": 8, "destination": 1, "slot": 0x01E6B2A0, "helper": 0x00CC027C},
        {"key": "eventt1471", "adrp": 0x00B03DE8, "add": 0x00B03DEC, "load": 0x00B03DF0,
         "call": 0x00B03DFC, "reg": 8, "destination": 1, "slot": 0x01E6B2A8, "helper": 0x00CC027C},
    ]
    bindings = []
    for site in resource_sites:
        slot = add_target(binary, site["add"], site["reg"], adrp_target(binary, site["adrp"], site["reg"]))
        if slot != site["slot"] or ldr_base(binary, segments, site["load"], site["destination"]) != site["reg"]:
            raise ValueError(f"event-147 {site['key']} StringLiteral slot/load changed")
        handle = int.from_bytes(binary[file_offset_for_va(segments, slot, 8):file_offset_for_va(segments, slot, 8) + 8], "little")
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != site["key"]:
            raise ValueError(f"event-147 slot {slot:#x} resolves to {literal!r}, not {site['key']!r}")
        helper = branch_target(binary, segments, site["call"])
        if helper != site["helper"]:
            raise ValueError(f"event-147 {site['key']} resolver changed: {helper:#x}")
        text = resources.get(literal) if literal.startswith("eventt") or literal in ("event0", "event1") else literal
        bindings.append({
            "key": literal,
            "role": "dynamic-name-token" if literal == "name" else "localized-resource-key",
            "global_string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "call_site_va": hex(site["call"]),
            "helper_target_va": hex(helper),
            **({"resource_text": text} if literal != "name" else {}),
        })

    expected_order = ["event0", "event1", "name", "eventt1470", "eventt1471"]
    if [binding["key"] for binding in bindings] != expected_order:
        raise ValueError("event-147 StringLiteral read order changed")
    stores = []
    for index, call_pc in enumerate((0x00B03D24, 0x00B03D64, 0x00B03D9C, 0x00B03DD4, 0x00B03E0C)):
        if branch_target(binary, segments, call_pc) != 0x009465BC:
            raise ValueError(f"event-147 output store {index} helper changed")
        stores.append({"index": index, "call_site_va": hex(call_pc), "helper_target_va": "0x009465BC"})

    gift_target = expected_targets[179]
    gift_output_length = decode_movz_w(binary, segments, gift_target + 0x0C, 1)
    if gift_output_length != 5 or branch_target(binary, segments, gift_target + 0x10) != 0x00A549C4:
        raise ValueError("event-179 output array allocation changed")
    gift_input_reads = {
        "year": {"instruction_va": "0x00B01ECC", "instruction": instructions.get(0x00B01ECC), "array_index": 0},
        "sourcePersonId": {"instruction_va": "0x00B01F38", "instruction": instructions.get(0x00B01F38), "array_index": 2},
        "recipientPersonId": {"instruction_va": "0x00B01FB0", "instruction": instructions.get(0x00B01FB0), "array_index": 3},
        "equipmentType": {"instruction_va": "0x00B01FE8", "instruction": instructions.get(0x00B01FE8), "array_index": 4},
        "equipmentId": {"instruction_va": "0x00B02004", "instruction": instructions.get(0x00B02004), "array_index": 5},
    }
    expected_gift_input_reads = {
        "year": ("ADD X0, X19, 0x20", 0),
        "sourcePersonId": ("ADD X0, X19, 0x28", 2),
        "recipientPersonId": ("ADD X0, X19, 0x2C", 3),
        "equipmentType": ("ADD X0, X19, 0x30", 4),
        "equipmentId": ("ADD X0, X19, 0x34", 5),
    }
    if any((gift_input_reads[key]["instruction"], gift_input_reads[key]["array_index"]) != expected
           for key, expected in expected_gift_input_reads.items()):
        raise ValueError("event-179 formatter input offsets changed")
    gift_stores = []
    for index, call_pc in enumerate((0x00B01F28, 0x00B01F68, 0x00B01FA0, 0x00B01FD8, 0x00B02044)):
        index_instruction = instructions.get(call_pc - 4)
        if (index_instruction not in (f"MOVZ W1, 0x{index:x}", f"MOVZ X1, 0x{index:x}")
                or branch_target(binary, segments, call_pc) != 0x009465BC):
            raise ValueError(f"event-179 output store {index} changed at {call_pc:#x}")
        gift_stores.append({"index": index, "call_site_va": hex(call_pc), "helper_target_va": "0x009465BC"})
    gift_resource_lookup = {
        "key": "eventt1790",
        "text": resources["eventt1790"],
        "key_reference_va": "0x00136A4F0",
        "lookup_call_site_va": "0x00B01F90",
        "lookup_helper_va": "0x00CC027C",
    }
    if (instructions.get(0x00B01F80) != "ADD X8, X8, 0x4F0"
        or branch_target(binary, segments, 0x00B01F90) != 0x00CC027C):
        raise ValueError("event-179 localized-resource lookup changed")

    input_reads = {
        "year": {"instruction_va": "0x00B03CC8", "instruction": instructions.get(0x00B03CC8), "array_index": 0},
        "pillUserId": {"instruction_va": "0x00B03D34", "instruction": instructions.get(0x00B03D34), "array_index": 2},
        "partnerId": {"instruction_va": "0x00B03DAC", "instruction": instructions.get(0x00B03DAC), "array_index": 3},
    }
    if (input_reads["year"]["instruction"] != "ADD X0, X19, 0x20"
        or input_reads["pillUserId"]["instruction"] != "ADD X0, X19, 0x28"
        or input_reads["partnerId"]["instruction"] != "ADD X0, X19, 0x2C"):
        raise ValueError("event-147 formatter input indices changed")

    lifespan = json.loads(loaded["lifespan_analysis"])
    writer_finding = next((fact for fact in lifespan.get("derived_facts", []) if "event 147" in fact), None)
    if not writer_finding or "[147, userId, partnerId]" not in writer_finding:
        raise ValueError("hash-pinned event-147 writer payload/order evidence changed")

    result = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_INFOHISTORY_EVENT147_AND_179_PERSONAL_FORMATTERS",
        "method": "infohistory.re(System.Int32[] list)",
        "authority": "hash-pinned UnityFramework bytes, IL2CPP metadata, Cpp2IL ISIL, and same-build TextAsset",
        "source_hashes": source_hashes,
        "dispatch": {
            "range": [143, 179],
            "index_expression": "eventId - 143",
            "table_va": hex(table),
            "branch_base_va": hex(branch_base),
            "entries": dispatches,
        },
        "event147": {
            "writer_payload": [147, "pillUserId", "partnerId"],
            "writer_order_evidence": str(LIFESPAN_ANALYSIS.relative_to(PROJECT)),
            "formatter_target_va": hex(target),
            "formatter_input": ["nativeYear", 147, "pillUserId", "partnerId"],
            "output_array_length": output_length,
            "ordered_segments": [
                "event0 + list[0].ToString() + event1",
                "name{list[2]}",
                "eventt1470",
                "name{list[3]}",
                "eventt1471",
            ],
            "input_reads": input_reads,
            "resource_bindings": bindings,
            "output_store_slots": stores,
            "resource_text": {key: resources[key] for key in ("event0", "event1", "eventt1470", "eventt1471")},
        },
        "event179": {
            "writer_payload": [179, "sourcePersonId", "recipientPersonId", "equipmentType", "equipmentId"],
            "writer_order_evidence": "research/evidence/native-defense-incident-callpaths.txt",
            "formatter_target_va": hex(gift_target),
            "formatter_input": ["nativeYear", 179, "sourcePersonId", "recipientPersonId", "equipmentType", "equipmentId"],
            "output_array_length": gift_output_length,
            "ordered_segments": [
                "event0 + list[0].ToString() + event1",
                "name{list[2]}",
                "eventt1790",
                "name{list[3]}",
                "equip.get_name(list[4], list[5])",
            ],
            "input_reads": gift_input_reads,
            "resource_lookup": gift_resource_lookup,
            "output_store_slots": gift_stores,
            "resource_text": {"eventt1790": resources["eventt1790"]},
        },
        "limitations": [
            "The writer report maps the payload and owner order; this analysis does not execute the original app.",
            "Original history-screen wrapping, click behavior, and save/reload acceptance remain unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: events 147 and 179 resolve to their five-segment personal-history formatters")


if __name__ == "__main__":
    main()
