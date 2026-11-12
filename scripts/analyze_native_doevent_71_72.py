#!/usr/bin/env python3
"""Verify hash-pinned leave-event 69/70/71 and root.doevent 71/72 behavior."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import file_offset_for_va, macho_segments

PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-doevent-71-72-analysis.json"
AUTORECRUITMENT_REPORT = PROJECT / "research/evidence/native-autorecruitment-analysis.json"
FOCUS_DIR = PROJECT / ".research-cache/rea-focus"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "autorecruitment_report": "2060d02eb1f3a660cc522c62b95b99782010809aeb9c16a7c2147c8bda0e2d29",
}

FOCUS_SLICES = {
    "event71-adday-call-window.bin": {
        "address": 0x00B131D4,
        "sha256": "66a64c710996e0b6c2ba997c83f268fc87b19688066d3ee2adb264e1140551fd",
    },
    "event71-person-leaveevent.bin": {
        "address": 0x00B46F24,
        "sha256": "7f19501624c8cbbd67104a1c2bd9111914e3969a80fb12b5b3b0bd0d3f2c1032",
        "evidence_file": "event71-person-leaveevent-evidence.json",
        "evidence_id": "ev_81c3f9ddfc3dfc819c076bad0293ca6feeccb3796efd078f48285657e97fc5ce",
        "procedure": "0xB46F24",
        "operation": "procedure_pseudo_code",
    },
    "event71-root-creatperson.bin": {
        "address": 0x00B55A30,
        "sha256": "07f2d718f278585d7560da846b48273e30a7754c037327c91fb0b794537572c6",
        "evidence_file": "event71-root-creatperson-evidence.json",
        "evidence_id": "ev_43660db2cdc8da46f46e24157794cc88a3939c4a5b28c8027b744f16292e106e",
        "procedure": "0xB55A30",
        "operation": "analyze_function",
    },
    "event71-root-doevent.bin": {
        "address": 0x00BD6540,
        "sha256": "6f1577d77771d2f79cae5a44f7be54119fb8134d994a47d8689abd7ea1d92fe6",
        "evidence_file": "event71-doevent-evidence.json",
        "evidence_id": "ev_856daab38e44ae4ae46ef4bc32008d091f292d9df071d9bd8efec75ec508299f",
        "procedure": "0xBD6540",
        "operation": "analyze_function",
    },
    "event71-root-leaveevent.bin": {
        "address": 0x00BDAB5C,
        "sha256": "a616961ce8940737fdb5c4271341ae7759b478202205c7c1eee627b58ff591e3",
        "evidence_file": "event71-root-leaveevent-evidence.json",
        "evidence_id": "ev_3909ec0a46c1a24af1384c4340f27cb04591a2ba4bdb9b56a00dbe8cef326af2",
        "procedure": "0xBDAB5C",
        "operation": "procedure_pseudo_code",
    },
}

LEAVE_LIFECYCLE_INSTRUCTIONS = {
    # person.adday protection failure, state writes, and root.leaveevent call.
    0x00B106C0: 0x9403118E, 0x00B106C4: 0x36015AE0,
    0x00B1322C: 0x9400AFA5, 0x00B1323C: 0x9400B410,
    0x00B1324C: 0x9400B424, 0x00B1327C: 0x94031E38,
    # root.ctoday's non-guest/not-flying dead-or-leaving dispatch.
    0x00BCEBA0: 0x3941E2A8, 0x00BCEBA8: 0x394562A8,
    0x00BCEBD8: 0x3941A2A8, 0x00BCEBE0: 0x394182A9,
    0x00BCEBE4: 0x3944DAA8, 0x00BCEC9C: 0x97FDE0A2,
    # person.leaveevent's countdown, event dispatch, child creation, and event-69 writes.
    0x00B47078: 0xB9415E69, 0x00B47084: 0xB9416268,
    0x00B47098: 0x3900426A, 0x00B47144: 0x54002CC0,
    0x00B4714C: 0x540040E0, 0x00B47154: 0x5400A1C1,
    0x00B471B4: 0xB9416668, 0x00B47248: 0x940039FA,
    0x00B476E8: 0x97FFDE76, 0x00B476EC: 0x3904DA7F,
    0x00B476F4: 0x5100C908, 0x00B476FC: 0x39004274,
    0x00B47580: 0x94000493,
    # event-70 persons0 scan, candidate gates, random threshold and effects.
    0x00B47BC4: 0x9400AAFB, 0x00B47C54: 0x6B09011F,
    0x00B47CEC: 0x9406EB00, 0x00B47CF8: 0x71000D1F,
    0x00B47CFC: 0x54FFE708, 0x00B47D00: 0x7100091F,
    0x00B47D04: 0x54FFE6C0, 0x00B47D0C: 0x942E7ACF,
    0x00B47D1C: 0x1E212000, 0x00B47D2C: 0x97F7FA7E,
    0x00B47D38: 0x97F7FAA2, 0x00B47D50: 0x97FFDCDC,
    0x00B47D54: 0x3904DA7F, 0x00B47D58: 0x39004275,
    0x00B47D60: 0x94000219, 0x00B47D64: 0xB9413A68,
    0x00B47D68: 0x11002908, 0x00B47D6C: 0xB9013A68,
    0x00B47D70: 0x39004275, 0x00B47D80: 0x52800081,
    0x00B47DA0: 0xB9002429, 0x00B47DAC: 0xB9002834,
    0x00B47DBC: 0xB9002C28, 0x00B47DC4: 0x97FFF538,
    0x00B47DE8: 0x52800061, 0x00B47E04: 0xB9002029,
    0x00B47E10: 0xB9002434, 0x00B47E1C: 0xB8428268,
    0x00B47E24: 0xB5003895, 0x00B48534: 0xAA1503E0,
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    offset = file_offset_for_va(segments, address, 4)
    return struct.unpack_from("<I", binary, offset)[0]


def bl_target(address: int, instruction: int) -> int:
    if instruction & 0xFC000000 != 0x94000000:
        raise ValueError(f"expected BL at {address:#x}, got {instruction:#010x}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def adrp_target(address: int, instruction: int, register: int) -> int:
    if instruction & 0x9F000000 != 0x90000000 or instruction & 31 != register:
        raise ValueError(f"expected ADRP X{register} at {address:#x}, got {instruction:#010x}")
    immediate = (((instruction >> 5) & 0x7FFFF) << 2) | ((instruction >> 29) & 3)
    if immediate & (1 << 20):
        immediate -= 1 << 21
    return (address & ~0xFFF) + (immediate << 12)


def verify_focus_slices(binary: bytes, segments: list[tuple[int, int, int, str]]) -> dict[str, dict[str, object]]:
    verified: dict[str, dict[str, object]] = {}
    for name, expected in FOCUS_SLICES.items():
        path = FOCUS_DIR / name
        raw = path.read_bytes()
        observed_digest = digest(raw)
        if observed_digest != expected["sha256"]:
            raise ValueError(f"focused slice hash changed: {name} {observed_digest}")
        offset = file_offset_for_va(segments, int(expected["address"]), len(raw))
        if binary[offset:offset + len(raw)] != raw:
            raise ValueError(f"focused slice no longer matches shipped binary: {name}")
        item: dict[str, object] = {
            "file": name,
            "address": hex(int(expected["address"])),
            "size": len(raw),
            "file_offset": offset,
            "sha256": observed_digest,
            "matches_shipped_binary": True,
        }
        if "evidence_file" in expected:
            evidence = json.loads((FOCUS_DIR / str(expected["evidence_file"])).read_text(encoding="utf-8"))
            artifact_hashes = [artifact.get("digest", {}).get("sha256") for artifact in evidence.get("artifacts", [])]
            if observed_digest not in artifact_hashes:
                raise ValueError(f"REA artifact digest does not match slice: {name}")
            record = next((record for record in evidence.get("records", [])
                           if record.get("evidence_id") == expected["evidence_id"]
                           and record.get("operation") == expected["operation"]
                           and record.get("parameters", {}).get("procedure", "").lower()
                           == str(expected["procedure"]).lower()), None)
            if record is None:
                raise ValueError(f"REA evidence record missing or changed: {name}")
            item["rea_evidence_file"] = str(expected["evidence_file"])
            item["rea_evidence_id"] = str(expected["evidence_id"])
        verified[name] = item
    return verified


def main() -> None:
    binary = UNITY.read_bytes()
    root_dump = ROOT_DUMP.read_bytes()
    person_dump = PERSON_DUMP.read_bytes()
    resource_bytes = RESOURCE_EXPORT.read_bytes()
    autorecruitment_bytes = AUTORECRUITMENT_REPORT.read_bytes()
    observed_hashes = {
        "unityframework": digest(binary),
        "root.txt": digest(root_dump),
        "person.txt": digest(person_dump),
        "resources": digest(resource_bytes),
        "autorecruitment_report": digest(autorecruitment_bytes),
    }
    if observed_hashes != EXPECTED_HASHES:
        raise ValueError(f"pinned source hash changed: {observed_hashes}")
    segments = macho_segments(binary)
    instructions = {
        # root.doevent dispatch and event-71 accepted path
        0x00BD65EC: 0x71011D3F, 0x00BD65F0: 0x540125E1,
        0x00BD6650: 0x3904F11F, 0x00BD6690: 0x3904F11F,
        0x00BD66D8: 0x97FDA6F5, 0x00BD6720: 0x97FDA6E3,
        0x00BD6768: 0x97FDA256, 0x00BD67B0: 0x97FDA244,
        0x00BD67F8: 0x97FDA6A1, 0x00BD6840: 0x97FDA68F,
        0x00BD6894: 0x97FDD58D, 0x00BD68D8: 0x97FDC73B,
        0x00BD691C: 0x97FDC72A, 0x00BD6928: 0x97FE7092,
        # event-71 acceptance writes personal event 71 and child event 87
        0x00BD6948: 0xB9402688, 0x00BD6950: 0xB9000FE8,
        0x00BD695C: 0x9403A648, 0x00BD698C: 0x528008E9,
        0x00BD6990: 0xB9002429, 0x00BD69A8: 0xB940268A,
        0x00BD69AC: 0xB900282A, 0x00BD69C0: 0xB9402A88,
        0x00BD69C4: 0xB9002C28, 0x00BD69D4: 0x97FDBA34,
        0x00BD69F4: 0xB9402A88, 0x00BD6A08: 0x9403A61D,
        0x00BD6A30: 0x52800AE9, 0x00BD6A34: 0xB9002429,
        0x00BD6A40: 0x52800049, 0x00BD6A44: 0xB9002829,
        0x00BD8A94: 0xB9402A88, 0x00BD8A98: 0xB9002C28,
        0x00BD8AA8: 0x97FDB1FF,
        # event 72 dispatch, threshold, and both outcomes
        0x00BD6F00: word(binary, segments, 0x00BD6F00),
        0x00BD6F04: word(binary, segments, 0x00BD6F04),
        0x00BD78BC: 0xD0007369, 0x00BD78C0: 0xFD45B921,
        0x00BD78C4: 0x1E612000, 0x00BD78C8: 0x54007005,
        0x00BD7918: 0x3904F11F, 0x00BD7960: 0x97FD9DD8,
        0x00BD79A8: 0x97FD9E9F, 0x00BD79F0: 0x97FDA22F,
        0x00BD7A38: 0x97FD9E7F, 0x00BD7A74: 0x97FEB82D,
        0x00BD7A80: 0x97FE6C3C, 0x00BD86C8: 0x35000068,
        0x00BD871C: 0x97FD9A69, 0x00BD8764: 0x97FD9EC6,
        0x00BD8770: 0x97FE6900,
        # root.dayevent builds separate event-71 and event-72 answer payloads
        0x00B93CC4: 0x528008E9, 0x00B93CC8: 0xB90022A9,
        0x00B93D08: 0x52800909, 0x00B93D0C: 0xB90020A9,
        # Both callbacks enter showaskwhitname, which starts root.autoselect.
        0x00B93D4C: 0x94010824, 0x00BD63D8: 0x94001A05,
    }
    observed_words = {address: word(binary, segments, address) for address in instructions}
    if observed_words != instructions:
        changed = {hex(a): (hex(instructions[a]), hex(observed_words[a]))
                   for a in instructions if instructions[a] != observed_words[a]}
        raise ValueError(f"ARM64 instruction anchors changed: {changed}")

    leave_lifecycle_words = {
        address: word(binary, segments, address) for address in LEAVE_LIFECYCLE_INSTRUCTIONS
    }
    if leave_lifecycle_words != LEAVE_LIFECYCLE_INSTRUCTIONS:
        changed = {hex(a): (hex(LEAVE_LIFECYCLE_INSTRUCTIONS[a]), hex(leave_lifecycle_words[a]))
                   for a in LEAVE_LIFECYCLE_INSTRUCTIONS
                   if LEAVE_LIFECYCLE_INSTRUCTIONS[a] != leave_lifecycle_words[a]}
        raise ValueError(f"leave-event lifecycle instruction anchors changed: {changed}")
    focused_slices = verify_focus_slices(binary, segments)

    # ADRP X9 + LDR D1,[X9,#imm] resolves the exact binary64 threshold used
    # before the event-72 callback's guest-versus-departure split.
    page = adrp_target(0x00BD78BC, observed_words[0x00BD78BC], 9)
    ldr = observed_words[0x00BD78C0]
    if ldr & 0xFFC00000 != 0xFD400000 or ((ldr >> 5) & 31) != 9:
        raise ValueError(f"expected LDR D1,[X9,#imm] at 0xBD78C0, got {ldr:#010x}")
    threshold_address = page + (((ldr >> 10) & 0xFFF) * 8)
    threshold_offset = file_offset_for_va(segments, threshold_address, 8)
    threshold_bytes = binary[threshold_offset:threshold_offset + 8]
    threshold = struct.unpack("<d", threshold_bytes)[0]
    if threshold != 0.2:
        raise ValueError(f"event-72 threshold changed: {threshold!r}")

    resources = json.loads(resource_bytes.decode("utf-8"))
    wanted_resources = {
        "eventt710": resources.get("eventt710"),
        "eventt711": resources.get("eventt711"),
        "eventt720": resources.get("eventt720"),
    }
    expected_resources = {
        "eventt710": "失踪多年之後，突然回到了宗門並產下一子",
        "eventt711": "，是否將其收入門下？",
        "eventt720": "。見師門不肯接受自己的孩子，黯然帶孩子離去，從此不知所蹤",
    }
    if wanted_resources != expected_resources:
        raise ValueError(f"localized event text changed: {wanted_resources}")

    def calls(pcs: list[int]) -> dict[str, str]:
        return {hex(pc): hex(bl_target(pc, observed_words[pc])) for pc in pcs}

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_STATIC_LEAVE_EVENTS_69_70_71_AND_CALLBACKS",
        "target": {
            "application": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "authority": "shipped UnityFramework ARM64 bytes plus hash-pinned Cpp2IL ISIL and localized resources",
            "unityframework_sha256": observed_hashes["unityframework"],
        },
        "source_hashes": observed_hashes,
        "leave_event_lifecycle": {
            "confidence": "hash-pinned static evidence; callsite slices independently matched to the shipped binary",
            "focused_slices": focused_slices,
            "instruction_anchors": {hex(address): hex(value)
                                     for address, value in leave_lifecycle_words.items()},
            "observed_entry": {
                "season_dispatch": {
                    "method": "root.ctoday()",
                    "guards": [
                        "person is not a pet",
                        "person is not a guest",
                        "person is not flying",
                        "person is not live OR person.leave is true",
                    ],
                    "person_leaveevent_call": "0x00BCEC9C -> 0x00B46F24",
                },
                "protection_failure_route": {
                    "method": "person.adday()",
                    "checkprot_call": "0x00B106C0 -> 0x00BD4CF8",
                    "failure_branch": "0x00B106C4 -> 0x00B13220",
                    "known_writes": [
                        {"address": "0x00B1322C", "call": "person.set_live(false)", "target": "0x00B3F0C0"},
                        {"address": "0x00B1323C", "call": "person.set_leave(true)", "target": "0x00B4027C"},
                        {"address": "0x00B1324C", "call": "person.set_partner0(sourceId)", "target": "0x00B402DC"},
                        {"address": "0x00B1327C", "call": "root.leaveevent(0, person)", "target": "0x00BDAB5C"},
                    ],
                },
            },
            "root_leaveevent_type_0": {
                "random_value_call": "0x00BDABBC",
                "event_71_gate": {
                    "random_value_lt": 0.5,
                    "sex_code": 4,
                    "apprentices_below_level_cap": "person.get_apprentice() < dns.peoples[person._level_l]",
                    "event_time_range": {"min_inclusive": 360, "max_exclusive": 7200},
                    "event_id": 71,
                },
                "fallback": [
                    {"random_value_lt": 0.6, "event_id": 69, "includes_failed_event_71_gate": True},
                    {"random_value_interval": {"min_inclusive": 0.6, "max_exclusive": 0.9}, "event_id": 70},
                    {"random_value_ge": 0.9, "effect": "eventTime=0; no new event ID write"},
                ],
            },
            "person_leaveevent": {
                "timer": "requires eventTime >= 1; sets native onchange byte at +0x10; subtracts exactly one before expiry dispatch",
                "event_69_expiry": ["live=true", "leave=false", "feel-=50", "nativeOnChange=true"],
                "event_70_expiry": {
                    "candidate_source": {
                        "collection": "dns.persons0 xun-start snapshot",
                        "evidence_report": str(AUTORECRUITMENT_REPORT.relative_to(PROJECT)),
                        "evidence_report_sha256": observed_hashes["autorecruitment_report"],
                        "recheck": "root.checklive(candidateId) before level/relationship gates",
                    },
                    "candidate_gates_in_order": [
                        "normalize candidate._job: identity below 10, integer division by 10 through 99, and division by 100 from 100",
                        "root.checklive(candidateId) is true",
                        "candidate._level_l >= source._level_l",
                        "source.enemy.Contains(candidateId) is false",
                        "normalized job group is 0 or 2",
                    ],
                    "random_gate": {
                        "call": "0x00B47D0C",
                        "comparison": "UnityEngine.Random.value < 0.3",
                        "threshold_float32": 0.3,
                        "comparison_instruction": "0x00B47D1C",
                    },
                    "success_effects": [
                        "person.set_live(true)", "_leave=false", "onchange=true",
                        "person.itemtohome()", "_feel += 10", "onchange=true",
                    ],
                    "history": {
                        "personal_input_payload": [0, 70, "candidateId", "sourceId"],
                        "sect_payload": [70, "candidateId", "sourceId"],
                        "personal_addhistory_call": "0x00B47DC4",
                        "sect_root_addhistorya_call": "0x00B4853C",
                    },
                    "instruction_anchors": {
                        "candidate_live_recheck_call": "0x00B47BC4",
                        "native_level_comparison": "0x00B47C54",
                        "enemy_list_contains_call": "0x00B47CEC",
                        "job_group_gates": ["0x00B47CF8", "0x00B47CFC", "0x00B47D00", "0x00B47D04"],
                        "return_and_feel_writes": ["0x00B47D50", "0x00B47D54", "0x00B47D58", "0x00B47D60", "0x00B47D64", "0x00B47D68", "0x00B47D6C", "0x00B47D70"],
                    },
                    "implementation_boundary": [
                        "Dictionary iteration order and Unity global random-stream parity are not runtime-verified.",
                        "itemtohome is partial when prototype equipment slots or item ownership are unknown.",
                        "History year and rendered text remain partial.",
                    ],
                },
                "event_71_expiry": {
                    "known_gates": ["event 71", "eventTime reaches 0", "sex code 4", "apprentice count below level cap", "partner0 exists"],
                    "child_creation_call": "0x00B47248 -> root.creatperson(sexCode, 1)",
                    "known_child_writes": [
                        "age=0", "fami=-1", "level_l=0", "level_s=0", "guest=true",
                        "Random.value < 0.2 adds tag 16", "motherId=sourceId",
                        "source.partner0=-1", "source.onevent=true", "child.onevent=true", "child.live=false",
                    ],
                },
            },
            "implementation_boundary": [
                "The root.creatperson random draw sequence and secondary generated fields are partial.",
                "Event-71 personal-history tail remains unmapped; event-70 scan logic is mapped but iteration and Unity RNG parity remain partial.",
                "Static control flow does not prove timing against a live original-app save.",
            ],
        },
        "choice_callbacks": {
            "method": "root.dayevent()",
            "yes_payload": {"event_id": 71, "roles": ["sourceId", "childId"],
                            "allocation_and_write": ["0x00B93CB4", "0x00B93CC4", "0x00B93CD4", "0x00B93CE4"]},
            "no_payload": {"event_id": 72, "roles": ["sourceId", "childId"],
                           "allocation_and_write": ["0x00B93CEC", "0x00B93D08", "0x00B93D18", "0x00B93D28"]},
            "prompt_route": {
                "shared_handler": "root.showaskwhitname",
                "dayevent_callsite": "0x00B93D4C",
                "dayevent_call_target": "0x00BD5DDC",
                "autoselect_factory": "root.autoselect",
                "autoselect_callsite": "0x00BD63D8",
                "autoselect_call_target": "0x00BDCBEC",
                "autoselect_mode_source": "root.sf[\"autoselect\"]",
                "autoselect_behavior": {
                    "mode_1": "invoke the no callback immediately",
                    "mode_0": "wait 60 seconds, then invoke the no callback",
                },
                "basis": "The root.dayevent and root.showaskwhitname ISIL bodies are hash-pinned; both call edges are checked against raw ARM64 words.",
            },
            "localized_prompt_candidates": wanted_resources,
            "prompt_assembly_status": "resource IDs and callback IDs are verified; exact runtime string concatenation and line wrapping are unverified",
        },
        "event_71_accept": {
            "dispatch": {"compare": "0x00BD65EC", "branch": "0x00BD65F0", "body": "0x00BD65F4"},
            "known_effects": [
                "resolve temp[2] and temp[1], clearing each person's onevent byte at +0x13C",
                "set guest=false on temp[2] then temp[1]",
                "set live=true on temp[2] then temp[1]",
                "set leave=false on temp[2] then temp[1]",
                "call person.setmaster(temp[1]) on the person resolved from temp[2]",
                "call person.itemtohome on temp[1] and temp[2]",
                "call root.addhistorya with the original event-71 payload",
            ],
            "personal_history_writers": {
                "event_71": {
                    "owner_person_id": "callback source person ID (param[1])",
                    "addhistory_call_site": "0x00BD69D4",
                    "payload_after_year_prefix": [71, "source person ID", "child person ID"],
                },
                "event_87": {
                    "owner_person_id": "callback child person ID (param[2])",
                    "addhistory_call_site": "0x00BD8AA8",
                    "payload_after_year_prefix": [87, 2, "source person ID"],
                    "formatter_status": "unresolved",
                },
            },
            "call_targets": calls([0x00BD66D8, 0x00BD6720, 0x00BD6768, 0x00BD67B0,
                                   0x00BD67F8, 0x00BD6840, 0x00BD6894, 0x00BD68D8,
                                   0x00BD691C, 0x00BD6928]),
            "personal_history_writer_basis": "Exact field stores and person.addhistory ARM64 callsites are also reconstructed in native-event71-personal-history-analysis.json.",
        },
        "event_72_decline": {
            "dispatch": {"compare": "0x00BD6F00", "branch": "0x00BD6F04", "body": "0x00BD78A0"},
            "random_gate": {
                "random_value_call": "0x00BD78A4",
                "comparison": "Random.value < binary64 threshold enters guest continuation; greater/equal follows departure continuation",
                "threshold": threshold,
                "threshold_address": hex(threshold_address),
                "threshold_file_offset": threshold_offset,
                "threshold_bytes_little_endian": threshold_bytes.hex(),
                "threshold_type": "IEEE-754 binary64",
                "taken_when": "Random.value < 0.2",
            },
            "guest_continuation": {
                "known_effects": [
                    "resolve temp[1] and clear its onevent byte at +0x13C",
                    "set temp[1] live=true and family=7",
                    "set temp[1] guest=true and add tag 15",
                    "call root.guestevent(temp[1]) then root.addhistorya(original event-72 payload)",
                ],
                "call_targets": calls([0x00BD7960, 0x00BD79A8, 0x00BD79F0, 0x00BD7A38,
                                       0x00BD7A74, 0x00BD7A80]),
            },
            "departure_continuation": {
                "known_effects": [
                    "resolve temp[1] and set live=false",
                    "set leave=true",
                    "call root.addhistorya(original event-72 payload)",
                ],
                "call_targets": calls([0x00BD871C, 0x00BD8764, 0x00BD8770]),
            },
            "shared_tail_after_both_outcomes": "not fully decoded",
        },
        "limitations": [
            "The person.adday protection-failure route is verified as one event-71 producer; other callsites and runtime trigger coverage are not claimed exhaustive.",
            "The root.creatperson random draw sequence, secondary generated-child fields, and Unity random-stream parity remain unresolved.",
            "This report verifies static branch behavior only; event history formatting and original-app runtime behavior are not observed here.",
            "Event-70 scan/effects and the local event-71 queue/callback are implemented partially with their unresolved boundaries shown.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "output": str(OUTPUT.relative_to(PROJECT)),
                      "threshold": threshold, "threshold_address": hex(threshold_address),
                      "event_71_calls": len(report["event_71_accept"]["call_targets"]),
                      "event_72_calls": len(report["event_72_decline"]["guest_continuation"]["call_targets"])
                      + len(report["event_72_decline"]["departure_continuation"]["call_targets"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
