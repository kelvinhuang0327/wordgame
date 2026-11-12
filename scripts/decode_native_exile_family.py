#!/usr/bin/env python3
"""Verify the expulsion family branch against the shipped ARM64 image."""

from __future__ import annotations

import hashlib
import json
import math
import struct
from pathlib import Path

from extract_static_game_data import (
    UNITY,
    EXPECTED_UNITY_SHA256,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
OUTPUT = PROJECT / "research/evidence/native-exile-family-analysis.json"
EXPECTED_ROOT_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_PERSON_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"

RAW_WORDS = {
    0x00B85A80: 0x942D8372,  # UnityEngine.Random.get_value
    0x00B85A88: 0x90007608,  # ADRP for the double threshold literal
    0x00B85A8C: 0xFD45B901,  # LDR D1, [X8 + 0xB70]
    0x00B85A90: 0x1E612000,  # FCMP D0, D1
    0x00B85A94: 0x54000225,  # B.PL to the fami=7 path
    0x00B85A98: 0x5295C288,  # MOVZ W8, #0xAE14
    0x00B85A9C: 0x72A81BE8,  # MOVK W8, #0x40DF, LSL #16
    0x00B85AA4: 0x1E221000,  # FMOV S0, #4.0
    0x00B85AAC: 0x942D831E,  # UnityEngine.Random.Range(float, float)
    0x00B85AB0: 0x1E380008,  # FCVTZS W8, S0
    0x00B85AD0: 0x97FEE655,  # person.set_fami(int)
    0x00B85ADC: 0x528000E1,  # MOVZ W1, #7
    0x00B85AE4: 0x97FEE650,  # person.set_fami(int)
    0x00B85AEC: 0x528001E1,  # MOVZ W1, #15
    0x00B85AF4: 0x97FEE650,  # person.addtag(int)
    0x00B85AFC: 0x9400000B,  # root.guestevent(person)
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def adrp_page(binary: bytes, segments: list[tuple[int, int, int, str]], address: int, register: int) -> int:
    word = read_word(binary, segments, address)
    if word & 0x9F000000 != 0x90000000 or word & 31 != register:
        raise ValueError(f"{address:#x} is not ADRP X{register}: {word:#010x}")
    immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
    return (address & ~0xFFF) + (sign_extend(immediate, 21) << 12)


def ldr_d_address(binary: bytes, segments: list[tuple[int, int, int, str]], address: int,
                  expected_rt: int, expected_rn: int) -> int:
    word = read_word(binary, segments, address)
    if word & 0xFFC00000 != 0xFD400000 or word & 31 != expected_rt or (word >> 5) & 31 != expected_rn:
        raise ValueError(f"{address:#x} is not an unsigned-offset LDR D: {word:#010x}")
    return adrp_page(binary, segments, 0x00B85A88, expected_rn) + (((word >> 10) & 0xFFF) * 8)


def conditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    word = read_word(binary, segments, address)
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{address:#x} is not a conditional branch: {word:#010x}")
    immediate = sign_extend((word >> 5) & 0x7FFFF, 19)
    return address + (immediate << 2)


def main() -> None:
    binary = UNITY.read_bytes()
    root_bytes = ROOT_DUMP.read_bytes()
    person_bytes = PERSON_DUMP.read_bytes()
    hashes = {
        "unityframework": (sha256(binary), EXPECTED_UNITY_SHA256),
        "cpp2il_root_dump": (sha256(root_bytes), EXPECTED_ROOT_SHA256),
        "cpp2il_person_dump": (sha256(person_bytes), EXPECTED_PERSON_SHA256),
    }
    for name, (actual, expected) in hashes.items():
        if actual != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {actual}")

    segments = macho_segments(binary)
    raw_words: dict[str, str] = {}
    for address, expected in RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 instruction changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        raw_words[hex(address)] = hex(actual)

    threshold_address = ldr_d_address(binary, segments, 0x00B85A8C, expected_rt=1, expected_rn=8)
    threshold_offset = file_offset_for_va(segments, threshold_address, 8)
    threshold = struct.unpack_from("<d", binary, threshold_offset)[0]
    if not math.isclose(threshold, 0.2, rel_tol=0, abs_tol=1e-15):
        raise ValueError(f"family-selection cutoff changed: expected 0.2, got {threshold}")

    movz = read_word(binary, segments, 0x00B85A98)
    movk = read_word(binary, segments, 0x00B85A9C)
    max_bits = ((movk >> 5) & 0xFFFF) << 16 | ((movz >> 5) & 0xFFFF)
    range_max = struct.unpack("<f", struct.pack("<I", max_bits))[0]
    if not math.isclose(range_max, 6.99, rel_tol=0, abs_tol=1e-6):
        raise ValueError(f"native float range maximum changed: expected 6.99, got {range_max}")
    if conditional_branch_target(binary, segments, 0x00B85A94) != 0x00B85AD8:
        raise ValueError("fami=7 fallback branch target changed")

    if branch_target(binary, segments, 0x00B85AAC) != 0x0016E6724:
        raise ValueError("random float range call target changed")
    if branch_target(binary, segments, 0x00B85AD0) != 0x00B3F424:
        raise ValueError("random-family setter call target changed")
    if branch_target(binary, segments, 0x00B85AE4) != 0x00B3F424:
        raise ValueError("fami=7 setter call target changed")
    if branch_target(binary, segments, 0x00B85AF4) != 0x00B3F434:
        raise ValueError("tag-15 adder call target changed")
    if branch_target(binary, segments, 0x00B85AFC) != 0x00B85B28:
        raise ValueError("root.guestevent call target changed")

    person_text = person_bytes.decode("utf-8")
    addtag_start = person_text.index("Method: System.Void addtag(System.Int32 n)")
    addtag_end = person_text.find("\nMethod: ", addtag_start + 1)
    addtag_method = person_text[addtag_start:addtag_end if addtag_end >= 0 else None]
    if "0x00B3F48C BL 0xB29F14" not in addtag_method or "Contains" in addtag_method:
        raise ValueError("person.addtag no longer directly appends through its mapped list call")
    if branch_target(binary, segments, 0x00B3F48C) != 0x00B29F14:
        raise ValueError("person.addtag list append target changed")

    result = {
        "evidence_version": 1,
        "target": {"app": "/Applications/建立门派.app", "version": "1.368 build 4",
                   "unityframework_sha256": hashes["unityframework"][0]},
        "authority": "shipped ARM64 code and constant pool, with hash-pinned Cpp2IL symbol listings",
        "family_branch": {
            "method": "root.exile(System.Int32 num)",
            "address_range": "0x00B85A80-0x00B85AFC",
            "random_source": "UnityEngine.Random.value, converted to Single",
            "family_path_condition": f"Random.value < {threshold}",
            "family_path": {
                "range": [4.0, range_max],
                "selection": "UnityEngine.Random.Range(float,float), then FCVTZS integer truncation",
                "setter": "person.set_fami(selected integer)",
            },
            "fallback_path": {"fami": 7, "tag_added": 15,
                               "tag_behavior": "person.addtag appends to its integer list; no duplicate check in the mapped method"},
            "shared_followup": "root.guestevent(person) is called after either family path",
            "tag_append": "person.addtag passes tag 15 to List<int>.Add without a preceding membership check",
            "verified_threshold_constant_address": hex(threshold_address),
            "verified_threshold_constant": threshold,
            "verified_range_max_float32": range_max,
            "instruction_words": raw_words,
        },
        "prototype_boundary": {
            "modeled": "fami threshold/range and fami=7 plus tag 15 mutation",
            "estimated": "Unity RNG state/call order and range draw; local injected RNG only reproduces branch shape/distribution",
            "unresolved": "root.guestevent scheduling and its downstream event/state effects",
        },
        "source_hashes": {name: actual for name, (actual, _expected) in hashes.items()},
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"output": str(OUTPUT.relative_to(PROJECT)), "family_threshold": threshold,
                      "family_range": [4.0, range_max], "fallback_fami": 7, "tag_added": 15,
                      "instruction_count": len(raw_words)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
