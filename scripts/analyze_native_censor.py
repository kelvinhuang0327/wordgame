#!/usr/bin/env python3
"""Recover root.censor's literal list and replacement from pinned IL2CPP data."""

from __future__ import annotations

import collections
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

from decode_native_calendar import metadata_literal
from decode_native_checkprot import macho_stub_symbol, resolve_method_ref
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
OUTPUT = PROJECT / "research/evidence/native-censor-analysis.json"
SOURCE_OUTPUT = PROJECT / "src/native-censor-terms.mjs"

EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_STRING_ISIL_SHA256 = "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7"
CENSOR_METHOD = "Method: System.String censor(System.String input)"
STRING_REPLACE_METHOD = "Method: System.String Replace(System.String oldValue, System.String newValue)"
ADD_TARGET = 0x00B29F14
REPLACE_TARGET = 0x00E029D8
MEMCPY_STUB = 0x0197F928


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_instructions(path: Path, header: str) -> list[tuple[int, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    starts = [i for i, line in enumerate(lines) if line == header]
    if len(starts) != 1:
        raise ValueError(f"Expected one {header!r} in {path}, found {len(starts)}")
    start = starts[0]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    result = []
    for line in lines[start:end]:
        match = re.fullmatch(r"\s*0x([0-9A-Fa-f]+)\s+(.*)", line)
        if match:
            result.append((int(match.group(1), 16), match.group(2)))
    return result


def resolve_address_before(binary: bytes, instructions: list[tuple[int, str]], end: int, register: int) -> int:
    """Resolve a live ADRP plus ADD address register without trusting printed ADRP immediates."""
    offset = 0
    current = register
    cursor = end - 1
    while cursor >= 0:
        pc, instruction = instructions[cursor]
        adrp = re.fullmatch(rf"ADRP X{current}, 0x([0-9A-Fa-f]+)", instruction)
        if adrp:
            return adrp_target(binary, pc, current) + offset
        add = re.fullmatch(rf"ADD X(\d+), X(\d+), 0x([0-9A-Fa-f]+)", instruction)
        if add and int(add.group(1)) == current:
            offset += int(add.group(3), 16)
            current = int(add.group(2))
            cursor -= 1
            continue
        destination = re.match(r"(?:MOV|MOVZ|MOVK|ADRP|ADD|SUB|LDR|LDRB|LDRH|LDRSW|CSEL|AND|ORR|EOR|LSL|LSR|UBFX) [WX](\d+)\b", instruction)
        if destination and int(destination.group(1)) == current:
            raise ValueError(f"X{current} was overwritten before its static address at {pc:#x}")
        if instruction.startswith("BL ") and current <= 18:
            raise ValueError(f"caller-saved X{current} crossed a call before its address load")
        cursor -= 1
    raise ValueError(f"no ADRP base found for X{register}")


def loaded_handle(binary: bytes, segments: list[tuple[int, int, int, str]],
                  instructions: list[tuple[int, str]], call_index: int, target_register: int) -> tuple[int, int]:
    load_index = None
    base_register = None
    for index in range(call_index - 1, max(-1, call_index - 9), -1):
        match = re.fullmatch(rf"LDR X{target_register}, \[X(\d+)\]", instructions[index][1])
        if match:
            load_index = index
            base_register = int(match.group(1))
            break
    if load_index is None or base_register is None:
        raise ValueError(f"could not find LDR X{target_register} before call {instructions[call_index][0]:#x}")
    address = resolve_address_before(binary, instructions, load_index, base_register)
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, address, 8))[0]
    return address, handle


