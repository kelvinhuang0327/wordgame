#!/usr/bin/env python3
"""Check whether dns.infopn has a direct managed-code consumer in the shipped dump."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
CS_ROOT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp"
ISIL_ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
OUTPUT = PROJECT / "research/evidence/native-infopn-consumer-analysis.json"

EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_CS_COUNT = 48
EXPECTED_CS_SET_SHA256 = "e091cafb610cbbfe314cfea4406e948e6f9a162f4864214467dbbdd2671d633f"
EXPECTED_ISIL_COUNT = 161
EXPECTED_ISIL_SET_SHA256 = "ae1f1e051e70227e9360c318875c96325dd0a6dd4f555d0a807364b7434ca4f4"
EXPECTED_INFOPN_INIT = {"value": 5, "native_field_offset": "0xbc", "store_va": "0xb2ea7c"}
EXPECTED_INIT_WORDS = {0xB2EA78: 0x528000A9, 0xB2EA7C: 0xB900BD09}

MEMORY_OPERAND = re.compile(r"\[(X\d+|SP|XZR) \+ 0x0?bc\]", re.IGNORECASE)
INSTRUCTION = re.compile(r"^\s*0x([0-9a-fA-F]+)\s+(.+?)\s*$")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_file_set(root: Path, suffix: str) -> tuple[int, str]:
    files = sorted(root.rglob(f"*{suffix}"))
    digest = hashlib.sha256()
    for path in files:
        relative = path.relative_to(root).as_posix().encode("utf-8")
        content = path.read_bytes()
        digest.update(len(relative).to_bytes(4, "big"))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(content)
    return len(files), digest.hexdigest()


def macho_segments(binary: bytes) -> list[tuple[int, int, int]]:
    magic, _, _, _, command_count, _, _, _ = struct.unpack_from("<IiiIIIII", binary, 0)
    if magic != 0xFEEDFACF:
        raise ValueError(f"UnityFramework is not little-endian Mach-O 64: {magic:#x}")
    result = []
    cursor = 32
    for _ in range(command_count):
        command, size = struct.unpack_from("<II", binary, cursor)
        if command == 0x19:
            vmaddr, _, fileoff, filesize = struct.unpack_from("<QQQQ", binary, cursor + 24)
            result.append((vmaddr, filesize, fileoff))
        cursor += size
    return result


def file_offset_for_va(segments: list[tuple[int, int, int]], address: int) -> int:
    for vmaddr, filesize, fileoff in segments:
        if vmaddr <= address < vmaddr + filesize:
            return fileoff + address - vmaddr
    raise ValueError(f"Virtual address {address:#x} is not file-backed")


def scan_isil() -> list[dict]:
    hits: list[dict] = []
    for path in sorted(ISIL_ROOT.rglob("*.txt")):
        method = None
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("Method: "):
                method = line[len("Method: "):]
                continue
            instruction = INSTRUCTION.match(line)
            if not instruction:
                continue
            operand = MEMORY_OPERAND.search(instruction.group(2))
            if operand:
                hits.append({
                    "file": path.relative_to(PROJECT).as_posix(),
                    "line": line_number,
                    "method": method,
                    "address": f"0x{int(instruction.group(1), 16):08x}",
                    "base_register": operand.group(1).upper(),
                    "instruction": instruction.group(2),
                })
    return hits


def main() -> None:
    binary = UNITY.read_bytes()
    binary_sha256 = sha256(binary)
    if binary_sha256 != EXPECTED_UNITY_SHA256:
        raise ValueError(f"UnityFramework SHA-256 changed: {binary_sha256}")

    cs_count, cs_digest = hash_file_set(CS_ROOT, ".cs")
    isil_count, isil_digest = hash_file_set(ISIL_ROOT, ".txt")
    if (cs_count, cs_digest) != (EXPECTED_CS_COUNT, EXPECTED_CS_SET_SHA256):
        raise ValueError(f"Cpp2IL C# dump changed: count={cs_count}, digest={cs_digest}")
    if (isil_count, isil_digest) != (EXPECTED_ISIL_COUNT, EXPECTED_ISIL_SET_SHA256):
        raise ValueError(f"Cpp2IL ISIL dump changed: count={isil_count}, digest={isil_digest}")

    static = json.loads(STATIC_DATA.read_text(encoding="utf-8"))["static_scalars"]["infopn"]
    observed_init = {
        "value": static["value"],
        "native_field_offset": static["native_field_offset"],
        "store_va": static["native"]["store_va"],
    }
    if observed_init != EXPECTED_INFOPN_INIT:
        raise ValueError(f"dns.infopn initializer evidence changed: {observed_init}")

    segments = macho_segments(binary)
    init_words = {
        address: struct.unpack_from("<I", binary, file_offset_for_va(segments, address))[0]
        for address in EXPECTED_INIT_WORDS
    }
    if init_words != EXPECTED_INIT_WORDS:
        raise ValueError(f"dns.infopn initializer instructions changed: {init_words}")

    source_references = []
    for path in sorted(CS_ROOT.rglob("*.cs")):
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\binfopn\b", line):
                source_references.append({
                    "file": path.relative_to(PROJECT).as_posix(),
                    "line": line_number,
                    "text": line.strip(),
                })
    expected_declaration = {
        "file": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs",
        "line": 29,
        "text": "public static int infopn; //Field offset: 0xBC",
    }
    if source_references != [expected_declaration]:
        raise ValueError(f"Unexpected C# infopn references: {source_references}")

    isil_hits = scan_isil()
    initializer_hits = [hit for hit in isil_hits if hit["address"] == "0x00b2ea7c"]
    non_stack_hits = [hit for hit in isil_hits if hit["base_register"] != "X31"]
    if len(isil_hits) != 15 or len(initializer_hits) != 1 or non_stack_hits != initializer_hits:
        raise ValueError(
            "Expected only the dns initializer to use a non-stack direct +0xBC operand; "
            f"found {len(isil_hits)} operand(s), {len(non_stack_hits)} non-stack operand(s)."
        )
    if initializer_hits[0]["method"] != "System.Void .cctor()" or initializer_hits[0]["instruction"] != "STR W9, [X8 + 0xBC]":
        raise ValueError(f"dns.infopn initializer operand changed: {initializer_hits[0]}")

    evidence = {
        "status": "PASS_HASH_PINNED_NO_DIRECT_MANAGED_CONSUMER_FOUND",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": binary_sha256,
        },
        "field": {
            "name": "dns.infopn",
            "declared_type": "Int32",
            "native_field_offset": "0xbc",
            "initialized_value": 5,
            "initializer_instructions": {
                "movz_w9_5": {"address": "0x00b2ea78", "raw_word": f"0x{init_words[0xB2EA78]:08x}"},
                "store": {"address": "0x00b2ea7c", "raw_word": f"0x{init_words[0xB2EA7C]:08x}"},
            },
        },
        "managed_dump_scan": {
            "authority": "shipped-artifact Cpp2IL output",
            "diffable_cs": {"file_count": cs_count, "aggregate_sha256": cs_digest},
            "isil": {"file_count": isil_count, "aggregate_sha256": isil_digest},
            "name_occurrences": source_references,
            "direct_offset_operands": isil_hits,
            "result": "The only source-name occurrence is the field declaration. The only non-stack [base + 0xBC] operand in the game-assembly ISIL dump is the dns..cctor initializer store; all other matches use X31 as the stack base.",
        },
        "limitations": [
            "This establishes no direct consumer in the hash-pinned Cpp2IL Assembly-CSharp outputs, not that the field is globally unused.",
            "Aliased field addresses, computed offsets, reflection, code in other assemblies, or behavior outside the analyzed dump are not excluded.",
            "No prototype behavior is assigned to infopn because no consumer semantics were recovered.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        "PASS_HASH_PINNED_NO_DIRECT_MANAGED_CONSUMER_FOUND: "
        f"scanned {cs_count} C# and {isil_count} ISIL files; "
        f"found {len(isil_hits)} direct +0xBC operands, including only the initializer outside stack locals; "
        f"wrote {OUTPUT.relative_to(PROJECT)}"
    )


if __name__ == "__main__":
    main()
