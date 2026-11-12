#!/usr/bin/env python3
"""Verify dns.randomface's static tables, ordered draws, and output slots."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from analyze_native_person_name_generation import disassembly_instructions, evidence_path, method_body, sha256
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    branch_target,
    decode_movz_w,
    file_offset_for_va,
    macho_segments,
    store_offset,
    u32,
)

PROJECT = Path(__file__).resolve().parents[1]
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
IMPLEMENTATION = PROJECT / "src/native-person-appearance.mjs"
GAME_IMPLEMENTATION = PROJECT / "src/game.mjs"
OUTPUT = PROJECT / "research/evidence/native-person-face-generation-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-face-generation-disassembly.txt"

EXPECTED_HASHES = {
    "dns.txt": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "dns.cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
}

BEAUTY_INSTRUCTIONS = {
    0xB56350: (0xB9402429, "LDR W9, [X1 + 0x24]"),
    0xB56354: (0x7100113F, "CMP W9, 0x4"),
    0xB56358: (0x54000361, "B.NE 0xB563C4"),
    0xB56364: (0x52800069, "MOVZ W9, 0x3"),
    0xB56368: (0xB9002829, "STR W9, [X1 + 0x28]"),
    0xB56374: (0xB9403429, "LDR W9, [X1 + 0x34]"),
    0xB56378: (0x7100313F, "CMP W9, 0xC"),
    0xB5637C: (0x54000108, "B.HI 0xB5639C"),
    0xB56384: (0x1AC92149, "LSLV W9, W10, W9"),
    0xB56388: (0x5283804A, "MOVZ W10, 0x1C02"),
    0xB5638C: (0x6A0A013F, "ANDS W31, W9, W10, 0x0"),
    0xB56390: (0x54000060, "B.EQ 0xB5639C"),
    0xB56394: (0x52800109, "MOVZ W9, 0x8"),
    0xB56398: (0xB9003429, "STR W9, [X1 + 0x34]"),
    0xB563A4: (0xB9403828, "LDR W8, [X1 + 0x38]"),
    0xB563A8: (0x7100051F, "CMP W8, 0x1"),
    0xB563AC: (0x54000068, "B.HI 0xB563B8"),
    0xB563B0: (0x52800148, "MOVZ W8, 0xA"),
    0xB563B4: (0xB9003828, "STR W8, [X1 + 0x38]"),
    0xB563CC: (0x52800109, "MOVZ W9, 0x8"),
    0xB563D0: (0xB9002829, "STR W9, [X1 + 0x28]"),
    0xB563DC: (0xB9403429, "LDR W9, [X1 + 0x34]"),
    0xB563E0: (0x7100353F, "CMP W9, 0xD"),
    0xB563E4: (0x54000108, "B.HI 0xB56404"),
    0xB563EC: (0x1AC92149, "LSLV W9, W10, W9"),
    0xB563F0: (0x5286844A, "MOVZ W10, 0x3422"),
    0xB563F4: (0x6A0A013F, "ANDS W31, W9, W10, 0x0"),
    0xB563F8: (0x54000060, "B.EQ 0xB56404"),
    0xB563FC: (0x52800049, "MOVZ W9, 0x2"),
    0xB56400: (0xB9003429, "STR W9, [X1 + 0x34]"),
    0xB5640C: (0xB9403828, "LDR W8, [X1 + 0x38]"),
    0xB56410: (0x7100311F, "CMP W8, 0xC"),
    0xB56414: (0x54000108, "B.HI 0xB56434"),
    0xB5641C: (0x1AC82128, "LSLV W8, W9, W8"),
    0xB56420: (0x5283E069, "MOVZ W9, 0x1F03"),
    0xB56424: (0x6A09011F, "ANDS W31, W8, W9, 0x0"),
    0xB56428: (0x54000060, "B.EQ 0xB56434"),
    0xB5642C: (0x52800088, "MOVZ W8, 0x4"),
    0xB56430: (0xB9003828, "STR W8, [X1 + 0x38]"),
    0xB56434: (0xB9403028, "LDR W8, [X1 + 0x30]"),
    0xB56438: (0x7100191F, "CMP W8, 0x6"),
    0xB5643C: (0x54FFFBE8, "B.HI 0xB563B8"),
    0xB56444: (0x1AC82128, "LSLV W8, W9, W8"),
    0xB56448: (0x52800C89, "MOVZ W9, 0x64"),
    0xB5644C: (0x6A09011F, "ANDS W31, W8, W9, 0x0"),
    0xB56450: (0x54FFFB40, "B.EQ 0xB563B8"),
    0xB56454: (0xB900303F, "STR W31, [X1 + 0x30]"),
}

CREATION_BEAUTY_INSTRUCTIONS = {
    0xB55C10: (0x97FF57C7, "BL 0xB2BB2C"),  # generate raw dns.randomface vector
    0xB55C18: (0xAA0003E2, "MOV X2, X0"),  # pass returned vector as dictionary value
    0xB55C28: (0xB90003F8, "STR W24, [X31]"),  # key is allocated person ID
    0xB55C34: (0x9405AA04, "BL 0xCC0444"),  # initial face-map Dictionary.set_Item
    0xB5624C: (0x9406B1A8, "BL 0xD028EC"),  # generated tag list Contains(0)
    0xB56250: (0x340003A0, "CBZ W0, 0xB562C4"),  # no tag 0 skips root.beauty
    0xB56274: (0xB9402A77, "LDR W23, [X19 + 0x28]"),  # reload person.id
    0xB56294: (0x9405A7FA, "BL 0xCC027C"),  # retrieve face-map value for person ID
    0xB56298: (0xF94003F6, "LDR X22, [X31]"),  # recovered face vector
    0xB5629C: (0xAA1603E1, "MOV X1, X22"),  # root.beauty input
    0xB562A0: (0x94000026, "BL 0xB56338"),  # root.beauty
    0xB562B0: (0xB90003F7, "STR W23, [X31]"),  # same person ID key
    0xB562B8: (0xAA1503E0, "MOV X0, X21"),  # same face-map dictionary
    0xB562BC: (0xAA1603E2, "MOV X2, X22"),  # same now-mutated vector
    0xB562C0: (0x9405A861, "BL 0xCC0444"),  # write adjusted vector back
}

FACE_TABLES = [
    {"name": "c_bodyn", "offset": 0x178, "load_va": 0xB2BBC4, "call_va": 0xB2BBF4,
     "store_va": 0xB2BC04, "output_index": 2},
    {"name": "c_bhairn", "offset": 0x180, "load_va": 0xB2BC10, "call_va": 0xB2BC38,
     "store_va": 0xB2BC48, "output_index": 7},
    {"name": "c_fhairn", "offset": 0x188, "load_va": 0xB2BC54, "call_va": 0xB2BC7C,
     "store_va": 0xB2BC8C, "output_index": 8},
    {"name": "c_clothn", "offset": 0x198, "load_va": 0xB2BC9C, "call_va": 0xB2BCC4,
     "store_va": 0xB2BCD4, "output_index": 9},
    {"name": "c_brown", "offset": 0x190, "load_va": 0xB2BCE0, "call_va": 0xB2BD08,
     "store_va": 0xB2BD18, "output_index": 4},
    {"name": "c_eyen", "offset": 0x1A0, "load_va": 0xB2BD24, "call_va": 0xB2BD4C,
     "store_va": 0xB2BD5C, "output_index": 5},
    {"name": "c_moun", "offset": 0x1A8, "load_va": 0xB2BD68, "call_va": 0xB2BD90,
     "store_va": 0xB2BDA0, "output_index": 6},
]

FIXED_DRAWS = [
    {"call_va": 0xB2BDB0, "min_va": 0xB2BDA4, "max_va": 0xB2BDA8, "store_va": 0xB2BDC0,
     "store": "STR W0, [X19 + 0x50]", "output_index": 12},
    {"call_va": 0xB2BDD0, "min_va": 0xB2BDC4, "max_va": 0xB2BDC8, "store_va": 0xB2BDE0,
     "store": "STP W31, W0, [X19 + 0x48]", "output_index": 11, "zero_index": 10},
    {"call_va": 0xB2BDF0, "min_va": 0xB2BDE4, "max_va": 0xB2BDE8, "store_va": 0xB2BE00,
     "store": "STR W0, [X19 + 0x68]", "output_index": 18},
    {"call_va": 0xB2BE10, "min_va": 0xB2BE04, "max_va": 0xB2BE08, "store_va": 0xB2BE20,
     "store": "STR W0, [X19 + 0x64]", "output_index": 17},
    {"call_va": 0xB2BE30, "min_va": 0xB2BE24, "max_va": 0xB2BE28, "store_va": 0xB2BE40,
     "store": "STR W0, [X19 + 0x60]", "output_index": 16},
    {"call_va": 0xB2BE50, "min_va": 0xB2BE44, "max_va": 0xB2BE48, "store_va": 0xB2BE60,
     "store": "STR W0, [X19 + 0x74]", "output_index": 21},
    {"call_va": 0xB2BE70, "min_va": 0xB2BE64, "max_va": 0xB2BE68, "store_va": 0xB2BE80,
     "store": "STR W0, [X19 + 0x70]", "output_index": 20},
    {"call_va": 0xB2BE90, "min_va": 0xB2BE84, "max_va": 0xB2BE88, "store_va": 0xB2BEA0,
     "store": "STR W0, [X19 + 0x6C]", "output_index": 19},
    {"call_va": 0xB2BEB0, "min_va": 0xB2BEA4, "max_va": 0xB2BEA8, "store_va": 0xB2BEC0,
     "store": "STR W0, [X19 + 0x5C]", "output_index": 15},
    {"call_va": 0xB2BED0, "min_va": 0xB2BEC4, "max_va": 0xB2BEC8, "store_va": 0xB2BEE0,
     "store": "STR W0, [X19 + 0x58]", "output_index": 14},
    {"call_va": 0xB2BEF0, "min_va": 0xB2BEE4, "max_va": 0xB2BEE8, "store_va": 0xB2BF00,
     "store": "STR W0, [X19 + 0x54]", "output_index": 13},
]


def read_sources() -> tuple[dict[str, bytes], dict[str, Path]]:
    paths = {
        "UnityFramework": UNITY,
        "global-metadata.dat": METADATA,
        "dns.txt": DNS_DUMP,
        "root.txt": ROOT_DUMP,
        "dns.cs": DNS_FIELDS,
        "person.cs": PERSON_FIELDS,
    }
    sources = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(data) for name, data in sources.items()}
    for name, expected in {**EXPECTED_HASHES, "UnityFramework": EXPECTED_UNITY_SHA256,
                           "global-metadata.dat": EXPECTED_METADATA_SHA256}.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")
    return sources, paths


def extract_table_initializer(instructions: dict[int, str], field: dict[str, int | str],
                              binary: bytes, segments: list[tuple[int, int, int, str]]) -> dict:
    store_va = next((pc for pc, op in instructions.items()
                     if re.fullmatch(rf"STR X1, \[X8 \+ 0x{int(field['offset']):x}\]", op, re.I)), None)
    if store_va is None:
        raise ValueError(f"No native static-field store for {field['name']} at {field['offset']:#x}")
    prior_calls = [pc for pc, op in instructions.items() if pc < store_va and op == "BL 0xA549C4"]
    if not prior_calls:
        raise ValueError(f"No preceding array allocation for {field['name']}")
    allocation_va = prior_calls[-1]
    alloc_line = instructions.get(allocation_va - 4)
    if alloc_line != "MOVZ W1, 0x2":
        raise ValueError(f"{field['name']} no longer allocates a two-element Int32 array")
    if branch_target(binary, segments, allocation_va) != 0xA549C4:
        raise ValueError(f"{field['name']} array allocation call target changed")

    item_values: list[int] = []
    item_movz_vas: list[int] = []
    for element_offset in (0x20, 0x24):
        store_pattern = re.compile(rf"STR W(\d+), \[X1 \+ 0x{element_offset:x}\]", re.I)
        matching_stores = [(pc, store_pattern.fullmatch(op)) for pc, op in instructions.items()
                           if allocation_va < pc < store_va and store_pattern.fullmatch(op)]
        if not matching_stores:
            raise ValueError(f"{field['name']} missing element store at array offset {element_offset:#x}")
        element_store_va, match = matching_stores[-1]
        register = int(match.group(1))
        previous = [(pc, op) for pc, op in instructions.items()
                    if allocation_va < pc < element_store_va and re.fullmatch(rf"MOVZ W{register}, 0x[0-9a-fA-F]+", op)]
        if not previous:
            raise ValueError(f"{field['name']} element immediate changed")
        movz_va, movz_op = previous[-1]
        immediate = int(movz_op.rsplit("0x", 1)[1], 16)
        if decode_movz_w(binary, segments, movz_va, register) != immediate:
            raise ValueError(f"{field['name']} raw immediate differs at {movz_va:#x}")
        item_values.append(immediate)
        item_movz_vas.append(movz_va)

    register = int(re.fullmatch(r"STR X(\d+), \[X8 \+ 0x[0-9a-fA-F]+\]", instructions[store_va], re.I).group(1))
    decoded_field_offset = store_offset(binary, segments, store_va, expected_rt=register, expected_rn=8)
    if decoded_field_offset != int(field["offset"]):
        raise ValueError(f"{field['name']} raw static-field offset changed")

    return {
        "field_offset": hex(int(field["offset"])),
        "allocation_va": hex(allocation_va),
        "array_length": 2,
        "values_by_type_3_then_4": item_values,
        "element_immediate_vas": [hex(pc) for pc in item_movz_vas],
        "static_store_va": hex(store_va),
        "raw_instruction_words": {
            "allocation_call": hex(u32(binary, file_offset_for_va(segments, allocation_va, 4))),
            "static_store": hex(u32(binary, file_offset_for_va(segments, store_va, 4))),
        },
    }


def require_instruction(instructions: dict[int, str], pc: int, expected: str, label: str) -> None:
    actual = instructions.get(pc)
    if actual is None or actual.casefold() != expected.casefold():
        raise ValueError(f"{label} at {pc:#x} changed: expected {expected!r}, got {actual!r}")


def main() -> None:
    sources, paths = read_sources()
    binary = sources["UnityFramework"]
    segments = macho_segments(binary)
    dns_text = sources["dns.txt"].decode("utf-8")
    root_text = sources["root.txt"].decode("utf-8")
    dns_fields = sources["dns.cs"].decode("utf-8")
    person_fields = sources["person.cs"].decode("utf-8")

    cctor = method_body(dns_text, "System.Void .cctor()")
    randomface = method_body(dns_text, "System.Int32[] randomface(System.Int32 type, System.Int32 pid)")
    creator = method_body(root_text, "person creatperson(System.Int32 type, System.Int32 level)")
    cctor_ins = disassembly_instructions(cctor)
    face_ins = disassembly_instructions(randomface)
    creator_ins = disassembly_instructions(creator)
    beauty = method_body(root_text, "System.Int32[] beauty(System.Int32[] p0face)")
    beauty_ins = disassembly_instructions(beauty)
    if "public int id; //Field offset: 0x28" not in person_fields:
        raise ValueError("person.id declaration or offset changed")

    tables: dict[str, dict] = {}
    for table in FACE_TABLES:
        declaration = re.search(rf"public static Int32\[\] {table['name']}; //Field offset: (0x[0-9A-Fa-f]+)", dns_fields)
        if not declaration or int(declaration.group(1), 16) != table["offset"]:
            raise ValueError(f"dns.{table['name']} declaration or field offset changed")
        initializer = extract_table_initializer(cctor_ins, table, binary, segments)
        if face_ins.get(table["load_va"], "").casefold() != f"LDR X8, [X8 + 0x{table['offset']:x}]".casefold():
            raise ValueError(f"dns.randomface no longer reads dns.{table['name']} at {table['load_va']:#x}")
        call_va = table["call_va"]
        require_instruction(face_ins, call_va, "BL 0x16E6780", f"{table['name']} Random.Range call")
        require_instruction(face_ins, call_va - 12, "ADD W1, W8, 0x1", f"{table['name']} exclusive upper-bound setup")
        require_instruction(face_ins, call_va - 8, "MOVZ W0, 0x0", f"{table['name']} lower-bound setup")
        require_instruction(face_ins, table["store_va"], "STR W0, [X19 + 0x{:x}]".format(0x20 + 4 * table["output_index"]),
                            f"{table['name']} output slot")
        if branch_target(binary, segments, call_va) != 0x16E6780:
            raise ValueError(f"{table['name']} Random.Range raw call target changed")
        tables[table["name"]] = {
            **initializer,
            "draw_call_va": hex(call_va),
            "output_index": table["output_index"],
        }

    # The returned array starts with [pid, type] and has a fixed 22-entry length.
    require_instruction(face_ins, 0xB2BB7C, "MOVZ W1, 0x16", "randomface output length")
    if branch_target(binary, segments, 0xB2BB80) != 0xA549C4:
        raise ValueError("randomface output array allocation call target changed")
    require_instruction(face_ins, 0xB2BB94, "STR W21, [X19 + 0x20]", "randomface pid output")
    require_instruction(face_ins, 0xB2BBA8, "STR W20, [X19 + 0x24]", "randomface type output")
    require_instruction(face_ins, 0xB2BBCC, "SUB W20, W20, 0x3", "randomface type-to-table index")

    fixed_rows = []
    for draw in FIXED_DRAWS:
        call_va = draw["call_va"]
        require_instruction(face_ins, call_va, "BL 0x16E6780", "fixed Random.Range call")
        min_value = decode_movz_w(binary, segments, draw["min_va"], expected_rd=0)
        max_value = decode_movz_w(binary, segments, draw["max_va"], expected_rd=1)
        if face_ins.get(draw["min_va"], "").casefold() != f"MOVZ W0, 0x{min_value:x}".casefold() or face_ins.get(draw["max_va"], "").casefold() != f"MOVZ W1, 0x{max_value:x}".casefold():
            raise ValueError(f"fixed range operands differ between the raw binary and Cpp2IL at {call_va:#x}")
        require_instruction(face_ins, draw["store_va"], draw["store"], "fixed draw output store")
        if branch_target(binary, segments, call_va) != 0x16E6780:
            raise ValueError(f"fixed Random.Range raw call target changed at {call_va:#x}")
        row = {"call_va": hex(call_va), "range": [min_value, max_value],
               "output_index": draw["output_index"]}
        if "zero_index" in draw:
            row["also_writes_zero_index"] = draw["zero_index"]
        fixed_rows.append(row)

    if len(re.findall(r"\bBL 0x16E6780\b", "\n".join(face_ins.values()))) != 18:
        raise ValueError("dns.randomface no longer has exactly 18 Random.Range call sites")
    if branch_target(binary, segments, 0xB55C10) != 0xB2BB2C or branch_target(binary, segments, 0xB55C40) != 0xB557DC:
        raise ValueError("root.creatperson face/name call edges changed")
    require_instruction(creator_ins, 0xB55C10, "BL 0xB2BB2C", "root.creatperson -> dns.randomface")
    require_instruction(creator_ins, 0xB55C40, "BL 0xB557DC", "root.creatperson -> root.creatname")

    beauty_instruction_evidence = {}
    for pc, (expected_word, expected_op) in BEAUTY_INSTRUCTIONS.items():
        actual_word = u32(binary, file_offset_for_va(segments, pc, 4))
        if actual_word != expected_word:
            raise ValueError(f"root.beauty ARM64 word changed at {pc:#x}: {actual_word:#010x}")
        require_instruction(beauty_ins, pc, expected_op, "root.beauty rule")
        beauty_instruction_evidence[f"0x{pc:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": beauty_ins[pc],
        }

    beauty_creation_instruction_evidence = {}
    for pc, (expected_word, expected_op) in CREATION_BEAUTY_INSTRUCTIONS.items():
        actual_word = u32(binary, file_offset_for_va(segments, pc, 4))
        if actual_word != expected_word:
            raise ValueError(f"root.creatperson appearance-flow ARM64 word changed at {pc:#x}: {actual_word:#010x}")
        require_instruction(creator_ins, pc, expected_op, "root.creatperson appearance flow")
        beauty_creation_instruction_evidence[f"0x{pc:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": creator_ins[pc],
        }

    for pc, target in {
        0xB55C10: 0xB2BB2C,
        0xB55C34: 0xCC0444,
        0xB56294: 0xCC027C,
        0xB562A0: 0xB56338,
        0xB562C0: 0xCC0444,
    }.items():
        actual_target = branch_target(binary, segments, pc)
        if actual_target != target:
            raise ValueError(f"root.creatperson appearance call target changed at {pc:#x}: {actual_target:#x}")

    implementation = IMPLEMENTATION.read_text(encoding="utf-8")
    for table in FACE_TABLES:
        match = re.search(rf"^  {table['name']}: Object\.freeze\((\[[^\n]*\])\),$", implementation, re.M)
        if not match or json.loads(match.group(1)) != tables[table["name"]]["values_by_type_3_then_4"]:
            raise ValueError(f"Prototype data for {table['name']} differs from the native initializer")

    game_implementation = GAME_IMPLEMENTATION.read_text(encoding="utf-8")
    beauty_helper_match = re.search(
        r"export function beautifyNativePersonAppearance\(appearance\) \{(?P<body>.*?)\n\}",
        implementation,
        re.S,
    )
    if not beauty_helper_match:
        raise ValueError("Prototype root.beauty helper is missing")
    beauty_helper_body = beauty_helper_match.group("body")
    expected_beauty_logic = [
        "appearance[2] = 3;",
        "eye <= 12 && selectorHasMask(eye, 0x1C02)",
        "appearance[5] = 8;",
        "(appearance[6] >>> 0) <= 1",
        "appearance[6] = 10;",
        "appearance[2] = 8;",
        "eye <= 13 && selectorHasMask(eye, 0x3422)",
        "appearance[5] = 2;",
        "mouth <= 12 && selectorHasMask(mouth, 0x1F03)",
        "appearance[6] = 4;",
        "brow <= 6 && selectorHasMask(brow, 0x64)",
        "appearance[4] = 0;",
    ]
    if any(fragment not in beauty_helper_body for fragment in expected_beauty_logic):
        raise ValueError("Prototype root.beauty selector conditions or output writes changed")
    creator_beauty_helper_match = re.search(
        r"function applyNativeCreatorBeauty\(appearance, tags\) \{(?P<body>.*?)\n\}",
        game_implementation,
        re.S,
    )
    if not creator_beauty_helper_match:
        raise ValueError("Prototype tag-gated creator beauty helper is missing")
    creator_beauty_helper_body = creator_beauty_helper_match.group("body")
    if "tags.includes(0)" not in creator_beauty_helper_body or "beautifyNativePersonAppearance(appearance)" not in creator_beauty_helper_body:
        raise ValueError("Prototype creator beauty must run only when generated tags contain 0")

    beauty_call_sites = []
    for call in re.finditer(r"applyNativeCreatorBeauty\(", game_implementation):
        if game_implementation[:call.start()].rstrip().endswith("function"):
            continue
        declarations = list(re.finditer(
            r"(?m)^(?:export\s+)?function\s+([A-Za-z0-9_]+)\s*\(",
            game_implementation[:call.start()],
        ))
        if not declarations:
            raise ValueError("A tag-gated creator beauty call is not inside a named game helper")
        caller = declarations[-1].group(1)
        if caller != "applyNativeCreatorBeauty":
            beauty_call_sites.append(caller)
    expected_beauty_call_sites = [
        "createNativeAddayGuestFromRolls",
        "createNativeAddayPartnerChild",
        "createNativeEvent71Child",
        "createNativeChampionshipCandidate",
        "createNativeAutoRecruitment",
        "createNativeAddayFallbackGuest",
        "createNativeEvent81GeneratedGuest",
    ]
    if beauty_call_sites != expected_beauty_call_sites:
        raise ValueError(
            "Prototype appearance-helper call sites changed: "
            f"expected {expected_beauty_call_sites}, got {beauty_call_sites}"
        )

    def mask_selectors(mask: int, maximum: int) -> list[int]:
        return [selector for selector in range(maximum + 1) if mask & (1 << selector)]

    beauty_analysis = {
        "status": "PASS_HASH_PINNED_ROOT_BEAUTY_VECTOR_TRANSFORM",
        "method": {"name": "root.beauty(System.Int32[] p0face)", "entry_va": "0x00B56338"},
        "creator_flow": {
            "raw_vector_source": "root.creatperson calls dns.randomface(type,pid) at 0x00B55C10 and stores the returned vector in its face map keyed by person ID at 0x00B55C34.",
            "beauty_gate": "After tag removals, List<Int32>.Contains(0) at 0x00B5624C; CBZ W0 at 0x00B56250 skips beauty and branches to 0x00B562C4 when tag 0 is absent.",
            "beauty_input": "root.creatperson retrieves the vector by person.id (+0x28), passes the same reference as root.beauty's array argument, then stores that reference back in the same dictionary.",
            "beauty_call_va": "0x00B562A0",
            "person_id_offset": "0x28",
            "dictionary_get_va": "0x00B56294",
            "dictionary_writeback_va": "0x00B562C0",
            "mutates_input_in_place": True,
        },
        "vector_indices": {"type": 1, "face_family": 2, "brow": 4, "eyes": 5, "mouth": 6},
        "transform_by_type": {
            "4": {
                "face_family": 3,
                "eyes": {"when_unsigned_value_at_most": 12, "selector_mask": "0x1C02",
                         "matching_selectors": mask_selectors(0x1C02, 12), "write": 8},
                "mouth": {"when_unsigned_value_at_most": 1, "write": 10},
            },
            "3": {
                "face_family": 8,
                "eyes": {"when_unsigned_value_at_most": 13, "selector_mask": "0x3422",
                         "matching_selectors": mask_selectors(0x3422, 13), "write": 2},
                "mouth": {"when_unsigned_value_at_most": 12, "selector_mask": "0x1F03",
                          "matching_selectors": mask_selectors(0x1F03, 12), "write": 4},
                "brow": {"when_unsigned_value_at_most": 6, "selector_mask": "0x64",
                         "matching_selectors": mask_selectors(0x64, 6), "write": 0},
            },
        },
        "random_draws_consumed": 0,
        "prototype_integration": {
            "status": "PASS_SEVEN_CREATOR_ROUTES_TAG_0_GATE_ROOT_BEAUTY",
            "call_sites": beauty_call_sites,
            "helper": "applyNativeCreatorBeauty",
            "gate": "creator-generated tags include 0",
            "child_routes": ["createNativeAddayPartnerChild", "createNativeEvent71Child"],
            "avatar_renderer_consumes": "person.nativeAppearance",
            "scope": "This inventories tag-gated prototype calls. Child routes gate the temporary root.creatperson face before beanface replaces it; only the hash-pinned root.creatperson callsite proves the native direct flow.",
        },
        "instructions": {**beauty_instruction_evidence, **beauty_creation_instruction_evidence},
        "source_sha256": {
            "unityframework": sha256(binary),
            "cpp2il_root": sha256(sources["root.txt"]),
            "cpp2il_person_fields": sha256(sources["person.cs"]),
        },
        "limitation": "Static transform and prototype projection are verified; original-app rendered pixels and Unity global RNG state are not compared.",
    }

    face_draws = [
        {"table": table["name"], "call_va": hex(table["call_va"]),
         "range_by_type": [[0, value + 1] for value in tables[table["name"]]["values_by_type_3_then_4"]],
         "output_index": table["output_index"]}
        for table in FACE_TABLES
    ]
    report = {
        "schema_version": 1,
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": 4,
                   "architecture": "arm64", "unityframework_sha256": sha256(binary),
                   "metadata_sha256": sha256(sources["global-metadata.dat"])},
        "analysis": {
            "call_order": [
                {"caller": "root.creatperson", "callee": "dns.randomface", "call_va": "0x00B55C10"},
                {"caller": "root.creatperson", "callee": "root.creatname", "call_va": "0x00B55C40"},
            ],
            "result_vector": {"native_type": "Int32[22]", "output_count": 22,
                              "pid_index": 0, "type_index": 1,
                              "unwritten_zero_indices": [3],
                              "explicit_zero_indices": [10]},
            "type_index": {"formula": "type - 3", "valid_native_types": [3, 4]},
            "tables": tables,
            "ordered_table_draws": face_draws,
            "ordered_fixed_draws": fixed_rows,
            "successful_path_random_range_call_count": 18,
            "random_range_semantics": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)",
            "root_beauty_postprocess": beauty_analysis,
        },
        "evidence": {"sources": {name: {"path": evidence_path(path), "sha256": sha256(sources[name])}
                                    for name, path in paths.items()},
                     "prototype_helper": str(IMPLEMENTATION.relative_to(PROJECT)),
                     "prototype_game_integration": str(GAME_IMPLEMENTATION.relative_to(PROJECT))},
        "limitations": [
            "This reproduces dns.randomface's raw integer vector only when supplied with the same bounded integer draws; Unity's global random algorithm and state are not reproduced.",
            "root.beauty's deterministic transform is mapped and gated by generated tag 0 across seven prototype creator routes; only the hash-pinned root.creatperson callsite proves the native direct flow. Final original-app sprite/pixel parity has not been compared at runtime.",
            "root.creatperson has additional random draws before and after dns.randomface; full person-generation RNG order and seeded roster data remain unresolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "Native person appearance vector — static evidence",
        "Target: 建立门派 1.368 build 4, ARM64",
        f"UnityFramework SHA-256: {sha256(binary)}",
        "Static analysis only; no original-app runtime comparison.",
        "",
        "root.creatperson calls dns.randomface at 0x00B55C10 before root.creatname at 0x00B55C40.",
        "dns.randomface allocates Int32[22], storing pid at index 0 and type at index 1.",
        "It computes table index type - 3; the seven c_* arrays have two elements for types 3 and 4.",
        "",
        "Static tables (array order is type 3, then type 4):",
    ]
    for table in FACE_TABLES:
        data = tables[table["name"]]
        lines.append(f"  {table['name']} @ {data['field_offset']}: {data['values_by_type_3_then_4']}; output index {table['output_index']}")
    lines.extend(["", "Ordered fixed-range draws (upper bound exclusive):"])
    for row in fixed_rows:
        lines.append(f"  {row['call_va']}: {row['range']} -> index {row['output_index']}" +
                     (f" (also zeroes index {row['also_writes_zero_index']})" if "also_writes_zero_index" in row else ""))
    lines.extend([
        "",
        "The valid type-3/type-4 path makes seven table-bounded draws followed by eleven fixed-range draws.",
        "",
        "root.creatperson calls generated-tags.Contains(0) at 0x00B5624C; the CBZ at 0x00B56250 skips beauty when tag 0 is absent. When present, it reloads the generated vector, calls root.beauty at 0x00B562A0, and writes the same mutated vector back.",
        "root.beauty type 4: face-family slot 2=3; eye selectors {1,10,11,12} become 8; mouth selectors 0..1 become 10.",
        "root.beauty type 3: face-family slot 2=8; eye selectors {1,5,10,12,13} become 2; mouth selectors {0,1,8,9,10,11,12} become 4; brow selectors {2,5,6} become 0.",
        "The prototype gates this zero-draw postprocess on generated tag 0 in seven creator routes before avatar rendering. The two child routes process the temporary creator face before beanface replaces it; JSON records the callsite inventory without claiming that every route duplicates root.creatperson.",
        "Prototype helper: src/native-person-appearance.mjs. Inject an integer range source for controlled tests.",
        "The default local provider uses Math.random and does not claim Unity RNG parity.",
        "",
        "Reproduce with: python3 scripts/analyze_native_person_appearance.py",
    ])
    DISASSEMBLY_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS_STATIC_PERSON_FACE_TABLES_DRAW_LAYOUT_AND_ROOT_BEAUTY",
                      "face_tables": {name: row["values_by_type_3_then_4"] for name, row in tables.items()},
                      "successful_path_random_range_calls": report["analysis"]["successful_path_random_range_call_count"],
                      "root_beauty_status": beauty_analysis["status"],
                      "beauty_integrated_routes": beauty_analysis["prototype_integration"]["call_sites"],
                      "output_vector_length": 22, "evidence": str(OUTPUT.relative_to(PROJECT))},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
