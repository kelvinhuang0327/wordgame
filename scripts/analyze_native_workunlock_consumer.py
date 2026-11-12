#!/usr/bin/env python3
"""Verify the shipped workunlock table's direct root.showcrect1 consumer."""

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
    u32,
)
from decode_native_calendar import metadata_literal  # noqa: E402

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
WORKUNLOCK_CLICK_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass197_1.txt"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-workunlock-consumer-analysis.json"
SHOWCRECT1_SLICE = PROJECT / ".research-cache/rea-focus/root-showcrect1.bin"
SHOWCRECT1_GHIDRA_EVIDENCE = PROJECT / "research/evidence/native-workunlock-showcrect1-ghidra-evidence.json"
SHOWCRECT1_SLICE_SHA256 = "3812451113c67e042045906ee940607808328f9346d34298ae25ad8e92716af3"
SHOWCRECT1_BODY_BYTES = 10912
SHOWCRECT10_START = 0x00BA9834
SHOWCRECT10_END = 0x00BAB1F8
SHOWCRECT10_BODY_BYTES = SHOWCRECT10_END - SHOWCRECT10_START
SHOWCRECT10_SLICE_SHA256 = "f51fafb861af3e0ba9e2601521ca0da5539e24483fe331bf8dad29e57030a767"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "workunlock_click_isil": "b33dad105eb0d994bc38176865ebec4b2cebe35d4518b7e1364b4799924b71f1",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

EXPECTED_WORKUNLOCK_WORDS = {
    0x00BA4350: 0xB875D928,  # load first Int32 in the workunlock pair
    0x00BA4354: 0xB90033E8,  # preserve the first Int32 for key construction
    0x00BA4364: 0xB875D929,  # load adjacent second Int32
    0x00BA4368: 0xB9002FE9,  # preserve the amount for UI text conversion
    0x00BA436C: 0x71001D1F,  # compare key code with 7
    0x00BA4370: 0x540003AD,  # B.LE to the g-prefix path
    0x00BA4374: 0x51002108,  # key codes above 7 subtract 8
    0x00BA43D4: 0x940ED462,  # stringify adjusted resource index (r path)
    0x00BA43DC: 0xF9400360,  # load r prefix
    0x00BA43E0: 0x1400001A,  # join prefix/index construction paths
    0x00BA443C: 0x940ED448,  # stringify resource index (g path)
    0x00BA4444: 0xF9400280,  # load g prefix
    0x00BA444C: 0x94094088,  # construct localized resource key
    0x00BA44A8: 0x9100B3E0,  # address of adjacent amount local
    0x00BA44B0: 0x940ED42B,  # stringify amount for UI construction
}

EXPECTED_BUILT_STATE_WORDS = {
    0x00BA46A0: 0xB0009668,  # load the work prefix for the built-state key
    0x00BA46A4: 0x91260108,  # address its StringLiteral cache slot
    0x00BA46A8: 0xF9400100,  # load work
    0x00BA46AC: 0xB0009628,  # load the build suffix for the built-state key
    0x00BA46B0: 0x91172108,  # address its StringLiteral cache slot
    0x00BA46B4: 0xF9400102,  # load build
    0x00BA46BC: 0x94097121,  # concatenate work + row index + build
    0x00BA46D0: 0x97FE5C8B,  # read the row-scoped Boolean
    0x00BA46DC: 0x34000368,  # branch on the Boolean to opposing visibility states
    0x00BA46E4: 0xB0009628,  # locate c0 in the true branch
    0x00BA46E8: 0x9119C108,
    0x00BA4710: 0x942D215D,  # activate c0 when true
    0x00BA471C: 0xB0009628,  # locate bt in the true branch
    0x00BA4720: 0x9113C108,
    0x00BA4740: 0x52800001,  # deactivate bt when true
    0x00BA474C: 0xB0009628,  # locate c0 in the false branch
    0x00BA4750: 0x9119C108,
    0x00BA4778: 0x942D2143,  # deactivate c0 when false
    0x00BA4784: 0xB0009628,  # locate bt in the false branch
    0x00BA4788: 0x9113C108,
    0x00BA47B0: 0x942D2135,  # activate bt when false
    0x00BA47C8: 0xB0009628,  # resolve the same bt child before binding its callback
    0x00BA47CC: 0x9113C108,
    0x00BA47D8: 0x942D51EF,  # find that bt child
    0x00BA47FC: 0x94023742,  # resolve its Button component
    0x00BA4814: 0x943653BA,  # set the row action's Selectable.interactable false during setup
    0x00BA4870: 0x942D6AC3,  # attach the row-index click callback to bt's onClick
}

