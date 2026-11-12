#!/usr/bin/env python3
"""Hash-pin event 67's native sect-history dispatch, slots, and text keys."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import struct
from pathlib import Path

from analyze_native_person_history_formatter import decode_string_literal_handle, read_word
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)


PROJECT = Path(__file__).resolve().parents[1]
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
HISTORY_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/history.cs"
GAME = PROJECT / "src/game.mjs"
MAIN = PROJECT / "src/main.mjs"
DISPLAY = PROJECT / "src/native-history-display.mjs"
RESOURCE_CANDIDATES = PROJECT / "src/native-history-resource-candidates.mjs"
GAME_TEST = PROJECT / "test/native-event67-expiry.test.mjs"
DISPLAY_TEST = PROJECT / "test/native-history-display.test.mjs"
OUTPUT = PROJECT / "research/evidence/native-event67-sect-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    HISTORY_CS: "a05981ce1e1a8762235f6144ad9186b7d7af2bcdd606f89f74f586e338882721",
}

EVENT_ID = 67
TABLE_BASE = 0x001A99FC6
BRANCH_BASE = 0x00AD9404
FORMATTER_TARGET = 0x00AD9404

EXPECTED_WORDS = {
    0x00AD93E0: 0x51010D09,  # list[0] - 67
    0x00AD93E4: 0x7101113F,  # high-table range check
    0x00AD93F0: 0x913F194A,  # address of event 67..135 dispatch table
    0x00AD93F4: 0x1000008B,  # ADR X11, branch base 0xAD9404
    0x00AD93F8: 0x7869794C,  # load the selected table halfword
    0x00AD93FC: 0x8B0C096B,  # add the scaled table offset
    0x00AD9400: 0xD61F0160,  # indirect branch
    0x00AD9410: 0x52800061,  # new String[3]
    0x00AD9414: 0x97FDED6C,  # array allocation helper
    0x00AD94A4: 0xD2800003,  # concatenate event0, year, event1
    0x00AD94A8: 0x940C9DA6,  # String.Concat(string, string, string)
    0x00AD94B8: 0xD2800001,  # output slot 0
    0x00AD94BC: 0x97F9B440,  # store output slot 0
    0x00AD94FC: 0x52800021,  # read payload list[1] / output slot 1
    0x00AD9500: 0x97F9B42F,  # store output slot 1
    0x00AD9534: 0x52800041,  # output slot 2
    0x00AD9538: 0x97F9B421,  # store output slot 2
}

RESOURCE_SITES = {
    "event0": {
        "adrp": 0x00AD943C, "add": 0x00AD9440, "load": 0x00AD9444,
        "register": 8, "load_register": 1, "slot": 0x001E6AF30,
        "handle": 0xA0004B29, "literal_index": 9620,
        "words": (0xB0009C88, 0x913CC108, 0xF9400101),
        "role": "shared-calendar-year-prefix",
    },
    "event1": {
        "adrp": 0x00AD9480, "add": 0x00AD9484, "load": 0x00AD9488,
        "register": 8, "load_register": 1, "slot": 0x001E6AF40,
        "handle": 0xA0004B2D, "literal_index": 9622,
        "words": (0xB0009C88, 0x913D0108, 0xF9400101),
        "role": "shared-calendar-year-unit",
    },
    "name": {
        "adrp": 0x00AD94E0, "add": 0x00AD94E4, "load": 0x00AD94E8,
        "register": 8, "load_register": 0, "slot": 0x001E6E478,
        "handle": 0xA000587B, "literal_index": 11325,
        "words": (0xB0009CA8, 0x9111E108, 0xF9400100),
        "role": "native-name-token-prefix",
    },
    "eventt670": {
        "adrp": 0x00AD9514, "add": 0x00AD9518, "load": 0x00AD951C,
        "register": 8, "load_register": 1, "slot": 0x001E6B7E0,
        "handle": 0xA0004D55, "literal_index": 9898,
        "words": (0xD0009C88, 0x911F8108, 0xF9400101),
        "role": "event-67-history-text",
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_hashes() -> dict[str, str]:
    observed = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {path}: expected {expected}, got {actual}")
        observed[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)] = actual
    return observed


def adr_target(binary: bytes, pc: int, expected_register: int) -> int:
    word = read_word(binary, macho_segments(binary), pc)
    if word & 0x9F000000 != 0x10000000 or word & 31 != expected_register:
        raise ValueError(f"{pc:#x} is not ADR X{expected_register}: {word:#010x}")
    immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
    return pc + sign_extend(immediate, 21)


def require_anchors(source: str, anchors: tuple[str, ...], label: str) -> None:
    missing = [anchor for anchor in anchors if anchor not in source]
    if missing:
        raise ValueError(f"{label} anchors changed or missing: {missing}")


def main() -> None:
    source_hashes = require_hashes()
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    history_isil = HISTORY_ISIL.read_text(encoding="utf-8")
    history_cs = HISTORY_CS.read_text(encoding="utf-8")
    game_source = GAME.read_text(encoding="utf-8")
    main_source = MAIN.read_text(encoding="utf-8")
    display_source = DISPLAY.read_text(encoding="utf-8")
    candidate_source = RESOURCE_CANDIDATES.read_text(encoding="utf-8")
    game_test = GAME_TEST.read_text(encoding="utf-8")
    display_test = DISPLAY_TEST.read_text(encoding="utf-8")
    segments = macho_segments(binary)

    raw_words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"event-67 instruction changed at {address:#x}: "
                f"expected {expected:#010x}, got {actual:#010x}"
            )
        raw_words[hex(address)] = hex(actual)

    table_base = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    branch_base = adr_target(binary, 0x00AD93F4, 11)
    entry = table_base + (EVENT_ID - 67) * 2
    halfword = struct.unpack_from("<H", binary, file_offset_for_va(segments, entry, 2))[0]
    branch_target_va = branch_base + (halfword << 2)
    if (table_base, branch_base, entry, halfword, branch_target_va) != (
        TABLE_BASE, BRANCH_BASE, TABLE_BASE, 0, FORMATTER_TARGET,
    ):
        raise ValueError(
            "event-67 high-table dispatch changed: "
            f"table={table_base:#x}, branch={branch_base:#x}, entry={entry:#x}, "
            f"halfword={halfword:#x}, target={branch_target_va:#x}"
        )

    if "public static String[] re(Int32[] list)" not in history_cs:
        raise ValueError("Cpp2IL history.re declaration changed")
    method_split = history_isil.split("Method: System.String[] re(System.Int32[] list)", 1)
    if len(method_split) != 2:
        raise ValueError("Cpp2IL history.re method anchor is missing")
    history_method = method_split[1].split("\nMethod: ", 1)[0]
    require_anchors(history_method, (
        "0x00AD93E0 SUB W9, W8, 0x43",
        "0x00AD93F8 LDRH W12, [X10, X9, LSL #1]",
        "0x00AD9400 BR X11",
        "0x00AD9410 MOVZ W1, 0x3",
        "0x00AD94B8 MOVZ X1, 0x0",
        "0x00AD94FC MOVZ W1, 0x1",
        "0x00AD9534 MOVZ W1, 0x2",
    ), "Cpp2IL event-67 formatter")

    resource_bindings = {}
    for key, site in RESOURCE_SITES.items():
        actual_words = tuple(read_word(binary, segments, site[part]) for part in ("adrp", "add", "load"))
        if actual_words != site["words"]:
            raise ValueError(f"event-67 resource lookup changed for {key}: {actual_words!r}")
        slot = add_target(
            binary, site["add"], site["register"],
            adrp_target(binary, site["adrp"], site["register"]),
        )
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, site["slot"], 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if (slot, handle, literal_index, literal) != (
            site["slot"], site["handle"], site["literal_index"], key,
        ):
            raise ValueError(f"event-67 StringLiteral binding changed for {key}")
        localized_text = resources.get(key)
        if not isinstance(localized_text, str):
            raise ValueError(f"event-67 localized resource {key} is absent")
        resource_bindings[key] = {
            "role": site["role"],
            "localized_text": localized_text,
            "string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "lookup_instruction_vas": [hex(site[part]) for part in ("adrp", "add", "load")],
            "lookup_instruction_words": [hex(word) for word in actual_words],
        }
    expected_missing_text = "在外遊歷時不知所蹤，宗門內魂燈未滅，想來至少尚在人間"
    if resources.get("eventt670") != expected_missing_text:
        raise ValueError("eventt670 localized text changed")

    output_stores = []
    for index, mov_pc, call_pc, mov_word, call_word in (
        (0, 0x00AD94B8, 0x00AD94BC, 0xD2800001, 0x97F9B440),
        (1, 0x00AD94FC, 0x00AD9500, 0x52800021, 0x97F9B42F),
        (2, 0x00AD9534, 0x00AD9538, 0x52800041, 0x97F9B421),
    ):
        if read_word(binary, segments, mov_pc) != mov_word or read_word(binary, segments, call_pc) != call_word:
            raise ValueError(f"event-67 output slot {index} store changed")
        if branch_target(binary, segments, call_pc) != 0x009465BC:
            raise ValueError(f"event-67 output slot {index} no longer uses the String[] indexed store")
        output_stores.append({"index": index, "index_instruction_va": hex(mov_pc), "store_call_va": hex(call_pc)})

    require_anchors(game_source, (
        "appendNativeRelationshipEventHistory(game, 67, [67, candidate.id], candidate.id);",
    ), "prototype event-67 writer")
    require_anchors(display_source, (
        "export function nativeSectEvent67MissingPersonDisplay(record, { people = [] } = {})",
        "const segments = [date.text, nativePersonName(missingPerson), missingText];",
    ), "prototype event-67 formatter")
    require_anchors(main_source, (
        "case 67:\n      display = nativeSectEvent67MissingPersonDisplay(record, { people });",
    ), "prototype event-67 chronicle route")
    require_anchors(candidate_source, (
        '"67": freezeRows([',
        '"key": "eventt670"',
        expected_missing_text,
    ), "prototype event-67 resource candidate")
    require_anchors(game_test, (
        "assert.deepEqual(sectEvent67?.payload, [67, candidate.id]);",
    ), "prototype event-67 writer acceptance")
    require_anchors(display_test, (
        "reconstructs event 67 missing-person history in the native three-slot order",
        "rejects malformed event 67 history payloads and unresolved calendar dates",
    ), "prototype event-67 display acceptance")

    source_hashes.update({
        str(path.relative_to(PROJECT)): sha256(path)
        for path in (GAME, MAIN, DISPLAY, RESOURCE_CANDIDATES, GAME_TEST, DISPLAY_TEST)
    })
    output = {
        "schema_version": 1,
        "checked_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": "PASS_HASH_PINNED_EVENT67_SECT_HISTORY_FORMATTER_AND_PROTOTYPE_MAPPING",
        "target": {
            "application": "/Applications/建立門派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": EXPECTED_HASHES[UNITY],
            "global_metadata_sha256": EXPECTED_HASHES[METADATA],
        },
        "source_hashes": source_hashes,
        "dispatch": {
            "method": "history.re(System.Int32[] list)",
            "event_id": EVENT_ID,
            "event_index_expression": "list[0] - 67",
            "table_base_va": hex(table_base),
            "table_entry_va": hex(entry),
            "table_index": 0,
            "table_halfword": hex(halfword),
            "branch_base_va": hex(branch_base),
            "branch_target_va": hex(branch_target_va),
        },
        "formatter": {
            "branch_va": hex(FORMATTER_TARGET),
            "output_array_length": 3,
            "input_payload": [67, "missingPersonId"],
            "ordered_output_segments": [
                ["event0", "root.ints['year'].ToString()", "event1"],
                ["name", "list[1]"],
                ["eventt670"],
            ],
            "output_stores": output_stores,
            "native_name_index": 1,
            "localized_text": expected_missing_text,
            "resource_bindings": resource_bindings,
        },
        "prototype": {
            "sect_payload": [67, "candidateId"],
            "display_function": "nativeSectEvent67MissingPersonDisplay",
            "chronicle_case": 67,
            "rendered_segments": [
                "event0 + captured year + event1",
                "name{candidateId}",
                "eventt670",
            ],
            "current_test_files": [
                str(GAME_TEST.relative_to(PROJECT)),
                str(DISPLAY_TEST.relative_to(PROJECT)),
            ],
        },
        "raw_arm64_instruction_words": raw_words,
        "basis": (
            "The secondary history.re dispatch halfword, ARM64 array allocation and indexed stores, "
            "resource lookup slots, IL2CPP StringLiteral handles, localized resource text, and the "
            "prototype payload/display route are checked independently."
        ),
        "limitations": [
            "This pins the formatter and prototype wiring, not event-67 expiry eligibility, leavec0 relationship effects, or Unity RNG parity.",
            "Controlled original-app event-67 callback, chronicle layout, and line wrapping remain unobserved.",
            "Native history persistence and current-year refresh timing outside the formatter are not established here.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        "PASS: event-67 history.re dispatch resolves to 0xAD9404; "
        "three ordered slots, four resource bindings, and prototype payload/display wiring are pinned"
    )


if __name__ == "__main__":
    main()
