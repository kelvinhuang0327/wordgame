#!/usr/bin/env python3
"""Decode root.setjob's work-role key paths from the pinned app binary."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    branch_target,
    decode_movz_w,
    macho_segments,
)
from decode_native_retarspeed_literals import (  # noqa: E402
    parse_isil_method,
    read_literal,
    read_word,
    scan_literal_references,
)


UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
WORK_CALLBACK_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass216_0.txt"
BASE_BOSS_CALLBACK_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass210_0.txt"
GENERIC_CHOOSER_CALLBACK_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass224_0.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
OUTPUT = PROJECT / "research/evidence/native-work-role-paths.json"

EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_STRING_ISIL_SHA256 = "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7"
EXPECTED_WORK_CALLBACK_ISIL_SHA256 = "e7e57bd90e62438c9fc160479c12a6df463a7edda50b3e82da261b55e0b38043"
EXPECTED_BASE_BOSS_CALLBACK_ISIL_SHA256 = "c775147bab7858cd6eadab0e213b1148a8f4a6398193a3f914c667b32fc3a5de"
EXPECTED_GENERIC_CHOOSER_CALLBACK_ISIL_SHA256 = "323de99e1a088ed114b6685227aebf7835edecd8c8949599f0e01415260a61fc"
EXPECTED_PERSON_ISIL_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
SETJOB = 0x00B9E28C
SETJOB_SIGNATURE = "System.Void setjob(System.Int32 num, System.Int32 p0n)"
RETARSPEED = 0x00BAFACC
RETARSPEED_SIGNATURE = "System.Int32 retarspeed(System.Int32 num, System.Int32 tar)"
SHOWWORK = 0x00BA77DC
SHOWWORK_SIGNATURE = "System.Void showwork(System.Int32 num)"
SHOWCHOOSEJOB = 0x00BB3770
SHOWCHOOSEJOB_SIGNATURE = "System.Void showchoosejob(System.Int32 num, System.Int32 sort = 0)"
GENERIC_CHOOSER_CALLBACK_SIGNATURE = "System.Void <showchoosejob>b__10()"
DISCHOOSEJOB_SIGNATURE = "System.Void dischoosejob(System.Int32 num, System.Int32 p0n)"
DISJOB_SIGNATURE = "System.Void disjob(System.Int32 num)"
PERSON_SET_JOB_SIGNATURE = "System.Void set_job(System.Int32 value)"

# Exact words for the range dispatch and decimal-digit arithmetic. Their
# addresses and disassembly are also checked against the hash-pinned ISIL.
EXPECTED_WORDS = {
    0x00B9E3D4: 0x7100251F,  # CMP W8, #9
    0x00B9E3D8: 0x54000CE9,  # B.LS 0xB9E574
    0x00B9E3DC: 0x71018D1F,  # CMP W8, #99
    0x00B9E3E0: 0x54000FA9,  # B.LS 0xB9E5D4
    0x00B9E3E4: 0x710F9D1F,  # CMP W8, #999
    0x00B9E3E8: 0x54001908,  # B.HI 0xB9E708
    0x00B9E3EC: 0x53023D09,  # UBFM W9, W8, #2, #15
    0x00B9E3F0: 0x52828F6A,  # MOVZ W10, #0x147B
    0x00B9E3F4: 0x1B0A7D29,  # MUL W9, W9, W10
    0x00B9E3F8: 0x53117D29,  # UBFM W9, W9, #17, #31
    0x00B9E3FC: 0xB90017E9,  # STR W9, [SP, #20]
    0x00B9E400: 0x12800C6A,  # MOVN W10, #99 => -100
    0x00B9E404: 0x1B0A2128,  # MADD W8, W9, W10, W8
    0x00B9E408: 0x13003D09,  # SXTH W9, W8
    0x00B9E40C: 0x528CCCEA,  # MOVZ W10, #0x6667
    0x00B9E410: 0x1B0A7D29,  # MUL W9, W9, W10
    0x00B9E414: 0x13127D2A,  # SBFM W10, W9, #18, #31
    0x00B9E418: 0x0B497D49,  # ADD W9, W10, W9, LSR #31
    0x00B9E41C: 0x1280012A,  # MOVN W10, #9 => -10
    0x00B9E420: 0x1B0A2128,  # MADD W8, W9, W10, W8
    0x00B9E424: 0x290127E8,  # STP W8, W9, [SP, #8]
    0x00B9E5D4: 0x12001D09,  # AND W9, W8, #0xFF
    0x00B9E5D8: 0x528019AA,  # MOVZ W10, #0xCD (205)
    0x00B9E5DC: 0x1B0A7D29,  # MUL W9, W9, W10
    0x00B9E5E0: 0x530B7D29,  # UBFM W9, W9, #11, #31
    0x00B9E5E4: 0x1280012A,  # MOVN W10, #9 => -10
    0x00B9E5E8: 0x1B0A2128,  # MADD W8, W9, W10, W8
    0x00B9E5EC: 0x290227E8,  # STP W8, W9, [SP, #16]
}

EXPECTED_LITERAL_SITES = {
    # Initial dictionary seed literals appear before the work-key dispatch;
    # they are recorded separately from the role-key builders below.
    "_": [0x00B9E2BC, 0x00B9E300],
    "逐出师门1_": [0x00B9E2B4, 0x00B9E30C],
    "work": [0x00B9E2F4, 0x00B9E450, 0x00B9E588, 0x00B9E618],
    "boss": [0x00B9E318, 0x00B9E594, 0x00B9E6C0],
    "tar": [0x00B9E324, 0x00B9E4A4, 0x00B9E66C],
    "p": [0x00B9E2E8, 0x00B9E4F8],
}

EXPECTED_BRANCHES = {
    0x00B9E3D8: 0x00B9E574,
    0x00B9E3E0: 0x00B9E5D4,
    0x00B9E3E8: 0x00B9E708,
}
EXPECTED_CALLS = {
    0x00B9E43C: 0x00A549C4,  # allocate string[6]
    0x00B9E544: 0x00E00EB4,  # String.Concat(String[])
    0x00B9E55C: 0x00B3C924,  # dictionary set_Item
    0x00B9E5A4: 0x00E00B40,  # String.Concat(String,String,String)
    0x00B9E5BC: 0x00B3C924,
    0x00B9E604: 0x00A549C4,  # allocate string[5]
    0x00B9E6E0: 0x00E00EB4,
    0x00B9E6F8: 0x00B3C924,
}

# Focused loop evidence for root.retarspeed. This method reads the target's lv
# count, visits member slots from zero up to lv - 1, and advances after a
# missing/unresolvable p{index} entry. Keep raw instruction words pinned as
# this is control-flow evidence rather than a claim based only on ISIL text.
EXPECTED_RETARSPEED_WORDS = {
    0x00BB001C: 0x52800018,  # MOVZ W24, #0 (member index)
    0x00BB002C: 0xB94007E8,  # LDR W8, [X31, #4]
    0x00BB0030: 0x11000518,  # ADD W24, W8, #1
    0x00BB0124: 0x97FDEC99,  # BL dictionary get_Item (lv)
    0x00BB0128: 0xEB38C01F,  # CMP X0, W24, SXTW
    0x00BB012C: 0x5400212D,  # B.LE loop exit
    0x00BB0250: 0x94094319,  # BL String.Concat (p{index})
    0x00BB0264: 0x97FDEC49,  # BL dictionary get_Item (p{index})
    0x00BB0288: 0x34000D60,  # CBZ W0, unresolved-member path
    0x00BB0430: 0x17FFFEFF,  # B member-index increment
    0x00BB0530: 0x94094261,  # BL String.Concat (p{index})
    0x00BB0540: 0x92800002,  # MOVN X2, #0 => -1 sentinel
    0x00BB0548: 0x97FE30F7,  # BL dictionary set_Item (p{index} = -1)
    0x00BB054C: 0x17FFFEB8,  # B member-index increment
}

EXPECTED_RETARSPEED_ISIL = {
    0x00BB001C: "MOVZ W24, 0x0",
    0x00BB002C: "LDR W8, [X31 + 0x4]",
    0x00BB0030: "ADD W24, W8, 0x1",
    0x00BB0110: "BL 0xE00EB4",
    0x00BB0124: "BL 0xB2B388",
    0x00BB0128: "CMP X0, W24, SXTW",
    0x00BB012C: "B.LE 0xBB0550",
    0x00BB0250: "BL 0xE00EB4",
    0x00BB0264: "BL 0xB2B388",
    0x00BB0288: "CBZ W0, 0xBB0434",
    0x00BB0430: "B 0xBB002C",
    0x00BB0530: "BL 0xE00EB4",
    0x00BB0540: "MOVN X2, 0x0",
    0x00BB0548: "BL 0xB3C924",
    0x00BB054C: "B 0xBB002C",
}

EXPECTED_SLOT_CALLBACK_WORDS = {
    0x00BEFDDC: 0x97FD32D2,  # placeholder p{index} = -1
    0x00BEFDF4: 0x97FEBD6D,  # root.shown00p(..., index)
    0x00BEFDFC: 0x11000508,  # add one to lv
    0x00BEFE00: 0xB9002A88,  # persist incremented capture
    0x00BEFEE4: 0x940843F4,  # build lv key
    0x00BEFEF0: 0xB9802A82,  # read new lv value
    0x00BEFEFC: 0x97FD328A,  # dictionary set_Item(lv)
    0x00BF05F8: 0x97FD30CB,  # placeholder p{index} = -1
    0x00BF0610: 0x97FEBB66,  # root.shown00p(..., index)
    0x00BF0618: 0x11000508,  # add one to lv
    0x00BF061C: 0xB9002A68,  # persist incremented capture
    0x00BF0700: 0x940841ED,  # build lv key
    0x00BF070C: 0xB9802A62,  # read new lv value
    0x00BF0718: 0x97FD3083,  # dictionary set_Item(lv)
    0x00BF0254: 0x7100291F,  # compare displayed slot count with 10
    0x00BF0258: 0x5400018B,  # B.LT show another slot control
    0x00BF0888: 0x7100291F,
    0x00BF088C: 0x540001AB,
    0x00BB6350: 0x12800002,  # old native role value = -1
    0x00BB6354: 0x97FF9FCE,  # root.setjob(oldRole, -1)
    0x00BB639C: 0x97FF9FBC,  # root.setjob(newRole, personId)
}

EXPECTED_SLOT_CALLBACK_ISIL = {
    "System.Void <showworktar>b__4()": {
        0x00BEFDDC: "BL 0xB3C924",
        0x00BEFDF4: "BL 0xB9F3A8",
        0x00BEFDFC: "ADD W8, W8, 0x1",
        0x00BEFE00: "STR W8, [X20 + 0x28]",
        0x00BEFEE4: "BL 0xE00EB4",
        0x00BEFEFC: "BL 0xB3C924",
        0x00BF0254: "CMP W8, 0xA",
        0x00BF0258: "B.LT 0xBF0288",
    },
    "System.Void <showworktar>b__5()": {
        0x00BF05F8: "BL 0xB3C924",
        0x00BF0610: "BL 0xB9F3A8",
        0x00BF0618: "ADD W8, W8, 0x1",
        0x00BF061C: "STR W8, [X19 + 0x28]",
        0x00BF0700: "BL 0xE00EB4",
        0x00BF0718: "BL 0xB3C924",
        0x00BF0888: "CMP W8, 0xA",
        0x00BF088C: "B.LT 0xBF08C0",
    },
}


def require_instruction(instructions: list[tuple[int, str]], address: int, expected: str) -> None:
    observed = dict(instructions).get(address)
    if observed != expected:
        raise ValueError(f"ISIL instruction at {address:#x}: expected {expected!r}, got {observed!r}")


def conditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, pc, segments)
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not an ARM64 B.cond instruction: {word:#010x}")
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return pc + (immediate << 2)


def test_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int,
                       immediate_bits: int = 19, shift: int = 2) -> int:
    word = read_word(binary, pc, segments)
    immediate = (word >> 5) & ((1 << immediate_bits) - 1)
    sign = 1 << (immediate_bits - 1)
    if immediate & sign:
        immediate -= 1 << immediate_bits
    return pc + (immediate << shift)


def unconditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, pc, segments)
    if word & 0x7C000000 != 0x14000000:
        raise ValueError(f"{pc:#x} is not an ARM64 B/BL instruction: {word:#010x}")
    immediate = word & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return pc + (immediate << 2)


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_bytes = ROOT_ISIL.read_bytes()
    string_bytes = STRING_ISIL.read_bytes()
    callback_bytes = WORK_CALLBACK_ISIL.read_bytes()
    base_boss_callback_bytes = BASE_BOSS_CALLBACK_ISIL.read_bytes()
    generic_chooser_callback_bytes = GENERIC_CHOOSER_CALLBACK_ISIL.read_bytes()
    person_isil_bytes = PERSON_ISIL.read_bytes()
    hashes = {
        "unityframework_sha256": hashlib.sha256(binary).hexdigest(),
        "global_metadata_sha256": hashlib.sha256(metadata).hexdigest(),
        "root_isil_sha256": hashlib.sha256(root_bytes).hexdigest(),
        "system_string_isil_sha256": hashlib.sha256(string_bytes).hexdigest(),
    }
    expected_hashes = {
        "unityframework_sha256": EXPECTED_UNITY_SHA256,
        "global_metadata_sha256": EXPECTED_METADATA_SHA256,
        "root_isil_sha256": EXPECTED_ROOT_ISIL_SHA256,
        "system_string_isil_sha256": EXPECTED_STRING_ISIL_SHA256,
    }
    if hashes != expected_hashes:
        raise ValueError(f"source digest changed: {hashes!r}")
    base_boss_callback_hash = hashlib.sha256(base_boss_callback_bytes).hexdigest()
    if base_boss_callback_hash != EXPECTED_BASE_BOSS_CALLBACK_ISIL_SHA256:
        raise ValueError(f"base-boss picker callback digest changed: {base_boss_callback_hash}")
    generic_chooser_callback_hash = hashlib.sha256(generic_chooser_callback_bytes).hexdigest()
    if generic_chooser_callback_hash != EXPECTED_GENERIC_CHOOSER_CALLBACK_ISIL_SHA256:
        raise ValueError(f"generic chooser callback digest changed: {generic_chooser_callback_hash}")
    person_isil_hash = hashlib.sha256(person_isil_bytes).hexdigest()
    if person_isil_hash != EXPECTED_PERSON_ISIL_SHA256:
        raise ValueError(f"person.set_job ISIL digest changed: {person_isil_hash}")

    root_isil = root_bytes.decode("utf-8")
    string_isil = string_bytes.decode("utf-8")
    callback_isil = callback_bytes.decode("utf-8")
    base_boss_callback_isil = base_boss_callback_bytes.decode("utf-8")
    instructions = parse_isil_method(root_isil, SETJOB_SIGNATURE)
    if instructions[0][0] != SETJOB:
        raise ValueError("hash-pinned root.setjob entry changed")
    showwork_instructions = parse_isil_method(root_isil, SHOWWORK_SIGNATURE)
    if showwork_instructions[0][0] != SHOWWORK:
        raise ValueError("hash-pinned root.showwork entry changed")
    showwork_boss_calls = [pc for pc, text in showwork_instructions if text == "BL 0xB9E734"]
    if showwork_boss_calls != [0x00BA7CAC]:
        raise ValueError(f"root.showwork base-boss render call changed: {showwork_boss_calls!r}")
    showwork_callback_signature = "System.Void <showwork>b__0()"
    showwork_callback = parse_isil_method(base_boss_callback_isil, showwork_callback_signature)
    if showwork_callback[0][0] != 0x00BEE688:
        raise ValueError("hash-pinned root.showwork chooser callback entry changed")
    for address, expected in {
        0x00BEE6B0: "LDR W1, [X19 + 0x18]",
        0x00BEE6B4: "MOVZ W2, 0x0",
        0x00BEE6C4: "B 0xBB3770",
    }.items():
        require_instruction(showwork_callback, address, expected)
    showchoosejob_instructions = parse_isil_method(root_isil, SHOWCHOOSEJOB_SIGNATURE)
    if showchoosejob_instructions[0][0] != SHOWCHOOSEJOB:
        raise ValueError("shared root.showchoosejob entry changed")
    generic_chooser_callback_isil = generic_chooser_callback_bytes.decode("utf-8")
    generic_chooser_callback = parse_isil_method(generic_chooser_callback_isil, GENERIC_CHOOSER_CALLBACK_SIGNATURE)
    if generic_chooser_callback[0][0] != 0x00BF0DA4:
        raise ValueError("hash-pinned shared chooser selection callback entry changed")
    person_isil = person_isil_bytes.decode("utf-8")
    person_set_job = parse_isil_method(person_isil, PERSON_SET_JOB_SIGNATURE)
    if person_set_job[0][0] != 0x00B3F40C:
        raise ValueError("hash-pinned person.set_job entry changed")
    retarspeed_instructions = parse_isil_method(root_isil, RETARSPEED_SIGNATURE)
    if retarspeed_instructions[0][0] != RETARSPEED:
        raise ValueError("hash-pinned root.retarspeed entry changed")
    dischoosejob_signature = DISCHOOSEJOB_SIGNATURE
    dischoosejob_instructions = parse_isil_method(root_isil, dischoosejob_signature)
    if dischoosejob_instructions[0][0] != 0x00BB6298:
        raise ValueError("hash-pinned root.dischoosejob entry changed")
    disjob_instructions = parse_isil_method(root_isil, DISJOB_SIGNATURE)
    if disjob_instructions[0][0] != 0x00BB63C4:
        raise ValueError("hash-pinned root.disjob entry changed")
    slot_callbacks = {
        signature: parse_isil_method(callback_isil, signature)
        for signature in EXPECTED_SLOT_CALLBACK_ISIL
    }
    if slot_callbacks["System.Void <showworktar>b__4()"] [0][0] != 0x00BEFA80:
        raise ValueError("hash-pinned work-target slot-add callback b__4 entry changed")
    if slot_callbacks["System.Void <showworktar>b__5()"] [0][0] != 0x00BF02B4:
        raise ValueError("hash-pinned work-target slot-add callback b__5 entry changed")
    string_methods = {
        "System.String Concat(System.String[] values)": 0x00E00EB4,
        "System.String Concat(System.String str0, System.String str1, System.String str2)": 0x00E00B40,
    }
    for signature, address in string_methods.items():
        if parse_isil_method(string_isil, signature)[0][0] != address:
            raise ValueError(f"pinned String.Concat entry changed for {signature}")

    for address, expected in EXPECTED_WORDS.items():
        observed = read_word(binary, address, macho_segments(binary))
        if observed != expected:
            raise ValueError(f"raw ARM64 word changed at {address:#x}: {observed:#010x}")
    segments = macho_segments(binary)
    for address, expected in EXPECTED_RETARSPEED_WORDS.items():
        observed = read_word(binary, address, segments)
        if observed != expected:
            raise ValueError(f"raw ARM64 retarspeed word changed at {address:#x}: {observed:#010x}")
    for address, expected in EXPECTED_SLOT_CALLBACK_WORDS.items():
        observed = read_word(binary, address, segments)
        if observed != expected:
            raise ValueError(f"raw ARM64 slot callback word changed at {address:#x}: {observed:#010x}")
    for address, target in EXPECTED_BRANCHES.items():
        if conditional_branch_target(binary, macho_segments(binary), address) != target:
            raise ValueError(f"raw branch target changed at {address:#x}")
    for address, target in EXPECTED_CALLS.items():
        if branch_target(binary, macho_segments(binary), address) != target:
            raise ValueError(f"raw call target changed at {address:#x}")
    if decode_movz_w(binary, macho_segments(binary), 0x00B9E438, 1) != 6:
        raise ValueError("three-level role-key array size changed")
    if decode_movz_w(binary, macho_segments(binary), 0x00B9E600, 1) != 5:
        raise ValueError("two-level role-key array size changed")

    isil_by_pc = dict(instructions)
    expected_isil = {
        0x00B9E3D4: "CMP W8, 0x9",
        0x00B9E3DC: "CMP W8, 0x63",
        0x00B9E3E4: "CMP W8, 0x3E7",
        0x00B9E438: "MOVZ W1, 0x6",
        0x00B9E544: "BL 0xE00EB4",
        0x00B9E55C: "BL 0xB3C924",
        0x00B9E5A4: "BL 0xE00B40",
        0x00B9E600: "MOVZ W1, 0x5",
        0x00B9E6E0: "BL 0xE00EB4",
        0x00B9E6F8: "BL 0xB3C924",
    }
    for address, expected in expected_isil.items():
        require_instruction(instructions, address, expected)

    for address, expected in EXPECTED_RETARSPEED_ISIL.items():
        require_instruction(retarspeed_instructions, address, expected)
    for signature, expected_sites in EXPECTED_SLOT_CALLBACK_ISIL.items():
        for address, expected in expected_sites.items():
            require_instruction(slot_callbacks[signature], address, expected)
    for address, expected in {
        0x00BB6354: "BL 0xB9E28C",
        0x00BB639C: "BL 0xB9E28C",
        0x00BB6350: "MOVN W2, 0x0",
    }.items():
        require_instruction(dischoosejob_instructions, address, expected)
    for address, expected in {
        0x00B9E38C: "CMP W8, 0x2",
        0x00B9E390: "B.GE 0xB9E3D4",
        0x00B9E394: "LDP X29, X30, [X31 + 0x50]",
        0x00B9E3CC: "CMP W8, 0x2",
        0x00B9E3D0: "B.LT 0xB9E394",
    }.items():
        require_instruction(instructions, address, expected)
    for address, expected in {
        0x00BB6458: "CMP W20, 0x2",
        0x00BB645C: "B.LT 0xBB6620",
        0x00BB6620: "LDP X29, X30, [X31 + 0x50]",
    }.items():
        require_instruction(disjob_instructions, address, expected)
    for address, expected in {
        0x00BF0DD0: "MOVN W2, 0x0",
        0x00BF0DE0: "B 0xBB6298",
    }.items():
        require_instruction(generic_chooser_callback, address, expected)
    for address, expected in {
        0x00B3F40C: "STR W1, [X0 + 0x90]",
        0x00B3F414: "STRB W8, [X0 + 0x10]",
        0x00B3F418: "RET",
    }.items():
        require_instruction(person_set_job, address, expected)
    if conditional_branch_target(binary, segments, 0x00BB012C) != 0x00BB0550:
        raise ValueError("retarspeed lv/index loop bound branch changed")
    if test_branch_target(binary, segments, 0x00BB0288) != 0x00BB0434:
        raise ValueError("retarspeed unresolved-member branch changed")
    if unconditional_branch_target(binary, segments, 0x00BB0430) != 0x00BB002C:
        raise ValueError("retarspeed resolved-member continuation changed")
    if unconditional_branch_target(binary, segments, 0x00BB054C) != 0x00BB002C:
        raise ValueError("retarspeed unresolved-member continuation changed")
    for address, target in [(0x00BF0258, 0x00BF0288), (0x00BF088C, 0x00BF08C0)]:
        if conditional_branch_target(binary, segments, address) != target:
            raise ValueError(f"work-target slot-cap branch changed at {address:#x}")

    callback_literals = {
        signature: scan_literal_references(binary, metadata, segments, method_instructions)
        for signature, method_instructions in slot_callbacks.items()
    }
    for signature, references in callback_literals.items():
        names = {reference["name"] for reference in references}
        if not {"work", "tar", "p", "lv"}.issubset(names):
            raise ValueError(f"slot callback lost a work/p/lv key literal: {signature}: {names!r}")
    dischoosejob_literals = scan_literal_references(binary, metadata, segments, dischoosejob_instructions)
    if any(reference["name"] == "lv" for reference in dischoosejob_literals):
        raise ValueError("dischoosejob unexpectedly gained a direct lv literal reference")

    references = scan_literal_references(binary, metadata, macho_segments(binary), instructions)
    observed_sites: dict[str, list[int]] = {}
    literal_values: dict[str, str] = {}
    for reference in references:
        site = int(reference["reference_instructions"][0], 16)
        observed_sites.setdefault(reference["name"], []).append(site)
        literal_values[reference["name"]] = reference["name"]
    observed_sites = {name: sorted(sites) for name, sites in sorted(observed_sites.items())}
    expected_sites = {name: sorted(sites) for name, sites in sorted(EXPECTED_LITERAL_SITES.items())}
    if observed_sites != expected_sites:
        raise ValueError(f"raw string literal sites changed: {observed_sites!r}")
    if literal_values != {
        "_": "_", "逐出师门1_": "逐出师门1_",
        "work": "work", "boss": "boss", "tar": "tar", "p": "p",
    }:
        raise ValueError(f"unexpected decoded setjob literals: {literal_values!r}")

    # The pinned decimal digit operations are checked above; exhaustively
    # validate the corresponding human-readable decomposition over each
    # accepted code interval before emitting the evidence artifact.
    for code in range(10, 100):
        quotient = (code * 205) >> 11
        unit = code - quotient * 10
        if (quotient, unit) != divmod(code, 10):
            raise ValueError(f"two-digit decomposition failed for {code}")
    for code in range(100, 1000):
        work_type = (((code >> 2) & 0x3FFF) * 0x147B) >> 17
        remainder = code - work_type * 100
        target = (remainder * 0x6667) >> 18
        member = remainder - target * 10
        if (work_type, target, member) != (code // 100, (code // 10) % 10, code % 10):
            raise ValueError(f"three-digit decomposition failed for {code}")

    resolved_literals = []
    for reference in references:
        resolved_literals.append({
            "value": reference["name"],
            "reference_instructions": reference["reference_instructions"],
            "storage_address": reference["storage_address"],
            "literal_index": reference["literal_index"],
        })

    result = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            **hashes,
        },
        "method": {
            "managed_signature": SETJOB_SIGNATURE,
            "entry_address": hex(SETJOB),
            "range_dispatch": [
                {"range": "2-9", "compare": hex(0x00B9E3D4), "limit": 9, "branch": hex(0x00B9E3D8), "builder": "work{code}boss"},
                {"range": "10-99", "compare": hex(0x00B9E3DC), "limit": 99, "branch": hex(0x00B9E3E0), "builder": "work{workType}tar{target}boss"},
                {"range": "100-999", "compare": hex(0x00B9E3E4), "limit": 999, "branch": hex(0x00B9E3E8), "builder": "work{workType}tar{target}p{member}"},
                {"range": "below 2 or above 999", "result": "no work-role key builder is reached"},
            ],
            "digit_interpretation": {
                "10-99": "workType=floor(code/10), target=code%10",
                "100-999": "workType=floor(code/100), target=floor(code/10)%10, member=code%10",
                "arithmetic_evidence": "Pinned raw ARM64 multiply/shift and multiply-add sequences; each emitted decimal decomposition was exhaustively checked across its accepted integer range.",
            },
            "key_construction": [
                {
                    "pattern": "work{code}boss",
                    "components_in_order": ["work", "code.toString()", "boss"],
                    "concat_instruction": hex(0x00B9E5A4),
                    "concat_method": "System.String Concat(System.String str0, System.String str1, System.String str2)",
                    "dictionary_set_item_instruction": hex(0x00B9E5BC),
                },
                {
                    "pattern": "work{workType}tar{target}boss",
                    "components_in_order": ["work", "workType.toString()", "tar", "target.toString()", "boss"],
                    "array_length": 5,
                    "array_allocation_instruction": hex(0x00B9E600),
                    "concat_instruction": hex(0x00B9E6E0),
                    "concat_method": "System.String Concat(System.String[] values)",
                    "dictionary_set_item_instruction": hex(0x00B9E6F8),
                },
                {
                    "pattern": "work{workType}tar{target}p{member}",
                    "components_in_order": ["work", "workType.toString()", "tar", "target.toString()", "p", "member.toString()"],
                    "array_length": 6,
                    "array_allocation_instruction": hex(0x00B9E438),
                    "concat_instruction": hex(0x00B9E544),
                    "concat_method": "System.String Concat(System.String[] values)",
                    "dictionary_set_item_instruction": hex(0x00B9E55C),
                },
            ],
            "decoded_examples": [
                {"code": 3, "key": "work3boss"},
                {"code": 35, "key": "work3tar5boss"},
                {"code": 357, "key": "work3tar5p7"},
            ],
            "resolved_static_literals": resolved_literals,
        },
        "base_boss_picker": {
            "root_isil_sha256": hashes["root_isil_sha256"],
            "callback_isil_sha256": base_boss_callback_hash,
            "render_method": {
                "managed_signature": SHOWWORK_SIGNATURE,
                "entry_address": hex(SHOWWORK),
                "base_boss_render_call_instruction": hex(showwork_boss_calls[0]),
                "callee": "root.showworkboss(num)",
            },
            "chooser_callback": {
                "managed_signature": showwork_callback_signature,
                "entry_address": hex(showwork_callback[0][0]),
                "role_code_capture_instruction": hex(0x00BEE6B0),
                "sort_argument_instruction": hex(0x00BEE6B4),
                "sort_argument": 0,
                "chooser_call_instruction": hex(0x00BEE6C4),
                "callee": "root.showchoosejob(num, 0)",
            },
            "shared_chooser": {
                "managed_signature": SHOWCHOOSEJOB_SIGNATURE,
                "entry_address": hex(SHOWCHOOSEJOB),
                "candidate_gate": "successful non-null person lookup and person._job >= 1",
                "candidate_gate_evidence": "research/evidence/native-w2-picker-eligibility-analysis.json",
            },
            "scope_limit": "Static callback routing does not establish runtime candidate-row visibility or refresh timing.",
        },
        "code_1_generic_work_assignment": {
            "evidence_inputs": {
                "root_isil_sha256": hashes["root_isil_sha256"],
                "chooser_callback_isil_sha256": generic_chooser_callback_hash,
                "person_isil_sha256": person_isil_hash,
            },
            "observed_path": [
                "root.showwork base-boss callback opens root.showchoosejob with the encoded work role",
                "root.<showchoosejob>b__10 passes the selected person ID into root.dischoosejob",
                "root.dischoosejob calls root.setjob(previousPerson._job, -1), then person.set_job(newRole), then root.setjob(newRole, personId)",
            ],
            "instruction_addresses": {
                "chooser_callback": hex(0x00BF0DE0),
                "release_previous_role": hex(0x00BB6354),
                "set_selected_person_role": hex(0x00BB638C),
                "write_destination_role": hex(0x00BB639C),
                "setjob_code_floor_check": hex(0x00B9E38C),
                "setjob_code_floor_return": hex(0x00B9E3D0),
                "disjob_code_floor_check": hex(0x00BB6458),
                "disjob_code_floor_return": hex(0x00BB645C),
                "person_set_job_field_write": hex(0x00B3F40C),
            },
            "code_1_effect": "During generic work assignment, dischoosejob passes the candidate's prior code 1 to setjob(code, -1); setjob returns before any generic role-key builder. person.set_job writes only person._job and the dirty flag, so the observed transaction does not clear the independent job1 mapping. Separately, disjob returns early when it is itself called with a code below 2.",
            "confidence": "hash-pinned static control flow",
            "scope_limit": "This covers assignment through the shared generic work chooser; the dedicated root.dischoosejob1 leadership-replacement path and unrelated indirect helpers remain outside this conclusion.",
        },
        "retarspeed_slot_iteration": {
            "managed_signature": RETARSPEED_SIGNATURE,
            "entry_address": hex(RETARSPEED),
            "native_binary_sha256": hashes["unityframework_sha256"],
            "root_isil_sha256": hashes["root_isil_sha256"],
            "count_key": "work{workType}tar{target}lv",
            "member_key": "work{workType}tar{target}p{index}",
            "observed_iteration": {
                "index_initialization_instruction": hex(0x00BB001C),
                "count_lookup_instruction": hex(0x00BB0124),
                "bound_compare_instruction": hex(0x00BB0128),
                "loop_exit_branch_instruction": hex(0x00BB012C),
                "index_range": "zero-based index i while i < lv",
                "member_key_build_instruction": hex(0x00BB0250),
                "member_lookup_instruction": hex(0x00BB0264),
                "unresolved_member_branch_instruction": hex(0x00BB0288),
                "unresolved_member_path": {
                    "sentinel_value": -1,
                    "sentinel_write_instruction": hex(0x00BB0548),
                "continue_branch_instruction": hex(0x00BB054C),
                },
                "loop_increment_instruction": hex(0x00BB0030),
                "continue_target": hex(0x00BB002C),
            },
            "conclusion": "retarspeed visits p0 through p(lv-1); an unresolved member slot is set to -1 and iteration advances without compacting later slot numbers in this path",
            "scope_limits": [
                "Hash-pinned showworktar add callbacks append at the captured lv index and increment lv; root.dischoosejob clears the old role mapping without a direct lv decrement or reindex.",
                "Other indirect assignment helpers may still mutate roster state outside the covered callbacks.",
                "This presentation path does not establish that displayed contributors alter seasonal settlement.",
            ],
        },
        "member_slot_lifecycle": {
            "target": "Hash-pinned root.showworktar callbacks and root.dischoosejob",
            "callback_isil_sha256": hashlib.sha256(callback_bytes).hexdigest(),
            "root_isil_sha256": hashes["root_isil_sha256"],
            "slot_add_callbacks": [
                {
                    "managed_signature": signature,
                    "entry_address": hex(slot_callbacks[signature][0][0]),
                    "observed_order": [
                        "write the current indexed p slot as -1",
                        "open the per-member chooser for that index",
                        "increment the captured lv count by one",
                        "write the incremented value under the target lv key",
                    ],
                    "p_placeholder_write_instruction": hex(placeholder_pc),
                    "member_chooser_instruction": hex(chooser_pc),
                    "lv_increment_instruction": hex(increment_pc),
                    "lv_set_item_instruction": hex(set_pc),
                    "slot_limit_check": {"compare_instruction": hex(cap_compare), "maximum": 10, "branch_instruction": hex(cap_branch)},
                    "verified_literals": ["work", "tar", "p", "lv"],
                }
                for signature, placeholder_pc, chooser_pc, increment_pc, set_pc, cap_compare, cap_branch in [
                    ("System.Void <showworktar>b__4()", 0x00BEFDDC, 0x00BEFDF4, 0x00BEFDFC, 0x00BEFEFC, 0x00BF0254, 0x00BF0258),
                    ("System.Void <showworktar>b__5()", 0x00BF05F8, 0x00BF0610, 0x00BF0618, 0x00BF0718, 0x00BF0888, 0x00BF088C),
                ]
            ],
            "slot_departure": {
                "managed_signature": dischoosejob_signature,
                "entry_address": hex(dischoosejob_instructions[0][0]),
                "old_role_value_set_to": -1,
                "old_role_set_item_instruction": hex(0x00BB6354),
                "new_role_set_item_instruction": hex(0x00BB639C),
                "direct_lv_literal_references": 0,
                "conclusion": "the covered direct role-change path clears the old p{index} mapping to -1 without a direct lv decrement or slot reindex; unrelated indirect helper effects are not excluded",
            },
            "native_post_transition": "new target worker rows append at the current lv index and raise lv; retarspeed later visits every index below lv, preserving holes rather than compacting within those covered paths",
            "scope_limits": [
                "The visible target label to native target digit mapping remains unresolved.",
                "Whether additional indirect helpers mutate roster state outside the covered callbacks remains unresolved.",
                "Presentation-rate contributors are not yet proven to affect seasonal settlement.",
            ],
        },
        "scope_limits": [
            "The decimal target digit is recovered, but its mapping to visible products, pills, or equipment is not established by setjob alone.",
            "The covered member-add callbacks append at lv and increment the counter; the covered role-change method clears old slots without direct decrement or reindex, but indirect helpers are not excluded.",
            "This static method evidence does not establish whether retarspeed contributes to seasonal settlement or reproduce runtime parity.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f"wrote {OUTPUT.relative_to(PROJECT)}")
    print("Verified the hash-pinned work chooser, code-1 generic role transition, root.setjob role keys, root.retarspeed lv loop, and covered slot lifecycle paths.")


if __name__ == "__main__":
    main()