WORKUNLOCK_SHOWCRECT1_LITERAL_SITES = {
    "row_path_prefix": (0x00BA45BC, 0x00BA45C0, 8, 0x01E6F340, "rect/content/block"),
    "row_text_suffix": (0x00BA45C8, 0x00BA45CC, 8, 0x01E59C98, "/bt/Text"),
    "build_key_prefix": (0x00BA46A0, 0x00BA46A4, 8, 0x01E71980, "work"),
    "build_key_suffix": (0x00BA46AC, 0x00BA46B0, 8, 0x01E695C8, "build"),
    "built_indicator_child": (0x00BA46E4, 0x00BA46E8, 8, 0x01E69670, "c0"),
    "row_action_child": (0x00BA471C, 0x00BA4720, 8, 0x01E694F0, "bt"),
    "callback_binding_child": (0x00BA47C8, 0x00BA47CC, 8, 0x01E694F0, "bt"),
}

WORKUNLOCK_SHOWCRECT10_LITERAL_SITES = {
    "row_container_path": (0x00BA9A94, 0x00BA9A98, 8, 0x01E6A058, "crect1/rect/content"),
    "work_key_prefix": (0x00BA9A9C, 0x00BA9AA0, 26, 0x01E71980, "work"),
    "build_key_suffix": (0x00BA9AA4, 0x00BA9AA8, 22, 0x01E695C8, "build"),
    "row_action_prefix": (0x00BA9C94, 0x00BA9C98, 8, 0x01E690D0, "block"),
    "row_action_suffix": (0x00BA9CA0, 0x00BA9CA4, 8, 0x01E59C90, "/bt"),
}

EXPECTED_WORKUNLOCK_UPDATER_WORDS = {
    0x00BA9A94: 0xB0009608,  # locate the crect1/rect/content hierarchy
    0x00BA9A98: 0x91016108,  # address its StringLiteral cache slot
    0x00BA9AB4: 0x942D3D38,  # Transform.Find(crect1/rect/content)
    0x00BA9AD4: 0xF9400340,  # load the work prefix for work{row}build
    0x00BA9AD8: 0xF94002C2,  # load the build suffix for work{row}build
    0x00BA9AE0: 0x94095C18,  # concatenate and read the row build flag
    0x00BA9B88: 0xF941BD08,  # load dns.workunlock at offset 0x378
    0x00BA9C00: 0xB877D928,  # load the resource code from the row pair
    0x00BA9C14: 0xB876D938,  # load the adjacent required amount
    0x00BA9C18: 0x71001D1F,  # resource code <= 7 selects grass; larger selects rock
    0x00BA9C1C: 0x5400014D,
    0x00BA9C20: 0x51002108,  # rock code subtracts 8 to form rockN
    0x00BA9C28: 0xF9406675,  # load the native float ledger
    0x00BA9C78: 0x1E620301,  # convert required integer amount to double
    0x00BA9C7C: 0x1E612000,  # compare native float balance with required amount
    0x00BA9C80: 0x54FFF765,  # enough balance continues through the cost-pair loop
    0x00BA9C94: 0x90009608,  # locate block prefix
    0x00BA9C98: 0x91034108,
    0x00BA9CA0: 0x90009588,  # locate /bt suffix
    0x00BA9CA4: 0x91324108,
    0x00BA9CB0: 0x94095BA4,  # construct block{row}/bt
    0x00BA9CC4: 0x942D3CB4,  # Transform.Find on the row action child
    0x00BA9CE8: 0x94022207,  # resolve the row action Selectable
    0x00BA9CF4: 0x6B1C02FF,  # compare processed pair count with row pair count
    0x00BA9CF8: 0x1A9FB7E1,  # set interactable iff all cost pairs passed
    0x00BA9D00: 0x94363E7F,  # Selectable.set_interactable
    0x00BCD2D0: 0x97FF7159,  # mainloop0 calls showcrect10
}

EXPECTED_LOCALIZATION_SHA256 = EXPECTED_HASHES["localization"]

EXPECTED_WORKUNLOCK_CLICK_WORDS = {
    0x00BED5C4: 0xF941BD08,  # load dns.workunlock
    0x00BED5CC: 0xB8810269,  # captured workunlock row index
    0x00BED63C: 0xB874D928,  # first Int32 in pair (resource code)
    0x00BED650: 0xB879D936,  # adjacent Int32 (debit amount)
    0x00BED654: 0x71001D1F,  # compare resource code with 7
    0x00BED658: 0x540001CD,  # B.LE to grass-key path
    0x00BED65C: 0x51002108,  # resource codes above 7 subtract 8 for rockN
    0x00BED6D4: 0x97FD3AAE,  # mydicfloat.get_Item
    0x00BED6D8: 0x1E6202C1,  # convert amount to double
    0x00BED6DC: 0x1E613800,  # subtract amount from balance
    0x00BED6EC: 0x97FD3AD2,  # mydicfloat.set_Item
    0x00BED74C: 0x97FD389D,  # mydicbool.set_Item
    0x00BED7A0: 0x97FD3C61,  # mydicint.set_Item: workNlv = 1
    0x00BED7A8: 0x7100091F,  # category index >= 2
    0x00BED7AC: 0x5400116B,  # skip extra writes below index 2
    0x00BED7B0: 0x7100191F,  # category index <= 6
    0x00BED7B4: 0x54003188,  # skip extra writes above index 6
    0x00BED808: 0x97FD3C47,  # mydicint.set_Item: workN1lv = 1
    0x00BED85C: 0x97FD3C32,  # mydicint.set_Item: workNtar0boss = -1
    0x00BED878: 0x97FED30C,  # root.showhouselv
    0x00BED8C4: 0x97FCF6B1,  # mydicint.get_Item: workN1lv
    0x00BED8C8: 0x51000402,  # subtract 1 for showworktar target
    0x00BED8D8: 0x97FEFDDF,  # root.showworktar
}

