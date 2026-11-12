#!/usr/bin/env python3
"""Resolve the native person.equip constructor values through FieldRVA metadata."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

from analyze_native_person_constructor_defaults import disassembly_instructions, method_body
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    METADATA_REGISTRATION_VA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_field_rva,
    file_offset_for_va,
    ldr_base,
    macho_segments,
    metadata_tables,
    u32,
    u64,
)

PROJECT = Path(__file__).resolve().parents[1]
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
OUTPUT = PROJECT / "research/evidence/native-person-equipment-constructor-analysis.json"

EXPECTED_HASHES = {
    "UnityFramework": EXPECTED_UNITY_SHA256,
    "global-metadata.dat": EXPECTED_METADATA_SHA256,
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
}

CONSTRUCTOR_INSTRUCTIONS = {
    0x00B4CCA0: "ADRP X23, 0x12E8000",
    0x00B4CCA4: "ADD X23, X23, 0x8",
    0x00B4CCA8: "LDR X0, [X23]",
    0x00B4CCAC: "MOVZ W1, 0x5",
    0x00B4CCB0: "BL 0xA549C4",
    0x00B4CCB4: "MOV X20, X0",
    0x00B4CCB8: "ADRP X8, 0x130B000",
    0x00B4CCBC: "ADD X8, X8, 0x268",
    0x00B4CCC0: "LDR X1, [X8]",
    0x00B4CCC4: "MOVZ X2, 0x0",
    0x00B4CCC8: "BL 0xE86EB0",
    0x00B4CCCC: "MOV X0, X19",
    0x00B4CCD0: "STR X20, [X0 + 0xC8]!",
    0x00B4CCD4: "MOV X1, X20",
    0x00B4CCD8: "BL 0xA548A8",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def metadata_defaults(metadata: bytes, tables: dict[int, tuple[int, int]]) -> dict[int, list[tuple[int, int]]]:
    offset, size = tables[7]
    if size % 12:
        raise ValueError("IL2CPP v31 FieldDefault row size changed")
    defaults: dict[int, list[tuple[int, int]]] = {}
    for row in range(size // 12):
        field_index, value_type_index, data_index = struct.unpack_from("<iii", metadata, offset + row * 12)
        if data_index >= 0:
            defaults.setdefault(field_index, []).append((value_type_index, data_index))
    return defaults


def check_instructions(actual: dict[int, str], expected: dict[int, str], label: str) -> None:
    for pc, instruction in expected.items():
        if actual.get(pc, "").casefold() != instruction.casefold():
            raise ValueError(f"{label} at {pc:#x} changed: expected {instruction!r}, got {actual.get(pc)!r}")


def creator_field_references(instructions: dict[int, str]) -> list[dict[str, str]]:
    found = []
    for pc, instruction in instructions.items():
        if any(f"+ 0x{offset:X}" in instruction for offset in (0xC8,)) and "[X31 +" not in instruction:
            found.append({"address": hex(pc), "instruction": instruction})
    return found


def main() -> None:
    paths = {
        "UnityFramework": UNITY,
        "global-metadata.dat": METADATA,
        "person.txt": PERSON_DUMP,
        "root.txt": ROOT_DUMP,
        "person.cs": PERSON_FIELDS,
    }
    sources = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(data) for name, data in sources.items()}
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    person_fields = sources["person.cs"].decode("utf-8")
    if "public Int32[] equip; //Field offset: 0xC8" not in person_fields:
        raise ValueError("person.equip declaration or field offset changed")
    person_text = sources["person.txt"].decode("utf-8")
    root_text = sources["root.txt"].decode("utf-8")
    constructor = disassembly_instructions(method_body(person_text, "System.Void .ctor()"))
    creator = disassembly_instructions(method_body(root_text, "person creatperson(System.Int32 type, System.Int32 level)"))
    creator_name = disassembly_instructions(method_body(root_text, "System.Void creatname(person p0, System.Int32 type)"))
    set_linggen = disassembly_instructions(method_body(person_text, "System.Void set_linggen(System.Int32 value)"))
    add_tag = disassembly_instructions(method_body(person_text, "System.Void addtag(System.Int32 n)"))
    add_book_effects = disassembly_instructions(method_body(person_text, "System.Void addbookeff()"))
    add_book_effect = disassembly_instructions(method_body(person_text, "System.Void addabookeff(book book1)"))
    check_instructions(constructor, CONSTRUCTOR_INSTRUCTIONS, "person..ctor equip initializer")

    binary, metadata = sources["UnityFramework"], sources["global-metadata.dat"]
    segments = macho_segments(binary)
    tables = metadata_tables(metadata)
    registration = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    type_count = u64(binary, registration + 6 * 8)
    type_list_va = u64(binary, registration + 7 * 8) & 0xFFFFFFFFF
    if not type_count or not type_list_va:
        raise ValueError("IL2CPP MetadataRegistration type list is missing")

    handle_register = 8
    handle_page = adrp_target(binary, 0x00B4CCB8, handle_register)
    handle_va = add_target(binary, 0x00B4CCBC, handle_register, handle_page)
    if ldr_base(binary, segments, 0x00B4CCC0, expected_rt=1) != handle_register:
        raise ValueError("person.equip FieldInfo handle is loaded through a different register")
    if branch_target(binary, segments, 0x00B4CCB0) != 0xA549C4:
        raise ValueError("person.equip array allocation target changed")
    if branch_target(binary, segments, 0x00B4CCC8) != 0xE86EB0:
        raise ValueError("person.equip InitializeArray call target changed")
    if u32(binary, file_offset_for_va(segments, 0x00B4CCD0, 4)) != 0xF80C8C14:
        raise ValueError("person.equip constructor pre-indexed store word changed")

    field_rva = decode_field_rva(
        binary, metadata, segments, tables, type_list_va,
        metadata_defaults(metadata, tables), handle_va,
    )
    if (field_rva.get("status") != "resolved" or field_rva.get("field_rva_status") != "resolved"
            or field_rva.get("length_bytes") != 20 or not field_rva.get("field_name_matches_blob_sha256")):
        raise ValueError(f"person.equip FieldInfo/FieldRVA did not resolve exactly: {field_rva}")
    values = field_rva.get("values_int32")
    if values != [-1] * 5:
        raise ValueError(f"person.equip constructor values changed: {values!r}")

    creator_methods = {
        "root.creatperson": creator,
        "root.creatname": creator_name,
        "person.set_linggen": set_linggen,
        "person.addtag": add_tag,
        "person.addbookeff": add_book_effects,
        "person.addabookeff": add_book_effect,
    }
    accesses = {name: creator_field_references(instructions) for name, instructions in creator_methods.items()}
    if any(accesses.values()):
        raise ValueError(f"Mapped sparse-repair creator/helper bodies access person.equip: {accesses}")
    set_equip_calls = {
        name: [hex(pc) for pc, instruction in instructions.items()
               if instruction.casefold() == "bl 0xb3f4b0"]
        for name, instructions in creator_methods.items()
    }
    if any(set_equip_calls.values()):
        raise ValueError(f"Mapped sparse-repair creator/helper bodies call person.setequip: {set_equip_calls}")

    report = {
        "status": "PASS_HASH_PINNED_PERSON_EQUIP_CONSTRUCTOR_FIELDRVA",
        "target": {
            "app_version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["UnityFramework"],
            "metadata_sha256": hashes["global-metadata.dat"],
        },
        "source_hashes": {name: hashes[name] for name in ("person.txt", "root.txt", "person.cs")},
        "person_equip": {
            "field": "person.equip",
            "offset": "0xC8",
            "element_type": "System.Int32",
            "length": 5,
            "constructor_values": values,
            "initializer": "new Int32[5] followed by RuntimeHelpers.InitializeArray using the resolved FieldInfo/FieldRVA",
            "field_info_va": hex(handle_va),
            "field_rva": {key: field_rva[key] for key in (
                "encoded_usage", "usage_kind", "field_ref_index", "declaring_type",
                "local_field_index", "global_field_index", "field_token", "static_blob_field_name",
                "value_type", "metadata_offset", "length_bytes", "sha256", "field_name_matches_blob_sha256",
            )},
            "instruction_words": {
                hex(pc): hex(u32(binary, file_offset_for_va(segments, pc, 4)))
                for pc in CONSTRUCTOR_INSTRUCTIONS
            },
        },
        "sparse_repair_creator_route": {
            "scope": "root.creatperson plus the identified creatname/set_linggen/addtag/addbookeff/addabookeff bodies",
            "person_equip_field_accesses": accesses,
            "person_setequip_calls": set_equip_calls,
            "candidate_gate": "The prototype projects equip=[-1,-1,-1,-1,-1] only when all five local equipment slots are known empty.",
            "confidence": "hash-pinned-derived-static",
        },
        "limitations": [
            "The scan covers the pinned constructor and identified direct creator/helper bodies; indirect, reflective, or later gameplay mutations remain outside the sparse-repair constructor projection.",
            "This mapping establishes the native row's empty-equipment constructor value only; it does not establish generated .sa acceptance or original-app reload behavior.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "field_info_va": hex(handle_va),
                      "constructor_values": values, "report": str(OUTPUT.relative_to(PROJECT))}))


if __name__ == "__main__":
    main()
