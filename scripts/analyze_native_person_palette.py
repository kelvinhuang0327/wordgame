#!/usr/bin/env python3
"""Verify native dns.getbdc/getec selectors and their Color32 palettes."""

from __future__ import annotations

import json
import re
from pathlib import Path

from analyze_native_person_name_generation import (
    disassembly_instructions,
    evidence_path,
    method_body,
    sha256,
)
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_mov_wide_chain,
    file_offset_for_va,
    ldr_base,
    macho_segments,
    preindexed_store_offset,
    store_offset,
    u32,
)
from decode_native_retarspeed_literals import read_literal

PROJECT = Path(__file__).resolve().parents[1]
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
FACE_CALLBACKS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass80_0.txt"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
MYDICINT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
MYDICINT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicint.cs"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-37-af.json"
IMPLEMENTATION = PROJECT / "src/native-person-palette.mjs"
OUTPUT = PROJECT / "research/evidence/native-person-palette-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-palette-disassembly.txt"

EXPECTED_HASHES = {
    "UnityFramework": EXPECTED_UNITY_SHA256,
    "global-metadata.dat": EXPECTED_METADATA_SHA256,
    "dns.txt": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root palette callbacks": "73ff6650c8ef4ac25f2ff33438269672224fe1574b8d7ef41d198fa52b21051b",
    "dns.cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "recovered-static-game-data.json": "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    "resources.assets-37-af.json": "262068affe6550f5fa885142e581f7be0fa8667bb905f298927dc7dbd5383934",
    "root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "mydicint.txt": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
    "mydicint.cs": "a4e634940a922d008af6be45808ab5335312e18289358de65d0b63607c6b03b7",
}

PALETTES = {
    "bodycolors": {
        "field_offset": 0xF0,
        "length": 8,
        "allocation_call_va": 0xB2F0D8,
        "length_load_va": 0xB2F0D4,
        "static_store_va": 0xB2F194,
    },
    "eyecolors": {
        "field_offset": 0x100,
        "length": 9,
        "allocation_call_va": 0xB2F428,
        "length_load_va": 0xB2F424,
        "static_store_va": 0xB2F4E4,
    },
}


def read_sources() -> tuple[dict[str, bytes], dict[str, Path]]:
    paths = {
        "UnityFramework": UNITY,
        "global-metadata.dat": METADATA,
        "dns.txt": DNS_DUMP,
        "root.txt": ROOT_DUMP,
        "root palette callbacks": FACE_CALLBACKS_DUMP,
        "dns.cs": DNS_FIELDS,
        "recovered-static-game-data.json": STATIC_DATA,
        "resources.assets-37-af.json": LOCALIZATION,
        "root.cs": ROOT_FIELDS,
        "mydicint.txt": MYDICINT_DUMP,
        "mydicint.cs": MYDICINT_FIELDS,
    }
    sources = {name: path.read_bytes() for name, path in paths.items()}
    for name, expected in EXPECTED_HASHES.items():
        actual = sha256(sources[name])
        if actual != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {actual}")
    return sources, paths


def require_instruction(instructions: dict[int, str], pc: int, expected: str, label: str) -> None:
    actual = instructions.get(pc)
    if actual is None or actual.casefold() != expected.casefold():
        raise ValueError(f"{label} at {pc:#x} changed: expected {expected!r}, got {actual!r}")


def verify_palette_vector_writers(callback_source: str) -> dict[str, list[dict]]:
    array_data_offset = 0x20
    slots_by_kind = {
        "bodycolor": (10, 11, 12),
        "eyecolor": (13, 14, 15),
    }
    callback_sites = {
        "bodycolor": {
            "<showcreatface>b__2()": (0xBF5F24, 0xBF5FB4, 0xBF6044),
            "<showcreatface>b__3()": (0xBF6328, 0xBF63B8, 0xBF6448),
        },
        "eyecolor": {
            "<showcreatface>b__6()": (0xBF6C0C, 0xBF6C9C, 0xBF6D2C),
            "<showcreatface>b__7()": (0xBF7010, 0xBF70A0, 0xBF7130),
        },
    }
    expected_offsets = {
        kind: tuple(array_data_offset + slot * 4 for slot in slots)
        for kind, slots in slots_by_kind.items()
    }
    reports = {}
    for kind, callbacks in callback_sites.items():
        reports[kind] = []
        for method, sites in callbacks.items():
            body = method_body(callback_source, f"System.Void {method}")
            instructions = disassembly_instructions(body)
            writes = []
            for site, offset, slot in zip(sites, expected_offsets[kind], slots_by_kind[kind]):
                actual = instructions.get(site)
                match = re.fullmatch(r"STR W\d+, \[X\d+ \+ 0x([0-9a-fA-F]+)\]", actual or "", re.I)
                if not match or int(match.group(1), 16) != offset:
                    raise ValueError(f"{method} palette vector store at {site:#x} changed: {actual!r}")
                source = instructions.get(site - 4)
                if source is None or not re.fullmatch(r"LDR W\d+, \[X\d+ \+ 0x(?:20|24|28)\]", source, re.I):
                    raise ValueError(f"{method} palette component load before {site:#x} changed: {source!r}")
                writes.append({
                    "store_va": hex(site),
                    "source_load_va": hex(site - 4),
                    "array_element_byte_offset": hex(offset),
                    "appearance_vector_slot": slot,
                })
            reports[kind].append({"method": f"root+<>c__DisplayClass80_0.{method}", "writes": writes})
    return reports


