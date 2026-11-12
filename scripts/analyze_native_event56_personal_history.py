#!/usr/bin/env python3
"""Pin the native personal-history formatter branch for guest event 56."""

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
    file_offset_for_va,
    macho_segments,
)

INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event56-personal-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

EVENT_ID = 56
TABLE_VA = 0x01A9A3BA
BRANCH_BASE = 0x00AF1734
RESOURCE_SITES = {
    "event0": (0x00AF187C, 0x00AF1880),
    "event1": (0x00AF18C8, 0x00AF18CC),
    "name": (0x00AF1924, 0x00AF1928),
    "eventt560": (0x00AF1984, 0x00AF1988),
    "fami": (0x00AF19C8, 0x00AF19CC),
    "de": (0x00AF1A08, 0x00AF1A0C),
    "info": (0x00AF1A60, 0x00AF1A64),
    "eventt561": (0x00AF979C, 0x00AF97A0),
}
RESOURCE_USE = {
    "event0": {"role": "localized-text", "call_pc": 0x00AF1898, "call_target": 0x00CC027C},
    "event1": {"role": "localized-text", "call_pc": 0x00AF18DC, "call_target": 0x00CC027C},
    "name": {"role": "dynamic-reference-token-prefix", "call_pc": 0x00AF1934,
             "call_target": 0x00DF466C, "rendered_as": "name{victimPersonId}"},
    "eventt560": {"role": "localized-text", "call_pc": 0x00AF1998, "call_target": 0x00CC027C},
    "fami": {"role": "dynamic-reference-token-prefix", "format_call_pc": 0x00AF19D8,
             "format_call_target": 0x00DF466C, "lookup_call_pc": 0x00AF19F0,
             "lookup_call_target": 0x00CC027C, "rendered_as": "fami{attackerFamilyCode}"},
    "de": {"role": "localized-text", "call_pc": 0x00AF1A1C, "call_target": 0x00CC027C},
    "info": {"role": "dynamic-reference-token-prefix", "call_pc": 0x00AF1A70,
             "call_target": 0x00DF466C, "rendered_as": "info{attackerPersonId}"},
    "eventt561": {"role": "localized-text", "call_pc": 0x00AF97B0, "call_target": 0x00CC027C},
}
OUTPUT_INDEX_PCS = {
    "date": 0x00AF1900,
    "victim_name": 0x00AF1940,
    "injury_prefix_family_possessive": 0x00AF1A3C,
    "attacker_info": 0x00AF1A7C,
    "injury_suffix": 0x00AF97BC,
}
EXPECTED_LOCALIZED = {
    "event0": "第",
    "event1": "年 ",
    "eventt560": "被",
    "de": "的",
    "eventt561": "設計陷害，身受重傷",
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

    table_entry_va = TABLE_VA + 2 * (EVENT_ID - 2)
    branch_offset = decode_halfword(binary, segments, table_entry_va)
    branch_target = BRANCH_BASE + branch_offset * 4
    require(branch_target == 0x00AF183C,
            f"event-56 infohistory dispatch moved: {branch_target:#x}")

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
            f"event-56 family resources are incomplete: {family_values}")

    instruction_words = {
        "array_length_5": 0x00AF1848,
        "output_date_index_0": OUTPUT_INDEX_PCS["date"],
        "output_victim_index_1": OUTPUT_INDEX_PCS["victim_name"],
        "output_injury_index_2": OUTPUT_INDEX_PCS["injury_prefix_family_possessive"],
        "output_attacker_index_3": OUTPUT_INDEX_PCS["attacker_info"],
        "output_suffix_index_4": OUTPUT_INDEX_PCS["injury_suffix"],
    }
    observed_words = {
        name: read_word(binary, segments, address)
        for name, address in instruction_words.items()
    }
    require(observed_words["array_length_5"] == 0x528000A1,
            "event-56 personal history no longer allocates five output segments")
    expected_index_words = {
        "output_date_index_0": 0xD2800001,
        "output_victim_index_1": 0x52800021,
        "output_injury_index_2": 0x52800041,
        "output_attacker_index_3": 0x52800061,
        "output_suffix_index_4": 0x52800081,
    }
    require({key: observed_words[key] for key in expected_index_words} == expected_index_words,
            f"event-56 output segment order changed: {observed_words}")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_EVENT56_PERSONAL_HISTORY_FORMATTER",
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
            "input_layout": ["year", 56, "victimPersonId", "attackerFamilyCode", "attackerPersonId"],
            "output_array_length": 5,
            "ordered_output_segments": [
                "event0 + year + event1",
                "name{list[2]} (victim person)",
                "eventt560 + fami{list[3]} + de",
                "info{list[4]} (attacker person)",
                "eventt561",
            ],
            "payload_layout": [56, "victimPersonId", "attackerFamilyCode", "attackerPersonId"],
            "output_index_instruction_pcs": {
                name: hex(address) for name, address in OUTPUT_INDEX_PCS.items()
            },
            "resource_bindings": resource_slots,
            "localized_family_values": family_values,
            "personal_vs_sect_difference": (
                "The personal handler resolves fami{attackerFamilyCode} but does not add the standalone "
                "localized fami prefix used by the sect-history formatter."
            ),
        },
        "instruction_words": {
            name: {"va": hex(instruction_words[name]), "word": hex(word)}
            for name, word in observed_words.items()
        },
        "method": "ARM64 Mach-O dispatch and literal-slot decoding, cross-checked with hash-pinned Cpp2IL ISIL and localized resource extraction.",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
