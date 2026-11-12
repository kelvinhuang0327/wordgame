#!/usr/bin/env python3
"""Pin event 59's per-person history formatter branch and resource tokens."""

from __future__ import annotations

import hashlib
import json
import struct
from datetime import datetime, timezone
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_movz_w,
    file_offset_for_va,
    macho_segments,
    sha256,
)
from analyze_native_person_history_formatter import (
    FIRST_TABLE_BRANCH_BASE,
    conditional_branch_target,
    decode_halfword,
    decode_string_literal_handle,
    read_word,
)


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
GUEST_EVENT59_REPORT = PROJECT / "research/evidence/native-guest-event59-compensation-analysis.json"
HISTORY_TEXT_REPORT = PROJECT / "research/evidence/native-history-text-resources-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-person-event59-formatter-analysis.json"

EXPECTED_INFOHISTORY_ISIL_SHA256 = "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14"
EXPECTED_GUEST_EVENT59_REPORT_SHA256 = "209b2498365a93fb3570b7be1d4adeeda9dd308c77a1760cb6bdab0a799fb364"
EXPECTED_HISTORY_TEXT_REPORT_SHA256 = "6f0a2ef60037fecc2ac732adb874547b62513ba6497b1669856ed4d6e9d7ead8"

EVENT_ID = 59
DISPATCH_TABLE_PAGE_PC = 0x00AF171C
DISPATCH_TABLE_ADD_PC = 0x00AF1720
DISPATCH_TABLE_BASE = 0x00AF1734
EXPECTED_BRANCH_TARGET = 0x00AF57A8
ARRAY_LENGTH_THUNK = 0x00A549C4
ARRAY_SET_VALUE = 0x009465BC
LOCALIZED_LOOKUP = 0x00CC027C
STRING_CONCAT = 0x00DF466C
STRING_ARRAY_CONCAT = 0x00E00EB4