def resolve_string_argument(binary: bytes, metadata: bytes, segments: list,
                            instructions: dict[int, str], callsite: int) -> dict:
    loads = [
        address for address in sorted(instructions)
        if callsite - 0x20 <= address < callsite
        and re.fullmatch(r"LDR X1, \[X\d+\]", instructions[address], re.I)
    ]
    if not loads:
        raise ValueError(f"no string argument load before call at {callsite:#x}")
    load_site = loads[-1]
    base = re.fullmatch(r"LDR X1, \[(X\d+)\]", instructions[load_site], re.I).group(1).upper()
    register = int(base[1:])
    if ldr_base(binary, segments, load_site, expected_rt=1) != register:
        raise ValueError(f"raw ARM64 string load disagrees with ISIL at {load_site:#x}")
    adds = [
        address for address in sorted(instructions)
        if address < load_site
        and re.fullmatch(rf"ADD {base}, {base}, 0x[0-9a-fA-F]+", instructions[address], re.I)
    ]
    if not adds:
        raise ValueError(f"no literal ADD for string argument before {load_site:#x}")
    add_site = adds[-1]
    pages = [
        address for address in sorted(instructions)
        if address < add_site and re.fullmatch(rf"ADRP {base}, 0x[0-9a-fA-F]+", instructions[address], re.I)
    ]
    if not pages or pages[-1] + 4 != add_site:
        raise ValueError(f"non-adjacent or missing string ADRP/ADD before {load_site:#x}")
    page_site = pages[-1]
    storage = add_target(binary, add_site, register, adrp_target(binary, page_site, register))
    literal = read_literal(binary, metadata, storage, segments)
    return {
        "string": literal["value"],
        "storage_address": literal["storage_address"],
        "encoded_usage": literal["encoded_usage"],
        "literal_index": literal["literal_index"],
        "arm64_adrp_va": hex(page_site),
        "arm64_add_va": hex(add_site),
        "arm64_load_va": hex(load_site),
    }


def parse_js_rows(source: str, section_name: str, property_name: str) -> list[list[int]]:
    section_start = source.index(f"export const {section_name}")
    section_end = source.find("\nexport const ", section_start + 1)
    section = source[section_start:section_end if section_end >= 0 else None]
    marker = f"{property_name}: freezeRows("
    marker_at = section.find(marker)
    if marker_at < 0:
        raise ValueError(f"Missing {section_name}.{property_name} in prototype palette helper")
    array_start = section.find("[", marker_at + len(marker))
    depth = 0
    for index in range(array_start, len(section)):
        if section[index] == "[":
            depth += 1
        elif section[index] == "]":
            depth -= 1
            if depth == 0:
                literal = re.sub(r",(?=\s*[\]])", "", section[array_start:index + 1])
                return json.loads(literal)
    raise ValueError(f"Unclosed array for {section_name}.{property_name}")


