#!/usr/bin/env python3
"""Pin native work-count handlers and capacity gates for the 1.368 build."""

from __future__ import annotations

import json
import struct
from pathlib import Path

from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
from decode_native_work_resource_keys import decode_literal
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sha256,
    u32,
)


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-work-count-controls-code-evidence.json"
REA_B1 = PROJECT / "research/evidence/native-work-count-controls-rea-evidence.json"
REA_HANDLERS = PROJECT / "research/evidence/native-work-showwork-adjusters-rea-evidence.json"
REA_B2_CLI_RECHECK = PROJECT / "research/evidence/native-work-count-controls-rea-cli-recheck-20261028.json"
B1_SLICE = PROJECT / ".research-cache/rea-focus/root.showwork-b1.bin"
B2_SLICE = PROJECT / ".research-cache/rea-focus/root.showwork-b2.bin"
B4_SLICE = PROJECT / ".research-cache/rea-focus/root.showwork-b4.bin"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
B4_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass210_0.txt"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
MYDICINT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"

EXPECTED_B1_SLICE_SHA256 = "31dbce86381a30cf2574a34bdd818edd25d32ae7ae6d479ce60e8b57b6403b07"
EXPECTED_B2_SLICE_SHA256 = "1335415783a1e39e3a0f0e7544b7fe57eae5c33c0c870c76a392824d1166297e"
EXPECTED_B4_SLICE_SHA256 = "bbb3924fe0759b46e7945da2f39720979980892faf13c695f2d8de6de72f37fb"
EXPECTED_CXIANZHIWAIMEN_SHA256 = "ee30ac7a36eb6d46c177f648e8dc7d23a352267e6efa2ae317f718dccfcf552f"
EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_B4_ISIL_SHA256 = "c775147bab7858cd6eadab0e213b1148a8f4a6398193a3f914c667b32fc3a5de"
EXPECTED_DNS_ISIL_SHA256 = "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28"
EXPECTED_MYDICINT_ISIL_SHA256 = "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989"
B1_START = 0x00BEE6CC
B1_END = 0x00BEE988
B2_START = 0x00BEE988
B2_END = 0x00BEED18
B4_START = 0x00BEED18
B4_END = 0x00BEF244
W_PREFIX_VA = 0x01E71818
CAPACITY_HELPER_START = 0x00BA2320
CAPACITY_HELPER_END = 0x00BA24A8
HOUSELVUP_INIT_START = 0x00B30EC4
HOUSELVUP_INIT_END = 0x00B30EDC
HOUSELVUP = 30
OFFICECOST_START = 0x00B2C414
OFFICECOST_END = 0x00B2C478
HOUSECOST_START = 0x00B2C3BC
HOUSECOST_END = 0x00B2C414
TARGET_SLOT_MAX = 9
SHOWWORK_SIGNATURE = "System.Void showwork(System.Int32 num)"
SHOWWORKTAR_SIGNATURE = "System.Void showworktar(System.Int32 num, System.Int32 tar)"
SHOWWORK_START = 0x00BA77DC
SHOWWORK_END = 0x00BA8E18
SHOWWORKTAR_START = 0x00BAD054

SHOWWORK_SLOT_WORDS = {
    # `showwork` builds work{num}1lv, then reads its count and initializes i=0.
    0x00BA8D34: 0xB0009657,  # ADRP X23, work literal page
    0x00BA8D38: 0x912602F7,  # ADD X23, X23, #0x980 -> work
    0x00BA8D50: 0x94095F7C,  # BL String.Concat(work, num, 1lv)
    0x00BA8D64: 0x97FE0989,  # BL dictionary get_Item(work{num}1lv)
    0x00BA8D68: 0xF100041F,  # CMP X0, #1
    0x00BA8D6C: 0x5400046B,  # B.LT loop exit
    0x00BA8D9C: 0x52800016,  # MOVZ W22, #0 (slot index)
    0x00BA8DA8: 0x97FE0978,  # BL dictionary get_Item(work{num}1lv)
    0x00BA8DAC: 0xEB36C01F,  # CMP X0, W22, SXTW
    0x00BA8DB0: 0x5400024D,  # B.LE loop exit
    0x00BA8DB4: 0xB9400281,  # LDR W1, [X20] (num)
    0x00BA8DBC: 0xAA1603E2,  # MOV X2, X22 (slot index)
    0x00BA8DC0: 0x940010A5,  # BL root.showworktar(num, slot)
    0x00BA8DC4: 0x110006D6,  # ADD W22, W22, #1
    0x00BA8DF0: 0xB5FFFD95,  # CBNZ X21, loop
}