# Each literal is resolved from the raw ARM64 ADRP/ADD pair and the global
# metadata StringLiteral handle, then checked at the exact managed call site.
RESOURCE_SITES = (
    {"key": "event0", "adrp": 0x00AF57F8, "add": 0x00AF57FC, "load": 0x00AF5800, "use": 0x00AF5814, "use_kind": "lookup"},
    {"key": "event1", "adrp": 0x00AF5860, "add": 0x00AF5864, "load": 0x00AF5868, "use": 0x00AF5874, "use_kind": "lookup"},
    {"key": "fami", "adrp": 0x00AF58B0, "add": 0x00AF58B4, "register": 26, "load": 0x00AF58B8, "use": 0x00AF58C0, "use_kind": "concat-and-family-lookup", "secondary_use": 0x00AF58D8},
    {"key": "de", "adrp": 0x00AF58FC, "add": 0x00AF5900, "load": 0x00AF5904, "use": 0x00AF5910, "use_kind": "lookup"},
    {"key": "info", "adrp": 0x00AF5960, "add": 0x00AF5964, "load": 0x00AF5968, "use": 0x00AF5970, "use_kind": "concat-person-token"},
    {"key": "eventt590", "adrp": 0x00AF5994, "add": 0x00AF5998, "load": 0x00AF599C, "use": 0x00AF59A8, "use_kind": "lookup"},
    {"key": "name", "adrp": 0x00AF59D8, "add": 0x00AF59DC, "load": 0x00AF59E0, "use": 0x00AF59E8, "use_kind": "concat-person-token"},
    {"key": "eventt591", "adrp": 0x00AF5A44, "add": 0x00AF5A48, "load": 0x00AF5A4C, "use": 0x00AF5A58, "use_kind": "lookup"},
    {"key": "eventt592", "adrp": 0x00AF5ADC, "add": 0x00AF5AE0, "load": 0x00AF5AE4, "use": 0x00AF5AF0, "use_kind": "lookup"},
    {"key": "wan", "adrp": 0x00AF5B3C, "add": 0x00AF5B40, "load": 0x00AF5B44, "use": 0x00AF5B50, "use_kind": "lookup"},
    {"key": "money", "adrp": 0x00AF5B74, "add": 0x00AF5B78, "load": 0x00AF5B7C, "use": 0x00AF5B88, "use_kind": "lookup"},
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    require(sha256(binary) == EXPECTED_UNITY_SHA256, "UnityFramework SHA-256 changed")
    require(sha256(metadata) == EXPECTED_METADATA_SHA256, "global metadata SHA-256 changed")
    require(sha256(INFOHISTORY_ISIL.read_bytes()) == EXPECTED_INFOHISTORY_ISIL_SHA256, "infohistory ISIL SHA-256 changed")
    require(sha256(GUEST_EVENT59_REPORT.read_bytes()) == EXPECTED_GUEST_EVENT59_REPORT_SHA256, "event-59 writer report SHA-256 changed")
    require(sha256(HISTORY_TEXT_REPORT.read_bytes()) == EXPECTED_HISTORY_TEXT_REPORT_SHA256, "history resource report SHA-256 changed")

    infohistory = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    writer_report = json.loads(GUEST_EVENT59_REPORT.read_text(encoding="utf-8"))
    history_report = json.loads(HISTORY_TEXT_REPORT.read_text(encoding="utf-8"))
    personal_payload = "[year, 59, actor.fami, actor.id, selectedFriend.id, displayAmount, displayFlag]"
    require(writer_report.get("event_context", {}).get("partner_history_and_effects", {}).get("personal_payload") == personal_payload,
            "event-59 personal writer payload changed")
    resource_report = history_report.get("native_sect_guest_event59_history", {}).get("writer_and_formatter", {})
    require(resource_report.get("payload") == "[59, fami, actorId, selectedFriendId, displayAmount, displayFlag]",
            "event-59 shared localized history payload changed")
    require(resource_report.get("output_segments") == [
        "event0 + year + event1 + fami + fami{list[1]} + de",
        "info{list[2]}",
        "eventt590",
        "name{list[3]}",
        "when list[5] == 1: eventt591 + fami + fami{list[1]} + eventt592 + list[4] + wan + money",
    ], "event-59 sect formatter segment source changed")

    dispatch_table = add_target(binary, DISPATCH_TABLE_ADD_PC, 10, adrp_target(binary, DISPATCH_TABLE_PAGE_PC, 10))
    dispatch_entry = dispatch_table + (EVENT_ID - 2) * 2
    dispatch_halfword = decode_halfword(binary, segments, dispatch_entry)
    branch_target_va = DISPATCH_TABLE_BASE + (dispatch_halfword << 2)
    require(branch_target_va == EXPECTED_BRANCH_TARGET,
            f"event-59 personal formatter branch changed: {branch_target_va:#x}")

    resources = []
    for site in RESOURCE_SITES:
        register = site.get("register", 8)
        slot = add_target(binary, site["add"], register, adrp_target(binary, site["adrp"], register))
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, key = decode_string_literal_handle(metadata, handle)
        require(key == site["key"], f"event-59 resource key changed at {site['add']:#x}: {key!r}")
        require(f"0x{site['adrp']:08X} ADRP X{register}," in infohistory, f"ISIL ADRP anchor missing at {site['adrp']:#x}")
        require(f"0x{site['add']:08X} ADD X{register}, X{register}," in infohistory, f"ISIL ADD anchor missing at {site['add']:#x}")
        output_register = 0 if site["key"] in ("fami", "info", "name") else 1
        require(f"0x{site['load']:08X} LDR X{output_register}, [X{register}]" in infohistory,
                f"ISIL key-load anchor missing at {site['load']:#x}")
        expected_target = STRING_CONCAT if "concat" in site["use_kind"] else LOCALIZED_LOOKUP
        require(branch_target(binary, segments, site["use"]) == expected_target,
                f"event-59 {key} consumer changed at {site['use']:#x}")
        resources.append({
            "key": key,
            "literal_index": literal_index,
            "slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "load_pc": hex(site["load"]),
            "consumer_pc": hex(site["use"]),
            "consumer": site["use_kind"],
        })
        if site.get("secondary_use") is not None:
            require(branch_target(binary, segments, site["secondary_use"]) == LOCALIZED_LOOKUP,
                    f"event-59 dynamic {key} family lookup changed")

    # The first output group is joined into slot 0. Source and target tokens
    # occupy slots 1 and 3; compensation is only assembled into slot 4.
    required_words = {
        0x00AF57B4: 0x528000A1,  # MOVZ W1, #5; first String[] length
        0x00AF57B8: 0x97FD7C83,  # array-length helper
        0x00AF57C4: 0x528000A1,  # second String[] length
        0x00AF57C8: 0x97FD7C7F,
        0x00AF5944: 0xB9400328,  # read input Int32[] length
        0x00AF5948: 0x721E751F,  # AND length with ~3; require at least 4 for source token
        0x00AF59FC: 0xB9400328,  # read input length before compensation gate
        0x00AF5A00: 0x71001D1F,  # CMP input length, #7
        0x00AF5A08: 0xB9403A68,  # LDR W8, [X19, #0x38]; input[6] display flag
        0x00AF5A0C: 0x7100051F,  # CMP display flag, #1
        0x00AF5B10: 0x9100D260,  # ADD X0, X19, #0x34; input[5] display amount
        0x00AF5BA0: 0xD2800001,  # compensation String.Concat(String[]) result index
        0x00AF5BB0: 0x52800081,  # MOVZ W1, #4; store optional compensation at slot 4
    }
    for address, expected_word in required_words.items():
        actual = read_word(binary, segments, address)
        require(actual == expected_word,
                f"event-59 formatter instruction changed at {address:#x}: {actual:#010x}")

    require(branch_target(binary, segments, 0x00AF57B8) == ARRAY_LENGTH_THUNK, "event-59 first array allocation changed")
    require(branch_target(binary, segments, 0x00AF57C8) == ARRAY_LENGTH_THUNK, "event-59 second array allocation changed")
    require(branch_target(binary, segments, 0x00AF592C) == STRING_ARRAY_CONCAT, "event-59 prefix concatenation changed")
    require(branch_target(binary, segments, 0x00AF5BA4) == STRING_ARRAY_CONCAT, "event-59 optional compensation concatenation changed")
    output_slots = (
        (0x00AF593C, 0x00AF5940, 0),
        (0x00AF597C, 0x00AF5980, 1),
        (0x00AF59B4, 0x00AF59B8, 2),
        (0x00AF59F4, 0x00AF59F8, 3),
        (0x00AF5BB0, 0x00AF5BB4, 4),
    )
    for index_pc, set_pc, expected_index in output_slots:
        require(decode_movz_w(binary, segments, index_pc, 1) == expected_index,
                f"event-59 output slot index changed at {index_pc:#x}")
        require(branch_target(binary, segments, set_pc) == ARRAY_SET_VALUE,
                f"event-59 output slot write changed at {set_pc:#x}")
    require(conditional_branch_target(binary, segments, 0x00AF594C) == 0x00B07740,
            "event-59 source-token length gate changed")
    require(conditional_branch_target(binary, segments, 0x00AF5890) == 0x00B07338,
            "event-59 family-token length gate changed")
    require(conditional_branch_target(binary, segments, 0x00AF5A04) == 0x00AF8C18,
            "event-59 optional compensation length gate changed")
    require(conditional_branch_target(binary, segments, 0x00AF5A10) == 0x00AF8C18,
            "event-59 optional compensation flag gate changed")

    report = {
        "status": "PASS_HASH_PINNED_EVENT59_PERSONAL_FORMATTER",
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": sha256(binary),
            "metadata_sha256": sha256(metadata),
        },
        "dispatch": {
            "method": "infohistory.re(System.Int32[] list)",
            "event_id_source": "list[1]",
            "table_entry_va": hex(dispatch_entry),
            "table_halfword": hex(dispatch_halfword),
            "branch_target_va": hex(branch_target_va),
            "first_output_array_length": 5,
            "prefix_group_array_length": 5,
        },
        "writer_input": personal_payload,
        "output_slots": [
            {"slot": 0, "shape": "event0 + list[0] + event1 + fami + fami{list[2]} + de", "condition": "event-59 branch; family lookup requires a known localized fami{code}"},
            {"slot": 1, "shape": "info{list[3]}", "condition": "input Int32[] length >= 4"},
            {"slot": 2, "shape": "eventt590", "condition": "event-59 branch"},
            {"slot": 3, "shape": "name{list[4]}", "condition": "input Int32[] length >= 5"},
            {"slot": 4, "shape": "eventt591 + fami + fami{list[2]} + eventt592 + list[5] + wan + money", "condition": "input Int32[] length >= 7 and list[6] == 1"},
        ],
        "resource_keys": resources,
        "source_hashes": {
            "infohistory_isil": sha256(INFOHISTORY_ISIL.read_bytes()),
            "guest_event59_writer_report": sha256(GUEST_EVENT59_REPORT.read_bytes()),
            "history_text_report": sha256(HISTORY_TEXT_REPORT.read_bytes()),
        },
        "limitations": [
            "The formatter reads root.ints['year']; event-time cache refresh parity is not established by this branch.",
            "The local source-name token and target-name censor/star behavior are reconstructed from the verified info/name token paths; controlled original-app rendering remains unverified.",
            "This branch analysis establishes display assembly, not Unity RNG state or global event call-order parity.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "branch": hex(branch_target_va), "resource_keys": [row["key"] for row in resources], "output": str(OUTPUT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
