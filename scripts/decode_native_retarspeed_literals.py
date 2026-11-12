#!/usr/bin/env python3
"""Resolve root.retarspeed's IL2CPP string-literal handles from the shipped binary."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    adrp_target,
    add_target,
    branch_target,
    decode_movz_w,
    file_offset_for_va,
    macho_segments,
    metadata_tables,
)


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
OUTPUT = PROJECT / "research/evidence/native-work-retarspeed-literals.json"
ISIL_ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ISIL_STRING = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
RETARSPEED = 0x00BAFACC
EXPECTED_ISIL_ROOT_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_ISIL_STRING_SHA256 = "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7"

LITERAL_REFERENCES = [
    {"name": "work", "adrp": 0x00BAFAFC, "add": 0x00BAFB00, "register": 25},
    {"name": "boss", "adrp": 0x00BAFB04, "add": 0x00BAFB08, "register": 26},
    {"name": "tar", "adrp": 0x00BAFD04, "add": 0x00BAFD08, "register": 27},
    {"name": "lv", "adrp": 0x00BAFB64, "add": 0x00BAFB68, "register": 0},
    {"name": "p", "adrp": 0x00BAFB34, "add": 0x00BAFB38, "register": 0},
]

# Raw instruction addresses observed in the full, hash-pinned Cpp2IL ISIL
# method body. Each address is re-decoded from UnityFramework below; ISIL is
# used only to identify instruction sites and correlate the managed signature.
EXPECTED_LITERAL_REFERENCE_SITES = {
    "work": [0x00BAFAFC, 0x00BAFB40],
    "boss": [0x00BAFB04, 0x00BAFB4C],
    "tar": [0x00BAFB58, 0x00BAFD04],
    "lv": [0x00BAFB64, 0x00BAFFC0, 0x00BB00F0],
    "p": [0x00BAFB34, 0x00BB0020],
}

KEY_BUILDERS = [
    {
        "pattern": "work{num}boss",
        "components": ["work", "num.toString()", "boss"],
        "array_length": None,
        "array_allocation_instruction": None,
        "concat_instruction": 0x00BAFBA8,
        "concat_method_entry": 0x00E00B40,
    },
    {
        "pattern": "work{num}tar{target}boss",
        "components": ["work", "num.toString()", "tar", "target.toString()", "boss"],
        "array_length": 5,
        "array_allocation_instruction": 0x00BAFCA0,
        "concat_instruction": 0x00BAFD70,
        "concat_method_entry": 0x00E00EB4,
    },
    {
        "pattern": "work{num}tar{target}lv",
        "components": ["work", "num.toString()", "tar", "target.toString()", "lv"],
        "array_length": 5,
        "array_allocation_instruction": 0x00BAFF10,
        "concat_instruction": 0x00BAFFE0,
        "concat_method_entry": 0x00E00EB4,
    },
    {
        "pattern": "work{num}tar{target}p{index}",
        "components": ["work", "num.toString()", "tar", "target.toString()", "p", "index.toString()"],
        "array_length": 6,
        "array_allocation_instruction": 0x00BB015C,
        "concat_instruction": 0x00BB0250,
        "concat_method_entry": 0x00E00EB4,
    },
]

EXPECTED_KEY_CALLS = {
    "work{num}boss": [0x00BAFBA8, 0x00BAFC0C],
    "work{num}tar{target}boss": [0x00BAFD70, 0x00BAFE84],
    "work{num}tar{target}lv": [0x00BAFFE0, 0x00BB0110],
    "work{num}tar{target}p{index}": [0x00BB0250, 0x00BB03AC, 0x00BB0530],
}

EXPECTED_ARRAY_ALLOCATIONS = {
    0x00BAFCA4: 5,
    0x00BAFDC0: 5,
    0x00BAFF14: 5,
    0x00BB0010: 5,
    0x00BB0044: 5,
    0x00BB0160: 6,
    0x00BB02BC: 6,
    0x00BB0440: 6,
}


def read_word(binary: bytes, address: int, segments: list[tuple[int, int, int, str]]) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def parse_isil_method(text: str, signature: str) -> list[tuple[int, str]]:
    header = f"Method: {signature}"
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one hash-pinned ISIL method {header!r}, found {len(starts)}")
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith("Method: ")), len(lines))
    instructions = []
    for line in lines[start:end]:
        match = re.match(r"\s*0x([0-9A-Fa-f]+)\s+(.*)$", line)
        if match:
            instructions.append((int(match.group(1), 16), match.group(2)))
    if not instructions:
        raise ValueError(f"no addressed instructions in ISIL method {header!r}")
    return instructions


def resolve_literal_handle(binary: bytes, metadata: bytes, address: int,
                           segments: list[tuple[int, int, int, str]]) -> dict | None:
    """Decode a global IL2CPP usage handle only when it is a string literal."""
    encoded = struct.unpack_from("<Q", binary, file_offset_for_va(segments, address, 8))[0]
    usage_kind = (encoded & 0xE0000000) >> 29
    if usage_kind != 5:
        return None
    usage_value = encoded & 0x1FFFFFFF
    literal_index = usage_value >> 1
    literal_table, literal_table_size = metadata_tables(metadata)[0]
    literal_data, literal_data_size = metadata_tables(metadata)[1]
    if literal_table_size % 8 or literal_index >= literal_table_size // 8:
        raise ValueError(f"invalid string-literal index {literal_index} at {address:#x}")
    length, data_index = struct.unpack_from("<II", metadata, literal_table + literal_index * 8)
    if data_index + length > literal_data_size:
        raise ValueError(f"string-literal data range exceeds metadata at {address:#x}")
    return {
        "storage_address": hex(address),
        "encoded_usage": hex(encoded),
        "literal_index": literal_index,
        "value": metadata[literal_data + data_index:literal_data + data_index + length].decode("utf-8"),
    }


def scan_literal_references(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                            instructions: list[tuple[int, str]]) -> list[dict]:
    """Resolve raw ADRP/ADD globals referenced by a pinned managed-method body."""
    references = []
    for index, (pc, instruction) in enumerate(instructions):
        adrp = re.fullmatch(r"ADRP X(\d+), 0x[0-9a-fA-F]+", instruction)
        if not adrp:
            continue
        register = int(adrp.group(1))
        for add_pc, add_instruction in instructions[index + 1:index + 4]:
            if not re.fullmatch(rf"ADD X{register}, X{register}, 0x[0-9a-fA-F]+", add_instruction):
                continue
            storage_address = add_target(binary, add_pc, register, adrp_target(binary, pc, register))
            literal = resolve_literal_handle(binary, metadata, storage_address, segments)
            if literal is not None:
                references.append({
                    "name": literal["value"],
                    "reference_instructions": [hex(pc), hex(add_pc)],
                    **literal,
                })
            break
    return references


def verify_key_construction_sites(binary: bytes, segments: list[tuple[int, int, int, str]],
                                  instructions: list[tuple[int, str]],
                                  string_isil: str) -> dict:
    instruction_set = set(instructions)
    instruction_by_pc = dict(instructions)
    for pc, size in EXPECTED_ARRAY_ALLOCATIONS.items():
        allocation = pc - 4
        if (allocation, f"MOVZ W1, 0x{size:x}") not in instruction_set:
            raise ValueError(f"ISIL array length at {allocation:#x} is not {size}")
        if not re.fullmatch(r"BL 0xA549C4", instruction_by_pc.get(pc, ""), flags=re.IGNORECASE):
            raise ValueError(f"ISIL expected array allocation call at {pc:#x}")
        if branch_target(binary, segments, pc) != 0x00A549C4:
            raise ValueError(f"raw array allocation call target changed at {pc:#x}")
        if decode_movz_w(binary, segments, allocation, 1) != size:
            raise ValueError(f"raw array size changed at {allocation:#x}")

    expected_concat_targets = {
        site: (0x00E00B40 if key == "work{num}boss" else 0x00E00EB4)
        for key, sites in EXPECTED_KEY_CALLS.items()
        for site in sites
    }
    observed_concat_targets = {}
    for pc, expected_target in expected_concat_targets.items():
        if branch_target(binary, segments, pc) != expected_target:
            raise ValueError(f"raw string-concat target changed at {pc:#x}")
        observed_concat_targets[hex(pc)] = hex(expected_target)

    # Tie the two raw concat entries to their exact managed overload labels.
    concat_signatures = {
        "System.String Concat(System.String str0, System.String str1, System.String str2)": 0x00E00B40,
        "System.String Concat(System.String[] values)": 0x00E00EB4,
    }
    string_instructions = parse_isil_method(string_isil, "System.String Concat(System.String[] values)")
    if string_instructions[0][0] != 0x00E00EB4:
        raise ValueError("String.Concat(String[]) entry no longer matches its pinned native entry")
    three_string_instructions = parse_isil_method(
        string_isil, "System.String Concat(System.String str0, System.String str1, System.String str2)"
    )
    if three_string_instructions[0][0] != 0x00E00B40:
        raise ValueError("String.Concat(String,String,String) entry no longer matches its pinned native entry")

    observed_key_calls = {}
    for key, call_sites in EXPECTED_KEY_CALLS.items():
        for pc in call_sites:
            expected_target = concat_signatures[
                "System.String Concat(System.String str0, System.String str1, System.String str2)"
                if key == "work{num}boss" else "System.String Concat(System.String[] values)"
            ]
            if not re.fullmatch(rf"BL 0x{expected_target:x}", instruction_by_pc.get(pc, ""), flags=re.IGNORECASE):
                raise ValueError(f"ISIL concat call does not match {key} at {pc:#x}")
        observed_key_calls[key] = [hex(pc) for pc in call_sites]

    all_concat_sites = [
        pc for pc, instruction in instructions
        if re.fullmatch(r"BL 0x(?:E00B40|E00EB4)", instruction, flags=re.IGNORECASE)
    ]
    expected_all_concat_sites = sorted(pc for sites in EXPECTED_KEY_CALLS.values() for pc in sites)
    if sorted(all_concat_sites) != expected_all_concat_sites:
        raise ValueError(f"unexpected root.retarspeed string concat sites: {[hex(pc) for pc in all_concat_sites]}")

    return {
        "patterns": [
            {
                "value_pattern": builder["pattern"],
                "components_in_order": builder["components"],
                "concat_method": next(
                    signature for signature, address in concat_signatures.items()
                    if address == builder["concat_method_entry"]
                ),
                "array_length": builder["array_length"],
                "representative_array_allocation_instruction": (
                    hex(builder["array_allocation_instruction"])
                    if builder["array_allocation_instruction"] is not None else None
                ),
                "representative_concat_instruction": hex(builder["concat_instruction"]),
                "all_concat_instructions": observed_key_calls[builder["pattern"]],
            }
            for builder in KEY_BUILDERS
        ],
        "array_allocations": [
            {"instruction": hex(pc), "length": size, "branch_target": hex(0x00A549C4)}
            for pc, size in EXPECTED_ARRAY_ALLOCATIONS.items()
        ],
        "concat_targets": observed_concat_targets,
        "interpretation": {
            "lv_key_role": "The target-specific lv key is read as an integer bound compared with the zero-based contributor index.",
            "p_key_role": "The target-specific p{index} key is read for contributor indices before the person lookup and work-rate contribution path.",
            "boss_key_role": "The target-specific boss key is read on a separate path that resolves a person and reads the selected work rate.",
            "user_facing_role_names": "Not established by these key strings alone.",
        },
    }


def read_literal(binary: bytes, metadata: bytes, address: int, segments: list[tuple[int, int, int, str]]) -> dict:
    encoded = struct.unpack_from("<Q", binary, file_offset_for_va(segments, address, 8))[0]
    usage_kind = (encoded & 0xE0000000) >> 29
    usage_value = encoded & 0x1FFFFFFF
    if usage_kind != 5:
        raise ValueError(f"{address:#x} is not an IL2CPP string-literal usage handle: {encoded:#x}")

    # The shipped image's string-literal usage handles encode the descriptor
    # index in bits 1..28; bit 0 is set in the observed form.
    literal_index = usage_value >> 1
    tables = metadata_tables(metadata)
    literal_offset, literal_size = tables[0]
    literal_data_offset, literal_data_size = tables[1]
    if literal_size % 8:
        raise ValueError(f"unexpected IL2CPP string-literal table size: {literal_size:#x}")
    if literal_index >= literal_size // 8:
        raise ValueError(f"string-literal descriptor index out of range: {literal_index}")

    length, data_index = struct.unpack_from("<II", metadata, literal_offset + literal_index * 8)
    if data_index + length > literal_data_size:
        raise ValueError(f"string-literal data range exceeds the metadata table at index {literal_index}")
    value = metadata[literal_data_offset + data_index:literal_data_offset + data_index + length].decode("utf-8")
    return {
        "storage_address": hex(address),
        "encoded_usage": hex(encoded),
        "usage_kind": "StringLiteral",
        "literal_index": literal_index,
        "literal_length_bytes": length,
        "value": value,
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_isil_bytes = ISIL_ROOT.read_bytes()
    string_isil_bytes = ISIL_STRING.read_bytes()
    unity_digest = hashlib.sha256(binary).hexdigest()
    metadata_digest = hashlib.sha256(metadata).hexdigest()
    root_isil_digest = hashlib.sha256(root_isil_bytes).hexdigest()
    string_isil_digest = hashlib.sha256(string_isil_bytes).hexdigest()
    if unity_digest != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework digest does not match the analyzed 1.368 build")
    if metadata_digest != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat digest does not match the analyzed 1.368 build")
    if root_isil_digest != EXPECTED_ISIL_ROOT_SHA256:
        raise ValueError("Cpp2IL root ISIL digest does not match the reviewed method listing")
    if string_isil_digest != EXPECTED_ISIL_STRING_SHA256:
        raise ValueError("Cpp2IL System.String ISIL digest does not match the reviewed overload listing")

    root_isil = root_isil_bytes.decode("utf-8")
    string_isil = string_isil_bytes.decode("utf-8")
    method_instructions = parse_isil_method(root_isil, "System.Int32 retarspeed(System.Int32 num, System.Int32 tar)")
    if method_instructions[0][0] != RETARSPEED:
        raise ValueError("hash-pinned root.retarspeed entry changed")

    segments = macho_segments(binary)
    resolved = []
    for reference in LITERAL_REFERENCES:
        # Decode the original ARM64 ADRP/ADD pair to avoid depending on the
        # Cpp2IL ISIL decoder's known global-address disagreement in this build.
        storage_address = add_target(
            binary,
            int(reference["add"]),
            int(reference["register"]),
            adrp_target(binary, int(reference["adrp"]), int(reference["register"])),
        )
        literal = read_literal(binary, metadata, storage_address, segments)
        if literal["value"] != reference["name"]:
            raise ValueError(
                f"unexpected literal at {storage_address:#x}: expected {reference['name']!r}, "
                f"got {literal['value']!r}"
            )
        resolved.append({
            "name": reference["name"],
            "reference_instructions": [hex(int(reference["adrp"])), hex(int(reference["add"]))],
            **literal,
        })

    all_literal_references = scan_literal_references(binary, metadata, segments, method_instructions)
    observed_reference_sites: dict[str, list[int]] = {}
    for reference in all_literal_references:
        observed_reference_sites.setdefault(reference["name"], []).append(
            int(reference["reference_instructions"][0], 16)
        )
    observed_reference_sites = {
        name: sorted(sites) for name, sites in sorted(observed_reference_sites.items())
    }
    expected_reference_sites = {
        name: sorted(sites) for name, sites in sorted(EXPECTED_LITERAL_REFERENCE_SITES.items())
    }
    if observed_reference_sites != expected_reference_sites:
        raise ValueError(
            "raw literal-reference sites changed: "
            f"{ {name: [hex(site) for site in sites] for name, sites in observed_reference_sites.items()}!r}"
        )

    key_construction = verify_key_construction_sites(binary, segments, method_instructions, string_isil)

    # Establish the native key prefix from raw ARM64 instructions and the
    # method signature in Cpp2IL ISIL. At entry X1=num and X2=tar; STP stores
    # W2 then W1, so [SP+0xC] is num. That value is converted and concatenated
    # with the observed static literals work/boss before mydicint.get_Item.
    expected_words = {
        0x00BAFAF0: 0x290107E2,  # STP W2, W1, [SP, #8]
        0x00BAFB8C: 0x910033E0,  # ADD X0, SP, #12
        0x00BAFB90: 0xD2800001,  # MOVZ X1, #0
        0x00BAFB98: 0xAA0003E1,  # MOV X1, X0
        0x00BAFB9C: 0xF9400320,  # LDR X0, [X25]
        0x00BAFBA0: 0xF9400342,  # LDR X2, [X26]
        0x00BAFBA4: 0xD2800003,  # MOVZ X3, #0
    }
    observed_words = {address: read_word(binary, address, segments) for address in expected_words}
    if observed_words != expected_words:
        raise ValueError(f"root.retarspeed key construction changed: {observed_words!r}")
    key_instruction_targets = {
        "int32_to_string": branch_target(binary, segments, 0x00BAFB94),
        "string_concat": branch_target(binary, segments, 0x00BAFBA8),
        "mydicint_get_item": branch_target(binary, segments, 0x00BAFBC4),
    }
    expected_targets = {
        "int32_to_string": 0x00F5955C,
        "string_concat": 0x00E00B40,
        "mydicint_get_item": 0x00B2B388,
    }
    if key_instruction_targets != expected_targets:
        raise ValueError(f"root.retarspeed key-construction call targets changed: {key_instruction_targets!r}")

    result = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": unity_digest,
            "global_metadata_sha256": metadata_digest,
        },
        "method": {
            "managed_signature": "System.Int32 retarspeed(System.Int32 num, System.Int32 tar)",
            "entry_address": hex(RETARSPEED),
            "string_literal_references": resolved,
            "all_raw_string_literal_references": all_literal_references,
            "target_keyed_records": key_construction,
            "first_native_map_key": {
                "value_pattern": "work{num}boss",
                "raw_instructions": {
                    "save_num_and_tar": "0x00BAFAF0",
                    "convert_num_to_string": "0x00BAFB8C-0x00BAFB94",
                    "load_work_literal": "0x00BAFB9C",
                    "load_boss_literal": "0x00BAFBA0",
                    "concatenate": "0x00BAFBA8",
                    "lookup": "0x00BAFBC4",
                },
                "instruction_words": {hex(address): hex(word) for address, word in observed_words.items()},
                "call_targets": {name: hex(address) for name, address in key_instruction_targets.items()},
                "initial_stack_argument_mapping": {
                    "entry_registers": {"X1": "num", "X2": "tar"},
                    "instruction": "STP W2, W1, [X31 + 0x8]",
                    "stored_values": {"[X31+0x8]": "tar", "[X31+0xC]": "num"},
                },
            },
            "remaining_dynamic_key_semantics": "The target-specific keys and indexed lookup families are resolved as strings. Their exact user-facing role labels and parity of the complete selection/settlement flow are not established.",
        },
        "analysis": {
            "method": "Resolve every raw ARM64 ADRP/ADD string-literal reference in the complete method body using IL2CPP v31 metadata; cross-check key-construction sites, array lengths, and String.Concat overloads against hash-pinned Cpp2IL ISIL and the raw ARM64 branch targets.",
            "script": "scripts/decode_native_retarspeed_literals.py",
            "cpp2il_isil": {
                "root_method_sha256": root_isil_digest,
                "string_overloads_sha256": string_isil_digest,
                "role": "Pinned ISIL supplies complete method instruction coordinates and managed overload names; raw ARM64 determines literal addresses, instructions, and branch targets.",
            },
            "limitations": [
                "The exact user-facing role names associated with boss, lv, and p are not proven by the key strings alone.",
                "The full roster-selection ordering, malformed/missing-entry branches, and indirect/shared-state effects remain only partially analyzed. A separate hash-pinned flashworknum analysis confirms the retarspeed-derived per-slot speed key is read by cwtime.",
                "No original app execution or controlled input/output observation was performed.",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(
        f"Resolved {len(all_literal_references)} raw literal references and "
        f"{len(key_construction['patterns'])} root.retarspeed key patterns."
    )
    print(f"Wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
