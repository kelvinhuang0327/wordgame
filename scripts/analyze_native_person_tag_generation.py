#!/usr/bin/env python3
"""Verify root.creatperson's FieldRVA-backed random-tag generation."""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path

from analyze_native_person_name_generation import disassembly_instructions, evidence_path, isil_random_calls, method_body, sha256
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
    store_offset,
    u32,
    u64,
)

PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
LIST_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
IMPLEMENTATION = PROJECT / "src/native-person-tags.mjs"
GAME_IMPLEMENTATION = PROJECT / "src/game.mjs"
OUTPUT = PROJECT / "research/evidence/native-person-tag-generation-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-tag-generation-disassembly.txt"

EXPECTED_HASHES = {
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "List`1.txt": "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d",
}

ARRAYS = {
    "cpr1": {"type": "Single[]", "field_offset": 0x138, "adrp_va": 0xBE1474, "add_va": 0xBE1478,
             "handle_register": 26, "handle_load_va": 0xBE1530, "initialize_call_va": 0xBE1538,
             "allocation_va": 0xBE1528, "store_va": 0xBE153C},
    "cpr2": {"type": "Int32[]", "field_offset": 0x140, "adrp_va": 0xBE147C, "add_va": 0xBE1480,
             "handle_register": 23, "handle_load_va": 0xBE155C, "initialize_call_va": 0xBE1564,
             "allocation_va": 0xBE1554, "store_va": 0xBE1568},
}

EXPECTED_CHANCES = [
    0.05000000074505806, 0.05000000074505806, 0.05000000074505806,
    0.05000000074505806, 0.0010000000474974513,
    0.004999999888241291, 0.004999999888241291, 0.004999999888241291,
    0.004999999888241291, 0.05000000074505806, 0.05000000074505806,
    0.05000000074505806, 0.0010000000474974513, 0.05000000074505806,
    0.05000000074505806,
]
EXPECTED_TAG_IDS = list(range(14)) + [19]


def read_sources() -> tuple[dict[str, bytes], dict[str, Path]]:
    paths = {"UnityFramework": UNITY, "global-metadata.dat": METADATA, "root.txt": ROOT_DUMP,
             "person.txt": PERSON_DUMP, "root.cs": ROOT_FIELDS, "person.cs": PERSON_FIELDS,
             "List`1.txt": LIST_DUMP, "game.mjs": GAME_IMPLEMENTATION}
    sources = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(data) for name, data in sources.items()}
    expected = {**EXPECTED_HASHES, "UnityFramework": EXPECTED_UNITY_SHA256,
                "global-metadata.dat": EXPECTED_METADATA_SHA256}
    for name, digest in expected.items():
        if hashes[name] != digest:
            raise ValueError(f"{name} SHA-256 changed: expected {digest}, got {hashes[name]}")
    return sources, paths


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