def decode_palette(binary: bytes, instructions: dict[int, str], segments: list,
                   name: str, field: dict[str, int]) -> list[dict]:
    expected_length = field["length"]
    expected_field_offset = field["field_offset"]
    store_va = field["static_store_va"]
    allocation_va = field["allocation_call_va"]
    require_instruction(instructions, field["length_load_va"], f"MOVZ W1, 0x{expected_length:x}",
                        f"{name} array length")
    require_instruction(instructions, allocation_va, "BL 0xA549C4", f"{name} array allocation")
    if branch_target(binary, segments, allocation_va) != 0xA549C4:
        raise ValueError(f"{name} allocation call target changed")
    store_instruction = instructions.get(store_va, "")
    store_match = re.fullmatch(r"STR X(\d+), \[X(\d+) \+ 0x[0-9a-fA-F]+\](!)?", store_instruction)
    if not store_match:
        raise ValueError(f"{name} static field store changed at {store_va:#x}: {store_instruction!r}")
    rt, rn = int(store_match.group(1)), int(store_match.group(2))
    offset_decoder = preindexed_store_offset if store_match.group(3) else store_offset
    actual_field_offset = offset_decoder(binary, segments, store_va, expected_rt=rt, expected_rn=rn)
    if actual_field_offset != expected_field_offset:
        raise ValueError(f"{name} native field offset changed to {actual_field_offset:#x}")

    ordered = sorted(instructions.items())
    allocation_index = next(index for index, (pc, _) in enumerate(ordered) if pc == allocation_va)
    static_store_index = next(index for index, (pc, _) in enumerate(ordered) if pc == store_va)
    rows = []
    for slot in range(expected_length):
        value_offset = 0x20 + slot * 4
        pattern = re.compile(rf"STR W(\d+), \[X1 \+ 0x{value_offset:x}\]", re.I)
        stores = [
            (index, pc, match)
            for index, (pc, op) in enumerate(ordered)
            if allocation_index < index < static_store_index
            and (match := pattern.fullmatch(op))
        ]
        if len(stores) != 1:
            raise ValueError(f"{name}[{slot}] expected one initializer store, found {len(stores)}")
        instruction_index, store_pc, match = stores[0]
        register = int(match.group(1))
        decoded = decode_mov_wide_chain(
            binary, segments, ordered, instruction_index, register, allocation_index + 1,
        )
        if decoded is None:
            raise ValueError(f"{name}[{slot}] has no constant MOVZ/MOVN/MOVK initializer")
        packed, move_pcs = decoded
        packed &= 0xFFFFFFFF
        raw_store = u32(binary, file_offset_for_va(segments, store_pc, 4))
        rgba = [(packed >> shift) & 0xFF for shift in (0, 8, 16, 24)]
        rows.append({
            "slot": slot,
            "packed_uint32": f"0x{packed:08X}",
            "rgba": rgba,
            "value_store_va": hex(store_pc),
            "value_store_instruction": instructions[store_pc],
            "value_store_raw_instruction": f"0x{raw_store:08X}",
            "value_immediate_vas": [hex(pc) for pc in move_pcs],
        })
    return rows


def decode_selector_rows(static_data: dict, field_name: str, field_offset: int,
                         expected_count: int) -> list[list[int]]:
    table = static_data["nested_tables"][field_name]
    if table["declared_type"] != "Int32[][]" or int(table["native_field_offset"], 16) != field_offset:
        raise ValueError(f"dns.{field_name} declaration/field offset changed")
    if table["native_outer_array_length"] != expected_count:
        raise ValueError(f"dns.{field_name} row count changed")
    rows = table["rows"]
    if [row["slot"] for row in rows] != list(range(expected_count)):
        raise ValueError(f"dns.{field_name} row order is incomplete")
    if any(row["native_array_length"] != 3 or len(row["values"]) != 3 for row in rows):
        raise ValueError(f"dns.{field_name} is no longer a three-integer selector table")
    return [row["values"] for row in rows]


