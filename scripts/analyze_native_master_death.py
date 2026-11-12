#!/usr/bin/env python3
"""Pin the native sect-master death, revival-prompt, and replacement branches."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_calendar import decode_global_string, metadata_literal  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
    u32,
)

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ASSEMBLY_ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
GENERIC_LIST_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
ROOT_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-37-af.json"
OUTPUT = PROJECT / "research/evidence/native-sect-master-death-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-sect-master-death-disassembly.txt"
PROTOTYPE_UI = PROJECT / "src/main.mjs"
PROTOTYPE_GAME = PROJECT / "src/game.mjs"
PROTOTYPE_GAME_TESTS = PROJECT / "test/game.test.mjs"
PROTOTYPE_UI_TESTS = PROJECT / "test/ui.test.mjs"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root_layout": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "person_layout": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "localization": "262068affe6550f5fa885142e581f7be0fa8667bb905f298927dc7dbd5383934",
}
EXPECTED_ASSEMBLY_ISIL_INVENTORY = {
    "file_count": 161,
    "sha256": "357e52cebc01bbacfecc893f65d38e68b7566a13335f76e10fc11378bff7a589",
}
EXPECTED_GENERIC_LIST_ISIL_SHA256 = "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d"
EXPECTED_ADD_EVENT_CALLERS = {
    "0x00B1586C": "System.Void addday()",
    "0x00B16B9C": "System.Void addday()",
    "0x00B1B398": "System.Void addday()",
    "0x00B1E1A0": "System.Void addday()",
    "0x00B20FCC": "System.Void addday()",
    "0x00B21698": "System.Void addday()",
    "0x00B21A34": "System.Void addday()",
    "0x00B22528": "System.Void addday()",
    "0x00B4763C": "System.Void leaveevent()",
}
EXPECTED_ADD_EVENT_KEYS = {
    "0x00B1586C": "event51",
    "0x00B16B9C": "event164",
    "0x00B1B398": "event34",
    "0x00B1E1A0": "event113",
    "0x00B20FCC": "event34",
    "0x00B21698": "event78",
    "0x00B21A34": "event81",
    "0x00B22528": "event145",
    "0x00B4763C": "event71",
}

STRING_SITES = {
    "dayevent_job1dead_event_key": (0x00B93530, 0x00B93534, 9, 0x01E6D6F0, "job1dead"),
    "ctoday_job1_integer_key": (0x00BCFD9C, 0x00BCFDA0, 22, 0x01E6D6C0, "job1"),
    "ctoday_job1dead_event_key": (0x00BCFFB0, 0x00BCFFB4, 8, 0x01E6D6F0, "job1dead"),
    "job1_integer_key": (0x00B9D928, 0x00B9D92C, 9, 0x01E6D6C0, "job1"),
    "ondayevent_flag_key": (0x00B9D974, 0x00B9D978, 8, 0x01E6EA90, "ondayevent"),
    "neimen_integer_key": (0x00B9D9BC, 0x00B9D9C0, 8, 0x01E6E548, "neimen"),
    "revival_prompt_key_prefix": (0x00B9DAD8, 0x00B9DADC, 21, 0x01E6D6F0, "job1dead"),
    "replacement_callback": (0x00B9DB30, 0x00B9DB34, 8, 0x01E6FC20, "showchoosejob1"),
    "gameover_prompt_key_prefix": (0x00B9DB60, 0x00B9DB64, 8, 0x01E6C230, "gameover"),
    "newgame_callback": (0x00B9DBC0, 0x00B9DBC4, 8, 0x01E6E628, "newgame"),
    "callback0_job1_integer_key": (0x00B9E1D8, 0x00B9E1DC, 0, 0x01E6D6C0, "job1"),
    "callback1_job1_integer_key": (0x00B9E25C, 0x00B9E260, 8, 0x01E6D6C0, "job1"),
}

EXPECTED_INSTRUCTIONS = {
    "root.dayevent()": {
        "0x00B93500": "LDR W8, [X0 + 0x18]",
        "0x00B93504": "CBZ W8, 0xB93560",
        "0x00B93514": "ADD X2, X31, 0x58",
        "0x00B93518": "MOVZ W1, 0x0",
        "0x00B9351C": "BL 0xD0192C",
        "0x00B93530": "ADRP X9, 0x12DA000",
        "0x00B93534": "ADD X9, X9, 0x6F0",
        "0x00B93540": "LDR X0, [X8 + 0x20]",
        "0x00B9354C": "BL 0xE004E4",
        "0x00B93550": "CBZ W0, 0xB935B0",
        "0x00B93558": "BL 0xB9D844",
        "0x00B93D50": "LDR X0, [X19 + 0xD0]",
        "0x00B93D58": "LDR X2, [X24]",
        "0x00B93D5C": "MOVZ W1, 0x0",
        "0x00B93D60": "BL 0xD04938",
        "0x00B93D80": "RET",
    },
    "root.job1dead()": {
        "0x00B9D908": "STR W31, [X31]",
        "0x00B9D928": "ADRP X9, 0x12D0000",
        "0x00B9D92C": "ADD X9, X9, 0x6C0",
        "0x00B9D994": "LDRB W8, [X20 + 0x68]",
        "0x00B9D99C": "B.EQ 0xB9D9B4",
        "0x00B9D9A0": "LDRB W8, [X20 + 0x136]",
        "0x00B9D9A4": "TBNZ X8, 0x0, 0xB9D9B4",
        "0x00B9D9A8": "LDRB W8, [X20 + 0x158]",
        "0x00B9D9B0": "B.NE 0xB9DA64",
        "0x00B9D9BC": "ADRP X8, 0x12D1000",
        "0x00B9D9C0": "ADD X8, X8, 0x548",
        "0x00B9D9D0": "CMP X0, 0x0",
        "0x00B9D9D4": "B.LE 0xB9D9F4",
        "0x00B9D9DC": "BL 0xB9DBF8",
        "0x00B9DA64": "LDR W22, [X20 + 0x6C]",
        "0x00B9DA70": "BL 0xB40AAC",
        "0x00B9DA74": "CMP W22, W0",
        "0x00B9DA78": "B.LT 0xB9DA84",
        "0x00B9DAD8": "ADRP X21, 0x12D0000",
        "0x00B9DADC": "ADD X21, X21, 0x6F0",
        "0x00B9DB30": "ADRP X8, 0x12D2000",
        "0x00B9DB34": "ADD X8, X8, 0xC20",
        "0x00B9DB60": "ADRP X8, 0x12CF000",
        "0x00B9DB64": "ADD X8, X8, 0x230",
        "0x00B9DBDC": "BL 0xB92B70",
    },
    "root.ctoday()": {
        "0x00BCFD9C": "ADRP X22, 0x129E000",
        "0x00BCFDA0": "ADD X22, X22, 0x6C0",
        "0x00BCFDD4": "BL 0xB2B388",
        "0x00BCFDEC": "MOV X0, X20",
        "0x00BCFDF0": "BL 0xCC027C",
        "0x00BCFEC0": "LDRB W8, [X8 + 0x60]",
        "0x00BCFEC4": "TBZ X8, 0x0, 0xBCFF88",
        "0x00BCFF20": "LDRB W8, [X8 + 0x158]",
        "0x00BCFF24": "TBNZ X8, 0x0, 0xBCFF88",
        "0x00BCFF80": "LDRB W8, [X8 + 0x136]",
        "0x00BCFF84": "TBZ X8, 0x0, 0xBCFFE4",
        "0x00BCFF88": "LDR X20, [X19 + 0xD0]",
        "0x00BCFF98": "MOVZ W1, 0x1",
        "0x00BCFF9C": "BL 0xA549C4",
        "0x00BCFFB0": "ADRP X8, 0x129E000",
        "0x00BCFFB4": "ADD X8, X8, 0x6F0",
        "0x00BCFFC0": "STR X1, [X0 + 0x20]!",
        "0x00BCFFE0": "BL 0xB29F14",
    },
    "root.mainloop0()": {
        "0x00BCD284": "BL 0xBCD9CC",
        "0x00BCD288": "MOV X0, X19",
        "0x00BCD28C": "BL 0xB64D08",
        "0x00BCD440": "MOV X0, X19",
        "0x00BCD444": "BL 0xBD0954",
        "0x00BCD448": "MOV X0, X19",
        "0x00BCD44C": "BL 0xB93298",
    },
    "root.job1dead0()": {
        "0x00B9E1F4": "ADRP X8, 0x12CF000",
        "0x00B9E1F8": "ADD X8, X8, 0x6C0",
        "0x00B9E204": "BL 0xB2B388",
        "0x00B9E210": "MOVZ W2, 0x0",
        "0x00B9E21C": "B 0xB94E98",
    },
    "root.job1dead1()": {
        "0x00B9E25C": "ADRP X8, 0x12CF000",
        "0x00B9E260": "ADD X8, X8, 0x6C0",
        "0x00B9E26C": "BL 0xB2B388",
        "0x00B9E278": "MOVZ W2, 0x1",
        "0x00B9E284": "B 0xB94E98",
    },
    "root.useitemv(System.Int32 p0n, System.Int32 num)": {
        "0x00B95250": "LDR X8, [X19 + 0x78]",
        "0x00B95258": "LDRSW X9, [X31 + 0xC]",
        "0x00B9526C": "ADD X8, X8, X9, 0x2, LSL",
        "0x00B95270": "ADD X0, X8, 0x20",
        "0x00B95448": "BL 0xB92B70",
    },
    "System.Collections.Generic.List<T>.get_Item(System.Int32 index)": {
        "0x00D0192C": "STP X22, X21, [X31 - 0x30]!",
        "0x00D01958": "LDR W8, [X0 + 0x18]",
        "0x00D0195C": "CMP W8, W1",
        "0x00D01984": "LDR X10, [X8]",
    },
    "System.Collections.Generic.List<T>.RemoveAt(System.Int32 index)": {
        "0x00D04938": "STP X26, X25, [X31 - 0x50]!",
        "0x00D04994": "LDR W8, [X0 + 0x18]",
        "0x00D04998": "CMP W8, W1",
        "0x00D049A0": "SUB W8, W8, 0x1",
        "0x00D049A4": "STR W8, [X19 + 0x18]",
    },
}

DISASSEMBLY_RANGES = {
    "root.dayevent()": ((0x00B93500, 0x00B93560), (0x00B93D50, 0x00B93D80)),
    "root.job1dead()": ((0x00B9D994, 0x00B9D9E0), (0x00B9DA64, 0x00B9DBF0)),
    "root.job1dead0()": ((0x00B9E1BC, 0x00B9E220),),
    "root.job1dead1()": ((0x00B9E224, 0x00B9E288),),
    "root.ctoday()": ((0x00BCFEC0, 0x00BCFFE4),),
    "root.mainloop0()": ((0x00BCD274, 0x00BCD290), (0x00BCD438, 0x00BCD450)),
    "root.useitemv(System.Int32 p0n, System.Int32 num)": ((0x00B95250, 0x00B95468),),
}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read_pinned(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    actual = sha256(raw)
    if actual != expected:
        raise ValueError(f"{path.relative_to(PROJECT)} SHA-256 changed: {actual}")
    return raw


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def method_instructions(body: str) -> dict[str, str]:
    disassembly = body.split("\nISIL:\n", 1)[0]
    return {
        address.upper(): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", disassembly, flags=re.MULTILINE
        )
    }


def verify_instructions(instructions: dict[str, str], expected: dict[str, str], method: str) -> None:
    for address, instruction in expected.items():
        actual = instructions.get(address.upper())
        if actual != instruction:
            raise ValueError(f"{method} changed at {address}: expected {instruction!r}, got {actual!r}")


def raw_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int, link: bool) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    mask, opcode = (0xFC000000, 0x94000000 if link else 0x14000000)
    if word & mask != opcode:
        raise ValueError(f"{pc:#x} is not {'BL' if link else 'B'}: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def selected_disassembly(method: str, instructions: dict[str, str]) -> list[str]:
    lines = []
    for start, end in DISASSEMBLY_RANGES[method]:
        for address, instruction in instructions.items():
            value = int(address, 16)
            if start <= value <= end:
                lines.append(f"{address} {instruction}")
    return sorted(lines, key=lambda line: int(line.split()[0], 16))


def assembly_isil_inventory() -> tuple[list[Path], str]:
    files = sorted(ASSEMBLY_ISIL_DIR.rglob("*.txt"))
    digest = hashlib.sha256()
    for path in files:
        relative = path.relative_to(ASSEMBLY_ISIL_DIR).as_posix().encode("utf-8")
        raw = path.read_bytes()
        digest.update(len(relative).to_bytes(4, "little"))
        digest.update(relative)
        digest.update(len(raw).to_bytes(8, "little"))
        digest.update(raw)
    return files, digest.hexdigest()


def direct_addevent_callers(files: list[Path]) -> list[dict[str, str]]:
    callers = []
    for path in files:
        relative = path.relative_to(ASSEMBLY_ISIL_DIR).as_posix()
        current_method = ""
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("Method: "):
                current_method = line.removeprefix("Method: ")
                continue
            match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+BL 0xBD5900\s*$", line)
            if match:
                callers.append({
                    "address": "0x" + match.group(1)[2:].upper(),
                    "method": current_method,
                    "file": relative,
                })
    return sorted(callers, key=lambda item: int(item["address"], 16))


def event_key_for_add_site(
    method: str,
    call_site: str,
    binary: bytes,
    metadata: bytes,
    segments: list[tuple[int, int, int, str]],
) -> dict[str, str | int]:
    instructions = method_instructions(method)
    ordered = sorted(instructions.items(), key=lambda item: int(item[0], 16))
    call_index = next(
        (index for index, (address, _instruction) in enumerate(ordered)
         if address.upper() == call_site.upper()),
        None,
    )
    if call_index is None:
        raise ValueError(f"root.addevent callsite not found in method: {call_site}")

    for setter_index in range(call_index - 1, max(-1, call_index - 60), -1):
        if ordered[setter_index][1] != "BL 0x9465BC":
            continue
        if not any(
            re.fullmatch(r"MOVZ [WX]1, 0x0", ordered[index][1])
            for index in range(max(0, setter_index - 3), setter_index)
        ):
            continue
        for adrp_index in range(max(0, setter_index - 8), setter_index):
            address, instruction = ordered[adrp_index]
            match = re.fullmatch(r"ADRP (X\d+), 0x[0-9A-Fa-f]+", instruction)
            if not match:
                continue
            register = match.group(1)
            register_number = int(register[1:])
            for add_index in range(adrp_index + 1, setter_index):
                add_address, add_instruction = ordered[add_index]
                if not re.fullmatch(rf"ADD {register}, {register}, 0x[0-9A-Fa-f]+", add_instruction):
                    continue
                if not any(
                    re.fullmatch(rf"LDR X2, \[{register}\]", ordered[index][1])
                    for index in range(add_index + 1, setter_index)
                ):
                    continue
                reference_va = add_target(
                    binary,
                    int(add_address, 16),
                    register_number,
                    adrp_target(binary, int(address, 16), register_number),
                )
                offset = file_offset_for_va(segments, reference_va, 8)
                encoded_usage = int.from_bytes(binary[offset:offset + 8], "little")
                usage_kind = (encoded_usage & 0xE0000000) >> 29
                if usage_kind != 5:
                    raise ValueError(f"{call_site}: expected StringLiteral usage, got {usage_kind}")
                literal_index = (encoded_usage & 0x1FFFFFFF) >> 1
                literal, _byte_length, _data_index = metadata_literal(metadata, literal_index)
                return {
                    "array_index": 0,
                    "literal": literal,
                    "literal_index": literal_index,
                    "reference_va": hex(reference_va),
                    "reference_instruction": address,
                }
    raise ValueError(f"event key at root.addevent callsite is unresolved: {call_site}")


def main() -> None:
    root_raw = read_pinned(ROOT_ISIL, EXPECTED_HASHES["root_isil"])
    person_raw = read_pinned(PERSON_ISIL, EXPECTED_HASHES["person_isil"])
    root_layout_raw = read_pinned(ROOT_LAYOUT, EXPECTED_HASHES["root_layout"])
    person_layout_raw = read_pinned(PERSON_LAYOUT, EXPECTED_HASHES["person_layout"])
    generic_list_raw = read_pinned(GENERIC_LIST_ISIL, EXPECTED_GENERIC_LIST_ISIL_SHA256)
    localization_raw = read_pinned(LOCALIZATION, EXPECTED_HASHES["localization"])
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    if sha256(binary) != EXPECTED_UNITY_SHA256 or sha256(metadata) != EXPECTED_METADATA_SHA256:
        raise ValueError("Installed UnityFramework or global-metadata.dat hash changed")

    root = root_raw.decode("utf-8")
    person = person_raw.decode("utf-8")
    root_layout = root_layout_raw.decode("utf-8")
    person_layout = person_layout_raw.decode("utf-8")
    localization = json.loads(localization_raw)
    prototype_ui = PROTOTYPE_UI.read_text(encoding="utf-8")
    prototype_game = PROTOTYPE_GAME.read_text(encoding="utf-8")
    prototype_game_tests = PROTOTYPE_GAME_TESTS.read_text(encoding="utf-8")
    prototype_ui_tests = PROTOTYPE_UI_TESTS.read_text(encoding="utf-8")
    segments = macho_segments(binary)

    assembly_files, assembly_digest = assembly_isil_inventory()
    expected_inventory = EXPECTED_ASSEMBLY_ISIL_INVENTORY
    if len(assembly_files) != expected_inventory["file_count"] or assembly_digest != expected_inventory["sha256"]:
        raise ValueError(
            "Assembly-CSharp ISIL inventory changed: "
            f"{len(assembly_files)} files, {assembly_digest}"
        )
    addevent_callers = direct_addevent_callers(assembly_files)
    actual_addevent_callers = {
        caller["address"]: caller["method"] for caller in addevent_callers
    }
    if actual_addevent_callers != EXPECTED_ADD_EVENT_CALLERS:
        raise ValueError(f"root.addevent direct callsite inventory changed: {actual_addevent_callers}")
    if any(caller["file"] != "person.txt" for caller in addevent_callers):
        raise ValueError("root.addevent direct caller moved outside person.txt")
    add_event_keys = {}
    for address, signature in EXPECTED_ADD_EVENT_CALLERS.items():
        add_event_keys[address] = event_key_for_add_site(
            method_body(person, signature), address, binary, metadata, segments
        )
    actual_add_event_keys = {
        address: item["literal"] for address, item in add_event_keys.items()
    }
    if actual_add_event_keys != EXPECTED_ADD_EVENT_KEYS:
        raise ValueError(f"root.addevent event keys changed: {actual_add_event_keys}")

    prototype_checks = {
        "state_derived_death_context": "function nativeMasterDeathContext()" in prototype_ui
        and "const master = getDisciple(game, game?.sectMasterId);" in prototype_ui
        and "if (!master || (master.alive !== false && master.guest !== true && master.leave !== true)) return null;" in prototype_ui,
        "native_job1dead_queue_integrated": all(
            fragment in prototype_game
            for fragment in (
                "'pendingNativeMasterDeaths'",
                "enqueueNativePrompt(game, 'pendingNativeMasterDeaths', { eventId: 'job1dead' });",
                "export function queueNativeMasterDeathPrompt(game, { dedupe = false } = {})",
                "if (!game || !Array.isArray(game.disciples)) return null;",
            )
        ) and "queueNativeMasterDeathPrompt(game, { dedupe: true });" in prototype_ui,
        "native_job1dead_fifo_persistence": all(
            fragment in prototype_game_tests
            for fragment in (
                "repeated job1dead sentinels persist in FIFO prompt order",
                "the FIFO sentinels and shared sequence survive save validation",
            )
        ) and "job1dead and modeled relationship prompts render in shared FIFO queue order" in prototype_ui_tests,
        "revival_replacement_and_gameover_modal": all(
            fragment in prototype_ui
            for fragment in (
                "function nativeMasterDeathModal()",
                'data-action="native-master-revive"',
                'data-action="native-master-replace"',
                'data-action="native-master-newgame"',
                "${nativeMasterDeathModal()}",
            )
        ),
        "local_longevity_revival_path": all(
            (
                "reviveSectMasterWithLongevityPill(game, flow.masterId)" in prototype_ui,
                "export function reviveSectMasterWithLongevityPill(game, discipleId)" in prototype_game,
                "game.resources.drugs[NATIVE_LONGEVITY_PILL_INDEX] = inventory - 1;" in prototype_game,
                "person.alive = true;" in prototype_game,
            )
        ),
        "integer_age_15_picker_gate": (
            "Number.isInteger(candidateAge) && candidateAge >= 15" in prototype_ui
            and "!Number.isInteger(age) || age < 15" in prototype_game
        ),
        "special_death_keeps_default_pill_variant": (
            "!specialDeathState && age >= maximumAge ? 1 : 0" in prototype_ui
        ),
        "job1dead_skips_relationship_auto_select": (
            "if (action === 'native-master-death') {\n    stopNativeRelationshipChoiceTimer();\n    return;\n  }" in prototype_ui
            and "job1dead is not passed to the relationship proposal resolver" in prototype_ui_tests
        ),
        "resurrection_pill_backend_boundary": all(
            fragment in prototype_ui
            for fragment in (
                "kind: 'backend-unresolved'",
                "本機沒有送出交易",
                "if (flow.pillIndex === 0)",
            )
        ),
        "ui_flow_regressions_present": all(
            fragment in prototype_ui_tests
            for fragment in (
                "dead sect master follows the native lifespan revival prompt and local item confirmation",
                "declining the sect-master revival prompt opens the native replacement picker",
                "native sect-master gameover starts the local new-game flow and snapshots the previous save",
                "alive guest or departing sect master follows the queued native special-state branch",
                "alive flying sect master alone does not enqueue job1dead",
                "closing job1dead waits for the next queued xun sentinel before reopening",
            )
        ),
    }
    failed_prototype_checks = [name for name, passed in prototype_checks.items() if not passed]
    if failed_prototype_checks:
        raise ValueError(f"prototype death-flow integration evidence changed: {failed_prototype_checks}")

    methods = {
        "root.dayevent()": method_body(root, "System.Void dayevent()"),
        "root.job1dead()": method_body(root, "System.Void job1dead()"),
        "root.job1dead0()": method_body(root, "System.Void job1dead0()"),
        "root.job1dead1()": method_body(root, "System.Void job1dead1()"),
        "root.ctoday()": method_body(root, "System.Void ctoday()"),
        "root.mainloop0()": method_body(root, "System.Void mainloop0()"),
        "System.Collections.Generic.List<T>.get_Item(System.Int32 index)": method_body(
            generic_list_raw.decode("utf-8"), "T get_Item(System.Int32 index)"
        ),
        "System.Collections.Generic.List<T>.RemoveAt(System.Int32 index)": method_body(
            generic_list_raw.decode("utf-8"), "System.Void RemoveAt(System.Int32 index)"
        ),
        "root.useitemv(System.Int32 p0n, System.Int32 num)": method_body(
            root, "System.Void useitemv(System.Int32 p0n, System.Int32 num)"
        ),
        "person.agemax()": method_body(person, "System.Int32 agemax()"),
    }
    instructions = {name: method_instructions(body) for name, body in methods.items()}
    for method, expected in EXPECTED_INSTRUCTIONS.items():
        verify_instructions(instructions[method], expected, method)

    required_layout = (
        "public Int32[] drugs; //Field offset: 0x78",
        "public mydicint ints; //Field offset: 0xA8",
        "public mydicbool flags; //Field offset: 0xC0",
        "public List<String[]> events; //Field offset: 0xD0",
    )
    missing_layout = [fragment for fragment in required_layout if fragment not in root_layout]
    if missing_layout:
        raise ValueError(f"root field layout changed: {missing_layout}")
    person_fields = (
        "public bool _live; //Field offset: 0x60",
        "public bool _fly; //Field offset: 0x68",
        "public int _age; //Field offset: 0x6C",
        "public bool _leave; //Field offset: 0x136",
        "public bool _guest; //Field offset: 0x158",
    )
    missing_person_fields = [fragment for fragment in person_fields if fragment not in person_layout]
    if missing_person_fields:
        raise ValueError(f"person field layout changed: {missing_person_fields}")

    for method, fragment in (
        ("root.dayevent()", "0x00B9351C BL 0xD0192C"),
        ("root.dayevent()", "0x00B93D60 BL 0xD04938"),
        ("root.dayevent()", "Call root.job1dead, X0"),
        ("root.dayevent()", "Call String.op_Equality, X0, X1"),
        ("root.ctoday()", "0x00BCFD9C"),
        ("root.ctoday()", "0x00BCFDD4 BL 0xB2B388"),
        ("root.ctoday()", "0x00BCFDEC MOV X0, X20"),
        ("root.ctoday()", "0x00BCFDF0 BL 0xCC027C"),
        ("root.ctoday()", "0x00BCFFB0"),
        ("root.ctoday()", "0x00BCFFE0 BL 0xB29F14"),
        ("root.mainloop0()", "0x00BCD284 BL 0xBCD9CC"),
        ("root.mainloop0()", "0x00BCD44C BL 0xB93298"),
        ("root.job1dead0()", "Call root.useitemv, X0, X1, X2"),
        ("root.job1dead1()", "Call root.useitemv, X0, X1, X2"),
        ("root.useitemv(System.Int32 p0n, System.Int32 num)", "Call root.showask"),
        ("person.agemax()", "0x00B40AAC"),
    ):
        if fragment not in methods[method]:
            raise ValueError(f"{method} is missing required call/entry evidence {fragment!r}")

    raw_targets = {
        "mainloop0_to_ctoday": (0x00BCD284, 0x00BCD9CC, True),
        "mainloop0_to_dayevent": (0x00BCD44C, 0x00B93298, True),
        "dayevent_get_head_item": (0x00B9351C, 0x00D0192C, True),
        "dayevent_remove_head_item": (0x00B93D60, 0x00D04938, True),
        "ctoday_ints_get_job1": (0x00BCFDD4, 0x00B2B388, True),
        "ctoday_person_lookup_job1": (0x00BCFDF0, 0x00CC027C, True),
        "ctoday_to_events_add": (0x00BCFFE0, 0x00B29F14, True),
        "dayevent_to_job1dead": (0x00B93558, 0x00B9D844, True),
        "job1dead_to_replacement_picker": (0x00B9D9DC, 0x00B9DBF8, True),
        "job1dead0_to_useitemv": (0x00B9E21C, 0x00B94E98, False),
        "job1dead1_to_useitemv": (0x00B9E284, 0x00B94E98, False),
        "useitemv_to_showask": (0x00B95448, 0x00B92B70, True),
    }
    for name, (site, expected, link) in raw_targets.items():
        actual = raw_branch_target(binary, segments, site, link)
        if actual != expected:
            raise ValueError(f"{name} raw target changed: expected {expected:#x}, got {actual:#x}")

    strings = {
        name: decode_global_string(binary, metadata, segments, name, site)
        for name, site in STRING_SITES.items()
    }
    expected_localized = {
        "job1dead0": "是否使用九转还魂丹复活掌门？选否则需在宗门中选择新的掌门",
        "job1dead1": "是否使用仙灵延寿丹复活掌门？选否则需在宗门中选择新的掌门",
        "gameover0": "宗门中一个人都没有了，是否使用九转还魂丹复活掌门？选否则进入新的轮回",
        "gameover1": "宗门中一个人都没有了，是否使用仙灵延寿丹复活掌门？选否进入新的轮回",
    }
    for key, expected in expected_localized.items():
        actual = localization.get(key)
        if actual != expected:
            raise ValueError(f"Traditional-Chinese {key} localization changed: {actual!r}")

    rendered = []
    for name in DISASSEMBLY_RANGES:
        rendered.append(f"## {name}")
        rendered.extend(selected_disassembly(name, instructions[name]))
        rendered.append("")
    DISASSEMBLY_OUTPUT.write_text("\n".join(rendered), encoding="utf-8")

    evidence = {
        "analysis": "native-sect-master-death-and-revival-prompt",
        "analysis_version": 2,
        "status": "PASS_HASH_PINNED_STATIC_RECOVERY",
        "target": {
            "application": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "architecture": "arm64",
        },
        "source_hashes": {
            **EXPECTED_HASHES,
            "generic_list_isil": EXPECTED_GENERIC_LIST_ISIL_SHA256,
            "UnityFramework": sha256(binary),
            "global_metadata": sha256(metadata),
        },
        "event_dispatch": {
            "consumer": "root.dayevent()",
            "queue_field": "root.events: List<String[]> at +0xD0",
            "event_key": "job1dead",
            "comparison": "root.dayevent compares the event record key with the decoded literal job1dead and calls root.job1dead on the matching branch.",
            "comparison_call": "0x00B9354C",
            "dispatch_call": "0x00B93558",
            "dispatch_target": "0x00B9D844",
            "queue_consumer": {
                "head_read": "root.dayevent calls List<String[]>.get_Item(0) at 0x00B9351C before comparing String[][0].",
                "dequeue": "After root.job1dead returns, root.dayevent calls List<String[]>.RemoveAt(0) at 0x00B93D60, then returns from the method.",
                "semantics": "One head event is dispatched per root.dayevent call. The handled record is removed immediately; later queue records remain in FIFO order for a later call.",
                "generic_list_source": {
                    "path": str(GENERIC_LIST_ISIL.relative_to(PROJECT)),
                    "sha256": EXPECTED_GENERIC_LIST_ISIL_SHA256,
                },
            },
        },
        "event_queue_producers": {
            "queue_field": "root.events: List<String[]> at +0xD0",
            "append_method": "root.addevent(System.String[] temp) at 0x00BD5900",
            "job1dead_sentinel": {
                "producer_method": "root.ctoday()",
                "record": "A one-element String[] whose index 0 is the StringLiteral job1dead.",
            "current_master_lookup": (
                "root.ctoday reads root.ints['job1'] using the decoded job1 key, then resolves "
                "that integer in the live-person dictionary before checking the person flags."
            ),
                "conditions": [
                    "The person resolved from root.ints['job1'] has _live == false.",
                    "The person resolved from root.ints['job1'] has _guest == true.",
                    "The person resolved from root.ints['job1'] has _leave == true.",
                ],
                "append_call": "0x00BCFFE0 -> List<String[]>.Add",
                "dispatch_order": (
                    "root.mainloop0 calls root.ctoday at 0x00BCD284 and later calls "
                    "root.dayevent at 0x00BCD44C in the same processed loop iteration."
                ),
                "string_reference": strings["ctoday_job1dead_event_key"],
            },
            "assembly_isil_inventory": {
                "scope": "Cpp2IL ISIL Assembly-CSharp text files",
                "file_count": len(assembly_files),
                "sha256": assembly_digest,
            },
            "direct_arm64_call_sites": addevent_callers,
            "direct_addevent_event_keys": [
                {"address": address, **add_event_keys[address]}
                for address in sorted(add_event_keys, key=lambda item: int(item, 16))
            ],
            "finding": (
                "The nine recovered direct ARM64 calls to root.addevent append event51, "
                "event164, event34, event113, event34, event78, event81, event145, and "
                "event71. Separately, root.ctoday reads root.ints['job1'] and directly "
                "appends the one-element job1dead sentinel for that master under the "
                "recorded dead/guest/leave conditions. "
                "Indirect or serialized event injection is not established."
            ),
        },
        "death_handler": {
            "method": "root.job1dead()",
            "current_master_id": "root.ints['job1']",
            "ordinary_revival_prompt_gate": "person._fly == false, person._leave == false, and person._guest == false reach the revival/game-over prompt branch; a true value for any of those fields bypasses it and enters replacement/game-over handling.",
            "replacement_count_key": "root.ints['neimen']",
            "replacement_branch": "When the observed neimen value is positive, the method calls root.showchoosejob1; when it is not positive, it takes a game-over/new-cycle path.",
            "age_variant": {
                "age_field": "person._age at +0x6C",
                "maximum_age_method": "person.agemax() at 0x00B40AAC",
                "rule": "The local suffix defaults to 0. The normal branch writes suffix 1 when age >= agemax; the fly/leave/guest bypass reaches replacement/game-over handling before that age comparison, so its game-over prompt keeps suffix 0.",
                "suffix_0_localization": expected_localized["job1dead0"],
                "suffix_1_localization": expected_localized["job1dead1"],
            },
        },
        "prompt_callbacks": {
            "with_positive_neimen": {
                "localized_key": "job1dead{0|1}",
                "yes_callback": "job1dead{0|1}",
                "no_callback": "showchoosejob1",
            },
            "without_positive_neimen": {
                "localized_key": "gameover{0|1}",
                "yes_callback": "gameover{0|1}",
                "no_callback": "newgame",
                "gameover0": expected_localized["gameover0"],
                "gameover1": expected_localized["gameover1"],
            },
            "callback0": {
                "method": "root.job1dead0()",
                "person_id_argument": "root.ints['job1']",
                "item_slot_argument": 0,
                "tail_target": "root.useitemv(System.Int32 p0n, System.Int32 num) at 0x00B94E98",
            },
            "callback1": {
                "method": "root.job1dead1()",
                "person_id_argument": "root.ints['job1']",
                "item_slot_argument": 1,
                "tail_target": "root.useitemv(System.Int32 p0n, System.Int32 num) at 0x00B94E98",
            },
        },
        "item_use": {
            "inventory_field": "root.drugs: Int32[] at +0x78",
            "selected_index": "root.useitemv uses its num argument as the root.drugs array index.",
            "follow_up": "root.useitemv has a root.showask path after its inventory lookup; job1dead callbacks alone do not establish that the pill was consumed or the master revived.",
            "limitations": [
                "The successful useitemv branches, server response, and all revival side effects are not fully mapped by this analysis.",
                "The exact item acquisition and backend transaction behavior are external and were not exercised.",
            ],
        },
        "runtime_observation": {
            "evidence": "research/evidence/native-sect-master-death-prompt-ui-observation-20261029.json",
            "observed": "The build-4 running copy, hash-identical to the installed app, displayed the job1dead0 Chinese revival prompt.",
            "interaction": "No button was pressed because either response can change the save.",
        },
        "prototype_status": {
            "death_effects": "The existing model applies mapped person death effects and can assign a replacement sect master.",
            "integration_checks": prototype_checks,
            "integration_evidence": [
                "src/main.mjs",
                "src/game.mjs",
                "test/game.test.mjs",
                "test/ui.test.mjs",
            ],
            "implemented_projection": "Each advanceSeason root.ctoday check appends a job1dead record to pendingNativeMasterDeaths with shared nativePromptOrder; saves retain repeated records, current saves seed a deduplicated check, and the UI arbitrates these records against the four modeled relationship prompts. The relationship auto-select timer pauses while job1dead is the active prompt.",
            "replacement_picker_gate": "The local candidate list and handover callback require a known integer age of at least 15, matching root.show10job's _age >= 15 gate; missing or fractional ages are not promoted to adults.",
            "longevity_pill": "The local confirmation consumes drug slot 1 and applies mapped revival, lifespan, history, and partial relationship effects; unresolved follow-ups remain explicit in the game result.",
            "resurrection_pill": "The confirmation stops at backend-unresolved because useitemv.php behavior is external; the prototype sends no transaction and does not consume the pill or revive the master.",
            "not_implemented": (
                "The prototype preserves FIFO order and repeated job1dead records against "
                "the four modeled relationship prompts. It does not model every root.events "
                "event type, so global ordering against unmodeled dayevent records remains incomplete."
            ),
        },
        "raw_call_targets": {
            name: {"site": f"0x{site:08X}", "target": f"0x{expected:08X}"}
            for name, (site, expected, _link) in raw_targets.items()
        },
        "decoded_string_references": strings,
        "limitations": [
            "Static analysis establishes the client-side event and callback routing, not the server-side resurrection result.",
            "The semantic definition and update timing of root.ints['neimen'] are not established here; only its observed branch comparison is recorded.",
            "The successful root.useitemv continuations and exact revival state/history writes remain unresolved.",
            "The prototype arbitrates job1dead with the four modeled relationship prompts but does not model global FIFO order across every root.events event type.",
            "The installed-app prompt was observed read-only; button results, controlled state parity, and popup pixel parity were not tested.",
            "This report does not establish complete original-gameplay equivalence.",
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {OUTPUT.relative_to(PROJECT)}")
    print(f"PASS: {DISASSEMBLY_OUTPUT.relative_to(PROJECT)}")
    print(f"PASS: pinned {len(EXPECTED_HASHES) + 3} inputs, {len(STRING_SITES)} string references, and {len(raw_targets)} raw ARM64 call targets")


if __name__ == "__main__":
    main()
