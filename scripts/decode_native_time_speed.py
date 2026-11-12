#!/usr/bin/env python3
"""Verify 建立門派's selected speed key and fresh-game default from shipped ARM64 bytes."""

from __future__ import annotations

import hashlib
import json
import re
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
    decode_movz_w,
    file_offset_for_va,
    macho_segments,
    sha256,
    u32,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LOOP_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__mainloop_d__332.txt"
SPEED_CALLBACK_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass288_1.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
INITIAL_TIME_ANALYSIS = PROJECT / "research/evidence/native-time-initial-state-analysis.json"
ANALYSIS_OUTPUT = PROJECT / "research/evidence/native-time-loop-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-time-speed-disassembly.txt"

EXPECTED_HASHES = {
    ROOT_DUMP: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    LOOP_DUMP: "bf1a17efb60522b28a3dba104921d8acfc09473641523b04c10bb02188f177e9",
    SPEED_CALLBACK_DUMP: "f140a662bad7cbd8f4d669ed2c427dc7da84453c407f8cac301c90b4858e2d49",
    ROOT_CS: "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    STATIC_DATA: "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    LOCALIZATION: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
GAMESPEED_GLOBAL_VA = 0x01E6C240
PAGE0_GLOBAL_VA = 0x01E6EDD8

STRING_REFERENCE_SITES = {
    "startgame_gamespeed": (0x00B57FF8, 0x00B57FFC, 8, GAMESPEED_GLOBAL_VA, "gamespeed"),
    "mainloop_gamespeed": (0x00C0BD08, 0x00C0BD0C, 9, GAMESPEED_GLOBAL_VA, "gamespeed"),
    "speed_button_gamespeed": (0x00BF3C7C, 0x00BF3C80, 8, GAMESPEED_GLOBAL_VA, "gamespeed"),
    "preloop_page0": (0x00BCCAF4, 0x00BCCAF8, 8, PAGE0_GLOBAL_VA, "page0"),
}

EXPECTED_WORDS = {
    0x00B58000: 0xF9400101,  # load the gamespeed string literal handle
    0x00B58004: 0x52800022,  # MOVZ W2, #1: fresh-game speed index
    0x00B5800C: 0x97FF9246,  # mydicint.set_Item
    0x00C0BD10: 0xF9400121,  # load gamespeed key
    0x00C0BD18: 0xD2800002,  # default argument 0 to get_Item
    0x00C0BD1C: 0x97FC7D9B,  # mydicint.get_Item
    0x00BF3C84: 0xB9801262,  # clicked speed index
    0x00BF3C88: 0xF9400101,  # load gamespeed key
    0x00BF3C8C: 0xD2800003,  # default argument 0 to set_Item
    0x00BF3C74: 0xF9405900,  # load root.sf at field offset 0xB0
    0x00BF3C90: 0x97FD2325,  # mydicint.set_Item
    0x00BCCB00: 0xD2800002,  # preloopgame0 assigns page0 = 0
    0x00BCCB08: 0x97FDBF87,  # mydicint.set_Item(page0, 0)
}


def decode_string_reference(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                            name: str, site: tuple[int, int, int, int, str]) -> dict:
    adrp_pc, add_pc, register, expected_va, expected_literal = site
    va = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    if va != expected_va:
        raise ValueError(f"{name}: expected global {expected_va:#x}, got {va:#x}")
    encoded_usage = struct.unpack_from("<Q", binary, file_offset_for_va(segments, va, 8))[0]
    usage_kind = (encoded_usage & 0xE0000000) >> 29
    if usage_kind != 5:
        raise ValueError(f"{name}: expected IL2CPP string literal usage kind 5, got {usage_kind}")
    literal_index = (encoded_usage & 0x1FFFFFFF) >> 1
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    if literal != expected_literal:
        raise ValueError(f"{name}: expected {expected_literal!r}, got {literal!r}")
    return {
        "name": name,
        "global_va": hex(va),
        "literal": literal,
        "metadata_string_literal_index": literal_index,
        "reference_instruction_addresses": [hex(adrp_pc), hex(add_pc)],
    }


def parse_root_methods(root_dump: str) -> dict[str, list[tuple[int, str, str]]]:
    """Return method instructions as (address, opcode, operand) tuples."""
    methods: dict[str, list[tuple[int, str, str]]] = {}
    current: str | None = None
    for line in root_dump.splitlines():
        if line.startswith("Method: "):
            current = line.removeprefix("Method: ")
            methods.setdefault(current, [])
            continue
        match = re.match(r"\s*0x([0-9A-Fa-f]+)\s+([A-Z.]+)\s+(.*)", line)
        if current is not None and match:
            methods[current].append((int(match.group(1), 16), match.group(2), match.group(3)))
    return methods


def verify_event_year_call_order(root_dump: str) -> dict:
    methods = parse_root_methods(root_dump)

    def require_call(method: str, address: int, target: int) -> None:
        instructions = methods.get(method, [])
        found = [operand for pc, opcode, operand in instructions if pc == address and opcode == "BL"]
        if len(found) != 1 or int(found[0].split()[-1], 16) != target:
            raise ValueError(f"expected {method} call 0x{address:X} -> 0x{target:X}")

    mainloop = "System.Void mainloop0()"
    ctoday = "System.Void ctoday()"
    show_date = "System.Void showlrect0()"
    book_tick = "System.Void ccrect1()"
    require_call(mainloop, 0x00BCD284, 0x00BCD9CC)
    require_call(mainloop, 0x00BCD28C, 0x00B64D08)
    require_call(mainloop, 0x00BCD444, 0x00BD0954)
    require_call(mainloop, 0x00BCD44C, 0x00B93298)
    require_call(ctoday, 0x00BCDCF0, 0x00BD2298)
    require_call(show_date, 0x00B65404, 0x00B65F6C)
    require_call(book_tick, 0x00BD2550, 0x00B72B70)
    require_call(book_tick, 0x00BD25D4, 0x00B452A4)

    redate_calls = [
        {"method": name, "address": hex(pc)}
        for name, instructions in methods.items()
        for pc, opcode, operand in instructions
        if opcode == "BL" and operand.split() and operand.split()[-1] == "0xB65F6C"
    ]
    if redate_calls != [{"method": show_date, "address": "0xb65404"}]:
        raise ValueError(f"unexpected root.redate call sites: {redate_calls}")

    return {
        "call_order": [
            {"method": mainloop, "call_address": "0x00BCD284", "calls": ctoday},
            {"method": ctoday, "call_address": "0x00BCDCF0", "calls": book_tick},
            {"method": book_tick, "call_address": "0x00BD25D4", "calls": "person.addhistory(event 12)"},
            {"method": mainloop, "call_address": "0x00BCD28C", "calls": show_date},
            {"method": show_date, "call_address": "0x00B65404", "calls": "root.redate"},
            {"method": mainloop, "call_address": "0x00BCD444", "calls": "root.addday"},
            {"method": mainloop, "call_address": "0x00BCD44C", "calls": "root.dayevent"},
        ],
        "redate_direct_call_sites": redate_calls,
        "interpretation": "The ccrect1 event-12 history call occurs before mainloop0 refreshes root.ints['year'] through showlrect0 -> redate, and before root.addday advances time. The event therefore reads the year value left by the preceding refresh. Hash-pinned startup analysis derives the first fresh-game cache as 1 and the loaded-game cache as floor(time / 36) + 1; runtime scheduling remains unverified.",
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path.read_bytes())
        if actual != expected:
            raise ValueError(f"{path.relative_to(PROJECT)} SHA-256 changed: expected {expected}, got {actual}")
    root_dump = ROOT_DUMP.read_text(errors="replace")
    event_year_order = verify_event_year_call_order(root_dump)
    speed_callback_methods = parse_root_methods(SPEED_CALLBACK_DUMP.read_text(errors="replace"))
    speed_callback = speed_callback_methods.get("System.Void <showcrect4>b__21()", [])
    root_cs = ROOT_CS.read_text(errors="replace")
    if not any(pc == 0x00BF3C74 and opcode == "LDR" and operand == "X0, [X8 + 0xB0]"
               for pc, opcode, operand in speed_callback):
        raise ValueError("Speed selection callback no longer loads the root field at +0xB0")
    if "public mydicint sf; //Field offset: 0xB0" not in root_cs:
        raise ValueError("root.sf is no longer the mydicint field at +0xB0")
    if sha256(binary) != EXPECTED_UNITY_SHA256 or sha256(metadata) != EXPECTED_METADATA_SHA256:
        raise ValueError("The shipped UnityFramework or global-metadata.dat hash changed")

    raw_words = {}
    for address, expected_word in EXPECTED_WORDS.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        if actual != expected_word:
            raise ValueError(f"ARM64 instruction changed at {address:#x}: expected {expected_word:#010x}, got {actual:#010x}")
        raw_words[address] = actual

    if branch_target(binary, segments, 0x00B5800C) != 0x00B3C924:
        raise ValueError("Fresh-game gamespeed assignment no longer calls mydicint.set_Item")
    if branch_target(binary, segments, 0x00C0BD1C) != 0x00B2B388:
        raise ValueError("The main loop no longer reads the selected integer key")
    if branch_target(binary, segments, 0x00BF3C90) != 0x00B3C924:
        raise ValueError("The speed selection callback no longer writes the selected index")
    if decode_movz_w(binary, segments, 0x00B58004, 2) != 1:
        raise ValueError("Native fresh-game speed default is no longer index 1")

    references = {
        name: decode_string_reference(binary, metadata, segments, name, site)
        for name, site in STRING_REFERENCE_SITES.items()
    }
    initial_time_analysis = json.loads(INITIAL_TIME_ANALYSIS.read_text())
    first_event_cache = initial_time_analysis.get("first_processed_event12_year_cache", {})
    if (first_event_cache.get("status") != "DERIVED_FOR_FRESH_AND_LOAD_INITIALIZATION_PATHS"
            or first_event_cache.get("fresh_game_native_year_cache") != 1):
        raise ValueError("First event year cache derivation is missing; run decode_native_time_initial_state.py")
    event_year_order["first_processed_event12_year_cache"] = {
        "fresh_game_value": first_event_cache["fresh_game_native_year_cache"],
        "loaded_game_formula": first_event_cache["loaded_game_native_year_cache_formula"],
        "evidence": "research/evidence/native-time-initial-state-analysis.json",
    }
    localization = json.loads(LOCALIZATION.read_text())
    static_data = json.loads(STATIC_DATA.read_text())
    waittime = next(field for field in static_data["named_direct_dns_fields"] if field["name"] == "waittime")
    if waittime["typed_values"] != [0.5, 1.0, 2.0, 4.0] or waittime["native_field_offset"] != "0x1d0":
        raise ValueError("dns.waittime no longer matches the expected 4-entry native interval table")
    labels = [localization[f"speed{index}"] for index in range(4)]
    if labels != ["快", "普通", "慢", "很慢"]:
        raise ValueError(f"Native speed labels changed: {labels}")

    analysis = {
        "status": "PASS_STATIC_SPEED_KEY_DEFAULT_AND_INTERVALS; RUNTIME_PHASE_UNVERIFIED",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "architecture": "ARM64"},
        "sources": [
            {"path": "Frameworks/UnityFramework.framework/UnityFramework", "sha256": sha256(binary), "authority": "shipped-artifact"},
            {"path": "Data/Managed/Metadata/global-metadata.dat", "sha256": sha256(metadata), "authority": "shipped-artifact"},
            *[{"path": str(path.relative_to(PROJECT)), "sha256": sha256(path.read_bytes()), "authority": "derived-static-evidence" if path.suffix == ".txt" else "shipped-data-extraction"} for path in EXPECTED_HASHES],
            {"path": str(INITIAL_TIME_ANALYSIS.relative_to(PROJECT)), "sha256": sha256(INITIAL_TIME_ANALYSIS.read_bytes()), "authority": "hash-pinned-startup-path-analysis"},
        ],
        "native_speed_options": [
            {"index": i, "key": f"speed{i}", "label": labels[i], "wait_seconds": waittime["typed_values"][i]}
            for i in range(4)
        ],
        "native_selection": {
            "dictionary_key": "gamespeed",
            "global_va": hex(GAMESPEED_GLOBAL_VA),
            "fresh_game_default_index": 1,
            "fresh_game_default_label": "普通",
            "fresh_game_default_wait_seconds": 1.0,
            "initialization": {"method": "root.startgame", "method_va": "0x00B566D0", "value": 1,
                               "set_item_va": "0x00B5800C", "instruction_addresses": ["0x00B57FF8", "0x00B57FFC", "0x00B58000", "0x00B58004", "0x00B5800C"]},
            "selection_callback": {"method": "<showcrect4>b__21", "method_va": "0x00BF3C2C",
                                   "reads_clicked_index_at_offset": "0x10", "set_item_va": "0x00BF3C90",
                                   "native_map_field": "root.sf", "native_map_field_type": "mydicint",
                                   "native_map_field_offset": "0xB0", "native_map_load_instruction": "0x00BF3C74",
                                   "instruction_addresses": ["0x00BF3C7C", "0x00BF3C80", "0x00BF3C84", "0x00BF3C88", "0x00BF3C90"]},
            "mainloop_consumer": {"method": "<mainloop>d__332.MoveNext", "method_va": "0x00C0BC58",
                                  "reads_gamespeed_then_indexes_dns_waittime": True,
                                  "waittime_native_field_offset": waittime["native_field_offset"],
                                  "instruction_addresses": ["0x00C0BD00", "0x00C0BD04", "0x00C0BD08", "0x00C0BD0C", "0x00C0BD10", "0x00C0BD1C", "0x00C0BD30", "0x00C0BD34"]},
            "page0_distinction": {"global_va": hex(PAGE0_GLOBAL_VA), "literal": "page0",
                                  "meaning": "separate page selection key; preloopgame0 sets this to zero",
                                  "not_the_speed_key": True},
        },
        "mainloop": {
            "tick_is_single_step": True,
            "clears_pending_flag_before_calendar_update": True,
            "cycle_order": ["check_flag_and_run_mainloop0", "read gamespeed", "index dns.waittime", "yield WaitForSeconds", "repeat"],
            "input_callback_toggles_pending_flag": True,
            "interpretation": "The UI queues one xun update by toggling onloop. At the next main-loop check, one update runs and clears the flag; repeated calendar advancement requires another user toggle.",
        "mainloop0_body_order": event_year_order,
            "unresolved": ["The exact phase offset between a user toggle and the next periodic check", "Controlled original-app input/output comparison"],
        },
        "string_usage_references": list(references.values()),
        "raw_arm64_instruction_words": [
            {"address": hex(address), "word": hex(word)} for address, word in raw_words.items()
        ],
        "decoder": {"method": "Verify source hashes, raw ARM64 words and branch targets; resolve IL2CPP string handles from global-metadata.dat; cross-check localized labels and the recovered dns.waittime table."},
        "prototype": {
            "game_speed_index_field": "gameSpeedIndex",
            "default_index": 1,
            "default_index_status": "verified_from_root.startgame_initialization",
            "behavior": "The UI toggles a pending one-xun request. The prototype starts a one-shot browser timeout using the selected native interval, advances once, and clears the request. This approximates the original loop's polling phase; a new speed applies to the next request.",
            "save_version": 23,
        },
        "limitations": [
            "The implementation models Unity's polling delay with browser timers; real scheduling jitter, background-tab throttling, and the original initial phase are not runtime-verified.",
            "The first event-12 year cache is derived for the verified startgame1 and preloopgame startup handlers; exact scene entry selection and controlled runtime output are unverified.",
            "Other game systems invoked by mainloop0 still contain estimated or unresolved formulas and side effects.",
            "No controlled original-app input/output comparison was performed.",
        ],
    }
    ANALYSIS_OUTPUT.write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + "\n")

    excerpt = """Native game-speed selection and default
=========================================

The decoder pins the shipped ARM64 framework, metadata, Cpp2IL method dumps,
static table extraction, and Traditional Chinese localization by SHA-256. It
checks raw instruction words and branch destinations, then decodes the string
literal handle from global-metadata.dat. Cpp2IL's annotated ADRP pages are not
used to resolve globals.

Speed key and default
---------------------
  root.startgame @ 0x00B566D0 writes 1 to the integer-dictionary key `gamespeed`
  at 0x00B5800C. This is index 1, localized as 普通, and selects 1.0 seconds.
  The speed-button callback <showcrect4>b__21 @ 0x00BF3C2C loads root.sf at
  object offset +0xB0 (mydicint), then writes the clicked index under that key.
  Native-save import restores this selector from sf.gamespeed, with a valid
  ints.gamespeed fallback for older records. The mainloop iterator @ 0x00C0BC58 reads `gamespeed`,
  indexes dns.waittime at field offset 0x1D0, and yields for that interval.

  The literal `page0` at global 0x01E6EDD8 is a distinct key. preloopgame0 sets
  page0 to zero; it is not the speed selector. The speed key is `gamespeed` at
  global 0x01E6C240.

Native speed table
------------------
  index 0: 快     0.5 seconds
  index 1: 普通   1.0 seconds (fresh-game default)
  index 2: 慢     2.0 seconds
  index 3: 很慢   4.0 seconds

Event-12 year cache ordering
----------------------------
  The hash-pinned root.txt call graph shows mainloop0 -> ctoday -> ccrect1,
  where person.addhistory records book-completion event 12. mainloop0 then calls
  showlrect0 -> root.redate (which refreshes root.ints['year']), followed by
  root.addday. Event 12 therefore reads the year left by the preceding refresh.
  The hash-pinned startup paths refresh year before the first processed xun:
  fresh games use year 1, and loaded games use floor(time / 36) + 1. No other
  direct root.redate call site appears in the pinned root method inventory.

Runtime scheduling phase and controlled original-app input/output comparison
remain unverified. The local prototype approximates the polling loop with a
one-shot browser timer.

Reproduce with: python3 scripts/decode_native_time_speed.py
"""
    DISASSEMBLY_OUTPUT.write_text(excerpt)


if __name__ == "__main__":
    main()
