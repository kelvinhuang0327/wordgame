#!/usr/bin/env python3
"""Pin personal history formatter and writer layouts for native death events 19/20."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))
import extract_static_game_data as static  # noqa: E402
from decode_native_calendar import metadata_literal  # noqa: E402

INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
RESOURCE_JSON = PROJECT / "research/private/samples/resources.assets-40-af.json"
DEATH_ANALYSIS = PROJECT / "research/evidence/native-person-death-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-personal-death-history-analysis.json"
DISASSEMBLY = PROJECT / "research/evidence/native-personal-death-history-disassembly.txt"

EXPECTED_HASHES = {
    "infohistory_isil": "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "resource_json": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "death_analysis": "236986b87efedb089f9d301a5507b9f1c4df2dcbaddebef819a5522e776da99d",
}

INFOHISTORY_DISPATCH = {
    19: {"entry": 0x01A9A3DC, "halfword": 0x056B, "target": 0x00AF2CE0},
    20: {"entry": 0x01A9A3DE, "halfword": 0x0E64, "target": 0x00AF50C4},
}

RESOURCE_SITES = {
    19: {
        "event0": (0x00AF2D20, 0x00AF2D24, 0x00AF2D28),
        "event1": (0x00AF2D6C, 0x00AF2D70, 0x00AF2D74),
        "ieventt190": (0x00AF2D98, 0x00AF2D9C, 0x00AF2DA0),
        "name": (0x00AF2DF8, 0x00AF2DFC, 0x00AF2E00),
    },
    20: {
        "event0": (0x00AF5104, 0x00AF5108, 0x00AF510C),
        "event1": (0x00AF5150, 0x00AF5154, 0x00AF5158),
        "ieventt200": (0x00AF517C, 0x00AF5180, 0x00AF5184),
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_hash(name: str, path: Path) -> str:
    observed = sha256(path)
    if observed != EXPECTED_HASHES[name]:
        raise ValueError(f"{name} SHA-256 changed: {observed}")
    return observed


def main() -> None:
    binary = static.UNITY.read_bytes()
    metadata = static.METADATA.read_bytes()
    segments = static.macho_segments(binary)
    evidence_hashes = {
        name: require_hash(name, path)
        for name, path in {
            "infohistory_isil": INFOHISTORY_ISIL,
            "person_isil": PERSON_ISIL,
            "resource_json": RESOURCE_JSON,
            "death_analysis": DEATH_ANALYSIS,
        }.items()
    }
    if sha256(static.UNITY) != static.EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 changed")
    if sha256(static.METADATA) != static.EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat SHA-256 changed")

    infohistory = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    person = PERSON_ISIL.read_text(encoding="utf-8")
    resources = json.loads(RESOURCE_JSON.read_text(encoding="utf-8"))
    death = json.loads(DEATH_ANALYSIS.read_text(encoding="utf-8"))

    dispatch = {}
    for event_id, expected in INFOHISTORY_DISPATCH.items():
        halfword = struct.unpack_from("<H", binary, static.file_offset_for_va(segments, expected["entry"], 2))[0]
        target = (0x00AF1734 + (halfword << 2))
        if halfword != expected["halfword"] or target != expected["target"]:
            raise ValueError(f"event {event_id} infohistory.re dispatch target changed")
        if f"0x{target:08X}" not in infohistory:
            raise ValueError(f"event {event_id} branch is absent from the hash-pinned Cpp2IL listing")
        dispatch[str(event_id)] = {
            "jump_table_entry_va": hex(expected["entry"]),
            "jump_table_halfword": hex(halfword),
            "branch_target_va": hex(target),
        }

    resource_bindings = {}
    for event_id, sites in RESOURCE_SITES.items():
        bindings = []
        for key, (adrp_pc, add_pc, load_pc) in sites.items():
            address = static.add_target(binary, add_pc, 8, static.adrp_target(binary, adrp_pc, 8))
            handle = struct.unpack_from("<Q", binary, static.file_offset_for_va(segments, address, 8))[0]
            index = (handle & 0x1FFFFFFF) >> 1
            literal, _byte_length, _data_index = metadata_literal(metadata, index)
            if (handle >> 29) & 7 != 5 or literal != key:
                raise ValueError(f"event {event_id} expected StringLiteral {key!r} at {address:#x}, got {literal!r}")
            resource_text = resources.get(key)
            if not isinstance(resource_text, str):
                raise ValueError(f"resource TextAsset does not contain {key!r}")
            if static.ldr_base(binary, segments, load_pc, 0 if key == "name" else 1) != 8:
                raise ValueError(f"event {event_id} {key} no longer loads the pinned StringLiteral")
            bindings.append({
                "key": key,
                "literal_index": index,
                "slot_va": hex(address),
                "text": resource_text,
                "condition": "length >= 3" if event_id == 19 and key == "name" else "unconditional branch lookup",
            })
        resource_bindings[str(event_id)] = bindings

    writer_snippets = {
        "event19": [
            "0x00B46170 MOVZ W9, 0x13",
            "0x00B46174 STR W9, [X1 + 0x24]",
            "0x00B46180 STR W20, [X1 + 0x28]",
            "0x00B46184 MOV X0, X19",
            "0x00B46188 BL 0xB452A4",
        ],
        "event20": [
            "0x00B4622C MOVZ W1, 0x2",
            "0x00B46230 BL 0xA549C4",
            "0x00B46248 MOVZ W8, 0x14",
            "0x00B4624C STR W8, [X1 + 0x24]",
            "0x00B46250 MOV X0, X19",
            "0x00B46254 BL 0xB452A4",
        ],
    }
    for label, snippets in writer_snippets.items():
        if not all(snippet in person for snippet in snippets):
            raise ValueError(f"hash-pinned person.deadfly writer evidence changed for {label}")

    formatter_snippets = {
        "event19": [
            "0x00AF2CEC MOVZ W1, 0x2",
            "0x00AF2CF0 BL 0xA549C4",
            "0x00AF2DD4 MOVZ X1, 0x0",
            "0x00AF2DD8 BL 0x9465BC",
            "0x00AF2E14 MOVZ W1, 0x1",
            "0x00AF2E18 BL 0x9465BC",
        ],
        "event20": [
            "0x00AF50D0 MOVZ W1, 0x1",
            "0x00AF50D4 BL 0xA549C4",
            "0x00AF51B8 MOVZ X1, 0x0",
            "0x00AF51BC BL 0x9465BC",
        ],
    }
    for label, snippets in formatter_snippets.items():
        if not all(snippet in infohistory for snippet in snippets):
            raise ValueError(f"hash-pinned infohistory.re formatter evidence changed for {label}")

    if death.get("person_deadfly", {}).get("history", {}).get("event_19_payload") != "[19, deceasedPersonId, heirPersonId]":
        raise ValueError("the independently pinned event-19 sect writer payload changed")
    if death.get("person_deadfly", {}).get("history", {}).get("event_20_payload") != "[20, deceasedPersonId]":
        raise ValueError("the independently pinned event-20 sect writer payload changed")

    result = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_PERSONAL_DEATH_HISTORY_19_20",
        "target": {
            "unityframework_sha256": static.EXPECTED_UNITY_SHA256,
            "global_metadata_sha256": static.EXPECTED_METADATA_SHA256,
        },
        "evidence_hashes": evidence_hashes,
        "personal_writer_layouts": {
            "19": {
                "method": "person.deadfly",
                "event_id": 19,
                "personal_history_array_length": 3,
                "personal_payload": "[year, 19, heirPersonId]",
                "heir_id_source": "selected first live-eligible apprentice ID retained in W20",
            },
            "20": {
                "method": "person.deadfly",
                "event_id": 20,
                "personal_history_array_length": 2,
                "personal_payload": "[year, 20]",
                "scope_note": "The sect/root event-20 payload separately includes deceasedPersonId; it is not appended to this person's personal history row.",
            },
        },
        "formatter_dispatch": dispatch,
        "formatter_output_layouts": {
            "19": {
                "output_string_array_length": 2,
                "segments": [
                    "event0 + list[0].ToString() + event1 + ieventt190",
                    "name{list[2]} when input Int32[] length >= 3",
                ],
                "resource_bindings": resource_bindings["19"],
            },
            "20": {
                "output_string_array_length": 1,
                "segments": ["event0 + list[0].ToString() + event1 + ieventt200"],
                "resource_bindings": resource_bindings["20"],
            },
        },
        "limitations": [
            "Original-app runtime output and native line wrapping were not compared.",
            "The persons_log serialization path is established by the separate native-person-history-year analysis.",
            "Year cache refresh order at the exact deadfly call site remains unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DISASSEMBLY.write_text(
        "# Selected hash-pinned instruction anchors for personal history events 19/20\n\n"
        + "## person.deadfly writer\n\n"
        + "\n".join(snippet for values in writer_snippets.values() for snippet in values)
        + "\n\n## infohistory.re formatter\n\n"
        + "\n".join(snippet for values in formatter_snippets.values() for snippet in values)
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": result["status"], "output": str(OUTPUT), "disassembly": str(DISASSEMBLY)}))


if __name__ == "__main__":
    main()
