#!/usr/bin/env python3
"""Resolve event 110/111 history keys and formatter slots from pinned ARM64 data."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from analyze_native_person_history_formatter import decode_string_literal_handle
from decode_native_calendar import metadata_literal
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_movz_w,
    file_offset_for_va,
    ldr_base,
    macho_segments,
    sha256,
    u32,
)


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
TOKEN_ANALYSIS = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
PRIOR_ANALYSIS = PROJECT / "research/evidence/native-event110-111-formatter-resource-resolution.json"
OUTPUT = PROJECT / "research/evidence/native-event110-111-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    RESOURCE_EXPORT: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    TOKEN_ANALYSIS: "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2",
    PRIOR_ANALYSIS: "fe23b71a31043f8d33ea5dd2ef61cd17743f014ea4c87669994411b06d4bf95d",
}

# Each resource site is the ADRP/ADD/LDR/lookup sequence inside one exact branch.
BRANCHES = {
    "personal_110": {
        "method": "infohistory.re",
        "branch": 0x00B0013C,
        "allocation": (0x00B00148, 0x00B0014C, 5),
        "resources": {
            "event0": (0x00B0017C, 0x00B00180, 0x00B00184, 0x00B00198, 0x01E6AF30, 9620),
            "event1": (0x00B001C8, 0x00B001CC, 0x00B001D0, 0x00B001DC, 0x01E6AF40, 9622),
            "name": (0x00B00224, 0x00B00228, 0x00B0022C, None, 0x01E6E478, 11325),
            "eventt1100": (0x00B00258, 0x00B0025C, 0x00B00260, 0x00B0026C, 0x01E6B018, 9649),
            "eventt1101": (0x00B002C8, 0x00B002CC, 0x00B002D0, 0x00B002DC, 0x01E6B020, 9650),
        },
        "concat_calls": [0x00B00234, 0x00B002A4],
        "stores": [(0x00B00200, 0x00B00204, 0), (0x00B00240, 0x00B00244, 1),
                   (0x00B00278, 0x00B0027C, 2), (0x00B002B0, 0x00B002B4, 3),
                   (0x00B002E8, 0x00B002EC, 4)],
        "payload": "[year, 110, personId]",
    },
    "personal_111": {
        "method": "infohistory.re",
        "branch": 0x00AFB6E4,
        "allocation": (0x00AFB6F0, 0x00AFB6F4, 7),
        "resources": {
            "event0": (0x00AFB724, 0x00AFB728, 0x00AFB72C, 0x00AFB740, 0x01E6AF30, 9620),
            "event1": (0x00AFB770, 0x00AFB774, 0x00AFB778, 0x00AFB784, 0x01E6AF40, 9622),
            "name": (0x00AFB7CC, 0x00AFB7D0, 0x00AFB7D4, None, 0x01E6E478, 11325),
            "eventt1110": (0x00AFB800, 0x00AFB804, 0x00AFB808, 0x00AFB814, 0x01E6B028, 9651),
            "eventt1111": (0x00AFB870, 0x00AFB874, 0x00AFB878, 0x00AFB884, 0x01E6B030, 9652),
            "eventt1101": (0x00AFB8E0, 0x00AFB8E4, 0x00AFB8E8, 0x00AFB8F4, 0x01E6B020, 9650),
        },
        "concat_calls": [0x00AFB7DC, 0x00AFB84C, 0x00AFB8BC],
        "stores": [(0x00AFB7A8, 0x00AFB7AC, 0), (0x00AFB7E8, 0x00AFB7EC, 1),
                   (0x00AFB820, 0x00AFB824, 2), (0x00AFB858, 0x00AFB85C, 3),
                   (0x00AFB890, 0x00AFB894, 4), (0x00AFB8C8, 0x00AFB8CC, 5),
                   (0x00AFB900, 0x00AFB904, 6)],
        "payload": "[year, 111, pet, personId]",
    },
    "sect_110": {
        "method": "history.re",
        "branch": 0x00ADB2EC,
        "allocation": (0x00ADB2F8, 0x00ADB2FC, 5),
        "resources": {
            "event0": (0x00ADB324, 0x00ADB328, 0x00ADB32C, 0x00ADB340, 0x01E6AF30, 9620),
            "event1": (0x00ADB368, 0x00ADB36C, 0x00ADB370, 0x00ADB37C, 0x01E6AF40, 9622),
            "name": (0x00ADB3C4, 0x00ADB3C8, 0x00ADB3CC, None, 0x01E6E478, 11325),
            "eventt1100": (0x00ADB3F8, 0x00ADB3FC, 0x00ADB400, 0x00ADB40C, 0x01E6B018, 9649),
            "eventt1101": (0x00ADB46C, 0x00ADB470, 0x00ADB474, 0x00ADB480, 0x01E6B020, 9650),
        },
        "concat_calls": [0x00ADB3D4, 0x00ADB448],
        "stores": [(0x00ADB3A0, 0x00ADB3A4, 0), (0x00ADB3E0, 0x00ADB3E4, 1),
                   (0x00ADB418, 0x00ADB41C, 2), (0x00ADB454, 0x00ADB458, 3),
                   (0x00ADB48C, 0x00ADB490, 4)],
        "payload": "[110, personId]",
    },
    "sect_111": {
        "method": "history.re",
        "branch": 0x00ADB0D0,
        "allocation": (0x00ADB0DC, 0x00ADB0E0, 7),
        "resources": {
            "event0": (0x00ADB108, 0x00ADB10C, 0x00ADB110, 0x00ADB124, 0x01E6AF30, 9620),
            "event1": (0x00ADB14C, 0x00ADB150, 0x00ADB154, 0x00ADB160, 0x01E6AF40, 9622),
            "name": (0x00ADB1A8, 0x00ADB1AC, 0x00ADB1B0, None, 0x01E6E478, 11325),
            "eventt1110": (0x00ADB1DC, 0x00ADB1E0, 0x00ADB1E4, 0x00ADB1F0, 0x01E6B028, 9651),
            "eventt1111": (0x00ADB24C, 0x00ADB250, 0x00ADB254, 0x00ADB260, 0x01E6B030, 9652),
            "eventt1101": (0x00ADB2C0, 0x00ADB2C4, 0x00ADB2C8, 0x00ADB2D4, 0x01E6B020, 9650),
        },
        "concat_calls": [0x00ADB1B8, 0x00ADB228, 0x00ADB29C],
        "stores": [(0x00ADB184, 0x00ADB188, 0), (0x00ADB1C4, 0x00ADB1C8, 1),
                   (0x00ADB1FC, 0x00ADB200, 2), (0x00ADB234, 0x00ADB238, 3),
                   (0x00ADB26C, 0x00ADB270, 4), (0x00ADB2A8, 0x00ADB2AC, 5),
                   (0x00ADB2E0, 0x00ADB2E4, 6)],
        "payload": "[111, pet, personId]",
    },
}


def require_hash(path: Path, expected: str) -> str:
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"pinned source hash mismatch for {path}: {actual}")
    return actual


def main() -> None:
    source_hashes = {
        path.name: require_hash(path, expected)
        for path, expected in EXPECTED_HASHES.items()
    }
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    resources = json.loads(RESOURCE_EXPORT.read_text(encoding="utf-8"))
    prior = json.loads(PRIOR_ANALYSIS.read_text(encoding="utf-8"))
    tokens = json.loads(TOKEN_ANALYSIS.read_text(encoding="utf-8"))
    if prior.get("status") != "PARTIAL_HASH_PINNED_EVENT110_111_FORMATTER_FIELDS":
        raise ValueError("prior four-branch event-110/111 evidence shape changed")
    name_token = tokens.get("token_resolvers", {}).get("name", {})
    if (name_token.get("token_format") != "name{personId}"
        or not any("root.censor" in behavior for behavior in name_token.get("behavior", []))
        or not any("get_onstar" in behavior for behavior in name_token.get("behavior", []))):
        raise ValueError("pinned native name{personId} censor/on-star resolver is absent")

    report_events: dict[str, object] = {}
    for branch_name, spec in BRANCHES.items():
        alloc_mov, alloc_call, expected_length = spec["allocation"]
        actual_length = decode_movz_w(binary, segments, alloc_mov, 1)
        if actual_length != expected_length or branch_target(binary, segments, alloc_call) != 0x00A549C4:
            raise ValueError(f"{branch_name}: output String[] allocation changed")
        bindings = []
        for key, (adrp_pc, add_pc, load_pc, lookup_pc, expected_slot, expected_index) in spec["resources"].items():
            adrp_word = u32(binary, file_offset_for_va(segments, adrp_pc, 4))
            register = adrp_word & 0x1F
            slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
            load_word = u32(binary, file_offset_for_va(segments, load_pc, 4))
            if slot != expected_slot or ldr_base(binary, segments, load_pc, load_word & 0x1F) != register:
                raise ValueError(f"{branch_name}: {key} static resource field changed ({slot:#x})")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal != key or literal_index != expected_index:
                raise ValueError(f"{branch_name}: {key} StringLiteral changed to {literal!r}[{literal_index}]")
            if key == "name":
                text = "name{personId}"
                role = "dynamic-name-token"
            else:
                text = resources.get(key)
                role = "localized-text"
                if not isinstance(text, str) or not text:
                    raise ValueError(f"{branch_name}: resource text {key} absent")
                if lookup_pc is None or branch_target(binary, segments, lookup_pc) != 0x00CC027C:
                    raise ValueError(f"{branch_name}: {key} localization lookup call changed")
            bindings.append({
                "key": key,
                "role": role,
                "text": text,
                "slot_va": hex(slot),
                "handle": hex(handle),
                "metadata_literal_index": literal_index,
                "branch_load_sites": [hex(adrp_pc), hex(add_pc), hex(load_pc)],
            })

        for pc in spec["concat_calls"]:
            if branch_target(binary, segments, pc) != 0x00DF466C:
                raise ValueError(f"{branch_name}: dynamic name-token concat changed at {pc:#x}")
        stores = []
        for mov_pc, call_pc, expected_index in spec["stores"]:
            actual_index = decode_movz_w(binary, segments, mov_pc, 1)
            if actual_index != expected_index or branch_target(binary, segments, call_pc) != 0x009465BC:
                raise ValueError(f"{branch_name}: String[] output slot {expected_index} changed")
            stores.append({"index": actual_index, "mov_pc": hex(mov_pc), "store_call_pc": hex(call_pc)})

        previous = prior.get("events", {}).get(branch_name, {})
        if previous.get("branch") != f"0x{spec['branch']:08X}" or previous.get("string_array_length") != expected_length:
            raise ValueError(f"{branch_name}: previous branch record mismatch")
        report_events[branch_name] = {
            "method": spec["method"],
            "branch": hex(spec["branch"]),
            "writer_payload": spec["payload"],
            "string_array_length": expected_length,
            "resource_bindings": bindings,
            "dynamic_name_prefix": "name{personId}",
            "output_stores": stores,
            "resource_and_token_order": [binding["key"] for binding in bindings],
        }

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT110_111_RESOURCE_AND_FORMATTER",
        "target": {
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": source_hashes[UNITY.name],
        },
        "source_hashes": source_hashes,
        "method": {
            "personal": "infohistory.re(System.Int32[] list) at 0x00AF06CC",
            "sect": "history.re(System.Int32[] list) at 0x00AD0C04",
            "localized_lookup_helper": "0x00CC027C",
            "name_concat_helper": "0x00DF466C",
            "output_array_store_helper": "0x009465BC",
        },
        "name_token_resolution": "name{personId} resolves the native person name, including censor and on-star behavior; token evidence is hash-pinned.",
        "events": report_events,
        "limitations": [
            "Native app runtime comparison, exact history-page wrapping, and event 113 upstream RNG parity remain unverified.",
            "The sect formatter reads root.ints['year'] synchronously; the replica stores the event-time year snapshot when available.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
