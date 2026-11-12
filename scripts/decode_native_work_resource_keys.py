#!/usr/bin/env python3
"""Decode IL2CPP string-literal handles used by the native work methods."""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sha256,
)


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-work-resource-keys.json"
PINNED_DISASSEMBLY = PROJECT / "research/evidence/native-work-resource-flows-pinned-disassembly.txt"
WORKSHOP_DISASSEMBLY = PROJECT / "research/evidence/native-work-system-ghidra-disassembly.txt"
W2_DISASSEMBLY = PROJECT / "research/evidence/native-secret-realm-workflow-disassembly.txt"
FIELD_LAYOUT_EVIDENCE = PROJECT / "research/evidence/native-work-field-layout.txt"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
MYDICFLOAT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicfloat.txt"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
STATIC_GAME_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
EXPECTED_LOCALIZATION_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
EXPECTED_STATIC_GAME_DATA_SHA256 = "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246"
EXPECTED_DISASSEMBLY_SHA256 = "64e257b6137ccac96b7d07076344cb9c0b3b58cc4add00b21e7f9d7566e1a1ea"
EXPECTED_WORKSHOP_DISASSEMBLY_SHA256 = "de7f47c88756f99d47437ff3099ed327f6eb9f577aa6e004d2c1f3bc1beda441"
EXPECTED_W2_DISASSEMBLY_SHA256 = "07f63943e2a7d99382cebcc5d5ca5dabb51c899e58e696ee4bc7a6407558b836"
EXPECTED_FIELD_LAYOUT_EVIDENCE_SHA256 = "fcff908c006df0d1db27244d277715e08d26ed26c61597d2cd023d90eb10f695"
EXPECTED_ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_MYDICFLOAT_DUMP_SHA256 = "f3a98d77741970620da5bcd547fdafd1a08b1925b5b04494dc9ae9f8203c03cd"
GLOBALS = {
    "work_count_prefix": 0x01E71818,
    "waimen": 0x01E71870,
    "work_prefix": 0x01E71980,
    "work_level_suffix": 0x01E6DE38,
    "xianzhiwaimen": 0x01E71CD8,
    "w2": 0x01E71830,
    "w3": 0x01E71840,
    "w4": 0x01E71848,
    "w5": 0x01E71850,
    "w6": 0x01E71860,
    "grass_prefix": 0x01E6C510,
    "grass0": 0x01E6C518,
    "grass0speed": 0x01E6C520,
    "rock_prefix": 0x01E6F600,
    "rock0": 0x01E6F608,
    "rock0speed": 0x01E6F610,
    "dan0": 0x01E6A360,
    "money": 0x01E6E320,
    "moneyspeed": 0x01E6E328,
    "people": 0x01E6EF08,
    "peoplespeed": 0x01E6EF18,
    "work_build_suffix": 0x01E695C8,
    "work_target_component": 0x01E706C8,
    "work_speed_suffix": 0x01E6FFA0,
    "work_time_suffix": 0x01E70D58,
    "alchemy_output_prefix": 0x01E6A358,
}
EXPECTED_LITERALS = {
    "work_count_prefix": "w",
    "waimen": "waimen",
    "work_prefix": "work",
    "work_level_suffix": "lv",
    "xianzhiwaimen": "xianzhiwaimen",
    "w2": "w2",
    "w3": "w3",
    "w4": "w4",
    "w5": "w5",
    "w6": "w6",
    "grass_prefix": "grass",
    "grass0": "grass0",
    "grass0speed": "grass0speed",
    "rock_prefix": "rock",
    "rock0": "rock0",
    "rock0speed": "rock0speed",
    "dan0": "dan0",
    "money": "money",
    "moneyspeed": "moneyspeed",
    "people": "people",
    "peoplespeed": "peoplespeed",
    "work_build_suffix": "build",
    "work_target_component": "tar",
    "work_speed_suffix": "speed",
    "work_time_suffix": "time",
    "alchemy_output_prefix": "dan",
    "inventory_indicator_negative": "  ▼▼",
    "inventory_indicator_positive": "  ▲▲",
    "inventory_indicator_zero": "",
}
FLOW_INSTRUCTION_WORDS = {
    "root.ctoday": {
        "cw2speed_call": (0x00BCDCB8, 0x9400139E),
        "cw3speed_call": (0x00BCDCC0, 0x94001545),
        "cw4speed_call": (0x00BCDCC8, 0x94001623),
        "cw5speed_call": (0x00BCDCD0, 0x94001701),
        "cw6speed_call": (0x00BCDCD8, 0x94001849),
    },
    "cw3speed": {
        "w3_adrp": (0x00BD3290, 0xD00094F6),
        "w3_add": (0x00BD3294, 0x912102D6),
        "work3_grass_load": (0x00BD32F8, 0xBD42AD01),
        "grass0speed_adrp": (0x00BD32E4, 0xB00094D7),
        "grass0speed_add": (0x00BD32E8, 0x911482F7),
        "grass0speed_ledger_add": (0x00BD3324, 0x97FDA3C4),
        "grass0_adrp": (0x00BD3330, 0xB00094D5),
        "grass0_add": (0x00BD3334, 0x911462B5),
        "grass0_ledger_add": (0x00BD3360, 0x97FDA3B5),
        "cwtime_type_3": (0x00BD3524, 0x52800061),
        "cwtime_call": (0x00BD3528, 0x94001E3C),
    },
    "cw4speed": {
        "w4_adrp": (0x00BD3610, 0xD00094F6),
        "w4_add": (0x00BD3614, 0x912122D6),
        "work4_rock_load": (0x00BD3678, 0xBD42B101),
        "rock0speed_adrp": (0x00BD3664, 0x900094F7),
        "rock0speed_add": (0x00BD3668, 0x911842F7),
        "rock0speed_ledger_add": (0x00BD36A4, 0x97FDA2E4),
        "rock0_adrp": (0x00BD36B0, 0x900094F5),
        "rock0_add": (0x00BD36B4, 0x911822B5),
        "rock0_ledger_add": (0x00BD36E0, 0x97FDA2D5),
        "cwtime_type_4": (0x00BD38A4, 0x52800081),
        "cwtime_call": (0x00BD38A8, 0x94001D5C),
    },
    "cw2speed": {
        "w2_count_lookup": (0x00BD2C30, 0x97FD61D6),
        "money_minimum_count_check": (0x00BD2C34, 0xF100041F),
        "money_skip_below_one": (0x00BD2C38, 0x5400288B),
        "work2_money_load": (0x00BD2C80, 0xBD42A501),
        "work2_money_multiply": (0x00BD2C84, 0x1E200828),
        "money_speed_add": (0x00BD2CAC, 0x97FDA562),
        "money_balance_add": (0x00BD2D3C, 0x97FDA53E),
        "people_count_lookup": (0x00BD2F3C, 0x97FD6113),
        "work2_people_load": (0x00BD2F5C, 0xBD42A901),
        "work2_people_multiply": (0x00BD2F60, 0x1E200828),
        "people_speed_add": (0x00BD2F88, 0x97FDA4AB),
        "people_balance_add": (0x00BD2FBC, 0x97FDA49E),
        "cwtime_type_2_call": (0x00BD31A4, 0x94001F1D),
    },
}
EXPECTED_CALL_TARGETS = {
    "root.ctoday": {
        "cw2speed_call": 0x00BD2B30,
        "cw3speed_call": 0x00BD31D4,
        "cw4speed_call": 0x00BD3554,
        "cw5speed_call": 0x00BD38D4,
        "cw6speed_call": 0x00BD3DFC,
    },
    "cw3speed": {
        "grass0speed_ledger_add": 0x00B3C234,
        "grass0_ledger_add": 0x00B3C234,
        "cwtime_call": 0x00BDAE18,
    },
    "cw4speed": {
        "rock0speed_ledger_add": 0x00B3C234,
        "rock0_ledger_add": 0x00B3C234,
        "cwtime_call": 0x00BDAE18,
    },
    "cw2speed": {
        "w2_count_lookup": 0x00B2B388,
        "money_speed_add": 0x00B3C234,
        "money_balance_add": 0x00B3C234,
        "people_count_lookup": 0x00B2B388,
        "people_speed_add": 0x00B3C234,
        "people_balance_add": 0x00B3C234,
        "cwtime_type_2_call": 0x00BDAE18,
    },
}
GLOBAL_REF_CHECKS = {
    "cw3speed": {
        "w3": ("w3_adrp", "w3_add", 22, GLOBALS["w3"]),
        "grass0speed": ("grass0speed_adrp", "grass0speed_add", 23, GLOBALS["grass0speed"]),
        "grass0": ("grass0_adrp", "grass0_add", 21, GLOBALS["grass0"]),
    },
    "cw4speed": {
        "w4": ("w4_adrp", "w4_add", 22, GLOBALS["w4"]),
        "rock0speed": ("rock0speed_adrp", "rock0speed_add", 23, GLOBALS["rock0speed"]),
        "rock0": ("rock0_adrp", "rock0_add", 21, GLOBALS["rock0"]),
    },
}
EXPECTED_FIELD_LAYOUTS = {
    "work2_money": "0x2A4",
    "work2_people": "0x2A8",
    "work3_grass": "0x2AC",
    "work4_rock": "0x2B0",
    "work5_drug": "0x2B4",
    "work5_grass": "0x2B8",
    "work6_money": "0x2BC",
    "work6_rock": "0x2C0",
}