def resolve_initializer(name: str, spec: dict, binary: bytes, metadata: bytes,
                        segments: list[tuple[int, int, int, str]], tables: dict[int, tuple[int, int]],
                        type_list_va: int, defaults: dict[int, list[tuple[int, int]]],
                        ctor_ins: dict[int, str], root_fields: str) -> dict:
    field_match = re.search(rf"private {re.escape(spec['type'])} {name}; //Field offset: (0x[0-9A-Fa-f]+)", root_fields)
    if not field_match or int(field_match.group(1), 16) != spec["field_offset"]:
        raise ValueError(f"root.{name} field declaration or offset changed")
    require = {
        spec["allocation_va"] - 4: "MOVZ W1, 0xF",
        spec["allocation_va"]: "BL 0xA549C4",
        spec["handle_load_va"]: f"LDR X1, [X{spec['handle_register']}]",
        spec["initialize_call_va"]: "BL 0xE86EB0",
        spec["store_va"]: f"STR X20, [X19 + 0x{spec['field_offset']:x}]",
    }
    for pc, expected in require.items():
        if ctor_ins.get(pc, "").casefold() != expected.casefold():
            raise ValueError(f"root..ctor {name} initializer changed at {pc:#x}: {ctor_ins.get(pc)!r}")

    handle_register = spec["handle_register"]
    page = adrp_target(binary, spec["adrp_va"], handle_register)
    handle_va = add_target(binary, spec["add_va"], handle_register, page)
    if ldr_base(binary, segments, spec["handle_load_va"], expected_rt=1) != handle_register:
        raise ValueError(f"root.{name} FieldInfo handle is loaded from a different register")
    if branch_target(binary, segments, spec["allocation_va"]) != 0xA549C4:
        raise ValueError(f"root.{name} array allocation target changed")
    if branch_target(binary, segments, spec["initialize_call_va"]) != 0xE86EB0:
        raise ValueError(f"root.{name} RuntimeHelpers.InitializeArray target changed")
    if store_offset(binary, segments, spec["store_va"], expected_rt=20, expected_rn=19) != spec["field_offset"]:
        raise ValueError(f"root.{name} native field store offset changed")

    field_rva = decode_field_rva(binary, metadata, segments, tables, type_list_va, defaults, handle_va)
    if field_rva.get("status") != "resolved" or field_rva.get("field_rva_status") != "resolved":
        raise ValueError(f"root.{name} FieldInfo/FieldRVA did not resolve: {field_rva}")
    if not field_rva.get("field_name_matches_blob_sha256"):
        raise ValueError(f"root.{name} static data name does not match its FieldRVA hash")
    if field_rva.get("length_bytes") != 60:
        raise ValueError(f"root.{name} FieldRVA length is not 15 four-byte values")
    blob = bytes.fromhex(field_rva["blob_hex"])
    if name == "cpr1":
        values = list(struct.unpack("<15f", blob))
    else:
        values = list(struct.unpack("<15i", blob))
    return {
        "field_offset": hex(spec["field_offset"]), "array_length": 15,
        "metadata_handle_va": hex(handle_va), "initialize_call_va": hex(spec["initialize_call_va"]),
        "static_store_va": hex(spec["store_va"]), "values": values,
        "field_info_and_rva": {key: field_rva[key] for key in (
            "encoded_usage", "usage_kind", "field_ref_index", "declaring_type",
            "local_field_index", "global_field_index", "field_token", "static_blob_field_name",
            "value_type", "metadata_offset", "length_bytes", "sha256", "field_name_matches_blob_sha256",
        )},
        "raw_instruction_words": {
            key: hex(u32(binary, file_offset_for_va(segments, pc, 4)))
            for key, pc in {"allocation": spec["allocation_va"], "initialize": spec["initialize_call_va"],
                            "store": spec["store_va"]}.items()
        },
    }


def require_instruction(instructions: dict[int, str], pc: int, expected: str, label: str) -> None:
    actual = instructions.get(pc)
    if actual is None or actual.casefold() != expected.casefold():
        raise ValueError(f"{label} at {pc:#x} changed: expected {expected!r}, got {actual!r}")