CAPACITY_INSTRUCTION_WORDS = {
    # root.<showwork>b__2 calls root.cxianzhiwaimen before evaluating the gate.
    0x00BEEA38: 0x97FECE3A,
    # The per-category ceiling is work{num}lv * dns.houselvup; equality rejects.
    0x00BEEA90: 0x91260339,
    0x00BEEA98: 0x9138E35A,
    0x00BEEABC: 0x94084821,
    0x00BEEAEC: 0xB982A108,
    0x00BEEAF0: 0x9B087C08,
    0x00BEEAF4: 0xEB08029F,
    0x00BEEAF8: 0x5400016B,
    0x00BEEAFC: 0x1400007F,
    0x00BEEB14: 0xB982A108,
    0x00BEEB18: 0x9B087EA8,
    0x00BEEB1C: 0xEB08029F,
    0x00BEEB20: 0x54000ECA,
    # The refreshed aggregate pool must have at least one remaining slot.
    0x00BEEB38: 0x91336108,
    0x00BEEB48: 0xF100041F,
    0x00BEEB4C: 0x54000D6B,
    # Only after both gates pass does the callback increment w+num.
    0x00BEEB90: 0x91000402,
    0x00BEEBA0: 0x97FD3761,
}

OUTER_POOL_INSTRUCTION_WORDS = {
    # String-key loads for waimen, w2..w6, and the xianzhiwaimen destination.
    0x00BA23B0: 0x9121C108,
    0x00BA23D4: 0x9120C108,
    0x00BA23F4: 0x91210108,
    0x00BA2414: 0x91212108,
    0x00BA2434: 0x91214108,
    0x00BA2454: 0x91218108,
    0x00BA245C: 0x91336273,
    # (w2+w3)+(w4+w5), then waimen-w6, then subtract the work-count sum.
    0x00BA2470: 0x8B1702C8,
    0x00BA2474: 0x8B190309,
    0x00BA2478: 0x8B090108,
    0x00BA247C: 0xCB0002A9,
    0x00BA2480: 0xCB080122,
    0x00BA24A0: 0x17FE6921,
}

OFFICECOST_INSTRUCTION_WORDS = {
    0x00B2C414: 0x7100041F, 0x00B2C418: 0x540001CB,
    0x00B2C41C: 0x11000408, 0x00B2C420: 0x7100091F,
    0x00B2C424: 0x52800048, 0x00B2C428: 0x1A80D508,
    0x00B2C42C: 0x51000508, 0x00B2C430: 0xD2C80009,
    0x00B2C434: 0xF2E811E9, 0x00B2C438: 0x9E670120,
    0x00B2C43C: 0x1E609001, 0x00B2C440: 0x1E610800,
    0x00B2C444: 0x71000508, 0x00B2C448: 0x54FFFFC1,
    0x00B2C44C: 0x14000004, 0x00B2C450: 0xD2C80008,
    0x00B2C454: 0xF2E811E8, 0x00B2C458: 0x9E670100,
    0x00B2C45C: 0x1E780008, 0x00B2C460: 0xD2EFFE09,
    0x00B2C464: 0x9E670121, 0x00B2C468: 0x1E612000,
    0x00B2C46C: 0x52B00009, 0x00B2C470: 0x1A880120,
    0x00B2C474: 0xD65F03C0,
}

HOUSECOST_INSTRUCTION_WORDS = {
    0x00B2C3BC: 0x37F80280, 0x00B2C3C0: 0x7101901F,
    0x00B2C3C4: 0x52800C88, 0x00B2C3C8: 0x1A883008,
    0x00B2C3CC: 0x11000508, 0x00B2C3D0: 0x52800640,
    0x00B2C3D4: 0xB203E7E9, 0x00B2C3D8: 0xF2E7FEC9,
    0x00B2C3DC: 0x9E670120, 0x00B2C3E0: 0xD2EFFE09,
    0x00B2C3E4: 0x9E670121, 0x00B2C3E8: 0xD2F00009,
    0x00B2C3EC: 0x9E620002, 0x00B2C3F0: 0x1E600842,
    0x00B2C3F4: 0x9E78004A, 0x00B2C3F8: 0x1E612040,
    0x00B2C3FC: 0x9A8A0120, 0x00B2C400: 0x71000508,
    0x00B2C404: 0x54FFFF41, 0x00B2C408: 0xD65F03C0,
    0x00B2C40C: 0x52800640, 0x00B2C410: 0xD65F03C0,
}