def parse_root_methods(root_dump: str) -> dict[str, list[tuple[int, str, str]]]:
    methods: dict[str, list[tuple[int, str, str]]] = {}
    current: str | None = None
    for line in root_dump.splitlines():
        if line.startswith("Method: "):
            current = line.removeprefix("Method: ")
            methods.setdefault(current, [])
            continue
        match = re.match(r"\s*0x([0-9A-Fa-f]+)\s+([A-Z.]+)\s+(.*)", line)
        if current is not None and match:
            methods[current].append((int(match.group(1), 16), match.group(2), match.group(3)))
    return methods


def method_text(dump: str, signature: str) -> str:
    marker = f"Method: {signature}\n"
    start = dump.find(marker)
    if start < 0:
        raise ValueError(f"expected hash-pinned managed method {signature}")
    end = dump.find("\nMethod: ", start + len(marker))
    return dump[start:end if end >= 0 else None]


def indexed_inventory_display(root_dump: str, float_dump_bytes: bytes) -> dict:
    """Bind the native eight-row grass/rock displays to their keyed float getters."""
    if sha256(float_dump_bytes) != EXPECTED_MYDICFLOAT_DUMP_SHA256:
        raise ValueError("Cpp2IL mydicfloat dump digest does not match the reviewed target")

    # showlrect0 owns the two eight-row groups. refreshdisplay is a separate
    # refresh path and does not contain these calls in the reviewed dump.
    inventory_owner = method_text(root_dump, "System.Void showlrect0()")
    isil = inventory_owner.split("ISIL:\n", 1)[1] if "ISIL:\n" in inventory_owner else ""
    pending_index = None
    display_calls = []
    for line in isil.splitlines():
        match = re.search(r"\bMove W1, (\d+)\s*$", line)
        if match:
            pending_index = int(match.group(1))
            continue
        call = re.search(r"\bCall (?:0xB6683C|root\.showgrass)(?:,|\b)|\bCall (?:0xB66B30|root\.showrock)(?:,|\b)", line)
        if call:
            if pending_index is None:
                raise ValueError(f"{call.group(0)} call is missing a visible row index")
            method = "showgrass" if "showgrass" in call.group(0) or "0xB6683C" in call.group(0) else "showrock"
            display_calls.append((method, pending_index))
            pending_index = None
        elif "Call " in line:
            pending_index = None

    expected_calls = [("showgrass", index) for index in range(8)] + [("showrock", index) for index in range(8)]
    if display_calls != expected_calls:
        raise ValueError(f"root.showlrect0 indexed inventory calls changed: {display_calls!r}")

    grass_display = method_text(root_dump, "System.Void showgrass(System.Int32 i)")
    rock_display = method_text(root_dump, "System.Void showrock(System.Int32 i)")
    grass_getter = method_text(root_dump, "System.String grassspeeds(System.Int32 t)")
    rock_getter = method_text(root_dump, "System.String rockspeeds(System.Int32 t)")
    for label, display_body, display_address, getter_body, getter_address in (
        ("grass", grass_display, "0xB6683C", grass_getter, "0xB66E24"),
        ("rock", rock_display, "0xB66B30", rock_getter, "0xB66F84"),
    ):
        if f"BL {getter_address}" not in display_body or f"0x{int(getter_address, 16):08X} SUB" not in getter_body:
            raise ValueError(f"root.show{label} no longer forwards its selected row to the pinned indexed getter")
        if "STR W1, [X31 + 0x4]" not in display_body:
            raise ValueError(f"root.show{label} no longer captures its indexed row argument")
        if "Call mydicfloat.get_Item" not in getter_body or "Call String.Concat" not in getter_body:
            raise ValueError(f"root.{label}speeds no longer builds and reads an indexed float key")

    float_getter = method_text(float_dump_bytes.decode("utf-8"), "System.Double get_Item(System.String i)")
    if ("FMOV D0, X31" not in float_getter
            or "CBZ W0, 0xB3C21C" not in float_getter
            or "LDR D0, [X31 + 0x8]" not in float_getter):
        raise ValueError("mydicfloat.get_Item missing-key zero default changed")

    return {
        "display_owner": "root.showlrect0()",
        "visible_rows_per_group": 8,
        "ordered_calls": [{"method": method, "row_index": index} for method, index in display_calls],
        "value_routes": {
            "grass": {"display_method": "root.showgrass(i)", "indexed_getter": "root.grassspeeds(i)", "key_family": "grass{index}"},
            "rock": {"display_method": "root.showrock(i)", "indexed_getter": "root.rockspeeds(i)", "key_family": "rock{index}"},
        },
        "missing_key_default": 0,
        "missing_key_evidence": {
            "source": str(MYDICFLOAT_DUMP.relative_to(PROJECT)),
            "sha256": EXPECTED_MYDICFLOAT_DUMP_SHA256,
            "method": "mydicfloat.get_Item(System.String)",
            "zero_initialization": "FMOV D0, X31",
            "not_found_branch": "CBZ W0, 0xB3C21C returns the initialized zero",
        },
        "label_index_alignment": {
            "grass_row_i": "NATIVE_RESOURCE_LABELS[2 + i] via root.rereward's g{i} selector and localized g0-g7 labels",
            "rock_row_i": "NATIVE_RESOURCE_LABELS[10 + i] via root.rereward's r{i} selector and localized r0-r7 labels",
            "confidence": "derived from the same 0..7 row index and the independently pinned root.rereward label selector; static display calls do not directly invoke rereward",
        },
        "limit": "The static tree establishes the 16 indexed float rows and label index correspondence. New-game defaults, saved balance values, display precision/layout parity, and controlled runtime comparison remain separate.",
    }


