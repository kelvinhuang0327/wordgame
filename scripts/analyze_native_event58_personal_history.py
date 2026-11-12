#!/usr/bin/env python3
"""Pin the native personal and sect-history formatter routes for guest event 58."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from analyze_native_event51_callbacks import decode_slot, read_word  # noqa: E402
from analyze_native_person_history_formatter import (  # noqa: E402
    decode_halfword,
    unconditional_branch_target,
)
from extract_static_game_data import METADATA, UNITY, macho_segments  # noqa: E402

INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event58-personal-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

EVENT_ID = 58
INFOHISTORY_TABLE_VA = 0x01A9A3BA
INFOHISTORY_BRANCH_BASE = 0x00AF1734
HISTORY_TABLE_VA = 0x01A99F40
HISTORY_BRANCH_BASE = 0x00AD1D1C

RESOURCE_SITES = {
    "event0": (0x00AF4EB8, 0x00AF4EBC),
    "event1": (0x00AF4F04, 0x00AF4F08),
    "name": (0x00AF4F60, 0x00AF4F64),
    "eventt580": (0x00AF4FC0, 0x00AF4FC4),
    "fami": (0x00AF5004, 0x00AF5008),
    "de": (0x00AF5044, 0x00AF5048),
    "info": (0x00AF509C, 0x00AF50A0),
    "eventt581": (0x00AF99C8, 0x00AF99CC),
    "eventt582": (0x00AF99F4, 0x00AF99F8),
}

SECT_RESOURCE_SITES = {
    "event0": (0x00AD72F4, 0x00AD72F8),
    "event1": (0x00AD7338, 0x00AD733C),
    "name": (0x00AD7398, 0x00AD739C),
    "eventt580": (0x00AD73F8, 0x00AD73FC),
    "fami": (0x00AD743C, 0x00AD7440),
    "de": (0x00AD747C, 0x00AD7480),
    "info": (0x00AD74D8, 0x00AD74DC),
    "eventt581": (0x00ADA4B0, 0x00ADA4B4),
    "eventt582": (0x00ADA528, 0x00ADA52C),
}

RESOURCE_USE = {
    "event0": {"role": "localized-text", "call_pc": 0x00AF4ED4, "call_target": 0x00CC027C},
    "event1": {"role": "localized-text", "call_pc": 0x00AF4F18, "call_target": 0x00CC027C},
    "name": {
        "role": "dynamic-reference-token-prefix",
        "call_pc": 0x00AF4F70,
        "call_target": 0x00DF466C,
        "rendered_as": "name{selectedPersonId}",
    },
    "eventt580": {"role": "localized-text", "call_pc": 0x00AF4FD4, "call_target": 0x00CC027C},
    "fami": {
        "role": "dynamic-reference-token-prefix",
        "format_call_pc": 0x00AF5014,
        "format_call_target": 0x00DF466C,
        "lookup_call_pc": 0x00AF502C,
        "lookup_call_target": 0x00CC027C,
        "rendered_as": "fami{expiringPersonFamilyCode}",
    },
    "de": {"role": "localized-text", "call_pc": 0x00AF5058, "call_target": 0x00CC027C},
    "info": {
        "role": "dynamic-reference-token-prefix",
        "call_pc": 0x00AF50AC,
        "call_target": 0x00DF466C,
        "rendered_as": "info{expiringPersonId}",
    },
    "eventt581": {"role": "localized-text", "call_pc": 0x00AF99DC, "call_target": 0x00CC027C},
    "eventt582": {"role": "localized-text", "call_pc": 0x00AF9A08, "call_target": 0x00CC027C},
}

SECT_RESOURCE_USE = {
    "event0": {"role": "localized-text", "call_pc": 0x00AD7310, "call_target": 0x00CC027C},
    "event1": {"role": "localized-text", "call_pc": 0x00AD734C, "call_target": 0x00CC027C},
    "name": {
        "role": "dynamic-reference-token-prefix",
        "first_call_pc": 0x00AD73A8,
        "second_call_pc": 0x00ADA504,
        "call_target": 0x00DF466C,
        "rendered_as": "name{selectedPersonId} in segments 1 and 5",
    },
    "eventt580": {"role": "localized-text", "call_pc": 0x00AD740C, "call_target": 0x00CC027C},
    "fami": {
        "role": "dynamic-reference-token-prefix",
        "format_call_pc": 0x00AD744C,
        "format_call_target": 0x00DF466C,
        "rendered_as": "fami{expiringPersonFamilyCode}",
    },
    "de": {"role": "localized-text", "call_pc": 0x00AD7490, "call_target": 0x00CC027C},
    "info": {
        "role": "dynamic-reference-token-prefix",
        "call_pc": 0x00AD74E8,
        "call_target": 0x00DF466C,
        "rendered_as": "info{expiringPersonId}",
    },
    "eventt581": {"role": "localized-text", "call_pc": 0x00ADA4C4, "call_target": 0x00CC027C},
    "eventt582": {"role": "localized-text", "call_pc": 0x00ADA53C, "call_target": 0x00CC027C},
}

OUTPUT_INDEX_PCS = {
    "date": 0x00AF4F3C,
    "selected_person_name": 0x00AF4F7C,
    "family_relation": 0x00AF5078,
    "expiring_person_info": 0x00AF50B8,
    "unrequited_love_suffix": 0x00AF9A24,
}

SECT_OUTPUT_INDEX_PCS = {
    "date": 0x00AD7370,
    "selected_person_name": 0x00AD73B4,
    "family_relation": 0x00AD74B0,
    "expiring_person_info": 0x00AD74F4,
    "unrequited_love_prefix": 0x00ADA4D0,
    "selected_person_name_repeat": 0x00ADA510,
    "unrequited_love_suffix": 0x00ADA54C,
}

SECT_OUTPUT_STORE_PCS = {
    "date": 0x00AD7374,
    "selected_person_name": 0x00AD73B8,
    "family_relation": 0x00AD74B4,
    "expiring_person_info": 0x00AD74F8,
    "unrequited_love_prefix": 0x00ADA4D4,
    "selected_person_name_repeat": 0x00ADA514,
    "unrequited_love_suffix": 0x00ADA550,
}

SECT_BRANCH_PCS = {
    "family_relation_to_suffix": 0x00AD74FC,
    "suffix_to_return": 0x00ADA554,
}

EXPECTED_LOCALIZED = {
    "event0": "第",
    "event1": "年 ",
    "de": "的",
    "eventt580": "對",
    "eventt581": "一往情深，奈何落花有意流水無情，",
    "eventt582": "黯然神傷，突破率降低5%",
}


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
    segments = macho_segments(binary)
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))

    personal_entry_va = INFOHISTORY_TABLE_VA + 2 * (EVENT_ID - 2)
    personal_halfword = decode_halfword(binary, segments, personal_entry_va)
    personal_target_va = INFOHISTORY_BRANCH_BASE + personal_halfword * 4
    require(personal_target_va == 0x00AF4E78,
            f"event-58 infohistory dispatch moved: {personal_target_va:#x}")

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
            f"event-58 family resources are incomplete: {family_values}")

    sect_resource_slots = {}
    for key, (adrp_pc, add_pc) in SECT_RESOURCE_SITES.items():
        decoded = decode_slot(binary, metadata, segments, adrp_pc, add_pc)
        require(decoded["text"] == key,
                f"sect {key} literal changed at {adrp_pc:#x}: {decoded['text']!r}")
        decoded["slot_va"] = hex(decoded.pop("slot"))
        decoded["resource_asset_entry_for_literal_key"] = resources.get(key)
        decoded.update({name: (hex(value) if name.endswith("_pc") or name.endswith("_target") else value)
                        for name, value in SECT_RESOURCE_USE[key].items()})
        sect_resource_slots[key] = decoded

    instruction_words = {
        "array_length_5": 0x00AF4E84,
        "output_date_index_0": OUTPUT_INDEX_PCS["date"],
        "output_selected_person_index_1": OUTPUT_INDEX_PCS["selected_person_name"],
        "output_family_relation_index_2": OUTPUT_INDEX_PCS["family_relation"],
        "output_expiring_person_index_3": OUTPUT_INDEX_PCS["expiring_person_info"],
        "output_suffix_index_4": OUTPUT_INDEX_PCS["unrequited_love_suffix"],
        "sect_array_length_7": 0x00AD72C4,
        **{f"sect_output_index_{name}": address
           for name, address in SECT_OUTPUT_INDEX_PCS.items()},
        **{f"sect_output_store_{name}": address
           for name, address in SECT_OUTPUT_STORE_PCS.items()},
        **{f"sect_branch_{name}": address
           for name, address in SECT_BRANCH_PCS.items()},
        "sect_return_value": 0x00ADA76C,
        "sect_return_instruction": 0x00ADA78C,
    }
    observed_words = {
        name: read_word(binary, segments, address)
        for name, address in instruction_words.items()
    }
    require(observed_words["array_length_5"] == 0x528000A1,
            "event-58 personal history no longer allocates five output segments")
    expected_index_words = {
        "output_date_index_0": 0xD2800001,
        "output_selected_person_index_1": 0x52800021,
        "output_family_relation_index_2": 0x52800041,
        "output_expiring_person_index_3": 0x52800061,
        "output_suffix_index_4": 0x52800081,
    }
    require({key: observed_words[key] for key in expected_index_words} == expected_index_words,
            f"event-58 personal output segment order changed: {observed_words}")

    require(observed_words["sect_array_length_7"] == 0x528000E1,
            "event-58 sect history no longer allocates seven output segments")
    expected_sect_index_words = {
        "sect_output_index_date": 0xD2800001,
        "sect_output_index_selected_person_name": 0x52800021,
        "sect_output_index_family_relation": 0x52800041,
        "sect_output_index_expiring_person_info": 0x52800061,
        "sect_output_index_unrequited_love_prefix": 0x52800081,
        "sect_output_index_selected_person_name_repeat": 0x528000A1,
        "sect_output_index_unrequited_love_suffix": 0x528000C1,
    }
    require({key: observed_words[key] for key in expected_sect_index_words} == expected_sect_index_words,
            f"event-58 sect output segment order changed: {observed_words}")
    expected_sect_store_words = {
        "sect_output_store_date": 0x97F9BC92,
        "sect_output_store_selected_person_name": 0x97F9BC81,
        "sect_output_store_family_relation": 0x97F9BC42,
        "sect_output_store_expiring_person_info": 0x97F9BC31,
        "sect_output_store_unrequited_love_prefix": 0x97F9B03A,
        "sect_output_store_selected_person_name_repeat": 0x97F9B02A,
        "sect_output_store_unrequited_love_suffix": 0x97F9B01B,
    }
    require({key: observed_words[key] for key in expected_sect_store_words} == expected_sect_store_words,
            f"event-58 sect output setter calls changed: {observed_words}")

    sect_entry_va = HISTORY_TABLE_VA + EVENT_ID * 2
    sect_halfword = decode_halfword(binary, segments, sect_entry_va)
    sect_target_va = HISTORY_BRANCH_BASE + sect_halfword * 4
    require(sect_halfword == 0x1567 and sect_target_va == 0x00AD72B8,
            f"event-58 history.re route moved: offset={sect_halfword:#x} target={sect_target_va:#x}")
    family_to_suffix = unconditional_branch_target(
        binary, segments, SECT_BRANCH_PCS["family_relation_to_suffix"])
    suffix_to_return = unconditional_branch_target(
        binary, segments, SECT_BRANCH_PCS["suffix_to_return"])
    require(family_to_suffix == 0x00ADA490 and suffix_to_return == 0x00ADA76C,
            f"event-58 sect-history segment continuation changed: {family_to_suffix:#x}, {suffix_to_return:#x}")
    require(observed_words["sect_branch_family_relation_to_suffix"] == 0x14000BE5
            and observed_words["sect_branch_suffix_to_return"] == 0x14000086
            and observed_words["sect_return_value"] == 0xAA1403E0
            and observed_words["sect_return_instruction"] == 0xD65F03C0,
            f"event-58 sect-history continuation/return instructions changed: {observed_words}")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_EVENT58_PERSONAL_AND_SECT_HISTORY_FORMATTERS",
        "target": {
            "application_version": "1.368",
            "unityframework_sha256": hashes[path_label(UNITY)],
            "metadata_sha256": hashes[path_label(METADATA)],
            "infohistory_isil_sha256": hashes[path_label(INFOHISTORY_ISIL)],
            "history_isil_sha256": hashes[path_label(HISTORY_ISIL)],
            "resources_sha256": hashes[path_label(RESOURCES)],
            "architecture": "arm64",
            "runtime_replay_performed": False,
        },
        "personal_dispatch": {
            "method": "infohistory.re(System.Int32[] list)",
            "event_id": EVENT_ID,
            "table_va": hex(INFOHISTORY_TABLE_VA),
            "table_entry_va": hex(personal_entry_va),
            "halfword_offset": hex(personal_halfword),
            "branch_base": hex(INFOHISTORY_BRANCH_BASE),
            "branch_target": hex(personal_target_va),
        },
        "personal_formatter": {
            "input_layout": ["year", 58, "selectedPersonId", "expiringPersonFamilyCode", "expiringPersonId"],
            "payload_layout": [58, "selectedPersonId", "expiringPersonFamilyCode", "expiringPersonId"],
            "output_array_length": 5,
            "ordered_output_segments": [
                "event0 + year + event1",
                "name{list[2]} (selected person)",
                "eventt580 + fami{list[3]} + de",
                "info{list[4]} (expiring person)",
                "eventt581 + eventt582",
            ],
            "output_index_instruction_pcs": {
                name: hex(address) for name, address in OUTPUT_INDEX_PCS.items()
            },
            "resource_bindings": resource_slots,
            "localized_family_values": family_values,
        },
        "sect_formatter": {
            "input_layout": ["year", 58, "selectedPersonId", "expiringPersonFamilyCode", "expiringPersonId"],
            "payload_layout": [58, "selectedPersonId", "expiringPersonFamilyCode", "expiringPersonId"],
            "output_array_length": 7,
            "ordered_output_segments": [
                "event0 + year + event1",
                "name{list[1]} (selected person)",
                "eventt580 + fami{list[2]} + de",
                "info{list[3]} (expiring person)",
                "eventt581",
                "name{list[1]} (selected person repeated)",
                "eventt582",
            ],
            "output_index_instruction_pcs": {
                name: hex(address) for name, address in SECT_OUTPUT_INDEX_PCS.items()
            },
            "output_store_call_pcs": {
                name: hex(address) for name, address in SECT_OUTPUT_STORE_PCS.items()
            },
            "continuation_targets": {
                "family_relation_to_suffix": hex(family_to_suffix),
                "suffix_to_return": hex(suffix_to_return),
            },
            "resource_bindings": sect_resource_slots,
            "localized_family_values": family_values,
        },
        "sect_dispatch": {
            "method": "history.re(System.Int32[] list)",
            "event_id": EVENT_ID,
            "table_va": hex(HISTORY_TABLE_VA),
            "table_entry_va": hex(sect_entry_va),
            "unsigned_halfword_offset": hex(sect_halfword),
            "branch_base": hex(HISTORY_BRANCH_BASE),
            "branch_target": hex(sect_target_va),
            "route": "seven-segment formatter; family relation branch continues at suffix segments then shared return",
            "return_value": "the seven-element String[] allocated by this branch",
        },
        "instruction_words": {
            name: {"va": hex(instruction_words[name]), "word": hex(word)}
            for name, word in observed_words.items()
        },
        "limitations": [
            "Static shipped-artifact analysis; no controlled original-app event-58 history replay or rendered-history comparison was performed.",
            "The sect formatter's seven ordered String[] slots are instruction-pinned; exact native rendered text, root.ints['year'] refresh timing, and UI layout still need original-app comparison.",
            "The original UI's handling of the sect-history route and line wrapping remains unobserved.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: event-58 personal history has five and sect history has seven pinned output slots")
    print(f"wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