def main() -> None:
    sources, paths = read_sources()
    binary = sources["UnityFramework"]
    segments = macho_segments(binary)
    dns_text = sources["dns.txt"].decode("utf-8")
    root_text = sources["root.txt"].decode("utf-8")
    dns_fields = sources["dns.cs"].decode("utf-8")
    root_fields = sources["root.cs"].decode("utf-8")
    mydicint_text = sources["mydicint.txt"].decode("utf-8")
    palette_callbacks_text = sources["root palette callbacks"].decode("utf-8")
    static_data = json.loads(sources["recovered-static-game-data.json"])
    localization = json.loads(sources["resources.assets-37-af.json"])
    implementation = IMPLEMENTATION.read_text(encoding="utf-8")

    cctor = method_body(dns_text, "System.Void .cctor()")
    getbdc = method_body(dns_text, "System.Int32 getbdc()")
    getec = method_body(dns_text, "System.Int32 getec(System.Int32 t0, System.Int32 t1, System.Int32 t2)")
    creator = method_body(root_text, "System.Void showcreatface()")
    int_setter = method_body(mydicint_text, "System.Void set_Item(System.String i, System.Int64 value)")
    int_getter = method_body(mydicint_text, "System.Int64 get_Item(System.String i)")
    cctor_ins = disassembly_instructions(cctor)
    getbdc_ins = disassembly_instructions(getbdc)
    getec_ins = disassembly_instructions(getec)
    creator_ins = disassembly_instructions(creator)
    int_setter_ins = disassembly_instructions(int_setter)
    int_getter_ins = disassembly_instructions(int_getter)
    palette_vector_writers = verify_palette_vector_writers(palette_callbacks_text)

    for name, field in (("bodycolors", 0xF0), ("eyecolors", 0x100)):
        declaration = re.search(
            rf"public static Color32\[\] {name}; //Field offset: (0x[0-9A-Fa-f]+)", dns_fields,
        )
        if not declaration or int(declaration.group(1), 16) != field:
            raise ValueError(f"dns.{name} declaration or field offset changed")

    body_selectors = decode_selector_rows(static_data, "bodycolor", 0xE8, 8)
    eye_selectors = decode_selector_rows(static_data, "eyecolor", 0xF8, 9)
    body_palette = decode_palette(binary, cctor_ins, segments, "bodycolors", PALETTES["bodycolors"])
    eye_palette = decode_palette(binary, cctor_ins, segments, "eyecolors", PALETTES["eyecolors"])
    body_rgba = [row["rgba"] for row in body_palette]
    eye_rgba = [row["rgba"] for row in eye_palette]

    for pc, expected in {
        0xB2B514: "LDR X8, [X8 + 0xE8]",
        0xB2B534: "LDR W23, [X21 + 0x48]",
        0xB2B578: "LDR W8, [X8 + 0x20]",
        0xB2B590: "LDR W23, [X21 + 0x4C]",
        0xB2B5D4: "LDR W8, [X8 + 0x24]",
        0xB2B5EC: "LDR W23, [X21 + 0x50]",
        0xB2B630: "LDR W8, [X8 + 0x28]",
        0xB2B668: "MOVZ W19, 0x0",
        0xB2B66C: "MOV X0, X19",
    }.items():
        require_instruction(getbdc_ins, pc, expected, "dns.getbdc")
    for pc, expected in {
        0xB2B6FC: "LDR X8, [X8 + 0xF8]",
        0xB2B750: "LDR W8, [X8 + 0x20]",
        0xB2B754: "CMP W8, W21",
        0xB2B79C: "LDR W8, [X8 + 0x24]",
        0xB2B7A0: "CMP W8, W20",
        0xB2B7E8: "LDR W8, [X8 + 0x28]",
        0xB2B7EC: "CMP W8, W19",
        0xB2B80C: "MOVZ W22, 0x0",
        0xB2B7F4: "MOV X0, X22",
    }.items():
        require_instruction(getec_ins, pc, expected, "dns.getec")

    require_instruction(creator_ins, 0xB5E454, "BL 0xB2B444", "root.showcreatface body color lookup")
    require_instruction(creator_ins, 0xB5E914, "BL 0xB2B690", "root.showcreatface eye color lookup")
    if branch_target(binary, segments, 0xB5E454) != 0xB2B444:
        raise ValueError("root.showcreatface -> dns.getbdc branch target changed")
    if branch_target(binary, segments, 0xB5E914) != 0xB2B690:
        raise ValueError("root.showcreatface -> dns.getec branch target changed")
    root_ints = re.search(r"\bmydicint\s+ints; //Field offset: (0x[0-9A-Fa-f]+)", root_fields)
    if not root_ints or int(root_ints.group(1), 16) != 0xA8:
        raise ValueError("root.ints no longer resolves to mydicint at field offset 0xA8")
    personsface = re.search(
        r"Dictionary<Int32,\s*Int32\[\]>\s+personsface; //Field offset: (0x[0-9A-Fa-f]+)",
        dns_fields,
    )
    if not personsface or int(personsface.group(1), 16) != 0x40:
        raise ValueError("dns.personsface no longer resolves to Dictionary<Int32, Int32[]> at field offset 0x40")
    for pc, expected in {
        0xB5E838: "LDR X8, [X25]",
        0xB5E83C: "LDR X8, [X8 + 0xB8]",
        0xB5E840: "LDR X0, [X8 + 0x40]",
        0xB5E870: "LDR W9, [X8 + 0x18]",
        0xB5E874: "CMP W9, 0xD",
        0xB5E44C: "LDR X22, [X27 + 0xA8]",
        0xB5E468: "SXTW X2, W0",
        0xB5E474: "BL 0xB3C924",
        0xB5E928: "SXTW X2, W0",
        0xB5E934: "BL 0xB3C924",
        0xB5E88C: "LDR W23, [X8 + 0x54]",
        0xB5E8D0: "LDR W24, [X8 + 0x58]",
        0xB5E904: "LDR W2, [X8 + 0x5C]",
    }.items():
        require_instruction(creator_ins, pc, expected, "root.showcreatface palette-state mapping")
    if not int_setter_ins or min(int_setter_ins) != 0xB3C924:
        raise ValueError("mydicint.set_Item(string, Int64) entry moved")
    if not int_getter_ins or min(int_getter_ins) != 0xB2B388:
        raise ValueError("mydicint.get_Item(string) entry moved")
    require_instruction(int_getter_ins, 0xB2B428, "MOVZ X0, 0x0", "mydicint missing-key default")

    palette_state = {
        "dictionary_field": "root.ints",
        "dictionary_field_offset": root_ints.group(1).lower(),
        "setter_signature": "System.Void mydicint.set_Item(System.String i, System.Int64 value)",
        "setter_entry_va": hex(min(int_setter_ins)),
        "missing_key_default": 0,
        "selectors": {},
    }
    for kind, lookup_pc, store_pc, key in (
        ("bodycolor", 0xB5E454, 0xB5E474, "bdc"),
        ("eyecolor", 0xB5E914, 0xB5E934, "ec"),
    ):
        reference = resolve_string_argument(
            binary, sources["global-metadata.dat"], segments, creator_ins, store_pc,
        )
        if reference["string"] != key:
            raise ValueError(f"{kind} palette index is stored under {reference['string']!r}, expected {key!r}")
        if branch_target(binary, segments, store_pc) != min(int_setter_ins):
            raise ValueError(f"{kind} palette index no longer targets root.ints.set_Item")
        palette_state["selectors"][kind] = {
            "lookup_method_va": hex(lookup_pc),
            "lookup_result_index": True,
            "root_ints_key": key,
            "set_item_call_va": hex(store_pc),
            "key_string_reference": reference,
        }
    palette_state["selector_input_sources"] = {
        "array_data_offset": "0x20",
        "array_element_size": 4,
        "bodycolor": [
            {"appearance_vector_slot": slot, "component_byte_offset": hex(0x20 + slot * 4)}
            for slot in (10, 11, 12)
        ],
        "eyecolor": [
            {"call_argument": "t0", "source_load_va": hex(0xB5E88C), "component_byte_offset": "0x54", "appearance_vector_slot": 13},
            {"call_argument": "t1", "source_load_va": hex(0xB5E8D0), "component_byte_offset": "0x58", "appearance_vector_slot": 14},
            {"call_argument": "t2", "source_load_va": hex(0xB5E904), "component_byte_offset": "0x5c", "appearance_vector_slot": 15},
        ],
        "source_dictionary": "dns.personsface",
        "source_dictionary_field_offset": personsface.group(1).lower(),
        "component_identity": "root.showcreatface loads a face array from dns.personsface; each byte offset is translated from the IL2CPP array data start at 0x20.",
    }
    palette_state["vector_palette_writers"] = palette_vector_writers
    if localization.get("face1") != "肤色" or localization.get("face3") != "瞳色":
        raise ValueError("Localized face color labels changed")

    if parse_js_rows(implementation, "NATIVE_PERSON_COLOR_SELECTORS", "bodycolor") != body_selectors:
        raise ValueError("Prototype body selector table differs from native dns.bodycolor")
    if parse_js_rows(implementation, "NATIVE_PERSON_COLOR_SELECTORS", "eyecolor") != eye_selectors:
        raise ValueError("Prototype eye selector table differs from native dns.eyecolor")
    if parse_js_rows(implementation, "NATIVE_PERSON_COLOR_PALETTES", "bodycolor") != body_rgba:
        raise ValueError("Prototype body Color32 palette differs from native dns.bodycolors")
    if parse_js_rows(implementation, "NATIVE_PERSON_COLOR_PALETTES", "eyecolor") != eye_rgba:
        raise ValueError("Prototype eye Color32 palette differs from native dns.eyecolors")

    report = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": 4,
            "architecture": "arm64",
            "unityframework_sha256": sha256(binary),
            "metadata_sha256": sha256(sources["global-metadata.dat"]),
        },
        "analysis": {
            "bodycolor": {
                "native_field_offset": "0xe8",
                "selector_rows": body_selectors,
                "palette_field": "dns.bodycolors",
                "palette_field_offset": "0xf0",
                "palette_rows_rgba": body_rgba,
                "lookup_method_va": "0x00B2B444",
                "lookup_result": "first matching selector row; zero when no row matches",
            },
            "eyecolor": {
                "native_field_offset": "0xf8",
                "selector_rows": eye_selectors,
                "palette_field": "dns.eyecolors",
                "palette_field_offset": "0x100",
                "palette_rows_rgba": eye_rgba,
                "lookup_method_va": "0x00B2B690",
                "lookup_result": "matching selector row; zero when no row matches",
            },
            "ui_calls": [
                {"caller": "root.showcreatface", "callee": "dns.getbdc", "call_va": "0x00B5E454",
                 "localized_key": "face1", "localized_label": localization["face1"]},
                {"caller": "root.showcreatface", "callee": "dns.getec", "call_va": "0x00B5E914",
                 "localized_key": "face3", "localized_label": localization["face3"]},
            ],
            "saved_palette_selection": palette_state,
        },
        "evidence": {
            "sources": {
                name: {"path": evidence_path(path), "sha256": sha256(sources[name])}
                for name, path in paths.items()
            },
            "prototype_helper": str(IMPLEMENTATION.relative_to(PROJECT)),
        },
        "limitations": [
            "Per-person facekey/facevalue list semantics remain unmapped; this evidence covers the native body/eye selector triplets in the 22-slot face vector.",
            "The local page renders a temporary palette preview and does not persist the edited vector to a disciple; original-app rendered pixel parity has not been compared.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "Native person color selector and Color32 palette — static evidence",
        "Target: 建立门派 1.368 build 4, ARM64",
        f"UnityFramework SHA-256: {sha256(binary)}",
        "The dns.getbdc/getec lookup and color words were checked against the raw ARM64 bytes.",
        "",
        "dns.getbdc @ 0x00B2B444 reads dns.bodycolor @ 0xE8 and compares three selectors.",
        "  selectors: " + json.dumps(body_selectors, ensure_ascii=False),
        "  bodycolors Color32 palette (RGBA): " + json.dumps(body_rgba, ensure_ascii=False),
        "  returns the matching row index; returns 0 when no row matches.",
        "",
        "dns.getec @ 0x00B2B690 reads dns.eyecolor @ 0xF8 and compares t0/t1/t2.",
        "  selectors: " + json.dumps(eye_selectors, ensure_ascii=False),
        "  eyecolors Color32 palette (RGBA): " + json.dumps(eye_rgba, ensure_ascii=False),
        "  returns the matching row index; returns 0 when no row matches.",
        "",
        "root.showcreatface calls getbdc at 0x00B5E454 for face1 (肤色) and getec at",
        "0x00B5E914 for face3 (瞳色).",
        "Both returned indices are stored in root.ints via mydicint.set_Item(string, Int64): bdc for body color and ec for eye color.",
        "mydicint.get_Item returns zero for a missing key. The eye selector arguments load from native UI component fields +0x54/+0x58/+0x5C.",
        "Hash-pinned root creator callbacks write body/eye selector tuples into appearance vector slots 10–12 and 13–15; IL2CPP array data begins at 0x20.",
        "root.showcreatface reads the face array from dns.personsface (dictionary field +0x40) and guards the array length before reading eye slots 13–15.",
        "Prototype helper: src/native-person-palette.mjs.",
        "facekey/facevalue list semantics remain unmapped. The browser page saves global bdc/ec indices and renders a temporary preview using a selected disciple vector.",
        "Original-runtime pixel parity and persistence of callback-edited vectors remain unresolved.",
        "",
        "Reproduce with: npm run analyze:person-palette",
    ]
    DISASSEMBLY_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "PASS_STATIC_PERSON_COLOR_TABLES_PALETTES_VECTOR_SLOTS_AND_SAVED_SELECTION_KEYS",
        "bodycolor_rows": len(body_selectors),
        "eyecolor_rows": len(eye_selectors),
        "body_palette_rows": len(body_rgba),
        "eye_palette_rows": len(eye_rgba),
        "evidence": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