def indexed_inventory_value_display(binary: bytes, metadata: bytes,
                                     segments: list[tuple[int, int, int, str]], root_dump: str) -> dict:
    """Recover the native sign indicators returned for indexed grass/rock values."""
    method_checks = {
        "grassspeeds": (
            "System.String grassspeeds(System.Int32 t)",
            (
                "0x00B66ED8 FCMP D0, 0x0", "0x00B66EDC B.PL 0xB66F00",
                "0x00B66F38 FCMP D0, 0x0", "0x00B66F3C B.LE 0xB66F60",
            ),
        ),
        "rockspeeds": (
            "System.String rockspeeds(System.Int32 t)",
            (
                "0x00B67038 FCMP D0, 0x0", "0x00B6703C B.PL 0xB67060",
                "0x00B67098 FCMP D0, 0x0", "0x00B6709C B.LE 0xB670C0",
            ),
        ),
    }
    for name, (signature, checks) in method_checks.items():
        body = method_text(root_dump, signature)
        if any(check not in body for check in checks):
            raise ValueError(f"root.{name} native sign-branch structure changed")

    raw_branch_words = {
        "grass_negative_compare": (0x00B66ED8, 0x1E602008),
        "grass_nonnegative_branch": (0x00B66EDC, 0x54000125),
        "grass_zero_compare": (0x00B66F38, 0x1E602008),
        "grass_nonpositive_branch": (0x00B66F3C, 0x5400012D),
        "rock_negative_compare": (0x00B67038, 0x1E602008),
        "rock_nonnegative_branch": (0x00B6703C, 0x54000125),
        "rock_zero_compare": (0x00B67098, 0x1E602008),
        "rock_nonpositive_branch": (0x00B6709C, 0x5400012D),
    }
    raw_branch_evidence = {}
    for name, (va, expected_word) in raw_branch_words.items():
        actual_word = struct.unpack_from("<I", binary, file_offset_for_va(segments, va, 4))[0]
        if actual_word != expected_word:
            raise ValueError(f"{name} instruction changed: expected {expected_word:#010x}, got {actual_word:#010x}")
        raw_branch_evidence[name] = {"va": hex(va), "raw_instruction": hex(actual_word)}

    raw_refs = {
        "grass_negative": (0x00B66EE0, 0x00B66EE4, 8, 0x01E585F8),
        "grass_positive": (0x00B66F40, 0x00B66F44, 8, 0x01E585F0),
        "grass_zero": (0x00B66F60, 0x00B66F64, 8, 0x01E582B0),
        "rock_negative": (0x00B67040, 0x00B67044, 8, 0x01E585F8),
        "rock_positive": (0x00B670A0, 0x00B670A4, 8, 0x01E585F0),
        "rock_zero": (0x00B670C0, 0x00B670C4, 8, 0x01E582B0),
    }
    literal_addresses = {}
    reference_evidence = {}
    for name, (adrp_va, add_va, register, expected_global) in raw_refs.items():
        page = adrp_target(binary, adrp_va, register)
        actual_global = add_target(binary, add_va, register, page)
        if actual_global != expected_global:
            raise ValueError(f"{name} string global changed: {actual_global:#x}")
        literal_addresses[name] = actual_global
        reference_evidence[name] = {
            "adrp_va": hex(adrp_va),
            "add_va": hex(add_va),
            "resolved_global_va": hex(actual_global),
        }

    decoded = {
        "negative": decode_literal(binary, metadata, segments, "inventory_indicator_negative",
                                    literal_addresses["grass_negative"]),
        "positive": decode_literal(binary, metadata, segments, "inventory_indicator_positive",
                                    literal_addresses["grass_positive"]),
        "zero": decode_literal(binary, metadata, segments, "inventory_indicator_zero",
                                literal_addresses["grass_zero"]),
    }
    for state, grass_name, rock_name in (
        ("negative", "grass_negative", "rock_negative"),
        ("positive", "grass_positive", "rock_positive"),
        ("zero", "grass_zero", "rock_zero"),
    ):
        if literal_addresses[grass_name] != literal_addresses[rock_name]:
            raise ValueError(f"grass and rock {state} indicators no longer share the pinned literal")

    row_methods = {
        "grass": method_text(root_dump, "System.Void showgrass(System.Int32 i)"),
        "rock": method_text(root_dump, "System.Void showrock(System.Int32 i)"),
    }
    for kind, body, getter_address in (
        ("grass", row_methods["grass"], "0xB66E24"),
        ("rock", row_methods["rock"], "0xB66F84"),
    ):
        call_site = body.find(f"BL {getter_address}")
        if call_site < 0 or "MOV X1, X0" not in body[call_site:call_site + 300] or "BLR X9" not in body[call_site:call_site + 300]:
            raise ValueError(f"root.show{kind} no longer forwards the indexed getter result to its row component")

    return {
        "native_getter_rules": {
            "negative": "value < 0",
            "positive": "value > 0",
            "zero": "value == 0",
        },
        "rendered_indicators": {state: item["literal"] for state, item in decoded.items()},
        "getter_return_routes": {
            "grass": "root.showgrass(i) forwards root.grassspeeds(i)'s returned string to its row component",
            "rock": "root.showrock(i) forwards root.rockspeeds(i)'s returned string to its row component",
        },
        "pinned_cpp2il_branch_disassembly": {
            "grassspeeds": list(method_checks["grassspeeds"][1]),
            "rockspeeds": list(method_checks["rockspeeds"][1]),
        },
        "raw_instruction_checks": raw_branch_evidence,
        "literal_references": reference_evidence,
        "decoded_literals": decoded,
        "missing_key_result": "mydicfloat.get_Item returns 0 for a missing key; the native zero-value indicator is an empty string",
        "source": {
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "metadata_sha256": EXPECTED_METADATA_SHA256,
            "cpp2il_root_dump_sha256": EXPECTED_ROOT_DUMP_SHA256,
        },
        "limit": "This pins the strings returned and forwarded by the native indexed-row getters. It does not establish whether another screen exposes the underlying numeric balance or prove full original-runtime visual parity.",
    }


