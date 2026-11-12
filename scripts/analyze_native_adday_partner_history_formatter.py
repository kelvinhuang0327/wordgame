#!/usr/bin/env python3
"""Pin the native per-person history formatters for person.adday events 91/92."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from analyze_native_person_history_formatter import (
    SECOND_TABLE_BRANCH_BASE,
    decode_halfword,
    decode_string_literal_handle,
    read_word,
)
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
)


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-adday-partner-history-formatter-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    TEXT_ASSET: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

SECOND_TABLE_VA = 0x01A9A452
EVENT_BRANCHES = {
    91: {
        "target": 0x00AFAF28,
        "resources": (
            ("event0", 0x00AFAF68, 0x00AFAF6C, 0x00AFAF70, 0x00AFAF84, 8, 1, 0x00CC027C, 0x001E6AF30),
            ("event1", 0x00AFAFB4, 0x00AFAFB8, 0x00AFAFBC, 0x00AFAFC8, 8, 1, 0x00CC027C, 0x001E6AF40),
            ("name", 0x00AFB010, 0x00AFB014, 0x00AFB018, 0x00AFB020, 26, 0, 0x00DF466C, 0x001E6E478),
            ("eventt910", 0x00AFB044, 0x00AFB048, 0x00AFB04C, 0x00AFB058, 8, 1, 0x00CC027C, 0x001E6B940),
            ("tag", 0x00AFB088, 0x00AFB08C, 0x00AFB090, 0x00AFB098, 8, 0, 0x00DF466C, 0x001E70608),
            ("eventt911", 0x00AFB0C8, 0x00AFB0CC, 0x00AFB0D0, 0x00AFB0DC, 8, 1, 0x00CC027C, 0x001E6B948),
            ("eventt912", 0x00AFB14C, 0x00AFB150, 0x00AFB154, 0x00AFB160, 8, 1, 0x00CC027C, 0x001E6B950),
            ("eventt913", 0x00AFB178, 0x00AFB17C, 0x00AFB180, 0x00AFB18C, 8, 1, 0x00CC027C, 0x001E6B958),
        ),
        "output_stores": ((0x00AFAF20, 0), (0x00AFB030, 1), (0x00AFB100, 2), (0x00AFB138, 3), (0x00AFB1AC, 4)),
        "payload_reads": ((0x00AFAF94, 0), (0x00AFB000, 2), (0x00AFB078, 3), (0x00AFB110, 4)),
        "final_segment": "eventt912 + eventt913",
    },
    92: {
        "target": 0x00AFD48C,
        "resources": (
            ("event0", 0x00AFD4CC, 0x00AFD4D0, 0x00AFD4D4, 0x00AFD4E8, 8, 1, 0x00CC027C, 0x001E6AF30),
            ("event1", 0x00AFD518, 0x00AFD51C, 0x00AFD520, 0x00AFD52C, 8, 1, 0x00CC027C, 0x001E6AF40),
            ("name", 0x00AFD574, 0x00AFD578, 0x00AFD57C, 0x00AFD584, 26, 0, 0x00DF466C, 0x001E6E478),
            ("eventt910", 0x00AFD5A8, 0x00AFD5AC, 0x00AFD5B0, 0x00AFD5BC, 8, 1, 0x00CC027C, 0x001E6B940),
            ("tag", 0x00AFD5EC, 0x00AFD5F0, 0x00AFD5F4, 0x00AFD5FC, 8, 0, 0x00DF466C, 0x001E70608),
            ("eventt911", 0x00AFD62C, 0x00AFD630, 0x00AFD634, 0x00AFD640, 8, 1, 0x00CC027C, 0x001E6B948),
            ("eventt912", 0x00AFD6B0, 0x00AFD6B4, 0x00AFD6B8, 0x00AFD6C4, 8, 1, 0x00CC027C, 0x001E6B950),
            ("eventt920", 0x00AFD6DC, 0x00AFD6E0, 0x00AFD6E4, 0x00AFD6F0, 8, 1, 0x00CC027C, 0x001E6B960),
        ),
        "output_stores": ((0x00AFD554, 0), (0x00AFD594, 1), (0x00AFD664, 2), (0x00AFD69C, 3), (0x00AFD710, 4)),
        "payload_reads": ((0x00AFD4F8, 0), (0x00AFD564, 2), (0x00AFD5DC, 3), (0x00AFD674, 4)),
        "final_segment": "eventt912 + eventt920",
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    hashes = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"SHA-256 changed for {path}: expected {expected}, got {actual}")
        hashes[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else path.name] = actual

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    isil = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    person_isil = PERSON_ISIL.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    resources = json.loads(TEXT_ASSET.read_text(encoding="utf-8"))

    if "public int _age; //Field offset: 0x6C" not in person_cs or "public int partner; //Field offset: 0xA4" not in person_cs:
        raise ValueError("person._age/person.partner Cpp2IL field offsets changed")
    if "Method: System.Int32 get_age()" not in person_isil or "0x00B3F37C LDR W0, [X0 + 0x6C]" not in person_isil:
        raise ValueError("person.get_age no longer loads the +0x6C age field")

    events = {}
    raw_words = {}
    for event_id, spec in EVENT_BRANCHES.items():
        table_entry = SECOND_TABLE_VA + (event_id - 78) * 2
        dispatch_halfword = decode_halfword(binary, segments, table_entry)
        target = SECOND_TABLE_BRANCH_BASE + (dispatch_halfword << 2)
        if target != spec["target"]:
            raise ValueError(f"event {event_id} dispatch target changed: {target:#x}")
        if f"0x{target:08X}" not in isil:
            raise ValueError(f"event {event_id} formatter body is missing from hash-pinned infohistory ISIL")
        if decode_movz_w(binary, segments, target + 0x0C, 1) != 5:
            raise ValueError(f"event {event_id} formatter no longer allocates String[5]")
        if branch_target(binary, segments, target + 0x10) != 0x00A549C4:
            raise ValueError(f"event {event_id} String[5] allocator call changed")

        bindings = []
        for key, adrp_pc, add_pc, load_pc, call_pc, base_register, destination_register, helper_target, expected_slot in spec["resources"]:
            slot = add_target(binary, add_pc, base_register, adrp_target(binary, adrp_pc, base_register))
            if slot != expected_slot or ldr_base(binary, segments, load_pc, destination_register) != base_register:
                raise ValueError(f"event {event_id} {key} StringLiteral slot/load changed")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal != key:
                raise ValueError(f"event {event_id} expected key {key}, got {literal}[{literal_index}]")
            actual_helper_target = branch_target(binary, segments, call_pc)
            if actual_helper_target != helper_target:
                raise ValueError(f"event {event_id} {key} resolver/lookup helper changed: {actual_helper_target:#x}")
            binding = {
                "key": key,
                "role": "dynamic-reference-token-prefix" if key in ("name", "tag") else "localized-resource-key",
                "global_string_literal_slot_va": hex(slot),
                "string_literal_handle": hex(handle),
                "metadata_string_literal_index": literal_index,
                "resolved_metadata_literal": literal,
                "call_site_va": hex(call_pc),
                "call_target_va": hex(actual_helper_target),
            }
            if key not in ("name", "tag"):
                text = resources.get(key)
                if not isinstance(text, str):
                    raise ValueError(f"event {event_id} localized TextAsset key {key} is missing")
                binding["localized_text"] = text
            bindings.append(binding)
            for pc in (adrp_pc, add_pc, load_pc, call_pc):
                raw_words[hex(pc)] = hex(read_word(binary, segments, pc))

        output_stores = []
        for call_pc, expected_index in spec["output_stores"]:
            actual_index = decode_movz_w(binary, segments, call_pc - 4, 1)
            if actual_index != expected_index or branch_target(binary, segments, call_pc) != 0x009465BC:
                raise ValueError(f"event {event_id} output String[{expected_index}] store changed")
            output_stores.append({"index": actual_index, "call_site_va": hex(call_pc), "call_target_va": "0x9465bc"})
            raw_words[hex(call_pc - 4)] = hex(read_word(binary, segments, call_pc - 4))
            raw_words[hex(call_pc)] = hex(read_word(binary, segments, call_pc))

        payload_reads = []
        for address, payload_index in spec["payload_reads"]:
            expected_anchor = f"0x{address:08X} ADD X0, X19, 0x{0x20 + 4 * payload_index:X}"
            if expected_anchor not in isil:
                raise ValueError(f"event {event_id} payload index {payload_index} read changed: {expected_anchor}")
            payload_reads.append({"payload_index": payload_index, "instruction_va": hex(address)})

        events[str(event_id)] = {
            "event_id": event_id,
            "dispatch_table_entry_va": hex(table_entry),
            "dispatch_halfword": hex(dispatch_halfword),
            "branch_target_va": hex(target),
            "formatter_input": ["root.ints['year']", event_id, "sourcePersonId", "tagId", "partnerPersonId"],
            "array_length": 5,
            "payload_reads": payload_reads,
            "ordered_output_segments": [
                "event0 + list[0].ToString() + event1",
                "name{list[2]}",
                "eventt910 + tag{list[3]} + eventt911",
                "name{list[4]}",
                spec["final_segment"],
            ],
            "output_array_stores": output_stores,
            "resource_bindings": bindings,
        }

    writer_evidence_path = PROJECT / "research/evidence/native-person-adday-second-lvup-analysis.json"
    writer = json.loads(writer_evidence_path.read_text(encoding="utf-8"))
    if (writer.get("status") != "PASS_HASH_PINNED_SPECIAL_SECOND_LVUP_BRANCH_AND_AFTERMATH"
        or writer.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY]):
        raise ValueError("event-91/92 writer report is missing or points to another game build")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_ADDAY_EVENT_91_92_PERSONAL_FORMATTERS",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_HASHES[UNITY],
            "metadata_sha256": EXPECTED_HASHES[METADATA],
        },
        "writer_evidence": {
            "report": str(writer_evidence_path.relative_to(PROJECT)),
            "source_payload_order": ["eventId", "sourcePersonId", "tagId", "partnerPersonId"],
        },
        "person_field_evidence": {
            "partner_field_offset": "0xA4",
            "age_field_offset": "0x6C",
            "age_accessor": "person.get_age loads [X0 + 0x6C]",
            "source": str(PERSON_CS.relative_to(PROJECT)),
        },
        "events": events,
        "resource_texts": {key: resources[key] for key in ("eventt910", "eventt911", "eventt912", "eventt913", "eventt920", "tag17", "tag18")},
        "limitations": [
            "The branch writes String[5] in a verified order; exact native UI wrapping and controlled original-app parity remain unverified.",
            "The root.ints['year'] refresh timing at the event call site remains unresolved; prototype displays its captured local event year.",
        ],
        "evidence_sha256": hashes,
        "raw_arm64_instruction_words": raw_words,
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: event 91 and 92 formatter dispatch, payload indexes, 5 output slots, and resource literals pinned; {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
