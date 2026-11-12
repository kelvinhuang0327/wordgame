#!/usr/bin/env python3
"""Verify expulsion event 105/106 selection and history writes from ARM64."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    METADATA,
    UNITY,
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    adrp_target,
    add_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)
from decode_native_retarspeed_literals import read_literal


PROJECT = Path(__file__).resolve().parents[1]
CACHE = PROJECT / ".research-cache"
ROOT_DUMP = CACHE / "cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_DUMP = CACHE / "cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_FIELDS = CACHE / "cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_FIELDS = CACHE / "cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
ROLE_ANALYSIS = PROJECT / "research/evidence/native-job-role-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-exile-outcome-analysis.json"
EXPECTED_HASHES = {
    "cpp2il_root_dump": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "cpp2il_person_dump": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "cpp2il_root_fields": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "cpp2il_person_fields": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "native_job_role_analysis": "08381af8e0edaa96d1d15723378c1c769fe1d51fa23d7b9ca77c10dc8c33f46d",
}

RAW_WORDS = {
    0x00B8593C: 0x942D83C3,  # UnityEngine.Random.get_value
    0x00B85940: 0x1E2C1001,  # 0.5f
    0x00B85944: 0x1E212000,  # compare Random.value with 0.5f
    0x00B85948: 0x54000165,  # B.PL: value >= 0.5 goes to event 106
    0x00B8596C: 0x9405F3E0,  # List<int>.Contains(10)
    0x00B85970: 0x360004C0,  # false goes to event 105
    0x00B8597C: 0x90009748,  # ADRP x8 for root.ints key usage
    0x00B85980: 0x911B0108,  # ADD x8, x8, #0x6c0
    0x00B85984: 0xF9400101,  # load root.ints key literal handle
    0x00B8598C: 0x97FE967F,  # mydicint.get_Item(string)
    0x00B8599C: 0x97FEEB34,  # person.setenemy
    0x00B859C4: 0x52800D49,  # root history event 106
    0x00B859C8: 0xB9002029,  # root payload[0] = 106
    0x00B859D4: 0xB9002434,  # root payload[1] = num
    0x00B859D8: 0xAA1303E0,  # root.addhistorya receiver
    0x00B85A00: 0x52800D48,  # personal event 106
    0x00B85A2C: 0x52800D29,  # root history event 105
    0x00B85A30: 0xB9002029,  # root payload[0] = 105
    0x00B85A3C: 0xB9002434,  # root payload[1] = num
    0x00B85A40: 0xAA1303E0,  # root.addhistorya receiver
    0x00B85A60: 0x721F791F,  # personal array-length guard
    0x00B85A6C: 0xB9002428,  # personal history[1] = event ID
    0x00B85A78: 0x97FEFE0B,  # person.addhistory
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def direct_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    opcode = word & 0xFC000000
    if opcode not in (0x14000000, 0x94000000):
        raise ValueError(f"{pc:#x} is not a direct B/BL: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def conditional_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not B.cond: {word:#010x}")
    return pc + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)


def tbz_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0x7F000000 != 0x36000000:
        raise ValueError(f"{pc:#x} is not TBZ/TBNZ: {word:#010x}")
    return pc + (sign_extend((word >> 5) & 0x3FFF, 14) << 2)


def method_body(text: str, signature: str) -> str:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"method not found: {signature}")
    end = text.find("\nMethod: ", start + 1)
    return text[start:end if end >= 0 else None]


def require_lines(body: str, lines: list[str], name: str) -> None:
    for line in lines:
        if line not in body:
            raise ValueError(f"expected instruction missing in {name}: {line}")


def require_field(text: str, declaration: str, name: str) -> None:
    if declaration not in text:
        raise ValueError(f"expected field missing in {name}: {declaration}")


def main() -> None:
    paths = {
        "unityframework": UNITY,
        "global_metadata": METADATA,
        "cpp2il_root_dump": ROOT_DUMP,
        "cpp2il_person_dump": PERSON_DUMP,
        "cpp2il_root_fields": ROOT_FIELDS,
        "cpp2il_person_fields": PERSON_FIELDS,
        "native_job_role_analysis": ROLE_ANALYSIS,
    }
    contents = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(data) for name, data in contents.items()}
    if hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned target build")
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    role_analysis = json.loads(contents["native_job_role_analysis"])
    core_roles = role_analysis["method_evidence"]["role_title_decoder"]["core_codes"]
    if not any(role.get("code") == 1 and role.get("literal_key") == "job1" and role.get("title") == "掌門"
               for role in core_roles):
        raise ValueError("hash-pinned role evidence no longer maps job1 to 掌門")

    root_text = contents["cpp2il_root_dump"].decode("utf-8")
    root_fields = contents["cpp2il_root_fields"].decode("utf-8")
    person_fields = contents["cpp2il_person_fields"].decode("utf-8")
    exile = method_body(root_text, "System.Void exile(System.Int32 num)")
    show_master = method_body(root_text, "System.Void showjob1()")
    validate_jobs = method_body(root_text, "System.Void ValidateLoadedJobs()")
    setenemy = method_body(contents["cpp2il_person_dump"].decode("utf-8"), "System.Void setenemy(System.Int32 id0)")
    require_lines(exile, [
        "0x00B85948 B.PL 0xB85974",
        "0x00B8596C BL 0xD028EC",
        "0x00B85970 TBZ X0, 0x0, 0xB85A08",
        "0x00B85974 LDR X0, [X19 + 0xA8]",
        "0x00B8597C ADRP X8, 0x12E8000",
        "0x00B85980 ADD X8, X8, 0x6C0",
        "0x00B85984 LDR X1, [X8]",
        "0x00B8598C BL 0xB2B388",
        "0x00B8599C BL 0xB4066C",
        "0x00B859AC MOVZ W1, 0x2",
        "0x00B859C4 MOVZ W9, 0x6A",
        "0x00B859D4 STR W20, [X1 + 0x24]",
        "0x00B859DC BL 0xB72B70",
        "0x00B85A14 MOVZ W1, 0x2",
        "0x00B85A2C MOVZ W9, 0x69",
        "0x00B85A3C STR W20, [X1 + 0x24]",
        "0x00B85A44 BL 0xB72B70",
        "0x00B85A6C STR W8, [X1 + 0x24]",
        "0x00B85A78 BL 0xB452A4",
    ], "root.exile")
    require_lines(show_master, [
        "0x00B6C844 LDR X8, [X19 + 0xA8]",
        "0x00B6C85C LDR X1, [X9]",
        "0x00B6C868 BL 0xB2B388",
    ], "root.showjob1")
    require_lines(validate_jobs, [
        "0x00B50574 LDR X0, [X8 + 0xA8]",
        "0x00B5058C LDR X1, [X8]",
        "0x00B50594 BL 0xB2B388",
    ], "root.ValidateLoadedJobs")
    require_field(person_fields, "public List<Int32> tags; //Field offset: 0xC0", "person.cs")
    require_field(person_fields, "public List<Int32[]> history; //Field offset: 0x50", "person.cs")
    require_field(person_fields, "public List<Int32> enemy; //Field offset: 0x150", "person.cs")
    require_field(person_fields, "public List<Int32> friends; //Field offset: 0x140", "person.cs")
    require_field(root_fields, "public mydicint ints; //Field offset: 0xA8", "root.cs")
    require_field(root_fields, "public List<Int32[]> hislist; //Field offset: 0x190", "root.cs")
    require_lines(setenemy, [
        "0x00B406CC LDR X0, [X19 + 0x150]",
        "0x00B406E8 BL 0xD028EC",
        "0x00B406F0 LDR X0, [X19 + 0x140]",
        "0x00B40708 TBNZ X0, 0x0, 0xB4072C",
        "0x00B40728 BL 0xB29F14",
        "0x00B40778 LDR X0, [X20 + 0x150]",
        "0x00B40790 BL 0xD028EC",
        "0x00B40798 LDR X0, [X20 + 0x140]",
        "0x00B407B8 LDR X0, [X20 + 0x150]",
        "0x00B407D8 BL 0xB29F14",
    ], "person.setenemy")
    metadata = contents["global_metadata"]
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat SHA-256 differs from the pinned target build")

    binary = contents["unityframework"]
    segments = macho_segments(binary)
    words: dict[str, str] = {}
    for address, expected in RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        words[hex(address)] = hex(actual)

    literal_storage_address = add_target(
        binary, 0x00B85980, 8, adrp_target(binary, 0x00B8597C, 8)
    )
    enemy_key = read_literal(binary, metadata, literal_storage_address, segments)
    if enemy_key["value"] != "job1":
        raise ValueError(f"event-106 enemy key changed: expected 'job1', got {enemy_key['value']!r}")
    if literal_storage_address != 0x01E6D6C0:
        raise ValueError(f"event-106 literal storage moved: {literal_storage_address:#x}")

    if conditional_target(binary, segments, 0x00B85948) != 0x00B85974:
        raise ValueError("the >=0.5 branch no longer enters the event-106 route")
    if tbz_target(binary, segments, 0x00B85970) != 0x00B85A08:
        raise ValueError("the missing-tag branch no longer enters the event-105 route")
    calls = {
        "random_value": (0x00B8593C, 0x0016E6848),
        "tag_contains": (0x00B8596C, 0x00D028EC),
        "root_ints_get_item": (0x00B8598C, 0x00B2B388),
        "person_setenemy": (0x00B8599C, 0x00B4066C),
        "event_106_root_history": (0x00B859DC, 0x00B72B70),
        "event_105_root_history": (0x00B85A44, 0x00B72B70),
        "personal_event_history": (0x00B85A78, 0x00B452A4),
    }
    for label, (site, expected) in calls.items():
        actual = direct_target(binary, segments, site)
        if actual != expected:
            raise ValueError(f"{label} target changed: expected {expected:#x}, got {actual:#x}")

    result = {
        "evidence_version": 1,
        "target": {
            "app": "/Applications/建立门派.app",
            "version": "1.368 build 4",
            "unityframework_sha256": hashes["unityframework"],
        },
        "authority": "Hash-pinned shipped ARM64 instructions and Cpp2IL-generated field/method listings",
        "selection": {
            "random_source": "UnityEngine.Random.value",
            "threshold": 0.5,
            "rule": "Random.value >= 0.5 selects event 106; below 0.5 selects event 106 when tags contains 10, otherwise event 105.",
            "event_106_enemy_effect": "root.exile reads root.ints[\"job1\"] and passes the resulting person ID to person.setenemy.",
            "event_106_enemy_key": enemy_key,
            "role_key_localization": {"key": "job1", "title": "掌門", "evidence": "research/evidence/native-job-role-analysis.json"},
            "role_key_consumers": ["root.showjob1 reads root.ints[\"job1\"]", "root.ValidateLoadedJobs reads root.ints[\"job1\"]"],
            "prototype_target_field": "game.sectMasterId represents the current 掌門 person ID",
            "person_setenemy_behavior": "Adds the target to each side's enemy list only when that side's friend/enemy lists do not already contain the counterpart.",
        },
        "root_history": {
            "storage_field": "root.hislist at +0x190",
            "event_105_payload": [105, "root.exile num"],
            "event_106_payload": [106, "root.exile num"],
            "payload_array_length": 2,
        },
        "personal_history": {
            "storage_field": "person.history at +0x50",
            "event_105_record": ["native-time-value", 105],
            "event_106_record": ["native-time-value", 106],
            "time_value": "person.addhistory fills element 0 through mydicint.get_Item; exact key meaning and UI rendering remain unknown.",
        },
        "prototype_boundary": {
            "modeled": "The 0.5 branch, tag-10 gate, event-106 job1 key and sect-master enemy relation, root history payload, and personal event ID for events 105/106.",
            "unresolved": [
                "Completeness of pre-existing relationship lists can affect whether person.setenemy changes each side; the prototype preserves known list conflicts but cannot establish omitted relationships.",
                "root.guestevent downstream scheduling and event 63/64 effects beyond the separately mapped prefix.",
                "UnityEngine.Random global-state parity.",
            ],
        },
        "key_decode": {
            "method": "root.exile(System.Int32 num)",
            "instructions": ["0x00B8597C ADRP X8", "0x00B85980 ADD X8, X8, #0x6c0", "0x00B85984 LDR X1, [X8]"],
            "root_ints_field_offset": "root.ints +0xA8",
            "lookup_call": "mydicint.get_Item(string) at 0x00B2B388",
            "result_call": "person.setenemy at 0x00B4066C",
            "literal_storage_address": hex(literal_storage_address),
            "literal": enemy_key,
            "string_usage_rule": "The string key is recovered from the raw ADRP/ADD target, its IL2CPP usage handle, and the hash-pinned global-metadata.dat string-literal descriptor.",
        },
        "person_setenemy_evidence": {
            "method": "person.setenemy(System.Int32 id0) at 0x00B4066C",
            "source_lists": {"enemy": "person.enemy +0x150", "friends": "person.friends +0x140"},
            "target_lists": {"enemy": "target.enemy +0x150", "friends": "target.friends +0x140"},
            "behavior": "Checks each side independently: add the counterpart to enemy only if it is not already in enemy and is not in friends; a source-side duplicate/friend does not prevent checking the reciprocal side.",
            "mutation": "Sets onchange on both records when the resolved target and lists exist.",
            "evidence": "Hash-pinned person.txt instructions and person.cs field offsets.",
        },
        "instruction_words": words,
        "call_targets": {label: hex(target) for label, (_site, target) in calls.items()},
        "source_hashes": hashes,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "threshold": 0.5,
        "event_ids": [105, 106],
        "checked_instruction_words": len(words),
        "checked_call_targets": len(calls),
        "event_106_enemy_key": enemy_key["value"],
        "event_106_enemy_role": "掌門",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