def verify_native_xun_work_update(root_dump: str) -> dict:
    methods = parse_root_methods(root_dump)
    mainloop = "System.Void mainloop0()"
    ctoday = "System.Void ctoday()"

    def call_target(method: str, address: int) -> int:
        matches = [operand for pc, opcode, operand in methods.get(method, []) if pc == address and opcode == "BL"]
        if len(matches) != 1:
            raise ValueError(f"expected one {method} BL at {address:#x}")
        target = re.search(r"0x([0-9A-Fa-f]+)\s*$", matches[0])
        if target is None:
            raise ValueError(f"unrecognized BL target at {address:#x}: {matches[0]}")
        return int(target.group(1), 16)

    expected_calls = {
        (mainloop, 0x00BCD284): 0x00BCD9CC,
        (mainloop, 0x00BCD444): 0x00BD0954,
        (ctoday, 0x00BCDCB8): 0x00BD2B30,
        (ctoday, 0x00BCDCC0): 0x00BD31D4,
        (ctoday, 0x00BCDCC8): 0x00BD3554,
        (ctoday, 0x00BCDCD0): 0x00BD38D4,
        (ctoday, 0x00BCDCD8): 0x00BD3DFC,
    }
    for (method, address), target in expected_calls.items():
        if call_target(method, address) != target:
            raise ValueError(f"unexpected work-update call target at {address:#x}")

    ctoday_callers = [
        {"method": name, "address": hex(pc)}
        for name, instructions in methods.items()
        for pc, opcode, operand in instructions
        if opcode == "BL" and re.search(r"0x([0-9A-Fa-f]+)\s*$", operand)
        and int(re.search(r"0x([0-9A-Fa-f]+)\s*$", operand).group(1), 16) == 0x00BCD9CC
    ]
    if ctoday_callers != [{"method": mainloop, "address": "0xbcd284"}]:
        raise ValueError(f"unexpected direct root.ctoday callers: {ctoday_callers}")
    return {
        "source": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
        "source_sha256": EXPECTED_ROOT_DUMP_SHA256,
        "calls": [
            {"method": mainloop, "address": "0x00BCD284", "target": ctoday},
            {"method": ctoday, "address": "0x00BCDCB8", "target": "cw2speed"},
            {"method": ctoday, "address": "0x00BCDCC0", "target": "cw3speed"},
            {"method": ctoday, "address": "0x00BCDCC8", "target": "cw4speed"},
            {"method": ctoday, "address": "0x00BCDCD0", "target": "cw5speed"},
            {"method": ctoday, "address": "0x00BCDCD8", "target": "cw6speed"},
            {"method": mainloop, "address": "0x00BCD444", "target": "root.addday"},
        ],
        "direct_ctoday_call_sites": ctoday_callers,
        "interpretation": "Each mainloop0 xun step calls ctoday once before addday; ctoday calls cw2speed, cw3speed, cw4speed, cw5speed, and cw6speed once in that order. root.addday increments time by one per call, as separately verified in native-calendar-analysis.json.",
    }


def decode_literal(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]], name: str, va: int) -> dict:
    # These globals begin as metadata-usage handles. Kind 5 is a string literal;
    # the literal index is encoded in the remaining value with its low tag bit.
    file_offset = file_offset_for_va(segments, va, 8)
    encoded_usage = struct.unpack_from("<Q", binary, file_offset)[0]
    usage_kind = (encoded_usage & 0xE0000000) >> 29
    usage_value = encoded_usage & 0x1FFFFFFF
    if usage_kind != 5:
        raise ValueError(f"{name}: expected string-literal usage kind 5, got {usage_kind}")
    literal_index = usage_value >> 1
    strings_offset, strings_size = struct.unpack_from("<II", metadata, 8)
    data_offset, data_size = struct.unpack_from("<II", metadata, 16)
    entry_offset = strings_offset + literal_index * 8
    if entry_offset + 8 > strings_offset + strings_size:
        raise ValueError(f"{name}: string literal index {literal_index} is outside the table")
    byte_length, data_index = struct.unpack_from("<II", metadata, entry_offset)
    if data_index + byte_length > data_size:
        raise ValueError(f"{name}: string literal extends beyond the data table")
    value = metadata[data_offset + data_index:data_offset + data_index + byte_length].decode("utf-8")
    if value != EXPECTED_LITERALS[name]:
        raise ValueError(f"{name}: expected {EXPECTED_LITERALS[name]!r}, got {value!r}")
    return {
        "global_va": hex(va),
        "file_offset": hex(file_offset),
        "encoded_usage": hex(encoded_usage),
        "usage_kind": usage_kind,
        "metadata_string_literal_index": literal_index,
        "byte_length": byte_length,
        "literal": value,
    }


