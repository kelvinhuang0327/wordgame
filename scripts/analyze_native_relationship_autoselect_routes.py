#!/usr/bin/env python3
"""Verify relationship-choice routes into the native autoselect prompt."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from collections import deque
from datetime import datetime
from pathlib import Path

from extract_static_game_data import file_offset_for_va, macho_segments

PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
AUTOSELECT_REPORT = PROJECT / "research/evidence/native-autoselect-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-relationship-autoselect-routes-analysis.json"
CORRELATION_REPORT = PROJECT / "research/evidence/native-relationship-countdown-correlation-analysis.json"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "autoselect_report": "bc9760964aac796dfdb31eb0de249991ae6d1ace0d2bf2553bffd339d381c34f",
}

WORD_ANCHORS = {
    # root.dayevent yes/no callback IDs and shared prompt helper.
    0x00B943CC: 0x52800469,  # event 34 accept => doevent 35
    0x00B94410: 0x52800489,  # event 34 decline => doevent 36
    0x00B947F8: 0x528009C9,  # event 78 accept => doevent 78
    0x00B9484C: 0x528009E9,  # event 78 decline => doevent 79
    0x00B93D4C: 0x94010824,  # shared root.showaskwhitname call
    0x00BD63D8: 0x94001A05,  # root.showaskwhitname -> root.autoselect
}

CALL_TARGETS = {
    0x00B93D4C: 0x00BD5DDC,
    0x00BD63D8: 0x00BDCBEC,
}

ROUTES = {
    "event34": {"callbacks": {0x00B943CC: 35, 0x00B94410: 36}},
    "event78": {"callbacks": {0x00B947F8: 78, 0x00B9484C: 79}},
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_method_listing(text: str, marker: str) -> dict[int, tuple[str, str]]:
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"method listing was not found: {marker}")
    disassembly = text.find("\n\nDisassembly:\n", start)
    if disassembly < 0:
        raise ValueError(f"method disassembly was not found: {marker}")
    start = disassembly + len("\n\nDisassembly:\n")
    end = text.find("\nMethod:", start)
    if end < 0:
        raise ValueError(f"method disassembly boundary was not found: {marker}")
    instructions: dict[int, tuple[str, str]] = {}
    for line in text[start:end].splitlines():
        match = re.fullmatch(r"\s*0x([0-9A-Fa-f]+)\s+([A-Z0-9.]+)(?:\s+(.*?))?\s*", line)
        if match:
            instructions[int(match.group(1), 16)] = (match.group(2), match.group(3) or "")
    if not instructions:
        raise ValueError(f"method disassembly contains no decoded instructions: {marker}")
    return instructions


def successors(address: int, instructions: dict[int, tuple[str, str]], next_address: dict[int, int | None]) -> list[int]:
    mnemonic, operands = instructions[address]
    fallthrough = next_address[address]
    if mnemonic in {"RET", "RETAA", "RETAB", "BR", "BRK"}:
        return []
    targets = re.findall(r"0x([0-9A-Fa-f]+)", operands)
    if mnemonic == "B":
        target = int(targets[-1], 16) if targets else None
        return [target] if target in instructions else []
    if mnemonic.startswith(("B.", "CBZ", "CBNZ", "TBZ", "TBNZ")):
        target = int(targets[-1], 16) if targets else None
        return [value for value in (target, fallthrough) if value in instructions]
    return [fallthrough] if fallthrough in instructions else []


def path_to(start: int, goal: int, instructions: dict[int, tuple[str, str]]) -> list[int] | None:
    ordered = sorted(instructions)
    next_address = {address: ordered[i + 1] if i + 1 < len(ordered) else None
                    for i, address in enumerate(ordered)}
    queue = deque([start])
    previous: dict[int, int | None] = {start: None}
    while queue:
        current = queue.popleft()
        if current == goal:
            result = []
            cursor: int | None = goal
            while cursor is not None:
                result.append(cursor)
                cursor = previous[cursor]
            return list(reversed(result))
        for target in successors(current, instructions, next_address):
            if target not in previous:
                previous[target] = current
                queue.append(target)
    return None


def main() -> None:
    binary = UNITY.read_bytes()
    root_dump = ROOT_DUMP.read_text(encoding="utf-8")
    autoselect_report_bytes = AUTOSELECT_REPORT.read_bytes()
    observed_hashes = {
        "unityframework": hashlib.sha256(binary).hexdigest(),
        "root.txt": hashlib.sha256(root_dump.encode("utf-8")).hexdigest(),
        "autoselect_report": hashlib.sha256(autoselect_report_bytes).hexdigest(),
    }
    if observed_hashes != EXPECTED_HASHES:
        raise ValueError(f"pinned source hash changed: {observed_hashes}")

    segments = macho_segments(binary)
    observed_words = {}
    for address, expected in WORD_ANCHORS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"ARM64 anchor changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        observed_words[hex(address)] = hex(actual)
    for address, expected_target in CALL_TARGETS.items():
        instruction = observed_words[hex(address)]
        raw = int(instruction, 16)
        immediate = raw & 0x03FFFFFF
        if immediate & 0x02000000:
            immediate -= 0x04000000
        actual_target = address + immediate * 4
        if actual_target != expected_target:
            raise ValueError(f"ARM64 call target changed at {address:#x}: {actual_target:#x}")

    instructions = parse_method_listing(root_dump, "Method: System.Void dayevent()")
    for address, expected_id in ((0x00B943CC, 35), (0x00B94410, 36),
                                  (0x00B947F8, 78), (0x00B9484C, 79)):
        if address not in instructions or instructions[address][0] != "MOVZ":
            raise ValueError(f"callback ID instruction missing at {address:#x}")
        immediate = re.search(r"0x([0-9A-Fa-f]+)$", instructions[address][1])
        if not immediate or int(immediate.group(1), 16) != expected_id:
            raise ValueError(f"callback ID changed at {address:#x}")
    shared_call = instructions.get(0x00B93D4C)
    if shared_call != ("BL", "0xBD5DDC"):
        raise ValueError(f"shared root.showaskwhitname call changed: {shared_call}")
    showask_instructions = parse_method_listing(root_dump, "Method: System.Void showaskwhitname(")
    if showask_instructions.get(0x00BD63D8) != ("BL", "0xBDCBEC"):
        raise ValueError("root.showaskwhitname no longer calls root.autoselect at the pinned site")

    route_results = {}
    for route, entry in ROUTES.items():
        callbacks = {}
        for address, callback_id in entry["callbacks"].items():
            path = path_to(address, 0x00B93D4C, instructions)
            if not path:
                raise ValueError(f"{route} callback {callback_id} no longer reaches root.showaskwhitname")
            callbacks[str(callback_id)] = {
                "event_id_write": hex(address),
                "path_to_shared_prompt": [hex(pc) for pc in path],
            }
        route_results[route] = {
            "yes_no_callbacks": callbacks,
            "shared_prompt": "root.showaskwhitname at 0x00B93D4C",
            "cfg_path_basis": "Reachability over the hash-pinned root.dayevent AArch64 listing, corroborated by raw ARM64 callback-ID and BL words.",
        }

    autoselect = json.loads(autoselect_report_bytes)
    timer = autoselect.get("native_timer", {}).get("autoselecttime_seconds")
    modes = autoselect.get("mode_mapping", {})
    if timer != 60 or modes.get("native_map_field") != "root.sf" or modes.get("mode_zero") is None or modes.get("mode_one") is None:
        raise ValueError("pinned autoselect mode/timer evidence changed")

    result = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_RELATIONSHIP_AUTOSELECT_ROUTES_34_78",
        "target": {
            "application": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": observed_hashes["unityframework"],
        },
        "source_hashes": observed_hashes,
        "call_edges": {
            "event34_and_78_callbacks_to_prompt": "root.dayevent callback-ID branches reach root.showaskwhitname at 0x00B93D4C",
            "prompt_to_autoselect": "root.showaskwhitname at 0x00BD63D8 calls root.autoselect at 0x00BDCBEC",
            "mode_source": "root.sf[\"autoselect\"]",
            "countdown_seconds": timer,
            "mode_zero": modes["mode_zero"],
            "mode_one": modes["mode_one"],
        },
        "routes": route_results,
        "raw_arm64_instruction_words": observed_words,
        "runtime_limitations": [
            "Static call routing does not observe a live original-app choice or timeout callback.",
            "Timer behavior during suspension, scene changes, and Unity time-scale changes remains unobserved.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    correlation = json.loads(CORRELATION_REPORT.read_text(encoding="utf-8"))
    correlation["checked_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    correlation["status"] = "GLOBAL_AUTOSELECT_TIMER_MAPPED; EVENT34_78_PROMPT_ROUTES_STATICALLY_VERIFIED; RUNTIME_TIMEOUT_UNOBSERVED"
    correlation["native_basis"]["relationship_prompt_routes"] = {
        "report": str(OUTPUT.relative_to(PROJECT)),
        "report_sha256": digest(OUTPUT),
        "event34_callbacks": {"yes": 35, "no": 36},
        "event78_callbacks": {"yes": 78, "no": 79},
        "shared_prompt_helper": "root.showaskwhitname at 0x00B93D4C",
        "autoselect_helper": "root.autoselect via root.showaskwhitname at 0x00BD63D8",
        "basis": "Hash-pinned root.dayevent control-flow reachability and raw ARM64 call/ID instruction words.",
    }
    correlation["native_basis"]["source_evidence"] = [
        {"path": str(AUTOSELECT_REPORT.relative_to(PROJECT)), "sha256": observed_hashes["autoselect_report"]},
        {"path": str(ROOT_DUMP.relative_to(PROJECT)), "sha256": observed_hashes["root.txt"]},
    ]
    correlation["prototype"]["source_files"] = [
        {"path": "src/data.mjs", "sha256": digest(PROJECT / "src/data.mjs")},
        {"path": "src/main.mjs", "sha256": digest(PROJECT / "src/main.mjs")},
    ]
    correlation["prototype"]["mode_behavior"] = (
        "The current UI reads the native auto-select mode; countdown mode shows a per-second counter and declines at zero, "
        "immediate mode schedules the decline callback immediately. The hash-pinned event34 (callbacks 35/36) and event78 "
        "(callbacks 78/79) branches both reach root.showaskwhitname, which calls root.autoselect."
    )
    correlation["prototype"]["matches_global_static_rule"] = True
    correlation["observation_reconciliation"]["runtime_timer_progression_observed"] = False
    correlation["observation_reconciliation"]["native_timeout_callback_observed"] = False
    correlation["unresolved"] = [
        "No controlled native run observed the countdown progression or timeout callback for event 34 or event 78.",
        "Timer behavior across app suspension, scene changes, save/reload, and Unity time-scale changes remains unobserved.",
        "The original report maps event 78 acceptance/refusal through localized text and state changes; that mapping remains an inference.",
    ]
    correlation["related_evidence"] = [
        {"path": "research/evidence/native-partner-history-analysis.json",
         "sha256": digest(PROJECT / "research/evidence/native-partner-history-analysis.json")},
        {"path": str(AUTOSELECT_REPORT.relative_to(PROJECT)), "sha256": observed_hashes["autoselect_report"]},
        {"path": str(OUTPUT.relative_to(PROJECT)), "sha256": digest(OUTPUT)},
    ]
    CORRELATION_REPORT.write_text(json.dumps(correlation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "output": str(OUTPUT.relative_to(PROJECT)),
                      "routes": {name: list(route["yes_no_callbacks"]) for name, route in route_results.items()},
                      "correlation_report": str(CORRELATION_REPORT.relative_to(PROJECT))},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
