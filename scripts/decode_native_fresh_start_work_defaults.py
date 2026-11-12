#!/usr/bin/env python3
"""Decode fresh-start work-count and work-boss defaults from hash-pinned ARM64 bytes."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256, EXPECTED_UNITY_SHA256, METADATA, UNITY,
    add_target, adrp_target, branch_target, file_offset_for_va, macho_segments,
    sha256, sign_extend,
)
from decode_native_retarspeed_literals import parse_isil_method, read_literal, scan_literal_references  # noqa: E402

ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
INT32 = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Int32.txt"
STRING = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
MYDICINT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
MYDICFLOAT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicfloat.txt"
ROLE_EVIDENCE = PROJECT / "research/evidence/native-secret-realm-team-aggregate-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-fresh-start-work-defaults-analysis.json"

EXPECTED_DUMP_HASHES = {
    "root": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "int32": "127b9d75f2ffb3dcfdc59993988e58547866502c77156e652333cafe840c5b4f",
    "string": "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    "mydicint": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
    "mydicfloat": "f3a98d77741970620da5bcd547fdafd1a08b1925b5b04494dc9ae9f8203c03cd",
}
EXPECTED_WORDS = {
    0x00B3C1F0: 0x9E6703E0,  # mydicfloat.get_Item initializes a missing value to 0.0
    0x00B3C1F4: 0x34000140,  # branch to return when the key is absent
    0x00B3C21C: 0xA9437BFD,  # shared getter return path
    0x00B3C22C: 0xD65F03C0,  # getter return
    0x00B4F508: 0x97FFB676,  # root.varinit constructs a fresh mydicint
    0x00B4F510: 0xF80A8C14,  # integer-map field store at +0xA8
    0x00B4F5BC: 0x97FFB48E,  # root.varinit constructs a fresh mydicfloat
    0x00B4F5C4: 0xF80C8EB4,  # float-map field store at +0xC8
    0x00B5700C: 0x97FFDF91,  # root.startgame calls root.varinit
    0x00B57030: 0x92800002,  # writer value -1
    0x00B57038: 0x97FF963B,  # mydicint.set_Item
    0x00B5703C: 0x52800048,  # loop starts at 2
    0x00B57050: 0x94100943,  # Int32.ToString()
    0x00B57064: 0x940AA6B7,  # String.Concat(string,string,string)
    0x00B57074: 0x92800002,  # work{index}boss value -1
    0x00B5707C: 0x97FF962A,  # mydicint.set_Item
    0x00B57084: 0x11000508,  # increment loop index
    0x00B5708C: 0x71001D1F,  # compare incremented index with 7
    0x00B57090: 0x54FFFDAB,  # B.LT loop while index < 7
    0x00B570B8: 0xB981B102,  # dns.championtime load (dns static field +0x1B0)
    0x00B570BC: 0xD0009888,  # championtime StringLiteral ADRP
    0x00B570C0: 0x911EE108,  # championtime StringLiteral ADD
    0x00B570D0: 0x97FF9615,  # mydicint.set_Item championtime
    0x00B572E8: 0x97FF958F,  # mydicint.set_Item fighttar
    0x00B57FA0: 0xF9405A60,  # load root.sf at root+0xB0
    0x00B57FB4: 0x52800062,  # root.sf gongde base value 3
    0x00B57FBC: 0x97FF925A,  # mydicint.set_Item gongde
    0x00B57FEC: 0x97FF924E,  # mydicint.set_Item autoselect
    0x00B5800C: 0x97FF9246,  # mydicint.set_Item gamespeed
    0x00B5802C: 0x97FF923E,  # mydicint.set_Item savetime
}
EXPECTED_STARTGAME_SETTER_CALLS = [
    0x00B57038, 0x00B5707C, 0x00B570D0, 0x00B572E8,
    0x00B57FBC, 0x00B57FEC, 0x00B5800C, 0x00B5802C,
]
EXPECTED_OTHER_STARTGAME_SETTERS = {
    "championtime": (0x00B570BC, 0x00B570C0, 8, 0x00B570D0),
    "fighttar": (0x00B572D4, 0x00B572D8, 8, 0x00B572E8),
    "gongde": (0x00B57FA8, 0x00B57FAC, 8, 0x00B57FBC),
    "autoselect": (0x00B57FD8, 0x00B57FDC, 8, 0x00B57FEC),
    "gamespeed": (0x00B57FF8, 0x00B57FFC, 8, 0x00B5800C),
    "savetime": (0x00B58018, 0x00B5801C, 8, 0x00B5802C),
}
EXPECTED_CHAMPIONTIME = {
    "field_offset": "0x1b0",
    "load_instruction": 0x00B570B8,
    "literal_adrp_instruction": 0x00B570BC,
    "literal_add_instruction": 0x00B570C0,
    "set_item_instruction": 0x00B570D0,
}


def word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def method_block(source: str, signature: str) -> str:
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines) if line == f"Method: {signature}"), None)
    if start is None:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def decode_literal(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                   adrp_pc: int, add_pc: int, register: int) -> dict:
    address = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    return read_literal(binary, metadata, address, segments)


def main() -> None:
    binary, metadata = UNITY.read_bytes(), METADATA.read_bytes()
    root, int32, string, mydicint, mydicfloat = (
        path.read_text() for path in (ROOT, INT32, STRING, MYDICINT, MYDICFLOAT)
    )
    hashes = {
        "unity_framework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil": sha256(root.encode()),
        "int32_isil": sha256(int32.encode()),
        "string_isil": sha256(string.encode()),
        "mydicint_isil": sha256(mydicint.encode()),
        "mydicfloat_isil": sha256(mydicfloat.encode()),
    }
    expected = {
        "unity_framework": EXPECTED_UNITY_SHA256,
        "global_metadata": EXPECTED_METADATA_SHA256,
        **{f"{name}_isil": value for name, value in EXPECTED_DUMP_HASHES.items()},
    }
    for name, digest in expected.items():
        if hashes[name] != digest:
            raise ValueError(f"{name} SHA-256 changed: expected {digest}, got {hashes[name]}")

    segments = macho_segments(binary)
    words = {address: word(binary, segments, address) for address in EXPECTED_WORDS}
    for address, expected_word in EXPECTED_WORDS.items():
        if words[address] != expected_word:
            raise ValueError(f"ARM64 word changed at {address:#x}: {words[address]:#010x}")

    startgame = method_block(root, "System.Void startgame()")
    varinit = method_block(root, "System.Void varinit()")
    if "Call root.varinit" not in startgame or "Call mydicint..ctor" not in varinit:
        raise ValueError("startgame → varinit → new integer dictionary path changed")
    if "Move [X0+168], X20" not in varinit:
        raise ValueError("varinit no longer stores mydicint at root+0xA8")
    newgame = method_block(root, "System.Void newgame()")
    startgame9 = method_block(root, "System.Void startgame9()")
    if "Call root.startgame" not in newgame or "Call root.startgame" not in startgame9:
        raise ValueError("fresh newgame/startgame9 routes no longer converge on root.startgame")
    startgame_literals = scan_literal_references(
        binary, metadata, segments, parse_isil_method(root, "System.Void startgame()"),
    )
    target_setup_key_literals = [
        item["name"] for item in startgame_literals
        if item["name"] == "work21lv" or item["name"].startswith("work2tar")
    ]
    if target_setup_key_literals:
        raise ValueError(f"root.startgame gained direct W2 target/deputy/progress key literals: {target_setup_key_literals}")
    direct_work_count_keys = {"w2", "w3", "w4", "w5", "w6"}
    if any(item["name"] in direct_work_count_keys for item in startgame_literals):
        raise ValueError("root.startgame gained a direct w2-w6 counter key literal")
    newgame_literals = scan_literal_references(
        binary, metadata, segments, parse_isil_method(root, "System.Void newgame()"),
    )
    startgame9_literals = scan_literal_references(
        binary, metadata, segments, parse_isil_method(root, "System.Void startgame9()"),
    )
    if any(item["name"] in direct_work_count_keys for item in [*newgame_literals, *startgame9_literals]):
        raise ValueError("fresh newgame/startgame9 gained a direct w2-w6 counter key literal")
    get_item = parse_isil_method(mydicint, "System.Int64 get_Item(System.String i)")
    if get_item[0][0] != 0x00B2B388:
        raise ValueError("mydicint.get_Item method identity changed")
    get_item_by_pc = dict(get_item)
    for address, expected_instruction in {
        0x00B2B3E8: "BL 0xCC0DE4",
        0x00B2B3EC: "CBZ W0, 0xB2B428",
        0x00B2B428: "MOVZ X0, 0x0",
        0x00B2B43C: "RET",
    }.items():
        if get_item_by_pc.get(address) != expected_instruction:
            raise ValueError(f"mydicint missing-key fallback changed at {address:#x}")
    if "Method: System.String ToString()" not in method_block(int32, "System.String ToString()"):
        raise ValueError("Int32.ToString method identity changed")
    method_block(string, "System.String Concat(System.String str0, System.String str1, System.String str2)")
    method_block(mydicint, "System.Void set_Item(System.String i, System.Int64 value)")

    calls = {
        0x00B5700C: 0x00B4EE50,
        0x00B57038: 0x00B3C924,
        0x00B57050: 0x00F5955C,
        0x00B57064: 0x00E00B40,
        0x00B5707C: 0x00B3C924,
    }
    for address, target in calls.items():
        actual = branch_target(binary, segments, address)
        if actual != target:
            raise ValueError(f"Call target changed at {address:#x}: {actual:#x}")

    startgame_instructions = parse_isil_method(root, "System.Void startgame()")
    startgame_by_pc = dict(startgame_instructions)
    for address, instruction in {
        0x00B57FA0: "LDR X0, [X19 + 0xB0]",
        0x00B57FB4: "MOVZ W2, 0x3",
    }.items():
        if startgame_by_pc.get(address) != instruction:
            raise ValueError(f"root.startgame fresh gongde base changed at {address:#x}")
    if branch_target(binary, segments, 0x00B57FBC) != 0x00B3C924:
        raise ValueError("root.startgame fresh gongde setter target changed")
    expected_championtime_load = "LDRSW X2, [X8 + 0x1B0]"
    if startgame_by_pc.get(EXPECTED_CHAMPIONTIME["load_instruction"]) != expected_championtime_load:
        raise ValueError("root.startgame no longer loads dns.championtime from dns+0x1B0")
    championtime_static = json.loads((PROJECT / "research/evidence/native-static-data-candidates.json").read_text())[
        "recovered"]["dns.championtime"]
    if championtime_static["native_field_offset"] != EXPECTED_CHAMPIONTIME["field_offset"] or championtime_static["value"] != 360:
        raise ValueError("dns.championtime native field mapping or initialized value changed")
    direct_setters = []
    for address, instruction in startgame_instructions:
        if instruction.startswith("BL ") and branch_target(binary, segments, address) == 0x00B3C924:
            direct_setters.append(address)
    if direct_setters != EXPECTED_STARTGAME_SETTER_CALLS:
        raise ValueError(f"root.startgame direct integer setter inventory changed: {direct_setters}")

    varinit_instructions = parse_isil_method(root, "System.Void varinit()")
    varinit_by_pc = dict(varinit_instructions)
    expected_varinit_calls = {
        0x00B4F508: 0x00B3CEE0,  # fresh mydicint constructor
        0x00B4F5BC: 0x00B3C7F4,  # fresh mydicfloat constructor
    }
    for address, target in expected_varinit_calls.items():
        if branch_target(binary, segments, address) != target:
            raise ValueError(f"root.varinit dictionary constructor changed at {address:#x}")
    for address, instruction in {
        0x00B4F510: "STR X20, [X0 + 0xA8]!",
        0x00B4F5C4: "STR X20, [X21 + 0xC8]!",
    }.items():
        if varinit_by_pc.get(address) != instruction:
            raise ValueError(f"root.varinit fresh dictionary field store changed at {address:#x}")
    if any(
        instruction.startswith("BL ") and branch_target(binary, segments, address) in {0x00B3C924, 0x00B3C234}
        for address, instruction in varinit_instructions
    ):
        raise ValueError("root.varinit unexpectedly writes a key into a newly-created work dictionary")

    startgame_float_setters = [
        address for address, instruction in startgame_instructions
        if instruction.startswith("BL ") and branch_target(binary, segments, address) == 0x00B3C234
    ]
    if startgame_float_setters:
        raise ValueError(f"root.startgame gained direct float-ledger setters: {startgame_float_setters}")

    float_get_item = parse_isil_method(mydicfloat, "System.Double get_Item(System.String i)")
    float_get_item_by_pc = dict(float_get_item)
    if float_get_item[0][0] != 0x00B3C18C:
        raise ValueError("mydicfloat.get_Item method identity changed")
    for address, expected_instruction in {
        0x00B3C1F0: "FMOV D0, X31",
        0x00B3C1F4: "CBZ W0, 0xB3C21C",
        0x00B3C21C: "LDP X29, X30, [X31 + 0x30]",
        0x00B3C22C: "RET",
    }.items():
        if float_get_item_by_pc.get(address) != expected_instruction:
            raise ValueError(f"mydicfloat missing-key fallback changed at {address:#x}")

    other_setter_literals = {}
    for key, (adrp_pc, add_pc, register, call_pc) in EXPECTED_OTHER_STARTGAME_SETTERS.items():
        if branch_target(binary, segments, call_pc) != 0x00B3C924:
            raise ValueError(f"root.startgame setter target changed at {call_pc:#x}")
        other_setter_literals[key] = decode_literal(binary, metadata, segments, adrp_pc, add_pc, register)
        if other_setter_literals[key]["value"] != key:
            raise ValueError(f"root.startgame key literal changed at {call_pc:#x}")

    literals = [
        decode_literal(binary, metadata, segments, 0x00B56D0C, 0x00B56D10, 26),
        decode_literal(binary, metadata, segments, 0x00B56D14, 0x00B56D18, 23),
        decode_literal(binary, metadata, segments, 0x00B57024, 0x00B57028, 8),
    ]
    if [item["value"] for item in literals] != ["work", "boss", "writer"]:
        raise ValueError("Fresh-start key literals changed")

    branch = words[0x00B57090]
    loop_target = 0x00B57090 + (sign_extend((branch >> 5) & 0x7FFFF, 19) << 2)
    if (branch & 0xF) != 0xB or loop_target != 0x00B57044:
        raise ValueError("The signed B.LT work-key loop backedge changed")
    defaults = [{"key": f"work{index}boss", "value": -1} for index in range(2, 7)]
    work_count_defaults = {key: 0 for key in ("w2", "w3", "w4", "w5", "w6")}

    aggregate = json.loads(ROLE_EVIDENCE.read_text())["method"]
    if aggregate["base_role_key"] != "work2boss" or "otherwise 100" not in aggregate["formula"]:
        raise ValueError("Existing retarspeed evidence no longer maps unassigned work2boss to 100")

    evidence = {
        "status": "VERIFIED_STARTGAME_WORK_BOSS_COUNTS_AND_W2_TARGET_DEPUTY_PROGRESS_DEFAULTS",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "architecture": "ARM64"},
        "source_sha256": hashes,
        "startup": {
            "method": "root.startgame",
            "entry_address": "0x00B566D0",
            "varinit_call_instruction": "0x00B5700C",
            "varinit_call_target": "0x00B4EE50",
            "dictionary_field_offset": "0xA8",
        },
        "work_boss_defaults": {
            "key_pattern": "work{index}boss",
            "components": ["work", "Int32.ToString(index)", "boss"],
            "initial_index": 2,
            "exclusive_end": 7,
            "loop_increment_instruction": "0x00B57084",
            "compare_instruction": "0x00B5708C",
            "branch_instruction": "0x00B57090",
            "defaults": defaults,
            "value_instruction": "0x00B57074",
            "value": -1,
            "set_item_instruction": "0x00B5707C",
            "fresh_w2_interpretation": "work2boss=-1 means no base boss is assigned; the pinned root.retarspeed formula uses base 100 when work2boss is unassigned.",
            "retarspeed_evidence": "research/evidence/native-secret-realm-team-aggregate-analysis.json",
        },
        "fresh_w2_count_default": {
            "key": "w2",
            "fresh_routes": ["root.newgame", "root.startgame9"],
            "shared_startup": "root.startgame -> root.varinit creates a new mydicint at root+0xA8",
            "explicit_startgame_key_write": False,
            "direct_w_or_w2_key_literal_present": False,
            "missing_getter": {
                "method": "mydicint.get_Item(System.String)",
                "entry_address": "0x00B2B388",
                "lookup_call_instruction": "0x00B2B3E8",
                "missing_key_branch_instruction": "0x00B2B3EC",
                "zero_default_instruction": "0x00B2B428",
                "return_instruction": "0x00B2B43C",
                "missing_key_value": 0,
                "mydicint_isil_sha256": hashes["mydicint_isil"],
            },
            "effective_native_value": 0,
            "interpretation": "Both fresh entry routes reach root.startgame. The fresh integer dictionary has no explicit w2 key before the first read, and mydicint.get_Item returns zero when the key is absent.",
        },
        "fresh_w2_w6_count_defaults": {
            "fresh_routes": ["root.newgame", "root.startgame9"],
            "shared_startup": "root.startgame calls root.varinit, which creates a fresh mydicint before its direct integer-key writes.",
            "startgame_direct_integer_setter_instructions": [hex(address) for address in direct_setters],
            "startgame_direct_integer_setter_keys": [
                "writer", "work{2..6}boss", "championtime", "fighttar", "gongde", "autoselect", "gamespeed", "savetime",
            ],
            "other_literal_keys": other_setter_literals,
            "direct_w2_w6_key_writes": [],
            "direct_w2_w6_literals_in_fresh_routes": False,
            "missing_getter": {
                "method": "mydicint.get_Item(System.String)",
                "zero_default_instruction": "0x00B2B428",
                "missing_key_value": 0,
                "mydicint_isil_sha256": hashes["mydicint_isil"],
            },
            "effective_native_values_after_direct_startgame_writes": work_count_defaults,
            "scope": "The hash-pinned startup method creates a fresh integer dictionary and the complete direct setter inventory excludes w2-w6; mydicint.get_Item therefore gives each key its verified initial missing-key value of zero. Later game callbacks and count-to-disciple mapping are outside this default audit.",
        },
        "fresh_w2_target_deputy_progress_defaults": {
            "fresh_routes": ["root.newgame", "root.startgame9"],
            "shared_startup": "Both fresh routes reach root.startgame; root.startgame calls root.varinit before its direct integer initialization.",
            "fresh_dictionary_fields": {
                "ints": {
                    "field_offset": "0xA8",
                    "constructor_call_instruction": "0x00B4F508",
                    "constructor_target": "mydicint..ctor at 0x00B3CEE0",
                    "field_store_instruction": "0x00B4F510",
                    "empty_on_construction": True,
                },
                "floats": {
                    "field_offset": "0xC8",
                    "constructor_call_instruction": "0x00B4F5BC",
                    "constructor_target": "mydicfloat..ctor at 0x00B3C7F4",
                    "field_store_instruction": "0x00B4F5C4",
                    "empty_on_construction": True,
                },
            },
            "direct_startgame_setup": {
                "complete_integer_setter_instructions": [hex(address) for address in direct_setters],
                "integer_keys": [
                    "writer", "work{2..6}boss", "championtime", "fighttar", "gongde", "autoselect", "gamespeed", "savetime",
                ],
                "direct_target_setup_key_literals": target_setup_key_literals,
                "direct_w2_float_setter_instructions": [hex(address) for address in startgame_float_setters],
                "meaning": "No direct root.startgame write initializes W2 target slots, target selections, deputy-slot counts, per-slot speed or progress keys.",
            },
            "missing_key_read_defaults": {
                "integer_getter": "mydicint.get_Item(System.String)",
                "integer_value": 0,
                "float_getter": "mydicfloat.get_Item(System.String)",
                "float_zero_instruction": "0x00B3C1F0",
                "float_missing_branch_instruction": "0x00B3C1F4",
                "float_value": 0,
                "effective_defaults": {
                    "work21lv": 0,
                    "work2tar{slot}": 0,
                    "work2tar{slot}lv": 0,
                    "work2tar{slot}speed": 0,
                    "work2tar{slot}time{target}": 0,
                },
            },
            "runtime_interpretation": "At the direct dictionary-initialization boundary, work21lv=0 means no W2 target-roster rows are active; therefore no deputy slots or target-progress rows are iterated. If a target selection, deputy count, speed, or progress key is queried while absent, its typed dictionary getter returns zero.",
            "prototype_mapping": "Imported native maps use the verified missing-key zero semantics for work21lv, selected target, deputy count, speed, and progress. The ordinary new-game prototype retains its separate estimated fixture state rather than claiming complete native fresh-game parity.",
            "limitations": [
                "This pins root.varinit construction and root.startgame direct dictionary writes; indirect callbacks or UI constructors that mutate these maps are outside this direct-write inventory.",
                "No controlled original-app fresh-game interaction was performed.",
            ],
        },
        "championtime_default": {
            "source_field": "dns.championtime",
            "source_field_offset": EXPECTED_CHAMPIONTIME["field_offset"],
            "value": championtime_static["value"],
            "value_source_evidence": "research/evidence/native-static-data-candidates.json",
            "load_instruction": hex(EXPECTED_CHAMPIONTIME["load_instruction"]),
            "dictionary_key": other_setter_literals["championtime"]["value"],
            "literal_adrp_instruction": hex(EXPECTED_CHAMPIONTIME["literal_adrp_instruction"]),
            "literal_add_instruction": hex(EXPECTED_CHAMPIONTIME["literal_add_instruction"]),
            "set_item_instruction": hex(EXPECTED_CHAMPIONTIME["set_item_instruction"]),
            "semantics": "root.startgame copies the initialized dns.championtime scalar into the fresh root.ints dictionary under the championtime key.",
        },
        "fresh_gongde_base_default": {
            "map": "root.sf",
            "map_field_offset": "0xB0",
            "key": other_setter_literals["gongde"]["value"],
            "value": 3,
            "value_instruction": "0x00B57FB4",
            "map_load_instruction": "0x00B57FA0",
            "set_item_instruction": "0x00B57FBC",
            "set_item_target": "0x00B3C924",
            "fresh_routes": ["root.newgame", "root.startgame9"],
            "limitations": ["root.cgongde also adds dns.lg_gd[person._linggen]; the founder's fresh _linggen index remains unresolved."],
        },
        "other_direct_default": {"key": "writer", "value": -1, "set_item_instruction": "0x00B57038"},
        "resolved_literals": literals,
        "raw_arm64_instruction_words": [{"address": hex(address), "word": hex(value)} for address, value in sorted(words.items())],
        "limitations": [
            "The visible W2 person picker to native boss/p role mapping remains unresolved.",
            "This does not establish indirect startup callback/UI mutations, the fresh W2 person-rate fallback, or full economy defaults.",
            "The zero w2-w6 counters do not establish their per-person roster mapping or estimated production parity.",
            "No controlled original-app input/output comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print("Verified fresh-start boss defaults:", ", ".join(f"{item['key']}={item['value']}" for item in defaults))


if __name__ == "__main__":
    main()
