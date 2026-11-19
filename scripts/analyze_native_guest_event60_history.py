#!/usr/bin/env python3
"""Pin the native sect-history formatter for guest event 60."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)
from analyze_native_person_history_formatter import (
    decode_string_literal_handle,
    read_word,
)


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
EVENT60_EXPIRY = PROJECT / "research/evidence/native-guest-event60-expiry-analysis.json"
TIME_LOOP_ANALYSIS = PROJECT / "research/evidence/native-time-loop-analysis.json"
SECT_HISTORY_LIFECYCLE = PROJECT / "research/evidence/native-sect-history-lifecycle-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-guest-event60-history-analysis.json"

EXPECTED_SHA256 = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    EVENT60_EXPIRY: "091acd1c09f4d95a0bb77f773202f0a7a3d905fa234aac10ebf47eb08acc0251",
    TIME_LOOP_ANALYSIS: "6892b9aa77d3f2ae0465c2e1415ff1ab7c93cc5b6d7fb6d4fd0940b7b64b1925",
    SECT_HISTORY_LIFECYCLE: "6cc68397bb2edf6c3440f2eeefa044a47dc2b19fd3e07cf9ddd1dbb7b48a5895",
}

JUMP = {
    "table_adrp_pc": 0x00AD1D04,
    "table_add_pc": 0x00AD1D08,
    "branch_origin": 0x00AD1D1C,
    "expected_table_va": 0x001A99F40,
    "event60_entry": 60,
    "expected_event60_halfword": 0x1888,
    "expected_event60_target": 0x00AD7F3C,
    "event63_entry": 63,
    "expected_event63_target": 0x00AD8B84,
    "entry_count": 67,
}

KEY_SITES = {
    "event0": {
        "adrp": 0x00AD7F84, "add": 0x00AD7F88, "load": 0x00AD7F8C,
        "call": 0x00AD7FA0, "slot": 0x001E6AF30, "literal_index": 9620,
        "role": "localized-resource-key", "load_dst": 1, "call_target": 0x00CC027C,
        "text": "第",
    },
    "event1": {
        "adrp": 0x00AD7FE4, "add": 0x00AD7FE8, "load": 0x00AD7FEC,
        "call": 0x00AD7FF8, "slot": 0x001E6AF40, "literal_index": 9622,
        "role": "localized-resource-key", "load_dst": 1, "call_target": 0x00CC027C,
        "text": "年 ",
    },
    "fami": {
        "adrp": 0x00AD8034, "add": 0x00AD8038, "load": 0x00AD803C,
        "call": 0x00AD8044, "slot": 0x001E6BD40, "literal_index": 10070,
        "role": "dynamic-resource-prefix", "load_dst": 0, "call_target": 0x00DF466C,
        "text": "出身 ",
    },
    "de": {
        "adrp": 0x00AD8080, "add": 0x00AD8084, "load": 0x00AD8088,
        "call": 0x00AD8094, "slot": 0x001E6A4F0, "literal_index": 9292,
        "role": "localized-resource-key", "load_dst": 1, "call_target": 0x00CC027C,
        "text": "的",
    },
    "info": {
        "adrp": 0x00AD80E8, "add": 0x00AD80EC, "load": 0x00AD80F0,
        "call": 0x00AD80F8, "slot": 0x001E6CF80, "literal_index": 10654,
        "role": "dynamic-person-token-prefix", "load_dst": 0, "call_target": 0x00DF466C,
    },
    "eventt600": {
        "adrp": 0x00AD811C, "add": 0x00AD8120, "load": 0x00AD8124,
        "call": 0x00AD8130, "slot": 0x001E6B778, "literal_index": 9885,
        "role": "localized-resource-key", "load_dst": 1, "call_target": 0x00CC027C,
        "text": "無法突破心魔，墮為魔修，正氣盟發布了他的懸賞令",
    },
}

OUTPUT_LIST_STORES = {
    "inner": {
        0: 0x00AD7FB4,
        1: 0x00AD7FD0,
        2: 0x00AD8008,
        3: 0x00AD806C,
        4: 0x00AD80A4,
    },
    "outer": {
        0: 0x00AD80C4,
        1: 0x00AD8108,
        2: 0x00AD8140,
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def conditional_branch_target(word: int, pc: int) -> int:
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return pc + (immediate << 2)


def verify_literal(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]], key: str,
                   site: dict[str, object]) -> dict[str, object]:
    adrp_pc = int(site["adrp"])
    add_pc = int(site["add"])
    load_pc = int(site["load"])
    call_pc = int(site["call"])
    slot = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
    require(slot == site["slot"], f"{key} StringLiteral slot changed: {slot:#x}")
    load_word = read_word(binary, segments, load_pc)
    require(load_word == 0xF9400100 + int(site["load_dst"]),
            f"{key} LDR X{site['load_dst']},[X8] instruction changed")
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
    literal_index, literal = decode_string_literal_handle(metadata, handle)
    require(literal_index == site["literal_index"] and literal == key,
            f"{key} literal handle changed: {literal_index} {literal!r}")
    target = branch_target(binary, segments, call_pc)
    require(target == site["call_target"], f"{key} lookup call target changed: {target:#x}")
    binding = {
        "key": key,
        "role": site["role"],
        "string_literal_slot_va": hex(slot),
        "string_literal_handle": hex(handle),
        "metadata_literal_index": literal_index,
        "raw_instruction_words": {
            hex(pc): hex(read_word(binary, segments, pc))
            for pc in (adrp_pc, add_pc, load_pc, call_pc)
        },
    }
    if "text" in site:
        binding["localized_text"] = site["text"]
    return binding


def verify_store(binary: bytes, segments: list[tuple[int, int, int, str]], index: int, call_pc: int) -> dict[str, object]:
    index_pc = call_pc - 4
    index_word = read_word(binary, segments, index_pc)
    require((index_word & 0x7F80001F) in (0x52800001, 0xD2800001)
            and ((index_word >> 5) & 0xFFFF) == index,
            f"history.re event 60 output index changed at {index_pc:#x}")
    target = branch_target(binary, segments, call_pc)
    require(target == 0x009465BC, f"history.re event 60 List<T>.set_Item target changed: {target:#x}")
    return {"index": index, "call_site_va": hex(call_pc), "call_target_va": hex(target),
            "raw_index_word": hex(index_word)}


def verify_allocation(binary: bytes, segments: list[tuple[int, int, int, str]], immediate_pc: int,
                      call_pc: int, size: int) -> dict[str, object]:
    word = read_word(binary, segments, immediate_pc)
    require((word & 0x7F80001F) == 0x52800001 and ((word >> 5) & 0xFFFF) == size,
            f"history.re event 60 output collection size changed at {immediate_pc:#x}")
    target = branch_target(binary, segments, call_pc)
    require(target == 0x00A549C4, f"history.re event 60 collection allocator changed: {target:#x}")
    return {"length": size, "call_site_va": hex(call_pc), "call_target_va": hex(target),
            "raw_length_word": hex(word)}


def verify_event60_year_cache_timing() -> dict[str, object]:
    time_loop = json.loads(TIME_LOOP_ANALYSIS.read_text(encoding="utf-8"))
    lifecycle = json.loads(SECT_HISTORY_LIFECYCLE.read_text(encoding="utf-8"))
    root_listing = ROOT_ISIL.read_text(encoding="utf-8")
    event60_expiry = json.loads(EVENT60_EXPIRY.read_text(encoding="utf-8"))

    root_source = next(
        (source for source in time_loop["sources"]
         if source.get("path") == str(ROOT_ISIL.relative_to(PROJECT))),
        None,
    )
    require(root_source is not None and root_source.get("sha256") == EXPECTED_SHA256[ROOT_ISIL],
            "time-loop analysis no longer names the pinned root ISIL source")
    time_order = time_loop["mainloop"]["mainloop0_body_order"]["call_order"]
    call = lambda method, target: next((index for index, row in enumerate(time_order)
                                        if row.get("method") == method and row.get("calls") == target), None)
    ctoday = call("System.Void mainloop0()", "System.Void ctoday()")
    redraw = call("System.Void mainloop0()", "System.Void showlrect0()")
    redate = call("System.Void showlrect0()", "root.redate")
    require(ctoday is not None and redraw is not None and redate is not None
            and ctoday < redraw < redate,
            "mainloop no longer runs ctoday/person callbacks before the redate cache refresh")

    ctoday_header = "Method: System.Void ctoday()"
    ctoday_start = root_listing.find(ctoday_header)
    require(ctoday_start >= 0, "root.ctoday method is missing from the pinned root ISIL source")
    ctoday_end = root_listing.find("\nMethod: ", ctoday_start + len(ctoday_header))
    ctoday_body = root_listing[ctoday_start:ctoday_end if ctoday_end >= 0 else None]
    require("Call person.addday, X0" in ctoday_body,
            "root.ctoday no longer calls person.addday before returning to mainloop0")
    require("person.addday" in event60_expiry.get("subject", "")
            and "event 60 expiry" in event60_expiry.get("subject", "")
            and "root.addhistorya(System.Int32[] list)"
            in event60_expiry.get("verified_helper_entries", {}),
            "event-60 expiry no longer links person.addday to root.addhistorya")

    related_year = lifecycle["sect_history"]["related_death_event_year"]
    require(related_year.get("formatter_call") == "root.addhistorya synchronously calls history.re(list)"
            and related_year.get("formatter_year_source") == "root.ints['year'].ToString() at history.re call time",
            "sect-history lifecycle no longer confirms synchronous year-cache formatting")
    require(lifecycle.get("source_hashes", {}).get("root_isil") == EXPECTED_SHA256[ROOT_ISIL],
            "sect-history lifecycle root ISIL source hash changed")

    call_order = time_loop["mainloop"]["mainloop0_body_order"]["call_order"]
    return {
        "status": "PASS_HASH_PINNED_EVENT60_PRE_REDATE_YEAR_CACHE_ORDER",
        "writer": "person.addday event 60 expiry -> root.addhistorya",
        "history_formatter": "root.addhistorya synchronously calls history.re(list)",
        "formatter_year_source": "root.ints['year'] at history.re call time",
        "ctoday_person_callback": "root.ctoday calls person.addday before returning to mainloop0",
        "mainloop_order": [
            {key: row[key] for key in ("method", "call_address", "calls")}
            for row in call_order if row.get("calls") in (
                "System.Void ctoday()", "System.Void showlrect0()", "root.redate", "root.addday",
            )
        ],
        "conclusion": "Event 60 history formats synchronously during ctoday, before this mainloop cycle's showlrect0 -> root.redate refresh; the preceding root.ints['year'] is authoritative. The prototype captures that cache before refreshing it after person callbacks.",
        "runtime_boundary": "The static call order and formatter read are pinned; controlled original-app annual-boundary output remains unobserved.",
        "time_loop_analysis_sha256": EXPECTED_SHA256[TIME_LOOP_ANALYSIS],
        "sect_history_lifecycle_analysis_sha256": EXPECTED_SHA256[SECT_HISTORY_LIFECYCLE],
        "root_isil_sha256": EXPECTED_SHA256[ROOT_ISIL],
    }


def main() -> None:
    for path, expected in EXPECTED_SHA256.items():
        require(sha256(path) == expected, f"source hash changed: {path}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    resources = json.loads(RESOURCES.read_text())
    year_cache_timing = verify_event60_year_cache_timing()

    # history.re bounds list[0] to 0..66 before using this halfword jump table.
    require(read_word(binary, segments, 0x00AD1CFC) == 0x7101091F,
            "history.re event dispatch upper-bound comparison changed")
    default_branch_word = read_word(binary, segments, 0x00AD1D00)
    require(conditional_branch_target(default_branch_word, 0x00AD1D00) == 0x00AD93E0,
            "history.re event dispatch default branch changed")
    table_va = add_target(binary, JUMP["table_add_pc"], 9,
                          adrp_target(binary, JUMP["table_adrp_pc"], 9))
    require(table_va == JUMP["expected_table_va"], f"history.re dispatch table moved: {table_va:#x}")
    table_offset = file_offset_for_va(segments, table_va, JUMP["entry_count"] * 2)
    table = struct.unpack_from(f"<{JUMP['entry_count']}H", binary, table_offset)
    event60_halfword = table[JUMP["event60_entry"]]
    event60_target = JUMP["branch_origin"] + (event60_halfword << 2)
    require(event60_halfword == JUMP["expected_event60_halfword"],
            f"event-60 jump-table entry changed: {event60_halfword:#x}")
    require(event60_target == JUMP["expected_event60_target"],
            f"event-60 formatter branch changed: {event60_target:#x}")
    event63_target = JUMP["branch_origin"] + (table[JUMP["event63_entry"]] << 2)
    require(event63_target == JUMP["expected_event63_target"],
            f"adjacent event-63 formatter cross-check changed: {event63_target:#x}")
    require(read_word(binary, segments, event60_target) == 0xB0009AF3,
            "event-60 formatter branch entry instruction changed")

    literal_bindings = []
    for key, spec in KEY_SITES.items():
        if "text" in spec:
            require(resources.get(key) == spec["text"], f"localized resource changed or missing: {key}")
        literal_bindings.append(verify_literal(binary, metadata, segments, key, spec))
    family_code_7 = resources.get("fami7")
    require(family_code_7 == "魔域", "fami7 localized text changed or missing")

    outer = verify_allocation(binary, segments, 0x00AD7F48, 0x00AD7F4C, 3)
    inner = verify_allocation(binary, segments, 0x00AD7F58, 0x00AD7F5C, 5)
    inner_stores = [verify_store(binary, segments, i, pc) for i, pc in OUTPUT_LIST_STORES["inner"].items()]
    outer_stores = [verify_store(binary, segments, i, pc) for i, pc in OUTPUT_LIST_STORES["outer"].items()]
    concat_target = branch_target(binary, segments, 0x00AD80B0)
    require(concat_target == 0x00E00EB4, "event-60 five-piece segment concatenation call changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_NATIVE_SECT_EVENT60_HISTORY_FORMATTER",
        "subject": "history.re sect-history event 60 formatter",
        "target": {
            "application": "/Applications/建立门派.app",
            "unityframework_sha256": EXPECTED_SHA256[UNITY],
            "metadata_sha256": EXPECTED_SHA256[METADATA],
        },
        "writer": {
            "method": "person.adday scheduled guest event 60 expiry",
            "report": "research/evidence/native-guest-event60-expiry-analysis.json",
            "report_sha256": EXPECTED_SHA256[EVENT60_EXPIRY],
            "sect_payload": [60, "person._fami before transition", "person.id"],
            "source_isil": str(ROOT_ISIL.relative_to(PROJECT)),
        },
        "dispatch": {
            "method": "history.re(System.Int32[] list)",
            "jump_table_va": hex(table_va),
            "jump_table_entry_count": JUMP["entry_count"],
            "input_index": 0,
            "event60_entry": event60_halfword,
            "branch_origin_va": hex(JUMP["branch_origin"]),
            "event60_branch_target_va": hex(event60_target),
            "event63_crosscheck_target_va": hex(event63_target),
            "maximum_event_id": 66,
        },
        "formatter": {
            "payload": "[60, fami-before-change, personId]",
            "outer_segment_count": outer["length"],
            "segments": [
                "event0 + root.ints['year'] + event1 + fami + fami{list[1]} + de",
                "info{list[2]} (source person name)",
                "eventt600",
            ],
            "expanded_segments": [
                "第{native root year}年 出身 {fami{list[1]}} 的",
                "info{list[2]}",
                resources["eventt600"],
            ],
            "inner_segment_count": inner["length"],
            "inner_segment_order": ["event0", "year", "event1", "fami + fami{list[1]}", "de"],
            "inner_string_concat_call_site_va": "0xad80b0",
            "inner_string_concat_call_target_va": hex(concat_target),
            "outer_stores": outer_stores,
            "inner_stores": inner_stores,
            "localized_resource_bindings": literal_bindings,
            "family_7_resource": {"key": "fami7", "text": family_code_7},
        },
        "prototype_transition": {
            "implementation": "src/native-history-display.mjs nativeSectGuestEvent60Display",
            "chronicle_route": "src/main.mjs event-60 sect chronicle panel",
            "focused_regressions": "test/game.test.mjs event-60 annual boundary; test/native-history-display.test.mjs event-60 formatter; test/ui.test.mjs event-60 chronicle",
            "year_cache_timing": year_cache_timing,
            "limitations": [
                "The static pre-redate year-cache order is pinned; controlled original-app annual-boundary output and live scheduling remain unobserved.",
                "The source person's info token omits the censored-name/on-star formatting used by name{ID}; missing IDs retain the native empty-token behavior.",
                "The exact Unity view layout, click behavior after opening this chronicle, and controlled original-app rendering remain unverified.",
            ],
        },
        "source_hashes": {str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): sha256(path)
                           for path in [UNITY, METADATA, RESOURCES, HISTORY_ISIL, ROOT_ISIL, EVENT60_EXPIRY,
                                        TIME_LOOP_ANALYSIS, SECT_HISTORY_LIFECYCLE]},
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"PASS: history.re event 60 formatter pinned to {event60_target:#x}; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
