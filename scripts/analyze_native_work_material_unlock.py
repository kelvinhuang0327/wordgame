#!/usr/bin/env python3
"""Verify the native W3/W4 material-unlock transaction against the pinned build."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_retarspeed_literals import read_literal  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
    adrp_target,
    u32,
)

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
CALLBACK_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass221_0.txt"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
OUTPUT = PROJECT / "research/evidence/native-work-material-unlock-analysis.json"

EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_CALLBACK_SHA256 = "77c3ac93b7627c02f1993339e06788e618c7694d0d40d72d4cffccbd306f47a5"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method is missing: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def require(body: str, snippets: list[str], label: str) -> None:
    missing = [snippet for snippet in snippets if snippet not in body]
    if missing:
        raise ValueError(f"{label} changed; missing: {missing}")


def literal_at(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
               adrp_pc: int, add_pc: int, expected: str) -> dict:
    adrp_word = u32(binary, file_offset_for_va(segments, adrp_pc, 4))
    register = adrp_word & 31
    page = adrp_target(binary, adrp_pc, register)
    storage_address = add_target(binary, add_pc, register, page)
    literal = read_literal(binary, metadata, storage_address, segments)
    if literal["value"] != expected:
        raise ValueError(f"{adrp_pc:#x}: expected {expected!r}, got {literal['value']!r}")
    return {
        "adrp_instruction": hex(adrp_pc),
        "add_instruction": hex(add_pc),
        **literal,
    }


def direct_call(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int, expected: int) -> str:
    target = branch_target(binary, segments, pc)
    if target != expected:
        raise ValueError(f"BL at {pc:#x} targets {target:#x}; expected {expected:#x}")
    return hex(target)


def direct_branch(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int, expected: int) -> str:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFC000000 != 0x14000000:
        raise ValueError(f"B at {pc:#x} changed opcode: {word:#010x}")
    target = pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)
    if target != expected:
        raise ValueError(f"B at {pc:#x} targets {target:#x}; expected {expected:#x}")
    return hex(target)


def main() -> None:
    if sha256(UNITY) != EXPECTED_UNITY_SHA256 or sha256(METADATA) != EXPECTED_METADATA_SHA256:
        raise ValueError("The installed app binaries differ from the pinned 1.368 build")
    root_hash = sha256(ROOT_ISIL)
    callback_hash = sha256(CALLBACK_ISIL)
    if root_hash != EXPECTED_ROOT_ISIL_SHA256:
        raise ValueError("root ISIL listing changed")
    if callback_hash != EXPECTED_CALLBACK_SHA256:
        raise ValueError("changeworktar callback listing changed")

    root = ROOT_ISIL.read_text(encoding="utf-8")
    callback = CALLBACK_ISIL.read_text(encoding="utf-8")
    unlock = method_body(root, "System.Void unlockma(System.Int32 num, System.Int32 tar0)")
    worklock = method_body(root, "System.Int32 worklock(System.Int32 num, System.Int32 tar)")
    changer = method_body(root, "System.Void changeworktar(System.Int32 num, System.Int32 tar)")
    click = method_body(callback, "System.Void <changeworktar>b__0()")

    require(unlock, [
        "0x00BB32D8 CMP W19, 0x4",
        "0x00BB32E0 CMP W19, 0x3",
        "0x00BB3340 BL 0xB3C18C",
        "0x00BB3344 FMOV D1, 1",
        "0x00BB334C B.LT 0xBB33E4",
        "0x00BB339C BL 0xB3C234",
        "0x00BB33D4 BL 0xB3B9C0",
        "0x00BB33E0 BL 0xBAB3BC",
    ], "root.unlockma")
    require(worklock, [
        "0x00BAF768 CMP W8, 0x3",
        "0x00BAF754 BL 0xB3B8FC",
        "0x00BAF7C4 BL 0xDF466C",
        "0x00BAF808 BL 0xB3B8FC",
        "0x00BAF830 MOVZ W0, 0x1",
    ], "root.worklock")
    require(changer, [
        "0x00BB091C STR W20, [X27 + 0x18]!",
        "0x00BB0A10 BL 0xB2B388",
        "0x00BB0A18 STR W0, [X22 + 0x1C]!",
        "0x00BB0D8C BL 0xBAF4EC",
        "0x00BB0DA0 CMP W0, 0x1",
    ], "root.changeworktar")
    require(click, [
        "0x00BF0B9C LDP W1, W2, [X19 + 0x18]",
        "0x00BF0BAC B 0xBB3288",
    ], "changeworktar unlock callback")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    literal_refs = [
        literal_at(binary, metadata, segments, 0x00BB32FC, 0x00BB3300, "grass"),
        literal_at(binary, metadata, segments, 0x00BB331C, 0x00BB3320, "rock"),
        literal_at(binary, metadata, segments, 0x00BAF784, 0x00BAF788, "grass"),
        literal_at(binary, metadata, segments, 0x00BAF7B4, 0x00BAF7B8, "rock"),
    ]
    calls = {
        "float_get_item": direct_call(binary, segments, 0x00BB3340, 0x00B3C18C),
        "float_set_item": direct_call(binary, segments, 0x00BB339C, 0x00B3C234),
        "bool_set_item": direct_call(binary, segments, 0x00BB33D4, 0x00B3B9C0),
        "refresh_work_page": direct_call(binary, segments, 0x00BB33E0, 0x00BAB3BC),
        "worklock_bool_get_item": direct_call(binary, segments, 0x00BAF754, 0x00B3B8FC),
        "callback_to_unlockma": direct_branch(binary, segments, 0x00BF0BAC, 0x00BB3288),
    }

    static = json.loads(STATIC_DATA.read_text(encoding="utf-8"))
    table = static["nested_tables"]["workunlock"]
    result = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "metadata_sha256": EXPECTED_METADATA_SHA256,
        },
        "analysis": {
            "scope": "Native W3/W4 material-target lock and unlock transaction; does not assign names or units to dns.workunlock rows.",
            "lock_route": {
                "method": "root.worklock(num, slotIndex)",
                "selected_target_key": "work{num}tar{slotIndex}",
                "selected_target_value": "The integer dictionary value is used as the suffix for the category material key.",
                "category_3": {"resource_key": "grass{targetIndex}", "bool_gate": "mydicbool.get_Item returns false -> worklock status 1 (locked)."},
                "category_4": {"resource_key": "rock{targetIndex}", "bool_gate": "mydicbool.get_Item returns false -> worklock status 1 (locked)."},
                "ui_route": "root.changeworktar calls root.worklock; on status 1 it builds the unlock UI and checks the matching grassN/rockN balance against 1 before activating the unlock control.",
            },
            "unlock_transaction": {
                "method": "root.unlockma(num, targetIndex)",
                "accepted_categories": [3, 4],
                "category_3_key_prefix": "grass",
                "category_4_key_prefix": "rock",
                "float_map_offset": "root + 0xC8",
                "minimum_balance": 1,
                "debit": 1,
                "insufficient_balance": "Returns without writing the float or bool maps.",
                "bool_map_offset": "root + 0xC0",
                "success_flag": "sets grass{targetIndex} or rock{targetIndex} to true",
                "success_refresh": "root.showwork0(num)",
                "callback_arguments": "The nested callback passes the captured num and captured selected target value (not roster-slot index) to unlockma.",
            },
            "literal_references": literal_refs,
            "direct_call_targets": calls,
            "workunlock_table_relation": {
                "status": "not-established",
                "reason": "The workunlock rows are consumed in root.showcrect1; the recovered W3/W4 unlockma transaction reads grass/rock maps and does not read dns.workunlock in this method body.",
                "table_values": [row["values"] for row in table["rows"]],
            },
        },
        "evidence": {
            "root_isil": {"path": str(ROOT_ISIL.relative_to(PROJECT)), "sha256": root_hash},
            "unlock_callback_isil": {"path": str(CALLBACK_ISIL.relative_to(PROJECT)), "sha256": callback_hash},
            "static_data": {"path": str(STATIC_DATA.relative_to(PROJECT)), "sha256": sha256(STATIC_DATA)},
            "instruction_addresses": [
                "0x00BAF754", "0x00BAF784", "0x00BAF7B4", "0x00BAF7C4", "0x00BAF808",
                "0x00BB091C", "0x00BB0A10", "0x00BB0A18", "0x00BB0D8C", "0x00BB0DA0",
                "0x00BB32D8", "0x00BB32E0", "0x00BB3340", "0x00BB3344", "0x00BB334C",
                "0x00BB339C", "0x00BB33D4", "0x00BB33E0", "0x00BF0B9C", "0x00BF0BAC",
            ],
        },
        "limitations": [
            "The exact user-facing label and narrative meaning of grassN/rockN unlock flags are not recovered.",
            "The eight dns.workunlock rows remain unassigned to named targets; their cost semantics are not connected to this transaction.",
            "The original UI's runtime interaction and save/reload parity have not been captured in a controlled replay.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"verified native W3/W4 material unlock route; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
