#!/usr/bin/env python3
"""Pin the native personal-history formatter and saved-row schema for event 57."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from analyze_native_event51_callbacks import decode_slot, read_word  # noqa: E402
from analyze_native_person_history_formatter import decode_halfword  # noqa: E402
from extract_static_game_data import METADATA, UNITY, branch_target, macho_segments  # noqa: E402

INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_YEAR_ANALYSIS = PROJECT / "research/evidence/native-person-history-year-analysis.json"
EXPIRY_DISASSEMBLY = PROJECT / "research/evidence/native-guest-event57-expiry-disassembly.txt"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event57-personal-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    PERSON_YEAR_ANALYSIS: "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029",
    EXPIRY_DISASSEMBLY: "00cdca59998fcb946d21cfeaa73b73491110b61e29edd73dd84004eef7dde290",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

INFOHISTORY_TABLE_VA = 0x01A9A3BA
INFOHISTORY_BRANCH_BASE = 0x00AF1734
EVENT_ID = 57

RESOURCE_SITES = {
    "event0": (0x00AF277C, 0x00AF2780),
    "event1": (0x00AF27C8, 0x00AF27CC),
    "name": (0x00AF2824, 0x00AF2828),
    "eventt570": (0x00AF2884, 0x00AF2888),
    "fami": (0x00AF28C8, 0x00AF28CC),
    "de": (0x00AF2908, 0x00AF290C),
    "info": (0x00AF2960, 0x00AF2964),
    "eventt571": (0x00AF9860, 0x00AF9864),
    "equip": (0x00AF98C0, 0x00AF98C4),
    "underscore": (0x00AF98CC, 0x00AF98D0),
    "eventt572": (0x00AF9904, 0x00AF9908),
}

EXPECTED_RESOURCE_TEXT = {
    "eventt570": "被",
    "eventt571": "設計陷害，裝備法寶",
    "eventt572": "因擋下致命一擊而損毀",
}

INFOHISTORY_ANCHORS = (
    "0x00AF06EC MOV X19, X0",
    "0x00AF273C ADRP X8, 0x1342000",
    "0x00AF2748 MOVZ W1, 0x7",
    "0x00AF27A8 ADD X0, X19, 0x20",
    "0x00AF2814 ADD X0, X19, 0x28",
    "0x00AF2858 LDR W9, [X22 + 0x2C]!",
    "0x00AF2950 ADD X0, X19, 0x30",
    "0x00AF9894 ADD X0, X19, 0x34",
    "0x00AF98B0 ADD X0, X19, 0x38",
    "0x00AF98E0 BL 0xE00DC8",
    "0x00AF2868 B.EQ 0xAF97C8",
    "0x00AF9800 MOVZ W1, 0x2",
    "0x00AF293C MOVZ W1, 0x2",
    "0x00AF297C MOVZ W1, 0x3",
    "0x00AF9880 MOVZ W1, 0x4",
    "0x00AF98EC MOVZ W1, 0x5",
    "0x00AF9924 MOVZ W1, 0x6",
)

WRITER_ANCHORS = (
    "0x00B13058 MOVZ W1, 0x7",
    "0x00B13074 MOVZ W9, 0x39",
    "0x00B13088 STR W9, [X1 + 0x28]",
    "0x00B13098 STR W9, [X1 + 0x2C]",
    "0x00B130A8 STR W9, [X1 + 0x30]",
    "0x00B130B8 STR W9, [X1 + 0x34]",
    "0x00B130C8 STR W8, [X1 + 0x38]",
    "0x00B130CC MOV X0, X21",
    "0x00B130D4 BL 0xB452A4",
    "0x00B1B408 MOVZ W1, 0x7",
    "0x00B1B424 MOVZ W9, 0x39",
    "0x00B1B4A0 MOV X0, X21",
    "0x00B1B4AC BL 0xB452A4",
    "0x00B1B4C4 MOVZ W1, 0x7",
    "0x00B1B4E0 MOVZ W9, 0x39",
    "0x00B1B55C MOV X0, X19",
    "0x00B1B568 BL 0xB452A4",
    "0x00B13100 MOVZ W9, 0x39",
    "0x00B13164 BL 0xB72B70",
    "0x00B1B5A4 MOVZ W9, 0x39",
    "0x00B1B630 BL 0xB72B70",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def path_label(path: Path) -> str:
    return str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    hashes = {path_label(path): sha256(path) for path in EXPECTED_HASHES}
    expected = {path_label(path): digest for path, digest in EXPECTED_HASHES.items()}
    require(hashes == expected, f"hash-pinned source changed: {hashes}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    infohistory = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    person = PERSON_ISIL.read_text(encoding="utf-8")
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    year_analysis = json.loads(PERSON_YEAR_ANALYSIS.read_text(encoding="utf-8"))
    expiry_text = EXPIRY_DISASSEMBLY.read_text(encoding="utf-8")

    require("Method: System.String[] re(System.Int32[] list)" in infohistory,
            "infohistory.re input signature changed")
    require("Method: System.Void addday()" in person, "person.addday signature changed")
    for anchor in INFOHISTORY_ANCHORS:
        require(anchor in infohistory, f"event-57 infohistory anchor changed: {anchor}")
    for anchor in WRITER_ANCHORS:
        require(anchor in person, f"event-57 writer anchor changed: {anchor}")

    entry_va = INFOHISTORY_TABLE_VA + 2 * (EVENT_ID - 2)
    halfword = decode_halfword(binary, segments, entry_va)
    target_va = INFOHISTORY_BRANCH_BASE + halfword * 4
    require(target_va == 0x00AF273C, f"event-57 formatter dispatch changed: {target_va:#x}")

    resource_bindings = {}
    for key, (adrp_pc, add_pc) in RESOURCE_SITES.items():
        decoded = decode_slot(binary, metadata, segments, adrp_pc, add_pc)
        expected_literal = "_" if key == "underscore" else key
        require(decoded["text"] == expected_literal,
                f"event-57 StringLiteral changed at {adrp_pc:#x}: {decoded['text']!r}")
        resource_bindings[key] = {
            "slot_va": hex(decoded["slot"]),
            "literal_index": decoded["index"],
            "instruction_sites": [hex(adrp_pc), hex(add_pc)],
            "usage": "dynamic-reference-token-prefix" if key in {"name", "fami", "info", "equip"}
            else "separator" if key == "underscore" else "localized-resource-key",
        }
    for key, value in EXPECTED_RESOURCE_TEXT.items():
        require(resources.get(key) == value, f"event-57 localized text changed for {key}")

    writer_call_targets = {
        hex(pc): hex(branch_target(binary, segments, pc)) for pc in (
            0x00B130D4, 0x00B1B4AC, 0x00B1B568, 0x00B13164, 0x00B1B630,
        )
    }
    require(writer_call_targets == {
        "0xb130d4": "0xb452a4",
        "0xb1b4ac": "0xb452a4",
        "0xb1b568": "0xb452a4",
        "0xb13164": "0xb72b70",
        "0xb1b630": "0xb72b70",
    }, f"event-57 history call instructions changed: {writer_call_targets}")

    require(year_analysis.get("persons_log_binding", {}).get("status") == "confirmed"
            and "persons_log.re numeric-array row" in year_analysis.get(
                "persons_log_binding", {}).get("note", ""),
            "person.addhistory persons_log row evidence shape changed")
    require("0xb0febc" in expiry_text and "0xb12df4" in expiry_text,
            "event-57 expiry route evidence changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT57_PERSONAL_HISTORY_FORMATTER",
        "target": {
            "application": "建立門派",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": hashes[str(UNITY)],
            "metadata_sha256": hashes[str(METADATA)],
        },
        "personal_formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "dispatch_table_va": hex(INFOHISTORY_TABLE_VA),
            "entry_va": hex(entry_va),
            "dispatch_halfword": hex(halfword),
            "branch_base_va": hex(INFOHISTORY_BRANCH_BASE),
            "branch_target_va": hex(target_va),
            "input_layout": [
                "list[0]: year written by person.addhistory",
                "list[1]: event ID 57",
                "list[2]: name token person ID",
                "list[3]: family code, with -1 sentinel",
                "list[4]: info token person ID",
                "list[5]: equipment category ID",
                "list[6]: equipment ID",
            ],
            "ordered_output_segments": [
                "event0 + list[0].ToString() + event1",
                "name{list[2]}",
                "eventt570 + (fami{list[3]} + de when list[3] != -1)",
                "info{list[4]}",
                "eventt571",
                "equip{list[5]}_{list[6]}",
                "eventt572",
            ],
            "resource_bindings": resource_bindings,
            "localized_text": EXPECTED_RESOURCE_TEXT,
            "family_sentinel_branch": {
                "load_pc": "0xaf2858",
                "comparison": "list[3] + 1 == 0",
                "sentinel": -1,
                "sentinel_path": "stores eventt570 directly at output index 2, omitting fami and de",
            },
            "raw_arm64_words": {
                hex(pc): hex(read_word(binary, segments, pc))
                for pc in (0x00AF1734, 0x00AF1738, 0x00AF2858, 0x00AF2864,
                           0x00AF2868, 0x00AF98E0, 0x00AF98EC, 0x00AF9924)
            },
        },
        "person_adday_personal_writers": [
            {"event_id_store_pc": "0xb13074", "array_length": 7,
             "addhistory_call_pc": "0xb130d4", "addhistory_owner_register": "X21"},
            {"event_id_store_pc": "0xb1b424", "array_length": 7,
             "addhistory_call_pc": "0xb1b4ac", "addhistory_owner_register": "X21"},
            {"event_id_store_pc": "0xb1b4e0", "array_length": 7,
             "addhistory_call_pc": "0xb1b568", "addhistory_owner_register": "X19"},
        ],
        "sect_writer_boundary": {
            "observed_event57_sites": ["0xb13100", "0xb1b5a4"],
            "addhistorya_call_sites": ["0xb13164", "0xb1b630"],
            "status": "separate from the personal-history formatter and not modeled here",
        },
        "saved_row_schema": {
            "source": path_label(PERSON_YEAR_ANALYSIS),
            "source_sha256": hashes[path_label(PERSON_YEAR_ANALYSIS)],
            "persons_log_shape": "[ownerPersonId, nativeYear, 57, namePersonId, familyCode, infoPersonId, equipmentCategoryId, equipmentId]",
            "archive_payload_after_header": "[57, namePersonId, familyCode, infoPersonId, equipmentCategoryId, equipmentId]",
        },
        "expiry_route_separation": {
            "expiry_handler_va": "0xb0febc",
            "shared_tail_va": "0xb12df4",
            "history_write_in_expiry_handler": False,
            "source": path_label(EXPIRY_DISASSEMBLY),
            "source_sha256": hashes[path_label(EXPIRY_DISASSEMBLY)],
        },
        "source_hashes": hashes,
        "limitations": [
            "The formatter mapping is static evidence; the original app was not operated and display parity is not claimed.",
            "The three personal writer clusters are identified, but their trigger-to-prototype relationships and all runtime owner values are not established.",
            "The separate sect-history event-57 formatter and save lifecycle remain unresolved.",
            "The prototype renderer only emits an equipment name when the referenced item has a uniquely resolvable saved name; otherwise it fails closed.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event-57 personal formatter, saved row shape, resource tokens, and separate expiry boundary are hash-pinned")


if __name__ == "__main__":
    main()