WORKUNLOCK_CLICK_LITERAL_SITES = {
    "rock": (0x00BED580, 0x00BED584, 28, 0x01E6F600, "rock"),
    "grass": (0x00BED588, 0x00BED58C, 24, 0x01E6C510, "grass"),
    "work": (0x00BED590, 0x00BED594, 23, 0x01E71980, "work"),
    "build": (0x00BED598, 0x00BED59C, 27, 0x01E695C8, "build"),
    "lv": (0x00BED778, 0x00BED77C, 8, 0x01E6DE38, "lv"),
    "1lv": (0x00BED7E0, 0x00BED7E4, 24, 0x01E5A470, "1lv"),
    "tar0boss": (0x00BED834, 0x00BED838, 8, 0x01E706D0, "tar0boss"),
}


def decode_usage_literal(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                         name: str, adrp_pc: int, add_pc: int, register: int,
                         expected_va: int, expected: str) -> dict:
    target = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    if target != expected_va:
        raise ValueError(f"{name} literal slot changed: expected {expected_va:#x}, got {target:#x}")
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, target, 8))[0]
    usage_kind = (handle & 0xE0000000) >> 29
    literal_index = (handle & 0x1FFFFFFF) >> 1
    if usage_kind != 5:
        raise ValueError(f"{name}: expected StringLiteral usage kind 5, got {usage_kind}")
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    if literal != expected:
        raise ValueError(f"{name}: expected {expected!r}, got {literal!r}")
    return {
        "global_slot_va": hex(target), "encoded_usage": hex(handle),
        "literal_index": literal_index, "literal": literal,
        "utf8_byte_length": byte_length, "metadata_data_index": data_index,
        "instructions": [hex(adrp_pc), hex(add_pc)],
    }


def branch_cond_target(word: int, pc: int) -> tuple[int, int]:
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"expected AArch64 B.cond at {pc:#x}, got {word:#010x}")
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return pc + (immediate << 2), word & 0xF


def branch_link_target(word: int, pc: int) -> int:
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"expected AArch64 BL at {pc:#x}, got {word:#010x}")
    immediate = word & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return pc + (immediate << 2)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def require_instructions(body: str, instructions: list[str]) -> None:
    missing = [instruction for instruction in instructions if instruction not in body]
    if missing:
        raise ValueError(f"root.showcrect1 workunlock flow changed: {missing}")


def require_ordered_isil(body: str, instructions: list[str], label: str) -> None:
    isil = body.split("ISIL:", 1)
    if len(isil) != 2:
        raise ValueError(f"{label}: Cpp2IL ISIL section is missing")
    lines = [line.strip() for line in isil[1].splitlines() if line.strip()]
    cursor = 0
    for instruction in instructions:
        try:
            cursor = lines.index(instruction, cursor) + 1
        except ValueError as exc:
            raise ValueError(f"{label}: ordered ISIL instruction missing: {instruction}") from exc


