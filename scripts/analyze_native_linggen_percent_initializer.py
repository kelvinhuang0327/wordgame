#!/usr/bin/env python3
"""Verify root.percent's native array initializer and its candidate FieldRVA."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    METADATA_REGISTRATION_VA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_field_rva,
    decode_movz_w,
    file_offset_for_va,
    macho_segments,
    metadata_tables,
    store_offset,
    u32,
    u64,
)

ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PRIVATE_DETAILS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/_PrivateImplementationDetails_.cs"
OUTPUT = PROJECT / "research/evidence/native-linggen-percent-initializer-analysis.json"

EXPECTED_SOURCE_HASHES = {
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "_PrivateImplementationDetails_.cs": "95e25e267ec6667928ee92b9e5a7788f613d051fb61e363c7aec727e32302568",
}

ARRAY_LENGTH_PC = 0x00BE14C8
ARRAY_CREATE_CALL_PC = 0x00BE14CC
FIELD_HANDLE_LOAD_PC = 0x00BE14D4
INITIALIZE_ARRAY_CALL_PC = 0x00BE14DC
PERCENT_FIELD_STORE_PC = 0x00BE14E0
HANDLE_PAGE_PC = 0x00BE145C
HANDLE_ADD_PC = 0x00BE1460


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def disassembly_instructions(body: str) -> dict[int, str]:
    disassembly = body.split("\nISIL:", 1)[0]
    found = {}
    for line in disassembly.splitlines():
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line)
        if match:
            found[int(match.group(1), 16)] = match.group(2)
    return found


def field_rva_defaults(metadata: bytes, tables: dict[int, tuple[int, int]]) -> dict[int, list[tuple[int, int]]]:
    offset, size = tables[7]
    if size % 12:
        raise ValueError("Unexpected IL2CPP v31 FieldRVA table stride")
    defaults: dict[int, list[tuple[int, int]]] = {}
    for row in range(size // 12):
        field_index, type_index, data_index = struct.unpack_from("<iii", metadata, offset + row * 12)
        if data_index >= 0:
            defaults.setdefault(field_index, []).append((type_index, data_index))
    return defaults


def private_static_array_rows(text: str) -> list[dict]:
    pattern = re.compile(
        r"internal static readonly __StaticArrayInitTypeSize=(\d+) (\w+); "
        r"//Field offset: (0x[0-9a-fA-F]+) \|\| Has Field RVA \(address hidden for diffability\) "
        r"\|\| Field RVA Decoded \(hex blob\): \[([0-9a-fA-F ]+)\]"
    )
    rows = []
    for size_text, name, offset_text, blob_text in pattern.findall(text):
        blob = bytes.fromhex(blob_text)
        size = int(size_text)
        if len(blob) != size:
            raise ValueError(f"{name}: decoded FieldRVA length {len(blob)} differs from declared {size}")
        values = list(struct.unpack(f"<{size // 4}i", blob)) if size % 4 == 0 else None
        blob_hash = sha256(blob)
        if name.lower() != blob_hash:
            raise ValueError(f"{name}: static field name does not match its FieldRVA SHA-256")
        rows.append({"field_name": name, "field_offset": offset_text, "length_bytes": size,
                     "sha256": blob_hash, "values_int32": values})
    return rows


def main() -> None:
    sources = {
        "unityframework": UNITY.read_bytes(),
        "global_metadata": METADATA.read_bytes(),
        "root.txt": ROOT_DUMP.read_bytes(),
        "root.cs": ROOT_FIELDS.read_bytes(),
        "_PrivateImplementationDetails_.cs": PRIVATE_DETAILS.read_bytes(),
    }
    hashes = {name: sha256(data) for name, data in sources.items()}
    if hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned 1.368 target")
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat SHA-256 differs from the pinned 1.368 target")
    for name, expected in EXPECTED_SOURCE_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    root_text = sources["root.txt"].decode("utf-8")
    root_fields = sources["root.cs"].decode("utf-8")
    private_text = sources["_PrivateImplementationDetails_.cs"].decode("utf-8")
    ctor = disassembly_instructions(method_body(root_text, "System.Void .ctor()"))
    creatperson = disassembly_instructions(method_body(root_text, "person creatperson(System.Int32 type, System.Int32 level)"))

    field_match = re.search(r"private Int32\[\] percent; //Field offset: (0x[0-9A-Fa-f]+)", root_fields)
    if not field_match or int(field_match.group(1), 16) != 0x128:
        raise ValueError("root.percent declaration or field offset changed")
    if ctor.get(ARRAY_LENGTH_PC) != "MOVZ W1, 0x8":
        raise ValueError("root..ctor no longer allocates an 8-element array at the pinned initializer site")
    if ctor.get(FIELD_HANDLE_LOAD_PC) != "LDR X1, [X27]":
        raise ValueError("root..ctor FieldInfo argument source changed")
    if ctor.get(INITIALIZE_ARRAY_CALL_PC) != "BL 0xE86EB0":
        raise ValueError("root..ctor no longer calls the pinned RuntimeHelpers.InitializeArray target")
    if ctor.get(PERCENT_FIELD_STORE_PC) != "STR X20, [X19 + 0x128]":
        raise ValueError("root..ctor no longer stores the initialized array into root.percent")
    if "0x00B55F20 LDR X10, [X21 + 0x128]" not in root_text:
        raise ValueError("root.creatperson no longer reads the declared percent field at +0x128")

    binary = sources["unityframework"]
    metadata = sources["global_metadata"]
    segments = macho_segments(binary)
    if decode_movz_w(binary, segments, ARRAY_LENGTH_PC, expected_rd=1) != 8:
        raise ValueError("Raw ARM64 array length no longer decodes to eight")
    if branch_target(binary, segments, ARRAY_CREATE_CALL_PC) != 0x00A549C4:
        raise ValueError("Raw ARM64 array allocation call target changed")
    if branch_target(binary, segments, INITIALIZE_ARRAY_CALL_PC) != 0x00E86EB0:
        raise ValueError("Raw ARM64 InitializeArray call target changed")
    if store_offset(binary, segments, PERCENT_FIELD_STORE_PC, expected_rt=20, expected_rn=19) != 0x128:
        raise ValueError("Raw ARM64 root.percent store offset changed")

    handle_base_register = 27
    handle_page = adrp_target(binary, HANDLE_PAGE_PC, handle_base_register)
    handle_source_va = add_target(binary, HANDLE_ADD_PC, handle_base_register, handle_page)
    if handle_page != 0x01E57000 or handle_source_va != 0x01E57288:
        raise ValueError("Raw ARM64 FieldInfo source address changed")
    if u32(binary, file_offset_for_va(segments, FIELD_HANDLE_LOAD_PC, 4)) == 0:
        raise ValueError("FieldInfo argument load has an invalid instruction word")

    candidates = [row for row in private_static_array_rows(private_text)
                  if row["length_bytes"] == 32 and row["values_int32"] is not None
                  and all(value >= 0 for value in row["values_int32"])
                  and sum(row["values_int32"]) == 100]
    if len(candidates) != 1:
        raise ValueError(f"Expected one non-negative eight-Int32 100-point FieldRVA, found {len(candidates)}")
    candidate = candidates[0]
    if candidate["field_name"] != "A2D33D013C908CCBDE591782E65A50D8E72D26181A84683D86FF7576FBF9D50C":
        raise ValueError("Unique 100-point FieldRVA candidate changed")
    if candidate["values_int32"] != [39, 20, 20, 7, 7, 3, 3, 1]:
        raise ValueError("Unique 100-point FieldRVA candidate values changed")

    tables = metadata_tables(metadata)
    registration_offset = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    type_list_va = u64(binary, registration_offset + 7 * 8) & 0xFFFFFFFFF
    handle_resolution = decode_field_rva(
        binary, metadata, segments, tables, type_list_va,
        field_rva_defaults(metadata, tables), handle_source_va,
    )
    if handle_resolution.get("status") != "resolved":
        raise ValueError(f"root.percent FieldInfo did not resolve to a FieldRVA: {handle_resolution}")
    if handle_resolution.get("static_blob_field_name") != candidate["field_name"]:
        raise ValueError("root.percent FieldInfo resolved to a different static blob than the candidate")
    if handle_resolution.get("values_int32") != candidate["values_int32"]:
        raise ValueError("root.percent FieldRVA values differ from the unique 100-point candidate")

    report = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": 4,
            "architecture": "arm64", "unityframework_sha256": hashes["unityframework"],
            "metadata_sha256": hashes["global_metadata"],
        },
        "analysis": {
            "field": {"name": "root.percent", "type": "Int32[8]", "native_field_offset": "0x128",
                      "constructor_store_va": hex(PERCENT_FIELD_STORE_PC), "creatperson_read_va": "0x00B55F20"},
            "initializer": {
                "method": "root..ctor", "array_length": 8,
                "array_create_call_va": hex(ARRAY_CREATE_CALL_PC),
                "initialize_array_call_va": hex(INITIALIZE_ARRAY_CALL_PC),
                "field_handle_load_va": hex(FIELD_HANDLE_LOAD_PC),
                "field_handle_source_va": hex(handle_source_va),
                "percent_field_store_va": hex(PERCENT_FIELD_STORE_PC),
                "raw_arm64_targets_verified": True,
            },
            "fieldrva_candidates": {
                "private_implementation_details_fieldrva_count": len(private_static_array_rows(private_text)),
                "eight_int32_nonnegative_sum_100_candidate_count": len(candidates),
                "unique_candidate": candidate,
                "candidate_to_root_percent_association": "CONFIRMED_BY_FIELDREF_FIELDDEF_AND_FIELDRVA",
            },
            "field_handle_resolution": {
                "status": handle_resolution.get("status"),
                "metadata_usage_kind": handle_resolution.get("usage_kind"),
                "metadata_usage_encoded": handle_resolution.get("encoded_usage"),
                "field_ref_index": handle_resolution.get("field_ref_index"),
                "declaring_type": handle_resolution.get("declaring_type"),
                "field_token": handle_resolution.get("field_token"),
                "static_blob_field_name": handle_resolution.get("static_blob_field_name"),
                "fieldrva_sha256": handle_resolution.get("sha256"),
                "fieldrva_values_int32": handle_resolution.get("values_int32"),
                "decoder_result": handle_resolution,
                "interpretation": "The raw constructor load resolves through the IL2CPP FieldRef, FieldDef, and FieldRVA tables to the same 32-byte static blob; root.percent-to-weights association is directly confirmed.",
            },
        },
        "evidence": {
            "sources": {
                "root.txt": {"path": str(ROOT_DUMP.relative_to(PROJECT)), "sha256": hashes["root.txt"]},
                "root.cs": {"path": str(ROOT_FIELDS.relative_to(PROJECT)), "sha256": hashes["root.cs"]},
                "_PrivateImplementationDetails_.cs": {"path": str(PRIVATE_DETAILS.relative_to(PROJECT)), "sha256": hashes["_PrivateImplementationDetails_.cs"]},
                "UnityFramework": {"path": str(UNITY), "sha256": hashes["unityframework"]},
                "global-metadata.dat": {"path": str(METADATA), "sha256": hashes["global_metadata"]},
            },
            "raw_instruction_words": {
                hex(pc): hex(u32(binary, file_offset_for_va(segments, pc, 4)))
                for pc in (ARRAY_LENGTH_PC, ARRAY_CREATE_CALL_PC, FIELD_HANDLE_LOAD_PC,
                           INITIALIZE_ARRAY_CALL_PC, PERCENT_FIELD_STORE_PC, HANDLE_PAGE_PC, HANDLE_ADD_PC)
            },
        },
        "limitations": [
            "Exact seeded scalar linggen IDs, earlier Unity Random draws, and global RNG parity remain unresolved.",
            "No original-app runtime comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": "PASS_STATIC_INITIALIZER_AND_FIELDRVA_MAPPING",
        "root_percent_field": report["analysis"]["field"],
        "candidate_weights": candidate["values_int32"],
        "candidate_sha256": candidate["sha256"],
        "candidate_association": "CONFIRMED_BY_FIELDREF_FIELDDEF_AND_FIELDRVA",
        "field_handle_resolution": handle_resolution.get("status"),
        "evidence": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
