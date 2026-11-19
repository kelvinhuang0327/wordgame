#!/usr/bin/env python3
"""Pin the native event-36 personal-history formatter and output order."""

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
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    ldr_base,
    macho_segments,
)
from analyze_native_person_history_formatter import decode_halfword, decode_string_literal_handle


PROJECT = Path(__file__).resolve().parents[1]
RESOURCE_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
INFO_TOKEN_REPORT = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
DOEVENT_REPORT = PROJECT / "research/evidence/native-itemtohome-callers-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-event36-personal-history-analysis.json"

EXPECTED_HASHES = {
    RESOURCE_ASSET: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    INFO_TOKEN_REPORT: "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2",
    DOEVENT_REPORT: "c0611d5ea52098468a5c15a669b4ddfe4b32576b264a5f8ad2cc05cef2741e0c",
}

DISPATCH_TABLE = 0x001A9A3BA
DISPATCH_BASE = 0x00AF1734
EVENT_ID = 36
BRANCH_TARGET = 0x00AF45D4
ARRAY_LENGTHS = ((0x00AF45E0, 0x00AF45E4, 3), (0x00AF45F0, 0x00AF45F4, 6))
RESOURCE_SITES = (
    ("event0", 0x00AF4624, 0x00AF4628, 0x00AF462C, 0x00AF4640, 1, 0x00CC027C),
    ("event1", 0x00AF468C, 0x00AF4690, 0x00AF4694, 0x00AF46A0, 1, 0x00CC027C),
    ("eventt340", 0x00AF46C4, 0x00AF46C8, 0x00AF46CC, 0x00AF46D8, 1, 0x00CC027C),
    ("fami", 0x00AF474C, 0x00AF4750, 0x00AF4754, 0x00AF475C, 0, 0x00DF466C),
    ("de", 0x00AF4798, 0x00AF479C, 0x00AF47A0, 0x00AF47AC, 1, 0x00CC027C),
    ("info", 0x00AF47FC, 0x00AF4800, 0x00AF4804, 0x00AF480C, 0, 0x00DF466C),
    ("eventt360", 0x00AF4830, 0x00AF4834, 0x00AF4838, 0x00AF4844, 1, 0x00CC027C),
)
INNER_STORES = (
    (0, 0x00AF4650, 0x00AF4654),
    (1, 0x00AF4674, 0x00AF4678),
    (2, 0x00AF46AC, 0x00AF46B0),
    (3, 0x00AF46E4, 0x00AF46E8),
    (4, 0x00AF4780, 0x00AF4784),
    (5, 0x00AF47B8, 0x00AF47BC),
)
RETURNED_STORES = (
    (0, 0x00AF47D8, 0x00AF47DC),
    (1, 0x00AF4818, 0x00AF481C),
    (2, 0x00AF4850, 0x00AF4854),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_key(path: Path) -> str:
    return str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)


def instruction_word(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, pc, 4))[0]


def check_index_store(binary: bytes, segments: list[tuple[int, int, int, str]], index_pc: int,
                      call_pc: int, index: int, label: str) -> None:
    actual = instruction_word(binary, segments, index_pc)
    expected = 0xD2800001 if index == 0 else 0x52800001 | (index << 5)
    if actual != expected or branch_target(binary, segments, call_pc) != 0x009465BC:
        raise ValueError(f"{label} String[] index/store changed at {index_pc:#x}/{call_pc:#x}")


