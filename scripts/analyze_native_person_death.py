#!/usr/bin/env python3
"""Validate pinned death-path evidence for lvup, person.dead, reladead, and deadfly."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from decode_native_calendar import metadata_literal
from decode_native_checkprot import decode_usage_handle, resolve_generic_inst, resolve_method_ref
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-person-death-analysis.json"
TARGET = {
    "app": "/Applications/建立门派.app",
    "version": "1.368 build 4",
    "unityframework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "architecture": "arm64",
}

EVIDENCE = {
    "person_dead": {
        "path": PROJECT / "research/evidence/native-person-dead-ghidra-evidence.json",
        "file_sha256": "4ce27f7ff172d5f479a0b1c2542bdb7759ef8a928883fd7e082b9a2e155cd897",
        "target_sha256": "11f606b6fd3abf3c851c64c9c4c8d92b357b6b7a37064e0b321fac93737e3b73",
        "entry": "0xb45484",
        "length": 1852,
        "evidence_id": "ev_599719d2311cef30cf5e5afb977bd8ba19b895f641342c9f896aeed0ce75c470",
    },
    "person_reladead": {
        "path": PROJECT / "research/evidence/native-person-reladead-ghidra-evidence.json",
        "file_sha256": "faf96b5b76288d648d5eabcead584d93b6838ef791bd26adb6a748d4af6d771d",
        "target_sha256": "fad547f33ab53a264484e9b60269cc620af1872998b66fb2d6cf6a0462ce02d4",
        "entry": "0xb4bb5c",
        "length": 876,
        "evidence_id": "ev_351fd35153407e487020529b40a8b3d88dd431416cf06ca2ed28826c72535fd8",
    },
    "person_deadfly": {
        "path": PROJECT / "research/evidence/native-person-deadfly-ghidra-evidence.json",
        "file_sha256": "6387ce9100c3433672cec9423398566da844d0aa7b4f661cf81783dfa99ebe54",
        "target_sha256": "a07097812bb02f9f623509eb3e0fd9a623b4744fa2fcafcecde21c6893b7cc9c",
        "entry": "0xb45bc0",
        "length": 3248,
        "evidence_id": "ev_6a91dd986346fa3e3c9f94229581eed1776b5dbf67007185ebb8ac9f1dca4237",
    },
}
GROWTH_EVIDENCE_PATH = PROJECT / "research/evidence/person-growth-analysis.json"
GROWTH_EVIDENCE_SHA256 = "a3f0467ccbaf7f866bd32a76d339c695d0e335e612a02401b1ddb1c287e443ef"
DNS_TYPEINFO_GLOBAL_VA = 0x01E3ACB0
TYPE_INVENTORY = PROJECT / "research/evidence/il2cpp-game-types.json"
EXPECTED_TYPE_INVENTORY_SHA256 = "fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb"
SET_LIVE_SOURCE_PINS = {
    "person_isil": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt",
        "sha256": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    },
    "root_loadgame_isil": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt",
        "sha256": "be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292",
    },
    "root_loadoldsave_isil": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadoldsave_d__52.txt",
        "sha256": "c0d6166bd5f8557cfd421a0f74c0449c64cd275b05a31f42ac567e602afd9e01",
    },
    "root_isil": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
        "sha256": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    },
    "person_types": {
        "path": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs",
        "sha256": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    },
    "dns_types": {
        "path": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs",
        "sha256": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    },
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require_tokens(text: str, tokens: tuple[str, ...], method: str) -> None:
    missing = [token for token in tokens if token not in text]
    if missing:
        raise ValueError(f"{method} Ghidra evidence is missing expected tokens: {missing}")


def read_instruction(binary: bytes, segments: list[dict], address: int) -> int:
    offset = file_offset_for_va(segments, address, 4)
    return struct.unpack_from("<I", binary, offset)[0]


def decode_bl_target(address: int, instruction: int) -> int:
    if instruction & 0xFC000000 != 0x94000000:
        raise ValueError(f"expected BL instruction at {address:#x}, got {instruction:#010x}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def decode_adrp_page(address: int, instruction: int) -> int:
    if instruction & 0x9F000000 != 0x90000000:
        raise ValueError(f"expected ADRP instruction at {address:#x}, got {instruction:#010x}")
    immediate = (((instruction >> 5) & 0x7FFFF) << 2) | ((instruction >> 29) & 0x3)
    if immediate & (1 << 20):
        immediate -= 1 << 21
    return (address & ~0xFFF) + (immediate << 12)


def decode_add_immediate(instruction: int) -> int:
    if instruction & 0x7F000000 != 0x11000000:
        raise ValueError(f"expected ADD-immediate instruction, got {instruction:#010x}")
    immediate = (instruction >> 10) & 0xFFF
    return immediate << (12 if (instruction >> 22) & 1 else 0)


def decode_adrp_add_global(binary: bytes, segments: list[dict], adrp_site: int, add_site: int) -> int:
    adrp_word = read_instruction(binary, segments, adrp_site)
    add_word = read_instruction(binary, segments, add_site)
    adrp_register = adrp_word & 0x1F
    if (add_word & 0x1F) != adrp_register or ((add_word >> 5) & 0x1F) != adrp_register:
        raise ValueError(f"ADRP/ADD register chain changed at {adrp_site:#x}/{add_site:#x}")
    return decode_adrp_page(adrp_site, adrp_word) + decode_add_immediate(add_word)


def decode_cbz_target(address: int, instruction: int) -> int:
    if instruction & 0x7E000000 != 0x34000000:
        raise ValueError(f"expected CBZ instruction at {address:#x}, got {instruction:#010x}")
    immediate = (instruction >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return address + (immediate << 2)


def decode_tbz_target(address: int, instruction: int) -> int:
    if instruction & 0x7E000000 != 0x36000000:
        raise ValueError(f"expected TBZ/TBNZ instruction at {address:#x}, got {instruction:#010x}")
    immediate = (instruction >> 5) & 0x3FFF
    if immediate & (1 << 13):
        immediate -= 1 << 14
    return address + (immediate << 2)


def decode_b_target(address: int, instruction: int) -> int:
    if instruction & 0xFC000000 != 0x14000000:
        raise ValueError(f"expected B instruction at {address:#x}, got {instruction:#010x}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def decode_b_cond_target(address: int, instruction: int) -> int:
    if instruction & 0xFF000010 != 0x54000000:
        raise ValueError(f"expected B.cond instruction at {address:#x}, got {instruction:#010x}")
    immediate = (instruction >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return address + (immediate << 2)


def load_pseudocode(name: str, pin: dict[str, str | Path | int]) -> tuple[str, dict[str, str | int]]:
    path = pin["path"]
    assert isinstance(path, Path)
    raw = path.read_bytes()
    digest = sha256(raw)
    if digest != pin["file_sha256"]:
        raise ValueError(f"{path.name} evidence SHA-256 changed: expected {pin['file_sha256']}, got {digest}")
    bundle = json.loads(raw)
    records = bundle.get("records", [])
    if len(records) != 1:
        raise ValueError(f"{path.name} must retain exactly one Ghidra procedure record")
    record = records[0]
    target_digest = record.get("subject", {}).get("digest", {}).get("sha256")
    subject_digest = record.get("subject", {}).get("name")
    if target_digest != pin["target_sha256"]:
        raise ValueError(f"{path.name} analysis target digest changed")
    if record.get("evidence_id") != pin["evidence_id"]:
        raise ValueError(f"{path.name} REA evidence ID changed")
    if record.get("parameters", {}).get("procedure") != pin["entry"]:
        raise ValueError(f"{path.name} procedure address changed")
    if record.get("operation") != "procedure_pseudo_code":
        raise ValueError(f"{path.name} is not a Ghidra pseudocode observation")
    if record.get("provider", {}).get("id") != "ghidra":
        raise ValueError(f"{path.name} provider is not Ghidra")
    raw_binary = UNITY.read_bytes()
    unity_hash = sha256(raw_binary)
    if unity_hash != EXPECTED_UNITY_SHA256 or unity_hash != TARGET["unityframework_sha256"]:
        raise ValueError("UnityFramework SHA-256 differs from the pinned 1.368 build 4 target")
    address = int(str(pin["entry"]), 16)
    length = int(pin["length"])
    offset = file_offset_for_va(macho_segments(raw_binary), address, length)
    source_slice_hash = sha256(raw_binary[offset:offset + length])
    if source_slice_hash != pin["target_sha256"]:
        raise ValueError(f"{path.name} source slice does not match the shipped UnityFramework bytes")
    pseudocode = record.get("raw_result", {}).get("value")
    if not isinstance(pseudocode, str):
        raise ValueError(f"{path.name} has no retained Ghidra pseudocode")
    return pseudocode, {
        "path": str(path.relative_to(PROJECT)),
        "file_sha256": digest,
        "target_sha256": target_digest,
        "unityframework_sha256": unity_hash,
        "unityframework_file_offset": offset,
        "slice_length": length,
        "subject": str(subject_digest),
        "entry": str(pin["entry"]),
        "evidence_id": str(record["evidence_id"]),
        "provider": "Ghidra",
    }


def main() -> None:
    pseudo: dict[str, str] = {}
    records: dict[str, dict[str, str]] = {}
    for name, pin in EVIDENCE.items():
        pseudo[name], records[name] = load_pseudocode(name, pin)

    require_tokens(pseudo["person_dead"], (
        "func_0x00b3f0c0(param_1,0);",
        "if ((*(byte *)(param_1 + 0x158) & 1) != 0)",
        "func_0x00b45bc0(param_1);",
        "func_0x00b4bb5c(param_1",
    ), "person.dead")
    dead_text = pseudo["person_dead"]
    deadfly_call = dead_text.index("func_0x00b45bc0(param_1);")
    relation_call = dead_text.index("func_0x00b4bb5c(param_1")
    if deadfly_call >= relation_call:
        raise ValueError("person.dead relation handling no longer follows person.deadfly")

    unity_binary = UNITY.read_bytes()
    unity_segments = macho_segments(unity_binary)
    metadata = METADATA.read_bytes()
    metadata_digest = sha256(metadata)
    if metadata_digest != EXPECTED_METADATA_SHA256:
        raise ValueError(f"global-metadata.dat SHA-256 changed: expected {EXPECTED_METADATA_SHA256}, got {metadata_digest}")
    type_inventory_bytes = TYPE_INVENTORY.read_bytes()
    type_inventory_digest = sha256(type_inventory_bytes)
    if type_inventory_digest != EXPECTED_TYPE_INVENTORY_SHA256:
        raise ValueError(f"{TYPE_INVENTORY.name} SHA-256 changed: expected {EXPECTED_TYPE_INVENTORY_SHA256}, got {type_inventory_digest}")
    type_inventory = json.loads(type_inventory_bytes)
    deadfly_checklive_site = 0x00B45E28
    deadfly_checklive_target = decode_bl_target(
        deadfly_checklive_site,
        read_instruction(unity_binary, unity_segments, deadfly_checklive_site),
    )
    deadfly_checklive_branch_site = deadfly_checklive_site + 4
    deadfly_checklive_branch_target = decode_cbz_target(
        deadfly_checklive_branch_site,
        read_instruction(unity_binary, unity_segments, deadfly_checklive_branch_site),
    )
    if deadfly_checklive_target != 0x00B727B0 or deadfly_checklive_branch_target != 0x00B45E48:
        raise ValueError("person.deadfly candidate gate no longer calls root.checklive and accepts only a true result")
    growth_bytes = GROWTH_EVIDENCE_PATH.read_bytes()
    growth_digest = sha256(growth_bytes)
    if growth_digest != GROWTH_EVIDENCE_SHA256:
        raise ValueError(f"{GROWTH_EVIDENCE_PATH.name} SHA-256 changed: expected {GROWTH_EVIDENCE_SHA256}, got {growth_digest}")
    growth_evidence = json.loads(growth_bytes)
    lvup_mapping = growth_evidence.get("methods", {}).get("person.lvup", {})
    if lvup_mapping.get("virtual_address") != "0x00B42180" or growth_evidence.get("target", {}).get("unityframework_sha256") != TARGET["unityframework_sha256"]:
        raise ValueError("person.lvup static method mapping does not match the pinned UnityFramework")

    lvup_sites = {
        "death_random_value_call": 0x00B43768,
        "death_rate_branch": 0x00B4380C,
        "guest_early_branch": 0x00B43814,
        "tag_12_id": 0x00B43A24,
        "tag_12_check_call": 0x00B43A30,
        "tag_12_absent_branch": 0x00B43A34,
        "tag_12_attack_value": 0x00B43A38,
        "tag_12_attack_store": 0x00B43A3C,
        "tag_12_alive_store": 0x00B43A40,
        "tag_12_personal_event_id": 0x00B43A6C,
        "tag_12_personal_event_store": 0x00B43A70,
        "tag_12_personal_history_call": 0x00B43A78,
        "tag_12_sect_event_id": 0x00B43ABC,
        "tag_12_sect_event_store": 0x00B43AC0,
        "tag_12_sect_person_id_load": 0x00B43ACC,
        "tag_12_sect_person_id_store": 0x00B43AD0,
        "tag_12_sect_history_call": 0x00B43AE0,
        "tag_12_guest_load": 0x00B43AE8,
        "tag_12_guest_branch": 0x00B43AEC,
        "tag_12_non_guest_branch": 0x00B43AF0,
        "non_guest_shared_tail_branch": 0x00B43B28,
        "guest_early_return": 0x00B43B30,
        "tianti_range_min": 0x00B43C28,
        "tianti_range_max": 0x00B43C2C,
        "tianti_range_call": 0x00B43C34,
        "death_set_live_receiver": 0x00B43CD0,
        "death_set_live_call": 0x00B43CD8,
        "dead_receiver": 0x00B43D88,
        "dead_argument": 0x00B43D8C,
        "dead_call": 0x00B43D90,
        "dead_return": 0x00B43D98,
    }
    lvup_words = {name: read_instruction(unity_binary, unity_segments, address) for name, address in lvup_sites.items()}
    random_sequence_words = {
        "death_random_value_call": 0x942E8C38,
        "guest_early_branch": 0x37000D08,
        "tag_12_guest_branch": 0x3707F648,
        "tag_12_non_guest_branch": 0x17FFFF4A,
        "non_guest_shared_tail_branch": 0x36000248,
        "guest_early_return": 0x14000337,
        "tianti_range_min": 0x528000E0,
        "tianti_range_max": 0x528001C1,
        "tianti_range_call": 0x942E8AD3,
        "dead_return": 0x1400029D,
    }
    changed_random_sequence_words = {
        name: {"expected": hex(expected), "actual": hex(lvup_words[name])}
        for name, expected in random_sequence_words.items()
        if lvup_words[name] != expected
    }
    if changed_random_sequence_words:
        raise ValueError(f"person.lvup post-death RNG sequence differs from pinned instructions: {changed_random_sequence_words}")
    death_rate_branch_target = decode_b_cond_target(
        lvup_sites["death_rate_branch"], lvup_words["death_rate_branch"]
    )
    early_guest_target = decode_tbz_target(lvup_sites["guest_early_branch"], lvup_words["guest_early_branch"])
    non_guest_tail_target = decode_tbz_target(
        lvup_sites["non_guest_shared_tail_branch"], lvup_words["non_guest_shared_tail_branch"]
    )
    death_draw_target = decode_bl_target(lvup_sites["death_random_value_call"], lvup_words["death_random_value_call"])
    tianti_draw_target = decode_bl_target(lvup_sites["tianti_range_call"], lvup_words["tianti_range_call"])
    if death_rate_branch_target != 0x00B43A10 or early_guest_target != 0x00B439B4:
        raise ValueError("person.lvup death comparison or early guest bypass target changed")
    if non_guest_tail_target != 0x00B43B70 or tianti_draw_target != 0x016E6780 or death_draw_target != 0x016E6848:
        raise ValueError("person.lvup guest-tail or random helper targets changed")
    if decode_b_target(lvup_sites["tag_12_non_guest_branch"], lvup_words["tag_12_non_guest_branch"]) != 0x00B43818:
        raise ValueError("tag-12 non-guests no longer rejoin the regular lvup path")
    if decode_b_target(lvup_sites["guest_early_return"], lvup_words["guest_early_return"]) != 0x00B4480C:
        raise ValueError("person.lvup guest path no longer returns before the shared tail")
    if lvup_words["tianti_range_min"] != 0x528000E0 or lvup_words["tianti_range_max"] != 0x528001C1:
        raise ValueError("person.lvup Random.Range(7, 14) bounds changed")
    if lvup_words["tag_12_id"] != 0x52800188:
        raise ValueError("person.lvup no longer checks native tag 12 at the pinned site")
    tag_check_target = decode_bl_target(lvup_sites["tag_12_check_call"], lvup_words["tag_12_check_call"])
    absent_tag_target = decode_cbz_target(lvup_sites["tag_12_absent_branch"], lvup_words["tag_12_absent_branch"])
    set_live_target = decode_bl_target(lvup_sites["death_set_live_call"], lvup_words["death_set_live_call"])
    dead_target = decode_bl_target(lvup_sites["dead_call"], lvup_words["dead_call"])
    if tag_check_target != 0x00D028EC or absent_tag_target != lvup_sites["death_set_live_receiver"]:
        raise ValueError("person.lvup tag-12 death branch no longer resolves to the pinned block")
    tag12_survival_words = {
        "tag_12_attack_value": 0x52800028,
        "tag_12_attack_store": 0xB900EE68,
        "tag_12_alive_store": 0x39004268,
        "tag_12_personal_event_id": 0x52800C28,
        "tag_12_personal_event_store": 0xB9002428,
        "tag_12_sect_event_id": 0x52800C29,
        "tag_12_sect_event_store": 0xB9002029,
        "tag_12_sect_person_id_load": 0xB9402A68,
        "tag_12_sect_person_id_store": 0xB9002428,
        "tag_12_guest_load": 0x39456268,
        "tag_12_guest_branch": 0x3707F648,
        "tag_12_non_guest_branch": 0x17FFFF4A,
    }
    changed_tag12_words = {
        name: {"expected": hex(expected), "actual": hex(lvup_words[name])}
        for name, expected in tag12_survival_words.items()
        if lvup_words[name] != expected
    }
    if changed_tag12_words:
        raise ValueError(f"person.lvup tag-12 survival writes differ from pinned evidence: {changed_tag12_words}")
    tag12_history_calls = {
        "personal": decode_bl_target(lvup_sites["tag_12_personal_history_call"], lvup_words["tag_12_personal_history_call"]),
        "sect": decode_bl_target(lvup_sites["tag_12_sect_history_call"], lvup_words["tag_12_sect_history_call"]),
    }
    if tag12_history_calls != {"personal": 0x00B452A4, "sect": 0x00B72B70}:
        raise ValueError(f"person.lvup tag-12 history helper targets changed: {tag12_history_calls}")
    tag12_continuation = {
        "guest_true_target": decode_tbz_target(lvup_sites["tag_12_guest_branch"], lvup_words["tag_12_guest_branch"]),
        "non_guest_target": decode_b_target(lvup_sites["tag_12_non_guest_branch"], lvup_words["tag_12_non_guest_branch"]),
    }
    if tag12_continuation != {"guest_true_target": 0x00B439B4, "non_guest_target": 0x00B43818}:
        raise ValueError(f"person.lvup tag-12 branch no longer continues into its verified guest/non-guest paths: {tag12_continuation}")

    # Enumerate every direct BL in the bounded tag-12 block from the shipped
    # Mach-O bytes. This narrows direct-call claims without treating indirect
    # calls or effects inside callees as resolved.
    tag12_block_calls = []
    for address in range(0x00B43A10, 0x00B43AF4, 4):
        instruction = read_instruction(unity_binary, unity_segments, address)
        if instruction & 0xFC000000 == 0x94000000:
            tag12_block_calls.append({
                "site": hex(address),
                "target": hex(decode_bl_target(address, instruction)),
            })
    expected_tag12_block_calls = [
        {"site": "0xb43a30", "target": "0xd028ec"},
        {"site": "0xb43a54", "target": "0xa549c4"},
        {"site": "0xb43a78", "target": "0xb452a4"},
        {"site": "0xb43a90", "target": "0xa54a60"},
        {"site": "0xb43aa8", "target": "0xa549c4"},
        {"site": "0xb43ae0", "target": "0xb72b70"},
    ]
    if tag12_block_calls != expected_tag12_block_calls:
        raise ValueError(f"person.lvup tag-12 direct calls changed: {tag12_block_calls}")
    known_death_relation_helpers = {
        "person.dead": int(EVIDENCE["person_dead"]["entry"], 16),
        "person.reladead": int(EVIDENCE["person_reladead"]["entry"], 16),
        "person.deadfly": int(EVIDENCE["person_deadfly"]["entry"], 16),
    }
    tag12_known_helper_calls = [
        {"site": call["site"], "helper": name}
        for call in tag12_block_calls
        for name, target in known_death_relation_helpers.items()
        if int(call["target"], 16) == target
    ]
    if tag12_known_helper_calls:
        raise ValueError(f"person.lvup tag-12 block now directly calls a known death/relation helper: {tag12_known_helper_calls}")
    if lvup_words["death_set_live_receiver"] != 0xAA1303E0 or set_live_target != 0x00B3F0C0:
        raise ValueError("person.lvup death path no longer calls set_live(false) on this person")
    if lvup_words["dead_receiver"] != 0xAA1303E0 or lvup_words["dead_argument"] != 0x12800001:
        raise ValueError("person.lvup death call arguments no longer match person.dead(-1)")
    if dead_target != int(EVIDENCE["person_dead"]["entry"], 16):
        raise ValueError("person.lvup death call no longer targets the pinned person.dead function")

    roll_cutoff_offset = file_offset_for_va(unity_segments, 0x01A4EC20, 8)
    fixed_roll_offset = file_offset_for_va(unity_segments, 0x01A9A6B0, 8)
    roll_cutoff = struct.unpack_from("<d", unity_binary, roll_cutoff_offset)[0]
    fixed_roll = struct.unpack_from("<d", unity_binary, fixed_roll_offset)[0]
    if roll_cutoff != 0.4 or fixed_roll != struct.unpack("<f", struct.pack("<f", 0.9))[0]:
        raise ValueError("person.reladead cutoff constants differ from the pinned target")

    require_tokens(pseudo["person_reladead"], (
        "fVar6 = (float)func_0x016e6848(0);",
        "local_54 = 4;",
        "iVar1 = func_0x00d028ec(*(long *)(param_2 + 0xc0),&local_54,_DAT_01e43268);",
        "if (iVar1 == 0) {",
        "dVar7 = (double)fVar6;",
        "if (0.7 <= dVar7)",
        "*(int *)(param_2 + 0x138) = *(int *)(param_2 + 0x138) + 0x1e;",
        "*(int *)(param_2 + 0x138) = *(int *)(param_2 + 0x138) + -10;",
        "iVar1 = *(int *)(param_2 + 0xe8);",
        "*(int *)(param_2 + 0xe8) = iVar1 + -1;",
        "*(undefined1 *)(param_2 + 0x10) = 1;",
        "uVar4 = 0x31;",
        "uVar4 = 0x2f;",
    ), "person.reladead")
    onchange_store = "*(undefined1 *)(param_2 + 0x10) = 1;"
    if pseudo["person_reladead"].count(onchange_store) != 3:
        raise ValueError("person.reladead must store onchange=true once in each event 47/48/49 branch")

    require_tokens(pseudo["person_deadfly"], (
        "*(long *)(param_1 + 200)",
        "*(undefined4 *)(lVar8 + 0x20) = 0xffffffff;",
        "*(undefined4 *)(lVar8 + 0x24) = 0xffffffff;",
        "*(undefined4 *)(lVar8 + 0x28) = 0xffffffff;",
        "*(undefined4 *)(lVar8 + 0x2c) = 0xffffffff;",
        "*(undefined4 *)(lVar8 + 0x30) = 0xffffffff;",
        "*(long *)(param_1 + 0xb0)",
        "func_0x00b727b0(lVar11,local_d0 & 0xffffffff,0);",
        "*(int *)(local_d0 + 0x38) == *(int *)(param_1 + 0x28)",
        "func_0x00b342dc(local_d0,uVar10);",
        "*(undefined4 *)(lVar8 + 0x24) = 0x14;",
        "*(undefined4 *)(lVar8 + 0x24) = 0x13",
        "*(int *)(param_1 + 0xd0)",
        "*(int *)(param_1 + 0x90)",
        "if (*(int *)(param_1 + 0x90) < 2)",
        "*(undefined4 *)(lVar8 + 0x20) = 0x4a",
        "*(undefined4 *)(lVar8 + 0x24) = *(undefined4 *)(param_1 + 0x90)",
        "func_0x00b9e28c(lVar8,*(undefined4 *)(param_1 + 0x90),0xffffffff,0)",
        "*(undefined4 *)(param_1 + 0x90) = 0",
        "if (iVar9 == -1) {",
        "if (*(int *)(local_d0 + 0xd0) == -1) {",
        "func_0x00cc027c(lVar8,&local_e0,&local_d0,_DAT_01e3f9f8);",
        "func_0x00b3fbd4(uVar10,*(undefined8 *)(local_d0 + 0x18));",
        "*(undefined4 *)(local_d0 + 0xd0) = *(undefined4 *)(param_1 + 0xd0);",
        "func_0x00b3f8a8();",
        "*(undefined4 *)(lVar8 + 0x24) = 0x11;",
        "*(undefined4 *)(lVar8 + 0x24) = 7, uVar12 == 2",
        "*(undefined4 *)(lVar8 + 0x24) = 0x12, *(uint *)(lVar8 + 0x18) == 2",
    ), "person.deadfly")
    deadfly_text = pseudo["person_deadfly"]
    equipment_slot_offsets = [0x20, 0x24, 0x28, 0x2C, 0x30]
    equipment_slot_store_positions = [
        deadfly_text.index(f"*(undefined4 *)(lVar8 + 0x{offset:x}) = 0xffffffff;")
        for offset in equipment_slot_offsets
    ]
    if equipment_slot_store_positions != sorted(equipment_slot_store_positions):
        raise ValueError("person.deadfly no longer clears the five equipment slots in ascending slot order")
    checklive_call = deadfly_text.index("func_0x00b727b0(lVar11,local_d0 & 0xffffffff,0);")
    accepted_candidate = deadfly_text.index("if (iVar4 != 0) {", checklive_call)
    selected_heir = deadfly_text.index("uVar10 = local_d0 & 0xffffffff;", accepted_candidate)
    rejected_candidate = deadfly_text.index("iVar9 = iVar9 + 1;", accepted_candidate)
    if not checklive_call < accepted_candidate < selected_heir < rejected_candidate:
        raise ValueError("person.deadfly no longer selects the first apprentice accepted by root.checklive")

    event_20_id = deadfly_text.index("*(undefined4 *)(lVar8 + 0x24) = 0x14;")
    event_20_personal_writer = deadfly_text.index("func_0x00b452a4(param_1);", event_20_id)
    event_20_sect_writer = deadfly_text.index("func_0x00b72b70(lVar11,lVar8,0);", event_20_personal_writer)
    event_19_id = deadfly_text.index("*(undefined4 *)(lVar8 + 0x24) = 0x13", event_20_id)
    event_19_heir_store = deadfly_text.index("*(int *)(lVar8 + 0x28) = iVar9;", event_19_id)
    event_19_personal_writer = deadfly_text.index("func_0x00b452a4(param_1);", event_19_id)
    event_19_sect_writer = deadfly_text.index("func_0x00b72b70(lVar11,lVar8,0);", event_19_personal_writer)
    event_17_personal_writer = deadfly_text.index("func_0x00b452a4(param_1,lVar8);")
    event_7_personal_writer = deadfly_text.index("func_0x00b452a4(uVar10);")
    event_18_personal_writer = deadfly_text.rindex("func_0x00b452a4(param_1);")
    if not event_20_id < event_20_personal_writer < event_20_sect_writer:
        raise ValueError("event 20 personal history must be written before its sect history")
    if not event_19_id < event_19_heir_store < event_19_personal_writer < event_19_sect_writer:
        raise ValueError("event 19 must store the selected heir before its personal and sect histories")
    if "*(int *)(lVar8 + 0x28) =" in deadfly_text[event_20_id:event_20_personal_writer]:
        raise ValueError("event 20 personal history must not gain an heir tail field")
    if not max(event_20_personal_writer, event_19_personal_writer) < min(
        event_17_personal_writer, event_7_personal_writer, event_18_personal_writer
    ):
        raise ValueError("death and heir personal histories must precede legacy-inheritance personal histories")

    deadfly_legacy_sites = {
        "source_legacy_load": 0x00B461F8,
        "source_empty_legacy_branch": 0x00B46200,
        "candidate_legacy_load": 0x00B46364,
        "candidate_checklive_call": 0x00B463B8,
        "candidate_checklive_false_branch": 0x00B463BC,
        "legacy_dictionary_lookup": 0x00B463F4,
        "legacy_condition_call": 0x00B46408,
        "condition_mismatch_branch": 0x00B4640C,
        "inherit_legacy_id_load": 0x00B46470,
        "inherit_legacy_id_store": 0x00B46474,
        "apply_legacy_effects_call": 0x00B46480,
        "deceased_event17_id": 0x00B464A4,
        "deceased_event17_heir_id_store": 0x00B464D4,
        "deceased_event17_legacy_id_store": 0x00B464E4,
        "deceased_event17_addhistory_call": 0x00B464F0,
        "heir_event7_id": 0x00B4655C,
        "heir_event7_deceased_id_load": 0x00B4656C,
        "heir_event7_legacy_id_load": 0x00B4657C,
        "heir_event7_addhistory_call": 0x00B4658C,
        "sect_event17_id": 0x00B465B8,
        "sect_event17_deceased_id_load": 0x00B465C8,
        "sect_event17_heir_id_store": 0x00B465F8,
        "sect_event17_legacy_id_store": 0x00B46608,
        "sect_event17_addhistory_call": 0x00B4661C,
        "deceased_event18_id": 0x00B46650,
        "deceased_event18_legacy_id_load": 0x00B46660,
        "deceased_event18_addhistory_call": 0x00B4666C,
        "sect_event18_id": 0x00B466A8,
        "sect_event18_deceased_id_load": 0x00B466B8,
        "sect_event18_legacy_id_load": 0x00B466C8,
        "sect_event18_addhistory_call": 0x00B466DC,
    }
    deadfly_legacy_words = {
        "source_legacy_load": 0xB940D268,
        "source_empty_legacy_branch": 0x54000621,
        "candidate_legacy_load": 0xB940D2A8,
        "candidate_checklive_call": 0x9400B0FE,
        "candidate_checklive_false_branch": 0x34FFF980,
        "legacy_dictionary_lookup": 0x9405E7A2,
        "legacy_condition_call": 0x97FFE5F3,
        "condition_mismatch_branch": 0x34FFF700,
        "inherit_legacy_id_load": 0xB940D268,
        "inherit_legacy_id_store": 0xB900D008,
        "apply_legacy_effects_call": 0x97FFE50A,
        "deceased_event17_id": 0x52800228,
        "deceased_event17_heir_id_store": 0xB9002AA9,
        "deceased_event17_legacy_id_store": 0xB9002EA8,
        "deceased_event17_addhistory_call": 0x97FFFB6D,
        "heir_event7_id": 0x528000E9,
        "heir_event7_deceased_id_load": 0xB9402A69,
        "heir_event7_legacy_id_load": 0xB940D268,
        "heir_event7_addhistory_call": 0x97FFFB46,
        "sect_event17_id": 0x52800229,
        "sect_event17_deceased_id_load": 0xB9402A68,
        "sect_event17_heir_id_store": 0xB9002AC9,
        "sect_event17_legacy_id_store": 0xB9002EC8,
        "sect_event17_addhistory_call": 0x9400B155,
        "deceased_event18_id": 0x52800249,
        "deceased_event18_legacy_id_load": 0xB940D268,
        "deceased_event18_addhistory_call": 0x97FFFB0E,
        "sect_event18_id": 0x52800249,
        "sect_event18_deceased_id_load": 0xB9402A69,
        "sect_event18_legacy_id_load": 0xB940D268,
        "sect_event18_addhistory_call": 0x9400B125,
    }
    deadfly_legacy_instructions = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in deadfly_legacy_sites.items()
    }
    changed_legacy_words = {
        name: {"expected": hex(deadfly_legacy_words[name]), "actual": hex(word)}
        for name, word in deadfly_legacy_instructions.items()
        if word != deadfly_legacy_words[name]
    }
    if changed_legacy_words:
        raise ValueError(f"person.deadfly legacy-inheritance instructions differ from pinned evidence: {changed_legacy_words}")

    legacy_callees = {
        "candidate_checklive_call": 0x00B727B0,
        "legacy_dictionary_lookup": 0x00CC027C,
        "legacy_condition_call": 0x00B3FBD4,
        "apply_legacy_effects_call": 0x00B3F8A8,
        "deceased_event17_addhistory_call": 0x00B452A4,
        "heir_event7_addhistory_call": 0x00B452A4,
        "sect_event17_addhistory_call": 0x00B72B70,
        "deceased_event18_addhistory_call": 0x00B452A4,
        "sect_event18_addhistory_call": 0x00B72B70,
    }
    decoded_legacy_callees = {
        name: decode_bl_target(deadfly_legacy_sites[name], deadfly_legacy_instructions[name])
        for name in legacy_callees
    }
    if decoded_legacy_callees != legacy_callees:
        raise ValueError(f"person.deadfly legacy helper call targets changed: {decoded_legacy_callees}")

    # person..ctor carries the -1 sentinel through W27 and stores it at
    # person._legacy (+0xD0); pin both the sentinel write and field write.
    constructor_legacy_sites = {"legacy_sentinel_movn": 0x00B4CB78, "legacy_field_store": 0x00B4CCDC}
    constructor_legacy_words = {"legacy_sentinel_movn": 0x1280001B, "legacy_field_store": 0xB900D27B}
    constructor_legacy_instructions = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in constructor_legacy_sites.items()
    }
    if constructor_legacy_instructions != constructor_legacy_words:
        raise ValueError(f"person..ctor legacy sentinel instructions changed: {constructor_legacy_instructions}")

    set_live_sources = {}
    for name, pin in SET_LIVE_SOURCE_PINS.items():
        raw = pin["path"].read_bytes()
        digest = sha256(raw)
        if digest != pin["sha256"]:
            raise ValueError(f"{pin['path'].name} SHA-256 changed: expected {pin['sha256']}, got {digest}")
        set_live_sources[name] = {
            "path": str(pin["path"].relative_to(PROJECT)),
            "sha256": digest,
        }
    person_fields = set_live_sources["person_types"]
    dns_fields = set_live_sources["dns_types"]
    person_field_text = (PROJECT / person_fields["path"]).read_text(encoding="utf-8")
    dns_field_text = (PROJECT / dns_fields["path"]).read_text(encoding="utf-8")
    for required in (
        "public bool onchange; //Field offset: 0x10",
        "public int id; //Field offset: 0x28",
        "public bool _live; //Field offset: 0x60",
    ):
        if required not in person_field_text:
            raise ValueError(f"person field layout changed: {required}")
    for required in (
        "public static List<Int32> deadperson; //Field offset: 0x90",
        "public static bool onload; //Field offset: 0xB8",
    ):
        if required not in dns_field_text:
            raise ValueError(f"dns field layout changed: {required}")

    set_live_sites = {
        "live_store": 0x00B3F108,
        "onchange_store": 0x00B3F110,
        "live_true_return_branch": 0x00B3F114,
        "dns_typeinfo_adrp": 0x00B3F118,
        "dns_typeinfo_add": 0x00B3F11C,
        "onload_read_after_init": 0x00B3F130,
        "onload_false_branch": 0x00B3F134,
        "onload_read_fast_path": 0x00B3F158,
        "onload_true_return_branch": 0x00B3F15C,
        "dns_static_fields_load": 0x00B3F170,
        "deadperson_list_load": 0x00B3F174,
        "deadperson_null_branch": 0x00B3F178,
        "person_id_load": 0x00B3F17C,
        "list_add_methodref_adrp": 0x00B3F180,
        "list_add_methodref_add": 0x00B3F184,
        "list_add_methodref_load": 0x00B3F188,
        "list_add_call": 0x00B3F194,
    }
    set_live_words = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in set_live_sites.items()
    }
    expected_set_live_words = {
        "live_store": 0x39018274,
        "onchange_store": 0x39004268,
        "live_true_return_branch": 0x37000134,
        "dns_typeinfo_adrp": 0xF00097D4,
        "dns_typeinfo_add": 0x9132C294,
        "onload_read_after_init": 0x3942E109,
        "onload_false_branch": 0x36000169,
        "onload_read_fast_path": 0x3942E109,
        "onload_true_return_branch": 0x3707FEE9,
        "dns_static_fields_load": 0xF9405D08,
        "deadperson_list_load": 0xF9404900,
        "deadperson_null_branch": 0xB40001A0,
        "person_id_load": 0xB9402A68,
        "list_add_methodref_adrp": 0x90009829,
        "list_add_methodref_add": 0x91092129,
        "list_add_methodref_load": 0xF9400122,
        "list_add_call": 0x97FFAB60,
    }
    if set_live_words != expected_set_live_words:
        raise ValueError(f"person.set_live raw instruction anchors changed: {set_live_words}")
    set_live_dns_typeinfo = decode_adrp_add_global(
        unity_binary, unity_segments,
        set_live_sites["dns_typeinfo_adrp"], set_live_sites["dns_typeinfo_add"],
    )
    if set_live_dns_typeinfo != DNS_TYPEINFO_GLOBAL_VA:
        raise ValueError(f"person.set_live static TypeInfo no longer resolves to dns: {set_live_dns_typeinfo:#x}")
    set_live_branches = {
        "value_true_returns_before_cache": decode_tbz_target(
            set_live_sites["live_true_return_branch"], set_live_words["live_true_return_branch"]
        ),
        "onload_false_continues_to_cache": decode_tbz_target(
            set_live_sites["onload_false_branch"], set_live_words["onload_false_branch"]
        ),
        "onload_true_returns": decode_tbz_target(
            set_live_sites["onload_true_return_branch"], set_live_words["onload_true_return_branch"]
        ),
        "null_list_exception_path": decode_cbz_target(
            set_live_sites["deadperson_null_branch"], set_live_words["deadperson_null_branch"]
        ),
        "add_target": decode_bl_target(
            set_live_sites["list_add_call"], set_live_words["list_add_call"]
        ),
    }
    expected_set_live_branches = {
        "value_true_returns_before_cache": 0x00B3F138,
        "onload_false_continues_to_cache": 0x00B3F160,
        "onload_true_returns": 0x00B3F138,
        "null_list_exception_path": 0x00B3F1AC,
        "add_target": 0x00B29F14,
    }
    if set_live_branches != expected_set_live_branches:
        raise ValueError(f"person.set_live control-flow destinations changed: {set_live_branches}")
    set_live_methodref_global = decode_adrp_add_global(
        unity_binary, unity_segments,
        set_live_sites["list_add_methodref_adrp"], set_live_sites["list_add_methodref_add"],
    )
    if set_live_methodref_global != 0x001E43248:
        raise ValueError(f"person.set_live List method reference moved: {set_live_methodref_global:#x}")
    set_live_list_method = resolve_method_ref(unity_binary, metadata, unity_segments, set_live_methodref_global)
    set_live_list_element = resolve_generic_inst(
        unity_binary, unity_segments, type_inventory, set_live_list_method["generic_class_inst_index"]
    )
    if (set_live_list_method.get("declaring_type") != "System.Collections.Generic.List`1"
            or set_live_list_method.get("method_name") != "Add"
            or set_live_list_element.get("arguments") != ["System.Int32"]):
        raise ValueError(f"person.set_live cache operation is no longer List<Int32>.Add: {set_live_list_method}, {set_live_list_element}")

    dead_caller_sites = {"set_live_false_argument": 0x00B45534, "set_live_call": 0x00B45538}
    dead_caller_words = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in dead_caller_sites.items()
    }
    if (dead_caller_words["set_live_false_argument"] != 0x52800001
            or decode_bl_target(dead_caller_sites["set_live_call"], dead_caller_words["set_live_call"]) != 0x00B3F0C0):
        raise ValueError(f"person.dead no longer calls person.set_live(false): {dead_caller_words}")

    loadgame_sites = {
        "first_dns_typeinfo_adrp": 0x00BFE7B4,
        "first_dns_typeinfo_add": 0x00BFE7B8,
        "first_deadperson_list_load": 0x00BFE7D4,
        "first_list_version_load": 0x00BFE7E8,
        "first_list_version_increment": 0x00BFE7EC,
        "first_list_version_store": 0x00BFE7F0,
        "first_list_size_load": 0x00BFE808,
        "first_list_size_clear": 0x00BFE80C,
        "second_dns_typeinfo_adrp": 0x00BFF5F4,
        "second_dns_typeinfo_add": 0x00BFF5F8,
        "second_deadperson_list_load": 0x00BFF63C,
        "second_list_version_load": 0x00BFF650,
        "second_list_version_increment": 0x00BFF654,
        "second_list_version_store": 0x00BFF658,
        "second_list_size_clear": 0x00BFF674,
        "onload_true_typeinfo_adrp": 0x00BFE880,
        "onload_true_typeinfo_add": 0x00BFE884,
        "onload_true_store": 0x00BFE8A4,
        "onload_false_typeinfo_adrp": 0x00BFF750,
        "onload_false_typeinfo_add": 0x00BFF754,
        "onload_false_static_fields_load": 0x00C07C58,
        "onload_false_store": 0x00C07C5C,
    }
    loadgame_words = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in loadgame_sites.items()
    }
    expected_loadgame_words = {
        "first_dns_typeinfo_adrp": 0x900091F3,
        "first_dns_typeinfo_add": 0x9132C273,
        "first_deadperson_list_load": 0xF9404913,
        "first_list_version_load": 0xB9401E69,
        "first_list_version_increment": 0x11000529,
        "first_list_version_store": 0xB9001E69,
        "first_list_size_load": 0xB9401A62,
        "first_list_size_clear": 0xB9001A7F,
        "second_dns_typeinfo_adrp": 0xF00091D3,
        "second_dns_typeinfo_add": 0x9132C273,
        "second_deadperson_list_load": 0xF9404913,
        "second_list_version_load": 0xB9401E69,
        "second_list_version_increment": 0x11000529,
        "second_list_version_store": 0xB9001E69,
        "second_list_size_clear": 0xB9001A7F,
        "onload_true_typeinfo_adrp": 0x900091F7,
        "onload_true_typeinfo_add": 0x9132C2F7,
        "onload_true_store": 0x3902E109,
        "onload_false_typeinfo_adrp": 0xF00091D9,
        "onload_false_typeinfo_add": 0x9132C339,
        "onload_false_static_fields_load": 0xF9405C08,
        "onload_false_store": 0x3902E11F,
    }
    if loadgame_words != expected_loadgame_words:
        raise ValueError(f"root.loadgame cache lifecycle instructions changed: {loadgame_words}")
    loadgame_dns_typeinfo = {
        name: decode_adrp_add_global(unity_binary, unity_segments, loadgame_sites[adrp], loadgame_sites[add])
        for name, adrp, add in (
            ("first_clear", "first_dns_typeinfo_adrp", "first_dns_typeinfo_add"),
            ("second_clear", "second_dns_typeinfo_adrp", "second_dns_typeinfo_add"),
            ("onload_true", "onload_true_typeinfo_adrp", "onload_true_typeinfo_add"),
            ("onload_false", "onload_false_typeinfo_adrp", "onload_false_typeinfo_add"),
        )
    }
    if any(address != DNS_TYPEINFO_GLOBAL_VA for address in loadgame_dns_typeinfo.values()):
        raise ValueError(f"root.loadgame cache lifecycle no longer references dns statics: {loadgame_dns_typeinfo}")

    loadoldsave_source = (PROJECT / set_live_sources["root_loadoldsave_isil"]["path"]).read_text(encoding="utf-8")
    for required in (
        "Method: System.Boolean MoveNext()",
        "0x00C093E4 ADRP X28, 0x1231000",
        "0x00C093E8 ADD X28, X28, 0xCB0",
        "0x00C0945C LDR X19, [X8 + 0x90]",
        "0x00C09474 ADD W9, W9, 0x1",
        "0x00C09494 STR W31, [X19 + 0x18]",
    ):
        if required not in loadoldsave_source:
            raise ValueError(f"root.loadoldsave Cpp2IL evidence changed: {required}")
    loadoldsave_sites = {
        "dns_typeinfo_adrp": 0x00C093E4,
        "dns_typeinfo_add": 0x00C093E8,
        "deadperson_list_load": 0x00C0945C,
        "list_version_load": 0x00C09470,
        "list_version_increment": 0x00C09474,
        "list_version_store": 0x00C09478,
        "list_size_load": 0x00C09490,
        "list_size_clear": 0x00C09494,
    }
    loadoldsave_words = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in loadoldsave_sites.items()
    }
    expected_loadoldsave_words = {
        "dns_typeinfo_adrp": 0xB000919C,
        "dns_typeinfo_add": 0x9132C39C,
        "deadperson_list_load": 0xF9404913,
        "list_version_load": 0xB9401E69,
        "list_version_increment": 0x11000529,
        "list_version_store": 0xB9001E69,
        "list_size_load": 0xB9401A62,
        "list_size_clear": 0xB9001A7F,
    }
    if loadoldsave_words != expected_loadoldsave_words:
        raise ValueError(f"root.loadoldsave cache lifecycle instructions changed: {loadoldsave_words}")
    loadoldsave_dns_typeinfo = decode_adrp_add_global(
        unity_binary, unity_segments,
        loadoldsave_sites["dns_typeinfo_adrp"], loadoldsave_sites["dns_typeinfo_add"],
    )
    if loadoldsave_dns_typeinfo != DNS_TYPEINFO_GLOBAL_VA:
        raise ValueError(f"root.loadoldsave static TypeInfo no longer resolves to dns: {loadoldsave_dns_typeinfo:#x}")

    qsavegame_sites = {
        "dns_typeinfo_adrp": 0x00B528D4,
        "dns_typeinfo_add": 0x00B528D8,
        "deadperson_list_load": 0x00B540A4,
        "deadperson_size_load": 0x00B540AC,
        "second_deadperson_list_load": 0x00B540F0,
    }
    qsavegame_words = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in qsavegame_sites.items()
    }
    expected_qsavegame_words = {
        "dns_typeinfo_adrp": 0x90009758,
        "dns_typeinfo_add": 0x9132C318,
        "deadperson_list_load": 0xF9404908,
        "deadperson_size_load": 0xB9401908,
        "second_deadperson_list_load": 0xF9404915,
    }
    if qsavegame_words != expected_qsavegame_words:
        raise ValueError(f"root.qsavegame deadperson-list read instructions changed: {qsavegame_words}")
    qsavegame_dns_typeinfo = decode_adrp_add_global(
        unity_binary, unity_segments,
        qsavegame_sites["dns_typeinfo_adrp"], qsavegame_sites["dns_typeinfo_add"],
    )
    if qsavegame_dns_typeinfo != DNS_TYPEINFO_GLOBAL_VA:
        raise ValueError(f"root.qsavegame static TypeInfo no longer resolves to dns: {qsavegame_dns_typeinfo:#x}")
    root_isil = (PROJECT / set_live_sources["root_isil"]["path"]).read_text(encoding="utf-8")
    for required in (
        "0x00B54210 BL 0x173EC80",
        "0x00B54108 ADRP X8, 0x12ED000",
        "0x00B5410C ADD X8, X8, 0xB88",
        "0x00B54118 BL 0xCECF44",
        "0x00B54168 ADRP X22, 0x12EB000",
        "0x00B5416C ADD X22, X22, 0xA28",
        "0x00B541BC BL 0xCC0DE4",
        "0x00B5421C ADRP X8, 0x12EF000",
        "0x00B54220 ADD X8, X8, 0xC80",
        "0x00B5422C BL 0xB29F14",
        "0x00B54364 ADRP X8, 0x1305000",
        "0x00B54368 ADD X8, X8, 0xCE8",
        "0x00B543F4 BL 0x946800",
    ):
        if required not in root_isil:
            raise ValueError(f"root.qsavegame dead-person saver Cpp2IL anchor changed: {required}")
    qsave_add_sites = {"methodref_adrp": 0x00B5421C, "methodref_add": 0x00B54220, "call": 0x00B5422C}
    qsave_add_words = {
        name: read_instruction(unity_binary, unity_segments, address)
        for name, address in qsave_add_sites.items()
    }
    qsave_add_methodref_global = decode_adrp_add_global(
        unity_binary, unity_segments,
        qsave_add_sites["methodref_adrp"], qsave_add_sites["methodref_add"],
    )
    qsave_add_method = resolve_method_ref(unity_binary, metadata, unity_segments, qsave_add_methodref_global)
    qsave_add_element = resolve_generic_inst(
        unity_binary, unity_segments, type_inventory, qsave_add_method["generic_class_inst_index"]
    )
    if (qsave_add_method.get("declaring_type") != "System.Collections.Generic.List`1"
            or qsave_add_method.get("method_name") != "Add"
            or qsave_add_element.get("arguments") != ["IL2CPP_TYPE_0E:0x63"]
            or decode_bl_target(qsave_add_sites["call"], qsave_add_words["call"]) != 0x00B29F14):
        raise ValueError(f"root.qsavegame dead-person JSON sink changed: {qsave_add_method}, {qsave_add_element}")
    hashset_methodref_global = decode_adrp_add_global(unity_binary, unity_segments, 0x00B54108, 0x00B5410C)
    hashset_constructor = resolve_method_ref(unity_binary, metadata, unity_segments, hashset_methodref_global)
    hashset_element = resolve_generic_inst(
        unity_binary, unity_segments, type_inventory, hashset_constructor["generic_class_inst_index"]
    )
    hashset_constructor_call = read_instruction(unity_binary, unity_segments, 0x00B54118)
    dictionary_methodref_global = decode_adrp_add_global(unity_binary, unity_segments, 0x00B54168, 0x00B5416C)
    dictionary_contains_key = resolve_method_ref(
        unity_binary, metadata, unity_segments, dictionary_methodref_global
    )
    dictionary_generic_inst = resolve_generic_inst(
        unity_binary, unity_segments, type_inventory, dictionary_contains_key["generic_class_inst_index"]
    )
    dictionary_contains_key_call = read_instruction(unity_binary, unity_segments, 0x00B541BC)
    if (hashset_constructor.get("declaring_type") != "System.Collections.Generic.HashSet`1"
            or hashset_constructor.get("method_name") != ".ctor"
            or hashset_element.get("arguments") != ["System.Int32"]
            or decode_bl_target(0x00B54118, hashset_constructor_call) != 0x00CECF44):
        raise ValueError(f"root.qsavegame no longer creates HashSet<Int32>(dns.deadperson): {hashset_constructor}, {hashset_element}")
    if (dictionary_contains_key.get("declaring_type") != "System.Collections.Generic.Dictionary`2"
            or dictionary_contains_key.get("method_name") != "ContainsKey"
            or dictionary_generic_inst.get("arguments") != ["System.Int32", "person"]
            or decode_bl_target(0x00B541BC, dictionary_contains_key_call) != 0x00CC0DE4):
        raise ValueError(f"root.qsavegame no longer filters IDs through dns.persons.ContainsKey: {dictionary_contains_key}, {dictionary_generic_inst}")
    dead_path_global = decode_adrp_add_global(
        unity_binary, unity_segments, 0x00B54364, 0x00B54368,
    )
    dead_path_handle = struct.unpack_from(
        "<Q", unity_binary, file_offset_for_va(unity_segments, dead_path_global, 8)
    )[0]
    dead_path_kind, dead_path_index = decode_usage_handle(dead_path_handle)
    dead_path_literal = metadata_literal(metadata, dead_path_index) if dead_path_kind == 5 else None
    if (dead_path_global != 0x001E59CE8 or dead_path_literal is None
            or dead_path_literal[0] != "/deadpersons_n_value.sa"):
        raise ValueError(
            f"root.qsavegame dead-person output path changed: "
            f"{dead_path_global:#x}, {dead_path_handle:#x}, {dead_path_literal}"
        )
    clear_methodref_global = decode_adrp_add_global(unity_binary, unity_segments, 0x00B543E8, 0x00B543EC)
    clear_method = resolve_method_ref(unity_binary, metadata, unity_segments, clear_methodref_global)
    clear_call_word = read_instruction(unity_binary, unity_segments, 0x00B543F4)
    if (clear_methodref_global != 0x001E43260
            or clear_method.get("method_name") != "Clear"
            or clear_method.get("declaring_type") != "System.Collections.Generic.List`1"
            or decode_bl_target(0x00B543F4, clear_call_word) != 0x00946800):
        raise ValueError(f"root.qsavegame no longer clears dns.deadperson after serialization: {clear_method}")
    set_live_evidence = {
        "authority": "Hash-pinned shipped UnityFramework ARM64 instructions, checked against hash-pinned Cpp2IL ISIL and field layouts",
        "target_sha256": TARGET["unityframework_sha256"],
        "source_files": set_live_sources,
        "method": "person.set_live(System.Boolean value)",
        "method_entry": "0x00B3F0C0",
        "dns_typeinfo_global_va": hex(set_live_dns_typeinfo),
        "field_layout": {
            "person.onchange": "0x10",
            "person.id": "0x28",
            "person._live": "0x60",
            "dns.deadperson": "0x90; List<Int32>",
            "dns.onload": "0xB8; Boolean",
        },
        "instruction_sites": {name: hex(address) for name, address in set_live_sites.items()},
        "instruction_words": {name: hex(word) for name, word in set_live_words.items()},
        "method_reference_global_va": hex(set_live_methodref_global),
        "method_reference": set_live_list_method,
        "generic_class_instantiation": set_live_list_element,
        "person_dead_caller_sites": {name: hex(address) for name, address in dead_caller_sites.items()},
        "person_dead_caller_words": {name: hex(word) for name, word in dead_caller_words.items()},
        "branch_targets": {name: hex(address) for name, address in set_live_branches.items()},
        "behavior": [
            "Writes the input value to person._live, then sets person.onchange=true.",
            "When value=true, returns before reading dns.onload or dns.deadperson.",
            "When value=false and dns.onload=true, returns before the deadperson-list operation.",
            "When value=false and dns.onload=false, loads dns.deadperson and calls List<Int32>.Add(person.id) once.",
        ],
        "loadgame_lifecycle": {
            "dns_typeinfo_global_va_by_path": {name: hex(address) for name, address in loadgame_dns_typeinfo.items()},
            "instruction_sites": {name: hex(address) for name, address in loadgame_sites.items()},
            "instruction_words": {name: hex(word) for name, word in loadgame_words.items()},
            "deadperson_list_operations": [
                "Two root.loadgame paths load dns.deadperson, increment List<Int32>._version, and set _size=0.",
                "The coroutine sets dns.onload=true before the load phase and stores false at its later cleanup path.",
                "person.dead calls set_live(false), which appends the deceased ID when dns.onload is false.",
            ],
        },
        "loadoldsave_lifecycle": {
            "dns_typeinfo_global_va": hex(loadoldsave_dns_typeinfo),
            "instruction_sites": {name: hex(address) for name, address in loadoldsave_sites.items()},
            "instruction_words": {name: hex(word) for name, word in loadoldsave_words.items()},
            "deadperson_list_operations": [
                "The root.loadoldsave coroutine loads dns.deadperson, increments List<Int32>._version, and sets _size=0.",
                "This is an additional clear path beyond the two root.loadgame clear paths.",
            ],
        },
        "qsavegame_reader": {
            "dns_typeinfo_global_va": hex(qsavegame_dns_typeinfo),
            "instruction_sites": {name: hex(address) for name, address in qsavegame_sites.items()},
            "instruction_words": {name: hex(word) for name, word in qsavegame_words.items()},
            "observed_use": "Copies dns.deadperson into a HashSet<Int32> to deduplicate IDs, filters IDs against dns.persons, serializes each matching person with JsonUtility.ToJson, and appends the JSON strings to a List<String>.",
            "hashset_constructor_method_reference_global_va": hex(hashset_methodref_global),
            "hashset_constructor_method_reference": hashset_constructor,
            "hashset_constructor_generic_class_instantiation": hashset_element,
            "hashset_constructor_call_site": hex(0x00B54118),
            "hashset_constructor_call_target": hex(decode_bl_target(0x00B54118, hashset_constructor_call)),
            "persons_dictionary_contains_key_method_reference_global_va": hex(dictionary_methodref_global),
            "persons_dictionary_contains_key_method_reference": dictionary_contains_key,
            "persons_dictionary_generic_instantiation": dictionary_generic_inst,
            "persons_dictionary_contains_key_call_site": hex(0x00B541BC),
            "persons_dictionary_contains_key_call_target": hex(decode_bl_target(0x00B541BC, dictionary_contains_key_call)),
            "list_add_method_reference_global_va": hex(qsave_add_methodref_global),
            "list_add_method_reference": qsave_add_method,
            "list_add_generic_class_instantiation": qsave_add_element,
            "output_path_global_va": hex(dead_path_global),
            "output_path_literal": dead_path_literal[0],
            "output_path_literal_index": dead_path_index,
            "clear_method_reference_global_va": hex(clear_methodref_global),
            "clear_method_reference": clear_method,
            "clear_call_site": hex(0x00B543F4),
            "clear_call_target": hex(decode_bl_target(0x00B543F4, clear_call_word)),
        },
        "unresolved": [
            "The native dead-person save path is confirmed; exact equivalence of prototype person-field updates and Unity JsonUtility serialization remains unresolved.",
        ],
    }

    result = {
        "evidence_version": 1,
        "target": TARGET,
        "authority": "Hash-pinned shipped UnityFramework ARM64, IL2CPP metadata/MethodRef resolution, Cpp2IL ISIL, and supporting REA Ghidra procedure evidence",
        "evidence": records,
        "person_set_live": set_live_evidence,
        "person_lvup": {
            "method": "person.lvup()",
            "entry": lvup_mapping["virtual_address"],
            "analysis_evidence_path": str(GROWTH_EVIDENCE_PATH.relative_to(PROJECT)),
            "analysis_evidence_sha256": growth_digest,
            "tag_12_survival": {
                "tag_id": 12,
                "attack_set_to": 1,
                "alive_set_to": True,
                "history_event_id": 97,
                "personal_history": {
                    "event_id": 97,
                    "branch_writes": "event id at record offset +0x24; no other payload fields are written in this branch",
                    "call_site": hex(lvup_sites["tag_12_personal_history_call"]),
                    "helper": hex(tag12_history_calls["personal"]),
                },
                "sect_history_payload": "[97, person.id]",
                "sect_history_call_site": hex(lvup_sites["tag_12_sect_history_call"]),
                "sect_history_helper": hex(tag12_history_calls["sect"]),
                "continuation": {
                    "guest_flag_offset": "0x158",
                    "guest_true_target": hex(tag12_continuation["guest_true_target"]),
                    "non_guest_target": hex(tag12_continuation["non_guest_target"]),
                    "both_paths_continue_within_person_lvup": True,
                },
                "direct_calls_in_bounded_block": {
                    "range_start": "0xb43a10",
                    "range_end_exclusive": "0xb43af4",
                    "calls": tag12_block_calls,
                    "known_death_relation_helper_calls": tag12_known_helper_calls,
                    "indirect_or_transitive_effects": "not resolved",
                },
                "instruction_sites": {name: hex(lvup_sites[name]) for name in tag12_survival_words},
                "instruction_words": {name: hex(lvup_words[name]) for name in tag12_survival_words},
                "friend_specific_follow_up": "not resolved; the bounded block has no direct call to known person.dead, person.reladead, or person.deadfly helpers",
                "history_timestamps": "not resolved",
            },
            "death_branch": {
                "tag_id": 12,
                "tag_check_call_site": hex(lvup_sites["tag_12_check_call"]),
                "tag_check_helper": hex(tag_check_target),
                "missing_tag_branch_site": hex(lvup_sites["tag_12_absent_branch"]),
                "missing_tag_target": hex(absent_tag_target),
                "set_live_false_call_site": hex(lvup_sites["death_set_live_call"]),
                "set_live_false_target": hex(set_live_target),
                "dead_call_site": hex(lvup_sites["dead_call"]),
                "dead_target": hex(dead_target),
                "dead_argument": -1,
                "instruction_words": {name: hex(word) for name, word in lvup_words.items()},
            },
            "post_lvup_random_sequence": {
                "verified_order": [
                    "Random.value at the start of the progression/death-gate path",
                    "death-rate comparison at 0xB4380C",
                    "on lethal unprotected outcome, person.dead(-1) and return before Random.Range(7, 14)",
                    "on continuing non-guest outcome, Random.Range(7, 14) at the shared tail",
                ],
                "death_random_value": {
                    "call_site": hex(lvup_sites["death_random_value_call"]),
                    "helper": hex(death_draw_target),
                    "conditional_branch_site": hex(lvup_sites["death_rate_branch"]),
                    "conditional_branch_target": hex(death_rate_branch_target),
                },
                "lethal_unprotected_return": {
                    "missing_tag_branch_site": hex(lvup_sites["tag_12_absent_branch"]),
                    "missing_tag_target": hex(absent_tag_target),
                    "person_dead_call_site": hex(lvup_sites["dead_call"]),
                    "return_site": hex(lvup_sites["dead_return"]),
                    "return_target": hex(decode_b_target(lvup_sites["dead_return"], lvup_words["dead_return"])),
                    "tianti_draw_reached": False,
                },
                "guest_bypass": {
                    "early_guest_branch_site": hex(lvup_sites["guest_early_branch"]),
                    "early_guest_target": hex(early_guest_target),
                    "tag_12_guest_target": hex(tag12_continuation["guest_true_target"]),
                    "tag_12_non_guest_target": hex(tag12_continuation["non_guest_target"]),
                    "shared_tail_branch_site": hex(lvup_sites["non_guest_shared_tail_branch"]),
                    "shared_tail_target": hex(non_guest_tail_target),
                    "guest_return_site": hex(lvup_sites["guest_early_return"]),
                    "guest_return_target": hex(decode_b_target(lvup_sites["guest_early_return"], lvup_words["guest_early_return"])),
                    "guest_reaches_tianti_draw": False,
                    "tag_12_non_guest_rejoins_regular_path": True,
                },
                "tianti_random_range": {
                    "min": 7,
                    "max_exclusive": 14,
                    "min_instruction_site": hex(lvup_sites["tianti_range_min"]),
                    "max_instruction_site": hex(lvup_sites["tianti_range_max"]),
                    "call_site": hex(lvup_sites["tianti_range_call"]),
                    "helper": hex(tianti_draw_target),
                },
                "instruction_words": {
                    name: hex(lvup_words[name])
                    for name in (
                        "death_random_value_call", "death_rate_branch", "guest_early_branch",
                        "tag_12_absent_branch", "tag_12_guest_branch", "tag_12_non_guest_branch",
                        "non_guest_shared_tail_branch", "guest_early_return", "tianti_range_min",
                        "tianti_range_max", "tianti_range_call", "dead_call", "dead_return",
                    )
                },
            },
        },
        "person_dead": {
            "ordered_effects": [
                "set live false",
                "return early for guests",
                "call person.deadfly",
                "process partner, refriends, master, parents, apprentices, and children",
            ],
            "relation_order": ["partner:3", "refriends:-1", "master:4", "father:5", "mother:5", "apprentice:0", "child:1-or-2"],
        },
        "person_reladead": {
            "eligibility": "related person is alive, not departed, and not a guest",
            "rng": "Random.value is read for every call; when tag 4 is present the sample is replaced with fixed 0.9, otherwise the sample drives the branch",
            "branches": {
                "event_48": "roll < 0.4; feel -= 10",
                "event_49": "roll >= 0.7 or level_s < 1; feel += 30",
                "event_47": "0.4 <= roll < 0.7 and level_s >= 1; level_s = min(level_s, 9) - 1",
            },
            "verified_constants": {
                "lower_cutoff_address": "0x01A4EC20",
                "lower_cutoff_float64": roll_cutoff,
                "fixed_tag4_roll_address": "0x01A9A6B0",
                "fixed_tag4_roll_float64": fixed_roll,
                "upper_cutoff_float64_literal": 0.7,
            },
            "sect_history_payload": "[eventId, relatedPersonId, relationCode, deceasedPersonId]",
            "recipient_persistence": {
                "event_48_and_49_field": "person._feel",
                "event_47_field": "person._level_s",
                "field_offsets": {"person._feel": "0x138", "person._level_s": "0xe8"},
                "onchange_store": {"field": "person.onchange", "offset": "0x10", "value": True, "branch_store_count": 3},
                "archive_projection": "Apply final local _feel/_level_s and onchange values to a copied livepersons_n_value row, or to a newly appended deadpersons_n_value snapshot when the relative also died in the same save cycle; only relation-history events sourced from queued local death IDs qualify.",
            },
            "personal_history_time": "not resolved",
        },
        "person_deadfly": {
            "clears_equipment_slot_count": 5,
            "equipment_slots": {
                "person_equip_field_offset": "0xC8",
                "slot_element_offsets": [hex(offset) for offset in equipment_slot_offsets],
                "empty_slot_value": -1,
                "evidence": "Hash-pinned person.deadfly Ghidra procedure stores 0xffffffff to each of the five entries before ownership transfer.",
                "prototype_archive_projection": "For a valid five-Int32 source equip vector, the appended dead row sets all entries to -1; source table rows are copied without mutating the imported archive.",
            },
            "heir_selection": "first apprentice ID accepted by root.checklive; missing, pet, non-live, departed, in-event, and guest candidates are skipped; flying candidates are first marked non-live",
            "heir_eligibility_method": "root.checklive(System.Int32 p0n)",
            "heir_eligibility_address": "0x00B727B0",
            "heir_eligibility_call_site": hex(deadfly_checklive_site),
            "heir_eligibility_true_branch": hex(deadfly_checklive_branch_target),
            "equipment_transfer": "all root equipment objects with owner == deceased ID receive owner = heir ID; with no heir, owner = -1",
            "prototype_equipment_archive_projection": "For each queued death, the source equips{category}_n_value row whose effective last-write-wins ID has _owner == deceased ID is updated from a known local nativeOwner; unknown source rows and unknown local ownership are preserved.",
            "history": {
                "heir_event_id": 19,
                "no_heir_event_id": 20,
                "event_19_payload": "[19, deceasedPersonId, heirPersonId]",
                "event_20_payload": "[20, deceasedPersonId]",
                "event_19_personal_writer": {
                    "owner": "person.deadfly receiver / deceased person",
                    "payload": "[year, 19, heirPersonId]",
                    "call_target": "0x00B452A4",
                    "selected_heir_stored_before_personal_write": True,
                    "personal_write_precedes_sect_write": True,
                    "precedes_legacy_inheritance_personal_writes": True,
                },
                "event_20_personal_writer": {
                    "owner": "person.deadfly receiver / deceased person",
                    "payload": "[year, 20]",
                    "call_target": "0x00B452A4",
                    "personal_write_precedes_sect_write": True,
                    "precedes_legacy_inheritance_personal_writes": True,
                },
            },
            "legacy_inheritance": {
                "source_legacy_offset": "0xD0",
                "empty_source_sentinel": -1,
                "constructor_default": -1,
                "constructor_instruction_words": {name: hex(word) for name, word in constructor_legacy_instructions.items()},
                "candidate_legacy_offset": "0xD0",
                "candidate_gate_order": ["candidate._legacy == -1", "root.checklive(candidate.id)", "legacy dictionary lookup", "person.ccond(candidate, legacy.cond)"],
                "assignment_then_effects": ["candidate._legacy = deceased._legacy", "person.addlegacyeff()"],
                "instruction_sites": {name: hex(address) for name, address in deadfly_legacy_sites.items()},
                "instruction_words": {name: hex(word) for name, word in deadfly_legacy_instructions.items()},
                "call_targets": {name: hex(target) for name, target in decoded_legacy_callees.items()},
                "events": {
                    "event_17_deceased_person_payload": "personal fields: heirPersonId, legacyId",
                    "event_7_heir_person_payload": "personal fields: sourcePersonId, legacyId",
                    "event_17_sect_payload": "[17, deceasedPersonId, heirPersonId, legacyId]",
                    "event_18_no_match_payload": "[18, deceasedPersonId, legacyId]",
                },
            },
            "job_cleanup": {
                "condition": "person._job >= 2",
                "event_id": 74,
                "event_payload": "[74, nativeJobCode]",
                "remove_mapping_call": "root.setjob(nativeJobCode, -1)",
                "new_job_code": 0,
            },
        },
        "prototype_status": {
            "modeled": [
                "conditional type-1 injuries from a known floats snapshot",
                "event-2 death history before deadfly side effects",
                "person.set_live(false) deadperson List.Add preserves repeated IDs in order; duplicate IDs remain valid in the prototype queue",
                "five-slot clearing and root.checklive-selected gear-owner transfer when the apprentice roster is known; native archive projection writes equip=[-1,-1,-1,-1,-1] and updates known effective equipment _owner rows",
                "tag-12 survival state plus personal event 97 and sect payload [97, person.id]",
                "event-19/event-20 personal and sect history payloads",
                "deadfly legacy inheritance, recipient addlegacyeff, and personal/sect events 7, 17, and 18 when native IDs, record data, roster, and condition inputs are explicit",
                "event-74 role vacancy and person._job reset when native job code is at least 2",
                "known reladead relationship gates, RNG use, outcomes, and history payloads",
                "confirmed reladead recipient _feel/_level_s/onchange archive projection for live relatives and same-cycle dead snapshots",
                "person.lvup tag-12 survival continues into the successful local outcome without invoking person.dead(-1)",
            ],
            "unresolved": [
                "importing original-save legacy dictionaries and person legacy IDs; missing or partial records stay unknown",
                "whether tag-12 protection has friend-specific effects through indirect or transitive calls, effects after the verified guest/non-guest continuation targets, and remaining shared person.lvup tail effects beyond the modeled survival/history prefix",
                "native history timestamps and original-app behavior comparison",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        output_label = str(OUTPUT.relative_to(PROJECT))
    except ValueError:
        output_label = str(OUTPUT)
    print(json.dumps({"output": output_label, "evidence_records": len(records), "status": "PASS"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