def main() -> None:
    sources, paths = read_sources()
    binary, metadata = sources["UnityFramework"], sources["global-metadata.dat"]
    segments = macho_segments(binary)
    tables = metadata_tables(metadata)
    metadata_registration = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    type_count = u64(binary, metadata_registration + 6 * 8)
    type_list_va = u64(binary, metadata_registration + 7 * 8) & 0xFFFFFFFFF
    if not type_count or not type_list_va:
        raise ValueError("IL2CPP MetadataRegistration type list is missing")
    defaults = metadata_defaults(metadata, tables)

    root_text = sources["root.txt"].decode("utf-8")
    person_text = sources["person.txt"].decode("utf-8")
    root_fields = sources["root.cs"].decode("utf-8")
    person_fields = sources["person.cs"].decode("utf-8")
    ctor = method_body(root_text, "System.Void .ctor()")
    creator = method_body(root_text, "person creatperson(System.Int32 type, System.Int32 level)")
    addtag = method_body(person_text, "System.Void addtag(System.Int32 n)")
    list_text = sources["List`1.txt"].decode("utf-8")
    list_remove = method_body(list_text, "System.Boolean Remove(T item)")
    list_indexof = method_body(list_text, "System.Int32 IndexOf(T item)")
    list_removeat = method_body(list_text, "System.Void RemoveAt(System.Int32 index)")
    ctor_ins = disassembly_instructions(ctor)
    creator_ins = disassembly_instructions(creator)
    addtag_ins = disassembly_instructions(addtag)
    list_remove_ins = disassembly_instructions(list_remove)
    list_indexof_ins = disassembly_instructions(list_indexof)
    list_removeat_ins = disassembly_instructions(list_removeat)

    arrays = {name: resolve_initializer(name, spec, binary, metadata, segments, tables, type_list_va, defaults,
                                        ctor_ins, root_fields)
              for name, spec in ARRAYS.items()}
    chances, tag_ids = arrays["cpr1"]["values"], arrays["cpr2"]["values"]
    if any(abs(a - b) > 1e-12 for a, b in zip(chances, EXPECTED_CHANCES)) or tag_ids != EXPECTED_TAG_IDS:
        raise ValueError("Decoded FieldRVA values differ from the expected creator tables")

    require_sequence = {
        0xB560F4: "LDR X8, [X21 + 0x138]",
        0xB560FC: "MOVZ W22, 0x8",
        0xB56100: "SUB X23, X22, 0x8",
        0xB56104: "LDRSW X8, [X8 + 0x18]",
        0xB56108: "CMP X23, X8",
        0xB5610C: "B.GE 0xB561B4",
        0xB56114: "BL 0x16E6848",
        0xB56118: "LDR X8, [X21 + 0x138]",
        0xB5612C: "LDR V1, [X8, X22, LSL #2]",
        0xB56130: "FCMP S0, S1",
        0xB56134: "B.HI 0xB56190",
        0xB56138: "LDR X8, [X21 + 0x140]",
        0xB5614C: "LDR X0, [X19 + 0xC0]",
        0xB56154: "LDR W8, [X8, X22, LSL #2]",
        0xB56164: "BL 0xD028EC",
        0xB56168: "TBNZ X0, 0x0, 0xB56190",
        0xB5618C: "BL 0xB3F434",
        0xB56198: "LDR W8, [X0 + 0x18]",
        0xB5619C: "CMP W8, 0x2",
        0xB561A0: "B.GT 0xB561BC",
        0xB561A8: "ADD X22, X22, 0x1",
        0xB561AC: "CBNZ X8, 0xB56100",
        0xB561C8: "BL 0xD028EC",
        0xB561CC: "CBZ W0, 0xB561F4",
        0xB561E4: "MOVZ W8, 0x9",
        0xB561F0: "BL 0xD04348",
        0xB56200: "MOVZ W8, 0xA",
        0xB5620C: "BL 0xD028EC",
        0xB56210: "CBZ W0, 0xB56238",
        0xB56228: "MOVZ W8, 0x13",
        0xB56234: "BL 0xD04348",
    }
    for pc, expected in require_sequence.items():
        require_instruction(creator_ins, pc, expected, "root.creatperson random-tag control flow")
    if not re.search(r"public List<Int32> tags; //Field offset: 0xC0\b", person_fields):
        raise ValueError("person.tags field offset changed")
    require_instruction(addtag_ins, 0xB3F48C, "BL 0xB29F14", "person.addtag list insertion")
    if branch_target(binary, segments, 0xB56114) != 0x16E6848:
        raise ValueError("random-tag UnityEngine.Random.value call target changed")
    if branch_target(binary, segments, 0xB56164) != 0xD028EC:
        raise ValueError("random-tag List.Contains call target changed")
    if branch_target(binary, segments, 0xB5618C) != 0xB3F434:
        raise ValueError("random-tag person.addtag call target changed")
    for pc in (0xB561F0, 0xB56234):
        if branch_target(binary, segments, pc) != 0xD04348:
            raise ValueError(f"fallback tag-list operation target changed at {pc:#x}")
    if list_remove_ins.get(0xD04348) != "STP X26, X25, [X31 - 0x50]!":
        raise ValueError("0xD04348 no longer resolves to List<T>.Remove(T item)")
    if list_indexof_ins.get(0xD03668) != "STP X26, X25, [X31 - 0x50]!":
        raise ValueError("List<T>.Remove no longer begins by calling List<T>.IndexOf(T item)")
    if list_removeat_ins.get(0xD04938) != "STP X26, X25, [X31 - 0x50]!":
        raise ValueError("List<T>.Remove no longer calls List<T>.RemoveAt(Int32)")
    require_instruction(list_remove_ins, 0xD043E4, "BL 0xD03668", "List<T>.Remove IndexOf call")
    require_instruction(list_remove_ins, 0xD04404, "BL 0xD04938", "List<T>.Remove RemoveAt call")

    random_sites = {0xB55F1C: 0x16E6848, 0xB55FFC: 0x16E6724,
                    0xB5608C: 0x16E6724, 0xB56114: 0x16E6848}
    for pc, target in random_sites.items():
        if branch_target(binary, segments, pc) != target:
            raise ValueError(f"root.creatperson Random call target changed at {pc:#x}")
    direct_calls = isil_random_calls(creator)
    if len(direct_calls) != 4:
        raise ValueError(f"Expected four direct Random call sites in root.creatperson; got {direct_calls}")

    creator_random_order = [0xB55C10, 0xB55C40, 0xB55F1C, 0xB55FFC, 0xB5608C, 0xB56114]
    if not (creator_random_order[0] < creator_random_order[1] < creator_random_order[2]
            < creator_random_order[3] < creator_random_order[5]
            and creator_random_order[2] < creator_random_order[4] < creator_random_order[5]):
        raise ValueError("root.creatperson name, linggen/lgs, and tag callsite order changed")
    expected_creator_calls = {0xB55C10: 0xB2BB2C, 0xB55C40: 0xB557DC}
    for pc, target in expected_creator_calls.items():
        if branch_target(binary, segments, pc) != target:
            raise ValueError(f"root.creatperson helper call target changed at {pc:#x}")

    game_implementation = sources["game.mjs"].decode("utf-8")
    profile_start = game_implementation.find("function generateNativePersonCreatorProfile(")
    profile_end = game_implementation.find("\n}", profile_start)
    if profile_start < 0 or profile_end < 0:
        raise ValueError("Shared root.creatperson profile helper is missing")
    profile_body = game_implementation[profile_start:profile_end]
    profile_steps = [
        "generateNativeLinggenId(creatorLevel, rng)",
        "generateNativeLinggenFlags(linggenId, rng)",
        "generateNativePersonTags([], () => nativeFloat(Number(rng())))",
    ]
    profile_positions = [profile_body.find(step) for step in profile_steps]
    if any(position < 0 for position in profile_positions) or profile_positions != sorted(profile_positions):
        raise ValueError("Prototype creator profile does not follow weighted linggen, lgs, then tag draw order")

    creator_routes = [
        "createNativeAddayGuest", "createNativeEvent71Child", "createNativeChampionshipCandidate",
        "createNativeAutoRecruitment", "createNativeAddayFallbackGuest", "createNativeEvent81GeneratedGuest",
    ]
    for route in creator_routes:
        route_match = re.search(rf"^(?:export )?function {route}\([^\n]*\)[^\n]*\n", game_implementation, re.MULTILINE)
        if not route_match:
            raise ValueError(f"Generated-person route {route} is missing")
        next_route = re.search(r"^(?:export )?function ", game_implementation[route_match.end():], re.MULTILINE)
        route_body = game_implementation[route_match.end():route_match.end() + next_route.start()] if next_route else game_implementation[route_match.end():]
        if "generateNativePersonCreatorProfile(" not in route_body:
            raise ValueError(f"Generated-person route {route} bypasses the ordered creator profile")

    implementation = IMPLEMENTATION.read_text(encoding="utf-8")
    chance_match = re.search(r"export const NATIVE_PERSON_TAG_CHANCES = Object\.freeze\((\[[\s\S]*?\])\);", implementation)
    tag_match = re.search(r"export const NATIVE_PERSON_TAG_IDS = Object\.freeze\((\[[\s\S]*?\])\);", implementation)
    if not chance_match or json.loads(re.sub(r",\s*\]", "]", chance_match.group(1))) != chances:
        raise ValueError("Prototype random-tag chances differ from the FieldRVA values")
    if not tag_match or json.loads(re.sub(r",\s*\]", "]", tag_match.group(1))) != tag_ids:
        raise ValueError("Prototype random-tag IDs differ from the FieldRVA values")

    report = {
        "schema_version": 1,
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": 4,
                   "architecture": "arm64", "unityframework_sha256": sha256(binary),
                   "metadata_sha256": sha256(metadata)},
        "analysis": {
            "root_constructor_arrays": arrays,
            "candidate_order": [{"index": index, "tag_id": tag_id, "chance_float32": chances[index]}
                                for index, tag_id in enumerate(tag_ids)],
            "draw_semantics": {
                "method": "UnityEngine.Random.value",
                "comparison": "accept candidate when randomValue <= cpr1[index]",
                "duplicate_guard": "person.tags.Contains(candidateTag) skips person.addtag",
                "stop_condition": "after each candidate, break when person.tags.Count > 2",
                "draw_count_range": [1, 15],
            },
            "fallbacks": [
                {"condition": "person.tags contains 0", "operation": "List<Int32>.Remove", "tag_id": 9,
                 "effect": "remove the first matching tag 9 when present", "random_draws": 0},
                {"condition": "person.tags contains 10", "operation": "List<Int32>.Remove", "tag_id": 19,
                 "effect": "remove the first matching tag 19 when present", "random_draws": 0},
            ],
            "fallback_method_resolution": {
                "0xD04348": "System.Collections.Generic.List<T>.Remove(T item)",
                "0xD03668": "System.Collections.Generic.List<T>.IndexOf(T item)",
                "0xD04938": "System.Collections.Generic.List<T>.RemoveAt(System.Int32 index)",
            },
            "creator_direct_random_call_sites": [hex(pc) for pc in random_sites],
            "other_creator_random_calls_excluding_tag_loop": direct_calls[:-1],
            "native_creator_call_order": [
                {"address": hex(0xB55C10), "operation": "dns.randomface before root.creatname"},
                {"address": hex(0xB55C40), "operation": "root.creatname before weighted linggen"},
                {"address": hex(0xB55F1C), "operation": "weighted scalar linggen selection"},
                {"address": hex(0xB55FFC), "operation": "conditional special lgs composition"},
                {"address": hex(0xB5608C), "operation": "conditional ordinary lgs composition"},
                {"address": hex(0xB56114), "operation": "ordered random-tag loop after lgs composition"},
            ],
            "prototype_creator_profile": {
                "helper": "generateNativePersonCreatorProfile",
                "field_order": ["linggenId", "nativeLinggenFlags", "tags"],
                "routes": creator_routes,
                "unity_global_rng_state_and_precreator_draws": "unresolved",
            },
        },
        "evidence": {"sources": {name: {"path": evidence_path(path), "sha256": sha256(sources[name])}
                                    for name, path in paths.items()},
                     "prototype_helper": str(IMPLEMENTATION.relative_to(PROJECT))},
        "limitations": [
            "The tag selector and within-root.creatperson field order are pinned; secondary creator fields and branch-specific nested helper effects remain partial.",
            "This source check covers the shared creator-profile field order in six prototype routes, but not the branch-specific RNG calls before or after root.creatperson.",
            "Unity global RNG algorithm/state and initial seeded-person tag data are not reproduced; no original-app runtime comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "Native person random tags — static evidence",
        "Target: 建立门派 1.368 build 4, ARM64",
        f"UnityFramework SHA-256: {sha256(binary)}",
        f"global-metadata.dat SHA-256: {sha256(metadata)}",
        "Static analysis only; no original-app runtime comparison.",
        "",
        "root..ctor creates two 15-element arrays and calls RuntimeHelpers.InitializeArray.",
        f"  cpr1 probabilities (float32): {chances}",
        f"  cpr2 tag IDs: {tag_ids}",
        "Their FieldInfo handles resolve through IL2CPP FieldRef/FieldDef/FieldRVA; the 60-byte blobs match their SHA-named metadata fields.",
        "",
        "root.creatperson loops from candidate index 0, consumes one Random.value per visited candidate,",
        "accepts when roll <= cpr1[index], and adds cpr2[index] only when person.tags lacks that ID.",
        "It stops after an iteration once the tag count exceeds two; valid paths consume 1–15 tag-loop draws.",
        "The fallback calls resolve to List<T>.Remove: when tag 0 exists, one tag 9 is removed;",
        "when tag 10 exists, one tag 19 is removed. Missing counterpart tags are not added.",
        "",
        "root.creatperson calls dns.randomface and root.creatname before weighted linggen selection.",
        "The native creator chooses scalar linggen, composes lgs, and then visits the ordered tag table.",
            "Six prototype creator routes now share this same locally recovered field draw order.",
        "Unity global RNG state and route-specific draws surrounding the creator call remain unresolved.",
        "",
        "Reproduce with: python3 -B scripts/analyze_native_person_tag_generation.py",
    ]
    DISASSEMBLY_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS_STATIC_PERSON_CREATOR_DRAW_ORDER_AND_TAG_FIELDRVA",
                      "candidate_count": len(tag_ids), "draw_count_range": [1, 15],
                      "candidate_tag_ids": tag_ids, "evidence": str(OUTPUT.relative_to(PROJECT))},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
