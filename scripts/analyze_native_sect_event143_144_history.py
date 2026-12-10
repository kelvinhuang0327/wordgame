#!/usr/bin/env python3
"""Pin the event143/144 sect-history writers, dispatch, formatter slots and resources."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from analyze_native_person_history_formatter import (
    branch_target as bl_target,
    conditional_branch_target,
    decode_halfword,
    decode_string_literal_handle,
    method_body,
    read_word,
    unconditional_branch_target,
)
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-sect-history-events143-144-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    RESOURCE_EXPORT: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

SECOND_TABLE_VA = 0x001A9A050
SECOND_TABLE_BRANCH_BASE_VA = 0x00ADA76C
EVENT_TARGETS = {143: 0x00AE5500, 144: 0x00AE6C10}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_hashes() -> dict[str, str]:
    actual = {}
    for path, expected in EXPECTED_HASHES.items():
        value = digest(path)
        if value != expected:
            raise ValueError(f"source hash changed for {path}: expected {expected}, got {value}")
        actual[str(path.relative_to(PROJECT) if path.is_relative_to(PROJECT) else path)] = value
    return actual


def adr_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0x9F000000 != 0x10000000:
        raise ValueError(f"{pc:#x} is not ADR: {word:#010x}")
    immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 0x3)
    if immediate & (1 << 20):
        immediate -= 1 << 21
    return pc + immediate


def string_handle(binary: bytes, segments: list[tuple[int, int, int, str]], metadata: bytes,
                  adrp_pc: int, add_pc: int, register: int) -> dict[str, object]:
    slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
    literal_index, literal = decode_string_literal_handle(metadata, handle)
    return {
        "slot_va": f"0x{slot:x}",
        "handle": f"0x{handle:x}",
        "metadata_string_literal_index": literal_index,
        "literal": literal,
    }


def main() -> None:
    source_hashes = verify_hashes()
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    person = PERSON_ISIL.read_text(encoding="utf-8")
    root = ROOT_ISIL.read_text(encoding="utf-8")
    history = HISTORY_ISIL.read_text(encoding="utf-8")
    resources = json.loads(RESOURCE_EXPORT.read_text(encoding="utf-8"))

    addday = method_body(person, "System.Void addday()")
    addhistorya = method_body(root, "System.Void addhistorya(System.Int32[] list)")
    history_re = method_body(history, "System.String[] re(System.Int32[] list)")
    personal_writer_sites = {
        143: [
            ("source", "X19", "0x00B21BE4 MOV X0, X19", "0x00B21BEC BL 0xB452A4"),
            ("candidate", "X20", "0x00B21C38 MOV X0, X20", "0x00B21C40 BL 0xB452A4"),
        ],
        144: [
            ("source", "X19", "0x00B21F68 MOV X0, X19", "0x00B21F70 BL 0xB452A4"),
            ("candidate", "X20", "0x00B21FBC MOV X0, X20", "0x00B21FC4 BL 0xB452A4"),
        ],
    }
    for event_id, writers in personal_writer_sites.items():
        previous_call = -1
        for owner, register, receiver_instruction, call_instruction in writers:
            if receiver_instruction not in addday or call_instruction not in addday:
                raise ValueError(f"event{event_id} {owner} personal-history writer changed")
            call_index = addday.index(call_instruction)
            if call_index <= previous_call:
                raise ValueError(f"event{event_id} personal addhistory owner order changed")
            previous_call = call_index
    if "0x00B21C64 MOVZ W1, 0x3" not in addday or "0x00B21CB0 BL 0xB72B70" not in addday:
        raise ValueError("event143 sect-history writer callsite changed")
    if "0x00B21FEC BL 0xA549C4" not in addday or "0x00B22034 BL 0xB72B70" not in addday:
        raise ValueError("event144 sect-history writer callsite changed")
    for pc, instruction in {
        "0x00B21C8C": "LDUR W9, [X20 + 0x28]",
        "0x00B21C90": "STR W9, [X1 + 0x24]",
        "0x00B21C9C": "LDUR W8, [X19 + 0x28]",
        "0x00B21CA0": "STR W8, [X1 + 0x28]",
        "0x00B22010": "LDUR W9, [X20 + 0x28]",
        "0x00B22014": "STR W9, [X1 + 0x24]",
        "0x00B22020": "LDUR W8, [X19 + 0x28]",
        "0x00B22024": "STR W8, [X1 + 0x28]",
    }.items():
        if f"{pc} {instruction}" not in addday:
            raise ValueError(f"event143/144 sect-history payload field changed at {pc}")
    if "0x00B72D1C BL 0xAD0C04" not in addhistorya:
        raise ValueError("root.addhistorya no longer forwards rows to history.re")
    if "0x00AD93E0 SUB W9, W8, 0x43" not in history_re:
        raise ValueError("history.re primary dispatch range check changed")

    first_range_target = conditional_branch_target(binary, segments, 0x00AD93E8)
    if first_range_target != 0x00AE1B74:
        raise ValueError(f"history.re high-event range route changed: {first_range_target:#x}")
    if read_word(binary, segments, 0x00AE1B74) != 0xD2800014:
        raise ValueError("high-event route no longer clears X20 before the table dispatch")
    table_va = add_target(binary, 0x00AE1B88, 9, adrp_target(binary, 0x00AE1B84, 9))
    branch_base = adr_target(binary, segments, 0x00AE1B8C)
    if table_va != SECOND_TABLE_VA or branch_base != SECOND_TABLE_BRANCH_BASE_VA:
        raise ValueError(f"history.re high-event table changed: {table_va:#x}/{branch_base:#x}")

    dispatch = {}
    for event_id, expected_target in EVENT_TARGETS.items():
        index = event_id - 0x88
        entry_va = table_va + index * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target = branch_base + (halfword << 2)
        if target != expected_target:
            raise ValueError(f"event {event_id} target changed: {target:#x}")
        dispatch[str(event_id)] = {
            "index_after_sub_0x88": index,
            "entry_va": f"0x{entry_va:x}",
            "entry_halfword": f"0x{halfword:04x}",
            "branch_target_va": f"0x{target:x}",
            "basis": "hash-pinned raw ARM64 ADRP/ADD/ADR/LDRH/ADD/BR table decode",
        }

    output_stores = {}
    store_sites = {
        143: [(0, 0x00AE55B4, 0x00AE55B8), (1, 0x00AE55F8, 0x00AE55FC),
              (2, 0x00AE5630, 0x00AE5634), (3, 0x00AE566C, 0x00AE5670),
              (4, 0x00AE56A4, 0x00AE56A8)],
        144: [(0, 0x00AE6CC4, 0x00AE6CC8), (1, 0x00AE6D08, 0x00AE6D0C),
              (2, 0x00AE6D40, 0x00AE6D44), (3, 0x00AE6D7C, 0x00AE6D80),
              (4, 0x00AE6DB4, 0x00AE6DB8)],
    }
    for event_id, sites in store_sites.items():
        stores = []
        for index, index_pc, call_pc in sites:
            instruction = read_word(binary, segments, index_pc)
            expected_index_instruction = 0xD2800001 if index == 0 else (0x52800001 | (index << 5))
            if instruction != expected_index_instruction:
                raise ValueError(f"event{event_id} output index {index} changed at {index_pc:#x}")
            helper = bl_target(binary, segments, call_pc)
            if helper != 0x009465BC:
                raise ValueError(f"event{event_id} output store helper changed: {helper:#x}")
            stores.append({"index": index, "index_instruction_va": f"0x{index_pc:x}",
                           "store_call_va": f"0x{call_pc:x}", "store_helper_va": f"0x{helper:x}"})
        output_stores[str(event_id)] = stores

    literal_bindings = {
        "event143": {
            "event0": string_handle(binary, segments, metadata, 0x00AE5538, 0x00AE553C, 8),
            "event1": string_handle(binary, segments, metadata, 0x00AE557C, 0x00AE5580, 8),
            "name": string_handle(binary, segments, metadata, 0x00AE55DC, 0x00AE55E0, 19),
            "eventt1430": string_handle(binary, segments, metadata, 0x00AE5610, 0x00AE5614, 8),
            "eventt1431": string_handle(binary, segments, metadata, 0x00AE5684, 0x00AE5688, 8),
        },
        "event144": {
            "event0": string_handle(binary, segments, metadata, 0x00AE6C48, 0x00AE6C4C, 8),
            "event1": string_handle(binary, segments, metadata, 0x00AE6C8C, 0x00AE6C90, 8),
            "name": string_handle(binary, segments, metadata, 0x00AE6CEC, 0x00AE6CF0, 19),
            "eventt1430": string_handle(binary, segments, metadata, 0x00AE6D20, 0x00AE6D24, 8),
            "eventt1440": string_handle(binary, segments, metadata, 0x00AE6D94, 0x00AE6D98, 8),
        },
    }
    expected_literals = {
        "event143": {"event0": "event0", "event1": "event1", "name": "name",
                     "eventt1430": "eventt1430", "eventt1431": "eventt1431"},
        "event144": {"event0": "event0", "event1": "event1", "name": "name",
                     "eventt1430": "eventt1430", "eventt1440": "eventt1440"},
    }
    if {event_id: {key: value["literal"] for key, value in values.items()}
            for event_id, values in literal_bindings.items()} != expected_literals:
        raise ValueError("event143/144 literal bindings changed")
    expected_text = {
        "eventt1430": "被",
        "eventt1431": "的溫柔所打動，心中升起了與之一生一世的想法，卻意外得知對方竟只是將自己作為亡妻的替身，怒火中燒，只願與之一刀兩斷",
        "eventt1440": "的溫柔所打動，心中升起了與之一生一世的想法，卻意外得知對方竟只是將自己作為亡夫的替身，怒火中燒，只願與之一刀兩斷",
    }
    if {key: resources.get(key) for key in expected_text} != expected_text:
        raise ValueError("event143/144 referenced TextAsset resources changed")

    if read_word(binary, segments, 0x00AE550C) != 0x528000A1 or read_word(binary, segments, 0x00AE6C1C) != 0x528000A1:
        raise ValueError("event143/144 five-segment arrays changed")
    if "0x00B21C7C MOVZ W9, 0x8F" not in addday or "0x00B22000 MOVZ W9, 0x90" not in addday:
        raise ValueError("event143/144 sect row IDs changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT143_144_SECT_WRITERS_AND_FORMATTERS",
        "target": {
            "unityframework_sha256": source_hashes[str(UNITY)],
            "metadata_sha256": source_hashes[str(METADATA)],
            "architecture": "arm64",
        },
        "source_hashes": source_hashes,
        "writers": {
            "personal_history": {
                str(event_id): [
                    {"owner": owner, "person_register": register,
                     "receiver_instruction": receiver_instruction,
                     "addhistory_call_instruction": call_instruction}
                    for owner, register, receiver_instruction, call_instruction in writers
                ]
                for event_id, writers in personal_writer_sites.items()
            },
            "personal_history_order": "source X19 then candidate X20 for both event 143 and event 144",
            "event143": {"writer_method": "person.addday()", "row": [143, "candidatePersonId", "sourcePersonId"],
                          "row_length": 3, "addhistorya_call_va": "0xb21cb0", "basis": "hash-pinned person.addday raw ISIL"},
            "event144": {"writer_method": "person.addday()", "row": [144, "candidatePersonId", "sourcePersonId"],
                          "row_length": 3, "addhistorya_call_va": "0xb22034", "basis": "hash-pinned person.addday raw ISIL"},
            "forwarder": {"method": "root.addhistorya(System.Int32[] list)", "history_re_call_va": "0xb72d1c",
                          "basis": "hash-pinned root.addhistorya raw ISIL"},
        },
        "dispatch": {
            "first_range_branch_target": f"0x{first_range_target:x}",
            "second_table_va": f"0x{table_va:x}",
            "second_table_index_expression": "eventId - 0x88",
            "second_table_branch_base_va": f"0x{branch_base:x}",
            "events": dispatch,
        },
        "formatters": {
            "input_shape": "[eventId, candidatePersonId, sourcePersonId]",
            "year_source": "root.ints['year']; the formatter directly pins event0 + Int32.ToString(year) + event1 in slot 0, consistent with other sect history.re formatters",
            "output_segment_count": 5,
            "output_store_slots": output_stores,
            "event143_output_slots": [
                ["event0", "year.ToString()", "event1"], ["name{list[1]}"], ["eventt1430"],
                ["name{list[2]}"], ["eventt1431"],
            ],
            "event144_output_slots": [
                ["event0", "year.ToString()", "event1"], ["name{list[1]}"], ["eventt1430"],
                ["name{list[2]}"], ["eventt1440"],
            ],
            "literal_bindings": literal_bindings,
            "resource_text": {key: resources[key] for key in expected_text},
        },
        "limitations": [
            "The analyzer pins static dispatch, writer, handle, and store-call evidence; it does not execute the original app.",
            "The native segment order and resource bindings are pinned; exact original-app line wrapping/layout is not compared against a controlled runtime capture.",
            "The prototype can render only when root.ints['year'] and both person names are available; runtime fallback behavior for missing references is not established.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event143/144 candidate/source writers, high-event dispatch, five-segment formatters, literal handles, and localized resources pinned")
    print("LIMIT: original-app chronicle layout and controlled runtime comparison remain unverified")


if __name__ == "__main__":
    main()
