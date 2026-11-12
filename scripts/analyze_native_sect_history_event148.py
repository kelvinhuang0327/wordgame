#!/usr/bin/env python3
"""Pin event-148 history behavior and audit its unresolved trigger threshold."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from collections import deque
from pathlib import Path

from analyze_native_person_history_formatter import (
    branch_target as bl_target,
    conditional_branch_target,
    decode_halfword,
    method_body,
    read_word,
)
from analyze_native_sect_event143_144_history import adr_target, string_handle
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_MAINLOOP_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__mainloop_d__332.txt"
ROOT_SHOWSETLAN_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass308_1.txt"
UNITY_MONOBEHAVIOUR_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/MonoBehaviour.txt"
UNITY_MONOBEHAVIOUR_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/UnityEngine.CoreModule/UnityEngine/MonoBehaviour.cs"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-sect-history-event148-analysis.json"
PROMPT_OUTPUT = PROJECT / "research/evidence/native-event81-113-prompt-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    ROOT_MAINLOOP_ISIL: "bf1a17efb60522b28a3dba104921d8acfc09473641523b04c10bb02188f177e9",
    ROOT_SHOWSETLAN_ISIL: "3b5ce1e7aca8fc2145d2ef68e903ca2a170acc6988afd349cfb448649221a9ff",
    UNITY_MONOBEHAVIOUR_ISIL: "d0918aa575720a3ec122065c62548f0d9b96d44377217a4078d6155640c63925",
    UNITY_MONOBEHAVIOUR_CS: "56b6dc4d9c159eaafac50829e584ce06ed47863001b29c1e1995e8bd7c0d8619",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    RESOURCE_EXPORT: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

SECOND_TABLE_VA = 0x001A9A050
SECOND_TABLE_BRANCH_BASE_VA = 0x00ADA76C
ADDAY_EVENTNUM_TABLE_VA = 0x00F8D570
ADDAY_EVENTNUM_BRANCH_BASE_VA = 0x00B0D37C
EVENT_ID = 148
EVENT_TARGET = 0x00AE3CC4
STORE_SITES = [
    (0, 0x00AE3D78, 0x00AE3D7C),
    (1, 0x00AE3DBC, 0x00AE3DC0),
    (2, 0x00AE3DF4, 0x00AE3DF8),
    (3, 0x00AE3E30, 0x00AE3E34),
    (4, 0x00AE3E68, 0x00AE3E6C),
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_hashes() -> dict[str, str]:
    actual = {}
    for path, expected in EXPECTED_HASHES.items():
        value = digest(path)
        if value != expected:
            raise ValueError(f"source hash changed for {path}: expected {expected}, got {value}")
        key = str(path.relative_to(PROJECT) if path.is_relative_to(PROJECT) else path)
        actual[key] = value
    return actual


def correct_prompt_report_threshold(cfg_audit: dict) -> None:
    """Keep the embedded event-148 gate fragment aligned with the pinned audit."""
    prompt = json.loads(PROMPT_OUTPUT.read_text(encoding="utf-8"))
    fragment = prompt["event81_generated_person_postprocessing"]["native_face_save_queue"][
        "partially_modeled_routes"
    ][8]["pet_generation_route_static_probe"]["gate_ingress_analysis"][
        "friend_route_callgraph"
    ]["event_148_history_and_resources"]["event_148_gate_fragment"]
    for item in fragment["first_roll_gate_ingress"]["direct_predecessor_conditions"]:
        if item["address"] == "0x00B1EF24":
            item["condition"] = (
                "The Random.value drawn at 0x00B1EF18 is compared with D11; its route-specific "
                "reaching value is unresolved. The local D11 load at 0x00B0DDE8 is 1/360, but "
                "that does not prove the value at this compare on every path."
            )
        elif item["address"] in ("0x00B1EF30", "0x00B1EF44"):
            item["condition"] = item["condition"].replace(
                "preceding Random.value < 1/36000",
                "preceding Random.value < D11 (threshold unresolved)",
            )
    fragment["first_roll_gate_ingress"]["limitation"] = (
        "The first D11 draw is only one incoming path to 0x00B1F1C0; several other predecessors "
        "jump directly to this target and skip that draw. Its compare threshold remains "
        "route-specific/unresolved, and these register/field predicates are not a single OR "
        "predicate over stable person roles."
    )
    fragment["threshold_audit"] = {
        "status": "PARTIAL_THRESHOLD_UNRESOLVED",
        "basis": "scripts/analyze_native_sect_history_event148.py and "
        "research/evidence/native-sect-history-event148-analysis.json",
        "first_compare": "0x00B1EF20 FCMP D0, D11; route-complete reaching definition not proven",
        "local_d11_load": "0x00B0DDE8 loads from 0x001A9A528 = 1/360 when executed",
        "d10_load": "0x00B0DDE0 loads D10 from 0x001A9A520 = 1/3600",
        "one_in_36000_literal": "0x001A9A530 = 1/36000; not directly loaded into D11 at the inspected block",
        "cfg_route_audit": cfg_audit,
        "correction": "The previous universal D11=1/36000 statement is withdrawn; do not assign "
        "a probability at 0x00B1EF20 until path-specific dataflow is proven.",
    }
    base_limitation = (
        "0x00B1F3D4 is a shared funnel reached for multiple reasons; not every listed predecessor "
        "satisfies the post-roll checks. Earlier friend-list side effects and draw order remain "
        "part of the full route."
    )
    fragment["limitation"] = base_limitation + (
        " The first D11 threshold at 0x00B1EF20 is path-specific/unresolved; the previous "
        "1/36000 attribution is withdrawn."
    )
    PROMPT_OUTPUT.write_text(json.dumps(prompt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def d11_cfg_route_audit(binary: bytes, segments: list[tuple[int, int, int, str]], addday: str) -> dict:
    """Find a conservative instruction-CFG route to the compare that skips the local D11 load."""
    instructions = {}
    for line in addday.splitlines():
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+([A-Z0-9.]+)\s*(.*)", line)
        if match:
            instructions[int(match.group(1), 16)] = (match.group(2), match.group(3).strip())
    eventnum_case_values: dict[int, set[int]] = {}
    for index in range(0x92):
        target = ADDAY_EVENTNUM_BRANCH_BASE_VA + (
            decode_halfword(binary, segments, ADDAY_EVENTNUM_TABLE_VA + index * 2) << 2
        )
        eventnum_case_values.setdefault(target, set()).add(index + 0x22)
    switch_targets = set(eventnum_case_values)

    def successors(pc: int) -> list[int]:
        mnemonic, operands = instructions[pc]
        if mnemonic.startswith("RET"):
            return []
        if mnemonic == "B":
            targets = re.findall(r"0x[0-9A-Fa-f]+", operands)
            return [int(targets[-1], 16)] if targets else []
        if mnemonic == "BR" and pc == 0x00B0D96C:
            return sorted(switch_targets)
        if mnemonic == "BR":
            return []
        if mnemonic.startswith("B.") or mnemonic in {"CBZ", "CBNZ", "TBZ", "TBNZ"}:
            targets = re.findall(r"0x[0-9A-Fa-f]+", operands)
            return ([int(targets[-1], 16)] if targets else []) + [pc + 4]
        return [pc + 4] if pc + 4 in instructions else []

    start = 0x00B0CDA8
    goal = 0x00B1EF18
    d11_load = 0x00B0DDE8
    initial = (start, False)
    queue = deque([initial])
    previous = {initial: None}
    found = None
    while queue:
        state = queue.popleft()
        pc, loaded = state
        if pc == goal:
            found = state
            break
        next_loaded = loaded or pc == d11_load
        for target in successors(pc):
            if target in instructions:
                child = (target, next_loaded)
                if child not in previous:
                    previous[child] = state
                    queue.append(child)
    if found is None:
        raise ValueError("no instruction-CFG route from adday entry to event-148 first Random.value")
    route = []
    state = found
    while state is not None:
        route.append(state[0])
        state = previous[state]
    route.reverse()
    if found[1]:
        return {
            "status": "CFG_ALL_PATHS_REACHING_DEFINITION_NOT_PROVEN",
            "instruction_count_to_first_call": len(route),
            "local_d11_load_on_shortest_route": True,
            "route_pcs": [f"0x{pc:08X}" for pc in route],
            "model_limit": "Conditional edges are treated as feasible and BL calls as returning; this structural CFG does not prove branch predicates.",
        }
    dispatch_targets = [pc for pc in route if pc in switch_targets]
    route_pcs = set(route)
    local_d11_definitions = {0x00B0D39C, 0x00B0DDE8}
    route_d11_reads = [
        pc for pc in route
        if pc in {0x00B0DDEC, 0x00B0E1A0, 0x00B1C264, 0x00B1EF20}
    ]
    if (route_d11_reads[:1] != [0x00B1C264]
        or any(pc in route_pcs for pc in local_d11_definitions)):
        raise ValueError("event-148 CFG witness D11 register flow changed")
    return {
        "status": "OVER_APPROX_ROUTE_BYPASSES_LOCAL_D11_LOAD",
        "instruction_count_to_first_call": len(route),
        "local_d11_load_on_shortest_route": False,
        "switch_dispatch_targets_on_route": [f"0x{pc:08X}" for pc in dispatch_targets],
        "switch_eventnum_values_on_route": sorted({
            eventnum for pc in dispatch_targets for eventnum in eventnum_case_values[pc]
        }),
        "d11_register_flow": {
            "status": "ENTRY_REGISTER_VALUE_UNRESOLVED_ON_OVER_APPROX_ROUTE",
            "prologue_save_va": "0x00B0CDAC",
            "local_definition_sites": ["0x00B0D39C (restore on early-return route)", "0x00B0DDE8 (load 1/360)"] ,
            "local_definition_sites_on_route": [f"0x{pc:08X}" for pc in route if pc in local_d11_definitions],
            "first_d11_read_on_route": f"0x{route_d11_reads[0]:08X}" if route_d11_reads else None,
            "first_gate_compare_va": "0x00B1EF20",
            "conclusion": "This structural witness skips both local D11 definition sites and reads D11 at 0x00B1C264 before the event-148 compare; the method-entry register value has no resolved constant origin.",
        },
        "route_pcs": [f"0x{pc:08X}" for pc in route],
        "model_limit": "All conditional edges are treated as feasible and BL calls as returning. This is an instruction-level over-approximation, not proof the route's combined predicates are realizable; therefore it cannot assign the D11 compare's runtime value.",
    }


def main() -> None:
    source_hashes = verify_hashes()
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    person = PERSON_ISIL.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    root = ROOT_ISIL.read_text(encoding="utf-8")
    root_mainloop = ROOT_MAINLOOP_ISIL.read_text(encoding="utf-8")
    root_showsetlan = ROOT_SHOWSETLAN_ISIL.read_text(encoding="utf-8")
    unity_monobehaviour = UNITY_MONOBEHAVIOUR_ISIL.read_text(encoding="utf-8")
    history = HISTORY_ISIL.read_text(encoding="utf-8")
    resources = json.loads(RESOURCE_EXPORT.read_text(encoding="utf-8"))

    addday = method_body(person, "System.Void addday()")
    set_eventtime = method_body(person, "System.Void set_eventtime(System.Int32 value)")
    ctoday = method_body(root, "System.Void ctoday()")
    mainloop0 = method_body(root, "System.Void mainloop0()")
    mainloop_factory = method_body(root, "System.Collections.IEnumerator mainloop()")
    mainloop_move_next = method_body(root_mainloop, "System.Boolean MoveNext()")
    showsetlan_callback = method_body(root_showsetlan, "System.Void <showsetlan>b__0()")
    start_coroutine = method_body(
        unity_monobehaviour,
        "UnityEngine.Coroutine StartCoroutine(System.Collections.IEnumerator routine)",
    )
    start_coroutine_managed2 = method_body(
        unity_monobehaviour,
        "UnityEngine.Coroutine StartCoroutineManaged2(System.Collections.IEnumerator enumerator)",
    )
    addhistorya = method_body(root, "System.Void addhistorya(System.Int32[] list)")
    history_re = method_body(history, "System.String[] re(System.Int32[] list)")

    required_writer = (
        "0x00B1F518 MOVZ W9, 0x94",
        "0x00B1F528 LDUR W9, [X19 + 0x28]",
        "0x00B1F52C STR W9, [X1 + 0x28]",
        "0x00B1F538 LDR W8, [X20 + 0x28]",
        "0x00B1F53C STR W8, [X1 + 0x2C]",
        "0x00B1F548 BL 0xB452A4",
        "0x00B1F57C LDUR W9, [X19 + 0x28]",
        "0x00B1F58C LDR W8, [X20 + 0x28]",
        "0x00B1F59C BL 0xB452A4",
        "0x00B1F5C8 MOVZ W9, 0x94",
        "0x00B1F5D8 LDUR W9, [X19 + 0x28]",
        "0x00B1F5E8 LDR W8, [X20 + 0x28]",
        "0x00B1F5FC BL 0xB72B70",
    )
    if any(instruction not in addday for instruction in required_writer):
        raise ValueError("event-148 source/candidate writer payload changed")

    required_trigger_instructions = (
        "0x00B0DDE0 LDR D10, [X8 + 0x520]",
        "0x00B0DDE8 LDR D11, [X8 + 0x528]",
        "0x00B1EF18 BL 0x16E6848",
        "0x00B1EF20 FCMP D0, D11",
        "0x00B1EF24 B.PL 0xB1F1C0",
        "0x00B1F1C4 BL 0x16E6848",
        "0x00B1F1CC FCMP D0, D10",
        "0x00B1F1D0 B.PL 0xB1F3D4",
        "0x00B1F3D8 BL 0x16E6848",
        "0x00B1F3E0 FCMP D0, D10",
        "0x00B1F3E4 B.PL 0xB1F604",
    )
    if any(instruction not in addday for instruction in required_trigger_instructions):
        raise ValueError("event-148 trigger threshold instructions changed")
    if ("public int _eventtime; //Field offset: 0x15C" not in person_cs
        or "public int eventnum; //Field offset: 0x160" not in person_cs
        or "public bool _live; //Field offset: 0x60" not in person_cs
        or "public bool ispet; //Field offset: 0x78" not in person_cs
        or "public bool _guest; //Field offset: 0x158" not in person_cs
        or "public bool _fly; //Field offset: 0x68" not in person_cs):
        raise ValueError("person eventtime/eventnum field offsets changed")
    required_eventnum_dispatch = (
        "0x00B0D914 LDR W8, [X19 + 0x15C]",
        "0x00B0D918 SUBS W1, W8, 0x1",
        "0x00B0D91C B.LT 0xB0D37C",
        "0x00B0D938 BL 0xB402C4",
        "0x00B0D93C LDR W8, [X19 + 0x15C]",
        "0x00B0D944 B.GE 0xB0D37C",
        "0x00B0D948 LDR W8, [X19 + 0x160]",
        "0x00B0D94C SUB W9, W8, 0x22",
        "0x00B0D950 CMP W9, 0x91",
        "0x00B0D964 LDRH W11, [X8, X9, LSL #1]",
        "0x00B0D96C BR X10",
    )
    if any(instruction not in addday for instruction in required_eventnum_dispatch):
        raise ValueError("adday eventtime/eventnum dispatch changed")
    if "0x00B402C4 STR W1, [X0 + 0x15C]" not in set_eventtime:
        raise ValueError("person.set_eventtime store behavior changed")
    required_ctoday_calls = (
        "0x00BCEBA0 LDRB W8, [X21 + 0x78]",
        "0x00BCEBA4 TBNZ X8, 0x0, 0xBCEA74",
        "0x00BCEBA8 LDRB W8, [X21 + 0x158]",
        "0x00BCEBAC TBZ X8, 0x0, 0xBCEBD8",
        "0x00BCEBB0 LDRB W8, [X21 + 0x60]",
        "0x00BCEBB4 CMP W8, 0x1",
        "0x00BCEBB8 B.NE 0xBCEA80",
        "0x00BCEBD0 BL 0xB0CDA8",
    )
    if any(instruction not in ctoday for instruction in required_ctoday_calls):
        raise ValueError("root.ctoday adday caller gates changed")
    if re.search(r"\bD11\b", ctoday) or re.search(r"\bD11\b", mainloop0):
        raise ValueError("a known adday caller now references D11; inspect caller register flow")
    if "0x00C0BCD8 BL 0xBCD220" not in mainloop_move_next:
        raise ValueError("root mainloop coroutine no longer calls root.mainloop0 at the pinned site")
    if re.search(r"\bD11\b", mainloop_move_next):
        raise ValueError("root mainloop coroutine now references D11; inspect caller register flow")
    if ("0x00B4DCC0 STP" not in mainloop_factory
        or "Call <mainloop>d__332..ctor, X0, X1" not in mainloop_factory):
        raise ValueError("root.mainloop coroutine factory changed")
    if ("0x00BF3E34 BL 0xB4DCC0" not in showsetlan_callback
        or "0x00BF3E4C B 0x16EE078" not in showsetlan_callback
        or "Call root.mainloop, X0" not in showsetlan_callback
        or "Call MonoBehaviour.StartCoroutine, X0, X1" not in showsetlan_callback):
        raise ValueError("showsetlan coroutine ingress changed")
    if re.search(r"\bD11\b", mainloop_factory) or re.search(r"\bD11\b", showsetlan_callback):
        raise ValueError("coroutine ingress now references D11; inspect caller register flow")
    required_start_coroutine = (
        "0x016EE078 STP X22, X21, [X31 - 0x30]!",
        "0x016EE088 CBZ X1, 0x16EE110",
        "0x016EE0C4 LDR X2, [X21 + 0x8D0]",
        "0x016EE0E0 BR X2",
    )
    if any(instruction not in start_coroutine for instruction in required_start_coroutine):
        raise ValueError("Unity MonoBehaviour.StartCoroutine native wrapper changed")
    required_managed2 = (
        "0x016EE1A0 STP X22, X21, [X31 - 0x30]!",
        "0x016EE1B4 LDR X2, [X19 + 0x8D0]",
        "0x016EE1C8 BR X2",
    )
    if any(instruction not in start_coroutine_managed2 for instruction in required_managed2):
        raise ValueError("Unity MonoBehaviour.StartCoroutineManaged2 thunk changed")
    if re.search(r"\bD11\b", start_coroutine) or re.search(r"\bD11\b", start_coroutine_managed2):
        raise ValueError("Unity coroutine API wrapper now references D11; inspect scheduler entry flow")
    mainloop_factory_callers = []
    for candidate in ROOT_ISIL.parent.glob("*.txt"):
        for line_number, line in enumerate(candidate.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if "BL 0xB4DCC0" in line:
                mainloop_factory_callers.append({
                    "source": str(candidate.relative_to(PROJECT)),
                    "line": line_number,
                    "instruction": line.strip(),
                })
    if (len(mainloop_factory_callers) != 1
        or mainloop_factory_callers[0]["source"] != str(ROOT_SHOWSETLAN_ISIL.relative_to(PROJECT))):
        raise ValueError(f"root.mainloop direct-call census changed: {mainloop_factory_callers}")

    d10_page = adrp_target(binary, 0x00B0DDDC, 8)
    d10_word = read_word(binary, segments, 0x00B0DDE0)
    d10_va = d10_page + (((d10_word >> 10) & 0xFFF) * 8)
    d11_page = adrp_target(binary, 0x00B0DDE4, 8)
    d11_word = read_word(binary, segments, 0x00B0DDE8)
    d11_va = d11_page + (((d11_word >> 10) & 0xFFF) * 8)
    d10_value = struct.unpack_from("<d", binary, file_offset_for_va(segments, d10_va, 8))[0]
    d11_value = struct.unpack_from("<d", binary, file_offset_for_va(segments, d11_va, 8))[0]
    one_in_36000_value = struct.unpack_from(
        "<d", binary, file_offset_for_va(segments, 0x001A9A530, 8)
    )[0]
    if (d10_va != 0x001A9A520 or d11_va != 0x001A9A528
        or d10_value != 1 / 3600 or d11_value != 1 / 360
        or one_in_36000_value != 1 / 36000):
        raise ValueError("event-148 threshold literal mapping changed")

    d11_definitions = [
        line.strip() for line in addday.splitlines()
        if line.strip().startswith(("0x00B0DDE8 LDR D11,", "0x00B0D39C LDP D11,"))
    ]
    if d11_definitions != [
        "0x00B0D39C LDP D11, D10, [X31 + 0x10]",
        "0x00B0DDE8 LDR D11, [X8 + 0x528]",
    ]:
        raise ValueError("person.addday D11 definition census changed")
    d11_machine_instructions = [
        line.strip() for line in addday.splitlines()
        if line.strip().startswith("0x") and re.search(r"\bD11\b", line)
    ]
    if d11_machine_instructions != [
        "0x00B0CDAC STP D11, D10, [X31 + 0x10]",
        "0x00B0D39C LDP D11, D10, [X31 + 0x10]",
        "0x00B0DDE8 LDR D11, [X8 + 0x528]",
        "0x00B0DDEC FCSEL D1, D11, D10, NE",
        "0x00B0E1A0 FCSEL D8, D11, D10, NE",
        "0x00B1C264 FCSEL D1, D11, D10, NE",
        "0x00B1EF20 FCMP D0, D11",
    ]:
        raise ValueError("person.adday D11 machine-instruction census changed")
    trigger_cfg_audit = d11_cfg_route_audit(binary, segments, addday)
    eventnum_index = 93 - 0x22
    eventnum_entry_va = ADDAY_EVENTNUM_TABLE_VA + eventnum_index * 2
    eventnum_halfword = decode_halfword(binary, segments, eventnum_entry_va)
    eventnum_target = ADDAY_EVENTNUM_BRANCH_BASE_VA + (eventnum_halfword << 2)
    if (eventnum_target != 0x00B1B96C
        or trigger_cfg_audit.get("switch_eventnum_values_on_route") != [93]):
        raise ValueError("eventnum 93 table target no longer matches the CFG witness")
    if "0x00B72D1C BL 0xAD0C04" not in addhistorya:
        raise ValueError("root.addhistorya no longer forwards rows to history.re")
    if "0x00AD93E0 SUB W9, W8, 0x43" not in history_re:
        raise ValueError("history.re high-event dispatch range check changed")

    first_range_target = conditional_branch_target(binary, segments, 0x00AD93E8)
    table_va = add_target(binary, 0x00AE1B88, 9, adrp_target(binary, 0x00AE1B84, 9))
    branch_base = adr_target(binary, segments, 0x00AE1B8C)
    if (first_range_target != 0x00AE1B74
        or read_word(binary, segments, first_range_target) != 0xD2800014
        or table_va != SECOND_TABLE_VA
        or branch_base != SECOND_TABLE_BRANCH_BASE_VA):
        raise ValueError("history.re high-event table route changed")

    index = EVENT_ID - 0x88
    entry_va = table_va + index * 2
    halfword = decode_halfword(binary, segments, entry_va)
    target = branch_base + (halfword << 2)
    if target != EVENT_TARGET:
        raise ValueError(f"event 148 history.re target changed: {target:#x}")
    dispatch = {
        "index_after_sub_0x88": index,
        "entry_va": f"0x{entry_va:x}",
        "entry_halfword": f"0x{halfword:04x}",
        "branch_target_va": f"0x{target:x}",
        "basis": "hash-pinned raw ARM64 ADRP/ADD/ADR/LDRH/ADD/BR table decode",
    }

    allocation_helper = bl_target(binary, segments, 0x00AE3CD4)
    if read_word(binary, segments, 0x00AE3CD0) != 0x528000A1 or allocation_helper != 0x00A549C4:
        raise ValueError("event-148 formatter no longer allocates String[5]")
    stores = []
    for index, index_pc, call_pc in STORE_SITES:
        expected_index = 0xD2800001 if index == 0 else (0x52800001 | (index << 5))
        if read_word(binary, segments, index_pc) != expected_index:
            raise ValueError(f"event148 output slot {index} index changed at {index_pc:#x}")
        helper = bl_target(binary, segments, call_pc)
        if helper != 0x009465BC:
            raise ValueError(f"event148 output slot {index} store helper changed: {helper:#x}")
        stores.append({"index": index, "index_instruction_va": f"0x{index_pc:x}",
                       "store_call_va": f"0x{call_pc:x}", "store_helper_va": f"0x{helper:x}"})

    literal_sites = {
        "event0": (0x00AE3CFC, 0x00AE3D00, 8),
        "event1": (0x00AE3D40, 0x00AE3D44, 8),
        "name": (0x00AE3DA0, 0x00AE3DA4, 19),
        "eventt1480": (0x00AE3DD4, 0x00AE3DD8, 8),
        "eventt1481": (0x00AE3E48, 0x00AE3E4C, 8),
    }
    literal_bindings = {
        key: string_handle(binary, segments, metadata, *site)
        for key, site in literal_sites.items()
    }
    expected_literals = {
        "event0": "event0",
        "event1": "event1",
        "name": "name",
        "eventt1480": "eventt1480",
        "eventt1481": "eventt1481",
    }
    if {key: value["literal"] for key, value in literal_bindings.items()} != expected_literals:
        raise ValueError("event148 StringLiteral handles changed")

    expected_resource_text = {
        "eventt1480": "發現",
        "eventt1481": "多年來的溫柔小意都只是在將其當做替身，憤懣至極，怒而斬斷道侶契約",
    }
    if {key: resources.get(key) for key in expected_resource_text} != expected_resource_text:
        raise ValueError("event148 sect formatter resource text changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT148_WRITER_DISPATCH_FORMATTER_AND_THRESHOLD_AUDIT",
        "target": {"unityframework_sha256": source_hashes[str(UNITY)],
                   "metadata_sha256": source_hashes[str(METADATA)], "architecture": "arm64"},
        "source_hashes": source_hashes,
        "writer": {
            "method": "person.addday()",
            "receiver": "X19 (source person, initialized from incoming X0)",
            "candidate": "X20 (source.partner person record at the event tail)",
            "personal_history_rows": {
                "input_table_index": 4,
                "payload": [148, "source.id", "candidate.id"],
                "allocated_length": 4,
                "written_values": 3,
                "trailing_value": 0,
                "calls": [
                    {"va": "0x00B1F548", "target": "person.addhistory(System.Int32[]) ", "receiver": "source X19"},
                    {"va": "0x00B1F59C", "target": "person.addhistory(System.Int32[]) ", "receiver": "candidate X20"},
                ],
            },
            "sect_history_row": {
                "input_table_index": 3,
                "payload": [148, "source.id", "candidate.id"],
                "allocated_length": 3,
                "addhistorya_call_va": "0x00B1F5FC",
            },
            "forwarder": {"method": "root.addhistorya(System.Int32[] list)",
                          "history_re_call_va": "0x00B72D1C"},
        },
        "dispatch": {
            "first_range_branch_target": f"0x{first_range_target:x}",
            "second_table_va": f"0x{table_va:x}",
            "second_table_index_expression": "eventId - 0x88",
            "second_table_branch_base_va": f"0x{branch_base:x}",
            "event148": dispatch,
        },
        "formatter": {
            "branch_target_va": f"0x{target:x}",
            "input_shape": "[148, sourcePersonId, candidatePersonId]",
            "output_segment_count": 5,
            "output_slots": [
                ["event0", "root.ints['year'].ToString()", "event1"],
                ["name{list[1]}", "sourcePersonId"],
                ["eventt1480"],
                ["name{list[2]}", "candidatePersonId"],
                ["eventt1481"],
            ],
            "output_store_slots": stores,
            "literal_bindings": literal_bindings,
            "resource_text": expected_resource_text,
            "year_source": "root.ints['year']; the formatter constructs event0 + year.ToString() + event1",
        },
        "trigger_threshold_audit": {
            "method": "person.addday()",
            "eventnum_dispatch": {
                "field": "person.eventnum",
                "field_offset": "0x160",
                "field_source_sha256": source_hashes[str(PERSON_CS.relative_to(PROJECT))],
                "load_va": "0x00B0D948",
                "dispatch_index_expression": "eventnum - 0x22",
                "case_value_on_over_approx_route": 93,
                "table_entry_va": f"0x{eventnum_entry_va:08X}",
                "table_entry_halfword": f"0x{eventnum_halfword:04X}",
                "branch_target_va": f"0x{eventnum_target:08X}",
                "eventtime_field_offset": "0x15C",
                "eventtime_route_consistency": "The witness takes eventtime>=1, calls set_eventtime(eventtime-1), then continues only when the stored eventtime<1; integer state makes the local constraints consistent at eventtime=1.",
            "person_state_predicates_on_witness": [
                {"field": "_live", "constraint": "true", "branch_va": "0x00B0D0D4"},
                {"field": "_guest", "constraint": "true", "branch_va": "0x00B0D3AC"},
                {"field": "_fly", "constraint": "not true", "branch_va": "0x00B0D368"},
                {"field": "_eventtime", "constraint": "1 before decrement", "branch_sites": ["0x00B0D91C", "0x00B0D944"]},
                {"field": "eventnum", "constraint": "93 at dispatch", "load_va": "0x00B0D948"},
            ],
            },
            "known_caller_context": {
                "method": "root.ctoday()",
                "person_adday_call_sites": ["0x00BCEBD0", "0x00BCEE24"],
                "guest_live_path": "At 0x00BCEBA8..0x00BCEBD0, a non-pet guest with live==1 reaches person.adday; field offsets are pinned in person.cs.",
                "caller_register_census": "root.ctoday(), root.mainloop0(), root.<mainloop>d__332.MoveNext(), root.mainloop() factory, and the sole direct caller <showsetlan>b__0() contain no D11 operand. The callback creates the IEnumerator and hands it to MonoBehaviour.StartCoroutine, whose wrapper tail-dispatches through StartCoroutineManaged2; whether the first MoveNext is synchronous or deferred remains unknown.",
                "coroutine_ingress": {
                    "direct_factory_call_census": mainloop_factory_callers,
                    "factory_method": "root.mainloop()",
                    "factory_source_sha256": source_hashes[str(ROOT_ISIL.relative_to(PROJECT))],
                    "factory_va": "0x00B4DCC0",
                    "enumerator_constructor": "<mainloop>d__332..ctor",
                    "ingress_method": "root.<showsetlan>b__0()",
                    "ingress_source_sha256": source_hashes[str(ROOT_SHOWSETLAN_ISIL.relative_to(PROJECT))],
                    "factory_call_va": "0x00BF3E34",
                    "start_coroutine_call_va": "0x00BF3E4C",
                    "start_coroutine_semantic_call": "MonoBehaviour.StartCoroutine(IEnumerator)",
                    "start_coroutine_target_va": "0x016EE078",
                    "d11_operand_present_before_scheduler": False,
                    "unity_coroutine_api": {
                        "source_isil_sha256": source_hashes[str(UNITY_MONOBEHAVIOUR_ISIL.relative_to(PROJECT))],
                        "source_cs_sha256": source_hashes[str(UNITY_MONOBEHAVIOUR_CS.relative_to(PROJECT))],
                        "start_coroutine_method": "UnityEngine.CoreModule.MonoBehaviour.StartCoroutine(IEnumerator)",
                        "start_coroutine_method_va": "0x016EE078",
                        "routine_null_check_va": "0x016EE088",
                        "resolved_function_pointer_slot_va": "0x009578D0",
                        "tail_dispatch_va": "0x016EE0E0",
                        "managed2_thunk": "MonoBehaviour.StartCoroutineManaged2(IEnumerator)",
                        "managed2_thunk_va": "0x016EE1A0",
                        "managed2_function_pointer_load_va": "0x016EE1B4",
                        "managed2_tail_dispatch_va": "0x016EE1C8",
                        "d11_operand_in_api_and_thunk": False,
                        "execution_timing": "Whether StartCoroutineManaged2 invokes the IEnumerator.MoveNext synchronously or defers its first call is not established by the pinned managed wrappers.",
                    },
                    "scheduler_move_next_boundary": "The coroutine is handed to Unity through the hash-pinned StartCoroutine/StartCoroutineManaged2 function-pointer boundary. The engine-side MoveNext scheduling time and entry D11 remain unresolved.",
                },
                "coroutine_caller": {
                    "method": "root+<mainloop>d__332.MoveNext()",
                    "source_sha256": source_hashes[str(ROOT_MAINLOOP_ISIL.relative_to(PROJECT))],
                    "call_va": "0x00C0BCD8",
                    "target_va": "0x00BCD220",
                    "target_method": "root.mainloop0()",
                    "d11_operand_present": False,
                },
            },
            "first_gate": {
                "call_va": "0x00B1EF18",
                "compare_va": "0x00B1EF20",
                "compared_register": "D11",
                "direct_constant_load": {
                    "load_va": "0x00B0DDE8",
                    "effective_data_va": f"0x{d11_va:08X}",
                    "value": d11_value,
                    "fraction": "1/360",
                },
                "one_in_36000_literal": {
                    "data_va": "0x001A9A530",
                    "value": one_in_36000_value,
                    "fraction": "1/36000",
                    "directly_loaded_into_d11_at_first_gate": False,
                },
                "callsite_threshold_status": "UNRESOLVED_PATH_SPECIFIC_D11_REACHING_DEFINITION",
                "cfg_route_audit": trigger_cfg_audit,
                "reason": "The pinned local D11 load is 1/360, while the earlier 1/36000 claim attributes the D10 load at 0x00B0DDE0 to D11. A conservative instruction-CFG route through eventnum-table case 93 reaches 0x00B1EF18 without that load, but its branch predicates are not proven realizable; a route-complete reaching-definition result is unavailable.",
            },
            "first_1_over_3600_gate": {
                "call_va": "0x00B1F1C4",
                "compare_va": "0x00B1F1CC",
                "register": "D10",
                "loaded_fraction": "1/3600",
                "branch_va": "0x00B1F1D0",
                "miss_target_va": "0x00B1F3D4",
            },
            "shared_second_1_over_3600_gate": {
                "call_va": "0x00B1F3D8",
                "compare_va": "0x00B1F3E0",
                "register": "D10",
                "loaded_fraction": "1/3600",
                "miss_target_va": "0x00B1F604",
            },
            "interpretation": "The D11 compare is not assigned a universal probability until its route-specific reaching definition is proven. This audit does not add or consume simulation RNG draws.",
        },
        "limitations": [
            "The analyzer pins static writer, dispatch, StringLiteral handles and output order; it does not execute the original app.",
            "Original chronicle wrapping/layout and controlled runtime comparison remain unverified.",
            "This formatter result does not establish the complete person.adday event-148 eligibility conditions or Unity RNG order.",
            "The 0x00B1EF20 D11 threshold remains path-dependent/unknown; a conservative over-approximation contains a route that skips the local D11 load, and the prior 1/36000 attribution is not accepted as resolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    correct_prompt_report_threshold(trigger_cfg_audit)
    print("PASS: event148 writer, dispatch, formatter, resources and trigger-literal mapping pinned")
    print("LIMIT: first D11 compare remains path-specific/unresolved; adday RNG order and original-app layout remain unverified")


if __name__ == "__main__":
    main()
