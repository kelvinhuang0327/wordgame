#!/usr/bin/env python3
"""Pin the native personal-history formatter branch for guest event 55."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from analyze_native_event51_callbacks import decode_slot, read_word  # noqa: E402
from analyze_native_person_history_formatter import decode_halfword  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    METADATA,
    UNITY,
    macho_segments,
)

INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event55-personal-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

EVENT_ID = 55
TABLE_VA = 0x01A9A3BA
BRANCH_BASE = 0x00AF1734
RESOURCE_SITES = {
    "event0": (0x00AF6BB0, 0x00AF6BB4),
    "event1": (0x00AF6C18, 0x00AF6C1C),
    "fami": (0x00AF6C68, 0x00AF6C6C),
    "de": (0x00AF6CB4, 0x00AF6CB8),
    "info": (0x00AF6D18, 0x00AF6D1C),
    "eventt550": (0x00AF946C, 0x00AF9470),
    "name": (0x00AF94B8, 0x00AF94BC),
    "eventt551": (0x00AF94EC, 0x00AF94F0),
    "equip": (0x00AF954C, 0x00AF9550),
    "_": (0x00AF9558, 0x00AF955C),
}
RESOURCE_USE = {
    "event0": {"role": "localized-text", "call_pc": 0x00AF6BCC, "call_target": 0x00CC027C},
    "event1": {"role": "localized-text", "call_pc": 0x00AF6C2C, "call_target": 0x00CC027C},
    "fami": {"role": "dynamic-reference-token-prefix", "format_call_pc": 0x00AF6C78,
             "format_call_target": 0x00DF466C, "lookup_call_pc": 0x00AF6C90,
             "lookup_call_target": 0x00CC027C, "rendered_as": "fami{list[2]}"},
    "de": {"role": "localized-text", "call_pc": 0x00AF6CC8, "call_target": 0x00CC027C},
    "info": {"role": "dynamic-reference-token-prefix", "call_pc": 0x00AF6D28,
             "call_target": 0x00DF466C, "rendered_as": "info{list[3]}"},
    "eventt550": {"role": "localized-text", "call_pc": 0x00AF9488, "call_target": 0x00CC027C},
    "name": {"role": "dynamic-reference-token-prefix", "call_pc": 0x00AF94C8,
             "call_target": 0x00DF466C, "rendered_as": "name{list[4]}"},
    "eventt551": {"role": "localized-text", "call_pc": 0x00AF9500, "call_target": 0x00CC027C},
    "equip": {"role": "dynamic-equipment-token-prefix", "format_call_pc": 0x00AF956C,
              "format_call_target": 0x00E00DC8, "rendered_as": "equip{list[5]}_{list[6]}"},
    "_": {"role": "dynamic-equipment-token-separator", "format_call_pc": 0x00AF956C,
          "format_call_target": 0x00E00DC8, "rendered_as": "equip{list[5]}_{list[6]}"},
}
EXPECTED_LOCALIZED = {
    "event0": "第",
    "event1": "年 ",
    "de": "的",
    "eventt550": "對",
    "eventt551": "心生好感，贈送了法寶",
}
OUTPUT_INDEX_PCS = {
    "family_or_date": 0x00AF6CF4,
    "info": 0x00AF6D34,
    "eventt550": 0x00AF9494,
    "name": 0x00AF94D4,
    "eventt551": 0x00AF950C,
    "equipment": 0x00AF9578,
}
ISIL_ANCHORS = (
    "0x00AF6B68 MOV X22, X19",
    "0x00AF6B6C LDR W8, [X22 + 0x28]!",
    "0x00AF6B70 ADDS W31, W8, 0x1",
    "0x00AF6B74 B.EQ 0xAF9350",
    "0x00AF6D08 ADD X0, X19, 0x2C",
    "0x00AF94A8 ADD X0, X19, 0x30",
    "0x00AF9520 ADD X0, X19, 0x34",
    "0x00AF9530 CMP W8, 0x6",
    "0x00AF9534 B.LS 0xB07908",
    "0x00AF953C ADD X0, X19, 0x38",
    "0x00AF956C BL 0xE00DC8",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def path_label(path: Path) -> str:
    return str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    hashes = {path_label(path): sha(path.read_bytes()) for path in EXPECTED_HASHES}
    expected_hashes = {path_label(path): expected for path, expected in EXPECTED_HASHES.items()}
    require(hashes == expected_hashes, f"hash-pinned sources changed: {hashes}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    infohistory_isil = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    segments = macho_segments(binary)
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    for anchor in ISIL_ANCHORS:
        require(anchor in infohistory_isil, f"event-55 hash-pinned ISIL anchor changed: {anchor}")

    table_entry_va = TABLE_VA + 2 * (EVENT_ID - 2)
    branch_offset = decode_halfword(binary, segments, table_entry_va)
    branch_target = BRANCH_BASE + branch_offset * 4
    require(branch_target == 0x00AF6B44,
            f"event-55 infohistory dispatch moved: {branch_target:#x}")

    resource_slots = {}
    for key, (adrp_pc, add_pc) in RESOURCE_SITES.items():
        decoded = decode_slot(binary, metadata, segments, adrp_pc, add_pc)
        require(decoded["text"] == key,
                f"{key} literal changed at {adrp_pc:#x}: {decoded['text']!r}")
        decoded["slot_va"] = hex(decoded.pop("slot"))
        decoded["resource_asset_entry_for_literal_key"] = resources.get(key)
        decoded.update({name: (hex(value) if name.endswith("_pc") or name.endswith("_target") else value)
                        for name, value in RESOURCE_USE[key].items()})
        resource_slots[key] = decoded

    for key, expected_text in EXPECTED_LOCALIZED.items():
        require(resources.get(key) == expected_text,
                f"localized resource {key} changed: {resources.get(key)!r}")
    family_values = {str(code): resources.get(f"fami{code}") for code in range(8)}
    require(all(isinstance(value, str) and value for value in family_values.values()),
            f"event-55 family resources are incomplete: {family_values}")

    instruction_words = {
        "outer_array_length_6": 0x00AF6B50,
        "family_intro_array_length_5": 0x00AF6B7C,
        "no_family_sentinel_branch": 0x00AF6B74,
        **{f"output_{name}_index": address for name, address in OUTPUT_INDEX_PCS.items()},
    }
    observed_words = {
        name: read_word(binary, segments, address)
        for name, address in instruction_words.items()
    }
    expected_words = {
        "outer_array_length_6": 0x528000C1,
        "family_intro_array_length_5": 0x528000A1,
        "no_family_sentinel_branch": 0x54013EE0,
        "output_family_or_date_index": 0xD2800001,
        "output_info_index": 0x52800021,
        "output_eventt550_index": 0x52800041,
        "output_name_index": 0x52800061,
        "output_eventt551_index": 0x52800081,
        "output_equipment_index": 0x528000A1,
    }
    require(observed_words == expected_words,
            f"event-55 output segment assembly changed: {observed_words}")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_EVENT55_PERSONAL_HISTORY_FORMATTER",
        "target": {
            "unityframework_sha256": hashes[path_label(UNITY)],
            "metadata_sha256": hashes[path_label(METADATA)],
            "infohistory_isil_sha256": hashes[path_label(INFOHISTORY_ISIL)],
            "resources_sha256": hashes[path_label(RESOURCES)],
            "runtime_replay_performed": False,
        },
        "dispatch": {
            "event_id": EVENT_ID,
            "table_va": hex(TABLE_VA),
            "table_entry_va": hex(table_entry_va),
            "halfword_offset": hex(branch_offset),
            "branch_base": hex(BRANCH_BASE),
            "branch_target": hex(branch_target),
        },
        "formatter": {
            "input_layout": [
                "year", 55, "familyCodeOrMinusOne", "infoPersonId", "namePersonId",
                "equipmentCategoryId", "equipmentId",
            ],
            "payload_layout": [
                55, "familyCodeOrMinusOne", "infoPersonId", "namePersonId",
                "equipmentCategoryId", "equipmentId",
            ],
            "minimum_input_count": 7,
            "family_code_minus_one_behavior": "segment 0 contains only event0 + year + event1",
            "output_array_length": 6,
            "conditional_family_intro_array_length": 5,
            "ordered_output_segments": [
                "event0 + year + event1 [+ fami{list[2]} + de when list[2] != -1]",
                "info{list[3]}",
                "eventt550",
                "name{list[4]}",
                "eventt551",
                "equip{list[5]}_{list[6]}",
            ],
            "output_index_instruction_pcs": {key: hex(value) for key, value in OUTPUT_INDEX_PCS.items()},
            "payload_read_anchors": {
                "family_code_list_2": "X19 + 0x28",
                "info_person_id_list_3": "X19 + 0x2C",
                "name_person_id_list_4": "X19 + 0x30",
                "equipment_category_list_5": "X19 + 0x34",
                "equipment_id_list_6": "X19 + 0x38",
            },
            "no_family_branch_target": "0xaf9350",
            "resource_bindings": resource_slots,
            "localized_family_values": family_values,
            "minimum_input_count_guard_pcs": {
                "family_code_list_2": "0xaf6b60",
                "person_info_list_3": "0xaf6d00",
                "recipient_name_list_4": "0xaf949c",
                "equipment_category_list_5": "0xaf9518",
                "equipment_id_list_6": "0xaf9530",
            },
        },
        "instruction_words": {key: hex(value) for key, value in observed_words.items()},
        "method": "ARM64 Mach-O dispatch, input-index and output-array instruction decoding, literal-slot decoding, hash-pinned Cpp2IL ISIL, and localized resource extraction.",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path_label(OUTPUT)} sha256={sha(OUTPUT.read_bytes())}")


if __name__ == "__main__":
    main()
