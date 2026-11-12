#!/usr/bin/env python3
"""Pin event-69 leave-expiry effects and personal/sect history formatters."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from analyze_native_event70_history import adr_target
from analyze_native_person_history_formatter import (
    decode_string_literal_handle,
    method_body,
    read_word,
)
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)


PROJECT = Path(__file__).resolve().parents[1]
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
MYDICINT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
INT32_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Int32.txt"
PERSON_HISTORY_FORMATTER_REPORT = PROJECT / "research/evidence/native-person-history-formatter-analysis.json"
ITEMTOHOME_REPORT = PROJECT / "research/evidence/native-itemtohome-callers-analysis.json"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event69-leave-history-analysis.json"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "infohistory_isil": "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    "history_isil": "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "mydicint_isil": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
    "string_isil": "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    "int32_isil": "127b9d75f2ffb3dcfdc59993988e58547866502c77156e652333cafe840c5b4f",
    "person_history_formatter_report": "5f72880d63e511375835f3cea538f850af58799f4cf5097fd7700c83a2768ea2",
    "itemtohome_report": "38c1574434b12d1aedf801602723be772a98ae1127b8b172ed1b611d34f318ea",
    "resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

RAW_WORDS = {
    0x00B476E8: 0x97FFDE76,  # person.set_live(true)
    0x00B476EC: 0x3904DA7F,  # _leave = false
    0x00B476F0: 0xB9413A68,  # load _feel
    0x00B476F4: 0x5100C908,  # _feel -= 50
    0x00B476F8: 0xB9013A68,  # store _feel
    0x00B476FC: 0x39004274,  # onchange = true
    0x00B47704: 0x940003B0,  # person.itemtohome()
    0x00B47730: 0x528008A8,  # personal payload event id 69
    0x00B47734: 0xB9002428,  # personal payload[1] = 69
    0x00B4773C: 0x97FFF6DA,  # person.addhistory(Int32[])
    0x00B47778: 0x528008A9,  # sect payload event id 69
    0x00B4777C: 0xB9002029,  # sect payload[0] = 69
    0x00B47788: 0xB8428268,  # load person.id at +0x28
    0x00B4778C: 0xB9002428,  # sect payload[1] = person.id
    0x00B4853C: 0x9400A98D,  # root.addhistorya(Int32[])
    0x00AF1C84: 0x52800021,  # personal output is String[1]
    0x00AF1CE4: 0x91008260,  # address list[0]
    0x00AF1CEC: 0x94119E1C,  # Int32.ToString()
    0x00AF1CF0: 0xAA0003F6,  # keep year text
    0x00AF1D4C: 0xAA1503E0,  # concat arg0 = event0
    0x00AF1D50: 0xAA1603E1,  # concat arg1 = list[0].ToString()
    0x00AF1D54: 0xAA1703E2,  # concat arg2 = event1
    0x00AF1D5C: 0x940C3C1B,  # four-string String.Concat
    0x00AF1D70: 0x97F95213,  # output[0] = concatenation
    0x00B45378: 0x90009968,  # root.ints["year"] string-key address
    0x00B4537C: 0x91366108,
    0x00B45380: 0xF9400101,
    0x00B45384: 0x97FF9801,  # mydicint.get_Item("year")
    0x00B4539C: 0xB9002260,  # list[0] = root.ints["year"]
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_call(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int, target: int) -> None:
    word = read_word(binary, segments, pc)
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"{pc:#x} is not an ARM64 BL: {word:#010x}")
    actual = pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)
    if actual != target:
        raise ValueError(f"{pc:#x} calls {actual:#x}, expected {target:#x}")


def string_binding(binary: bytes, segments: list[tuple[int, int, int, str]], metadata: bytes,
                   key: str, adrp_pc: int, add_pc: int, register: int) -> dict:
    slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
    literal_index, literal = decode_string_literal_handle(metadata, handle)
    if literal != key:
        raise ValueError(f"StringLiteral at {slot:#x} is {literal!r}, expected {key!r}")
    return {
        "slot_va": hex(slot),
        "handle": hex(handle),
        "metadata_string_literal_index": literal_index,
        "literal": literal,
    }


def decode_history_target(binary: bytes, segments: list[tuple[int, int, int, str]],
                          table_base: int, branch_base: int, event_id: int, table_index: int) -> dict:
    entry = table_base + table_index * 2
    halfword = struct.unpack_from("<H", binary, file_offset_for_va(segments, entry, 2))[0]
    target = branch_base + (halfword << 2)
    return {"event_id": event_id, "table_index": table_index, "entry_va": hex(entry),
            "entry_halfword": hex(halfword), "branch_target_va": hex(target)}


def main() -> None:
    inputs = {
        "unityframework": UNITY,
        "metadata": METADATA,
        "person_isil": PERSON_ISIL,
        "person_cs": PERSON_CS,
        "infohistory_isil": INFOHISTORY_ISIL,
        "history_isil": HISTORY_ISIL,
        "root_isil": ROOT_ISIL,
        "mydicint_isil": MYDICINT_ISIL,
        "string_isil": STRING_ISIL,
        "int32_isil": INT32_ISIL,
        "person_history_formatter_report": PERSON_HISTORY_FORMATTER_REPORT,
        "itemtohome_report": ITEMTOHOME_REPORT,
        "resources": RESOURCES,
    }
    source_hashes = {name: sha256(path) for name, path in inputs.items()}
    if source_hashes != EXPECTED_HASHES:
        raise ValueError(f"event-69 evidence source hashes changed: {source_hashes}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    for address, expected in RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"event-69 instruction changed at {address:#x}: {actual:#010x}")

    verify_call(binary, segments, 0x00B476E8, 0x00B3F0C0)
    verify_call(binary, segments, 0x00B47704, 0x00B485C4)
    verify_call(binary, segments, 0x00B4773C, 0x00B452A4)
    verify_call(binary, segments, 0x00B4853C, 0x00B72B70)
    verify_call(binary, segments, 0x00B45384, 0x00B2B388)
    verify_call(binary, segments, 0x00AF1CEC, 0x00F5955C)
    verify_call(binary, segments, 0x00AF1D5C, 0x00E00DC8)

    person = PERSON_ISIL.read_text(encoding="utf-8")
    person_fields = PERSON_CS.read_text(encoding="utf-8")
    infohistory = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    history = HISTORY_ISIL.read_text(encoding="utf-8")
    person_leave = method_body(person, "System.Void leaveevent()")
    person_addhistory = method_body(person, "System.Void addhistory(System.Int32[] list)")
    root_addhistory = method_body(
        ROOT_ISIL.read_text(encoding="utf-8"),
        "System.Void addhistorya(System.Int32[] list)",
    )
    year_dictionary_getter = method_body(
        MYDICINT_ISIL.read_text(encoding="utf-8"),
        "System.Int64 get_Item(System.String i)",
    )
    string_concat = method_body(
        STRING_ISIL.read_text(encoding="utf-8"),
        "System.String Concat(System.String str0, System.String str1, System.String str2, System.String str3)",
    )
    int32_to_string = method_body(INT32_ISIL.read_text(encoding="utf-8"), "System.String ToString()")
    info_re = method_body(infohistory, "System.String[] re(System.Int32[] list)")
    sect_re = method_body(history, "System.String[] re(System.Int32[] list)")
    expected_fields = (
        "public bool onchange; //Field offset: 0x10",
        "public int id; //Field offset: 0x28",
        "public bool _live; //Field offset: 0x60",
        "public bool _leave; //Field offset: 0x136",
        "public int _feel; //Field offset: 0x138",
    )
    if any(field not in person_fields for field in expected_fields):
        raise ValueError("event-69 person field offsets changed")
    for line in (
        "0x00B476DC MOVZ W20, 0x1",
        "0x00B476E8 BL 0xB3F0C0",
        "0x00B476EC STRB W31, [X19 + 0x136]",
        "0x00B476F4 SUB W8, W8, 0x32",
        "0x00B476FC STRB W20, [X19 + 0x10]",
        "0x00B47704 BL 0xB485C4",
        "0x00B4773C BL 0xB452A4",
        "0x00B4853C BL 0xB72B70",
    ):
        if line not in person_leave:
            raise ValueError(f"event-69 leave callback instruction changed: {line}")
    if "0x00B47730 MOVZ W8, 0x45" not in person_leave or "0x00B47734 STR W8, [X1 + 0x24]" not in person_leave:
        raise ValueError("event-69 personal-history payload changed")
    if "0x00B47778 MOVZ W9, 0x45" not in person_leave or "0x00B47788 LDUR W8, [X19 + 0x28]" not in person_leave:
        raise ValueError("event-69 sect-history payload changed")
    if "0x00B452A4" not in person_addhistory or "0x00B72B70" not in root_addhistory:
        raise ValueError("event-69 personal/sect history callback targets changed")

    itemtohome = json.loads(ITEMTOHOME_REPORT.read_text(encoding="utf-8"))
    itemtohome_sites = itemtohome.get("direct_call_inventory", {}).get("call_sites", [])
    if (itemtohome.get("status") != "PASS_HASH_PINNED_DIRECT_CALL_INVENTORY_AND_CORRECTED_EVENT_CASES"
        or not any(site.get("address") == "0xb47704" and site.get("target") == "0xb485c4"
                   and site.get("caller") == "System.Void leaveevent()" for site in itemtohome_sites)):
        raise ValueError("hash-pinned itemtohome caller evidence no longer includes event69 leave expiry")

    sect_table = 0x001A99FC6
    sect_branch_base = 0x00AD9404
    sect_event = decode_history_target(binary, segments, sect_table, sect_branch_base, 69, 69 - 67)
    info_table = add_target(binary, 0x00AF1720, 10, adrp_target(binary, 0x00AF171C, 10))
    info_branch_base = adr_target(binary, 0x00AF1724, 11)
    info_event = decode_history_target(binary, segments, info_table, info_branch_base, 69, 69 - 2)
    if (sect_event != {"event_id": 69, "table_index": 2, "entry_va": "0x1a99fca",
                       "entry_halfword": "0xeaa", "branch_target_va": "0xadceac"}
        or info_table != 0x001A9A3BA
        or info_event != {"event_id": 69, "table_index": 67, "entry_va": "0x1a9a440",
                          "entry_halfword": "0x151", "branch_target_va": "0xaf1c78"}):
        raise ValueError("event-69 personal or sect history.re dispatch table changed")

    resource_bindings = {
        "sect": {
            "event0": string_binding(binary, segments, metadata, "event0", 0x00ADCEE4, 0x00ADCEE8, 8),
            "event1": string_binding(binary, segments, metadata, "event1", 0x00ADCF28, 0x00ADCF2C, 8),
            "name": string_binding(binary, segments, metadata, "name", 0x00ADCF88, 0x00ADCF8C, 8),
            "eventt690": string_binding(binary, segments, metadata, "eventt690", 0x00ADCFBC, 0x00ADCFC0, 8),
        },
        "personal": {
            "event0": string_binding(binary, segments, metadata, "event0", 0x00AF1CB8, 0x00AF1CBC, 8),
            "event1": string_binding(binary, segments, metadata, "event1", 0x00AF1D04, 0x00AF1D08, 8),
            "eventt690": string_binding(binary, segments, metadata, "eventt690", 0x00AF1D30, 0x00AF1D34, 8),
        },
    }
    if "MOVZ W1, 0x3" not in sect_re or "MOVZ W1, 0x1" not in info_re:
        raise ValueError("event-69 personal or sect history output array size changed")
    for store in ("0x00ADCF64 BL 0x9465BC", "0x00ADCFA8 BL 0x9465BC", "0x00ADCFE0 BL 0x9465BC"):
        if store not in sect_re:
            raise ValueError(f"event-69 sect formatter output slot changed: {store}")
    if "0x00AF1D70 BL 0x9465BC" not in info_re:
        raise ValueError("event-69 personal formatter output slot changed")
    event69_personal_flow = (
        "0x00AF1C84 MOVZ W1, 0x1",  # one-element String[] output
        "0x00AF1CCC LDR X3, [X24]",
        "0x00AF1CD4 BL 0xCC027C",  # event0 localized resource
        "0x00AF1CE0 LDR X21, [X31 + 0x18]",  # event0 text
        "0x00AF1CE4 ADD X0, X19, 0x20",  # list[0]
        "0x00AF1CEC BL 0xF5955C",  # Int32.ToString()
        "0x00AF1CF0 MOV X22, X0",  # year text
        "0x00AF1D04 ADRP X8, 0x1379000",  # event1
        "0x00AF1D18 BL 0xCC027C",
        "0x00AF1D2C LDR X23, [X31 + 0x18]",  # event1 text
        "0x00AF1D30 ADRP X8, 0x137A000",  # eventt690
        "0x00AF1D44 BL 0xCC027C",
        "0x00AF1D48 LDR X3, [X31 + 0x18]",  # eventt690 text
        "0x00AF1D4C MOV X0, X21",
        "0x00AF1D50 MOV X1, X22",
        "0x00AF1D54 MOV X2, X23",
        "0x00AF1D5C BL 0xE00DC8",  # String.Concat(str0, str1, str2, str3)
        "0x00AF1D70 BL 0x9465BC",  # output[0] = concatenation
    )
    if any(line not in info_re for line in event69_personal_flow):
        raise ValueError("event-69 personal formatter concatenation/data flow changed")
    if ("0x00B45384 BL 0xB2B388" not in person_addhistory
        or "0x00B4539C STR W0, [X19 + 0x20]" not in person_addhistory
        or "0x00B2B388" not in year_dictionary_getter
        or "0x00F5955C" not in int32_to_string
        or "0x00E00DC8" not in string_concat):
        raise ValueError("event-69 year prefix, Int32 formatting or four-string concat mapping changed")

    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    if (resources.get("event0") != "第" or resources.get("event1") != "年 "
        or resources.get("eventt690") != "失蹤多年之後，突然又回到了宗門。無人知道其這些年經歷了什麼"):
        raise ValueError("event69 personal or sect history localized resource changed")
    year_key_binding = string_binding(binary, segments, metadata, "year", 0x00B45378, 0x00B4537C, 8)
    person_history_formatter = json.loads(PERSON_HISTORY_FORMATTER_REPORT.read_text(encoding="utf-8"))
    year_relation = person_history_formatter.get("year_field_relation", {})
    if ("root.ints['year']" not in year_relation.get("observation", "")
        or "payload element 0" not in year_relation.get("observation", "")):
        raise ValueError("the pinned person.addhistory root.ints['year'] writer relation is missing")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT69_LEAVE_EXPIRY_EFFECTS_AND_PERSONAL_AND_SECT_HISTORY_FORMATTERS",
        "target": {
            "application": "/Applications/建立門派.app/Wrapper/ProductName.app",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_HASHES["unityframework"],
        },
        "authority": "Shipped ARM64 instruction words, hash-pinned Cpp2IL ISIL and TextAsset resource export; static only",
        "expiry_effects": {
            "branch": "person.leaveevent eventNum == 69 at 0x00B476DC",
            "set_live": {"call_va": "0x00B476E8", "target_va": "0x00B3F0C0", "value": True},
            "leave_field": {"offset": "0x136", "value": False},
            "feel_field": {"offset": "0x138", "arithmetic": "signed Int32 subtract 50"},
            "onchange_field": {"offset": "0x10", "value": True},
            "itemtohome": {"call_va": "0x00B47704", "target_va": "0x00B485C4", "method": "person.itemtohome()"},
        },
        "history_writers": {
            "personal": {"call_va": "0x00B4773C", "target_va": "0x00B452A4",
                         "method": "person.addhistory(System.Int32[] list)",
                         "input_array": [0, 69], "input_array_length": 2,
                         "stored_formatter_input": ["root.ints['year']", 69],
                         "year_source": {"method": "mydicint.get_Item(System.String i)",
                                         "key": year_key_binding, "getter_call_va": "0x00B45384",
                                         "write_va": "0x00B4539C",
                                         "basis": "person.addhistory overwrites list[0] with root.ints['year'] before appending the same array to person.history"}},
            "sect": {"call_va": "0x00B4853C", "target_va": "0x00B72B70",
                     "method": "root.addhistorya(System.Int32[] list)",
                     "input_array": [69, "person.id"], "input_array_length": 2},
        },
        "history_formatters": {
            "personal": {"table": {"base_va": hex(info_table), "branch_base_va": hex(info_branch_base), **info_event},
                         "branch_target_va": info_event["branch_target_va"], "output_segment_count": 1,
                         "resource_keys": ["event0", "event1", "eventt690"],
                         "output_text_components": ["event0", "list[0].ToString()", "event1", "eventt690"],
                         "output_string_concat": {"method": "System.String Concat(System.String str0, System.String str1, System.String str2, System.String str3)",
                                                  "call_va": "0x00AF1D5C", "arguments_in_order": ["event0", "list[0].ToString()", "event1", "eventt690"]},
                         "literal_bindings": resource_bindings["personal"]},
            "sect": {"table": {"base_va": hex(sect_table), "branch_base_va": hex(sect_branch_base), **sect_event},
                     "branch_target_va": sect_event["branch_target_va"], "output_segment_count": 3,
                     "output_slots": [["event0", "year.ToString()", "event1"], ["name{list[1]}"], ["eventt690"]],
                     "literal_bindings": resource_bindings["sect"]},
        },
        "resource_text": {key: resources[key] for key in ("event0", "event1", "eventt690")},
        "source_hashes": source_hashes,
        "limitations": [
            "The local itemtohome mirror applies only when all equipment slot and item records are known; unknown imported equipment remains unresolved.",
            "Original-app event69 expiry replay, history persistence, Unity RNG parity and visual layout were not observed.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event69 effects, year writer, four-part personal formatter, three-part sect formatter and localized resources are hash-pinned")
    print("LIMIT: unknown itemtohome inputs and controlled original-app runtime/UI comparison remain unverified")


if __name__ == "__main__":
    main()
