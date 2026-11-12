#!/usr/bin/env python3
"""Pin event-83 personal-history writing and formatting to the installed build."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

from analyze_native_person_history_formatter import (
    decode_halfword,
    decode_string_literal_handle,
    method_body,
    read_word,
)
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
TEXT_ASSET_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
RESOURCE_ASSET = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/resources.assets")
TOKEN_ANALYSIS = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
HISTORY_YEAR_ANALYSIS = PROJECT / "research/evidence/native-person-history-year-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-event83-personal-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    RESOURCE_ASSET: "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    TEXT_ASSET_EXPORT: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    TOKEN_ANALYSIS: "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2",
    HISTORY_YEAR_ANALYSIS: "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029",
}

SECOND_DISPATCH_TABLE_VA = 0x001A9A452
SECOND_DISPATCH_BASE_VA = 0x00AF89E4
EVENT_ID = 83
EVENT_BRANCH_VA = 0x00AFC47C

RESOURCE_SITES = {
    "event0": (0x00AFC4BC, 0x00AFC4C0, 0x00AFC4C4, 8, 0x001E6AF30, 9620),
    "event1": (0x00AFC508, 0x00AFC50C, 0x00AFC510, 8, 0x001E6AF40, 9622),
    "name": (0x00AFC564, 0x00AFC568, 0x00AFC56C, 21, 0x001E6E478, 11325),
    "eventt830": (0x00AFC598, 0x00AFC59C, 0x00AFC5A0, 8, 0x001E6B8B8, 9925),
    "eventt831": (0x00AFC608, 0x00AFC60C, 0x00AFC610, 8, 0x001E6B8C0, 9926),
    "eventt832": (0x00AFC678, 0x00AFC67C, 0x00AFC680, 8, 0x001E6B8C8, 9927),
}

EXPECTED_RESOURCE_TEXT = {
    "event0": "第",
    "event1": "年 ",
    "eventt830": "在",
    "eventt831": "和別人結為道侶後，輾轉反側，日夜煎熬，終成心魔。竟突有一日擄走了",
    "eventt832": "，遁入魔域，不知所蹤",
}

SECT_DISPATCH_TABLE_VA = 0x001A99FC6
SECT_DISPATCH_BASE_VA = 0x00AD9404
SECT_EVENT_BRANCH_VA = 0x00ADE400
SECT_RESOURCE_SITES = {
    "event0": (0x00ADE438, 0x00ADE43C, 0x00ADE440, 8, 0x001E6AF30, 9620),
    "event1": (0x00ADE47C, 0x00ADE480, 0x00ADE484, 8, 0x001E6AF40, 9622),
    "name": (0x00ADE4D8, 0x00ADE4DC, 0x00ADE4E0, 19, 0x001E6E478, 11325),
    "eventt830": (0x00ADE50C, 0x00ADE510, 0x00ADE514, 8, 0x001E6B8B8, 9925),
    "eventt831": (0x00ADE57C, 0x00ADE580, 0x00ADE584, 8, 0x001E6B8C0, 9926),
    "eventt832": (0x00ADE5F0, 0x00ADE5F4, 0x00ADE5F8, 8, 0x001E6B8C8, 9927),
}

EXPECTED_RAW_WORDS = {
    0x00AFC554: 0x9100A260,  # ADD X0, X19, 0x28 (list[2])
    0x00AFC5CC: 0x9100B260,  # ADD X0, X19, 0x2C (list[3])
    0x00AFC63C: 0x9100B260,  # the list[3] name token is emitted again
    0x00B21B8C: 0xF0009896,  # ADRP X22, page of the native static slot
    0x00B21B90: 0x910022D6,  # ADD X22, X22, 8
    0x00B21B94: 0xF94002C0,  # LDR X0, [X22]; X22 itself remains the slot address
    0x00B21E20: 0xB9002429,  # candidate personal row event 83 at element 1
    0x00B21E30: 0xB9002829,  # candidate personal row source ID at element 2
    0x00B21E3C: 0xB9002C36,  # candidate personal row W22 at element 3
    0x00B21E78: 0xB9002029,  # sect row event 83 at element 0
    0x00B21E88: 0xB9002429,  # sect row source ID at element 1
    0x00B21E94: 0xB9002836,  # sect row W22 at element 2
    0x00B21ECC: 0xB9002429,  # source personal row event 83 at element 1
    0x00B21EDC: 0xB9002829,  # source personal row source ID at element 2
    0x00B21EE8: 0xB9002C36,  # source personal row W22 at element 3
}

EVENT143_CALL_TARGETS = (
    ("source.addtag(15)", 0x00B21D14, 0x00B3F434),
    ("source.set_fami(7)", 0x00B21D24, 0x00B3F424),
    ("source.set_guest(true)", 0x00B21D34, 0x00B402AC),
    ("source.set_leave(true)", 0x00B21D44, 0x00B4027C),
    ("source.leavec0()", 0x00B21D50, 0x00B48910),
    ("candidate.set_live(false)", 0x00B21DB0, 0x00B3F0C0),
    ("candidate.set_leave(true)", 0x00B21DC0, 0x00B4027C),
    ("root.leaveevent(0, candidate)", 0x00B21DE0, 0x00BDAB5C),
    ("candidate.set_partner0(source.id)", 0x00B21DF0, 0x00B402DC),
    ("candidate.addhistory(event83)", 0x00B21E48, 0x00B452A4),
    ("root.addhistorya(event83)", 0x00B21EA4, 0x00B72B70),
    ("source.addhistory(event83)", 0x00B21EF4, 0x00B452A4),
    ("candidate.leavec(-1)", 0x00B21F04, 0x00B491C4),
)

EVENT143_SET_LIVE_ARGUMENT_ANCHORS = (
    "0x00B21DA4 MOV X0, X20",
    "0x00B21DA8 MOVZ W1, 0x0",
    "0x00B21DB0 BL 0xB3F0C0",
    "0x00B21DB4 MOV X0, X20",
    "0x00B21DB8 MOVZ W1, 0x1",
    "0x00B21DC0 BL 0xB4027C",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_hash(path: Path, expected: str) -> str:
    actual = sha256(path)
    if actual != expected:
        raise ValueError(f"source hash changed for {path}: expected {expected}, got {actual}")
    return actual


def main() -> None:
    hashes = {str(path.relative_to(PROJECT) if path.is_relative_to(PROJECT) else path): require_hash(path, expected)
              for path, expected in EXPECTED_HASHES.items()}
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    infohistory = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    person = PERSON_ISIL.read_text(encoding="utf-8")
    root = ROOT_ISIL.read_text(encoding="utf-8")
    history = HISTORY_ISIL.read_text(encoding="utf-8")
    resources = json.loads(TEXT_ASSET_EXPORT.read_text(encoding="utf-8"))
    token_analysis = json.loads(TOKEN_ANALYSIS.read_text(encoding="utf-8"))
    year_analysis = json.loads(HISTORY_YEAR_ANALYSIS.read_text(encoding="utf-8"))

    if "Method: System.String[] re(System.Int32[] list)" not in infohistory:
        raise ValueError("infohistory.re(Int32[]) signature changed")
    if "Method: System.String[] re(System.Int32[] list)" not in history:
        raise ValueError("history.re(Int32[]) signature changed")
    if "Method: System.Void addhistorya(System.Int32[] list)" not in root:
        raise ValueError("root.addhistorya(Int32[]) signature changed")
    root_addhistorya = method_body(root, "System.Void addhistorya(System.Int32[] list)")
    if "Call history.re, X0" not in root_addhistorya:
        raise ValueError("root.addhistorya no longer forwards the sect payload to history.re")
    if (year_analysis.get("persons_log_binding", {}).get("status") != "confirmed"
            or year_analysis.get("save_serialization_binding", {}).get("output_file") != "persons_log.sa"):
        raise ValueError("person.addhistory -> persons_log.sa binding is no longer confirmed")

    second_table = add_target(binary, 0x00AF89D0, 10, adrp_target(binary, 0x00AF89CC, 10))
    if second_table != SECOND_DISPATCH_TABLE_VA:
        raise ValueError(f"second history dispatch table changed: {second_table:#x}")
    dispatch_entry = second_table + (EVENT_ID - 78) * 2
    dispatch_halfword = decode_halfword(binary, segments, dispatch_entry)
    branch_target_va = SECOND_DISPATCH_BASE_VA + (dispatch_halfword << 2)
    if branch_target_va != EVENT_BRANCH_VA:
        raise ValueError(f"event 83 dispatch target changed: {branch_target_va:#x}")
    if f"0x{EVENT_BRANCH_VA:08X}" not in infohistory:
        raise ValueError("event 83 dispatch target is absent from the hash-pinned ISIL")

    sect_table = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    if sect_table != SECT_DISPATCH_TABLE_VA:
        raise ValueError(f"raw history.re event table changed: {sect_table:#x}")
    sect_entry = sect_table + (EVENT_ID - 0x43) * 2
    sect_halfword = decode_halfword(binary, segments, sect_entry)
    sect_branch_base = 0x00AD93F4 + 0x10
    sect_branch_target = sect_branch_base + (sect_halfword << 2)
    if sect_branch_base != SECT_DISPATCH_BASE_VA or sect_branch_target != SECT_EVENT_BRANCH_VA:
        raise ValueError(f"event 83 history.re dispatch changed: table={sect_table:#x}, target={sect_branch_target:#x}")
    if f"0x{SECT_EVENT_BRANCH_VA:08X}" not in history:
        raise ValueError("event 83 sect formatter target is absent from hash-pinned history.re ISIL")

    sect_literal_bindings = {}
    for key, (adrp_pc, add_pc, load_pc, register, expected_slot, expected_index) in SECT_RESOURCE_SITES.items():
        slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        if slot != expected_slot:
            raise ValueError(f"raw ARM64 sect {key} slot changed: {slot:#x}")
        handle_offset = file_offset_for_va(segments, slot, 8)
        handle = struct.unpack_from("<Q", binary, handle_offset)[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal_index != expected_index or literal != key:
            raise ValueError(f"sect {key} StringLiteral changed: {literal_index} {literal!r}")
        if key in EXPECTED_RESOURCE_TEXT and resources.get(key) != EXPECTED_RESOURCE_TEXT[key]:
            raise ValueError(f"sect localized text changed for {key}")
        sect_literal_bindings[key] = {
            "global_string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "literal": literal,
            "resource_text": resources.get(key),
            "raw_instruction_words": {
                hex(adrp_pc): hex(read_word(binary, segments, adrp_pc)),
                hex(add_pc): hex(read_word(binary, segments, add_pc)),
                hex(load_pc): hex(read_word(binary, segments, load_pc)),
            },
            "basis": "raw ARM64 ADRP/ADD/LDR plus hash-pinned IL2CPP metadata literal and extracted TextAsset",
        }

    sect_output_slots = [
        {"index": 0, "recipe": ["event0", "root.ints['year'].ToString()", "event1"]},
        {"index": 1, "recipe": ["name{list[1]}"], "name_person_id_input_index": 1},
        {"index": 2, "recipe": ["eventt830"]},
        {"index": 3, "recipe": ["name{list[2]}"], "name_person_id_input_index": 2},
        {"index": 4, "recipe": ["eventt831"]},
        {"index": 5, "recipe": ["name{list[2]}"], "name_person_id_input_index": 2},
        {"index": 6, "recipe": ["eventt832"]},
    ]
    sect_slot_calls = [
        (0x00ADE4B4, 0x00ADE4B8, 0),
        (0x00ADE4F4, 0x00ADE4F8, 1),
        (0x00ADE52C, 0x00ADE530, 2),
        (0x00ADE564, 0x00ADE568, 3),
        (0x00ADE59C, 0x00ADE5A0, 4),
        (0x00ADE5D8, 0x00ADE5DC, 5),
        (0x00ADE610, 0x00ADE614, 6),
    ]
    verified_sect_slot_calls = []
    for movz_pc, call_pc, index in sect_slot_calls:
        index_word = read_word(binary, segments, movz_pc)
        call_word = read_word(binary, segments, call_pc)
        expected_index_word = 0xD2800001 if index == 0 else 0x52800001 | (index << 5)
        if index_word != expected_index_word:
            raise ValueError(f"event 83 sect String[] output index changed at {movz_pc:#x}")
        if branch_target(binary, segments, call_pc) != 0x009465BC:
            raise ValueError(f"event 83 sect String[] store helper changed at {call_pc:#x}")
        verified_sect_slot_calls.append({
            "output_index": index,
            "index_instruction_va": hex(movz_pc),
            "index_instruction_word": hex(index_word),
            "store_call_va": hex(call_pc),
            "store_call_instruction_word": hex(call_word),
            "store_helper_target_va": "0x9465bc",
        })

    literal_bindings = {}
    for key, (adrp_pc, add_pc, load_pc, register, expected_slot, expected_index) in RESOURCE_SITES.items():
        slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        if slot != expected_slot:
            raise ValueError(f"raw ARM64 {key} slot changed: {slot:#x}")
        handle_offset = file_offset_for_va(segments, slot, 8)
        handle = struct.unpack_from("<Q", binary, handle_offset)[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal_index != expected_index or literal != key:
            raise ValueError(f"{key} StringLiteral changed: {literal_index} {literal!r}")
        if key in EXPECTED_RESOURCE_TEXT and resources.get(key) != EXPECTED_RESOURCE_TEXT[key]:
            raise ValueError(f"localized text changed for {key}")
        literal_bindings[key] = {
            "global_string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "literal": literal,
            "resource_text": resources.get(key),
            "raw_instruction_words": {
                hex(adrp_pc): hex(read_word(binary, segments, adrp_pc)),
                hex(add_pc): hex(read_word(binary, segments, add_pc)),
                hex(load_pc): hex(read_word(binary, segments, load_pc)),
            },
            "basis": "raw ARM64 ADRP/ADD/LDR plus hash-pinned IL2CPP metadata literal and extracted TextAsset",
        }

    output_slots = [
        {"index": 0, "recipe": ["event0", "Int32.ToString(list[0])", "event1"]},
        {"index": 1, "recipe": ["name{list[2]}"], "name_person_id_input_index": 2},
        {"index": 2, "recipe": ["eventt830"]},
        {"index": 3, "recipe": ["name{list[3]}"], "name_person_id_input_index": 3},
        {"index": 4, "recipe": ["eventt831"]},
        {"index": 5, "recipe": ["name{list[3]}"], "name_person_id_input_index": 3},
        {"index": 6, "recipe": ["eventt832"]},
    ]
    slot_set_calls = [
        (0x00AFC540, 0x00AFC544, 0),
        (0x00AFC580, 0x00AFC584, 1),
        (0x00AFC5B8, 0x00AFC5BC, 2),
        (0x00AFC5F0, 0x00AFC5F4, 3),
        (0x00AFC628, 0x00AFC62C, 4),
        (0x00AFC660, 0x00AFC664, 5),
        (0x00AFC698, 0x00AFC69C, 6),
    ]
    verified_slot_calls = []
    for movz_pc, call_pc, index in slot_set_calls:
        index_word = read_word(binary, segments, movz_pc)
        call_word = read_word(binary, segments, call_pc)
        expected_index_word = 0xD2800001 if index == 0 else 0x52800001 | (index << 5)
        if index_word != expected_index_word:
            raise ValueError(f"event 83 String[] output index changed at {movz_pc:#x}")
        if branch_target(binary, segments, call_pc) != 0x009465BC:
            raise ValueError(f"event 83 String[] store helper changed at {call_pc:#x}")
        verified_slot_calls.append({
            "output_index": index,
            "index_instruction_va": hex(movz_pc),
            "index_instruction_word": hex(index_word),
            "store_call_va": hex(call_pc),
            "store_call_instruction_word": hex(call_word),
            "store_helper_target_va": "0x9465bc",
        })

    adday = method_body(person, "System.Void addday()")
    writer_anchors = (
        "0x00B21E1C MOVZ W9, 0x53",
        "0x00B21E2C LDUR W9, [X19 + 0x28]",
        "0x00B21E3C STR W22, [X1 + 0x2C]",
        "0x00B21E48 BL 0xB452A4",
        "0x00B21E74 MOVZ W9, 0x53",
        "0x00B21E88 STR W9, [X1 + 0x24]",
        "0x00B21E94 STR W22, [X1 + 0x28]",
        "0x00B21EA4 BL 0xB72B70",
        "0x00B21EC8 MOVZ W9, 0x53",
        "0x00B21ED8 LDUR W9, [X19 + 0x28]",
        "0x00B21EE8 STR W22, [X1 + 0x2C]",
        "0x00B21EF4 BL 0xB452A4",
    )
    for anchor in writer_anchors:
        if anchor not in adday:
            raise ValueError(f"event 83 writer anchor changed: {anchor}")
    for anchor in EVENT143_SET_LIVE_ARGUMENT_ANCHORS:
        if anchor not in adday:
            raise ValueError(f"event 143 live/leave setter argument changed: {anchor}")
    event143_setter_positions = [adday.index(anchor) for anchor in EVENT143_SET_LIVE_ARGUMENT_ANCHORS]
    if event143_setter_positions != sorted(event143_setter_positions):
        raise ValueError("event 143 set_live(false) and set_leave(true) order changed")
    for name, call_pc, expected_target in EVENT143_CALL_TARGETS:
        actual_target = branch_target(binary, segments, call_pc)
        if actual_target != expected_target:
            raise ValueError(
                f"event 143 call target changed for {name} at {call_pc:#x}: "
                f"expected {expected_target:#x}, got {actual_target:#x}"
            )
    event143_call_anchor_positions = [
        adday.index(f"0x{call_pc:08X} BL 0x{expected_target:X}")
        for _name, call_pc, expected_target in EVENT143_CALL_TARGETS
    ]
    if event143_call_anchor_positions != sorted(event143_call_anchor_positions):
        raise ValueError("event 143 setters, leave-event scheduling, histories, or leavec call order changed")
    if branch_target(binary, segments, 0x00B21E48) != 0x00B452A4:
        raise ValueError("event 83 candidate person.addhistory call target changed")
    if branch_target(binary, segments, 0x00B21EA4) != 0x00B72B70:
        raise ValueError("event 83 root.addhistorya call target changed")
    if branch_target(binary, segments, 0x00B21EF4) != 0x00B452A4:
        raise ValueError("event 83 source person.addhistory call target changed")

    static_slot_page = adrp_target(binary, 0x00B21B8C, 22)
    static_slot_va = add_target(binary, 0x00B21B90, 22, static_slot_page)
    if static_slot_va != 0x01E34008:
        raise ValueError(f"event 83 W22 source slot changed: {static_slot_va:#x}")
    for address, expected in EXPECTED_RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 instruction changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")

    x22_rewrites = []
    for line in adday.splitlines():
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line)
        if not match:
            continue
        address = int(match.group(1), 16)
        if 0x00B21B94 < address < 0x00B21EF4 and re.search(
            r"\b(?:ADRP|ADD|MOVZ?|MOVN|LDR)\s+[WX]22\b", match.group(2),
        ):
            x22_rewrites.append(line)
    if x22_rewrites:
        raise ValueError(f"X22 is overwritten before the event-83 STR sites: {x22_rewrites}")

    name_resolver = token_analysis.get("token_resolvers", {}).get("name", {})
    if name_resolver.get("token_format") != "name{personId}":
        raise ValueError("native name-token format changed")
    missing_name_behavior = token_analysis.get("missing_dictionary_key_behavior", {}).get("person_name", {})
    if "String.Empty" not in missing_name_behavior.get("result", ""):
        raise ValueError("name-token missing-ID fallback is no longer pinned to String.Empty")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT83_PERSONAL_AND_SECT_WRITERS_FORMATTERS_WITH_OPAQUE_W22",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": hashes[str(UNITY)],
            "metadata_sha256": hashes[str(METADATA)],
        },
        "source_hashes": hashes,
        "dispatch": {
            "method": "infohistory.re(System.Int32[] list)",
            "dispatch_table_va": hex(second_table),
            "event_id": EVENT_ID,
            "entry_va": hex(dispatch_entry),
            "entry_halfword": hex(dispatch_halfword),
            "branch_base_va": hex(SECOND_DISPATCH_BASE_VA),
            "branch_target_va": hex(branch_target_va),
            "basis": "raw Mach-O dispatch halfword plus hash-pinned method listing",
        },
        "formatter": {
            "input_shape": ["nativeYear", 83, "sourcePersonId", "opaqueW22LowWord"],
            "output_segment_count": len(output_slots),
            "output_slots": output_slots,
            "verified_output_store_calls": verified_slot_calls,
            "literal_bindings": literal_bindings,
            "name_token_resolution": {
                "format": name_resolver["token_format"],
                "missing_id_behavior": missing_name_behavior["result"],
                "evidence_report": str(TOKEN_ANALYSIS.relative_to(PROJECT)),
                "evidence_report_sha256": hashes[str(TOKEN_ANALYSIS.relative_to(PROJECT))],
            },
            "raw_arm64_instruction_words": {hex(pc): hex(read_word(binary, segments, pc))
                                             for pc in EXPECTED_RAW_WORDS},
            "basis": "hash-pinned infohistory.re ISIL, raw dispatch and String[] store instructions, literal handles, metadata, and extracted TextAsset",
        },
        "sect_formatter": {
            "method": "history.re(System.Int32[] list)",
            "dispatch": {
                "dispatch_table_va": hex(sect_table),
                "event_id": EVENT_ID,
                "entry_va": hex(sect_entry),
                "entry_halfword": hex(sect_halfword),
                "branch_base_va": hex(sect_branch_base),
                "branch_target_va": hex(sect_branch_target),
                "basis": "raw ARM64 ADRP/ADD/LDRH/ADR/ADD/BR dispatch; the Cpp2IL ADRP operand is not used as the table address",
            },
            "input_shape": [83, "sourcePersonId", "opaqueW22LowWord"],
            "year_source": "root.ints['year'] read by root.addhistorya -> history.re",
            "output_segment_count": len(sect_output_slots),
            "output_slots": sect_output_slots,
            "verified_output_store_calls": verified_sect_slot_calls,
            "literal_bindings": sect_literal_bindings,
            "name_token_resolution": {
                "format": name_resolver["token_format"],
                "missing_id_behavior": missing_name_behavior["result"],
                "evidence_report": str(TOKEN_ANALYSIS.relative_to(PROJECT)),
                "evidence_report_sha256": hashes[str(TOKEN_ANALYSIS.relative_to(PROJECT))],
            },
            "basis": "hash-pinned root.addhistorya -> history.re call, raw switch dispatch and seven String[] store instructions, literal handles, metadata, and extracted TextAsset",
        },
        "writer": {
            "method": "person.addday()",
            "event143_state_transition": {
                "register_roles": {"X19": "source", "X20": "candidate"},
                "calls_in_order": [
                    {"call": name, "va": hex(call_pc), "target_va": hex(target)}
                    for name, call_pc, target in EVENT143_CALL_TARGETS
                ],
                "candidate_live_leave_arguments": {
                    "set_live_receiver": "X20",
                    "set_live_value": False,
                    "set_live_va": hex(0x00B21DB0),
                    "set_leave_receiver": "X20",
                    "set_leave_value": True,
                    "set_leave_va": hex(0x00B21DC0),
                    "leaveevent_va": hex(0x00B21DE0),
                },
                "basis": "hash-pinned person.adday() instruction listing and raw ARM64 call-target verification",
            },
            "personal_history_writes": [
                {
                    "owner": "X20 candidate",
                    "event_id": 83,
                    "input_fields_after_year_prefix": ["eventId", "X19 source person ID", "low 32 bits of X22"],
                    "addhistory_call_va": "0xb21e48",
                    "call_target_va": "0xb452a4",
                },
                {
                    "owner": "X19 source",
                    "event_id": 83,
                    "input_fields_after_year_prefix": ["eventId", "X19 source person ID", "low 32 bits of X22"],
                    "addhistory_call_va": "0xb21ef4",
                    "call_target_va": "0xb452a4",
                },
            ],
            "sect_history_write": {
                "input_fields": [83, "X19 source person ID", "low 32 bits of X22"],
                "addhistorya_call_va": "0xb21ea4",
                "call_target_va": "0xb72b70",
                "direct_history_re_forwarding": True,
            },
            "w22_provenance": {
                "address_register": "X22",
                "preferred_image_slot_va": hex(static_slot_va),
                "runtime_low_word": "UNKNOWN; ASLR/runtime relocation is not available from the pinned file",
                "stored_fields": ["candidate personal row", "sect row", "source personal row"],
                "person_id_semantics": "not proven to be a person ID; value is the low word of the static-slot address register",
            },
            "native_person_addhistory_year_prefix": {
                "behavior": "prepends root.ints['year'] at input element 0 before storing personal history",
                "evidence_report": str(HISTORY_YEAR_ANALYSIS.relative_to(PROJECT)),
                "evidence_report_sha256": hashes[str(HISTORY_YEAR_ANALYSIS.relative_to(PROJECT))],
            },
            "basis": "raw writer stores/call targets plus hash-pinned person.adday(), root.addhistorya(), and person.addhistory() evidence",
        },
        "prototype_representation": {
            "opaque_name_reference_surrogate": -2147483648,
            "surrogate_meaning": "guaranteed missing-key marker in the local nonnegative person-ID domain; renders as an empty name",
            "raw_native_field_exact": False,
            "display_assumption": "the runtime low word of the static slot does not collide with a live person ID; the relocated numeric value is unobserved",
        },
        "limitations": [
            "The W22 field is an address-derived low word, not a verified person ID. The runtime value after ASLR is unknown, so the prototype stores a marked nonmatching surrogate; raw persons_log bytes are not reproduced exactly for this field.",
            "Both personal and sect event-83 formatters use seven mapped segments; the runtime W22 value and the corresponding resolved name remain unknown.",
            "No controlled original-app event-143 replay was available to observe the actual W22 value or rendered event-83 rows.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event 143 setter/event order and event 83 dispatch, literal handles, seven-segment formatters, and three history writers are hash-pinned")
    print("LIMIT: W22 runtime low word remains unknown; prototype uses an explicit missing-name surrogate, not a raw-byte match")


if __name__ == "__main__":
    main()