def analyze_cwtime_progress(disassembly: str, static_game_data: dict) -> dict:
    heading = "===== root.cwtime @ 0x00BDAE18"
    start = disassembly.find(heading)
    if start < 0:
        raise ValueError("pinned workshop pseudocode is missing root.cwtime")
    end = disassembly.find("===== ", start + len(heading))
    body = disassembly[start:] if end < 0 else disassembly[start:end]
    required_fragments = {
        "rate_key_work_prefix": "*(undefined8 *)(lVar10 + 0x20) = _DAT_01e71980;",
        "rate_key_target_component": "*(undefined8 *)(lVar10 + 0x30) = _DAT_01e706c8;",
        "rate_key_speed_suffix": "*(undefined8 *)(lVar10 + 0x40) = _DAT_01e6ffa0;",
        "time_key_time_suffix": "*(undefined8 *)(lVar10 + 0x40) = _DAT_01e70d58;",
        "time_key_selected_target": "*(undefined8 *)(lVar10 + 0x48) = uVar4;",
        "progress_increment": "func_0x00b3c234(dVar16 + (double)fVar18,lVar11,uVar4,0);",
        "threshold_compare": "if (dVar16 < (double)*(float *)(lVar10 + (long)(int)local_88._4_4_ * 4 + 0x20))",
        "progress_reset": "func_0x00b3c234(0,lVar11,uVar3,0);",
        "alchemy_output_increment": "func_0x00b3c234(dVar16 + 1.0,lVar10,uVar3,0);",
    }


    for label, fragment in required_fragments.items():
        if fragment not in body:
            raise ValueError(f"pinned root.cwtime pseudocode no longer supports {label}")

    worktime = static_game_data["nested_tables"]["worktime"]
    target_rows = {}
    expected = {
        5: [3.0, 10.0, 30.0, 60.0, 300.0, 600.0, 900.0, 1200.0, 2400.0, 3600.0, 7200.0],
        6: [60.0, 300.0, 1200.0, 2400.0, 4500.0, 9000.0, 18000.0, 36000.0],
    }
    for work_type, values in expected.items():
        row = worktime["rows"][work_type]
        if row.get("values") != values:
            raise ValueError(f"recovered worktime[{work_type}] differs from the expected native row")
        target_rows[str(work_type)] = {
            "values": values,
            "native_array_length": row["native_array_length"],
            "field_rva": row["field_rva"],
        }

    return {
        "method": "root.cwtime(System.Int32 type)",
        "entry_address": "0x00BDAE18",
        "native_work_rate_key_pattern": "work{type}tar{slot}speed",
        "native_work_progress_key_pattern": "work{type}tar{slot}time{selectedTarget}",
        "rate_and_progress_map": "root.mydicfloat (the root float/double save map)",
        "per_xun_rule": "cwtime reads the slot's speed value and adds it to the slot/selected-target time value; it compares accumulated time with worktime[type][selectedTarget].",
        "completion_rule": "At or above the threshold, cwtime writes 0 to that progress key (no excess carry-over is visible in this branch); type 5 increments dan{selectedTarget} by 1, while type 6 enters the native equipment-creation branch.",
        "native_worktime_thresholds": target_rows,
        "evidence_fragments": {label: fragment for label, fragment in required_fragments.items()},
        "sources": {
            "pseudocode": "research/evidence/native-work-system-ghidra-disassembly.txt",
            "static_table": "research/evidence/recovered-static-game-data.json",
        },
        "scope_limit": "The numeric worktime rows and cwtime key/update shape are recovered. Mapping selectedTarget to visible pill/equipment choices, the code that computes each speed value, exact recipe/output side effects, and controlled original-app parity remain incomplete.",
    }


