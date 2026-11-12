#!/usr/bin/env python3
"""Pin the empty person facekey/facevalue lists at sparse-load repair."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analyze_native_person_constructor_defaults as constructor
from extract_static_game_data import file_offset_for_va, macho_segments

PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-person-face-custom-lists-analysis.json"
EXPECTED_HASHES = {
    "UnityFramework": constructor.EXPECTED_UNITY_SHA256,
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "List`1.txt": "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d",
    "Object.txt": "25a1a04888d54d3830869f136b50e18e7ddd723b76d60c058f2f87a641001cf0",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
}

CTOR_WORDS = {
    0x00B4CB30: 0xF9400320,  # Load List<String> TypeInfo.
    0x00B4CB34: 0x97FC2014,  # Allocate List<String>.
    0x00B4CB40: 0x9406D1C5,  # Run List<String>..ctor().
    0x00B4CB48: 0xF8030C14,  # Store facekey at person +0x30.
    0x00B4CB54: 0xF94002C0,  # Load List<Int32> TypeInfo.
    0x00B4CB58: 0x97FC200B,  # Allocate List<Int32>.
    0x00B4CB64: 0x9406D1BC,  # Run List<Int32>..ctor().
    0x00B4CB6C: 0xF8038C14,  # Store facevalue at person +0x38.
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    paths = {
        "UnityFramework": constructor.UNITY,
        "person.txt": constructor.PERSON_DUMP,
        "root.txt": constructor.ROOT_DUMP,
        "List`1.txt": constructor.LIST_DUMP,
        "Object.txt": constructor.OBJECT_DUMP,
        "person.cs": constructor.PERSON_FIELDS,
    }
    data = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(blob) for name, blob in data.items()}
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    person_fields = data["person.cs"].decode("utf-8")
    declarations = {
        "facekey": "public List<String> facekey; //Field offset: 0x30",
        "facevalue": "public List<Int32> facevalue; //Field offset: 0x38",
    }
    for field, declaration in declarations.items():
        if declaration not in person_fields:
            raise ValueError(f"person.{field} field declaration changed")

    person_dump = data["person.txt"].decode("utf-8")
    root_dump = data["root.txt"].decode("utf-8")
    list_dump = data["List`1.txt"].decode("utf-8")
    object_dump = data["Object.txt"].decode("utf-8")
    ctor_all = constructor.disassembly_instructions(
        constructor.method_body(person_dump, "System.Void .ctor()")
    )
    # Cpp2IL's person.txt appends a separate unlabeled native body after the
    # constructor's tail branch. Restrict field-store analysis to the ctor VA.
    ctor = {pc: insn for pc, insn in ctor_all.items() if 0x00B4CA48 <= pc < 0x00B4CEC8}
    creator = constructor.disassembly_instructions(
        constructor.method_body(root_dump, "person creatperson(System.Int32 type, System.Int32 level)")
    )
    creator_name = constructor.disassembly_instructions(
        constructor.method_body(root_dump, "System.Void creatname(person p0, System.Int32 type)")
    )
    set_linggen = constructor.disassembly_instructions(
        constructor.method_body(person_dump, "System.Void set_linggen(System.Int32 value)")
    )
    add_tag = constructor.disassembly_instructions(
        constructor.method_body(person_dump, "System.Void addtag(System.Int32 n)")
    )
    add_book_effects = constructor.disassembly_instructions(
        constructor.method_body(person_dump, "System.Void addbookeff()")
    )
    add_book_effect = constructor.disassembly_instructions(
        constructor.method_body(person_dump, "System.Void addabookeff(book book1)")
    )
    list_ctor = constructor.disassembly_instructions(
        constructor.method_body(list_dump, "System.Void .ctor()")
    )
    list_count = constructor.disassembly_instructions(
        constructor.method_body(list_dump, "System.Int32 get_Count()")
    )
    object_ctor = constructor.disassembly_instructions(
        constructor.method_body(object_dump, "System.Void .ctor()")
    )

    for pc, expected in CTOR_WORDS.items():
        actual = ctor.get(pc)
        if actual is None:
            raise ValueError(f"Constructor instruction missing at {pc:#x}")
    segments = macho_segments(data["UnityFramework"])
    for pc, expected in CTOR_WORDS.items():
        offset = file_offset_for_va(segments, pc, 4)
        actual = struct.unpack_from("<I", data["UnityFramework"], offset)[0]
        if actual != expected:
            raise ValueError(f"Raw ARM64 word at {pc:#x} changed: {actual:#010x} != {expected:#010x}")

    required_text = {
        0x00B4CB30: "LDR X0, [X25]",
        0x00B4CB34: "BL 0xA54B84",
        0x00B4CB40: "BL 0xD01254",
        0x00B4CB48: "STR X20, [X0 + 0x30]!",
        0x00B4CB54: "LDR X0, [X22]",
        0x00B4CB58: "BL 0xA54B84",
        0x00B4CB64: "BL 0xD01254",
        0x00B4CB6C: "STR X20, [X0 + 0x38]!",
    }
    for pc, expected in required_text.items():
        if ctor.get(pc) != expected:
            raise ValueError(f"Constructor instruction at {pc:#x} changed: {ctor.get(pc)!r}")

    ctor_stores = {
        field: constructor.stores_covering_field(ctor, offset, base_register="X0")
        for field, offset in (("facekey", 0x30), ("facevalue", 0x38))
    }
    for field, stores in ctor_stores.items():
        if len(stores) != 1:
            raise ValueError(f"Expected one constructor store for person.{field}: {stores}")

    # The receiver register is pinned separately for each method. Other
    # registers use the same small offsets for unrelated object fields.
    helper_methods = {
        "root.creatperson": (creator, "X19"),
        "root.creatname": (creator_name, "X19"),
        "person.set_linggen": (set_linggen, "X0"),
        "person.addtag": (add_tag, "X19"),
        "person.addbookeff": (add_book_effects, "X19"),
        "person.addabookeff": (add_book_effect, "X20"),
    }
    helper_accesses = {}
    helper_stores = {}
    for method, (instructions, receiver) in helper_methods.items():
        helper_accesses[method] = {
            field: constructor.references_person_field(instructions, offset, base_register=receiver)
            for field, offset in (("facekey", 0x30), ("facevalue", 0x38))
        }
        helper_stores[method] = {
            field: constructor.stores_covering_field(instructions, offset, base_register=receiver)
            for field, offset in (("facekey", 0x30), ("facevalue", 0x38))
        }

    if any(stores for per_field in helper_stores.values() for stores in per_field.values()):
        raise ValueError(f"Sparse-repair creator/helper bodies now mutate person face lists: {helper_stores}")

    required_route_calls = {
        "person_constructor": (creator, 0x00B55B30, "BL 0xB4CA48"),
        "creatname": (creator, 0x00B55C40, "BL 0xB557DC"),
        "set_linggen_first": (creator, 0x00B55F14, "BL 0xB3F3E4"),
        "set_linggen_second": (creator, 0x00B56064, "BL 0xB3F3E4"),
        "addtag": (creator, 0x00B5618C, "BL 0xB3F434"),
        "addbookeff": (creator, 0x00B562CC, "BL 0xB40B9C"),
    }
    for name, (instructions, pc, expected) in required_route_calls.items():
        if instructions.get(pc) != expected:
            raise ValueError(f"Sparse-repair route call {name} changed: {instructions.get(pc)!r}")

    list_ctor_calls_object = (
        list_ctor.get(0x00D01268) == "MOVZ X1, 0x0"
        and list_ctor.get(0x00D0126C) == "BL 0xFA93DC"
        and list_ctor.get(0x00D012B4) == "STR X1, [X19 + 0x10]!"
    )
    list_count_reads_size = list_count.get(0x00D0187C) == "LDR W0, [X0 + 0x18]"
    list_count_returns = list_count.get(0x00D01880) == "RET"
    object_ctor_returns = object_ctor.get(0x00FA93DC) == "RET"
    list_size_stores = constructor.stores_covering_field(list_ctor, 0x18, base_register="X19")
    if (not (list_ctor_calls_object and list_count_reads_size and list_count_returns and object_ctor_returns)
        or list_size_stores):
        raise ValueError("Pinned List<T> constructor no longer establishes Count=0 via fresh object initialization")

    report = {
        "status": "PASS_HASH_PINNED_PERSON_FACE_CUSTOM_LIST_CONSTRUCTOR",
        "target": {
            "app_version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["UnityFramework"],
        },
        "source_hashes": {key: value for key, value in hashes.items() if key != "UnityFramework"},
        "person_custom_lists": {
            "facekey": {
                "offset": "0x30", "element_type": "System.String",
                "constructor_initial_values": [],
                "allocation_va": "0x00B4CB34", "list_constructor_va": "0x00B4CB40",
                "field_store_va": "0x00B4CB48", "raw_words": {hex(pc): hex(word) for pc, word in CTOR_WORDS.items() if pc <= 0x00B4CB48},
                "creator_helper_accesses": {method: values["facekey"] for method, values in helper_accesses.items()},
                "creator_helper_stores": {method: values["facekey"] for method, values in helper_stores.items()},
            },
            "facevalue": {
                "offset": "0x38", "element_type": "System.Int32",
                "constructor_initial_values": [],
                "allocation_va": "0x00B4CB58", "list_constructor_va": "0x00B4CB64",
                "field_store_va": "0x00B4CB6C", "raw_words": {hex(pc): hex(word) for pc, word in CTOR_WORDS.items() if pc >= 0x00B4CB54},
                "creator_helper_accesses": {method: values["facevalue"] for method, values in helper_accesses.items()},
                "creator_helper_stores": {method: values["facevalue"] for method, values in helper_stores.items()},
            },
            "list_empty_state": {
                "count_offset": "0x18", "getter_va": "0x00D0187C",
                "parameterless_constructor_empty_items_store_va": "0x00D012B4",
                "parameterless_constructor_count_stores": list_size_stores,
                "basis": "The pinned generic List<T> constructor installs empty _items and does not store _size; get_Count reads _size, whose fresh-object value is zero.",
            },
        },
        "sparse_repair_route_calls": {name: {"va": hex(pc), "instruction": expected}
                                        for name, (_, pc, expected) in required_route_calls.items()},
        "projection_gate": "Project only for nativeCreationCoverage=partial-root-loadgame-creatperson-repair and nativePersonFaceListsKnown=true, with paired string/int arrays.",
        "confidence": "hash-pinned-derived-static",
        "limitations": [
            "The access scan covers the pinned direct sparse-repair creator and identified helper bodies; reflective or unexpanded indirect writes remain outside scope.",
            "This identifies person.facekey/facevalue as custom lists distinct from persons_face appearance vectors; their semantics beyond the empty constructor state are not inferred.",
            "Generated .sa acceptance and controlled original-app reload remain unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "fields": ["facekey", "facevalue"],
                      "creator_helper_stores": helper_stores, "report": str(OUTPUT.relative_to(PROJECT))},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