TARGET_SLOT_ADD_INSTRUCTION_WORDS = {
    # housecost(10) is a constant route gate in this build; its result is tested against 299.
    0x00BEEDDC: 0xD2800001, 0x00BEEDE0: 0x97FFB7BD,
    0x00BEEDE4: 0xF94002C0,
    0x00BEEDE8: 0xB940E008,
    0x00BEEDEC: 0x34001F68,
    0x00BEEDF0: 0x52800140, 0x00BEEDF4: 0xD2800001,
    0x00BEEDF8: 0x97FCF571, 0x00BEEDFC: 0xF9400A68,
    0x00BEEE00: 0xF104AC1F, 0x00BEEE04: 0x54001F8D,
    # Main path reads rock0, subtracts officecost(current work{num}1lv), and writes the float back.
    0x00BEEE14: 0xB0009419, 0x00BEEE18: 0x91182339,
    0x00BEEE1C: 0xF9400321, 0x00BEEE28: 0x97FD34D9,
    0x00BEEE9C: 0xD2800001, 0x00BEEEA0: 0x97FCF55D,
    0x00BEEEA8: 0x1E620000, 0x00BEEEAC: 0x1E603900,
    0x00BEEEB8: 0x97FD34DF,
    # Increment work{num}1lv, stop exposing the plus control at nine, then refresh index count-1.
    0x00BEEF00: 0x91000402, 0x00BEEF10: 0x97FD3685,
    0x00BEEF54: 0xF100241F, 0x00BEEF58: 0x540001EB,
    0x00BEF138: 0x97FEF7C7,
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def pc_relative_branch_target(address: int, word: int) -> int:
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return address + (immediate << 2)


def rea_record(bundle: dict, operation: str, procedure: str) -> dict:
    for record in bundle.get("records", []):
        if (record.get("operation") == operation
                and record.get("parameters", {}).get("procedure", "").lower() == procedure.lower()):
            return record
    raise ValueError(f"missing REA {operation} evidence for {procedure}")


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    require(sha256(binary) == EXPECTED_UNITY_SHA256, "UnityFramework digest does not match the analyzed build")
    require(sha256(metadata) == EXPECTED_METADATA_SHA256, "global-metadata.dat digest does not match the analyzed build")

    segments = macho_segments(binary)
    root_isil_bytes = ROOT_ISIL.read_bytes()
    require(sha256(root_isil_bytes) == EXPECTED_ROOT_ISIL_SHA256,
            "Cpp2IL root method identity listing differs from the pinned target")
    root_isil = root_isil_bytes.decode("utf-8")
    b4_isil_bytes = B4_ISIL.read_bytes()
    require(sha256(b4_isil_bytes) == EXPECTED_B4_ISIL_SHA256,
            "Cpp2IL target-slot handler listing differs from the pinned target")
    b4_isil = b4_isil_bytes.decode("utf-8")
    b4_instructions = parse_isil_method(b4_isil, "System.Void <showwork>b__4()")
    b4_literals = scan_literal_references(binary, metadata, segments, b4_instructions)
    dns_isil_bytes = DNS_ISIL.read_bytes()
    require(sha256(dns_isil_bytes) == EXPECTED_DNS_ISIL_SHA256,
            "Cpp2IL dns method listing differs from the pinned target")
    dns_isil = dns_isil_bytes.decode("utf-8")
    mydicint_isil_bytes = MYDICINT_ISIL.read_bytes()
    require(sha256(mydicint_isil_bytes) == EXPECTED_MYDICINT_ISIL_SHA256,
            "Cpp2IL mydicint method listing differs from the pinned target")
    mydicint_isil = mydicint_isil_bytes.decode("utf-8")
    mydicint_get_item = parse_isil_method(mydicint_isil, "System.Int64 get_Item(System.String i)")
    require(mydicint_get_item[0][0] == 0x00B2B388,
            "mydicint.get_Item entry does not match the pinned key lookup")
    mydicint_get_item_by_pc = dict(mydicint_get_item)
    for address, expected in {
        0x00B2B3E8: "BL 0xCC0DE4",
        0x00B2B3EC: "CBZ W0, 0xB2B428",
        0x00B2B428: "MOVZ X0, 0x0",
        0x00B2B43C: "RET",
    }.items():
        require(mydicint_get_item_by_pc.get(address) == expected,
                f"mydicint missing-key fallback changed at {address:#x}")
    officecost_instructions = parse_isil_method(dns_isil, "System.Int32 officecost(System.Int32 lv)")
    housecost_instructions = parse_isil_method(dns_isil, "System.Int64 housecost(System.Int32 lv)")
    require(officecost_instructions[0][0] == OFFICECOST_START
            and officecost_instructions[-1][0] + 4 == OFFICECOST_END,
            "dns.officecost method identity changed")
    require(housecost_instructions[0][0] == HOUSECOST_START
            and housecost_instructions[-1][0] + 4 == HOUSECOST_END,
            "dns.housecost method identity changed")
    showwork_instructions = parse_isil_method(root_isil, SHOWWORK_SIGNATURE)
    showworktar_instructions = parse_isil_method(root_isil, SHOWWORKTAR_SIGNATURE)
    require(showwork_instructions[0][0] == SHOWWORK_START,
            "root.showwork entry no longer matches the pinned method listing")
    require(showworktar_instructions[0][0] == SHOWWORKTAR_START,
            "root.showworktar entry no longer matches the pinned method listing")
    require(showwork_instructions[-1][0] + 4 == SHOWWORK_END,
            "root.showwork end no longer matches the pinned method listing")
    showwork_slice_offset = file_offset_for_va(segments, SHOWWORK_START, SHOWWORK_END - SHOWWORK_START)
    showwork_slice = binary[showwork_slice_offset:showwork_slice_offset + SHOWWORK_END - SHOWWORK_START]
    showwork_slice_hash = sha256(showwork_slice)

    showwork_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in SHOWWORK_SLOT_WORDS
    }
    require(all(int(showwork_words[hex(address)], 16) == expected
                for address, expected in SHOWWORK_SLOT_WORDS.items()),
            "native showwork target-slot loop instruction changed")
    showwork_by_pc = dict(showwork_instructions)
    expected_showwork_isil = {
        0x00BA8D50: "BL 0xE00B40",
        0x00BA8D64: "BL 0xB2B388",
        0x00BA8D68: "CMP X0, 0x1",
        0x00BA8D6C: "B.LT 0xBA8DF8",
        0x00BA8DA8: "BL 0xB2B388",
        0x00BA8DAC: "CMP X0, W22, SXTW",
        0x00BA8DB0: "B.LE 0xBA8DF8",
        0x00BA8DBC: "MOV X2, X22",
        0x00BA8DC0: "BL 0xBAD054",
        0x00BA8DC4: "ADD W22, W22, 0x1",
        0x00BA8DF0: "CBNZ X21, 0xBA8DA0",
    }
    require(all(showwork_by_pc.get(address) == expected
                for address, expected in expected_showwork_isil.items()),
            "pinned root.showwork slot-loop control flow changed")
    require(branch_target(binary, segments, 0x00BA8D50) == 0x00E00B40,
            "root.showwork count-key String.Concat target changed")
    require(branch_target(binary, segments, 0x00BA8DC0) == SHOWWORKTAR_START,
            "root.showwork no longer calls root.showworktar at the slot-loop site")
    for address, expected_target in {
        0x00BA8D6C: 0x00BA8DF8,
        0x00BA8DB0: 0x00BA8DF8,
        0x00BA8DF0: 0x00BA8DA0,
    }.items():
        observed_target = pc_relative_branch_target(address, u32(binary, file_offset_for_va(segments, address, 4)))
        require(observed_target == expected_target,
                f"root.showwork target-slot branch changed at {address:#x}")

    showwork_literals = scan_literal_references(binary, metadata, segments, showwork_instructions)
    work_slot_literal_sites = {
        (item["name"], tuple(int(site, 16) for site in item["reference_instructions"]))
        for item in showwork_literals
        if item["name"] in {"work", "1lv"}
    }
    expected_work_slot_literal_sites = {
        ("work", (0x00BA8D34, 0x00BA8D38)),
        ("1lv", (0x00BA8D40, 0x00BA8D44)),
    }
    require(expected_work_slot_literal_sites <= work_slot_literal_sites,
            "root.showwork no longer builds the native work{num}1lv target-slot key")
    work_level_literal_sites = {
        (item["name"], tuple(int(site, 16) for site in item["reference_instructions"]))
        for item in showwork_literals
        if item["name"] in {"lv"}
    }
    expected_work_level_literal_sites = {
        ("lv", (0x00BA7A58, 0x00BA7A5C)),
        ("lv", (0x00BA7E5C, 0x00BA7E60)),
    }
    require(expected_work_level_literal_sites <= work_level_literal_sites,
            "root.showwork work-level references changed")

    slices = {
        "decrement": (B1_START, B1_END, B1_SLICE, EXPECTED_B1_SLICE_SHA256),
        "increment": (B2_START, B2_END, B2_SLICE, EXPECTED_B2_SLICE_SHA256),
        "other_showwork_callback": (B4_START, B4_END, B4_SLICE, EXPECTED_B4_SLICE_SHA256),
    }
    slice_hashes: dict[str, str] = {}
    for name, (start, end, path, expected_hash) in slices.items():
        offset = file_offset_for_va(segments, start, end - start)
        source_slice = binary[offset:offset + (end - start)]
        require(sha256(source_slice) == expected_hash, f"{name} slice does not match the pinned UnityFramework bytes")
        require(path.exists() and path.read_bytes() == source_slice, f"{name} analysis slice differs from the shipped bytes")
        slice_hashes[name] = expected_hash

    w_prefix = decode_literal(binary, metadata, segments, "work_count_prefix", W_PREFIX_VA)
    require(w_prefix["literal"] == "w", "the work-count key prefix must decode to the exact native string 'w'")

    capacity_literals = {
        name: decode_literal(binary, metadata, segments, name, address)
        for name, address in {
            "waimen": 0x01E71870,
            "work_prefix": 0x01E71980,
            "work_level_suffix": 0x01E6DE38,
            "xianzhiwaimen": 0x01E71CD8,
        }.items()
    }
    capacity_expected_literals = {
        "waimen": "waimen",
        "work_prefix": "work",
        "work_level_suffix": "lv",
        "xianzhiwaimen": "xianzhiwaimen",
    }
    require({key: item["literal"] for key, item in capacity_literals.items()} == capacity_expected_literals,
            "outer-work capacity string literals changed")

    helper_offset = file_offset_for_va(segments, CAPACITY_HELPER_START, CAPACITY_HELPER_END - CAPACITY_HELPER_START)
    helper_bytes = binary[helper_offset:helper_offset + CAPACITY_HELPER_END - CAPACITY_HELPER_START]
    require(sha256(helper_bytes) == EXPECTED_CXIANZHIWAIMEN_SHA256,
            "cxianzhiwaimen raw ARM64 slice does not match the pinned helper")
    capacity_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in CAPACITY_INSTRUCTION_WORDS
    }
    require(all(int(capacity_words[hex(address)], 16) == expected
                for address, expected in CAPACITY_INSTRUCTION_WORDS.items()),
            "native w2 increment capacity-gate instruction changed")
    outer_pool_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in OUTER_POOL_INSTRUCTION_WORDS
    }
    require(all(int(outer_pool_words[hex(address)], 16) == expected
                for address, expected in OUTER_POOL_INSTRUCTION_WORDS.items()),
            "cxianzhiwaimen count-sum instruction changed")
    houselvup_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in (0x00B30EC8, 0x00B30ED8)
    }
    require(houselvup_words == {"0xb30ec8": "0x528003ca", "0xb30ed8": "0xb902a10a"},
            "dns.houselvup initializer is no longer the immediate value 30 at offset +0x2a0")

    officecost_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in OFFICECOST_INSTRUCTION_WORDS
    }
    require(all(int(officecost_words[hex(address)], 16) == expected
                for address, expected in OFFICECOST_INSTRUCTION_WORDS.items()),
            "dns.officecost ARM64 instructions changed")
    housecost_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in HOUSECOST_INSTRUCTION_WORDS
    }
    require(all(int(housecost_words[hex(address)], 16) == expected
                for address, expected in HOUSECOST_INSTRUCTION_WORDS.items()),
            "dns.housecost ARM64 instructions changed")
    target_slot_add_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in TARGET_SLOT_ADD_INSTRUCTION_WORDS
    }
    require(all(int(target_slot_add_words[hex(address)], 16) == expected
                for address, expected in TARGET_SLOT_ADD_INSTRUCTION_WORDS.items()),
            "root.<showwork>b__4 cost, increment, or nine-slot gate changed")
    require(branch_target(binary, segments, 0x00BEEDF8) == 0x00B2C3BC
            and branch_target(binary, segments, 0x00BEF1E4) == 0x00B2C3BC,
            "target-slot housecost(10) call target changed")
    require(branch_target(binary, segments, 0x00BEEEA0) == OFFICECOST_START,
            "target-slot callback no longer calls dns.officecost")
    require(pc_relative_branch_target(0x00BEEE04, u32(binary, file_offset_for_va(segments, 0x00BEEE04, 4)))
            == 0x00BEF1F4,
            "target-slot housecost threshold branch changed")
    require(pc_relative_branch_target(0x00BEEF58, u32(binary, file_offset_for_va(segments, 0x00BEEF58, 4)))
            == 0x00BEEF94,
            "target-slot plus-button cap branch changed")

    expected_b4_literals = {
        ("work", (0x00BEED54, 0x00BEED58)),
        ("1lv", (0x00BEED84, 0x00BEED88)),
        ("rock0", (0x00BEED78, 0x00BEED7C)),
        ("work", (0x00BEEE4C, 0x00BEEE50)),
        ("1lv", (0x00BEEE58, 0x00BEEE5C)),
        ("rock0", (0x00BEEE14, 0x00BEEE18)),
        ("rock0", (0x00BEF200, 0x00BEF204)),
    }
    actual_b4_literals = {
        (item["name"], tuple(int(site, 16) for site in item["reference_instructions"]))
        for item in b4_literals
        if item["name"] in {"work", "1lv", "rock0"}
    }
    require(expected_b4_literals <= actual_b4_literals,
            "target-slot callback no longer uses the work{num}1lv and rock0 keys")

    officecost_by_pc = dict(officecost_instructions)
    require("FMOV D1, 2.0000000001164153" in officecost_by_pc.values(),
            "dns.officecost multiplier no longer matches the pinned instruction listing")
    officecost_base_bits = (0x408F0000 << 32) | 0x4000
    officecost_base = struct.unpack("<d", struct.pack("<Q", officecost_base_bits))[0]
    officecost_multiplier = 2.0000000001164153
    officecost_values = []
    for current_slots in range(TARGET_SLOT_MAX):
        amount = officecost_base
        for _ in range(max(0, current_slots)):
            amount *= officecost_multiplier
        officecost_values.append(int(amount))
    require(officecost_values == [992, 1984, 3968, 7936, 15872, 31744, 63488, 126976, 253952],
            "dns.officecost truncation results changed for the nine supported slot counts")

    # dns.housecost performs min(lv, 100)+1 multiply/truncate iterations.
    housecost_multiplier_bits = 0x3FF6666666666666
    housecost_multiplier = struct.unpack("<d", struct.pack("<Q", housecost_multiplier_bits))[0]
    housecost_10 = 50
    for _ in range(11):
        housecost_10 = int(float(housecost_10) * housecost_multiplier)
    require(housecost_10 == 2000 and housecost_10 > 299,
            "dns.housecost(10) no longer selects the normal target-slot charge path")
    officecost_offset = file_offset_for_va(segments, OFFICECOST_START, OFFICECOST_END - OFFICECOST_START)
    officecost_slice_hash = sha256(binary[officecost_offset:officecost_offset + OFFICECOST_END - OFFICECOST_START])
    housecost_offset = file_offset_for_va(segments, HOUSECOST_START, HOUSECOST_END - HOUSECOST_START)
    housecost_slice_hash = sha256(binary[housecost_offset:housecost_offset + HOUSECOST_END - HOUSECOST_START])

    b1_bundle = json.loads(REA_B1.read_text())
    b1 = rea_record(b1_bundle, "read_function_instructions", "0x00BEE6CC")
    require(b1.get("evidence_id") == "ev_b1778a4a83efb72504e80ea2e2d340cef3d4a7709a78b35e6c917db51f598654",
            "unexpected b1 Ghidra instruction evidence id")
    require(b1.get("subject", {}).get("digest", {}).get("sha256") == EXPECTED_B1_SLICE_SHA256,
            "b1 Ghidra evidence is not bound to the extracted shipped bytes")
    instructions = set(b1.get("normalized_result", {}).get("instructions", []))
    b1_checks = [
        "0xbee76c: adrp x23, 0x1e71000",
        "0xbee770: add x23, x23, #0x818",
        "0xbee780: bl 0x00f5955c",
        "0xbee790: bl 0x00df466c",
        "0xbee7a4: bl 0x00b2b388",
        "0xbee7a8: cmp x0, #0x1",
        "0xbee7ac: b.lt 0x00bee968",
        "0xbee7f0: sub x2, x0, #0x1",
        "0xbee800: bl 0x00b3c924",
    ]
    require(all(line in instructions for line in b1_checks), "b1 no longer matches the pinned decrement instruction path")

    handlers = json.loads(REA_HANDLERS.read_text())
    b2 = rea_record(handlers, "analyze_function", "0xBEE988")
    b4 = rea_record(handlers, "analyze_function", "0xBEED18")
    b2_pseudocode = b2.get("normalized_result", {}).get("pseudocode", "")
    b4_pseudocode = b4.get("normalized_result", {}).get("pseudocode", "")
    require(b2.get("subject", {}).get("digest", {}).get("sha256") == EXPECTED_B2_SLICE_SHA256,
            "b2 REA analysis is not bound to the pinned shipped bytes")
    require("_DAT_01e71818" in b2_pseudocode and "lVar5 + 1" in b2_pseudocode
            and "func_0x00ba2320" in b2_pseudocode and "func_0x00b3c924" in b2_pseudocode,
            "b2 must construct the native w+num key, refresh the outer-count calculation, and increment it")
    b2_cli = json.loads(REA_B2_CLI_RECHECK.read_text())
    b2_cli_pseudocode = b2_cli.get("normalized_result", "")
    require(b2_cli.get("evidence_id") == "ev_366e6c561936e102863032ab93588ef92dc9ca2a8dde6684aceb4e4a1fe6af6b"
            and b2_cli.get("provider", {}).get("version") == "12.1.4"
            and b2_cli.get("subject", {}).get("digest", {}).get("sha256") == EXPECTED_B2_SLICE_SHA256
            and b2_cli.get("analysis_profile", {}).get("parameters", {}).get("entry_point") == "0xbee988",
            "the direct REA CLI recheck must remain bound to the exact b2 slice and entry point")
    require("func_0x00ba2320" in b2_cli_pseudocode and "lVar5 + 1" in b2_cli_pseudocode
            and "func_0x00b3c924" in b2_cli_pseudocode,
            "the direct REA CLI pseudocode no longer confirms the native count increment path")
    require(b4.get("subject", {}).get("digest", {}).get("sha256") == EXPECTED_B4_SLICE_SHA256,
            "b4 REA analysis is not bound to the pinned shipped bytes")
    require("_DAT_01e71818" not in b4_pseudocode and "func_0x00b2c414" in b4_pseudocode,
            "b4 is not the generic w+num decrement callback")

    evidence = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "metadata_sha256": EXPECTED_METADATA_SHA256,
            "mydicint_isil_sha256": EXPECTED_MYDICINT_ISIL_SHA256,
        },
        "missing_integer_key": {
            "managed_getter": "mydicint.get_Item(System.String)",
            "entry_address": "0x00B2B388",
            "lookup_call_instruction": "0x00B2B3E8",
            "missing_key_branch_instruction": "0x00B2B3EC",
            "default_value_instruction": "0x00B2B428",
            "default_value": 0,
            "return_instruction": "0x00B2B43C",
            "semantics": "An absent key in an initialized native integer map reads as zero; a missing w2 key can be incremented from zero and materialized by the native callback.",
        },
        "key_prefix": {
            **w_prefix,
            "meaning": "The native work-count callbacks append the selected integer category to this exact literal.",
            "w2_binding": "num=2 produces the same literal key w2 read by cw2speed.",
        },
        "target_slot_iteration": {
            "method": "root.showwork(System.Int32 num)",
            "entry_address": hex(SHOWWORK_START),
            "end_exclusive": hex(SHOWWORK_END),
            "unityframework_slice_sha256": showwork_slice_hash,
            "cpp2il_root_sha256": EXPECTED_ROOT_ISIL_SHA256,
            "count_key_pattern": "work{num}1lv",
            "count_key_literal_sites": [
                {"literal": name, "reference_instructions": [hex(pc) for pc in sites]}
                for name, sites in sorted(expected_work_slot_literal_sites, key=lambda entry: (entry[1][0], entry[0]))
            ],
            "loop": {
                "count_lookup_instructions": [hex(0x00BA8D64), hex(0x00BA8DA8)],
                "index_initialization_instruction": hex(0x00BA8D9C),
                "index_initial_value": 0,
                "bound_compare_instruction": hex(0x00BA8DAC),
                "loop_exit_instruction": hex(0x00BA8DB0),
                "condition": "index < ints.work{num}1lv",
                "showworktar_call_instruction": hex(0x00BA8DC0),
                "showworktar_entry": hex(SHOWWORKTAR_START),
                "call_arguments": ["num", "zero-based target index"],
                "index_increment_instruction": hex(0x00BA8DC4),
                "interpretation": "For category 2, work21lv sets how many numbered work2 target-roster slots showwork renders, from index 0 through work21lv-1.",
            },
            "scope_limit": "This proves the number of target-roster slots rendered from work{num}1lv; it does not prove a one-to-one mapping between aggregate w2 counts and named disciples.",
            "raw_instruction_words": showwork_words,
        },
        "capacity": {
            "helper": {
                "method": "root.cxianzhiwaimen",
                "address": hex(CAPACITY_HELPER_START),
                "end_exclusive": hex(CAPACITY_HELPER_END),
                "slice_sha256": EXPECTED_CXIANZHIWAIMEN_SHA256,
                "key_literals": capacity_literals,
                "formula": "ints.xianzhiwaimen = ints.waimen - ints.w2 - ints.w3 - ints.w4 - ints.w5 - ints.w6",
                "raw_instruction_words": outer_pool_words,
            },
            "per_category_gate": {
                "key": "work{num}lv",
                "limit_multiplier": HOUSELVUP,
                "limit_source": {"field": "dns.houselvup", "offset": "0x2a0", "initializer_address": "0x00B30EC8", "raw_instruction_words": houselvup_words},
                "predicate": "current w{num} < work{num}lv * dns.houselvup",
                "strictness": "At equality the native callback returns without incrementing.",
            },
            "outer_pool_gate": "The refreshed ints.xianzhiwaimen value must be at least 1.",
            "handler_raw_instruction_words": capacity_words,
        },
        "handlers": {
            "decrement": {
                "method": "root.<showwork>b__1",
                "address": hex(B1_START),
                "end_exclusive": hex(B1_END),
                "slice_sha256": slice_hashes["decrement"],
                "evidence_bundle": str(REA_B1.relative_to(PROJECT)),
                "evidence_id": b1["evidence_id"],
                "behavior": "Builds w+num, returns when the count is below 1, otherwise writes count-1 to the root integer dictionary.",
            },
            "increment": {
                "method": "root.<showwork>b__2",
                "address": hex(B2_START),
                "end_exclusive": hex(B2_END),
                "slice_sha256": slice_hashes["increment"],
                "evidence_bundle": str(REA_HANDLERS.relative_to(PROJECT)),
                "evidence_id": b2["evidence_id"],
                "behavior": "Builds w+num and writes count+1 after cxianzhiwaimen and additional capacity checks.",
            },
            "target_slot_add": {
                "method": "root.<showwork>b__4",
                "address": hex(B4_START),
                "slice_sha256": slice_hashes["other_showwork_callback"],
                "evidence_bundle": str(REA_HANDLERS.relative_to(PROJECT)),
                "evidence_id": b4["evidence_id"],
                "behavior": "Reads work{num}1lv, subtracts dns.officecost(current slots) from rock0, increments work{num}1lv, and refreshes showworktar(num, new count-1); it does not use the w+num aggregate-count key.",
                "count_key_pattern": "work{num}1lv",
                "resource_key": "rock0",
                "cost_function": "dns.officecost",
                "cost_model": {
                    "method_address": hex(OFFICECOST_START),
                    "slice_sha256": officecost_slice_hash,
                    "formula": "The native double constants begin slightly above 992 and 2; FCVTZS truncates to the listed exact integer costs.",
                    "current_slots_values": list(range(TARGET_SLOT_MAX)),
                    "cost_values": officecost_values,
                    "raw_instruction_words": officecost_words,
                },
                "resource_update": {
                    "operation": "rock0_after = rock0_before - float(officecost(current work{num}1lv))",
                    "read_instruction": "0x00BEEE28",
                    "subtract_instruction": "0x00BEEEAC",
                    "write_instruction": "0x00BEEEB8",
                    "callback_compares_balance_to_cost": False,
                    "callback_gate_scope": "The pinned b4 callback does not reject a click by comparing rock0 balance with officecost; it directly subtracts and stores.",
                },
                "route_guard": {
                    "method": "dns.housecost(10)",
                    "method_address": hex(HOUSECOST_START),
                    "slice_sha256": housecost_slice_hash,
                    "result": housecost_10,
                    "threshold": 299,
                    "normal_charge_branch": "housecost(10) > 299",
                    "alternate_branch": "If housecost(10) <= 299, b4 sets rock0 to 0 and returns before incrementing the slot count.",
                    "raw_instruction_words": housecost_words,
                },
                "slot_limit": {
                    "maximum_count": TARGET_SLOT_MAX,
                    "compare_instruction": "0x00BEEF54",
                    "branch_instruction": "0x00BEEF58",
                    "effect": "The native plus UI is disabled when the incremented count is 9 or greater.",
                },
                "literal_references": [
                    {"literal": name, "reference_instructions": [hex(pc) for pc in sites]}
                    for name, sites in sorted(expected_b4_literals, key=lambda entry: (entry[1][0], entry[0]))
                ],
                "raw_instruction_words": target_slot_add_words,
            },
        },
        "rea_cli_recheck": {
            "evidence": str(REA_B2_CLI_RECHECK.relative_to(PROJECT)),
            "evidence_id": b2_cli["evidence_id"],
            "provider": b2_cli["provider"],
            "function_slice_sha256": EXPECTED_B2_SLICE_SHA256,
            "entry_address": hex(B2_START),
            "observed": "REA 6.8 CLI decompilation of the exact 912-byte increment-handler slice independently shows cxianzhiwaimen, the w+category count lookup, capacity gates, and the count+1 dictionary write.",
            "scope_limit": "This confirms the aggregate counter callback's direct path only; it does not resolve indirect effects elsewhere or the global mapping from work counts to named disciples.",
        },
        "verified_behavior": [
            "The native work-count key is exactly w plus the showwork category number; category 2 therefore selects ints.w2.",
            "The b1 callback leaves counts below 1 unchanged and otherwise decrements the integer dictionary entry by one.",
            "root.cxianzhiwaimen recomputes remaining outer-work capacity as waimen minus the configured w2-w6 counts and stores it in xianzhiwaimen.",
            "The b2 callback requires current w{num} < work{num}lv * dns.houselvup (houselvup initializes to 30) and xianzhiwaimen >= 1 before incrementing.",
            "These callbacks update the aggregate root integer dictionary; they do not directly assign a named disciple's nativeJob code. A targeted REA 6.8 CLI recheck of the exact b2 function slice independently confirms its count+1 path.",
            "root.showwork uses work{num}1lv as the number of target-roster slots and calls showworktar(num, index) for each zero-based index below that value; for category 2 this is work21lv.",
            "root.<showwork>b__4 is the target-slot add callback: it increments work{num}1lv, passes count-1 to showworktar, and disables its plus UI at count >= 9.",
            "dns.officecost returns 992, 1984, 3968, 7936, 15872, 31744, 63488, 126976, and 253952 for current slot counts 0 through 8; b4 subtracts the returned amount from rock0 before incrementing the work{num}1lv count.",
            "The b4 housecost(10) route guard returns 2000 for build 1.368.4, exceeding the 299 threshold and selecting the normal officecost charge path; the alternate branch sets rock0 to zero and returns without adding a slot.",
            "The pinned b4 callback has no rock0-balance-versus-officecost rejection check and directly writes the resulting float balance.",
        ],
        "unknowns": [
            "The exact mapping from w2 to individual exorcism members and their nativeJob codes remains unresolved.",
            "Slot expansion updates the count and resource ledger, but the full target-specific UI/gameplay state created by every showworktar index remains partially modeled.",
            "The exact mapping between target-roster slots and named w2 disciples remains unconfirmed.",
            "No controlled original-app input/output comparison was available.",
        ],
        "coverage": {
            "source": "shipped UnityFramework raw ARM64 instruction words and byte-pinned function slices, IL2CPP v31 metadata literals, hash-pinned Cpp2IL root and mydicint method identities, existing REA evidence for the showwork handlers, and the direct REA 6.8 CLI recheck of the exact b2 function slice.",
            "limits": "The b2 capacity predicates, work{num}1lv target-slot iteration, b4 officecost/rock0 update, nine-slot gate, housecost(10) route selection, and showworktar refresh route are statically verified. Full target-specific UI/gameplay parity, exact w2-to-person role mapping, and controlled original-app comparison remain open.",
        },
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(f"verified w2 work-count UI handlers and missing-key zero default -> {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