def analyze_secret_realm_reward_ledger(
    root_dump: str,
    ghidra_disassembly: str,
    decoded_literals: dict,
    static_game_data: dict,
) -> dict:
    """Pin cwtime(type 2)'s reward-ID-to-mydicfloat key routing."""
    signature = "System.Void cwtime(System.Int32 type)"
    instructions = parse_root_methods(root_dump).get(signature, [])
    if not instructions:
        raise ValueError("hash-pinned Cpp2IL dump is missing root.cwtime")
    by_address = {pc: f"{opcode} {operand}" for pc, opcode, operand in instructions}
    expected_instructions = {
        0x00BDC61C: "LDR W8, [X8 + 0x20]",
        0x00BDC620: "CMP W8, 0x1",
        0x00BDC624: "B.EQ 0xBDC6C4",
        0x00BDC628: "CBNZ W8, 0xBDC6F8",
        0x00BDC41C: "SUB W8, W8, 0x2",
        0x00BDC700: "B.CS 0xBDC41C",
        0x00BDC704: "SUB W8, W8, 0x12",
        0x00BDC70C: "B.CC 0xBDC47C",
        0x00BDC438: "ADRP X8, 0x1290000",
        0x00BDC43C: "ADD X8, X8, 0x510",
        0x00BDC72C: "ADD X8, X8, 0x600",
        0x00BDC738: "BL 0xDF466C",
        0x00BDC460: "BL 0xB3C18C",
        0x00BDC478: "BL 0xB3C234",
    }
    for pc, expected in expected_instructions.items():
        actual = by_address.get(pc)
        if actual != expected:
            raise ValueError(f"root.cwtime reward dispatch at {pc:#x} changed: {actual!r}")

    heading = "===== root.cwtime @ 0x00BDAE18"
    start = ghidra_disassembly.find(heading)
    if start < 0:
        raise ValueError("pinned Ghidra disassembly is missing root.cwtime")
    end = ghidra_disassembly.find("===== ", start + len(heading))
    body = ghidra_disassembly[start:] if end < 0 else ghidra_disassembly[start:end]
    fragments = {
        "work2_path": "else if (local_7c == 2) {",
        "type_1_people_key": "dVar16 = (double)func_0x00b3c18c(lVar11,_DAT_01e6ef08,0);",
        "type_0_money_key": "dVar17 = (double)func_0x00b3c18c(*(long *)(param_1 + 200),_DAT_01e6e320,0);",
        "type_10_to_17_rock_route": "uVar3 = func_0x00df466c(_DAT_01e6f600,uVar3,0);",
        "type_2_to_9_grass_route": "uVar3 = func_0x00df466c(_DAT_01e6c510,uVar3,0);",
        "dictionary_balance_write": "func_0x00b3c234(dVar16,lVar11,uVar3,0);",
    }
    for label, fragment in fragments.items():
        if fragment not in body:
            raise ValueError(f"pinned root.cwtime Ghidra body no longer supports {label}")
    for literal_name, expected in (("grass_prefix", "grass"), ("rock_prefix", "rock"),
                                  ("money", "money"), ("people", "people")):
        if EXPECTED_LITERALS[literal_name] != expected:
            raise ValueError(f"native reward resource key literal changed: {literal_name}")

    work2reward = static_game_data["nested_tables"]["work2reward"]
    if work2reward.get("native_field_offset") != "0x1f0":
        raise ValueError("dns.work2reward field offset changed")
    target_ids = {
        str(row["slot"]): row["values"][::2]
        for row in work2reward["rows"]
    }
    observed_ids = sorted({resource_id for row in target_ids.values() for resource_id in row})
    if observed_ids != [0, *range(2, 18)]:
        raise ValueError(f"work2reward resource ID inventory changed: {observed_ids!r}")

    return {
        "method": "root.cwtime(System.Int32 type)",
        "scope": "type == 2 secret-realm completion; one independent pair iteration from dns.work2reward[2][target]",
        "mapping": {
            "0": {"ledger_key": "money", "operation": "add truncated reward amount to root.mydicfloat"},
            "1": {"ledger_key": "people", "operation": "add truncated reward amount to root.mydicfloat"},
            "2-9": {"ledger_key_pattern": "grass{resourceId - 2}", "indices": list(range(8)), "operation": "add truncated reward amount to root.mydicfloat"},
            "10-17": {"ledger_key_pattern": "rock{resourceId - 10}", "indices": list(range(8)), "operation": "add truncated reward amount to root.mydicfloat"},
            "18+": {"operation": "skipped by the native range branch"},
        },
        "work2reward_native_ids_by_target": target_ids,
        "work2reward_unique_resource_ids": observed_ids,
        "settlement_arithmetic": "Each pair samples Random.Range(0f, 2f), multiplies by the listed Int32 amount in Single precision, truncates to Int32, skips zero, then adds the integer amount to the Double balance. The local Unity RNG state/call stream is not reproduced.",
        "pinned_root_isil_source": str(ROOT_DUMP.relative_to(PROJECT)),
        "pinned_root_isil_sha256": EXPECTED_ROOT_DUMP_SHA256,
        "pinned_ghidra_source": str(WORKSHOP_DISASSEMBLY.relative_to(PROJECT)),
        "pinned_ghidra_sha256": EXPECTED_WORKSHOP_DISASSEMBLY_SHA256,
        "instruction_anchors": {hex(pc): {"instruction": by_address[pc]} for pc in expected_instructions},
        "ghidra_fragments": fragments,
        "resource_key_literals": {name: decoded_literals[name] for name in ("money", "people", "grass_prefix", "rock_prefix")},
        "boundary": "This proves root.cwtime(type 2) work2reward writes only. It does not prove fightreward settlement or controlled runtime display behavior.",
    }

