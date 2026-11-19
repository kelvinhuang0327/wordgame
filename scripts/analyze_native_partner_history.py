#!/usr/bin/env python3
"""Pin native personal-history formatter slices for relationship events 35/37/78/79."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)
from analyze_native_person_history_formatter import decode_halfword, decode_string_literal_handle
from analyze_native_adday_pet_generation import adday_d9_control_flow_evidence


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
MYDICSTRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicstring.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-partner-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    MYDICSTRING_ISIL: "d684875b887ede57e4337da890ab48d4c1f6a8e1e54f3f8c291d3926abb2eb6a",
    ROOT_CS: "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    STRING_ISIL: "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    TEXT_ASSET: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

DISPATCH_TABLE = 0x001A9A3BA
DISPATCH_BASE = 0x00AF1734
EVENTS = {
    35: {
        "target": 0x00AF303C,
        "array_lengths": ((0x00AF3048, 0x00AF304C, 3), (0x00AF3058, 0x00AF305C, 6)),
        "keys": (
            ("event0", 0x00AF308C, 0x00AF3090, 0x00AF3094, 0x00AF30A8),
            ("event1", 0x00AF30F4, 0x00AF30F8, 0x00AF30FC, 0x00AF3108),
            ("eventt340", 0x00AF312C, 0x00AF3130, 0x00AF3134, 0x00AF3140),
            ("fami", 0x00AF31B4, 0x00AF31B8, 0x00AF31BC, 0x00AF31C4),
            ("de", 0x00AF3200, 0x00AF3204, 0x00AF3208, 0x00AF3214),
            ("ieventt350", 0x00AF3298, 0x00AF329C, 0x00AF32A0, 0x00AF32AC),
        ),
        "complete_output_order_known": True,
    },
    37: {
        "target": 0x00AF2E20,
        "array_lengths": ((0x00AF2E2C, 0x00AF2E30, 3), (0x00AF2E3C, 0x00AF2E40, 5)),
        "keys": (
            ("event0", 0x00AF2E70, 0x00AF2E74, 0x00AF2E78, 0x00AF2E8C),
            ("event1", 0x00AF2ED8, 0x00AF2EDC, 0x00AF2EE0, 0x00AF2EEC),
            ("ieventt370", 0x00AF2F38, 0x00AF2F3C, 0x00AF2F40, 0x00AF2F4C),
            ("name", 0x00AF2F9C, 0x00AF2FA0, 0x00AF2FA4, 0x00AF2FAC),
            ("ieventt371", 0x00AF2FD0, 0x00AF2FD4, 0x00AF2FD8, 0x00AF2FE4),
            ("homename", 0x00AF3004, 0x00AF3008, 0x00AF300C, 0x00AF3014),
        ),
        "complete_output_order_known": True,
    },
    78: {
        "target": 0x00AF89E4,
        "secondary_dispatch": {"entry": 0x001A9A452, "base": 0x00AF89E4},
        "array_lengths": ((0x00AF89F0, 0x00AF89F4, 3), (0x00AF8A1C, 0x00AF8A20, 6)),
        "keys": (
            ("event0", 0x00AF8A50, 0x00AF8A54, 0x00AF8A58, 0x00AF8A6C),
            ("event1", 0x00AF8AB8, 0x00AF8ABC, 0x00AF8AC0, 0x00AF8ACC),
            ("eventt780", 0x00AF8AF0, 0x00AF8AF4, 0x00AF8AF8, 0x00AF8B04),
            ("fami", 0x00AF8B40, 0x00AF8B44, 0x00AF8B48, 0x00AF8B50),
            ("de", 0x00AF8B8C, 0x00AF8B90, 0x00AF8B94, 0x00AF8BA0),
            ("name", 0x00AF8BF0, 0x00AF8BF4, 0x00AF8BF8, 0x00AF8C00),
            ("ieventt782", 0x00B00ED0, 0x00B00ED4, 0x00B00ED8, 0x00B00EEC),
        ),
        "complete_output_order_known": True,
    },
    79: {
        "target": 0x00AFCAD0,
        "secondary_dispatch": {"entry": 0x001A9A454, "base": 0x00AF89E4},
        "array_lengths": ((0x00AFCADC, 0x00AFCAE0, 3), (0x00AFCB08, 0x00AFCB0C, 6)),
        "keys": (
            ("event0", 0x00AFCB3C, 0x00AFCB40, 0x00AFCB44, 0x00AFCB58),
            ("event1", 0x00AFCBA4, 0x00AFCBA8, 0x00AFCBAC, 0x00AFCBB8),
            ("eventt780", 0x00AFCBDC, 0x00AFCBE0, 0x00AFCBE4, 0x00AFCBF0),
            ("fami", 0x00AFCC2C, 0x00AFCC30, 0x00AFCC34, 0x00AFCC3C),
            ("de", 0x00AFCC78, 0x00AFCC7C, 0x00AFCC80, 0x00AFCC8C),
            ("name", 0x00AFCCDC, 0x00AFCCE0, 0x00AFCCE4, 0x00AFCCEC),
            ("ieventt790", 0x00B01050, 0x00B01054, 0x00B01058, 0x00B0106C),
        ),
        "complete_output_order_known": True,
    },
    80: {
        "target": 0x00AFBFA8,
        "secondary_dispatch": {"entry": 0x001A9A456, "base": 0x00AF89E4},
        "array_lengths": ((0x00AFBFB4, 0x00AFBFB8, 3), (0x00AFBFC4, 0x00AFBFC8, 5)),
        "keys": (
            ("event0", 0x00AFBFF8, 0x00AFBFFC, 0x00AFC000, 0x00AFC014),
            ("event1", 0x00AFC060, 0x00AFC064, 0x00AFC068, 0x00AFC074),
            ("ieventt800", 0x00AFC0C0, 0x00AFC0C4, 0x00AFC0C8, 0x00AFC0D4),
            ("name", 0x00AFC124, 0x00AFC128, 0x00AFC12C, 0x00AFC134),
            ("ieventt801", 0x00AFC158, 0x00AFC15C, 0x00AFC160, 0x00AFC16C),
            ("homename", 0x00AFC18C, 0x00AFC190, 0x00AFC194, 0x00AFC19C),
        ),
        "complete_output_order_known": True,
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def isil_anchor(text: str, pc: int, fragment: str) -> None:
    anchor = f"0x{pc:08X} {fragment}"
    if anchor not in text:
        raise ValueError(f"Cpp2IL anchor changed: {anchor}")


def instruction_word(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, pc, 4))[0]


def code_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    """Decode a native B or B.cond destination for the pinned control-flow slice."""
    word = instruction_word(binary, segments, pc)
    if word & 0xFC000000 == 0x14000000:  # B imm26
        immediate = word & 0x03FFFFFF
        width = 26
    elif word & 0xFF000010 == 0x54000000:  # B.cond imm19
        immediate = (word >> 5) & 0x7FFFF
        width = 19
    else:
        raise ValueError(f"{pc:#x} is not a supported B/B.cond instruction: {word:#010x}")
    if immediate & (1 << (width - 1)):
        immediate -= 1 << width
    return pc + (immediate << 2)


def read_double_from_adrp(binary: bytes, segments: list[tuple[int, int, int, str]],
                          adrp_pc: int, load_pc: int, offset: int) -> dict[str, object]:
    page = adrp_target(binary, adrp_pc, 8)
    address = page + offset
    value = struct.unpack_from("<d", binary, file_offset_for_va(segments, address, 8))[0]
    return {
        "adrp_instruction_va": hex(adrp_pc),
        "load_instruction_va": hex(load_pc),
        "resolved_page_va": hex(page),
        "constant_va": hex(address),
        "raw_bytes": binary[file_offset_for_va(segments, address, 8):file_offset_for_va(segments, address, 8) + 8].hex(),
        "float64": value,
    }


def main() -> None:
    hashes = {str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): sha256(path)
              for path in EXPECTED_HASHES}
    for path, expected in EXPECTED_HASHES.items():
        actual = hashes[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)]
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {path}: expected {expected}, got {actual}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    info = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    root = ROOT_ISIL.read_text(encoding="utf-8")
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    mydicstring = MYDICSTRING_ISIL.read_text(encoding="utf-8")
    person = PERSON_ISIL.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    strings = STRING_ISIL.read_text(encoding="utf-8")
    resources = json.loads(TEXT_ASSET.read_text(encoding="utf-8"))

    event78_trigger_anchors = (
        (0x00B18404, "LDR W8, [X19 + 0xA4]"),
        (0x00B18410, "MOVZ X0, 0x0"),
        (0x00B18414, "BL 0x16E6848"),
        (0x00B1841C, "FCMP D0, D10"),
        (0x00B18420, "B.PL 0xB18444"),
        (0x00B18438, "LDR W8, [X19 + 0x40]"),
        (0x00B18440, "B.EQ 0xB18A30"),
        (0x00B18AB0, "LDR W8, [X8 + 0x94]"),
        (0x00B18AB4, "CMP W8, 0x7"),
        (0x00B18AB8, "B.EQ 0xB18C34"),
        (0x00B18C34, "MOVZ X0, 0x0"),
        (0x00B18C38, "BL 0x16E6848"),
        (0x00B18C50, "B.PL 0xB18DF0"),
        (0x00B18C54, "SUB W1, W8, 0x5"),
        (0x00B18CDC, "BL 0xB452A4"),
        (0x00B18D6C, "BL 0xB72B70"),
        (0x00B18DF0, "ADD W1, W8, 0x1E"),
        (0x00B18E78, "BL 0xB452A4"),
        (0x00B18F08, "BL 0xB72B70"),
        (0x00B18F30, "BL 0xB4056C"),
        (0x00B18450, "MOVZ W8, 0xD"),
        (0x00B1845C, "BL 0xD028EC"),
        (0x00B18464, "MOVZ X0, 0x0"),
        (0x00B18468, "BL 0x16E6848"),
        (0x00B18474, "FCSEL D1, D9, D10, NE"),
        (0x00B18478, "FCMP D1, D0"),
        (0x00B1847C, "B.LE 0xB184CC"),
        (0x00B18488, "B.NE 0xB184CC"),
        (0x00B18498, "MOVZ W8, 0xE"),
        (0x00B184A4, "BL 0xD028EC"),
        (0x00B184A8, "TBNZ X0, 0x0, 0xB184CC"),
        (0x00B184BC, "B.LT 0xB184CC"),
        (0x00B184C4, "CMP W8, 0x2"),
        (0x00B184C8, "B.GE 0xB19110"),
        (0x00B19140, "LDR W8, [X0 + 0x18]"),
        (0x00B1914C, "LDR X21, [X19 + 0x148]"),
        (0x00B19158, "MOV X1, X20"),
        (0x00B19178, "BL 0xD028EC"),
        (0x00B1917C, "TBZ X0, 0x0, 0xB19134"),
        (0x00B1928C, "LDR W8, [X21 + 0xA4]"),
        (0x00B19298, "LDR W8, [X21 + 0x6C]"),
        (0x00B1929C, "CMP W8, 0xF"),
        (0x00B192B8, "BL 0xD028EC"),
        (0x00B192C0, "LDR W8, [X21 + 0x94]"),
        (0x00B192C8, "B.EQ 0xB19134"),
        (0x00B192F4, "LDR W8, [X19 + 0x98]"),
        (0x00B192F8, "CMP W8, W20"),
        (0x00B1933C, "LDR W8, [X8 + 0x98]"),
        (0x00B19340, "LDUR W9, [X19 + 0x28]"),
        (0x00B19344, "CMP W8, W9"),
        (0x00B19348, "B.NE 0xB21540"),
        (0x00B19350, "BL 0x16E6848"),
        (0x00B19354, "MOVZ W8, 0x6666"),
        (0x00B19358, "MOVK W8, 0x3F660000"),
        (0x00B19360, "FCMP S0, S1"),
        (0x00B19364, "B.PL 0xB21540"),
        (0x00B215C4, "LDR W9, [X8 + 0x94]"),
        (0x00B215C8, "LDRB W10, [X8 + 0x158]"),
        (0x00B215D0, "CSINV W9, W9, W31, NE"),
        (0x00B215DC, "STRB W9, [X8 + 0x13C]"),
        (0x00B215E0, "STRB W9, [X19 + 0x13C]"),
        (0x00B21698, "BL 0xBD5900"),
    )
    for pc, fragment in event78_trigger_anchors:
        isil_anchor(person, pc, fragment)
    if "public int partner; //Field offset: 0xA4" not in person_cs:
        raise ValueError("person.partner field layout changed")
    if "public int _partner0; //Field offset: 0x164" not in person_cs:
        raise ValueError("person._partner0 field layout changed")

    event78_trigger_words = {
        0x00B18404: 0xB940A668,
        0x00B18420: 0x54000125,
        0x00B18440: 0x54002F80,
        0x00B18AB0: 0xB9409508,
        0x00B18AB4: 0x71001D1F,
        0x00B18AB8: 0x54000BE0,
        0x00B18C34: 0xD2800000,
        0x00B18C38: 0x942F3704,
        0x00B18C40: 0x528CCCC9,
        0x00B18C44: 0x72A7ECC9,
        0x00B18C4C: 0x1E212000,
        0x00B18C50: 0x54000D05,
        0x00B18C54: 0x51001501,
        0x00B18C60: 0x94009D8D,
        0x00B18CDC: 0x9400B172,
        0x00B18D6C: 0x94016781,
        0x00B18D70: 0x17FFD183,
        0x00B18DF0: 0x11007901,
        0x00B18DFC: 0x94009D26,
        0x00B18E78: 0x9400B10B,
        0x00B18F08: 0x9401671A,
        0x00B18F30: 0x94009D8F,
        0x00B18F34: 0x17FFD112,
        0x00B18478: 0x1E602020,
        0x00B1847C: 0x5400028D,
        0x00B184A8: 0x37000120,
        0x00B184C8: 0x5400624A,
        0x00B19178: 0x9407A5DD,
        0x00B1928C: 0xB940A6A8,
        0x00B19298: 0xB9406EA8,
        0x00B192C0: 0xB94096A8,
        0x00B192F4: 0xB9409A68,
        0x00B1933C: 0xB9409908,
        0x00B19354: 0x528CCCC8,
        0x00B19358: 0x72A7ECC8,
        0x00B19364: 0x54040EE5,
        0x00B215DC: 0x3904F109,
        0x00B215E0: 0x3904F269,
    }
    for pc, expected_word in event78_trigger_words.items():
        actual_word = instruction_word(binary, segments, pc)
        if actual_word != expected_word:
            raise ValueError(f"event 78 trigger instruction changed at {pc:#x}: {actual_word:#010x}")

    tag13_d9_reaching_load = read_double_from_adrp(binary, segments, 0x00B0DEC0, 0x00B0DEC4, 0x530)
    tag13_d9_observed_non_reaching_load = read_double_from_adrp(
        binary, segments, 0x00B138C4, 0x00B138C8, 0x9C8,
    )
    default_threshold = read_double_from_adrp(binary, segments, 0x00B0DDDC, 0x00B0DDE0, 0x520)
    d9_control_flow = adday_d9_control_flow_evidence(person, binary, segments)
    if tag13_d9_reaching_load["float64"] != 1 / 36000:
        raise ValueError("event 78 explicit tag-13 D9 reaching load changed")
    if tag13_d9_observed_non_reaching_load["float64"] != 0.1:
        raise ValueError("event 78 observed non-reaching D9 load changed")
    if d9_control_flow["reaching_definitions"] != ["0xb0dec4", "METHOD_ENTRY"]:
        raise ValueError("event 78 tag-13 D9 reaching definitions changed")
    if "0xb138c8" not in d9_control_flow["non_reaching_load_sites"]:
        raise ValueError("event 78 D9=0.1 load unexpectedly reaches the proposal comparison")
    if default_threshold["float64"] != 1 / 3600:
        raise ValueError("event 78 trigger threshold constants changed")
    if branch_target(binary, segments, 0x00B18414) != 0x016E6848:
        raise ValueError("event 78 first Unity Random.value call changed")
    if branch_target(binary, segments, 0x00B18468) != 0x016E6848:
        raise ValueError("event 78 proposal Unity Random.value call changed")
    if code_branch_target(binary, segments, 0x00B18440) != 0x00B18A30:
        raise ValueError("event 78 family-7 neighbor scan branch changed")
    if code_branch_target(binary, segments, 0x00B18AB8) != 0x00B18C34:
        raise ValueError("event 78 family-7 neighbor no longer shares the event 122/123 effect block")
    if branch_target(binary, segments, 0x00B18C38) != 0x016E6848:
        raise ValueError("family-7 shared effect Random.value call changed")
    for pc, expected_target in {
        0x00B18CDC: 0x00B452A4,
        0x00B18D6C: 0x00B72B70,
        0x00B18E78: 0x00B452A4,
        0x00B18F08: 0x00B72B70,
    }.items():
        if branch_target(binary, segments, pc) != expected_target:
            raise ValueError(f"family-7 history writer target changed at {pc:#x}")
    if code_branch_target(binary, segments, 0x00B18C50) != 0x00B18DF0:
        raise ValueError("family-7 event 123 threshold branch changed")
    if code_branch_target(binary, segments, 0x00B18D70) != 0x00B0D37C:
        raise ValueError("family-7 event 122 adday return changed")
    if branch_target(binary, segments, 0x00B18F30) != 0x00B4056C:
        raise ValueError("family-7 event 123 defriends call changed")
    if code_branch_target(binary, segments, 0x00B18F34) != 0x00B0D37C:
        raise ValueError("family-7 event 123 adday return changed")
    if branch_target(binary, segments, 0x00B19350) != 0x016E6848:
        raise ValueError("event 78 master-pair Unity Random.value call changed")

    event78_trigger_report = {
        "entry_va": "0x00B18404",
        "partner_projection": {
            "native_primary_field": "person.partner",
            "native_primary_offset": "0xA4",
            "prototype_field": "partnerId",
            "unpartnered_sentinel": -1,
            "separate_native_field": "person._partner0",
            "separate_native_offset": "0x164",
            "separate_prototype_field": "partner0",
            "partner0_is_an_event78_eligibility_gate": False,
            "field_layout_source_sha256": hashes[str(PERSON_CS.relative_to(PROJECT))],
        },
        "first_gate": {
            "person_partner_offset": "0xA4",
            "random_threshold": default_threshold,
            "comparison": "Random.value < 1/3600 enters the neighboring family-7 friend scan; equality or greater skips it.",
            "side_scan": "When source.friends is nonempty and enemy0 == -1, branch 0x00B18440 enters the ordered scan at 0x00B18A30. The first family-7 friend branches at 0x00B18AB8 into the same event-122/123 effects at 0x00B18C34; no match resumes the ordinary event-78 gate at 0x00B18444.",
        },
        "family_7_neighbor_effects": {
            "shared_entry_va": "0x00B18C34",
            "family_match_branch_va": "0x00B18AB8",
            "random_value_call_va": "0x00B18C38",
            "threshold_float32_bits": "0x3F666666",
            "threshold_float32": struct.unpack("<f", struct.pack("<I", 0x3F666666))[0],
            "branch_va": "0x00B18C50",
            "below_threshold": {
                "event_id": 122,
                "feel_delta": -5,
                "personal_history_call_va": "0x00B18CDC",
                "sect_history_call_va": "0x00B18D6C",
                "return_va": "0x00B18D70",
                "return_target_va": "0x00B0D37C",
            },
            "at_or_above_threshold": {
                "event_id": 123,
                "feel_delta": 30,
                "personal_history_call_va": "0x00B18E78",
                "sect_history_call_va": "0x00B18F08",
                "defriends_call_va": "0x00B18F30",
                "return_va": "0x00B18F34",
                "return_target_va": "0x00B0D37C",
            },
            "source_binary_sha256": hashes[str(UNITY)],
        },
        "proposal_gate": {
            "tag_field_offset": "0xC0",
            "tag_13_threshold": {
                "status": "UNRESOLVED_REACHING_DEFINITION",
                "selected_register": "D9",
                "comparison_va": "0x00B18474",
                "effective_float64": None,
                "explicit_reaching_load": tag13_d9_reaching_load,
                "observed_non_reaching_load": tag13_d9_observed_non_reaching_load,
                "reaching_definitions": d9_control_flow["reaching_definitions"],
                "non_reaching_load_sites": d9_control_flow["non_reaching_load_sites"],
                "control_flow_evidence": d9_control_flow,
            },
            "otherwise_threshold": default_threshold,
            "comparison": "When tag 13 is present, the selector chooses D9 but its effective value is unresolved at 0x00B18474; D9=1/36000 at 0x00B0DEC4 and METHOD_ENTRY reach that selector, while D9=0.1 at 0x00B138C8 does not. Without tag 13, D10=1/3600 is selected. The event roll occurs before the tag-14, friends-count, and level checks.",
            "other_source_requirements": ["partner == -1", "no tag 14", "friends.Count >= 1", "_level_l >= 2"],
        },
        "candidate_scan": {
            "order": "source.friends order",
            "partner_field_offset": "0xA4",
            "separate_partner0_is_not_the_candidate_gate": True,
            "requires_source_refriends_contains_candidate_id": True,
            "candidate_requirements": ["candidate exists", "partner == -1", "age >= 15", "no tag 14", "fami != 7"],
            "direct_master_pair": "If source.master == candidate.id or candidate.master == source.id, require a further Random.value < float32(0.9); otherwise the candidate passes this relationship gate without another random draw.",
        },
        "event_write": {
            "family_code": "candidate.guest ? -1 : candidate.fami",
            "sets_onevent_offsets": ["candidate +0x13C", "source +0x13C"],
            "event_queue_call_va": "0x00B21698",
            "payload_correspondence": [78, "source.id", "familyCode", "candidate.id"],
        },
        "person_adday_isil_sha256": hashes[str(PERSON_ISIL.relative_to(PROJECT))],
        "raw_instruction_words": {hex(pc): f"0x{word:08X}" for pc, word in event78_trigger_words.items()},
    }

    event_reports = {}
    for event_id, spec in EVENTS.items():
        secondary_dispatch = spec.get("secondary_dispatch")
        entry_va = secondary_dispatch["entry"] if secondary_dispatch else DISPATCH_TABLE + (event_id - 2) * 2
        dispatch_base = secondary_dispatch["base"] if secondary_dispatch else DISPATCH_BASE
        halfword = decode_halfword(binary, segments, entry_va)
        target = dispatch_base + (halfword << 2)
        if target != spec["target"]:
            raise ValueError(f"event {event_id} dispatch target changed: {target:#x}")
        isil_anchor(info, target, "ADRP")

        arrays = []
        for movz_pc, call_pc, expected_length in spec["array_lengths"]:
            word = struct.unpack_from("<I", binary, file_offset_for_va(segments, movz_pc, 4))[0]
            if word != (0x52800001 | (expected_length << 5)):
                raise ValueError(f"event {event_id} array length instruction changed at {movz_pc:#x}: {word:#010x}")
            if branch_target(binary, segments, call_pc) != 0x00A549C4:
                raise ValueError(f"event {event_id} array allocation call changed at {call_pc:#x}")
            arrays.append({"length": expected_length, "length_instruction_va": hex(movz_pc), "allocation_call_va": hex(call_pc)})

        keys = []
        for key, adrp_pc, add_pc, load_pc, call_pc in spec["keys"]:
            slot = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal != key:
                raise ValueError(f"event {event_id} key changed at {slot:#x}: {literal!r} != {key!r}")
            target_pc = branch_target(binary, segments, call_pc)
            if target_pc not in (0x00CC027C, 0x00DF466C, 0x00B3CF6C):
                raise ValueError(f"event {event_id} {key} helper changed: {target_pc:#x}")
            for pc, fragment in (
                (adrp_pc, "ADRP X8,"),
                (add_pc, "ADD X8, X8,"),
                (load_pc, "LDR X0, [X8]" if key in ("name", "fami") else "LDR X1, [X8]"),
                (call_pc, f"BL 0x{target_pc:X}"),
            ):
                isil_anchor(info, pc, fragment)
            keys.append({
                "key": literal,
                "text": resources.get(literal),
                "global_string_literal_slot_va": hex(slot),
                "metadata_string_literal_index": literal_index,
                "key_load_instruction_va": hex(load_pc),
                "helper_call_site_va": hex(call_pc),
                "helper_target_va": hex(target_pc),
            })

        event_reports[str(event_id)] = {
            "event_id": event_id,
            "dispatch_table_entry_va": hex(entry_va),
            "dispatch_table_base_va": hex(dispatch_base),
            "dispatch_table_kind": "secondary-relative-table" if secondary_dispatch else "primary-relative-table",
            "dispatch_halfword": hex(halfword),
            "branch_target_va": hex(target),
            "array_allocations": arrays,
            "resource_and_token_sites": keys,
            "complete_output_order_known": spec["complete_output_order_known"],
        }

    for anchor in (
        "0x00BD7738 BL 0xB452A4",
        "0x00BD7818 BL 0xB452A4",
        "0x00B452A4 SUB X31, X31, 0x40",
    ):
        if anchor not in root + person:
            raise ValueError(f"event writer/history append anchor missing: {anchor}")

    if "Method: System.String Concat(System.String[] values)" not in strings or "0x00E00EB4 STP" not in strings:
        raise ValueError("0xE00EB4 no longer matches the pinned String.Concat(String[]) body")
    if branch_target(binary, segments, 0x00AF2F68) != 0x00E00EB4:
        raise ValueError("event 37 intermediate array concat target changed")
    if branch_target(binary, segments, 0x00AF3230) != 0x00E00EB4:
        raise ValueError("event 35 intermediate array concat target changed")
    if branch_target(binary, segments, 0x00AF8BBC) != 0x00E00EB4:
        raise ValueError("event 78 intermediate array concat target changed")
    if branch_target(binary, segments, 0x00AFCCA8) != 0x00E00EB4:
        raise ValueError("event 79 intermediate array concat target changed")
    if branch_target(binary, segments, 0x00AF31DC) != 0x00CC027C:
        raise ValueError("event 35 famiN resource lookup target changed")
    # event 35 reads the partner's native fami field, converts that Int32 to
    # decimal text, prefixes the literal "fami", then resolves the resulting
    # key through root.helps.re before composing the first output segment.
    for pc, fragment in (
        (0x00AF3174, "LDUR W8, [X19 + 0x28]"),
        (0x00AF319C, "LDR W8, [X8 + 0x94]"),
        (0x00AF31AC, "BL 0xF5955C"),
        (0x00AF31C4, "BL 0xDF466C"),
        (0x00AF31DC, "BL 0xCC027C"),
    ):
        isil_anchor(info, pc, fragment)
    for family_code in (0, 1, 2, 3, 4, 5, 6, 7, 10, 12, 16, 17):
        key = f"fami{family_code}"
        if not isinstance(resources.get(key), str) or not resources[key]:
            raise ValueError(f"event 35 dynamic family resource is missing: {key}")
    # Events 78/79 receive fami as list[2] and partner ID as list[3]; both
    # branches independently construct famiN and name{ID} reference tokens.
    for event_id, concat_pc, family_lookup_pc, name_concat_pc, year_pc, family_pc, name_pc in (
        (78, 0x00AF8B50, 0x00AF8B68, 0x00AF8C00, 0x00AF8A8C, 0x00AF8A0C, 0x00AF8BE0),
        (79, 0x00AFCC3C, 0x00AFCC54, 0x00AFCCEC, 0x00AFCB78, 0x00AFCAF8, 0x00AFCCCC),
    ):
        for pc, target in ((concat_pc, 0x00DF466C), (family_lookup_pc, 0x00CC027C), (name_concat_pc, 0x00DF466C)):
            if branch_target(binary, segments, pc) != target:
                raise ValueError(f"event {event_id} dynamic resource/token helper changed at {pc:#x}")
        for pc, fragment in (
            (year_pc, "ADD X0, X19, 0x20"),
            (family_pc, "LDR W8, [X22 + 0x28]!"),
            (name_pc, "ADD X0, X19, 0x2C"),
        ):
            isil_anchor(info, pc, fragment)
    for index_pc, store_pc, expected_word in (
        (0x00AF2F78, 0x00AF2F7C, 0xD2800001),
        (0x00AF2FB8, 0x00AF2FBC, 0x52800021),
        (0x00AF3030, 0x00AF3034, 0x52800041),
    ):
        word = struct.unpack_from("<I", binary, file_offset_for_va(segments, index_pc, 4))[0]
        if word != expected_word:
            raise ValueError(f"event 37 returned-array index changed at {index_pc:#x}")
        if branch_target(binary, segments, store_pc) != 0x009465BC:
            raise ValueError(f"event 37 returned-array store changed at {store_pc:#x}")
    for read_pc, element_index in ((0x00AF2EAC, 0), (0x00AF2F0C, 2), (0x00AF2F8C, 3)):
        expected_offset = 0x20 + 4 * element_index
        isil_anchor(info, read_pc, f"ADD X0, X19, 0x{expected_offset:X}")
    for index_pc, store_pc, expected_word in (
        (0x00AF3240, 0x00AF3244, 0xD2800001),
        (0x00AF3280, 0x00AF3284, 0x52800021),
        (0x00AF32B8, 0x00AF32BC, 0x52800041),
    ):
        word = struct.unpack_from("<I", binary, file_offset_for_va(segments, index_pc, 4))[0]
        if word != expected_word:
            raise ValueError(f"event 35 returned-array index changed at {index_pc:#x}")
        if branch_target(binary, segments, store_pc) != 0x009465BC:
            raise ValueError(f"event 35 returned-array store changed at {store_pc:#x}")
    for read_pc, element_index in ((0x00AF30C8, 0), (0x00AF3174, 2), (0x00AF3254, 2)):
        expected_offset = 0x20 + 4 * element_index
        isil_anchor(info, read_pc, f"ADD X0, X19, 0x{expected_offset:X}") if read_pc != 0x00AF3174 else isil_anchor(info, read_pc, "LDUR W8, [X19 + 0x28]")

    event_reports["37"].update({
        "input_shape": ["root.ints['year']", 37, "person age", "partner person ID"],
        "intermediate_array": {
            "length": 5,
            "ordered_components": ["event0", "list[0].ToString()", "event1", "list[2].ToString()", "ieventt370"],
            "composition_call_va": "0xaf2f68",
            "composition_target_va": "0xe00eb4",
        },
        "returned_array": {
            "length": 3,
            "ordered_components": [
                "String.Concat(intermediate_array[0..4])",
                "name + list[3].ToString()",
                "ieventt371 + root.help['homename']",
            ],
            "renderer": "root.gethistoty1 forwards String[] order; name{ID} resolves through the native person table",
        },
        "assembly_sites": {
            "intermediate_string_array_concat": {"call_site_va": "0xaf2f68", "target_va": "0xe00eb4"},
            "returned_array_stores": [
                {"index": 0, "index_instruction_va": "0xaf2f78", "store_call_va": "0xaf2f7c"},
                {"index": 1, "index_instruction_va": "0xaf2fb8", "store_call_va": "0xaf2fbc"},
                {"index": 2, "index_instruction_va": "0xaf3030", "store_call_va": "0xaf3034"},
            ],
            "payload_reads": [
                {"index": 0, "instruction_va": "0xaf2eac", "role": "stored event year"},
                {"index": 2, "instruction_va": "0xaf2f0c", "role": "person age at the event"},
                {"index": 3, "instruction_va": "0xaf2f8c", "role": "partner person ID"},
            ],
        },
        "basis": "hash-pinned ARM64 dispatch and branch instructions, metadata StringLiteral handles, resource TextAsset, person.addhistory and root.doevent writes",
    })
    event_reports["35"].update({
        "input_shape": ["root.ints['year']", 35, "partner person ID"],
        "intermediate_array": {
            "length": 6,
            "ordered_components": [
                "event0",
                "list[0].ToString()",
                "event1",
                "eventt340",
                "root.helps.re['fami' + person[list[2]].fami.ToString()]",
                "de",
            ],
            "composition_call_va": "0xaf3230",
            "composition_target_va": "0xe00eb4",
            "family_lookup": {
                "partner_person_id_read_va": "0xaf3174",
                "person_fami_field_offset": "0x94",
                "person_fami_to_string_va": "0xaf31ac",
                "fami_marker_key_va": "0xaf31bc",
                "dynamic_key_concat_va": "0xaf31c4",
                "dynamic_key_concat_target_va": "0xdf466c",
                "dictionary_lookup_va": "0xaf31dc",
                "dictionary_lookup_target_va": "0xcc027c",
                "validated_family_resource_keys": [f"fami{code}" for code in (0, 1, 2, 3, 4, 5, 6, 7, 10, 12, 16, 17)],
            },
        },
        "returned_array": {
            "length": 3,
            "ordered_components": [
                "String.Concat(intermediate_array[0..5])",
                "name + list[2].ToString()",
                "ieventt350",
            ],
            "renderer": "root.gethistoty1 forwards String[] order; name{ID} resolves through the native person table",
        },
        "assembly_sites": {
            "returned_array_stores": [
                {"index": 0, "index_instruction_va": "0xaf3240", "store_call_va": "0xaf3244"},
                {"index": 1, "index_instruction_va": "0xaf3280", "store_call_va": "0xaf3284"},
                {"index": 2, "index_instruction_va": "0xaf32b8", "store_call_va": "0xaf32bc"},
            ],
            "payload_reads": [
                {"index": 0, "instruction_va": "0xaf30c8", "role": "stored event year"},
                {"index": 2, "instruction_va": "0xaf3174", "role": "partner person ID for fami lookup"},
                {"index": 2, "instruction_va": "0xaf3254", "role": "partner person ID for name token"},
            ],
        },
        "basis": "hash-pinned ARM64 dispatch, dynamic fami field-to-key conversion and dictionary lookup, localized family resource keys, String.Concat(String[]) call, output stores, and writer payload",
    })

    for event_id, spec in (
        (78, {
            "concat": (0x00AF8BBC, 0x00AF8BD0),
            "suffix": "ieventt782",
            "suffix_key_lookup": 0x00B00EEC,
            "family_lookup": 0x00AF8B68,
            "stores": ((0x00AF8BCC, 0x00AF8BD0, 0xD2800001),
                       (0x00AF8C0C, 0x00AF8C10, 0x52800021),
                       (0x00B00EF8, 0x00B00EFC, 0x52800041)),
            "reads": ((0x00AF8A8C, 0, "stored event year"),
                      (0x00AF8A0C, 2, "partner fami code"),
                      (0x00AF8BE0, 3, "partner person ID")),
        }),
        (79, {
            "concat": (0x00AFCCA8, 0x00AFCCBC),
            "suffix": "ieventt790",
            "suffix_key_lookup": 0x00B0106C,
            "family_lookup": 0x00AFCC54,
            "stores": ((0x00AFCCB8, 0x00AFCCBC, 0xD2800001),
                       (0x00AFCCF8, 0x00AFCCFC, 0x52800021),
                       (0x00B01078, 0x00B0107C, 0x52800041)),
            "reads": ((0x00AFCB78, 0, "stored event year"),
                      (0x00AFCAF8, 2, "partner fami code"),
                      (0x00AFCCCC, 3, "partner person ID")),
        }),
    ):
        for index_pc, store_pc, expected_word in spec["stores"]:
            word = struct.unpack_from("<I", binary, file_offset_for_va(segments, index_pc, 4))[0]
            if word != expected_word:
                raise ValueError(f"event {event_id} returned-array index changed at {index_pc:#x}")
            if branch_target(binary, segments, store_pc) != 0x009465BC:
                raise ValueError(f"event {event_id} returned-array store changed at {store_pc:#x}")
        if branch_target(binary, segments, spec["concat"][0]) != 0x00E00EB4:
            raise ValueError(f"event {event_id} intermediate-array concat target changed")
        if branch_target(binary, segments, spec["suffix_key_lookup"]) != 0x00CC027C:
            raise ValueError(f"event {event_id} suffix resource lookup target changed")
        event_reports[str(event_id)].update({
            "input_shape": ["root.ints['year']", event_id, "partner fami code", "partner person ID"],
            "intermediate_array": {
                "length": 6,
                "ordered_components": [
                    "event0", "list[0].ToString()", "event1", "eventt780",
                    "root.helps.re['fami' + list[2].ToString()]", "de",
                ],
                "composition_call_va": hex(spec["concat"][0]),
                "composition_target_va": "0xe00eb4",
                "family_code_input_index": 2,
                "family_lookup_call_va": hex(spec["family_lookup"]),
                "family_key_prefix": "fami",
            },
            "returned_array": {
                "length": 3,
                "ordered_components": [
                    "String.Concat(intermediate_array[0..5])",
                    "name + list[3].ToString()",
                    spec["suffix"],
                ],
                "renderer": "root.gethistoty1 forwards String[] order; name{ID} resolves through the native person table",
            },
            "assembly_sites": {
                "returned_array_stores": [
                    {"index": index, "index_instruction_va": hex(index_pc), "store_call_va": hex(store_pc)}
                    for index, (index_pc, store_pc, _) in enumerate(spec["stores"])
                ],
                "payload_reads": [
                    {"index": index, "instruction_va": hex(pc), "role": role}
                    for pc, index, role in spec["reads"]
                ],
            },
            "basis": "hash-pinned ARM64 dispatch, resource StringLiteral handles, family/name payload reads, dynamic key/token construction, String.Concat(String[]), suffix lookup, and three output stores",
        })

    event80_assembly = {
        "intermediate_concat": (0x00AFC0F0, 0x00E00EB4),
        "name_concat": (0x00AFC134, 0x00DF466C),
        "sect_name_lookup": (0x00AFC19C, 0x00B3CF6C),
        "sect_name_concat": (0x00AFC1AC, 0x00DF466C),
        "stores": (
            (0x00AFC100, 0x00AFC104, 0xD2800001),
            (0x00AFC140, 0x00AFC144, 0x52800021),
            (0x00AFC1B8, 0x00AFC1BC, 0x52800041),
        ),
        "reads": (
            (0x00AFC034, 0, "stored event year"),
            (0x00AFC094, 2, "person age at the event"),
            (0x00AFC114, 3, "partner person ID"),
        ),
        "intermediate_stores": (
            (0x00AFC024, 0, 0xD2800001),
            (0x00AFC048, 1, 0x52800021),
            (0x00AFC080, 2, 0x52800041),
            (0x00AFC0A8, 3, 0x52800061),
            (0x00AFC0E0, 4, 0x52800081),
        ),
    }
    for call_pc, expected_target in (
        event80_assembly["intermediate_concat"],
        event80_assembly["name_concat"],
        event80_assembly["sect_name_lookup"],
        event80_assembly["sect_name_concat"],
        *((store_pc, 0x009465BC) for _index_pc, store_pc, _word in event80_assembly["stores"]),
        *((index_pc + 4, 0x009465BC) for index_pc, _index, _word in event80_assembly["intermediate_stores"]),
    ):
        if branch_target(binary, segments, call_pc) != expected_target:
            raise ValueError(f"event 80 formatter call target changed at {call_pc:#x}")
    for index_pc, _store_pc, expected_word in event80_assembly["stores"]:
        if instruction_word(binary, segments, index_pc) != expected_word:
            raise ValueError(f"event 80 returned-array index changed at {index_pc:#x}")
    for index_pc, _index, expected_word in event80_assembly["intermediate_stores"]:
        if instruction_word(binary, segments, index_pc) != expected_word:
            raise ValueError(f"event 80 intermediate-array index changed at {index_pc:#x}")
    for pc, index, _role in event80_assembly["reads"]:
        offset = 0x20 + 4 * index
        isil_anchor(info, pc, f"ADD X0, X19, 0x{offset:X}")

    event80_writer_anchors = (
        "0x00BD6F08 CMP W9, 0x4E",
        "0x00BD72D4 MOVZ W1, 0x4",
        "0x00BD72D8 BL 0xA549C4",
        "0x00BD72B4 LDR W8, [X20 + 0x2C]",
        "0x00BD72C8 BL 0xCC027C",
        "0x00BD72CC LDR X21, [X31]",
        "0x00BD72F0 MOVZ W8, 0x50",
        "0x00BD72F4 STR W8, [X22 + 0x24]",
        "0x00BD7340 LDR W9, [X9 + 0x6C]",
        "0x00BD7344 STR W9, [X22 + 0x28]",
        "0x00BD735C LDR W8, [X20 + 0x24]",
        "0x00BD7360 STR W8, [X22 + 0x2C]",
        "0x00BD7368 MOV X0, X21",
        "0x00BD736C MOV X1, X22",
        "0x00BD7374 BL 0xB452A4",
    )
    for anchor in event80_writer_anchors:
        if anchor not in root:
            raise ValueError(f"event 80 native writer anchor changed: {anchor}")
    if "public mydicstring helps; //Field offset: 0xB8" not in root_cs:
        raise ValueError("root.helps instance-field mapping changed")
    if ("Method: System.String get_Item(System.String i)" not in mydicstring
        or "0x00B3CF6C SUB X31, X31, 0x40" not in mydicstring
        or "0x00B3CFFC BL 0xCC027C" not in mydicstring):
        raise ValueError("homename mydicstring.get_Item implementation changed")
    if branch_target(binary, segments, 0x00BD7374) != 0x00B452A4:
        raise ValueError("event 80 writer no longer calls person.addhistory")
    if instruction_word(binary, segments, 0x00BD72F0) != 0x52800A08:
        raise ValueError("event 80 writer event ID is no longer 80")
    if instruction_word(binary, segments, 0x00BD7340) != 0xB9406D29:
        raise ValueError("event 80 writer age-field load changed")
    if instruction_word(binary, segments, 0x00BD735C) != 0xB9402688:
        raise ValueError("event 80 writer partner-ID load changed")
    event78_dispatch = 0x00BD6F08
    if instruction_word(binary, segments, event78_dispatch) != 0x7101393F:
        raise ValueError("event 80 writer is no longer under the event-78 doevent branch")

    writer_history = {
        "dispatch_case": 78,
        "method": "root.doevent(System.Int32[] temp)",
        "case_entry_va": "0x00BD6F00",
        "payload_array_length": 4,
        "recipient_person_id_input": "temp[3] (resolved before allocation; object retained in X21)",
        "payload_before_person_addhistory": ["year-prefixed by person.addhistory", 80, "recipient person age", "temp[1] partner person ID"],
        "payload_field_stores": [
            {"payload_index": 1, "value": 80, "instruction_va": "0x00BD72F4"},
            {"payload_index": 2, "value": "recipient person field +0x6C", "instruction_va": "0x00BD7344"},
            {"payload_index": 3, "value": "temp[1]", "instruction_va": "0x00BD7360"},
        ],
        "person_addhistory_call_va": "0x00BD7374",
        "person_addhistory_target_va": "0x00B452A4",
        "basis": "hash-pinned root.doevent Cpp2IL listing and ARM64 words; person.addhistory year-prefix behavior is pinned by native-person-history-year-analysis.json",
    }
    event_reports["80"].update({
        "input_shape": ["root.ints['year']", 80, "recipient person age", "partner person ID"],
        "writer_evidence": writer_history,
        "intermediate_array": {
            "length": 5,
            "ordered_components": [
                "event0", "list[0].ToString()", "event1", "list[2].ToString()", "ieventt800",
            ],
            "composition_call_va": "0xafc0f0",
            "composition_target_va": "0xe00eb4",
        },
        "returned_array": {
            "length": 3,
            "ordered_components": [
                "String.Concat(intermediate_array[0..4])",
                "name + list[3].ToString()",
                "ieventt801 + root.helps.re['homename']",
            ],
            "renderer": "root.gethistoty1 forwards String[] order; name{ID} resolves through the native person table",
        },
        "assembly_sites": {
            "intermediate_array_stores": [
                {"index": index, "index_instruction_va": hex(index_pc), "store_call_va": hex(index_pc + 4)}
                for index_pc, index, _word in event80_assembly["intermediate_stores"]
            ],
            "returned_array_stores": [
                {"index": index, "index_instruction_va": hex(index_pc), "store_call_va": hex(store_pc)}
                for index, (index_pc, store_pc, _word) in enumerate(event80_assembly["stores"])
            ],
            "payload_reads": [
                {"index": index, "instruction_va": hex(pc), "role": role}
                for pc, index, role in event80_assembly["reads"]
            ],
            "name_token_concat_call_va": hex(event80_assembly["name_concat"][0]),
            "sect_name_lookup": {
                "call_site_va": hex(event80_assembly["sect_name_lookup"][0]),
                "call_target_va": hex(event80_assembly["sect_name_lookup"][1]),
                "method": "mydicstring.get_Item(System.String)",
                "receiver_field": "root.helps (root instance field +0xB8)",
                "key": "homename",
            },
            "sect_name_concat_call_va": hex(event80_assembly["sect_name_concat"][0]),
        },
        "basis": "hash-pinned secondary dispatch entry, ARM64 array stores and helper targets, StringLiteral handles, resource TextAsset, event-78 root.doevent writer, and person.addhistory year mutation",
    })

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_RELATIONSHIP_PERSONAL_HISTORY_EVENT78_TRIGGER_SHARED_FAMILY7_EFFECTS_AND_EVENT80_HISTORY",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": hashes[str(UNITY)],
            "global_metadata_sha256": hashes[str(METADATA)],
        },
        "source_hashes": hashes,
        "events": event_reports,
        "event78_trigger": event78_trigger_report,
        "limitations": [
            "This static report proves events 35/37/78/79/80 output segment order, event 80's event-78 accepted-path writer payload, and the person.adday event-78 trigger/candidate gates; it does not establish exact on-screen line wrapping or persons_log/person.history binding.",
            "The tag-13 proposal threshold remains unresolved: the pinned adday CFG leaves METHOD_ENTRY as a reaching D9 definition at 0x00B18474, and the separate D9=0.1 load does not reach that selector.",
            "The event-78 family-7 neighbor scan now maps to the shared event-122/123 feel, history, defriends, and early-return code block. Exact global Unity Random state, original countdown/timeout choice, and controlled original-app output parity remain unresolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: relationship histories 35/37/78/79/80 and event-78 trigger/candidate flow; tag-13 D9 threshold remains explicitly unresolved")


if __name__ == "__main__":
    main()
