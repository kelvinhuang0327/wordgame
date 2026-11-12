#!/usr/bin/env python3
"""Pin the native renderer paths for event-history info/name/book/legacy tokens."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from decode_native_calendar import metadata_literal
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
BOOK_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/book.txt"
INT32_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Int32.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
DICTIONARY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
BOOK_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/book.cs"
LEGACY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/legacy.txt"
LEGACY_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/legacy.cs"
MYDICSTRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicstring.txt"
MYDICSTRING_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicstring.cs"
RESOURCE_ASSET = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/resources.assets")
PRIVATE_TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"

EXPECTED_HASHES = {
    UNITY: EXPECTED_UNITY_SHA256,
    METADATA: EXPECTED_METADATA_SHA256,
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    BOOK_ISIL: "d19777eadf1079933c86a428212d896a6ec32d8c9ca29b30f14a09d05f9bb604",
    INT32_ISIL: "127b9d75f2ffb3dcfdc59993988e58547866502c77156e652333cafe840c5b4f",
    STRING_ISIL: "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    DICTIONARY_ISIL: "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb",
    ROOT_CS: "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    BOOK_CS: "19908993326e5b1f0362ed46268bea57d934b4485e9f915075c5acb9f253bd7b",
    LEGACY_ISIL: "249c0cafa84c837f785fd90f054b38d669bb13da5fba754398dd06482cdb1a40",
    LEGACY_CS: "947db4a972a264f71dd55686fea148fb92312ed13c27a7819bfc7a7ce0d73942",
    MYDICSTRING_ISIL: "d684875b887ede57e4337da890ab48d4c1f6a8e1e54f3f8c291d3926abb2eb6a",
    MYDICSTRING_CS: "7c3968ff8af6dd874cdd60b6dcecfb83f8b60da344f68deb81e1948e6a2d912e",
    RESOURCE_ASSET: "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
    PRIVATE_TEXT_ASSET: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

REA_SNAPSHOT = ".research-cache/rea-focus/unityframework-root-showtextwithbt-2026-10-22.snapshot.json"
REA_SNAPSHOT_SHA256 = "73b229bdebb1f8be574523589e5fd73afac250d3e9e702ea3061348961b33e48"
REA_EVIDENCE_ID = "ev_8c30a0dce4fa8088712eecc150895f94b1097a1e018b4aabaa981b79f74e00e7"
SHOWTEXT_ENTRY = 0x00B783B8
SHOWTEXT_END_EXCLUSIVE = 0x00B79FE8
GETHISTORY_ENTRY = 0x00B77728
GETHISTORY_END_EXCLUSIVE = 0x00B778D0

EXPECTED_WORDS = {
    0x00B77740: 0xAA0203F5,  # Save type argument in X21.
    0x00B77744: 0xAA0103F3,  # Save String[] text argument in X19.
    0x00B77748: 0xAA0003F4,  # Save root instance in X20.
    0x00B777E0: 0x34000295,  # Select prefab path by type.
    0x00B77898: 0xAA1403E0,  # root.showtextwithbt arg0 = root.
    0x00B7789C: 0xAA1503E1,  # root.showtextwithbt arg1 = instantiated history view.
    0x00B778A0: 0xAA1303E2,  # root.showtextwithbt arg2 = original String[] text.
    0x00B778A4: 0x52800003,  # root.showtextwithbt type = 0.
    0x00B778A8: 0x940002C4,  # root.showtextwithbt.
    0x00B78900: 0x90009709,  # Initialize the name-token display value from String.Empty.
    0x00B78904: 0x910AC129,
    0x00B78908: 0xF9400138,
    0x00B7896C: 0x34002D00,  # Missing person key goes to the shared empty-value path.
    0x00B78DA4: 0x34000968,  # Missing book key goes to the pblank0 fallback.
    0x00B78EDC: 0xF9405C08,  # root.helps at root + 0xB8.
    0x00B78EE0: 0xF9400D00,  # mydicstring.re Dictionary at object offset +0x18.
    0x00B78EE8: 0xD00097A8,
    0x00B78EEC: 0x913B6108,
    0x00B78EF0: 0xF9400101,  # pblank0 key.
    0x00B78F04: 0x94051CDE,  # Dictionary<String, String>.get_Item.
    0x00B78F08: 0xF9401FF8,  # Keep fallback string for the shared renderer path.
    0x00B78F0C: 0x90009708,  # Shared comparison uses String.Empty.
    0x00B78F10: 0x910AC108,
    0x00B78F14: 0xF9400101,
    0x00B78F20: 0x940A1D84,  # String.op_Inequality against String.Empty.
    0x00B78F24: 0x34FFC320,  # Empty value skips non-empty dynamic display construction.
    0x00B78AA8: 0x340006E0,  # Non-info marker skips the info resolver.
    0x00B78AC4: 0xF9401900,  # Load the root person dictionary field.
    0x00B78AE4: 0x940520C0,  # Dictionary<Int32, person>.ContainsKey.
    0x00B78AE8: 0x34002120,  # Missing info-person key uses the shared empty fallback.
    0x00B78B28: 0x94051DD5,  # Dictionary<Int32, person>.get_Item.
    0x00B78B44: 0xF9400D18,  # person.namel at +0x18.
    0x00B78B64: 0x94051DC6,  # Dictionary<Int32, person>.get_Item.
    0x00B78B70: 0xF9401101,  # person.namef at +0x20.
    0x00B78B7C: 0x9409EEBC,  # String.Concat(String, String).
    0x00B788D8: 0x940A3155,  # String.Substring(startIndex)
    0x00B788E0: 0x940F840A,  # Int32.Parse(String)
    0x00B78928: 0x940A1EEF,  # String.op_Equality
    0x00B78968: 0x9405211F,  # Dictionary.ContainsKey
    0x00B789AC: 0x94051E34,  # Dictionary.get_Item
    0x00B789C8: 0xF9400D18,  # person.namel at +0x18
    0x00B789E8: 0x94051E25,  # Dictionary.get_Item
    0x00B789F4: 0xF9401101,  # person.namef at +0x20
    0x00B78A00: 0x9409EF1B,  # String.Concat(String, String)
    0x00B78A08: 0x97FF84C4,  # root.censor
    0x00B78A3C: 0x94051E10,  # Dictionary.get_Item
    0x00B78A4C: 0x97FF19DF,  # person.get_onstar
    0x00B78A50: 0x340025E0,  # false skips the star suffix
    0x00B78A68: 0x9409EF01,  # String.Concat(String, String)
    0x00B78D54: 0x940A1DE4,  # String.op_Equality
    0x00B78D94: 0x94052014,  # Dictionary.ContainsKey
    0x00B78DDC: 0x94051D28,  # Dictionary.get_Item
    0x00B78DEC: 0x97FEEF28,  # book.get_name
    0x00B78EC4: 0x97FF8395,  # root.censor
    0x00B78E28: 0x34000720,  # Non-legacy marker skips the legacy resolver.
    0x00B78E44: 0xF9403500,  # Load the integer-keyed legacy dictionary through root.helps.
    0x00B78E64: 0x94051FE0,  # Dictionary<Int32, legacy>.ContainsKey.
    0x00B78E74: 0x340002E8,  # Missing legacy key goes to pblank0 fallback.
    0x00B78E88: 0xF9403500,
    0x00B78EAC: 0x94051CF4,  # Dictionary<Int32, legacy>.get_Item.
    0x00B78EBC: 0x97FEEE03,  # legacy.get_name.
}

LITERAL_SITES = {
    "name": {"adrp": 0x00B78918, "add": 0x00B7891C, "load": 0x00B78920, "slot": 0x001E6E478, "index": 11325},
    "info": {"adrp": 0x00B78A94, "add": 0x00B78A98, "load": 0x00B78A9C, "slot": 0x001E6CF80, "index": 10654},
    "star": {"adrp": 0x00B78A54, "add": 0x00B78A58, "load": 0x00B78A5C, "slot": 0x001E725E0, "index": 13418},
    "book": {"adrp": 0x00B78D44, "add": 0x00B78D48, "load": 0x00B78D4C, "slot": 0x001E69330, "index": 8724},
    "legacy": {"adrp": 0x00B78E14, "add": 0x00B78E18, "load": 0x00B78E1C, "slot": 0x001E6D9E8, "index": 10987},
    "empty": {"adrp": 0x00B78F0C, "add": 0x00B78F10, "load": 0x00B78F14, "slot": 0x001E582B0, "index": 0},
    "pblank0": {"adrp": 0x00B78EE8, "add": 0x00B78EEC, "load": 0x00B78EF0, "slot": 0x001E6EED8, "index": 11657},
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_hash(path: Path, expected: str) -> str:
    actual = sha256(path)
    if actual != expected:
        raise ValueError(f"{path}: SHA-256 changed: expected {expected}, got {actual}")
    return actual


def read_u32(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def verify_marker(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]], name: str, site: dict, expected: str) -> dict:
    base = adrp_target(binary, site["adrp"], 8)
    slot = add_target(binary, site["add"], 8, base)
    if slot != site["slot"]:
        raise ValueError(f"{name} literal slot changed: expected {site['slot']:#x}, got {slot:#x}")
    load_word = read_u32(binary, segments, site["load"])
    if load_word & 0xFFC00000 != 0xF9400000 or load_word & 31 != 1 or (load_word >> 5) & 31 != 8:
        raise ValueError(f"{name} literal load instruction changed: {load_word:#010x}")
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
    usage_kind = (handle & 0xE0000000) >> 29
    literal_index = (handle & 0x1FFFFFFF) >> 1
    if usage_kind != 5 or literal_index != site["index"]:
        raise ValueError(f"{name} handle changed: kind={usage_kind}, index={literal_index}")
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    if literal != expected:
        raise ValueError(f"{name} marker changed: expected {expected!r}, got {literal!r}")
    return {
        "global_slot_va": hex(slot),
        "handle": hex(handle),
        "metadata_literal_index": literal_index,
        "literal": literal,
        "utf8_byte_length": byte_length,
        "metadata_data_index": data_index,
        "instructions": {hex(site["adrp"]): hex(read_u32(binary, segments, site["adrp"])),
                         hex(site["add"]): hex(read_u32(binary, segments, site["add"])),
                         hex(site["load"]): hex(load_word)},
    }


def require_anchor(text: str, anchor: str) -> None:
    if anchor not in text:
        raise ValueError(f"hash-pinned Cpp2IL listing is missing {anchor!r}")


def main() -> None:
    source_hashes = {
        str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): require_hash(path, expected)
        for path, expected in EXPECTED_HASHES.items()
    }
    snapshot_path = PROJECT / REA_SNAPSHOT
    snapshot_hash = require_hash(snapshot_path, REA_SNAPSHOT_SHA256) if snapshot_path.is_file() else None

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    raw_words = {hex(address): hex(read_u32(binary, segments, address)) for address in EXPECTED_WORDS}
    for address, expected_word in EXPECTED_WORDS.items():
        actual = read_u32(binary, segments, address)
        if actual != expected_word:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected_word:#010x}, got {actual:#010x}")

    expected_targets = {
        0x00B778A8: 0x00B783B8,
        0x00B78F04: 0x00CC027C,
        0x00B78F20: 0x00E00530,
        0x00B788D8: 0x00E04E2C,
        0x00B788E0: 0x00F59908,
        0x00B78928: 0x00E004E4,
        0x00B78AA4: 0x00E004E4,
        0x00B78AE4: 0x00CC0DE4,
        0x00B78B28: 0x00CC027C,
        0x00B78B64: 0x00CC027C,
        0x00B78B7C: 0x00DF466C,
        0x00B78968: 0x00CC0DE4,
        0x00B789AC: 0x00CC027C,
        0x00B789E8: 0x00CC027C,
        0x00B78A00: 0x00DF466C,
        0x00B78A08: 0x00B59D18,
        0x00B78A3C: 0x00CC027C,
        0x00B78A4C: 0x00B3F1C8,
        0x00B78A68: 0x00DF466C,
        0x00B78D54: 0x00E004E4,
        0x00B78D94: 0x00CC0DE4,
        0x00B78DDC: 0x00CC027C,
        0x00B78DEC: 0x00B34A8C,
        0x00B78EC4: 0x00B59D18,
        0x00B78E24: 0x00E004E4,
        0x00B78E64: 0x00CC0DE4,
        0x00B78EAC: 0x00CC027C,
        0x00B78EBC: 0x00B346C8,
    }
    for pc, expected in expected_targets.items():
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"call target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")

    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    person_text = PERSON_ISIL.read_text(encoding="utf-8")
    book_text = BOOK_ISIL.read_text(encoding="utf-8")
    int32_text = INT32_ISIL.read_text(encoding="utf-8")
    string_text = STRING_ISIL.read_text(encoding="utf-8")
    dictionary_text = DICTIONARY_ISIL.read_text(encoding="utf-8")
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    book_cs = BOOK_CS.read_text(encoding="utf-8")
    legacy_isil = LEGACY_ISIL.read_text(encoding="utf-8")
    legacy_cs = LEGACY_CS.read_text(encoding="utf-8")
    mydicstring_isil = MYDICSTRING_ISIL.read_text(encoding="utf-8")
    mydicstring_cs = MYDICSTRING_CS.read_text(encoding="utf-8")
    localized_text = json.loads(PRIVATE_TEXT_ASSET.read_text(encoding="utf-8"))

    anchors = [
        "Method: UnityEngine.GameObject gethistoty1(System.String[] text, System.Int32 type = 0)",
        "0x00B77740 MOV X21, X2",
        "0x00B77744 MOV X19, X1",
        "0x00B77748 MOV X20, X0",
        "0x00B77898 MOV X0, X20",
        "0x00B7789C MOV X1, X21",
        "0x00B778A0 MOV X2, X19",
        "0x00B778A4 MOVZ W3, 0x0",
        "0x00B778A8 BL 0xB783B8",
        "0x00B7896C CBZ W0, 0xB78F0C",
        "0x00B78DA4 CBZ W8, 0xB78ED0",
        "0x00B78EDC LDR X8, [X0 + 0xB8]",
        "0x00B78EE0 LDR X0, [X8 + 0x18]",
        "0x00B78F04 BL 0xCC027C",
        "0x00B78F20 BL 0xE00530",
        "0x00B78F24 CBZ W0, 0xB78788",
        "Method: System.Void showtextwithbt(UnityEngine.GameObject clone, System.String[] text, System.Int32 type = 0)",
        "0x00B788D8 BL 0xE04E2C",
        "0x00B788E0 BL 0xF59908",
        "0x00B78968 BL 0xCC0DE4",
        "0x00B78AA4 BL 0xE004E4",
        "0x00B78AE4 BL 0xCC0DE4",
        "0x00B78B28 BL 0xCC027C",
        "0x00B78B44 LDR X24, [X8 + 0x18]",
        "0x00B78B64 BL 0xCC027C",
        "0x00B78B70 LDR X1, [X8 + 0x20]",
        "0x00B78B7C BL 0xDF466C",
        "0x00B789AC BL 0xCC027C",
        "0x00B78A00 BL 0xDF466C",
        "0x00B78A08 BL 0xB59D18",
        "0x00B78A4C BL 0xB3F1C8",
        "0x00B78D94 BL 0xCC0DE4",
        "0x00B78DDC BL 0xCC027C",
        "0x00B78DEC BL 0xB34A8C",
        "0x00B78EC4 BL 0xB59D18",
        "0x00B78E14 ADRP X8,",
        "0x00B78E18 ADD X8, X8,",
        "0x00B78E1C LDR X1, [X8]",
        "0x00B78E28 CBZ W0, 0xB78F0C",
        "0x00B78E44 LDR X0, [X8 + 0x68]",
        "0x00B78E64 BL 0xCC0DE4",
        "0x00B78E74 CBZ W8, 0xB78ED0",
        "0x00B78E88 LDR X0, [X8 + 0x68]",
        "0x00B78EAC BL 0xCC027C",
        "0x00B78EBC BL 0xB346C8",
        "0x00B78EC4 BL 0xB59D18",
        "Method: System.Boolean get_onstar()",
        "Method: System.String get_name()",
        "Method: System.String censor(System.String input)",
        "Method: System.Int32 Parse(System.String s)",
        "Method: System.Boolean op_Equality(System.String a, System.String b)",
        "Method: System.String Concat(System.String str0, System.String str1)",
        "Method: System.String Substring(System.Int32 startIndex)",
        "Method: TValue get_Item(TKey key)",
        "Method: System.Boolean ContainsKey(TKey key)",
        "public string namel; //Field offset: 0x18",
        "public string namef; //Field offset: 0x20",
        "public string get_name() { }",
        "public mydicstring helps; //Field offset: 0xB8",
    ]
    for anchor in anchors:
        haystack = "\n".join([root_text, person_text, book_text, legacy_isil, int32_text, string_text, dictionary_text, root_cs, person_cs, book_cs, legacy_cs])
        require_anchor(haystack, anchor)
    require_anchor(legacy_isil, "Method: System.String get_name()")
    require_anchor(legacy_cs, "public string get_name() { }")
    for address, target in expected_targets.items():
        if f"0x{address:08X} BL 0x{target:X}" not in root_text:
            raise ValueError(f"Cpp2IL ARM64 call anchor changed at {address:#x}")
    require_anchor(mydicstring_isil, "Method: System.String get_Item(System.String i)")
    require_anchor(mydicstring_cs, "public Dictionary<String, String> re; //Field offset: 0x10")
    if localized_text.get("pblank0") != "不詳":
        raise ValueError("hash-pinned resources.assets text no longer maps pblank0 to 不詳")

    literal_bindings = {
        "name": verify_marker(binary, metadata, segments, "name", LITERAL_SITES["name"], "name"),
        "info": verify_marker(binary, metadata, segments, "info", LITERAL_SITES["info"], "info"),
        "star": verify_marker(binary, metadata, segments, "star", LITERAL_SITES["star"], "★"),
        "book": verify_marker(binary, metadata, segments, "book", LITERAL_SITES["book"], "book"),
        "legacy": verify_marker(binary, metadata, segments, "legacy", LITERAL_SITES["legacy"], "legacy"),
        "empty": verify_marker(binary, metadata, segments, "empty", LITERAL_SITES["empty"], ""),
        "pblank0": verify_marker(binary, metadata, segments, "pblank0", LITERAL_SITES["pblank0"], "pblank0"),
    }
    # These CBZ sites dispatch into the matching resolver when the marker comparison is true.
    branch_words = {
        "0xb7892c": read_u32(binary, segments, 0x00B7892C),
        "0xb78aa8": read_u32(binary, segments, 0x00B78AA8),
        "0xb78ae8": read_u32(binary, segments, 0x00B78AE8),
        "0xb78d58": read_u32(binary, segments, 0x00B78D58),
        "0xb78a50": read_u32(binary, segments, 0x00B78A50),
        "0xb78e28": read_u32(binary, segments, 0x00B78E28),
        "0xb78e74": read_u32(binary, segments, 0x00B78E74),
    }
    if (branch_words["0xb7892c"] != 0x34000A40 or branch_words["0xb78aa8"] != 0x340006E0
        or branch_words["0xb78ae8"] != 0x34002120 or branch_words["0xb78d58"] != 0x340004E0
        or branch_words["0xb78a50"] != 0x340025E0 or branch_words["0xb78e28"] != 0x34000720
        or branch_words["0xb78e74"] != 0x340002E8):
        raise ValueError("history token marker or star gate changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "global_metadata_sha256": EXPECTED_METADATA_SHA256,
        },
        "renderer": {
            "method": "root.showtextwithbt(UnityEngine.GameObject, System.String[], System.Int32)",
            "entry_va": hex(SHOWTEXT_ENTRY),
            "body_end_exclusive": hex(SHOWTEXT_END_EXCLUSIVE),
            "body_size": SHOWTEXT_END_EXCLUSIVE - SHOWTEXT_ENTRY,
            "focused_rea_analysis": {
                "provider": "Ghidra 12.1.4",
                "evidence_id": REA_EVIDENCE_ID,
                "raw_slice_path": ".research-cache/rea-focus/unityframework-root-showtextwithbt.bin",
                "raw_slice_sha256": "f0f070d928a061d24038cff152c5a2d14f90cc399a9a03db86576f8b921019d0",
                "snapshot_path": REA_SNAPSHOT,
                "snapshot_sha256": snapshot_hash,
                "observed_body_range": [hex(SHOWTEXT_ENTRY), hex(SHOWTEXT_END_EXCLUSIVE - 1)],
                "note": "Focused decompilation corroborates the complete 7,216-byte body; labels and field identities below are independently pinned through raw ARM64, metadata, and Cpp2IL declarations.",
            },
        },
        "history_view_router": {
            "method": "root.gethistoty1(System.String[], System.Int32)",
            "entry_va": hex(GETHISTORY_ENTRY),
            "body_end_exclusive": hex(GETHISTORY_END_EXCLUSIVE),
            "body_size": GETHISTORY_END_EXCLUSIVE - GETHISTORY_ENTRY,
            "raw_arm64_instruction_words": {
                hex(address): hex(read_u32(binary, segments, address))
                for address in (0x00B77740, 0x00B77744, 0x00B77748, 0x00B777E0,
                                0x00B77898, 0x00B7789C, 0x00B778A0, 0x00B778A4, 0x00B778A8)
            },
            "call_site_va": "0xb778a8",
            "call_target_va": hex(expected_targets[0x00B778A8]),
            "argument_flow": {
                "text_parameter_register": "X1",
                "saved_register": "X19",
                "forwarded_to_showtextwithbt_parameter": "X2",
                "type_parameter_register": "X2",
                "type_selects_history_view_prefab": True,
            },
            "array_handling": "gethistoty1 selects/instantiates the history-view prefab by type, then passes the original String[] reference directly to showtextwithbt with renderer type 0; it does not reorder or concatenate segments.",
            "evidence": "Hash-pinned root.txt method body and matching raw ARM64 argument moves/call target.",
        },
        "shared_token_input": {
            "id_parse": {
                "substring_call_va": "0xb788d8",
                "substring_call_target_va": "0xe04e2c",
                "int32_parse_call_va": "0xb788e0",
                "int32_parse_target_va": "0xf59908",
                "int32_parse_method": "System.Int32.Parse(System.String)",
                "stored_id_source": "The parsed decimal suffix is saved in the renderer's working item and reused as the integer dictionary key in the info, name, book and legacy branches.",
            },
            "dictionary_methods": {
                "contains_key_target_va": "0xcc0de4",
                "indexer_target_va": "0xcc027c",
                "evidence": "Hash-pinned System.Collections.Generic.Dictionary`2 Cpp2IL listing plus matching raw BL targets at all four resolver branches.",
            },
        },
        "token_resolvers": {
            "info": {
                "token_format": "info{personId}",
                "marker": literal_bindings["info"],
                "behavior": [
                    "Recognizes the info marker and looks up the parsed integer ID in the native person table.",
                    "Reads person.namel at +0x18 and person.namef at +0x20, then concatenates them in that order.",
                    "This resolver branch does not call root.censor or person.get_onstar before forwarding the resolved value.",
                    "A missing person ID branches to the shared String.Empty fallback.",
                ],
                "call_sites": {
                    "marker_compare": "0xb78aa4",
                    "contains_key": "0xb78ae4",
                    "missing_key_branch": "0xb78ae8",
                    "indexer": ["0xb78b28", "0xb78b64"],
                    "namel_load": "0xb78b44",
                    "namef_load": "0xb78b70",
                    "concat": "0xb78b7c",
                },
            },
            "name": {
                "token_format": "name{personId}",
                "marker": literal_bindings["name"],
                "behavior": [
                    "Recognizes the name marker and probes the integer-keyed native person table with ContainsKey and get_Item.",
                    "Reads person.namel at +0x18 and person.namef at +0x20, then concatenates them in that order.",
                    "Passes the concatenated name through root.censor(System.String).",
                    "Calls person.get_onstar(); if true, appends the native star literal ★ to the censored name.",
                ],
                "call_sites": {
                    "marker_compare": "0xb78928",
                    "contains_key": "0xb78968",
                    "indexer": ["0xb789ac", "0xb789e8", "0xb78a3c"],
                    "namel_load": "0xb789c8",
                    "namef_load": "0xb789f4",
                    "concat": "0xb78a00",
                    "censor": "0xb78a08",
                    "onstar": "0xb78a4c",
                    "conditional_star_concat": "0xb78a68",
                },
            },
            "book": {
                "token_format": "book{bookId}",
                "marker": literal_bindings["book"],
                "behavior": [
                    "Recognizes the book marker and probes the integer-keyed native book table with ContainsKey and get_Item.",
                    "Calls book.get_name() on the resolved book object.",
                    "Passes the title through root.censor(System.String).",
                ],
                "call_sites": {
                    "marker_compare": "0xb78d54",
                    "contains_key": "0xb78d94",
                    "indexer": "0xb78ddc",
                    "book_get_name": "0xb78dec",
                    "censor": "0xb78ec4",
                },
            },
            "legacy": {
                "token_format": "legacy{legacyId}",
                "marker": literal_bindings["legacy"],
                "behavior": [
                    "Recognizes the legacy marker and probes the integer-keyed legacy dictionary loaded through root.helps at +0xB8, object offset +0x68.",
                    "Calls legacy.get_name() on the resolved record; the getter returns a saved _name or lazily initializes the native name.",
                    "Passes the resolved legacy name through root.censor(System.String).",
                ],
                "call_sites": {
                    "marker_compare": "0xb78e24",
                    "contains_key": "0xb78e64",
                    "indexer": "0xb78eac",
                    "legacy_get_name": "0xb78ebc",
                    "censor": "0xb78ec4",
                },
            },
        },
        "missing_dictionary_key_behavior": {
            "person_info": {
                "contains_key_call_va": "0xb78ae4",
                "missing_key_branch_va": "0xb78ae8",
                "missing_key_target_va": "0xb78f0c",
                "initial_and_common_fallback_value": literal_bindings["empty"],
                "result": "A missing info-person ID leaves the dynamic value as String.Empty; it does not substitute a placeholder.",
            },
            "person_name": {
                "contains_key_call_va": "0xb78968",
                "missing_key_branch_va": "0xb7896c",
                "missing_key_target_va": "0xb78f0c",
                "initial_and_common_fallback_value": literal_bindings["empty"],
                "common_empty_check": {"call_va": "0xb78f20", "target_va": "0xe00530", "empty_result_branch_va": "0xb78f24", "target": "0xb78788"},
                "result": "A missing person ID leaves the dynamic value as String.Empty; the shared renderer follows its empty-value branch, so it does not substitute a person-name placeholder.",
            },
            "book_title": {
                "contains_key_call_va": "0xb78d94",
                "missing_key_branch_va": "0xb78da4",
                "missing_key_target_va": "0xb78ed0",
                "fallback": {
                    "root_field": "root.helps at +0xB8",
                    "dictionary_field": "mydicstring.re at object offset +0x18 (declared field offset +0x10)",
                    "key": literal_bindings["pblank0"],
                    "localized_value": localized_text["pblank0"],
                    "dictionary_get_item_call_va": "0xb78f04",
                    "dictionary_get_item_target_va": hex(expected_targets[0x00B78F04]),
                },
                "result": "A missing book ID falls back to root.helps.re[\"pblank0\"], whose hash-pinned Traditional Chinese resource value is 不詳, then reaches the shared dynamic-value renderer.",
            },
            "legacy_name": {
                "contains_key_call_va": "0xb78e64",
                "missing_key_branch_va": "0xb78e74",
                "missing_key_target_va": "0xb78ed0",
                "fallback": {
                    "root_field": "root.helps at +0xB8",
                    "dictionary_field": "legacy lookup storage at root.helps object offset +0x68",
                    "key": literal_bindings["pblank0"],
                    "localized_value": localized_text["pblank0"],
                    "dictionary_get_item_call_va": "0xb78f04",
                    "dictionary_get_item_target_va": hex(expected_targets[0x00B78F04]),
                },
                "result": "A missing legacy ID falls back to root.helps.re[\"pblank0\"], whose hash-pinned Traditional Chinese resource value is 不詳.",
            },
        },
        "raw_arm64_instruction_words": raw_words,
        "marker_dispatch_words": {key: hex(value) for key, value in branch_words.items()},
        "native_call_targets": {hex(pc): hex(target) for pc, target in expected_targets.items()},
        "source_hashes": source_hashes,
        "limits": [
            "The hash-pinned formatter reports establish event-12 String[] segment order, and gethistoty1 forwards the array unchanged; exact visual wrapping, spacing, and UI layout inside showtextwithbt remain uncharacterized.",
            "Missing person IDs resolve to an empty dynamic value and missing book IDs resolve through pblank0 to 不詳; malformed nonnumeric token suffix behavior and exact visual treatment remain uncharacterized.",
            "The persons_log.sa serialization binding is confirmed; event-call year refresh order and controlled original-app output parity remain unresolved.",
            "The info{ID} resolver returns the concatenated person name fields without the censor/onstar steps used by name{ID}; the prototype preserves that distinction. Clickable-person visual behavior is not reproduced.",
            "The code slice was analyzed as a raw ARM64 image. The saved Ghidra decompilation is corroborating evidence only; semantic labels and literals are hash-pinned independently against the original UnityFramework and global metadata.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: hash-pinned root.gethistoty1 forwards the original String[] to root.showtextwithbt without reordering")
    print("PASS: hash-pinned root.showtextwithbt resolves info/name/book/legacy tokens and native missing-ID fallbacks")
    print(f"PASS: REA Ghidra slice covers {SHOWTEXT_END_EXCLUSIVE - SHOWTEXT_ENTRY:,} bytes; report {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