def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    localization_bytes = LOCALIZATION.read_bytes()
    static_game_data_bytes = STATIC_GAME_DATA.read_bytes()
    disassembly_bytes = PINNED_DISASSEMBLY.read_bytes()
    workshop_disassembly_bytes = WORKSHOP_DISASSEMBLY.read_bytes()
    w2_disassembly_bytes = W2_DISASSEMBLY.read_bytes()
    field_layout_bytes = FIELD_LAYOUT_EVIDENCE.read_bytes()
    root_dump_bytes = ROOT_DUMP.read_bytes()
    mydicfloat_dump_bytes = MYDICFLOAT_DUMP.read_bytes()
    if sha256(binary) != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework digest does not match the analyzed 1.368 build")
    if sha256(metadata) != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat digest does not match the analyzed 1.368 build")
    localization_sha256 = sha256(localization_bytes)
    if localization_sha256 != EXPECTED_LOCALIZATION_SHA256:
        raise ValueError("localized Unity asset digest does not match the analyzed 1.368 sample")
    static_game_data_sha256 = sha256(static_game_data_bytes)
    if static_game_data_sha256 != EXPECTED_STATIC_GAME_DATA_SHA256:
        raise ValueError("recovered static game data digest does not match the reviewed native table extract")
    static_game_data = json.loads(static_game_data_bytes)
    disassembly_sha256 = sha256(disassembly_bytes)
    if disassembly_sha256 != EXPECTED_DISASSEMBLY_SHA256:
        raise ValueError("pinned cw3/cw4 disassembly digest does not match the reviewed evidence")
    disassembly_header = disassembly_bytes[:512].decode("utf-8")
    if (EXPECTED_UNITY_SHA256 not in disassembly_header
            or "0x00BCDCC0–0x00BCDCDC" not in disassembly_header
            or "0x00BD31D4–0x00BD38D3" not in disassembly_header):
        raise ValueError("pinned cw3/cw4 disassembly is not tied to the expected target hash and address range")
    workshop_disassembly_sha256 = sha256(workshop_disassembly_bytes)
    if workshop_disassembly_sha256 != EXPECTED_WORKSHOP_DISASSEMBLY_SHA256:
        raise ValueError("pinned cw5/cw6 Ghidra disassembly digest does not match the reviewed evidence")
    workshop_disassembly_header = workshop_disassembly_bytes[:512].decode("utf-8")
    if ("Original Mach-O SHA-256: 4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a" not in workshop_disassembly_header
            or "root.cw5speed @ 0x00BD38D4" not in workshop_disassembly_header):
        raise ValueError("pinned cw5/cw6 Ghidra slice is not tied to the expected target hash and method address")
    workshop_disassembly_text = workshop_disassembly_bytes.decode("utf-8")
    if "root.cw6speed @ 0x00BD3DFC" not in workshop_disassembly_text:
        raise ValueError("pinned workshop Ghidra slice does not include root.cw6speed")
    w2_disassembly_sha256 = sha256(w2_disassembly_bytes)
    if w2_disassembly_sha256 != EXPECTED_W2_DISASSEMBLY_SHA256:
        raise ValueError("pinned cw2speed disassembly digest does not match the reviewed evidence")
    w2_disassembly_header = w2_disassembly_bytes[:512].decode("utf-8")
    w2_disassembly_text = w2_disassembly_bytes.decode("utf-8")
    if (EXPECTED_UNITY_SHA256 not in w2_disassembly_header
            or "root.cw2speed" not in w2_disassembly_text
            or "0xbd2b30" not in w2_disassembly_text
            or "0x00BD2F34–0x00BD2F90" not in w2_disassembly_text):
        raise ValueError("pinned cw2speed disassembly is not tied to the expected target hash and method address")
    field_layout_sha256 = sha256(field_layout_bytes)
    if field_layout_sha256 != EXPECTED_FIELD_LAYOUT_EVIDENCE_SHA256:
        raise ValueError("pinned Cpp2IL field-layout evidence digest does not match the reviewed evidence")
    if sha256(root_dump_bytes) != EXPECTED_ROOT_DUMP_SHA256:
        raise ValueError("pinned Cpp2IL root method dump digest does not match the reviewed evidence")
    native_update_context = verify_native_xun_work_update(root_dump_bytes.decode("utf-8", errors="replace"))
    native_indexed_inventory = indexed_inventory_display(
        root_dump_bytes.decode("utf-8", errors="replace"), mydicfloat_dump_bytes,
    )
    field_layout_text = field_layout_bytes.decode("utf-8")
    if EXPECTED_UNITY_SHA256 not in field_layout_text or EXPECTED_METADATA_SHA256 not in field_layout_text:
        raise ValueError("Cpp2IL field-layout excerpt is not tied to the expected target hashes")
    for field_name, offset in EXPECTED_FIELD_LAYOUTS.items():
        if f"{field_name}; //Field offset: {offset}" not in field_layout_text:
            raise ValueError(f"Cpp2IL field-layout excerpt does not contain dns.{field_name} at {offset}")
    if struct.unpack_from("<II", metadata, 0) != (0xFAB11BAF, 31):
        raise ValueError("Expected IL2CPP metadata version 31")

    localization_data = json.loads(localization_bytes)
    labels = {key: localization_data[key] for key in ("grass", "rock", "dan0", "money", "people", "w2")}
    expected_labels = {"grass": "靈草", "rock": "靈材", "dan0": "還春丹", "money": "靈石", "people": "庇護民眾", "w2": "伏魔峰"}
    if labels != expected_labels:
        raise ValueError(f"localized resource labels do not match the analyzed build: {labels!r}")

    segments = macho_segments(binary)
    decoded = {name: decode_literal(binary, metadata, segments, name, va) for name, va in GLOBALS.items()}
    native_indexed_inventory["value_display"] = indexed_inventory_value_display(
        binary, metadata, segments, root_dump_bytes.decode("utf-8", errors="replace"),
    )
    cwtime_progress = analyze_cwtime_progress(workshop_disassembly_text, static_game_data)
    secret_realm_reward_ledger = analyze_secret_realm_reward_ledger(
        root_dump_bytes.decode("utf-8", errors="replace"),
        workshop_disassembly_text,
        decoded,
        static_game_data,
    )
    code_checks = {}
    for method, instruction_checks in FLOW_INSTRUCTION_WORDS.items():
        code_checks[method] = {}
        for label, (va, expected_word) in instruction_checks.items():
            file_offset = file_offset_for_va(segments, va, 4)
            actual_word = struct.unpack_from("<I", binary, file_offset)[0]
            if actual_word != expected_word:
                raise ValueError(
                    f"{method} instruction {va:#x} does not match the pinned flow evidence: "
                    f"expected {expected_word:#010x}, got {actual_word:#010x}"
                )
            check = {"va": hex(va), "raw_instruction": hex(actual_word)}
            expected_target = EXPECTED_CALL_TARGETS.get(method, {}).get(label)
            if expected_target is not None:
                actual_target = branch_target(binary, segments, va)
                if actual_target != expected_target:
                    raise ValueError(
                        f"{method} {label} at {va:#x} targets {actual_target:#x}, "
                        f"expected {expected_target:#x}"
                    )
                check["branch_target"] = hex(actual_target)
            code_checks[method][label] = check
        for key, (adrp_label, add_label, register, expected_global) in GLOBAL_REF_CHECKS.get(method, {}).items():
            adrp_va = FLOW_INSTRUCTION_WORDS[method][adrp_label][0]
            add_va = FLOW_INSTRUCTION_WORDS[method][add_label][0]
            page = adrp_target(binary, adrp_va, register)
            actual_global = add_target(binary, add_va, register, page)
            if actual_global != expected_global:
                raise ValueError(
                    f"{method} {key} global resolves to {actual_global:#x}, expected {expected_global:#x}"
                )
            code_checks[method][f"{key}_global_reference"] = {
                "adrp_va": hex(adrp_va),
                "add_va": hex(add_va),
                "resolved_global_va": hex(actual_global),
            }
    evidence = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "metadata_sha256": EXPECTED_METADATA_SHA256,
        },
        "method_sources": {
            "ctoday": {"address": "0x00BCD9CC", "source": "research/evidence/native-work-resource-flows-pinned-disassembly.txt"},
            "cw2speed": {"address": "0x00BD2B30", "source": "research/evidence/native-secret-realm-workflow-disassembly.txt"},
            "cw3speed": {"address": "0x00BD31D4", "source": "research/evidence/native-work-resource-flows-pinned-disassembly.txt"},
            "cw4speed": {"address": "0x00BD3554", "source": "research/evidence/native-work-resource-flows-pinned-disassembly.txt"},
            "cw5speed": {"address": "0x00BD38D4", "source": "research/evidence/native-work-system-ghidra-disassembly.txt"},
            "cw6speed": {"address": "0x00BD3DFC", "source": "research/evidence/native-work-system-ghidra-disassembly.txt"},
        },
        "pinned_work_update_and_cw3_cw4_disassembly": {
            "source": "research/evidence/native-work-resource-flows-pinned-disassembly.txt",
            "source_sha256": disassembly_sha256,
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "address_range": "0x00BD31D4–0x00BD38D3",
            "xun_update_call_range": "0x00BCDCC0–0x00BCDCDC",
            "raw_instruction_checks": {"cw3speed": code_checks["cw3speed"], "cw4speed": code_checks["cw4speed"]},
            "limit": "Raw instruction checks pin cw3/cw4 ledger arithmetic and the four cw3–cw6 ctoday calls in this slice; cw2speed and its ctoday dispatch are separately pinned in focused evidence.",
        },
        "pinned_ctoday_dispatch": {
            "source": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
            "source_sha256": EXPECTED_ROOT_DUMP_SHA256,
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "method": "System.Void ctoday()",
            "ordered_calls": ["cw2speed", "cw3speed", "cw4speed", "cw5speed", "cw6speed"],
            "raw_instruction_checks": code_checks["root.ctoday"],
            "limit": "The Cpp2IL root listing and raw binary call targets establish one call to each method in this order per ctoday; runtime elapsed wall-clock cadence is separate and remains unknown.",
        },
        "pinned_cw2_disassembly": {
            "source": "research/evidence/native-secret-realm-workflow-disassembly.txt",
            "source_sha256": w2_disassembly_sha256,
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "method_addresses": {"cw2speed": "0x00BD2B30"},
            "address_range": "0x00BD2C28–0x00BD2FBC",
            "raw_instruction_checks": code_checks["cw2speed"],
            "limit": "The native w2 count's money branch skips counts below one; the people branch always updates people/peoplespeed using the recovered work2_people rate. Count-to-person assignment, UI controls, and float-to-visible-inventory fallback behavior remain unresolved.",
        },
        "pinned_cw5_cw6_ghidra_disassembly": {
            "source": "research/evidence/native-work-system-ghidra-disassembly.txt",
            "source_sha256": workshop_disassembly_sha256,
            "unityframework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
            "method_addresses": {"cw5speed": "0x00BD38D4", "cw6speed": "0x00BD3DFC"},
            "limit": "This exact Ghidra slice pins the fixed workshop input affordability, ledger deductions, output credit, and cwtime handoff; visible inventory conversion and controlled runtime parity remain unverified.",
        },
        "native_update_context": native_update_context,
        "native_indexed_inventory_display": native_indexed_inventory,
        "field_layout_evidence": {
            "source": "research/evidence/native-work-field-layout.txt",
            "source_sha256": field_layout_sha256,
            "tool": "Cpp2IL 2022.1.0-pre-release.21+58fc404ac503f4e512055cafc48c03088fc6e224",
            "tool_sha256": "6670ddb93f28d4e7f329251d2597d2abbc6ba23e46382f7ca7b5e437ec93606a",
            "generated_dns_cs_sha256": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
            "fields": {name: {"type": "static float", "offset": offset} for name, offset in EXPECTED_FIELD_LAYOUTS.items()},
            "limit": "Freshly generated against the pinned binary and metadata. Cpp2IL ISIL ADRP targets do not match the raw binary at 0x00BD31F8, so this source is used for field layout only; pinned ARM64 disassembly is authoritative for method behavior.",
        },
        "decoded_string_globals": decoded,
        "cwtime_progress": {
            **cwtime_progress,
            "pseudocode_sha256": workshop_disassembly_sha256,
            "static_table_sha256": static_game_data_sha256,
        },
        "secret_realm_reward_ledger": secret_realm_reward_ledger,
        "observed_flows": [
            {
                "method": "cw2speed",
                "worker_key": "w2",
                "worker_label": "伏魔峰",
                "money_field": "dns.work2_money",
                "money_resource_key": "money",
                "money_flow_key": "moneyspeed",
                "people_field": "dns.work2_people",
                "people_resource_key": "people",
                "people_flow_key": "peoplespeed",
                "operation": "once per xun, count w2; when w2 >= 1, adds float32(work2_money × w2) to money and moneyspeed; always adds float32(work2_people × w2) to people and peoplespeed",
                "native_rate": "work2_money=0.02 and work2_people=0.02; both products are Single precision before Double-ledger addition",
            },
            {
                "method": "cw3speed",
                "worker_key": "w3",
                "native_field": "dns.work3_grass",
                "operation": "adds float32(work3_grass × w3) once per xun update to grass0 and grass0speed resource-ledger keys",
                "native_rate": "work3_grass=0.02 times w3 once per xun; the product uses float32 arithmetic before adding to the Double ledger.",
            },
            {
                "method": "cw4speed",
                "worker_key": "w4",
                "native_field": "dns.work4_rock",
                "operation": "adds float32(work4_rock × w4) once per xun update to rock0 and rock0speed resource-ledger keys",
                "native_rate": "work4_rock=0.02 times w4 once per xun; the product uses float32 arithmetic before adding to the Double ledger.",
            },
            {
                "method": "cw5speed",
                "worker_key": "w5",
                "input_field": "dns.work5_grass",
                "input_resource_key": "grass0",
                "input_flow_key": "grass0speed",
                "output_field": "dns.work5_drug",
                "output_resource_key": "dan0",
                "operation": "caps affordable slots using grass0 balance, debits grass0 by float32(work5_grass × affordable count), debits grass0speed by float32(work5_grass × configured w5 count), and credits dan0 by float32(work5_drug × affordable count)",
            },
            {
                "method": "cw6speed",
                "worker_key": "w6",
                "input_field": "dns.work6_rock",
                "input_resource_key": "rock0",
                "input_flow_key": "rock0speed",
                "output_field": "dns.work6_money",
                "output_resource_key": "money",
                "output_flow_key": "moneyspeed",
                "operation": "caps affordable slots using rock0 balance, debits rock0 by float32(work6_rock × affordable count), debits rock0speed by float32(work6_rock × configured w6 count), and credits money/moneyspeed by float32(work6_money × affordable count)",
            },
        ],
        "localization": {
            "source": "research/private/samples/resources.assets-40-af.json",
            "source_sha256": localization_sha256,
            "labels": labels,
            "limit": "The root call path establishes one cw2speed through cw6speed update per mainloop0 xun. Eight indexed grass and rock ledger rows are now statically bound to their display calls; w2–w4 person assignment, new-game defaults, and exact original display precision remain unresolved.",
        },
        "limitations": [
            "This decodes exact string literals and verifies the cw2–cw6 update call path; numeric coefficients are separately verified in native-work-global-constants-analysis.json.",
            "No controlled original-app input/output comparison was available for these flows.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(f"decoded {len(decoded)} native work strings and cwtime progress -> {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