def main() -> None:
    source_paths = (UNITY, METADATA, RESOURCE_ASSET, INFO_TOKEN_REPORT, DOEVENT_REPORT)
    hashes = {file_key(path): sha256(path) for path in source_paths}
    expected = {
        file_key(UNITY): EXPECTED_UNITY_SHA256,
        file_key(METADATA): EXPECTED_METADATA_SHA256,
        **{file_key(path): digest for path, digest in EXPECTED_HASHES.items()},
    }
    for name, digest in expected.items():
        if hashes[name] != digest:
            raise ValueError(f"SHA-256 mismatch for {name}: expected {digest}, got {hashes[name]}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    resources = json.loads(RESOURCE_ASSET.read_text(encoding="utf-8"))
    token_report = json.loads(INFO_TOKEN_REPORT.read_text(encoding="utf-8"))
    doevent_report = json.loads(DOEVENT_REPORT.read_text(encoding="utf-8"))

    table_entry = DISPATCH_TABLE + (EVENT_ID - 2) * 2
    halfword = decode_halfword(binary, segments, table_entry)
    target = DISPATCH_BASE + (halfword << 2)
    if target != BRANCH_TARGET:
        raise ValueError(f"event 36 dispatch changed: {target:#x}")

    arrays = []
    for movz_pc, call_pc, length in ARRAY_LENGTHS:
        if instruction_word(binary, segments, movz_pc) != (0x52800001 | (length << 5)):
            raise ValueError(f"event 36 output String[] length changed at {movz_pc:#x}")
        if branch_target(binary, segments, call_pc) != 0x00A549C4:
            raise ValueError(f"event 36 String[] allocator changed at {call_pc:#x}")
        arrays.append({"length": length, "length_instruction_va": hex(movz_pc), "allocation_call_va": hex(call_pc)})

    bindings = []
    for key, adrp_pc, add_pc, load_pc, call_pc, target_register, expected_target in RESOURCE_SITES:
        slot = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != key or ldr_base(binary, segments, load_pc, target_register) != 8:
            raise ValueError(f"event 36 StringLiteral binding changed for {key} at {slot:#x}")
        actual_target = branch_target(binary, segments, call_pc)
        if actual_target != expected_target:
            raise ValueError(f"event 36 {key} helper changed: {actual_target:#x}")
        text = resources.get(key)
        if key != "info" and (not isinstance(text, str) or not text):
            raise ValueError(f"event 36 localized resource is missing: {key}")
        bindings.append({
            "key": literal,
            "text": text if key != "info" else None,
            "role": "dynamic-token-prefix" if key in ("fami", "info") else "localized-resource",
            "global_string_literal_slot_va": hex(slot),
            "metadata_string_literal_index": literal_index,
            "key_load_instruction_va": hex(load_pc),
            "helper_call_site_va": hex(call_pc),
            "helper_target_va": hex(actual_target),
        })

    info_token = token_report.get("token_resolvers", {}).get("info", {})
    info_binding = next(binding for binding in bindings if binding["key"] == "info")
    info_behavior = " ".join(info_token.get("behavior", [])).lower()
    if (info_token.get("token_format") != "info{personId}"
        or info_token.get("marker", {}).get("metadata_literal_index") != info_binding["metadata_string_literal_index"]
        or "reads person.namel at +0x18" not in info_behavior
        or "person.namef at +0x20" not in info_behavior
        or "concatenates them in that order" not in info_behavior
        or "does not call root.censor or person.get_onstar" not in info_behavior):
        raise ValueError("the info{personId} resolver behavior no longer matches the event-36 token")

    family_sites = {
        "related_person_id_read_va": 0x00AF470C,
        "person_fami_field_load_va": 0x00AF4734,
        "fami_marker_concat_va": 0x00AF475C,
        "fami_resource_lookup_va": 0x00AF4774,
    }
    if instruction_word(binary, segments, family_sites["related_person_id_read_va"]) != 0xB8428268:
        raise ValueError("event 36 fami lookup no longer reads list[2]")
    if instruction_word(binary, segments, family_sites["person_fami_field_load_va"]) != 0xB9409508:
        raise ValueError("event 36 fami lookup no longer reads person +0x94")
    for pc, expected_target in ((family_sites["fami_marker_concat_va"], 0x00DF466C),
                                (family_sites["fami_resource_lookup_va"], 0x00CC027C),
                                (0x00AF47C8, 0x00E00EB4)):
        if branch_target(binary, segments, pc) != expected_target:
            raise ValueError(f"event 36 dynamic resource/composition helper changed at {pc:#x}")
    if instruction_word(binary, segments, 0x00AF4660) != 0x91008260:
        raise ValueError("event 36 no longer reads stored year at list[0]")
    if instruction_word(binary, segments, 0x00AF47EC) != 0x9100A260:
        raise ValueError("event 36 info token no longer reads related person ID at list[2]")

    for index, index_pc, call_pc in INNER_STORES:
        check_index_store(binary, segments, index_pc, call_pc, index, "intermediate")
    for index, index_pc, call_pc in RETURNED_STORES:
        check_index_store(binary, segments, index_pc, call_pc, index, "returned")

    event36_writer = doevent_report["relationship_outcome_rules"]["events"]["36"]
    if event36_writer["personal_history_dispatch"]["target"] != hex(BRANCH_TARGET):
        raise ValueError("event 36 writer and formatter branches no longer agree")
    if "person.addhistory writes [0,36,temp[2]]" not in "; ".join(event36_writer["known_effects"]):
        raise ValueError("event 36 writer payload is no longer the related-person ID")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_NATIVE_EVENT36_PERSONAL_HISTORY_FORMATTER",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": hashes[file_key(UNITY)],
            "global_metadata_sha256": hashes[file_key(METADATA)],
        },
        "source_hashes": hashes,
        "writer_binding": {
            "event": 36,
            "payload_before_person_addhistory": ["root.ints['year']", 36, "related source-person ID"],
            "related_person_id_source": "temp[2]",
            "writer_report": file_key(DOEVENT_REPORT),
            "dispatch_table_entry_va": hex(table_entry),
            "dispatch_halfword": hex(halfword),
            "formatter_branch_target_va": hex(target),
        },
        "array_allocations": arrays,
        "resource_and_token_sites": bindings,
        "input_shape": ["root.ints['year']", 36, "related source-person ID"],
        "intermediate_array": {
            "length": 6,
            "ordered_components": [
                "event0", "list[0].ToString()", "event1", "eventt340",
                "root.helps.re['fami' + person[list[2]].fami.ToString()]", "de",
            ],
            "family_lookup": {
                "related_person_id_read_va": hex(family_sites["related_person_id_read_va"]),
                "person_fami_field_offset": "0x94",
                "fami_marker_concat_va": hex(family_sites["fami_marker_concat_va"]),
                "fami_resource_lookup_va": hex(family_sites["fami_resource_lookup_va"]),
            },
            "composition_call_va": "0xaf47c8",
            "composition_target_va": "0xe00eb4",
        },
        "returned_array": {
            "length": 3,
            "ordered_components": [
                "String.Concat(intermediate_array[0..5])",
                "info + list[2].ToString()",
                "eventt360",
            ],
            "info_token": info_token,
            "renderer": "root.gethistoty1 resolves info{ID} to namel + namef without root.censor or person.get_onstar",
        },
        "output_stores": {
            "intermediate": [{"index": index, "index_instruction_va": hex(index_pc), "store_call_va": hex(call_pc)}
                              for index, index_pc, call_pc in INNER_STORES],
            "returned": [{"index": index, "index_instruction_va": hex(index_pc), "store_call_va": hex(call_pc)}
                         for index, index_pc, call_pc in RETURNED_STORES],
        },
        "basis": "original UnityFramework raw ARM64 words, event-36 jump table, metadata StringLiteral handles, hash-pinned localized TextAsset, event writer payload, and the independently hash-pinned info token resolver",
        "limitations": [
            "This report pins the static event-36 output and input mapping; exact original on-screen line wrapping, clickable-name behavior, and controlled runtime parity remain unverified."
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: native event 36 personal-history payload, resources, tokens, and output order pinned")


if __name__ == "__main__":
    main()
