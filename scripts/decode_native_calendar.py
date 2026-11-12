#!/usr/bin/env python3
"""Recover 建立门派's displayed year/month/xun mapping from shipped ARM64 bytes."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    adrp_target,
    add_target,
    file_offset_for_va,
    macho_segments,
    sha256,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
ANALYSIS_OUTPUT = PROJECT / "research/evidence/native-calendar-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-calendar-disassembly.txt"
INITIAL_TIME_EVIDENCE = PROJECT / "research/evidence/native-time-initial-state-analysis.json"
TIME_LOOP_EVIDENCE = PROJECT / "research/evidence/native-time-loop-analysis.json"

EXPECTED_ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_LOCALIZATION_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"

# Each reference site is checked against raw ADRP/ADD words in UnityFramework,
# then its IL2CPP string-literal usage handle is decoded from global-metadata.dat.
STRING_REFERENCE_SITES = {
    "time_addday": (0x00BD0A04, 0x00BD0A08, 0, 0x01E70D58, "time"),
    "time_redate": (0x00B65FB8, 0x00B65FBC, 0, 0x01E70D58, "time"),
    "year_redate": (0x00B65FAC, 0x00B65FB0, 0, 0x01E71D98, "year"),
    "date0": (0x00B65FD0, 0x00B65FD4, 0, 0x01E6A448, "date0"),
    "date1": (0x00B65FDC, 0x00B65FE0, 0, 0x01E6A450, "date1"),
    "date2": (0x00B65FF4, 0x00B65FF8, 0, 0x01E6A458, "date2"),
    "date3": (0x00B65FE8, 0x00B65FEC, 0, 0x01E6A460, "date3"),
    "date4": (0x00B65FC4, 0x00B65FC8, 0, 0x01E6A468, "date4"),
    "date5": (0x00B65FA0, 0x00B65FA4, 0, 0x01E6A470, "date5"),
}

EXPECTED_WORDS = {
    0x00BD0A70: 0x90009515,  # ADRP X21, time usage handle page
    0x00BD0A74: 0x913562B5,  # ADD X21, X21, #0xD58
    0x00BD0A84: 0x97FD6A41,  # mydicint.get_Item
    0x00BD0A8C: 0x91000402,  # ADD X2, X0, #1
    0x00BD0A98: 0x97FDAFA3,  # mydicint.set_Item
    0x00B66090: 0x5291C729,  # MOV W9, #0x8E39
    0x00B66094: 0x72A71C69,  # MOVK W9, #0x38E3, LSL #16
    0x00B66098: 0x9B297E89,  # SMULL X9, W20, W9
    0x00B6609C: 0xD37FFD2A,  # LSR X10, X9, #63
    0x00B660A0: 0x9363FD29,  # ASR X9, X9, #35
    0x00B660A4: 0x0B0A0138,  # ADD W24, W9, W10
    0x00B660AC: 0x11000715,  # ADD W21, W24, #1; update year key
    0x00B66114: 0x1B085315,  # MADD W21, W24, W8, W20; time remainder mod 36
    0x00B66118: 0x528AAAC8,  # MOV W8, #0x5556
    0x00B6611C: 0x72AAAAA8,  # MOVK W8, #0x5555, LSL #16
    0x00B66120: 0x9B287EA8,  # SMULL X8, W21, W8
    0x00B66124: 0xD37FFD09,  # LSR X9, X8, #63
    0x00B66128: 0xD360FD08,  # LSR X8, X8, #32
    0x00B6612C: 0x0B090118,  # ADD W24, W8, W9
    0x00B66130: 0x11000708,  # ADD W8, W24, #1; displayed month
    0x00B66188: 0x4B180B08,  # SUB W8, W24, W24, LSL #2
    0x00B6618C: 0x0B150109,  # ADD W9, W8, W21; xun index 0..2
    0x00B66198: 0x7100053F,  # CMP W9, #1; selects middle xun branch
    0x00B6619C: 0x54000160,  # B.EQ date4 branch
    0x00B661A0: 0x35000269,  # CBNZ date5 branch; zero falls through to date3
}

RAW_INSTRUCTION_ROLES = {
    0x00BD0A70: "root.addday loads the native time string-key handle",
    0x00BD0A74: "root.addday completes the raw ADRP/ADD reference to time",
    0x00BD0A84: "root.addday reads the old time value from root's integer dictionary",
    0x00BD0A8C: "root.addday computes old time plus one",
    0x00BD0A98: "root.addday writes the incremented time value",
    0x00B66090: "redate begins signed reciprocal division by 36",
    0x00B66094: "redate completes the 2^35/36 reciprocal multiplier",
    0x00B66098: "redate multiplies time by the reciprocal",
    0x00B6609C: "redate applies signed-division correction",
    0x00B660A0: "redate shifts the product to obtain time div 36",
    0x00B660A4: "redate completes the year quotient",
    0x00B660AC: "redate adds one for the displayed year number",
    0x00B66114: "redate computes time minus 36 times the year quotient",
    0x00B66118: "redate begins reciprocal division by 3",
    0x00B6611C: "redate completes the 2^32/3 reciprocal multiplier",
    0x00B66120: "redate multiplies the year remainder by the reciprocal",
    0x00B66124: "redate applies signed-division correction",
    0x00B66128: "redate shifts the product to obtain month quotient",
    0x00B6612C: "redate completes the month quotient",
    0x00B66130: "redate adds one for the displayed month number",
    0x00B66188: "redate computes negative three times the month quotient",
    0x00B6618C: "redate derives the xun index in the three-xun month",
    0x00B66198: "redate tests the middle-xun label branch",
    0x00B6619C: "redate routes xun index 1 to date4",
    0x00B661A0: "redate routes nonzero, non-one xun index to date5",
}


def metadata_literal(metadata: bytes, literal_index: int) -> tuple[str, int, int]:
    table_offset, table_size = struct.unpack_from("<II", metadata, 8)
    data_offset, data_size = struct.unpack_from("<II", metadata, 16)
    if literal_index < 0 or (literal_index + 1) * 8 > table_size:
        raise ValueError(f"String-literal index outside metadata table: {literal_index}")
    byte_length, data_index = struct.unpack_from("<II", metadata, table_offset + literal_index * 8)
    if data_index + byte_length > data_size:
        raise ValueError(f"String literal {literal_index} extends beyond metadata data")
    value = metadata[data_offset + data_index:data_offset + data_index + byte_length].decode("utf-8")
    return value, byte_length, data_index


def decode_global_string(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                         name: str, site: tuple[int, int, int, int, str]) -> dict:
    adrp_pc, add_pc, register, expected_va, expected_literal = site
    va = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    if va != expected_va:
        raise ValueError(f"{name}: raw ARM64 target changed: expected {expected_va:#x}, got {va:#x}")
    file_offset = file_offset_for_va(segments, va, 8)
    encoded_usage = struct.unpack_from("<Q", binary, file_offset)[0]
    usage_kind = (encoded_usage & 0xE0000000) >> 29
    if usage_kind != 5:
        raise ValueError(f"{name}: expected string-literal usage kind 5, got {usage_kind}")
    literal_index = (encoded_usage & 0x1FFFFFFF) >> 1
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    if literal != expected_literal:
        raise ValueError(f"{name}: expected literal {expected_literal!r}, got {literal!r}")
    return {
        "name": name,
        "global_va": hex(va),
        "file_offset": hex(file_offset),
        "encoded_usage": hex(encoded_usage),
        "usage_kind": usage_kind,
        "metadata_string_literal_index": literal_index,
        "metadata_data_index": data_index,
        "byte_length": byte_length,
        "literal": literal,
        "reference_instruction_addresses": [hex(adrp_pc), hex(add_pc)],
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_dump = ROOT_DUMP.read_bytes()
    localization_bytes = LOCALIZATION.read_bytes()
    expected_hashes = {
        "unity_framework": (sha256(binary), EXPECTED_UNITY_SHA256),
        "global_metadata": (sha256(metadata), EXPECTED_METADATA_SHA256),
        "cpp2il_root_dump": (sha256(root_dump), EXPECTED_ROOT_DUMP_SHA256),
        "traditional_chinese_localization": (sha256(localization_bytes), EXPECTED_LOCALIZATION_SHA256),
    }
    for name, (actual, expected) in expected_hashes.items():
        if actual != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {actual}")

    segments = macho_segments(binary)
    raw_words = {}
    for address, expected_word in EXPECTED_WORDS.items():
        file_offset = file_offset_for_va(segments, address, 4)
        word = struct.unpack_from("<I", binary, file_offset)[0]
        if word != expected_word:
            raise ValueError(f"ARM64 instruction changed at {address:#x}: expected {expected_word:#010x}, got {word:#010x}")
        raw_words[address] = word

    references = {
        name: decode_global_string(binary, metadata, segments, name, site)
        for name, site in STRING_REFERENCE_SITES.items()
    }
    localization = json.loads(localization_bytes)
    localized_labels = {f"date{index}": localization[f"date{index}"] for index in range(6)}
    expected_labels = {
        "date0": "第", "date1": "年", "date2": "月",
        "date3": "上旬", "date4": "中旬", "date5": "下旬",
    }
    if localized_labels != expected_labels:
        raise ValueError(f"Localized date labels changed: {localized_labels}")

    initial_time_bytes = INITIAL_TIME_EVIDENCE.read_bytes()
    initial_time = json.loads(initial_time_bytes)
    first_event_year_cache = initial_time.get("first_processed_event12_year_cache", {})
    if (initial_time.get("time_key", {}).get("initial_value") != 0
            or initial_time.get("startup_paths", {}).get("startgame9", {}).get("calls_varinit_inside_startgame") is not True
            or initial_time.get("startup_paths", {}).get("newgame", {}).get("startgame_calls_varinit") is not True
            or first_event_year_cache.get("status") != "DERIVED_FOR_FRESH_AND_LOAD_INITIALIZATION_PATHS"
            or first_event_year_cache.get("fresh_game_native_year_cache") != 1):
        raise ValueError("Fresh-game time/year cache derivation changed; review native-time-initial-state-analysis.json")

    time_loop_bytes = TIME_LOOP_EVIDENCE.read_bytes()
    time_loop = json.loads(time_loop_bytes)
    call_order = time_loop.get("mainloop", {}).get("mainloop0_body_order", {}).get("call_order", [])
    required_order = [
        ("System.Void ccrect1()", "person.addhistory(event 12)"),
        ("System.Void mainloop0()", "System.Void showlrect0()"),
        ("System.Void showlrect0()", "root.redate"),
        ("System.Void mainloop0()", "root.addday"),
    ]
    order_pairs = [(entry.get("method"), entry.get("calls")) for entry in call_order]
    cursor = 0
    for pair in order_pairs:
        if cursor < len(required_order) and pair == required_order[cursor]:
            cursor += 1
    if cursor != len(required_order):
        raise ValueError(f"event-12/redate/addday main-loop order changed: {order_pairs}")

    derived_timing_sources = [
        {
            "path": str(INITIAL_TIME_EVIDENCE.relative_to(PROJECT)),
            "sha256": sha256(initial_time_bytes),
            "authority": "hash-pinned-startup-path-analysis",
        },
        {
            "path": str(TIME_LOOP_EVIDENCE.relative_to(PROJECT)),
            "sha256": sha256(time_loop_bytes),
            "authority": "hash-pinned-main-loop-call-order-analysis",
        },
    ]

    analysis = {
        "status": "STATIC_CALENDAR_AND_FIRST_EVENT_YEAR_CACHE_CONFIRMED_RUNTIME_ENTRY_UNVERIFIED",
        "target": {
            "path": "/Applications/建立门派.app/Wrapper/ProductName.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
        },
        "sources": [
            {"path": "Frameworks/UnityFramework.framework/UnityFramework", "sha256": expected_hashes["unity_framework"][0], "authority": "shipped-artifact"},
            {"path": "Data/Managed/Metadata/global-metadata.dat", "sha256": expected_hashes["global_metadata"][0], "authority": "shipped-artifact"},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt", "sha256": expected_hashes["cpp2il_root_dump"][0], "authority": "derived-static-dump"},
            {"path": "research/private/samples/resources.assets-40-af.json", "sha256": expected_hashes["traditional_chinese_localization"][0], "authority": "shipped-localization-extraction"},
            *derived_timing_sources,
        ],
        "native_date_mapping": {
            "state_dictionary_field_offset": "0xA8",
            "counter": {"key": "time", "global_va": references["time_addday"]["global_va"], "advance": "root.addday increments the integer value by exactly one per call", "method_va": "0x00BD0954", "increment_sequence": ["get_Item(time)", "old_value + 1", "set_Item(time, new_value)"], "evidence_instruction_addresses": ["0x00BD0A70", "0x00BD0A74", "0x00BD0A84", "0x00BD0A8C", "0x00BD0A98"]},
            "display_formatter": {"method": "root.redate", "method_va": "0x00B65F6C", "reads_counter_key": "time", "writes_derived_year_key": "year", "fresh_game_time_value": 0},
            "year": {"native_key": "year", "formula": "floor(time / 36) + 1", "xuns_per_year": 36, "evidence_instruction_addresses": ["0x00B66090", "0x00B66094", "0x00B66098", "0x00B660A0", "0x00B660A4", "0x00B660AC"]},
            "month": {"formula": "floor((time mod 36) / 3) + 1", "xuns_per_month": 3, "months_per_year": 12, "evidence_instruction_addresses": ["0x00B66114", "0x00B66118", "0x00B6611C", "0x00B66120", "0x00B66128", "0x00B6612C", "0x00B66130"]},
            "xun": {"formula": "(time mod 36) mod 3", "index_base": 0, "localized_label_by_index": {"0": "上旬", "1": "中旬", "2": "下旬"}, "localization_key_by_index": {"0": "date3", "1": "date4", "2": "date5"}, "evidence_instruction_addresses": ["0x00B66188", "0x00B6618C", "0x00B66198", "0x00B6619C", "0x00B661A0", "0x00B661BC", "0x00B661E0", "0x00B66204"]},
            "localized_date_labels": localized_labels,
            "season_grouping": {"status": "not-established-by-redate", "note": "root.redate renders year, month, and xun only. The prototype's four-season grouping is a separate gameplay model and remains an inference."},
            "initial_time": {"status": "derived-for-startgame9-and-newgame-paths-through-startgame", "value": 0, "display_if_zero": "第 1 年 1 月上旬", "ui_entrypoint": "unresolved"},
            "first_processed_event12_year_cache": {
                "status": first_event_year_cache["status"],
                "fresh_game_value": first_event_year_cache["fresh_game_native_year_cache"],
                "loaded_game_formula": first_event_year_cache["loaded_game_native_year_cache_formula"],
                "refresh_paths": first_event_year_cache["refresh_path"],
                "evidence": "research/evidence/native-time-initial-state-analysis.json",
            },
            "event12_year_cache_order": {
                "status": "confirmed-static-call-order-and-startup-refresh",
                "order": ["ccrect1 -> person.addhistory(event 12)", "showlrect0 -> root.redate updates ints[year]", "root.addday increments ints[time]"],
                "event_reads": "the year cache left by the preceding redate call",
                "first_fresh_game_event_cache_value": 1,
                "first_loaded_game_event_cache_formula": "floor(loaded_time / 36) + 1",
                "evidence": "research/evidence/native-time-loop-analysis.json",
            },
        },
        "string_usage_references": list(references.values()),
        "raw_arm64_instruction_words": [
            {"address": hex(address), "word": hex(word), "role": RAW_INSTRUCTION_ROLES[address]}
            for address, word in raw_words.items()
        ],
        "decoder": {
            "method": "Resolve ADRP/ADD global addresses from raw UnityFramework ARM64 bytes; decode IL2CPP string-literal usage handles from global-metadata.dat.",
            "disassembly_caveat": "Cpp2IL's rendered ADRP page annotations are not used for global-address resolution; raw instruction words are independently checked against the shipped Mach-O.",
        },
        "controlled_runtime_comparison": "NOT_AVAILABLE",
        "limitations": [
            "The scene callback selecting root.startgame9 versus root.newgame and automatic load selection remain unresolved; the derived cache applies to the verified startgame1 and preloopgame handlers.",
            "The native polling phase is approximated by the browser one-shot timer, as documented in native-time-loop-analysis.json.",
            "The four-season gameplay grouping is not proved by the displayed date formatter.",
            "No controlled original-app input/output comparison was performed.",
        ],
    }
    ANALYSIS_OUTPUT.write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + "\n")

    excerpt = """Native calendar date mapping\n============================\n\nTarget\n------\n  /Applications/建立门派.app/Wrapper/ProductName.app\n  bundle com.hydrozoa.bac, version 1.368, build 4, ARM64\n\nThe analysis script verifies the shipped UnityFramework and metadata hashes,\nchecks the listed raw ARM64 words, resolves ADRP/ADD targets from those bytes,\nand decodes their IL2CPP string-literal usage handles. Cpp2IL's rendered ADRP\npage annotations are not used to resolve globals.\n\nCounter update\n--------------\n  root.addday @ 0x00BD0954 reads root's integer dictionary at field 0xA8, gets\n  key `time`, computes old_value + 1, and writes it back. The one-xun main-loop\ncall path is documented in native-time-loop-analysis.json.\n\nDisplayed date conversion\n-------------------------\n  root.redate @ 0x00B65F6C reads `time` and derives the display components:\n\n    year       = floor(time / 36) + 1\n    year_rem   = time mod 36\n    month      = floor(year_rem / 3) + 1\n    xun_index  = year_rem mod 3\n\n  Raw ARM64 reciprocal-multiply sequences implement the divisions by 36 and 3.\n  `xun_index` 0, 1, 2 selects date3, date4, date5, localized respectively as\n  上旬, 中旬, 下旬. date0/date1/date2 are 第/年/月. The formatter also writes the\n  derived year into the `year` dictionary key.\n\nScope and remaining uncertainty\n-------------------------------\n  This verifies 12 numeric months per 36-xun year and three xun per month. The\n  fresh-game path through root.startgame derives time=0. The verified\n  startgame1 and loadgame/preloopgame handlers refresh year through\n  showlrect0 -> redate before mainloop0 processes the first xun. Event 12 then\n  runs before the current loop's redate and addday, so its first fresh-game\n  year is 1; loaded games use floor(loaded_time / 36) + 1. Scene callback\n  selection, the formatter's four-season gameplay grouping, native runtime\n  scheduling and controlled app comparison remain separately unverified.\nReproduce with: python3 scripts/decode_native_calendar.py\n"""
    DISASSEMBLY_OUTPUT.write_text(excerpt)


if __name__ == "__main__":
    main()