def main() -> None:
    if sha256(UNITY) != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework differs from the pinned build 1.368 target")
    if sha256(METADATA) != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat differs from the pinned build 1.368 target")

    source_paths = {
        "root_isil": ROOT_ISIL,
        "workunlock_click_isil": WORKUNLOCK_CLICK_ISIL,
        "dns_isil": DNS_ISIL,
        "root_cs": ROOT_CS,
        "dns_cs": DNS_CS,
        "localization": LOCALIZATION,
    }
    hashes = {name: sha256(path) for name, path in source_paths.items()}
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} hash changed: expected {expected}, got {hashes[name]}")

    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    dns_cs = DNS_CS.read_text(encoding="utf-8")
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    show = method_body(root_text, "System.Void showcrect1()")
    click_text = WORKUNLOCK_CLICK_ISIL.read_text(encoding="utf-8")
    click = method_body(click_text, "System.Void <showcrect1>b__15()")
    if "public static Int32[][] workunlock; //Field offset: 0x378" not in dns_cs:
        raise ValueError("dns.workunlock field declaration or offset changed")
    if "private void showcrect1() { }" not in root_cs:
        raise ValueError("Expected stripped root.showcrect1 declaration is missing")
    require_ordered_isil(show, [
        "778 Call String.Concat, X0, X1, X2",
        "784 Call mydicbool.get_Item, X0, X1",
        "788 JumpIfEqual {818}",
        "801 Move W1, 1",
        "803 Call GameObject.SetActive, X0, X1",
        "817 Move W1, 0",
        "832 Call GameObject.SetActive, X0, X1",
        "846 Move W1, 1",
        "848 Call GameObject.SetActive, X0, X1",
        "859 Call Transform.Find, X0, X1",
        "869 Call 0xC32504, X0",
        "876 Call Selectable.set_interactable, X0, X1",
        "893 Call UnityAction..ctor, X0, X1, X2",
        "899 Call UnityEvent.AddListener, X0, X1",
    ], "root.showcrect1 row-state presentation")
    for field_declaration in [
        "public mydicint ints; //Field offset: 0xA8",
        "public mydicbool flags; //Field offset: 0xC0",
        "public mydicfloat floats; //Field offset: 0xC8",
    ]:
        if field_declaration not in root_cs:
            raise ValueError(f"root native save-map field changed: {field_declaration}")

    require_instructions(show, [
        "0x00BA3BB4 ADD X0, X0, 0x378",
        "0x00BA4314 LDR X8, [X28]",
        "0x00BA4318 LDR X8, [X8 + 0xB8]",
        "0x00BA431C LDR X8, [X8 + 0x378]",
        "0x00BA4324 LDRSW X9, [X31 + 0x34]",
        "0x00BA4350 LDR W8, [X9, W21, SXTW]",
        "0x00BA4354 STR W8, [X31 + 0x30]",
        "0x00BA4364 LDR W9, [X9, W21, SXTW]",
        "0x00BA4368 STR W9, [X31 + 0x2C]",
        "0x00BA436C CMP W8, 0x7",
        "0x00BA4370 B.LE 0xBA43E4",
        "0x00BA4374 SUB W8, W8, 0x8",
        "0x00BA43D4 BL 0xF5955C",
        "0x00BA43DC LDR X0, [X27]",
        "0x00BA43E0 B 0xBA4448",
        "0x00BA443C BL 0xF5955C",
        "0x00BA4444 LDR X0, [X20]",
        "0x00BA444C BL 0xDF466C",
        "0x00BA44A8 ADD X0, X31, 0x2C",
        "0x00BA44B0 BL 0xF5955C",
        "0x00BA4268 STR W31, [X31 + 0x34]",
        "0x00BA4828 LDR W8, [X31 + 0x34]",
        "0x00BA482C STR W8, [X22 + 0x10]",
        "0x00BA4874 LDR W8, [X31 + 0x34]",
        "0x00BA4878 ADD W8, W8, 0x1",
        "0x00BA4880 CMP W8, 0x8",
        "0x00BA4884 B.LT 0xBA4270",
    ])

    require_instructions(click, [
        "0x00BED5C4 LDR X8, [X8 + 0x378]",
        "0x00BED5CC LDURSW X9, [X19 + 0x10]",
        "0x00BED63C LDR W8, [X9, W20, SXTW]",
        "0x00BED650 LDR W22, [X9, W25, SXTW]",
        "0x00BED654 CMP W8, 0x7",
        "0x00BED658 B.LE 0xBED690",
        "0x00BED65C SUB W8, W8, 0x8",
        "0x00BED6D4 BL 0xB3C18C",
        "0x00BED6D8 SCVTF D1, W22",
        "0x00BED6DC FSUB D0, D0, D1",
        "0x00BED6EC BL 0xB3C234",
        "0x00BED74C BL 0xB3B9C0",
        "0x00BED7A0 BL 0xB3C924",
        "0x00BED7A8 CMP W8, 0x2",
        "0x00BED7AC B.LT 0xBED9D8",
        "0x00BED7B0 CMP W8, 0x6",
        "0x00BED7B4 B.HI 0xBEDDE4",
        "0x00BED808 BL 0xB3C924",
        "0x00BED85C BL 0xB3C924",
        "0x00BED878 BL 0xBA24A8",
        "0x00BED8C4 BL 0xB2B388",
        "0x00BED8C8 SUB W2, W0, 0x1",
        "0x00BED8D8 BL 0xBAD054",
    ])

    static = json.loads(STATIC_DATA.read_text(encoding="utf-8"))
    table = static["nested_tables"]["workunlock"]
    rows = table["rows"]
    values = [row["values"] for row in rows]
    if table["native_field_offset"] != "0x378" or len(rows) != 8:
        raise ValueError("Recovered workunlock field layout changed")
    if any(len(row) != 2 or any(not isinstance(value, int) for value in row) for row in values):
        raise ValueError("workunlock rows are no longer two-integer pairs")
    expected_values = [[8, 100], [8, 1000], [8, 1000], [8, 1000], [8, 1000], [8, 1000], [8, 1000], [8, 100]]
    if values != expected_values:
        raise ValueError(f"workunlock static pairs changed: expected {expected_values}, got {values}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    show_slice = SHOWCRECT1_SLICE.read_bytes()
    if hashlib.sha256(show_slice).hexdigest() != SHOWCRECT1_SLICE_SHA256:
        raise ValueError("root.showcrect1 function slice differs from the pinned Ghidra input")
    show_offset = file_offset_for_va(segments, 0x00BA3944, SHOWCRECT1_BODY_BYTES)
    if binary[show_offset:show_offset + SHOWCRECT1_BODY_BYTES] != show_slice:
        raise ValueError("root.showcrect1 function slice no longer matches the shipped UnityFramework bytes")

    ghidra_evidence_bytes = SHOWCRECT1_GHIDRA_EVIDENCE.read_bytes()
    ghidra_evidence = json.loads(ghidra_evidence_bytes)
    ghidra_procedure = ghidra_evidence["normalized_result"]["procedure"]
    ghidra_pseudocode = ghidra_evidence["normalized_result"]["pseudocode"]
    if ghidra_evidence.get("operation") != "analyze_function":
        raise ValueError("Ghidra evidence is not a function analysis")
    if ghidra_evidence.get("subject", {}).get("digest", {}).get("sha256") != SHOWCRECT1_SLICE_SHA256:
        raise ValueError("Ghidra evidence is not tied to the pinned root.showcrect1 slice")
    if ghidra_procedure.get("address") != "0xba3944" or ghidra_procedure.get("body", {}).get("total_bytes") != SHOWCRECT1_BODY_BYTES:
        raise ValueError("Ghidra root.showcrect1 entry or body size changed")
    people_getter_call = "func_0x00b3c18c"
    if ghidra_pseudocode.count(people_getter_call) != 1:
        raise ValueError("Ghidra root.showcrect1 no longer has the expected single resolved float getter")
    getter_lines = ghidra_pseudocode.splitlines()
    getter_line_index = next(i for i, line in enumerate(getter_lines) if people_getter_call in line)
    getter_context = "\n".join(getter_lines[getter_line_index:getter_line_index + 6])
    conversion_context = "\n".join(getter_lines[getter_line_index:getter_line_index + 10])
    if "_DAT_01e6ef08" not in getter_context or "5000.0" not in conversion_context:
        raise ValueError("Ghidra float getter no longer resolves to the people display conversion")
    resource_keys = json.loads((PROJECT / "research/evidence/native-work-resource-keys.json").read_text(encoding="utf-8"))
    people_key = resource_keys["decoded_string_globals"]["people"]
    if people_key.get("global_va") != "0x1e6ef08" or people_key.get("literal") != "people":
        raise ValueError("people key mapping for the root.showcrect1 float read changed")
    raw_words = {
        address: u32(binary, file_offset_for_va(segments, address, 4))
        for address in EXPECTED_WORKUNLOCK_WORDS
    }
    for address, expected in EXPECTED_WORKUNLOCK_WORDS.items():
        if raw_words[address] != expected:
            raise ValueError(f"workunlock ARM64 word changed at {address:#x}: expected {expected:#010x}, got {raw_words[address]:#010x}")
    click_raw_words = {
        address: u32(binary, file_offset_for_va(segments, address, 4))
        for address in EXPECTED_WORKUNLOCK_CLICK_WORDS
    }
    for address, expected in EXPECTED_WORKUNLOCK_CLICK_WORDS.items():
        if click_raw_words[address] != expected:
            raise ValueError(f"workunlock click ARM64 word changed at {address:#x}: expected {expected:#010x}, got {click_raw_words[address]:#010x}")
    built_state_raw_words = {
        address: u32(binary, file_offset_for_va(segments, address, 4))
        for address in EXPECTED_BUILT_STATE_WORDS
    }
    for address, expected in EXPECTED_BUILT_STATE_WORDS.items():
        if built_state_raw_words[address] != expected:
            raise ValueError(f"workunlock row-state ARM64 word changed at {address:#x}: expected {expected:#010x}, got {built_state_raw_words[address]:#010x}")
    updater_offset = file_offset_for_va(segments, SHOWCRECT10_START, SHOWCRECT10_BODY_BYTES)
    updater_slice = binary[updater_offset:updater_offset + SHOWCRECT10_BODY_BYTES]
    updater_slice_sha256 = hashlib.sha256(updater_slice).hexdigest()
    if updater_slice_sha256 != SHOWCRECT10_SLICE_SHA256:
        raise ValueError(f"root.showcrect10 function slice changed: expected {SHOWCRECT10_SLICE_SHA256}, got {updater_slice_sha256}")
    updater_raw_words = {
        address: u32(binary, file_offset_for_va(segments, address, 4))
        for address in EXPECTED_WORKUNLOCK_UPDATER_WORDS
    }
    for address, expected in EXPECTED_WORKUNLOCK_UPDATER_WORDS.items():
        if updater_raw_words[address] != expected:
            raise ValueError(f"workunlock updater ARM64 word changed at {address:#x}: expected {expected:#010x}, got {updater_raw_words[address]:#010x}")
    branch_target, condition = branch_cond_target(raw_words[0x00BA4370], 0x00BA4370)
    if (branch_target, condition) != (0x00BA43E4, 13):
        raise ValueError(f"resource prefix branch changed: target={branch_target:#x}, condition={condition}")
    updater_balance_branch_target, updater_balance_condition = branch_cond_target(
        updater_raw_words[0x00BA9C80], 0x00BA9C80
    )
    if (updater_balance_branch_target, updater_balance_condition) != (0x00BA9B6C, 5):
        raise ValueError(
            "workunlock balance gate changed: "
            f"target={updater_balance_branch_target:#x}, condition={updater_balance_condition}"
        )
    updater_mainloop_target = branch_link_target(updater_raw_words[0x00BCD2D0], 0x00BCD2D0)
    if updater_mainloop_target != SHOWCRECT10_START:
        raise ValueError(f"mainloop0 updater call changed: expected {SHOWCRECT10_START:#x}, got {updater_mainloop_target:#x}")

    resource_prefixes = {
        "r": decode_usage_literal(binary, metadata, segments, "workunlock_r_prefix",
                                   0x00BA4240, 0x00BA4244, 27, 0x01E6F280, "r"),
        "g": decode_usage_literal(binary, metadata, segments, "workunlock_g_prefix",
                                   0x00BA4250, 0x00BA4254, 20, 0x01E6C1B0, "g"),
    }
    click_literals = {
        name: decode_usage_literal(binary, metadata, segments, f"workunlock_click_{name}", *site)
        for name, site in WORKUNLOCK_CLICK_LITERAL_SITES.items()
    }
    showcrect1_literals = {
        name: decode_usage_literal(binary, metadata, segments, f"workunlock_showcrect1_{name}", *site)
        for name, site in WORKUNLOCK_SHOWCRECT1_LITERAL_SITES.items()
    }
    showcrect10_literals = {
        name: decode_usage_literal(binary, metadata, segments, f"workunlock_showcrect10_{name}", *site)
        for name, site in WORKUNLOCK_SHOWCRECT10_LITERAL_SITES.items()
    }
    showcrect10_update = {
        "method": "root.showcrect10()",
        "entry": hex(SHOWCRECT10_START),
        "function_body_bytes": SHOWCRECT10_BODY_BYTES,
        "function_slice_sha256": SHOWCRECT10_SLICE_SHA256,
        "called_from_mainloop": {
            "method": "root.mainloop0()",
            "call_site": "0x00BCD2D0",
            "target": hex(updater_mainloop_target),
        },
        "row_state_key": "Reads work{row}build; built rows skip the purchase-action update.",
        "resource_gate": "For each dns.workunlock[row] pair, codes 0–7 build grassN and codes above 7 subtract 8 and build rockN. The float balance is compared with the required integer amount converted to double. B.PL advances to the next pair when balance is at least the amount; the final Selectable value is true only when every pair passed.",
        "shipped_rows": "Each shipped row contains one pair [8, amount], so the row bt is enabled when rock0 >= amount and disabled when rock0 < amount.",
        "same_action_path": "Transform.Find(crect1/rect/content), then block{row}/bt; this resolves to the same row action child whose matching callback is attached by root.showcrect1.",
        "selectable_setter": "0x00BA9D00 calls Selectable.set_interactable with the all-pairs-passed Boolean.",
        "balance_branch": {
            "instruction": "0x00BA9C80",
            "target": hex(updater_balance_branch_target),
            "condition": "PL",
            "meaning": "continue the resource-pair loop when the balance is at least the required amount",
        },
        "string_literals": showcrect10_literals,
        "raw_instruction_words": {hex(address): hex(word) for address, word in updater_raw_words.items()},
    }
    localization = json.loads(LOCALIZATION.read_text(encoding="utf-8"))
    if localization.get("r0") != "青玉":
        raise ValueError(f"localized r0 label changed: expected '青玉', got {localization.get('r0')!r}")

    displayed_requirements = []
    for row_index, (resource_code, amount) in enumerate(values):
        if resource_code <= 7:
            prefix, resource_index = "g", resource_code
        else:
            prefix, resource_index = "r", resource_code - 8
        localization_key = f"{prefix}{resource_index}"
        displayed_requirements.append({
            "row_index": row_index,
            "encoded_resource_code": resource_code,
            "resource_prefix": prefix,
            "resource_index": resource_index,
            "localization_key": localization_key,
            "localized_name": localization.get(localization_key),
            "displayed_amount": amount,
            "amount_is_converted_to_text": True,
        })

    clicked_rows = []
    for row_index, (resource_code, amount) in enumerate(values):
        if resource_code <= 7:
            material_key = f"grass{resource_code}"
        else:
            material_key = f"rock{resource_code - 8}"
        clicked_rows.append({
            "row_index": row_index,
            "charged_internal_key": material_key,
            "debit": amount,
            "build_flag_write": {"key": f"work{row_index}build", "value": True},
            "integer_writes": [
                {"key": f"work{row_index}lv", "value": 1},
                *([{"key": f"work{row_index}1lv", "value": 1},
                   {"key": f"work{row_index}tar0boss", "value": -1}]
                  if 2 <= row_index <= 6 else []),
            ],
            "refresh_calls": ["root.showhouselv"] + (["root.showworktar"] if 2 <= row_index <= 6 else []),
            "native_target_page": f"work{row_index}" if 2 <= row_index <= 6 else None,
        })

    ghidra_ui_setup = {
        "method": "root.showcrect1()",
        "entry": "0x00BA3944",
        "provider": ghidra_evidence.get("provider", {}).get("name"),
        "ghidra_evidence_id": ghidra_evidence.get("evidence_id"),
        "ghidra_evidence_sha256": hashlib.sha256(ghidra_evidence_bytes).hexdigest(),
        "function_slice_sha256": SHOWCRECT1_SLICE_SHA256,
        "function_body_bytes": SHOWCRECT1_BODY_BYTES,
        "resolved_float_getter_count": 1,
        "resolved_float_getter_global": people_key["global_va"],
        "resolved_float_getter_key": people_key["literal"],
        "display_conversion": "people / 5000, then integer formatting",
        "purchase_button_mapping": "row-indexed rect/content/block{row}/bt; the exact bt child receives the matching row callback",
        "interactable_setup": "The row action Selectable is set non-interactable at 0x00BA4814 before callback binding. root.mainloop0 calls root.showcrect10, which later updates the same row bt interactability from its native resource-pair balance checks.",
        "interpretation": "The Boolean key is directly decoded as work{row}build. True activates c0 and hides bt; false hides c0 and activates bt. The matching row callback is attached to bt, whose Selectable is initialized non-interactable. The mainloop updater then enables an unbuilt row only after all of that row's resource pairs pass the native balance comparison.",
    }

    target_page_linkage = {
        "status": "direct-index-link-proven-for-rows-2-through-6",
        "basis": "The click callback writes work{row}1lv=1 and work{row}tar0boss=-1, then forwards the unchanged row index to root.showworktar for rows 2–6.",
        "mapped_rows": [
            {"row_index": row, "native_work_type": row, "native_target_page": f"work{row}"}
            for row in range(2, 7)
        ],
        "unmapped_rows": [0, 1, 7],
        "physical_facility_names": "not recovered",
    }

    result = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "metadata_sha256": EXPECTED_METADATA_SHA256,
            "localization_sha256": EXPECTED_LOCALIZATION_SHA256,
        },
        "analysis": {
            "scope": "Hash-pinned static display and click-callback value-flow for dns.workunlock in root.showcrect1, plus the mainloop-driven root.showcrect10 purchase-button affordability updater; includes material-key construction, debit, native save-map writes, screen refresh calls, and exact-slice UI setup analysis. Complete downstream gameplay effects and controlled native runtime parity are not established.",
            "consumer": {
                "method": "root.showcrect1()",
                "entry": "0x00BA3944",
                "dns_singleton_field_offset": "0xB8",
                "workunlock_field_offset": "0x378",
                "field_resolution": "Cpp2IL dns declaration names Int32[][] workunlock at offset 0x378; ARM64 method instructions load the same offset through the root dns reference.",
            },
            "row_flow": {
                "outer_rows": 8,
                "loop": "The method initializes a row index to 0, stores the index at UI object offset +0x10, increments it, and loops while it is below 8.",
                "row_values": "For each row, the method bounds-checks the row and its element index, loads two adjacent Int32 values, branches on whether the first is <= 7, constructs a gN key on that branch, and subtracts 8 before constructing an rN key for values above 7. It converts the adjacent second Int32 to text in the same UI-row path.",
                "static_pairs": values,
                "resource_prefixes": resource_prefixes,
                "displayed_material_requirements": displayed_requirements,
                "displayed_amount_flow": {
                    "pair_value_storage": "stack + 0x2C",
                    "conversion_call": "0x00BA44B0 -> 0x00F5955C",
                    "meaning": "The second Int32 is converted to text for UI construction; this does not prove a transaction debit."
                },
                "built_state_presentation": {
                    "boolean_lookup": "The code concatenates verified StringLiterals work + row index + build, then reads mydicbool.get_Item using that exact work{row}build key.",
                    "true_state": "The row's c0 child is activated and its bt child is deactivated.",
                    "false_state": "The row's c0 child is deactivated and its bt child is activated.",
                    "child_names": "verified: c0 and bt",
                    "row_object_path": "rect/content/block{row}; the row text is found at /bt/Text",
                    "row_action_path": "rect/content/block{row}/bt; the matching row-index purchase callback is bound on this object",
                    "already_built_visibility": "verified: work{row}build=true hides bt and shows c0",
                "purchase_button_interactable_setup": "The bt Selectable is set false at 0x00BA4814 before its callback is attached; root.mainloop0 later calls the hash-pinned root.showcrect10 updater for the same row action.",
                "purchase_button_eligibility": "After the mainloop update, built rows are skipped and an unbuilt row is interactable only when every native workunlock resource-pair balance is at least its required amount. All eight shipped rows have one rock0 pair.",
                    "string_literals": showcrect1_literals,
                },
            },
            "purchase_callback": {
                "method": "root+<>c__DisplayClass197_1.<showcrect1>b__15()",
                "entry": "0x00BED3F4",
                "captured_row_index_field_offset": "0x10",
                "material_key_flow": "For each pair in dns.workunlock[row], codes 0–7 become grassN; codes above 7 subtract 8 and become rockN. The shipped code 8 therefore charges the internal root.floats key rock0.",
                "resource_debit": "root.floats[materialKey] = root.floats[materialKey] - amount",
                "native_save_map_fields": {"ints": "0xA8", "flags": "0xC0", "floats": "0xC8"},
                "writes": "Set flags.work{row}build=true and ints.work{row}lv=1. For row indices 2–6 only, also set ints.work{row}1lv=1 and ints.work{row}tar0boss=-1.",
                "refresh": "Call root.showhouselv(row); for rows 2–6, read ints.work{row}1lv, subtract 1, and call root.showworktar(row, result).",
                "target_page_linkage": target_page_linkage,
                "string_literals": click_literals,
                "direct_call_targets": {
                    "float_get_item": "0x00B3C18C",
                    "float_set_item": "0x00B3C234",
                    "bool_set_item": "0x00B3B9C0",
                    "int_set_item": "0x00B3C924",
                    "showhouselv": "0x00BA24A8",
                    "int_get_item": "0x00B2B388",
                    "showworktar": "0x00BAD054",
                },
                "rows": clicked_rows,
                "eligibility": "The click callback itself performs balance minus amount and writes the result without an observed balance comparison. Separately, root.mainloop0 calls root.showcrect10, which gates the same row bt by built state and all resource-pair balances; for all shipped rows, the UI requires rock0 >= cost. Directly invoking the callback can still bypass that UI gate.",
            },
            "ui_setup_evidence": ghidra_ui_setup,
            "native_action_interactability_update": showcrect10_update,
            "interpretation": "All eight dns.workunlock rows are displayed as a localized material and amount, and the matching row-index click callback debits the same code-decoded root float key and sets work{row}build plus work-level integers. For rows 2–6, the unchanged row index is also passed to root.showworktar after initializing that same work type's target-roster state; rows 0, 1 and 7 do not take this refresh branch. All shipped rows use r0 (localized 青玉), internally charged as rock0, for 100 or 1000. The UI setup disables bt before binding, then root.mainloop0 calls root.showcrect10 to enable only unbuilt rows whose balance covers every resource pair. The callback itself still writes in-memory native maps without an affordability check; disk-save timing, physical facility names and downstream production effects remain unverified.",
        },
        "evidence": {
            "source_hashes": hashes,
            "static_table": "research/evidence/recovered-static-game-data.json",
            "table_field_offset": table["native_field_offset"],
            "table_values": values,
            "displayed_material_requirements": displayed_requirements,
            "workunlock_click_rows": clicked_rows,
            "localized_r0": localization["r0"],
            "resource_prefix_usage_literals": resource_prefixes,
            "click_prefix_usage_literals": click_literals,
            "showcrect1_row_state_literals": showcrect1_literals,
            "showcrect10_interactability_literals": showcrect10_literals,
            "ghidra_ui_setup": ghidra_ui_setup,
            "showcrect10_slice_sha256": SHOWCRECT10_SLICE_SHA256,
            "showcrect10_raw_instruction_words": {hex(address): hex(word) for address, word in updater_raw_words.items()},
            "raw_instruction_words": {hex(address): hex(word) for address, word in raw_words.items()},
            "built_state_raw_instruction_words": {hex(address): hex(word) for address, word in built_state_raw_words.items()},
            "click_raw_instruction_words": {hex(address): hex(word) for address, word in click_raw_words.items()},
            "instruction_addresses": [
                "0x00BA3BB4", "0x00BA4314", "0x00BA4318", "0x00BA431C",
                "0x00BA4324", "0x00BA4350", "0x00BA4364", "0x00BA436C",
                "0x00BA4370", "0x00BA4374", "0x00BA4240", "0x00BA4244",
                "0x00BA4250", "0x00BA4254", "0x00BA43D4", "0x00BA43DC",
                "0x00BA443C", "0x00BA4444", "0x00BA444C", "0x00BA44A8",
                "0x00BA44B0", "0x00BA4268", "0x00BA4828", "0x00BA482C",
                "0x00BA4874", "0x00BA4878", "0x00BA4880", "0x00BA4884",
            ],
            "click_instruction_addresses": [hex(address) for address in EXPECTED_WORKUNLOCK_CLICK_WORDS],
        },
        "limitations": [
            "The hash-pinned static updater resolves final button eligibility and affordability, but no controlled original-app interaction trace verifies the observed native runtime state transition or click result in a live session.",
            "Rows 2–6 are linked by same-index state writes and root.showworktar refreshes to native W2–W6 target pages. Their physical facility names remain unresolved; rows 0, 1 and 7 have no recovered target-page linkage or displayed names.",
            "The callback writes native root maps in memory; this analysis does not establish disk persistence timing or every post-unlock production effect.",
            "No controlled original-app input/output comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "consumer": result["analysis"]["consumer"],
        "rows": len(rows),
        "pairs": values,
        "ui_setup_evidence": ghidra_ui_setup,
        "confidence": "hash-pinned shipped ARM64, metadata, localization, exact Ghidra function slice and recovered table data",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