def decode_literal(handle: int, metadata: bytes) -> tuple[int, str]:
    usage_kind = (handle & 0xE0000000) >> 29
    if usage_kind != 5:
        raise ValueError(f"expected StringLiteral usage kind 5, got {usage_kind} ({handle:#x})")
    literal_index = (handle & 0x1FFFFFFF) >> 1
    literal, _length, _data_index = metadata_literal(metadata, literal_index)
    return literal_index, literal


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_bytes = ROOT_ISIL.read_bytes()
    string_bytes = STRING_ISIL.read_bytes()
    expected = {
        "UnityFramework": (sha256(binary), EXPECTED_UNITY_SHA256),
        "global-metadata.dat": (sha256(metadata), EXPECTED_METADATA_SHA256),
        "root.txt": (sha256(root_bytes), EXPECTED_ROOT_ISIL_SHA256),
        "String.txt": (sha256(string_bytes), EXPECTED_STRING_ISIL_SHA256),
    }
    for name, (actual, pinned) in expected.items():
        if actual != pinned:
            raise ValueError(f"{name} SHA-256 changed: expected {pinned}, got {actual}")

    segments = macho_segments(binary)
    instructions = method_instructions(ROOT_ISIL, CENSOR_METHOD)
    string_instructions = method_instructions(STRING_ISIL, STRING_REPLACE_METHOD)
    if not any(pc == REPLACE_TARGET for pc, _ in string_instructions):
        raise ValueError(f"String.Replace entry moved from {REPLACE_TARGET:#x}")
    if not any(pc == 0x00B5CB60 and instruction.lower() == f"bl {REPLACE_TARGET:#x}" for pc, instruction in instructions):
        raise ValueError("root.censor no longer calls the pinned System.String.Replace overload")

    add_calls = [index for index, (_pc, instruction) in enumerate(instructions)
                 if instruction.lower() == f"bl {ADD_TARGET:#x}"]
    if len(add_calls) != 326:
        raise ValueError(f"expected 326 root.censor List.Add calls, got {len(add_calls)}")

    terms = []
    add_method_slots = []
    for index in add_calls:
        pc = instructions[index][0]
        slot, handle = loaded_handle(binary, segments, instructions, index, 1)
        literal_index, literal = decode_literal(handle, metadata)
        method_slot, method_handle = loaded_handle(binary, segments, instructions, index, 2)
        terms.append({
            "order": len(terms),
            "call_va": hex(pc),
            "literal_slot_va": hex(slot),
            "literal_index": literal_index,
            "term": literal,
        })
        add_method_slots.append((method_slot, method_handle))

    if any(not row["term"] for row in terms):
        raise ValueError("root.censor contains an empty search term")
    if len(set(row["term"] for row in terms)) != 303:
        raise ValueError("root.censor literal term inventory changed")
    if len(set(add_method_slots)) != 1:
        raise ValueError("List.Add generic method context varied across term insertions")

    list_add_slot, list_add_handle = add_method_slots[0]
    list_add = resolve_method_ref(binary, metadata, segments, list_add_slot)
    if list_add.get("declaring_type") != "System.Collections.Generic.List`1" or list_add.get("method_name") != "Add":
        raise ValueError(f"unexpected censor list insertion method: {list_add}")

    replace_call_index = next(index for index, (pc, instruction) in enumerate(instructions)
                              if pc == 0x00B5CB60 and instruction.lower() == f"bl {REPLACE_TARGET:#x}")
    replacement_slot, replacement_handle = loaded_handle(binary, segments, instructions, replace_call_index, 2)
    replacement_index, replacement = decode_literal(replacement_handle, metadata)
    if replacement != "***":
        raise ValueError(f"expected censor replacement '***', got {replacement!r}")

    memcpy_symbol = macho_stub_symbol(binary, MEMCPY_STUB)
    if memcpy_symbol != "_memcpy":
        raise ValueError(f"expected native old-value construction copy to use _memcpy, got {memcpy_symbol}")
    if not any(pc == 0x00B5CB48 and instruction.lower() == "bl 0x197f928" for pc, instruction in instructions):
        raise ValueError("native old-value construction no longer uses the pinned _memcpy stub")

    root_at = {pc: instruction for pc, instruction in instructions}
    root_return_words = {
        0x00B5CABC: "LDR X0, [X31 + 0x8]",
        0x00B5CAC0: "MOV X19, X0",
        0x00B5CB58: "MOV X0, X19",
        0x00B5CB60: "BL 0xE029D8",
        0x00B5CB64: "B 0xB5CAC0",
        0x00B5CB7C: "MOV X0, X19",
        0x00B5CB9C: "RET",
    }
    for pc, expected_instruction in root_return_words.items():
        actual = root_at.get(pc, "").upper()
        if actual != expected_instruction.upper():
            raise ValueError(f"root.censor return dataflow changed at {pc:#x}: {actual!r}")
    if any("STR X0, [X31 + 0x8]" in instruction for pc, instruction in instructions if pc != 0x00B59D38):
        raise ValueError("root.censor now stores a String.Replace result back into the input local")

    replace_at = {pc: instruction for pc, instruction in string_instructions}
    replace_return_words = {
        0x00E02C90: "BL 0xE02D88",
        0x00E02C94: "MOV X19, X0",
        0x00E02CBC: "MOV X0, X19",
        0x00E02CDC: "RET",
    }
    for pc, expected_instruction in replace_return_words.items():
        actual = replace_at.get(pc, "").upper()
        if actual != expected_instruction.upper():
            raise ValueError(f"System.String.Replace result flow changed at {pc:#x}: {actual!r}")

    analysis = {
        "status": "PARTIAL_WITH_LIMITATIONS",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
        },
        "source_sha256": {name: pair[0] for name, pair in expected.items()},
        "method": {
            "name": "root.censor(System.String input)",
            "entry_va": "0x00b59d18",
            "list_add_call_count": len(terms),
            "unique_literal_count": len(set(row["term"] for row in terms)),
            "list_add_method": list_add,
            "replacement": {
                "value": replacement,
                "literal_index": replacement_index,
                "usage_handle": hex(replacement_handle),
                "storage_va": hex(replacement_slot),
            },
            "replace_overload": "System.String.Replace(System.String oldValue, System.String newValue)",
            "replace_entry_va": hex(REPLACE_TARGET),
            "old_value_construction": {
                "native_helper_stub": hex(MEMCPY_STUB),
                "resolved_stub_symbol": memcpy_symbol,
                "status": "The oldValue is passed from a stack temporary prepared through a helper and memcpy; its exact characters remain unresolved, so exceptional behavior is not claimed.",
            },
            "return_dataflow": {
                "loop_reloads_original_input": True,
                "replace_return_saved_back_to_input": False,
                "replace_return_value": "System.String.Replace returns through X0 after String.ReplaceHelper.",
                "root_censor_returns": "X19, which holds the original input loaded from the argument stack slot.",
                "normal_string_output_changes": False,
            },
            "terms_in_native_add_order": [row["term"] for row in terms],
            "term_call_sites": terms,
            "inference_boundary": "The native output dataflow discards each String.Replace result and returns the original input. The helper-built oldValue contents and any exceptional behavior they could cause remain unknown; controlled original-runtime output was not observed.",
        },
        "controlled_original_runtime_output": "not_observed",
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    source = (
        "// Generated by scripts/analyze_native_censor.py from the hash-pinned target.\n"
        "// Preserve native insertion order, including duplicate literal entries.\n"
        "export const NATIVE_CENSOR_TERMS = Object.freeze("
        + json.dumps([row["term"] for row in terms], ensure_ascii=False, indent=2)
        + ");\n"
        f"export const NATIVE_CENSOR_REPLACEMENT = {json.dumps(replacement, ensure_ascii=False)};\n"
    )
    SOURCE_OUTPUT.write_text(source, encoding="utf-8")
    print(json.dumps({
        "status": analysis["status"],
        "term_count": len(terms),
        "unique_term_count": analysis["method"]["unique_literal_count"],
        "replacement": replacement,
        "list_add": f"{list_add['declaring_type']}.{list_add['method_name']}",
        "old_value_contents_verified": False,
        "returns_original_input": True,
        "evidence": str(OUTPUT.relative_to(PROJECT)),
        "runtime_source": str(SOURCE_OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, IndexError, struct.error) as error:
        print(f"native censor analysis failed: {error}", file=sys.stderr)
        raise SystemExit(1)
