#!/usr/bin/env python3
"""Hash-pin person.relasetenemy and its person.adday death-path call site."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINARY = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
METADATA = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/"
    "global-metadata.dat"
)
ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_SOURCE = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
OUTPUT = ROOT / "research/evidence/native-person-relasetenemy-analysis.json"

EXPECTED_BINARY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"
EXPECTED_ISIL_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
EXPECTED_PERSON_SOURCE_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
EXPECTED_METHOD_SLICE_SHA256 = "d5db949799887baddfebeb25ebbce291eec6da1cff1ef4a1277fc1de62d7fe44"
EXPECTED_CALLSITE_WORD = 0x9400AA14
METHOD_START = 0x00B4C36C
METHOD_END = 0x00B4CA44
CALLSITE = 0x00B21B1C


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def method_block(text: str, signature: str) -> str:
    header = f"Method: {signature}"
    starts = [match.start() for match in re.finditer(re.escape(header), text)]
    require(len(starts) == 1, f"expected exactly one method {signature!r}, found {len(starts)}")
    start = starts[0]
    end = text.find("\nMethod: ", start + len(header))
    return text[start:end if end >= 0 else len(text)]


def decode_bl_target(address: int, instruction: int) -> int:
    require(instruction & 0xFC000000 == 0x94000000, f"expected BL at {address:#x}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def field_offset(source: str, declaration: str, offset: str) -> None:
    require(f"{declaration}; //Field offset: {offset}" in source,
            f"person.cs no longer declares {declaration} at {offset}")


def main() -> None:
    binary_bytes = BINARY.read_bytes()
    metadata_bytes = METADATA.read_bytes()
    isil_text = ISIL.read_text(encoding="utf-8")
    person_source = PERSON_SOURCE.read_text(encoding="utf-8")

    actual_hashes = {
        "unityframework_sha256": sha256(binary_bytes),
        "global_metadata_sha256": sha256(metadata_bytes),
        "person_isil_sha256": sha256(ISIL.read_bytes()),
        "person_source_sha256": sha256(PERSON_SOURCE.read_bytes()),
    }
    expected_hashes = {
        "unityframework_sha256": EXPECTED_BINARY_SHA256,
        "global_metadata_sha256": EXPECTED_METADATA_SHA256,
        "person_isil_sha256": EXPECTED_ISIL_SHA256,
        "person_source_sha256": EXPECTED_PERSON_SOURCE_SHA256,
    }
    for label, expected in expected_hashes.items():
        require(actual_hashes[label] == expected, f"{label} changed: {actual_hashes[label]}")

    signature = "System.Void relasetenemy(System.Int32 p0n)"
    block = method_block(isil_text, signature)
    required_instructions = [
        "0x00B4C36C SUB X31, X31, 0x70",
        "0x00B4C438 LDR W1, [X20 + 0x98]",
        "0x00B4C504 LDR W1, [X20 + 0x9C]",
        "0x00B4C5D0 LDR W1, [X20 + 0xA0]",
        "0x00B4C69C LDR W1, [X20 + 0xA4]",
        "0x00B4C440 BL 0xB727B0",
        "0x00B4C50C BL 0xB727B0",
        "0x00B4C5D8 BL 0xB727B0",
        "0x00B4C6A4 BL 0xB727B0",
        "0x00B4C494 LDR X0, [X8 + 0x150]",
        "0x00B4C4A8 BL 0xB29F14",
        "0x00B4C4E0 STRB W9, [X8 + 0x10]",
        "0x00B4C748 LDR X0, [X20 + 0xB0]",
        "0x00B4C8BC LDR X0, [X20 + 0xA8]",
        "0x00B4C7B4 BL 0xD0192C",
        "0x00B4C91C BL 0xD0192C",
        "0x00B4CA44 RET",
    ]
    for instruction in required_instructions:
        require(instruction in block, f"Cpp2IL listing changed: {instruction}")
    require(block.count("BL 0xB727B0") == 6, "expected checklive on four scalar links and both lists")
    require(block.count("BL 0xB29F14") == 6, "expected six enemy-list Remove calls")
    require(block.count("BL 0xCC027C") == 12, "expected two dictionary/list lookups per live relative")
    require(block.count("BL 0xD0192C") == 8, "expected indexed reads in apprentices and children loops")

    person_fields = [
        ("public int master", "0x98"),
        ("public int father", "0x9C"),
        ("public int mother", "0xA0"),
        ("public int partner", "0xA4"),
        ("public List<Int32> children", "0xA8"),
        ("public List<Int32> apprentices", "0xB0"),
        ("public List<Int32> enemy", "0x150"),
        ("public bool onchange", "0x10"),
    ]
    for declaration, offset in person_fields:
        field_offset(person_source, declaration, offset)

    addday = method_block(isil_text, "System.Void addday()")
    callsite_lines = [
        "0x00B21B00 LDUR W1, [X19 + 0x28]",
        "0x00B21B04 MOV X0, X20",
        "0x00B21B1C BL 0xB4C36C",
    ]
    for instruction in callsite_lines:
        require(instruction in addday, f"person.adday call-site listing changed: {instruction}")
    observed_callsite_word = struct.unpack_from("<I", binary_bytes, CALLSITE)[0]
    require(observed_callsite_word == EXPECTED_CALLSITE_WORD,
            f"person.adday relasetenemy call word changed: {observed_callsite_word:#010x}")
    require(decode_bl_target(CALLSITE, observed_callsite_word) == METHOD_START,
            "person.adday no longer calls person.relasetenemy at the pinned entry")

    method_slice = binary_bytes[METHOD_START:METHOD_END + 4]
    method_slice_sha256 = sha256(method_slice)
    require(method_slice_sha256 == EXPECTED_METHOD_SLICE_SHA256,
            f"person.relasetenemy raw instruction slice changed: {method_slice_sha256}")
    require(len(method_slice) == METHOD_END - METHOD_START + 4,
            "person.relasetenemy binary slice length changed")

    report = {
        "schema": "native-person-relasetenemy-analysis-v1",
        "status": "MAPPED_DIRECT_RELATIVE_ENEMY_CLEANUP",
        "target": {
            "bundle_id": "com.morluto.establishsect",
            "version": "1.0.9",
            "architecture": "arm64",
            **actual_hashes,
        },
        "evidence": {
            "authority": "shipped-artifact",
            "method": {
                "signature": "person.relasetenemy(System.Int32 p0n)",
                "virtual_address": "0x00B4C36C",
                "raw_instruction_range": ["0x00B4C36C", "0x00B4CA44"],
                "raw_instruction_slice_sha256": method_slice_sha256,
                "raw_instruction_bytes": len(method_slice),
                "Cpp2IL_method_instruction_count": 439,
            },
            "person_adday_call_site": {
                "virtual_address": "0x00B21B1C",
                "raw_word": f"0x{observed_callsite_word:08x}",
                "decoded_target": f"0x{decode_bl_target(CALLSITE, observed_callsite_word):08x}",
                "receiver": "X20 (partner person)",
                "argument": "X19 + 0x28 (current person ID)",
            },
            "native_behavior": {
                "candidate_order": ["master", "father", "mother", "partner", "apprentices in list order", "children in list order"],
                "candidate_gate": "root.checklive(candidateId), then skip candidateId == p0n",
                "mutation": "Resolve each live candidate from root.people; remove p0n once from candidate.enemy (List<int>.Remove); set candidate.onchange=true even when Remove finds no value.",
                "field_offsets": {
                    "master": "+0x98",
                    "father": "+0x9C",
                    "mother": "+0xA0",
                    "partner": "+0xA4",
                    "children": "+0xA8",
                    "apprentices": "+0xB0",
                    "enemy": "+0x150",
                    "onchange": "+0x10",
                },
            },
        },
        "prototype_status": {
            "status": "INTEGRATED_WITH_EXPLICIT_UNKNOWN_INPUTS",
            "implementation": "advanceNativeAddayPartnerBreakthrough invokes a hash-pinned relasetenemy projection after partner.dead(currentPerson.id); it uses nativeCheckLive, preserves scalar/list traversal order, removes only the passed person ID from relatives' enemy arrays, marks each visited relative changed, and stops at the first live relative whose enemy list is unknown.",
            "limitations": [
                "The prototype can only apply this operation when the deceased person's relationship snapshot and each visited live relative's enemy list are explicitly known.",
                "The surrounding native person.dead relation/event, legacy and equipment effects retain their separately tracked limitations.",
                "Unity process-state parity and controlled original-app output comparison are not established by static analysis.",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: hash-pinned person.relasetenemy cleanup; report={OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
