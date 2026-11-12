#!/usr/bin/env python3
"""Pin the sect-history callback rows and formatters for events 145 and 146."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from analyze_native_person_history_formatter import (
    branch_target as bl_target,
    conditional_branch_target,
    decode_halfword,
    method_body,
    read_word,
)
from analyze_native_sect_event143_144_history import adr_target, string_handle
from extract_static_game_data import METADATA, UNITY, add_target, adrp_target, file_offset_for_va, macho_segments


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-sect-history-events145-146-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    STRING_ISIL: "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    RESOURCE_EXPORT: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

SECOND_TABLE_VA = 0x001A9A050
SECOND_TABLE_BRANCH_BASE_VA = 0x00ADA76C
EVENT_TARGETS = {145: 0x00AE6A24, 146: 0x00AE34D0}
STORE_SITES = {
    145: [(0, 0x00AE6AD8, 0x00AE6ADC), (1, 0x00AE6B1C, 0x00AE6B20),
          (2, 0x00AE6B54, 0x00AE6B58), (3, 0x00AE6B90, 0x00AE6B94),
          (4, 0x00AE6C04, 0x00AE6C08)],
    146: [(0, 0x00AE3584, 0x00AE3588), (1, 0x00AE35C8, 0x00AE35CC),
          (2, 0x00AE3600, 0x00AE3604), (3, 0x00AE363C, 0x00AE3640),
          (4, 0x00AE36B0, 0x00AE36B4)],
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_hashes() -> dict[str, str]:
    actual = {}
    for path, expected in EXPECTED_HASHES.items():
        value = digest(path)
        if value != expected:
            raise ValueError(f"source hash changed for {path}: expected {expected}, got {value}")
        key = str(path.relative_to(PROJECT) if path.is_relative_to(PROJECT) else path)
        actual[key] = value
    return actual


def main() -> None:
    source_hashes = verify_hashes()
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    root = ROOT_ISIL.read_text(encoding="utf-8")
    history = HISTORY_ISIL.read_text(encoding="utf-8")
    strings = STRING_ISIL.read_text(encoding="utf-8")
    resources = json.loads(RESOURCE_EXPORT.read_text(encoding="utf-8"))

    doevent = method_body(root, "System.Void doevent(System.Int32[] temp)")
    addhistorya = method_body(root, "System.Void addhistorya(System.Int32[] list)")
    history_re = method_body(history, "System.String[] re(System.Int32[] list)")
    concat = method_body(strings, "System.String Concat(System.String str0, System.String str1)")

    required_callback = (
        "0x00BD8DFC CMP W9, 0x91",
        "0x00BD8E00 B.EQ 0xBD9424",
        "0x00BD8E04 CMP W9, 0x92",
        "0x00BD8E08 B.NE 0xBD9CBC",
        "0x00BD8F44 MOV X0, X19",
        "0x00BD8F48 MOV X1, X20",
        "0x00BD8F4C BL 0xB72B70",
        "0x00BD9408 MOV X0, X19",
        "0x00BD940C MOV X1, X20",
        "0x00BD9410 BL 0xB72B70",
    )
    if any(instruction not in doevent for instruction in required_callback):
        raise ValueError("event145/146 callbacks no longer forward their ordered temp row to root.addhistorya")
    if "0x00B72D1C BL 0xAD0C04" not in addhistorya:
        raise ValueError("root.addhistorya no longer forwards sect rows into history.re")
    if "0x00AD93E0 SUB W9, W8, 0x43" not in history_re:
        raise ValueError("history.re high-event dispatch range check changed")

    first_range_target = conditional_branch_target(binary, segments, 0x00AD93E8)
    table_va = add_target(binary, 0x00AE1B88, 9, adrp_target(binary, 0x00AE1B84, 9))
    branch_base = adr_target(binary, segments, 0x00AE1B8C)
    if (first_range_target != 0x00AE1B74 or read_word(binary, segments, first_range_target) != 0xD2800014
        or table_va != SECOND_TABLE_VA or branch_base != SECOND_TABLE_BRANCH_BASE_VA):
        raise ValueError("history.re high-event table route changed")

    dispatch = {}
    for event_id, expected_target in EVENT_TARGETS.items():
        index = event_id - 0x88
        entry_va = table_va + index * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target = branch_base + (halfword << 2)
        if target != expected_target:
            raise ValueError(f"event {event_id} history.re target changed: {target:#x}")
        dispatch[str(event_id)] = {
            "table_index": index,
            "entry_va": f"0x{entry_va:x}",
            "entry_halfword": f"0x{halfword:04x}",
            "branch_target_va": f"0x{target:x}",
            "basis": "hash-pinned raw ARM64 ADRP/ADD/ADR/LDRH/ADD/BR table decode",
        }

    writer_evidence = {
        "145": {
            "branch_compare": "0x00BD8DFC",
            "branch_target": "0x00BD9424",
            "history_call": "0x00BD9410",
            "passed_row": "original temp Int32[] in X20",
        },
        "146": {
            "branch_compare": "0x00BD8E04",
            "branch_target": "fallthrough to event146 handler; 0x00BD9CBC is the non-146 branch",
            "history_call": "0x00BD8F4C",
            "passed_row": "original temp Int32[] in X20",
        },
    }

    literal_sites = {
        "145": {
            "event0": (0x00AE6A5C, 0x00AE6A60, 8),
            "event1": (0x00AE6AA0, 0x00AE6AA4, 8),
            "name": (0x00AE6B00, 0x00AE6B04, 19),
            "eventt1450": (0x00AE6B34, 0x00AE6B38, 8),
            "eventt1451": (0x00AE6BA8, 0x00AE6BAC, 8),
            "eventt1453": (0x00AE6BD4, 0x00AE6BD8, 8),
        },
        "146": {
            "event0": (0x00AE3508, 0x00AE350C, 8),
            "event1": (0x00AE354C, 0x00AE3550, 8),
            "name": (0x00AE35AC, 0x00AE35B0, 19),
            "eventt1450": (0x00AE35E0, 0x00AE35E4, 8),
            "eventt1451": (0x00AE3654, 0x00AE3658, 8),
            "eventt1460": (0x00AE3680, 0x00AE3684, 8),
        },
    }
    literal_bindings = {
        event_id: {
            key: string_handle(binary, segments, metadata, *site)
            for key, site in sites.items()
        }
        for event_id, sites in literal_sites.items()
    }
    expected_literals = {
        "145": {"event0": "event0", "event1": "event1", "name": "name",
                "eventt1450": "eventt1450", "eventt1451": "eventt1451", "eventt1453": "eventt1453"},
        "146": {"event0": "event0", "event1": "event1", "name": "name",
                "eventt1450": "eventt1450", "eventt1451": "eventt1451", "eventt1460": "eventt1460"},
    }
    if {event_id: {key: item["literal"] for key, item in values.items()}
            for event_id, values in literal_bindings.items()} != expected_literals:
        raise ValueError("event145/146 StringLiteral handles changed")

    expected_resource_text = {
        "eventt1450": "被",
        "eventt1451": "的溫柔所打動，心中升起了與之一生一世的想法。",
        "eventt1453": "於是兩人結為了道侶。他們心中歡悅，突破機率增加10%",
        "eventt1460": "掌門阻止了他們結為道侶的請求，兩人心中鬱壘，突破機率減少5%",
    }
    if {key: resources.get(key) for key in expected_resource_text} != expected_resource_text:
        raise ValueError("event145/146 sect formatter resource text changed")

    output_stores = {}
    for event_id, sites in STORE_SITES.items():
        stores = []
        for index, index_pc, call_pc in sites:
            expected_index = 0xD2800001 if index == 0 else (0x52800001 | (index << 5))
            if read_word(binary, segments, index_pc) != expected_index:
                raise ValueError(f"event{event_id} output segment {index} index changed at {index_pc:#x}")
            helper = bl_target(binary, segments, call_pc)
            if helper != 0x009465BC:
                raise ValueError(f"event{event_id} output segment store helper changed: {helper:#x}")
            stores.append({"index": index, "index_instruction_va": f"0x{index_pc:x}",
                           "store_call_va": f"0x{call_pc:x}", "store_helper_va": f"0x{helper:x}"})
        output_stores[str(event_id)] = stores

    if (read_word(binary, segments, 0x00AE6A30) != 0x528000A1
        or read_word(binary, segments, 0x00AE34DC) != 0x528000A1
        or "0x00AE6B60 CMP W8, 0x2" not in history_re
        or "0x00AE360C CMP W8, 0x2" not in history_re):
        raise ValueError("event145/146 five-segment allocation or two-person payload gate changed")
    if ("Method: System.String Concat(System.String str0, System.String str1)" not in concat
        or "0x00DF466C " not in concat):
        raise ValueError("event145/146 tail concatenation target no longer maps to System.String.Concat")

    output_slots = {
        "145": [
            ["event0", "year.ToString()", "event1"],
            ["name{list[1]}"], ["eventt1450"], ["name{list[2]}"],
            ["eventt1451", "eventt1453", "System.String.Concat"],
        ],
        "146": [
            ["event0", "year.ToString()", "event1"],
            ["name{list[1]}"], ["eventt1450"], ["name{list[2]}"],
            ["eventt1451", "eventt1460", "System.String.Concat"],
        ],
    }
    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT145_146_SECT_HISTORY_FORMATTERS",
        "target": {"unityframework_sha256": source_hashes[str(UNITY)],
                   "metadata_sha256": source_hashes[str(METADATA)], "architecture": "arm64"},
        "source_hashes": source_hashes,
        "writers": {
            "payload_shape": "[eventId, firstParticipantId, secondParticipantId]",
            "payload_length": 3,
            "event145": writer_evidence["145"],
            "event146": writer_evidence["146"],
            "forwarder": {"method": "root.addhistorya(System.Int32[] list)",
                          "history_re_call_va": "0x00B72D1C"},
        },
        "dispatch": {"second_table_va": f"0x{table_va:x}",
                     "second_table_index_expression": "eventId - 0x88",
                     "second_table_branch_base_va": f"0x{branch_base:x}", "events": dispatch},
        "formatters": {
            "output_segment_count": 5,
            "output_slots": output_slots,
            "output_store_slots": output_stores,
            "literal_bindings": literal_bindings,
            "resource_text": expected_resource_text,
            "tail_concat_method": "System.String.Concat(System.String str0, System.String str1) at 0x00DF466C",
            "year_source": "root.ints['year']; formatter constructs event0 + year.ToString() + event1",
        },
        "limitations": [
            "The writer forwards the callback's two participant IDs in its input order; exact UI role labels are represented as first/second participant rather than inferred gender roles.",
            "The analyzer pins dispatch, stores, StringLiteral handles and text but does not execute the original app or compare native rendered layout.",
            "Prototype year fallback uses the local event season because callback-time root.ints['year'] refresh behavior is not observed for these records.",
            "Unity RNG parity, original-app selection interaction and overall gameplay equivalence remain unresolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event145/146 sect-history callback rows, high-event dispatch, five output slots, concatenated outcome tails and localized resources pinned")
    print("LIMIT: original-app callback-year timing, visual layout and controlled runtime comparison remain unverified")


if __name__ == "__main__":
    main()
