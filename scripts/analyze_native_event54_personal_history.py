#!/usr/bin/env python3
"""Pin the native personal-history formatter branch for guest event 54."""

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
OUTPUT = PROJECT / "research/evidence/native-event54-personal-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

EVENT_ID = 54
TABLE_VA = 0x01A9A3BA
BRANCH_BASE = 0x00AF1734
RESOURCE_SITES = {
    "event0": (0x00AF48C8, 0x00AF48CC),
    "event1": (0x00AF4930, 0x00AF4934),
    "eventt540": (0x00AF4968, 0x00AF496C),
    "fami": (0x00AF49B8, 0x00AF49BC),
    "de": (0x00AF4A04, 0x00AF4A08),
    "info": (0x00AF4A68, 0x00AF4A6C),
    "eventt541": (0x00AF931C, 0x00AF9320),
}
RESOURCE_USE = {
    "event0": {"role": "localized-text", "call_pc": 0x00AF48E4, "call_target": 0x00CC027C},
    "event1": {"role": "localized-text", "call_pc": 0x00AF4944, "call_target": 0x00CC027C},
    "eventt540": {"role": "localized-text", "call_pc": 0x00AF497C, "call_target": 0x00CC027C},
    "fami": {"role": "dynamic-reference-token-prefix", "format_call_pc": 0x00AF49C8,
             "format_call_target": 0x00DF466C, "lookup_call_pc": 0x00AF49E0,
             "lookup_call_target": 0x00CC027C, "rendered_as": "fami{list[2]}"},
    "de": {"role": "localized-text", "call_pc": 0x00AF4A18, "call_target": 0x00CC027C},
    "info": {"role": "dynamic-reference-token-prefix", "call_pc": 0x00AF4A78,
             "call_target": 0x00DF466C, "rendered_as": "info{list[3]}"},
    "eventt541": {"role": "localized-text", "call_pc": 0x00AF9338, "call_target": 0x00CC027C},
}
EXPECTED_LOCALIZED = {
    "event0": "第",
    "event1": "年 ",
    "eventt540": "在搶奪秘境機緣時和",
    "de": "的",
    "eventt541": "發生衝突，兩人結下了仇怨",
}
WORD_PINS = {
    "outer_array_length_3": (0x00AF4868, 0x52800061),
    "inner_array_length_6": (0x00AF4894, 0x528000C1),
    "inner_index_0": (0x00AF48F4, 0xD2800001),
    "inner_index_1": (0x00AF4918, 0x52800021),
    "inner_index_2": (0x00AF4950, 0x52800041),
    "inner_index_3": (0x00AF4988, 0x52800061),
    "inner_index_4": (0x00AF49EC, 0x52800081),
    "inner_index_5": (0x00AF4A24, 0x528000A1),
    "joined_text_outer_index_0": (0x00AF4A44, 0xD2800001),
    "info_token_outer_index_1": (0x00AF4A84, 0x52800021),
    "suffix_outer_index_2": (0x00AF9344, 0x52800041),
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
    require(branch_target == 0x00AF485C,
            f"event-54 infohistory dispatch moved: {branch_target:#x}")

    resource_bindings = {}
    for key, (adrp_pc, add_pc) in RESOURCE_SITES.items():
        decoded = decode_slot(binary, metadata, segments, adrp_pc, add_pc)
        require(decoded["text"] == key,
                f"{key} literal changed at {adrp_pc:#x}: {decoded['text']!r}")
        decoded["slot_va"] = hex(decoded.pop("slot"))
        decoded["resource_asset_entry_for_literal_key"] = resources.get(key)
        decoded.update({name: (hex(value) if name.endswith("_pc") or name.endswith("_target") else value)
                        for name, value in RESOURCE_USE[key].items()})
        resource_bindings[key] = decoded

    for key, expected_text in EXPECTED_LOCALIZED.items():
        require(resources.get(key) == expected_text,
                f"localized resource {key} changed: {resources.get(key)!r}")
    family_values = {str(code): resources.get(f"fami{code}") for code in range(4, 7)}
    require(all(isinstance(value, str) and value for value in family_values.values()),
            f"event-54 family resources are incomplete: {family_values}")

    observed_words = {name: read_word(binary, segments, address)
                      for name, (address, _expected) in WORD_PINS.items()}
    expected_words = {name: expected for name, (_address, expected) in WORD_PINS.items()}
    require(observed_words == expected_words,
            f"event-54 segment assembly changed: {observed_words}")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_EVENT54_PERSONAL_HISTORY_FORMATTER",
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
            "input_layout": ["year", 54, "guestFamilyCode", "guestPersonId"],
            "intermediate_array_length": 6,
            "output_array_length": 3,
            "intermediate_segments": [
                "event0",
                "year",
                "event1",
                "eventt540",
                "fami{list[2]} (localized family name)",
                "de",
            ],
            "ordered_output_segments": [
                "event0 + year + event1 + eventt540 + fami{list[2]} + de",
                "info{list[3]} (created guest person)",
                "eventt541",
            ],
            "payload_layout": [54, "guestFamilyCode", "guestPersonId"],
            "resource_bindings": resource_bindings,
            "localized_family_values": family_values,
            "instruction_word_pins": {
                name: {"va": hex(WORD_PINS[name][0]), "word": hex(word)}
                for name, word in observed_words.items()
            },
        },
        "method": "ARM64 Mach-O dispatch and literal-slot decoding, cross-checked with hash-pinned Cpp2IL ISIL and localized resource extraction.",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
