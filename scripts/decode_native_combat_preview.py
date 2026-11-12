#!/usr/bin/env python3
"""Verify root.showfightatk's expected-outcome preview for the pinned build 1.368."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
    u32,
    u64,
)

ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
FLOAT_DICTIONARY_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicfloat.txt"
FLOAT_DICTIONARY_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicfloat.cs"
LOCALE = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-combat-preview-analysis.json"

EXPECTED_SOURCE_HASHES = {
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "mydicfloat.txt": "f3a98d77741970620da5bcd547fdafd1a08b1925b5b04494dc9ae9f8203c03cd",
    "mydicfloat.cs": "1872de23db6eb3ead197d89707a2f72aac918c68fd60bf6c3a2b3d6aeaf89743",
    "resources.assets-40-af.json": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

METHOD = 0x00B71F10
EXPECTED_WORDS = {
    0x00B720A0: 0xD00097B9,  # ADRP X25, string-literal usage page for "atk"
    0x00B720A4: 0x91390339,  # ADD X25, X25, #0xE40
    0x00B72280: 0xBD40EF80,  # LDR S0, [X28, #0xEC] (_atk)
    0x00B7228C: 0x1E602929,  # FADD D9, D9, D0
    0x00B72290: 0xBD411F80,  # LDR S0, [X28, #0x11C] (atkmax)
    0x00B7229C: 0x1E602908,  # FADD D8, D8, D0
    0x00B722B8: 0xD00097BB,  # ADRP X27, string-literal usage page for "atkmax"
    0x00B722BC: 0x9139237B,  # ADD X27, X27, #0xE48
    0x00B722C0: 0xF9406660,  # LDR X0, [X19, #0xC8] (root.floats)
    0x00B722C8: 0xF9400321,  # LDR X1, [X25] ("atk" literal handle)
    0x00B722CC: 0x1E604120,  # FMOV D0, D9 (summed current attack)
    0x00B722D4: 0x97FF27D8,  # BL mydicfloat.set_Item
    0x00B722D8: 0xF9406660,  # LDR X0, [X19, #0xC8] (root.floats)
    0x00B722E0: 0xF9400361,  # LDR X1, [X27] ("atkmax" literal handle)
    0x00B722E4: 0x1E604100,  # FMOV D0, D8 (summed maximum attack)
    0x00B722EC: 0x97FF27D2,  # BL mydicfloat.set_Item
    0x00B72520: 0xBD402120,  # LDR S0, [X9, #0x20] (selected fightatk int32)
    0x00B72524: 0x5E21D808,  # SCVTF S8, S0
    0x00B72538: 0x52933348,  # MOVZ W8, #0x999A
    0x00B7253C: 0x72A7F328,  # MOVK W8, #0x3F99, LSL #16 (1.2f)
    0x00B72540: 0x1E270101,  # FMOV S1, W8
    0x00B72544: 0x1E210901,  # FMUL S1, S8, S1
    0x00B72548: 0x1E2A1002,  # FMOV S2, #0.25
    0x00B7254C: 0x1E220821,  # FMUL S1, S1, S2
    0x00B72550: 0x1E22C028,  # FCVT S8, S1; this replaces the prior D8 sum
    0x00B72554: 0x90007948,  # ADRP X8, native double-constant page
    0x00B72558: 0xFD436901,  # LDR D1, [X8, #0x6D0] (0.7f widened to double)
    0x00B7255C: 0x1E610800,  # FMUL D0, D0, D1
    0x00B72560: 0x1E682000,  # FCMP D0, D8
    0x00B72564: 0x54000345,  # B.PL: team*0.7 >= target threshold skips danger
    0x00B72568: 0xD00097E8,  # ADRP X8, fighte0 object-path literal
    0x00B7259C: 0xD00097E8,  # ADRP X8, fighte1 object-path literal
    0x00B725C8: 0x14000043,  # B to common fighte1/fighte2 state tail
    0x00B725E0: 0x90007948,  # ADRP X8, native double-constant page
    0x00B725E4: 0xFD436D01,  # LDR D1, [X8, #0x6D8] (0.3f widened to double)
    0x00B725E8: 0x1E610809,  # FMUL D9, D0, D1
    0x00B725EC: 0xD00097E8,  # ADRP X8, fighte0 object-path literal
    0x00B72604: 0x1E682120,  # FCMP D9, D8
    0x00B72608: 0x5400042D,  # B.LE: team*0.3 <= target threshold skips easy
    0x00B72628: 0xD00097E8,  # ADRP X8, fighte1 object-path literal
    0x00B7265C: 0xD00097E8,  # ADRP X8, fighte2 object-path literal
    0x00B726A8: 0xD00097E8,  # ADRP X8, fighte1 object-path literal
    0x00B726DC: 0xD00097E8,  # ADRP X8, fighte2 object-path literal
    0x00B7270C: 0x942DE95E,  # GameObject.SetActive(bool)
}

EXPECTED_CONDITIONAL_BRANCHES = {
    0x00B72564: 0x00B725CC,
    0x00B72608: 0x00B7268C,
}

EXPECTED_SET_ACTIVE_CALLS = {
    0x00B72598: 0x0016ECC84,
    0x00B72624: 0x0016ECC84,
    0x00B72658: 0x0016ECC84,
    0x00B726A4: 0x0016ECC84,
    0x00B726D8: 0x0016ECC84,
    0x00B7270C: 0x0016ECC84,
}

EXPECTED_SET_ACTIVE_VALUES = {
    0x00B72590: 1,  # dangerous indicator on
    0x00B725C4: 0,  # ordinary indicator off
    0x00B7261C: 0,  # easy path turns dangerous indicator off
    0x00B72650: 0,  # easy path turns ordinary indicator off
    0x00B72684: 1,  # easy indicator on
    0x00B7269C: 0,  # ordinary path turns dangerous indicator off
    0x00B726D0: 1,  # ordinary indicator on
    0x00B72704: 0,  # easy indicator off
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def conditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not a conditional branch: {word:#010x}")
    return pc + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)


def call_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"{pc:#x} is not an ARM64 BL call: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def decode_string_literal(binary: bytes, metadata: bytes,
                          segments: list[tuple[int, int, int, str]],
                          address: int, expected: str) -> dict:
    file_offset = file_offset_for_va(segments, address, 8)
    encoded = u64(binary, file_offset)
    kind = (encoded & 0xE0000000) >> 29
    if kind != 5:
        raise ValueError(f"{expected}: expected string-literal usage kind 5, got {kind}")
    literal_index = (encoded & 0x1FFFFFFF) >> 1
    table_offset, table_size = struct.unpack_from("<II", metadata, 8)
    data_offset, data_size = struct.unpack_from("<II", metadata, 16)
    entry = table_offset + literal_index * 8
    if entry + 8 > table_offset + table_size:
        raise ValueError(f"{expected}: metadata string index {literal_index} is outside the literal table")
    byte_length, data_index = struct.unpack_from("<II", metadata, entry)
    if data_index + byte_length > data_size:
        raise ValueError(f"{expected}: metadata string bytes are outside the literal data")
    value = metadata[data_offset + data_index:data_offset + data_index + byte_length].decode("utf-8")
    if value != expected:
        raise ValueError(f"string at {address:#x}: expected {expected!r}, got {value!r}")
    return {
        "address": hex(address),
        "literal_index": literal_index,
        "literal": value,
    }


def global_string(binary: bytes, metadata: bytes,
                  segments: list[tuple[int, int, int, str]],
                  adrp_pc: int, add_pc: int, register: int, immediate: int,
                  expected: str) -> dict:
    base = adrp_target(binary, adrp_pc, register)
    address = add_target(binary, add_pc, register, base)
    if address & 7:
        raise ValueError(f"unaligned string-literal handle for {expected}: {address:#x}")
    result = decode_string_literal(binary, metadata, segments, address, expected)
    result["adrp_pc"] = hex(adrp_pc)
    result["add_pc"] = hex(add_pc)
    result["add_immediate"] = hex(immediate)
    return result


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_dump = ROOT_DUMP.read_bytes()
    person_fields = PERSON_FIELDS.read_bytes()
    root_fields = ROOT_FIELDS.read_bytes()
    float_dictionary_dump = FLOAT_DICTIONARY_DUMP.read_bytes()
    float_dictionary_fields = FLOAT_DICTIONARY_FIELDS.read_bytes()
    locale_raw = LOCALE.read_bytes()
    inputs = {
        "unityframework": binary,
        "global_metadata": metadata,
        "root.txt": root_dump,
        "person.cs": person_fields,
        "root.cs": root_fields,
        "mydicfloat.txt": float_dictionary_dump,
        "mydicfloat.cs": float_dictionary_fields,
        "resources.assets-40-af.json": locale_raw,
    }
    hashes = {name: sha256(data) for name, data in inputs.items()}
    if hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned build 1.368 target")
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat SHA-256 differs from the pinned build 1.368 target")
    for name, expected in EXPECTED_SOURCE_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    root_text = root_dump.decode("utf-8")
    method = method_body(root_text, "System.Void showfightatk()")
    if "0x00B71F10 SUB X31, X31, 0xF0" not in method:
        raise ValueError("Cpp2IL showfightatk entry no longer matches 0x00B71F10")
    person_text = person_fields.decode("utf-8")
    if "public int _atk; //Field offset: 0xEC" not in person_text:
        raise ValueError("person._atk field layout at 0xEC changed")
    if "public int atkmax; //Field offset: 0x11C" not in person_text:
        raise ValueError("person.atkmax field layout at 0x11C changed")
    root_text_fields = root_fields.decode("utf-8")
    if "public mydicfloat floats; //Field offset: 0xC8" not in root_text_fields:
        raise ValueError("root.floats field layout at 0xC8 changed")
    float_dump_text = float_dictionary_dump.decode("utf-8")
    setter = method_body(float_dump_text, "System.Void set_Item(System.String i, System.Double value)")
    if "0x00B3C234 SUB X31, X31, 0x50" not in setter:
        raise ValueError("mydicfloat.set_Item no longer begins at 0x00B3C234")
    getter = method_body(float_dump_text, "System.Double get_Item(System.String i)")
    if "0x00B3C18C SUB X31, X31, 0x40" not in getter:
        raise ValueError("mydicfloat.get_Item no longer begins at 0x00B3C18C")
    float_fields_text = float_dictionary_fields.decode("utf-8")
    if "Dictionary<String, Double> re" not in float_fields_text:
        raise ValueError("mydicfloat dictionary value type is no longer Double")
    if "public void set_Item(string i, double value)" not in float_fields_text:
        raise ValueError("mydicfloat.set_Item signature no longer accepts double")
    if "BL 0xB3C234" not in method:
        raise ValueError("showfightatk no longer calls the verified mydicfloat.set_Item body")
    settlement_method = method_body(root_text, "System.Void ccrect0()")
    settlement_atk_read = (
        "0x00BD151C ADRP X10, 0x1297000",
        "0x00BD1520 ADD X10, X10, 0xE40",
        "0x00BD1524 LDR X1, [X10]",
        "0x00BD1534 BL 0xB3C18C",
    )
    if any(instruction not in settlement_method for instruction in settlement_atk_read):
        raise ValueError("root.ccrect0 no longer reads the shared atk key through mydicfloat.get_Item")
    if "Method: System.Double get_Item(System.String i)" not in float_dump_text:
        raise ValueError("mydicfloat.get_Item signature is missing")

    segments = macho_segments(binary)
    words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        words[hex(address)] = hex(actual)
    branches = {}
    for address, expected in EXPECTED_CONDITIONAL_BRANCHES.items():
        actual = conditional_branch_target(binary, segments, address)
        if actual != expected:
            raise ValueError(f"conditional branch changed at {address:#x}: expected {expected:#x}, got {actual:#x}")
        branches[hex(address)] = hex(actual)

    set_active_calls = {}
    for address, expected in EXPECTED_SET_ACTIVE_CALLS.items():
        actual = call_target(binary, segments, address)
        if actual != expected:
            raise ValueError(f"GameObject.SetActive call changed at {address:#x}: expected {expected:#x}, got {actual:#x}")
        set_active_calls[hex(address)] = hex(actual)
    set_active_values = {}
    for address, expected in EXPECTED_SET_ACTIVE_VALUES.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        expected_word = 0x52800001 | (expected << 5)  # MOVZ W1, #0 or #1
        if actual != expected_word:
            raise ValueError(f"SetActive bool changed at {address:#x}: expected {expected_word:#010x}, got {actual:#010x}")
        set_active_values[hex(address)] = expected

    locale = json.loads(locale_raw)
    labels = {
        "dangerous": {"key": "fighte0", "label": locale["fighte0"], "component": "text0/ftre0"},
        "ordinary": {"key": "fighte1", "label": locale["fighte1"], "component": "text0/ftre1"},
        "easy": {"key": "fighte2", "label": locale["fighte2"], "component": "text0/ftre2"},
    }
    expected_labels = {
        "dangerous": ("非常危險", "text0/ftre0"),
        "ordinary": ("普普通通", "text0/ftre1"),
        "easy": ("輕鬆獲勝", "text0/ftre2"),
    }
    for status, (label, component) in expected_labels.items():
        if labels[status]["label"] != label or labels[status]["component"] != component:
            raise ValueError(f"native preview label mapping changed for {status}")
    expected_outcomes = {
        status: {"label": label, "component": component}
        for status, (label, component) in expected_labels.items()
    }

    string_handles = {
        "team_current_attack": global_string(binary, metadata, segments,
            0x00B720A0, 0x00B720A4, 25, 0xE40, "atk"),
        "team_max_attack": global_string(binary, metadata, segments,
            0x00B722B8, 0x00B722BC, 27, 0xE48, "atkmax"),
        "dangerous_component": global_string(binary, metadata, segments,
            0x00B72568, 0x00B7256C, 8, 0x888, "text0/ftre0"),
        "ordinary_component": global_string(binary, metadata, segments,
            0x00B7259C, 0x00B725A0, 8, 0x890, "text0/ftre1"),
        "easy_component": global_string(binary, metadata, segments,
            0x00B7265C, 0x00B72660, 8, 0x898, "text0/ftre2"),
    }

    constant_page = adrp_target(binary, 0x00B72554, 8)
    target_scale_page = adrp_target(binary, 0x00B725E0, 8)
    if constant_page != target_scale_page:
        raise ValueError("showfightatk comparison constants no longer share the expected page")
    if constant_page != 0x001A9A000:
        raise ValueError(f"unexpected comparison constant page: {constant_page:#x}")
    danger_constant_address = constant_page + 0x6D0
    easy_constant_address = constant_page + 0x6D8
    danger_constant = struct.unpack_from("<d", binary, file_offset_for_va(segments, danger_constant_address, 8))[0]
    easy_constant = struct.unpack_from("<d", binary, file_offset_for_va(segments, easy_constant_address, 8))[0]
    if danger_constant != float(struct.unpack("<f", struct.pack("<f", 0.7))[0]):
        raise ValueError(f"unexpected dangerous-comparison constant: {danger_constant!r}")
    if easy_constant != float(struct.unpack("<f", struct.pack("<f", 0.3))[0]):
        raise ValueError(f"unexpected easy-comparison constant: {easy_constant!r}")

    target_100_f32 = struct.unpack("<f", struct.pack("<f", 100))[0]
    scaled_100 = struct.unpack("<f", struct.pack("<f",
        struct.unpack("<f", struct.pack("<f", target_100_f32 * struct.unpack("<f", struct.pack("<f", 1.2))[0]))[0]
        * struct.unpack("<f", struct.pack("<f", 0.25))[0]))[0]
    result = {
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "unityframework_sha256": hashes["unityframework"],
            "global_metadata_sha256": hashes["global_metadata"],
        },
        "method": {"name": "root.showfightatk", "address": hex(METHOD)},
        "source_hashes": {name: hashes[name] for name in EXPECTED_SOURCE_HASHES},
        "native_fields": {"team_current_attack": "person._atk", "team_max_attack": "person.atkmax"},
        "team_sum_fields": {"current_attack_offset": "0xEC", "maximum_attack_offset": "0x11C"},
        "attack_ledger": {
            "owner_field": "root.floats @ +0xC8",
            "value_type": "mydicfloat.re: Dictionary<String, Double>",
            "setter": {"method": "mydicfloat.set_Item(string, double)", "address": "0x00B3C234"},
            "writes": {
                "atk": {"address": "0x00B722D4", "value_register": "D9", "meaning": "sum of eligible person._atk fields"},
                "atkmax": {"address": "0x00B722EC", "value_register": "D8", "meaning": "sum of eligible person.atkmax fields"},
            },
            "consumer": {
                "method": "root.ccrect0 @ 0x00BD1224",
                "reads_key": "atk",
                "getter_address": "0x00B3C18C",
                "caller": "0x00BD1534",
                "evidence": "Hash-pinned ccrect0 body loads the same atk string-literal handle, then calls the hash-pinned mydicfloat.get_Item body before the settlement ratio.",
            },
            "native_sum_precision": "Each int32 person stat is converted to float64 and accumulated in D9/D8; the dictionary setter stores a double.",
        },
        "string_handles": string_handles,
        "labels": labels,
        "expected_outcomes": expected_outcomes,
        "native_constants": {
            "address_page": hex(constant_page),
            "team_danger_multiplier_double": danger_constant,
            "team_easy_multiplier_double": easy_constant,
            "target_multiplier_single": struct.unpack("<f", struct.pack("<f", 1.2))[0],
            "target_fraction_single": struct.unpack("<f", struct.pack("<f", 0.25))[0],
            "target_scale_example_attack_100": scaled_100,
        },
        "thresholds": {
            "target_scale": scaled_100,
            "danger_condition": "teamCurrentAttack * float64(0.7f) < float32(float32(int32(fightatk) * 1.2f) * 0.25f)",
            "easy_condition": "teamCurrentAttack * float64(0.3f) > the_same_float32_target_threshold",
            "ordinary_condition": "neither strict condition is true",
            "first_comparison_register": "D8 receives FCVT S8,S1 before the compare",
            "second_comparison_register": "D8 still contains the promoted target threshold; it is not the earlier atkmax sum",
            "strictness": {"danger": "strict less-than", "easy": "strict greater-than"},
        },
        "flow": {
            "conditional_branches": branches,
            "game_object_set_active_calls": set_active_calls,
            "set_active_values": set_active_values,
            "component_visibility_by_outcome": {
                "dangerous": {"dangerous": True, "ordinary": False, "easy": False},
                "ordinary": {"dangerous": False, "ordinary": True, "easy": False},
                "easy": {"dangerous": False, "ordinary": False, "easy": True},
            },
            "native_preview_labels": {
                "dangerous": "fighte0 / text0/ftre0",
                "ordinary": "fighte1 / text0/ftre1",
                "easy": "fighte2 / text0/ftre2",
            },
            "attack_ledger_handoff_confirmed": True,
            "full_settlement_recovered": False,
        },
        "verified_arm64_words": words,
        "limitations": [
            "The team-total handoff from showfightatk to the atk ledger key read by ccrect0 is confirmed. Other settlement branches are covered in native-combat-settlement-analysis.json; exact original runtime interaction and controlled output parity remain unverified.",
            "The expected-force preview totals include the verified native role/checklive filters but do not prove the battle coroutine's exact fighter collection or any independent party-size cap.",
            "The formula is statically mapped from build 1.368; controlled original-app input/output comparison remains unavailable.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "method": result["method"],
        "verified_arm64_words": len(words),
        "verified_set_active_calls": len(set_active_calls),
        "verified_set_active_values": len(set_active_values),
        "string_literals": len(string_handles),
        "branch_targets": branches,
        "labels": {key: value["label"] for key, value in labels.items()},
        "target_scale_example_attack_100": scaled_100,
        "output": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
