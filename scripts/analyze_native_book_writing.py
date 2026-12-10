#!/usr/bin/env python3
"""Verify the native sect-wide book-writing threshold and localized rules."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from decode_native_retarspeed_literals import METADATA, UNITY, parse_isil_method, scan_literal_references
from extract_static_game_data import EXPECTED_METADATA_SHA256, macho_segments


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-book-writing-analysis.json"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
PERSON_DECLARATION = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
INT_MAP_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
GAME_SOURCE = PROJECT / "src/game.mjs"
NATIVE_SAVE_IMPORT = PROJECT / "src/native-save-import.mjs"
NATIVE_ARCHIVE_VIEW = PROJECT / "src/native-archive-view.mjs"
MAIN_SOURCE = PROJECT / "src/main.mjs"

EXPECTED = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "static_data": "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    "localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "person_declaration": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "int_map_isil": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read_pinned(path: Path, expected_hash: str) -> bytes:
    raw = path.read_bytes()
    actual = sha256(raw)
    if actual != expected_hash:
        raise ValueError(f"{path} SHA-256 changed: {actual}")
    return raw


def method_lines(disassembly: str, method_name: str) -> dict[str, str]:
    start = disassembly.find(f"Method: System.Void {method_name}()")
    if start < 0:
        raise ValueError(f"Cpp2IL method {method_name} was not found")
    next_method = disassembly.find("\nMethod: ", start + 1)
    body = disassembly[start:] if next_method < 0 else disassembly[start:next_method]
    return {
        address.lower(): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", body, flags=re.MULTILINE
        )
    }


def require_instruction(instructions: dict[str, str], address: str, expected: str) -> None:
    actual = instructions.get(address.lower())
    if actual != expected:
        raise ValueError(f"Expected {address} {expected!r}, got {actual!r}")


def require_call_order(disassembly: str, signature: str, callees: list[str]) -> list[dict[str, str | int]]:
    header = f"Method: {signature}"
    lines = disassembly.splitlines()
    starts = [index for index, line in enumerate(lines) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one hash-pinned ISIL method {header!r}, found {len(starts)}")
    end = next((index for index in range(starts[0] + 1, len(lines))
                if lines[index].startswith("Method: ")), len(lines))
    body = lines[starts[0]:end]
    try:
        isil_start = body.index("ISIL:") + 1
    except ValueError as error:
        raise ValueError(f"{header} has no ISIL body") from error
    calls = []
    for line in body[isil_start:]:
        match = re.match(r"\s*(\d+)\s+(Call\s+.+)$", line)
        if match:
            calls.append((int(match.group(1)), match.group(2)))
    observed = []
    start = 0
    for callee in callees:
        match = next((index for index in range(start, len(calls))
                      if calls[index][1].startswith(f"Call {callee},")), None)
        if match is None:
            raise ValueError(f"{signature} no longer calls {callee} in the expected order")
        index, instruction = calls[match]
        observed.append({"isil_instruction_index": index, "callee": callee, "instruction": instruction})
        start = match + 1
    return observed


def main() -> None:
    root_raw = read_pinned(ROOT_ISIL, EXPECTED["root_isil"])
    static_raw = read_pinned(STATIC_DATA, EXPECTED["static_data"])
    localization_raw = read_pinned(LOCALIZATION, EXPECTED["localization"])
    person_raw = read_pinned(PERSON_DECLARATION, EXPECTED["person_declaration"])
    person_isil = read_pinned(PERSON_ISIL, EXPECTED["person_isil"]).decode("utf-8")
    int_map_isil = read_pinned(INT_MAP_ISIL, EXPECTED["int_map_isil"]).decode("utf-8")
    binary = read_pinned(UNITY, EXPECTED["unityframework"])
    metadata = read_pinned(METADATA, EXPECTED_METADATA_SHA256)
    person_declaration = person_raw.decode("utf-8")
    for field in ("public List<Int32> books; //Field offset: 0xB8", "public int _level_l; //Field offset: 0xD8",
                  "public int _writenum; //Field offset: 0xF0"):
        if field not in person_declaration:
            raise ValueError(f"Native person field layout changed: {field}")
    root_disassembly = root_raw.decode("utf-8")
    root_lines = method_lines(root_disassembly, "ccrect1")
    writer_picker_lines = method_lines(root_disassembly, "showchoosewriter")
    native_mainloop_order = require_call_order(
        root_disassembly,
        "System.Void mainloop0()",
        ["root.ctoday", "root.showlrect0", "root.addday", "root.dayevent"],
    )
    native_ctoday_order = require_call_order(
        root_disassembly,
        "System.Void ctoday()",
        ["root.ccrect0", "root.ccrect1", "root.checklive", "person.addage", "person.cday", "person.addday"],
    )

    game_source_raw = GAME_SOURCE.read_bytes()
    game_source = game_source_raw.decode("utf-8")
    native_import_source = NATIVE_SAVE_IMPORT.read_text(encoding="utf-8")
    archive_view_source = NATIVE_ARCHIVE_VIEW.read_text(encoding="utf-8")
    main_source = MAIN_SOURCE.read_text(encoding="utf-8")
    progress_contracts = {
        "signed_int32_increment": "writer.nativeBookWriteProgress = (writer.nativeBookWriteProgress + 1) | 0;" in game_source,
        "signed_int32_save_validation": "person.nativeBookWriteProgress < -0x80000000 || person.nativeBookWriteProgress > 0x7fffffff" in game_source,
        "signed_int32_import": "if (!isInt32(progress))" in native_import_source,
        "signed_int32_archive_projection": "nativeInt32(person.nativeBookWriteProgress)" in archive_view_source,
        "threshold_display_has_next_tick": "Math.max(1, 360 - progress)" in main_source,
    }
    if not all(progress_contracts.values()):
        raise ValueError(f"Prototype writing progress must preserve native signed Int32 semantics: {progress_contracts}")
    season_match = re.search(r"export function advanceSeason\(game, rng = [^)]*\) \{", game_source)
    season_start = season_match.start() if season_match else -1
    season_increment = game_source.find("game.seasonCount += 1;", season_start)
    season_end = game_source.find("\n}\n", season_increment)
    if season_start < 0 or season_increment < 0 or season_end < 0:
        raise ValueError("advanceSeason body or xun increment was not found")
    season_body = game_source[season_start:season_end]
    prototype_phases = [
        "const nativeCombat = advanceNativeCombatForXun(game, rng);",
        "const nativeBookWriting = advanceSectBookWriting(game, rng);",
        "const nativeProtectionPopulation = advanceNativeProtectionPopulationForXun(game, xunStartPeople);",
        "for (const person of xunStartPeople) {",
        "refreshNativeYearCacheBeforeAdday(game);",
        "game.seasonCount += 1;",
    ]
    prototype_phase_positions = [season_body.find(phase) for phase in prototype_phases]
    if any(position < 0 for position in prototype_phase_positions) or prototype_phase_positions != sorted(prototype_phase_positions):
        raise ValueError("Prototype xun order must settle ccrect0, complete ccrect1 before people, refresh date, then adday")
    prototype_cday_cache_order = {
        "person_loop": season_body.find("for (const person of xunStartPeople) {"),
        "cday_gate": season_body.find("const cdayEligible = nativeCtodayRoute.status === 'guest'"),
        "success_rate_cache": season_body.find("const levelUpSuccessRate = refreshNativeLevelUpRateCache(game, person);"),
        "death_rate_cache": season_body.find("const levelUpDeathRate = calculateNativeBreakthroughDeathRate(game, person);"),
        "experience_rate_cache": season_body.find("cdayExperienceSpeed = calculateNativeExperienceSpeed(game, person, {"),
        "adday_experience_use": season_body.find("const nativeExpSpeed = cdayExperienceSpeedRefreshed"),
    }
    cday_positions = list(prototype_cday_cache_order.values())
    if any(position < 0 for position in cday_positions) or cday_positions != sorted(cday_positions):
        raise ValueError("Prototype must refresh the mapped cday rate caches before consuming experience in adday")

    for address, instruction in {
        "0x00bd23a0": "LDR W8, [X0 + 0xF0]",
        "0x00bd23a4": "ADD W1, W8, 0x1",
        "0x00bd23ac": "BL 0xB4024C",
        "0x00bd232c": "BL 0xB2B388",
        "0x00bd2330": "ADDS X31, X0, 0x1",
        "0x00bd2334": "B.EQ 0xBD26B4",
        "0x00bd2384": "STR W0, [X31 + 0xC]",
        "0x00bd23f4": "LDR W9, [X8 + 0xF0]",
        "0x00bd2400": "LDR W10, [X8 + 0x270]",
        "0x00bd2404": "CMP W9, W10",
        "0x00bd2408": "B.LT 0xBD26B4",
        "0x00bd26b4": "LDP X29, X30, [X31 + 0x50]",
        "0x00bd26cc": "RET",
        "0x00bd245c": "MOVZ W1, 0x0",
        "0x00bd2464": "BL 0xB4024C",
        "0x00bd2480": "BL 0xBB7C2C",
        "0x00bd24cc": "LDR X0, [X8 + 0xB8]",
        "0x00bd24e0": "STR W20, [X31]",
        "0x00bd24e8": "BL 0xB29F14",
        "0x00bd24f8": "MOVZ W1, 0x3",
        "0x00bd24fc": "BL 0xA549C4",
        "0x00bd2510": "MOVZ W8, 0xC",
        "0x00bd2514": "STR W8, [X21 + 0x20]",
        "0x00bd2538": "STR W0, [X21 + 0x24]",
        "0x00bd2544": "STR W20, [X21 + 0x28]",
        "0x00bd2550": "BL 0xB72B70",
        "0x00bd2598": "MOVZ W1, 0x3",
        "0x00bd259c": "BL 0xA549C4",
        "0x00bd25b4": "MOVZ W9, 0xC",
        "0x00bd25b8": "STR W9, [X1 + 0x24]",
        "0x00bd25c4": "STR W20, [X1 + 0x28]",
        "0x00bd25cc": "MOV X0, X21",
        "0x00bd25d4": "BL 0xB452A4",
        "0x00bd262c": "LDR W21, [X8 + 0x18]",
        "0x00bd2638": "LDR X23, [X8 + 0x268]",
        "0x00bd2674": "LDRSW X8, [X8 + 0xD8]",
        "0x00bd2684": "ADD X8, X23, X8, 0x2, LSL",
        "0x00bd2688": "LDR W8, [X8 + 0x20]",
        "0x00bd268c": "CMP W21, W8",
        "0x00bd2690": "B.LT 0xBD26B4",
        "0x00bd269c": "LDR X1, [X22]",
        "0x00bd26a0": "MOVN X2, 0x0",
        "0x00bd26a8": "BL 0xB3C924",
    }.items():
        require_instruction(root_lines, address, instruction)

    for address, instruction in {
        "0x00bb8ca4": "BL 0xB727B0",
        "0x00bb8ca8": "TBZ X0, 0x0, 0xBB8CFC",
        "0x00bb8cb0": "LDR X8, [X26 + 0xB8]",
        "0x00bb8cb8": "LDR W21, [X8 + 0x18]",
        "0x00bb8cd4": "LDR X8, [X8 + 0x268]",
        "0x00bb8cdc": "LDRSW X9, [X26 + 0xD8]",
        "0x00bb8cec": "ADD X8, X8, X9, 0x2, LSL",
        "0x00bb8cf0": "LDR W8, [X8 + 0x20]",
        "0x00bb8cf4": "CMP W21, W8",
        "0x00bb8cf8": "B.LT 0xBB8B20",
        "0x00bb8d88": "BL 0xCC3B18",
        "0x00bb8d8c": "B 0xBB8B20",
    }.items():
        require_instruction(writer_picker_lines, address, instruction)
    if any(instruction == "BL 0xB727B0" for instruction in root_lines.values()):
        raise ValueError("root.ccrect1 tick path unexpectedly gained a direct root.checklive call")
    person_getter = dict(parse_isil_method(person_isil, "System.Int32 get_writenum()"))
    person_setter = dict(parse_isil_method(person_isil, "System.Void set_writenum(System.Int32 value)"))
    dictionary_getter = dict(parse_isil_method(int_map_isil, "System.Int64 get_Item(System.String i)"))
    for instructions, expected in (
        (person_getter, {0xB40244: "LDR W0, [X0 + 0xF0]", 0xB40248: "RET"}),
        (person_setter, {0xB4024C: "STR W1, [X0 + 0xF0]"}),
        (dictionary_getter, {0xB2B3EC: "CBZ W0, 0xB2B428", 0xB2B428: "MOVZ X0, 0x0", 0xB2B43C: "RET"}),
    ):
        for address, instruction in expected.items():
            if instructions.get(address) != instruction:
                raise ValueError(f"Native writing getter changed at {address:#x}")
    if parse_isil_method(root_disassembly, "System.Void addhistorya(System.Int32[] list)")[0][0] != 0xB72B70:
        raise ValueError("ccrect1 sect event call no longer maps to root.addhistorya")
    personal_history = parse_isil_method(person_isil, "System.Void addhistory(System.Int32[] list)")
    if personal_history[0][0] != 0xB452A4:
        raise ValueError("ccrect1 personal event call no longer maps to person.addhistory")
    history_year_literals = scan_literal_references(binary, metadata, macho_segments(binary), personal_history)
    if [ref["reference_instructions"][0] for ref in history_year_literals if ref["name"] == "year"] != ["0xb4531c", "0xb45378"]:
        raise ValueError("person.addhistory year key mapping changed")

    creatbook_start = root_disassembly.find("Method: System.Int32 creatbook(System.Int32 p0n)")
    if creatbook_start < 0 or "\t0x00BB7C2C SUB" not in root_disassembly[creatbook_start:creatbook_start + 400]:
        raise ValueError("The 0x00BB7C2C call target no longer maps to root.creatbook")

    static_data = json.loads(static_raw)
    book_initializer = next(row for row in static_data["all_initializer_calls"] if row.get("call_va") == "0xb30d64")
    book_limits = book_initializer["static_array_data"]["values_int32"]
    if book_limits != list(range(10)) + [9] or book_initializer["direct_dns_field"].get("name") != "book":
        raise ValueError("dns.book limits changed")
    if book_initializer["direct_dns_field"].get("offset") != "0x268":
        raise ValueError("dns.book field offset changed")
    writer_key_literals = scan_literal_references(binary, metadata, macho_segments(binary),
        parse_isil_method(root_disassembly, "System.Void ccrect1()"))
    if [(ref["name"], ref["reference_instructions"][0]) for ref in writer_key_literals] != [
        ("writer", "0xbd22f4"), ("writer", "0xbd231c"),
    ]:
        raise ValueError("ccrect1 writer key no longer resolves to the expected literal")
    writetime = static_data["static_scalars"]["writetime"]
    if (writetime.get("value") != 360
            or writetime.get("native_field_offset") != "0x270"
            or writetime.get("method") != "dns..cctor"):
        raise ValueError("dns.writetime evidence changed")

    localization = json.loads(localization_raw)
    help_text = localization.get("helpw03", "")
    if "10年" not in help_text or "進度依然會保留" not in help_text:
        raise ValueError("Native writing-duration or writer-progress localization changed")
    if "所有符合功法要求條件的弟子" not in localization.get("helpwrite", ""):
        raise ValueError("Sect-wide book benefit localization changed")

    evidence = {
        "subject": "Native sect-wide technique writing",
        "status": "PASS_HASH_PINNED_STATIC_RECOVERY",
        "sources": [
            {
                "path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
                "sha256": EXPECTED["root_isil"],
                "derived_from_unityframework_sha256": EXPECTED["unityframework"],
                "method": "root.ccrect1",
                "instructions": {address: root_lines[address] for address in (
                    "0x00bd23a0", "0x00bd23a4", "0x00bd23ac", "0x00bd23f4",
                    "0x00bd2400", "0x00bd2404", "0x00bd2408", "0x00bd245c",
                    "0x00bd2464", "0x00bd2480", "0x00bd26b4", "0x00bd26cc",
                )},
                "threshold_comparison": {
                    "progress_load_va": "0x00BD23F4",
                    "threshold_load_va": "0x00BD2400",
                    "compare_va": "0x00BD2404",
                    "compare": "CMP W9, W10",
                    "branch_va": "0x00BD2408",
                    "branch_if_below": "B.LT 0xBD26B4",
                    "branch_target": "function epilogue; RET at 0x00BD26CC",
                    "meaning": "Return without completing when updated progress is below dns.writetime; equality completes.",
                    "completes_when": "updated_progress >= dns.writetime",
                },
                "completion_path": {
                    "reset_progress_va": "0x00BD245C",
                    "setter_call_va": "0x00BD2464",
                    "creatbook_call_va": "0x00BD2480",
                    "creatbook_entry_va": "0x00BB7C2C",
                },
                "selected_writer_eligibility": {
                    "method": "root.showchoosewriter",
                    "gate": "root.checklive",
                    "checklive_call_va": "0x00BB8CA4",
                    "skip_ineligible_va": "0x00BB8CA8",
                    "effect": "The writer picker skips candidates rejected by root.checklive, then retains only candidates whose person.books.Count is strictly below dns.book[person._level_l]. The direct checklive gate rejects -1/missing IDs, flying, pets, dead, leaving, event-bound, and guests, with no job filter.",
                    "instructions": {
                        "0x00BB8CA4": writer_picker_lines["0x00bb8ca4"],
                        "0x00BB8CA8": writer_picker_lines["0x00bb8ca8"],
                    },
                },
                "per_xun_boundary": {
                    "method": "root.ccrect1",
                    "direct_checklive_call_present": False,
                    "behavior": "The recovered tick method resolves the selected writer, increments their writenum, compares it to dns.writetime, resets on completion, and calls root.creatbook. No direct root.checklive call is present in the pinned method body.",
                },
            },
            {
                "path": "research/evidence/recovered-static-game-data.json",
                "sha256": EXPECTED["static_data"],
                "field": "dns.writetime",
                "value": writetime["value"],
                "native_field_offset": writetime["native_field_offset"],
                "detail": "dns..cctor stores 360 in dns.writetime.",
            },
            {
                "path": "research/private/samples/resources.assets-40-af.json",
                "sha256": EXPECTED["localization"],
                "keys": ["write", "choosewriterbt0", "helpwrite", "helpw03"],
                "detail": "Traditional Chinese localization states ten-year writing, sect-wide condition-based benefits, and retained progress after switching writers.",
            },
            {"path": PERSON_DECLARATION.relative_to(PROJECT).as_posix(), "sha256": EXPECTED["person_declaration"],
             "fields": {"person.books": "List<Int32> @ +0xB8", "person._level_l": "Int32 @ +0xD8", "person._writenum": "Int32 @ +0xF0"}},
            {"path": PERSON_ISIL.relative_to(PROJECT).as_posix(), "sha256": EXPECTED["person_isil"]},
            {"path": INT_MAP_ISIL.relative_to(PROJECT).as_posix(), "sha256": EXPECTED["int_map_isil"]},
            {"path": str(UNITY), "sha256": EXPECTED["unityframework"]},
            {"path": str(METADATA), "sha256": EXPECTED_METADATA_SHA256},
        ],
        "native_save_projection": {
            "progress": "person._writenum is signed Int32 at +0xF0; its getter and setter access the same field used by ccrect1. Import, save validation, and archive projection preserve the full signed Int32 domain, including negative and out-of-threshold counters; an omitted primitive defaults to zero and is counted in the report. Non-Int32 present counters are rejected rather than reset. ccrect1 increments with W-width wrap, then completes when the updated signed value is >= dns.writetime (360).",
            "prototype_source_contracts": progress_contracts,
            "selected_writer": "root.ints['writer'] is read through mydicint.get_Item (Int64). Full Int64 -1 pauses; otherwise the low signed Int32 selects the person dictionary key. A missing mydicint key returns zero. Existing resolvable selections are restored directly without reapplying showchoosewriter gates. Unresolved keys stay in nativeSaveMaps and are disclosed in the import report, without selecting another author.",
            "tick_boundary": "For a still-resolvable selected author, ccrect1 increments the counter without a checklive call. New selection continues to use the picker gate. Whole death/leave caller paths and dictionary membership changes are not inferred from this method alone.",
        },
        "completion_event": {
            "event_id": 12,
            "sect_method": "root.addhistorya(Int32[]) @ 0xB72B70",
            "sect_input": [12, "writer person ID", "new book ID"],
            "personal_method": "person.addhistory(Int32[]) @ 0xB452A4",
            "personal_input": [0, 12, "new book ID"],
            "personal_stored_shape": ["root.ints['year'] (ccrect1 reads the cache before the next redate refresh)", 12, "new book ID"],
            "order": ["reset progress", "creatbook", "append ID to person.books", "sect event 12", "personal event 12", "count-limit comparison and optional stop"],
            "personal_time_boundary": "person.addhistory overwrites input element zero from root.ints['year']. In the mainloop0 -> ctoday -> ccrect1 path, event 12 runs before showlrect0 -> redate and before addday, so it reads the year left by the preceding refresh. The verified startup paths refresh the cache before the first processed event: fresh games read year 1 and loaded games read floor(time / 36) + 1. The prototype stores this as nativeYear; the persons_log.sa serialization binding is confirmed, while exact native-time and controlled display parity remain unverified.",
            "native_tick_call_order": {
                "mainloop0": native_mainloop_order,
                "ctoday": native_ctoday_order,
                "prototype_phases": [
                    "advanceNativeCombatForXun (ccrect0 projection)",
                    "advanceSectBookWriting (ccrect1 projection)",
                    "native protection, cday, and person addday processing",
                    "refreshNativeYearCacheBeforeAdday (showlrect0/redate projection)",
                    "increment seasonCount and sync ints.time (root.addday projection)",
                ],
                "prototype_source": {
                    "path": GAME_SOURCE.relative_to(PROJECT).as_posix(),
                    "sha256": sha256(game_source_raw),
                },
                "interpretation": "root.ctoday calls ccrect1 before checklive and per-person cday/adday. The prototype now completes event 12 after ccrect0 settlement and before its per-person pass, then refreshes the year cache before incrementing the xun counter.",
            },
            "history_year_literal_references": [ref for ref in history_year_literals if ref["name"] == "year"],
            "instructions": {address: root_lines[address.lower()] for address in (
                "0x00BD24F8", "0x00BD24FC", "0x00BD2510", "0x00BD2514", "0x00BD2538", "0x00BD2544", "0x00BD2550",
                "0x00BD2598", "0x00BD259C", "0x00BD25B4", "0x00BD25B8", "0x00BD25C4", "0x00BD25CC", "0x00BD25D4")},
        },
        "author_book_limit": {
            "values_by_native_level_l": book_limits,
            "native_field": "dns.book @ +0x268",
            "count_source": "person.books.Count (List<Int32> @ +0xB8, size @ +0x18)",
            "selection": "showchoosewriter retains checklive-eligible candidates only when count < dns.book[_level_l]; equality or excess enters the candidate-removal path.",
            "completion": "ccrect1 appends the root.creatbook return ID to person.books, then compares the UPDATED count with dns.book[_level_l]. Count >= limit writes -1 to root.ints['writer']; below limit leaves the selected writer dispatched.",
            "writer_key_literals": writer_key_literals,
            "picker_instructions": {address: writer_picker_lines[address.lower()] for address in (
                "0x00BB8CB0", "0x00BB8CB8", "0x00BB8CD4", "0x00BB8CDC", "0x00BB8CEC",
                "0x00BB8CF0", "0x00BB8CF4", "0x00BB8CF8", "0x00BB8D88", "0x00BB8D8C")},
            "completion_instructions": {address: root_lines[address.lower()] for address in (
                "0x00BD24CC", "0x00BD24E0", "0x00BD24E8", "0x00BD262C", "0x00BD2638",
                "0x00BD2674", "0x00BD2684", "0x00BD2688", "0x00BD268C", "0x00BD2690",
                "0x00BD269C", "0x00BD26A0", "0x00BD26A8")},
        },
        "derived_facts": [
            "The updated progress value is compared with dns.writetime using a signed less-than branch; the writer completes at progress >= 360.",
            "360 xun equals ten years using the recovered 36-xun year calendar.",
            "The native path resets writer progress before calling root.creatbook.",
        ],
        "prototype": {
            "cday_cache_refresh_order": prototype_cday_cache_order,
            "progress_model": "One still-resolvable selected author gains one signed Int32 progress unit per xun with W-width wrap before the signed >=360 completion comparison; switching and pausing retain each person's progress. Native import preserves _writenum and the writer key; the UI displays the signed value, clamps only the progress bar, and reports at least one xun until the next threshold check.",
            "writer_selection_model": "The prototype applies root.checklive and, when nativeLevelL and nativeBookIds are known, the strict per-level book-count gate. Native import preserves an explicit empty person.books list as a known zero count and leaves an omitted books field unknown; it does not infer historical counts or native levels from prototype realms.",
            "completion_model": "At 360 xun the counter resets, content is generated, the new ID is appended to a known nativeBookIds list, and sect/personal event-12 payloads are recorded before per-person cday/adday processing and before the calendar counter advances. The prototype records the completion xun before its calendar increment; reaching the per-level limit stops dispatch. Exact title/volume rules are covered by native-book-generation-analysis.json; Unity RNG and inferred effect scaling remain disclosed.",
            "implementation_sources": [
                {"path": name, "sha256": sha256((PROJECT / name).read_bytes())}
                for name in ("src/native-save-import.mjs", "src/native-archive-view.mjs", "src/game.mjs", "src/main.mjs",
                             "test/native-save-import.test.mjs", "test/native-archive-view.test.mjs", "test/game.test.mjs", "test/ui.test.mjs")
            ],
        },
        "inferred": [],
        "unknown": [
            "Exact Unity random-call results and controlled original-app generated-book output; title/volume static recovery and existing-save comparison are documented separately.",
            "The startup cache value is derived for the observed startgame1 and preloopgame paths. Event-12 formatter/variant text is pinned separately; exact native-time and controlled original-app display parity remain unverified.",
            "Full death/leave/status-changing caller paths may remove an author reference or change dictionary membership before ccrect1; the recovered method itself advances any still-resolvable selected author without a direct checklive call.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Verified native tick call order, writing progress/key, event-12 payloads, per-level limits and auto-stop; wrote", OUTPUT.relative_to(PROJECT))


if __name__ == "__main__":
    main()
