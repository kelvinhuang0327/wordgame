#!/usr/bin/env python3
"""Pin the native sect-history formatter branch and resources for event 70."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from analyze_native_person_history_formatter import decode_string_literal_handle, read_word
from decode_native_calendar import metadata_literal
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)


PROJECT = Path(__file__).resolve().parents[1]
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
HISTORY_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/history.cs"
LEAVE_EVENT_ANALYSIS = PROJECT / "research/evidence/native-doevent-71-72-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-event70-history-analysis.json"
FOCUSED_SLICE = PROJECT / ".research-cache/rea-focus/native-event70-history-format.bin"
REA_SNAPSHOT = PROJECT / ".research-cache/rea-focus/native-event70-history-rea-snapshot.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    HISTORY_CS: "a05981ce1e1a8762235f6144ad9186b7d7af2bcdd606f89f74f586e338882721",
    LEAVE_EVENT_ANALYSIS: "2c8b83d0e9534c27505d65e4a3ac7cae442e4e4f41de6a3d44b17bae151b3f87",
}

TABLE_BASE = 0x001A99FC6
BRANCH_BASE = 0x00AD9404
EVENT_ID = 70
EVENT70_TARGET = 0x00ADE904
EVENT70_SLICE_END_EXCLUSIVE = 0x00ADEAB0
EXPECTED_REA_SLICE_SHA256 = "ccfd811255523d8ed881167636190e76e1c452cf92a31ef1b5e91d026b43d31a"
EXPECTED_REA_SNAPSHOT_SHA256 = "3cd7bd1fe73b213f54939a8cb4b2845ee9b771ce41d7ff2adbf562b19d09c3ed"
REA_EVIDENCE_ID = "ev_496c8830dd58074cf05445d3a263d4d89e1b42098c5dd5b3b492f38026e45787"

# These are decoded from the shipped ARM64 instruction words, not from
# Cpp2IL's rendered ADRP destinations.
RESOURCE_SITES = {
    "event0": {
        "adrp": 0x00ADE93C, "add": 0x00ADE940, "load": 0x00ADE944,
        "register": 8, "load_register": 1, "slot": 0x001E6AF30,
        "handle": 0xA0004B29, "literal_index": 9620,
        "words": (0x90009C68, 0x913CC108, 0xF9400101),
        "role": "shared-calendar-year-prefix",
    },
    "event1": {
        "adrp": 0x00ADE980, "add": 0x00ADE984, "load": 0x00ADE988,
        "register": 8, "load_register": 1, "slot": 0x001E6AF40,
        "handle": 0xA0004B2D, "literal_index": 9622,
        "words": (0x90009C68, 0x913D0108, 0xF9400101),
        "role": "shared-calendar-year-unit",
    },
    "name": {
        "adrp": 0x00ADE9DC, "add": 0x00ADE9E0, "load": 0x00ADE9E4,
        "register": 19, "load_register": 0, "slot": 0x001E6E478,
        "handle": 0xA000587B, "literal_index": 11325,
        "words": (0x90009C93, 0x9111E273, 0xF9400260),
        "role": "native-name-token-prefix",
    },
    "eventt700": {
        "adrp": 0x00ADEA10, "add": 0x00ADEA14, "load": 0x00ADEA18,
        "register": 8, "load_register": 1, "slot": 0x001E6B808,
        "handle": 0xA0004D5F, "literal_index": 9903,
        "words": (0xB0009C68, 0x91202108, 0xF9400101),
        "role": "localized-history-text",
    },
    "eventt701": {
        "adrp": 0x00ADEA84, "add": 0x00ADEA88, "load": 0x00ADEA8C,
        "register": 8, "load_register": 1, "slot": 0x001E6B810,
        "handle": 0xA0004D61, "literal_index": 9904,
        "words": (0xB0009C68, 0x91204108, 0xF9400101),
        "role": "localized-history-text",
    },
}

EXPECTED_WORDS = {
    0x00AD93E0: 0x51010D09,  # W9 = list[0] - 67.
    0x00AD93E4: 0x7101113F,  # Bounds check event IDs against 67..135.
    0x00AD93EC: 0x90007E0A,  # ADRP X10, secondary history table.
    0x00AD93F0: 0x913F194A,  # ADD X10, X10, #0xFC6.
    0x00AD93F4: 0x1000008B,  # ADR X11, #0x10 => branch base 0xAD9404.
    0x00AD93F8: 0x7869794C,  # LDRH W12, [X10, X9, LSL #1].
    0x00AD93FC: 0x8B0C096B,  # X11 += halfword << 2.
    0x00AD9400: 0xD61F0160,  # BR X11.
    0x00ADE904: 0xD0009AA8,
    0x00ADE908: 0x91094108,
    0x00ADE90C: 0xF9400100,
    0x00ADE910: 0x528000A1,  # String[5].
    0x00ADE914: 0x97FDD82C,
    0x00ADE9A8: 0x940C8866,  # String.Concat(String, String).
    0x00ADE9B8: 0xD2800001,  # Store date at output index 0.
    0x00ADE9BC: 0x97F99F00,
    0x00ADE9F8: 0x52800021,  # Store candidate name at index 1.
    0x00ADE9FC: 0x97F99EF0,
    0x00ADEA30: 0x52800041,  # Store eventt700 at index 2.
    0x00ADEA34: 0x97F99EE2,
    0x00ADEA3C: 0x7100091F,  # Only emit source name/tail when list.Length > 2.
    0x00ADEA40: 0x5405F769,
    0x00ADEA6C: 0x52800061,  # Store source name at index 3.
    0x00ADEA70: 0x97F99ED3,
    0x00ADEAA4: 0x52800081,  # Store eventt701 at index 4.
    0x00ADEAA8: 0x97F99EC5,
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_hashes() -> dict[str, str]:
    observed = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {path}: {actual}")
        observed[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)] = actual
    return observed


def adr_target(binary: bytes, pc: int, expected_register: int) -> int:
    segments = macho_segments(binary)
    word = read_word(binary, segments, pc)
    if word & 0x9F000000 != 0x10000000 or word & 31 != expected_register:
        raise ValueError(f"{pc:#x} is not ADR X{expected_register}: {word:#010x}")
    immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
    return pc + sign_extend(immediate, 21)


def main() -> None:
    source_hashes = require_hashes()
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    history_isil = HISTORY_ISIL.read_text(encoding="utf-8")
    history_cs = HISTORY_CS.read_text(encoding="utf-8")
    leave_report = json.loads(LEAVE_EVENT_ANALYSIS.read_text(encoding="utf-8"))
    segments = macho_segments(binary)

    slice_offset = file_offset_for_va(
        segments, EVENT70_TARGET, EVENT70_SLICE_END_EXCLUSIVE - EVENT70_TARGET,
    )
    expected_slice = binary[slice_offset:slice_offset + EVENT70_SLICE_END_EXCLUSIVE - EVENT70_TARGET]
    focused_slice = FOCUSED_SLICE.read_bytes()
    if focused_slice != expected_slice or hashlib.sha256(focused_slice).hexdigest() != EXPECTED_REA_SLICE_SHA256:
        raise ValueError("REA focused raw slice no longer matches the event-70 source VA range")
    rea_snapshot_bytes = REA_SNAPSHOT.read_bytes()
    if hashlib.sha256(rea_snapshot_bytes).hexdigest() != EXPECTED_REA_SNAPSHOT_SHA256:
        raise ValueError("REA focused-analysis snapshot digest changed")
    rea_snapshot = json.loads(rea_snapshot_bytes)
    rea_record = next((record for record in rea_snapshot.get("evidence_bundle", {}).get("records", [])
                       if record.get("evidence_id") == REA_EVIDENCE_ID), None)
    if (rea_snapshot.get("target", {}).get("sha256") != EXPECTED_REA_SLICE_SHA256
        or rea_snapshot.get("target", {}).get("entry_point") != hex(EVENT70_TARGET)
        or rea_snapshot.get("target", {}).get("architecture") != "arm64"
        or rea_record is None
        or rea_record.get("operation") != "read_function_instructions"
        or rea_record.get("provider", {}).get("id") != "ghidra"
        or rea_record.get("normalized_result", {}).get("procedure", {}).get("body", {}).get("total_bytes") != len(focused_slice)):
        raise ValueError("REA focused slice evidence does not match the pinned event-70 formatter range")

    raw_words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"event-70 formatter instruction changed at {address:#x}: "
                f"expected {expected:#010x}, got {actual:#010x}"
            )
        raw_words[hex(address)] = hex(actual)

    table_base = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    if table_base != TABLE_BASE:
        raise ValueError(f"history.re secondary table changed: {table_base:#x}")
    adr_branch_base = adr_target(binary, 0x00AD93F4, 11)
    if adr_branch_base != BRANCH_BASE:
        raise ValueError(f"history.re secondary branch base changed: {adr_branch_base:#x}")
    table_entry = table_base + (EVENT_ID - 67) * 2
    halfword = struct.unpack_from("<H", binary, file_offset_for_va(segments, table_entry, 2))[0]
    branch_target = adr_branch_base + (halfword << 2)
    if (table_entry != 0x001A99FCC or halfword != 0x1540
        or branch_target != EVENT70_TARGET):
        raise ValueError(
            f"event-70 secondary table target changed: entry={table_entry:#x}, "
            f"halfword={halfword:#x}, target={branch_target:#x}"
        )

    leave_history = leave_report.get("leave_event_lifecycle", {}).get("person_leaveevent", {}).get("event_70_expiry", {}).get("history", {})
    expected_writer = {
        "personal_input_payload": [0, 70, "candidateId", "sourceId"],
        "sect_payload": [70, "candidateId", "sourceId"],
        "personal_addhistory_call": "0x00B47DC4",
        "sect_root_addhistorya_call": "0x00B4853C",
    }
    if leave_history != expected_writer:
        raise ValueError("hash-pinned event-70 writer payload/calls changed")
    if leave_report.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY]:
        raise ValueError("event-70 writer evidence refers to a different UnityFramework")

    if "public static String[] re(Int32[] list)" not in history_cs:
        raise ValueError("Cpp2IL history.re declaration changed")
    history_method = history_isil.split("Method: System.String[] re(System.Int32[] list)", 1)
    if len(history_method) != 2:
        raise ValueError("Cpp2IL history.re method anchor is missing")
    history_method = history_method[1].split("\nMethod: ", 1)[0]
    anchors = (
        "0x00AD93EC ADRP X10, 0xFC0000",
        "0x00AD93F8 LDRH W12, [X10, X9, LSL #1]",
        "0x00AD9400 BR X11",
        "0x00ADE910 MOVZ W1, 0x5",
        "0x00ADEA3C CMP W8, 0x2",
        "0x00ADEAAC B 0xADA76C",
    )
    for anchor in anchors:
        if anchor not in history_method:
            raise ValueError(f"Cpp2IL event-70 history formatter anchor changed: {anchor}")

    resource_bindings = {}
    for key, site in RESOURCE_SITES.items():
        actual_words = tuple(read_word(binary, segments, site[part]) for part in ("adrp", "add", "load"))
        if actual_words != site["words"]:
            raise ValueError(f"event-70 resource lookup changed for {key}: {actual_words!r}")
        slot = add_target(
            binary, site["add"], site["register"],
            adrp_target(binary, site["adrp"], site["register"]),
        )
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, site["slot"], 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if (slot != site["slot"] or handle != site["handle"]
            or literal_index != site["literal_index"] or literal != key):
            raise ValueError(f"event-70 StringLiteral binding changed for {key}")
        localized_text = resources.get(key)
        if not isinstance(localized_text, str):
            raise ValueError(f"event-70 localized resource {key} is absent")
        resource_bindings[key] = {
            "role": site["role"],
            "localized_text": localized_text,
            "string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "lookup_instruction_vas": [hex(site[part]) for part in ("adrp", "add", "load")],
            "lookup_instruction_words": [hex(word) for word in actual_words],
        }

    output = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT70_SECT_HISTORY_FORMATTER",
        "target": {
            "application": "/Applications/建立门派.app",
            "architecture": "arm64",
            "authority": "shipped UnityFramework ARM64 instructions, hash-pinned Cpp2IL method anchors, IL2CPP metadata StringLiteral handles, localized TextAsset, and event writer report",
            "unityframework_sha256": EXPECTED_HASHES[UNITY],
        },
        "source_hashes": source_hashes,
        "rea_focused_analysis": {
            "provider": "REA 6.7.0 / Ghidra 12.1.4",
            "analysis_operation": "read_function_instructions",
            "evidence_id": REA_EVIDENCE_ID,
            "slice_path": str(FOCUSED_SLICE.relative_to(PROJECT)),
            "slice_sha256": EXPECTED_REA_SLICE_SHA256,
            "slice_va_range_inclusive": [hex(EVENT70_TARGET), hex(EVENT70_SLICE_END_EXCLUSIVE - 1)],
            "snapshot_path": str(REA_SNAPSHOT.relative_to(PROJECT)),
            "snapshot_sha256": EXPECTED_REA_SNAPSHOT_SHA256,
            "observed_instruction_bytes": len(focused_slice),
            "scope": "One 428-byte raw ARM64 formatter branch; no full-file Ghidra analysis, decompilation, or global string scan.",
        },
        "dispatch": {
            "method": "history.re(System.Int32[] list)",
            "event_value_source": "list[0]",
            "event_index_expression": "list[0] - 67",
            "event_id": EVENT_ID,
            "table_base_va": hex(table_base),
            "table_entry_va": hex(table_entry),
            "table_index": EVENT_ID - 67,
            "table_halfword": hex(halfword),
            "branch_base_va": hex(adr_branch_base),
            "branch_target_va": hex(branch_target),
            "writer_evidence": "research/evidence/native-doevent-71-72-analysis.json",
            "writer_evidence_sha256": EXPECTED_HASHES[LEAVE_EVENT_ANALYSIS],
            "writer_payload": expected_writer["sect_payload"],
        },
        "formatter": {
            "branch_va": hex(EVENT70_TARGET),
            "string_array_length": 5,
            "ordered_output_segments": [
                "event0 + root.ints['year'].ToString() + event1",
                "name{list[1]} (candidate disciple returned to the sect)",
                "eventt700",
                "name{list[2]} (missing disciple found in the demonic realm)",
                "eventt701",
            ],
            "list_length_gate": "list.Length > 2 emits output indexes 3 and 4",
            "array_store_indexes": {"0": "0xADE9BC", "1": "0xADE9FC", "2": "0xADEA34", "3": "0xADEA70", "4": "0xADEAA8"},
            "resource_bindings": resource_bindings,
        },
        "raw_arm64_instruction_words": raw_words,
        "basis": "Raw little-endian ARM64 instruction words decode ADRP+ADD and ADR separately; the secondary-table halfword selects the branch; output indexes, payload reads, IL2CPP StringLiteral handles and TextAsset values are independently checked.",
        "limitations": [
            "Cpp2IL's rendered ADRP destinations are not used as address evidence; only raw instruction words are decoded.",
            "The native formatter reads root.ints['year'] at call time; the original event-time refresh order is not established by this formatter analysis.",
            "The separate sect-history archive destination, native list view's display behavior, and controlled original-app event replay remain unverified.",
            "Event-70 candidate iteration order and Unity global random-stream parity remain outside this formatter analysis.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: raw event-70 secondary table resolves to 0xADE904; five history segments, writer payload, StringLiteral handles and localized values are pinned")


if __name__ == "__main__":
    main()
