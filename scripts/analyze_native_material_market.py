#!/usr/bin/env python3
"""Verify static material-market tables and root.buy/root.sale transaction flow."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from extract_static_game_data import add_target, adrp_target, branch_target, file_offset_for_va, macho_segments, u64

PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
BUY_CLOSURES = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass233_0.txt"
SALE_CLOSURES = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass234_0.txt"
WORK_UNLOCK_CLOSURE = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass197_2.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
INT32_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Int32.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
MYDICINT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
PAGE_GUIDES = PROJECT / "research/evidence/native-home-page-guides-analysis.json"
UNITYFRAMEWORK = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
ASSEMBLY_CSHARP_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
OUTPUT = PROJECT / "research/evidence/native-material-market-analysis.json"
GONGDE_LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"

EXPECTED_SHA256 = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "buy_closures": "3014d6f85db58a305714f4f62c43ca7b9ce57bf92640540d3ce72621eb48e44f",
    "sale_closures": "aadc78fd79b5d2f51a019e50ce6fe8fa7d383b724648fd15fd92a5f168964be1",
    "root_fields": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "dns_fields": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "gongde_localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "page_guides": "972047381d983012c3237952f1886d536a5f73027b5c48d98bccc76f4fd6a27b",
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "assembly_csharp_isil": "357e52cebc01bbacfecc893f65d38e68b7566a13335f76e10fc11378bff7a589",
    "int32_isil": "127b9d75f2ffb3dcfdc59993988e58547866502c77156e652333cafe840c5b4f",
    "string_isil": "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    "mydicint_isil": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
}

EXPECTED_GD11_REFERENCES = {
    "root.txt|System.Void showcrect10()": ["0xba992c", "0xbaa7ac", "0xbaaa88"],
    "root.txt|System.Void showsale()": ["0xbb68c0", "0xbb6bf8", "0xbb6ee8"],
    "root.txt|System.Void sale(System.Int32 n1, System.Int32 n2, System.Int32 n3)": ["0xbb7954", "0xbb7994"],
}

EXPECTED = {
    "ctor": {
        "0x00be1ad8": "MOVZ W1, 0x8",
        "0x00be1a6c": "ADRP X22, 0x1276000",
        "0x00be1a70": "ADD X22, X22, 0x128",
        "0x00be1ae4": "LDR X1, [X22]",
        "0x00be1ae8": "MOVZ X2, 0x0",
        "0x00be1aec": "BL 0xE86EB0",
        "0x00be1af0": "STR X20, [X19 + 0x2A8]",
        "0x00be1b04": "MOVZ W1, 0x8",
        "0x00be1b10": "LDR X1, [X22]",
        "0x00be1b14": "MOVZ X2, 0x0",
        "0x00be1b18": "BL 0xE86EB0",
        "0x00be1b1c": "STR X20, [X19 + 0x2B0]",
    },
    "dns_sale_arrays": {
        "0x00b30ef8": "ADRP X20, 0x1327000",
        "0x00b30efc": "ADD X20, X20, 0x128",
        "0x00b30f00": "LDR X1, [X20]",
        "0x00b30f08": "BL 0xE86EB0",
        "0x00b30f14": "STR X19, [X8 + 0x2C8]",
        "0x00b30f34": "LDR X1, [X20]",
        "0x00b30f3c": "BL 0xE86EB0",
        "0x00b30f48": "STR X19, [X8 + 0x2D0]",
    },
    "buy": {
        "0x00bb769c": "LDR X8, [X19 + 0x2B0]",
        "0x00bb76a8": "LDR X8, [X19 + 0x2A8]",
        "0x00bb76c0": "LDR W22, [X8 + 0x20]",
        "0x00bb76ec": "ADD W8, W22, W22, 0x2, LSL",
        "0x00bb76f0": "UBFM W8, W8, 0x1F, 0x1E",
        "0x00bb77d0": "UCVTF S0, W20",
        "0x00bb77d4": "FMUL S0, S9, S0",
        "0x00bb785c": "UCVTF D1, W20",
        "0x00bb7860": "FADD D0, D0, D1",
    },
    "sale": {
        "0x00bb7978": "ADRP X0, 0x1283000",
        "0x00bb797c": "ADD X0, X0, 0xCB0",
        "0x00bb799c": "ADRP X23, 0x1283000",
        "0x00bb79a0": "ADD X23, X23, 0xCB0",
        "0x00bb79dc": "LDR X8, [X19 + 0x2B0]",
        "0x00bb7a10": "LDR X8, [X19 + 0x2A8]",
        "0x00bb7a28": "LDR X0, [X19 + 0xB0]",
        "0x00bb7a38": "LDR W22, [X8 + 0x20]",
        "0x00bb7a3c": "LDR X1, [X25]",
        "0x00bb7a44": "BL 0xB2B388",
        "0x00bb7a64": "LDR X8, [X23]",
        "0x00bb7a68": "LDR X8, [X8 + 0xB8]",
        "0x00bb7a6c": "LDR X8, [X8 + 0x350]",
        "0x00bb7a70": "CBZ X8, 0xBB7C24",
        "0x00bb7a74": "LDR W9, [X8 + 0x18]",
        "0x00bb7a78": "CMP W9, 0xB",
        "0x00bb7a7c": "B.LS 0xBB7C28",
        "0x00bb7a80": "LDR S0, [X8 + 0x4C]",
        "0x00bb7a8c": "FMUL S0, S0, S2",
        "0x00bb7a98": "FADD S0, S0, S2",
        "0x00bb7a9c": "FMUL S0, S0, S1",
        "0x00bb7aa0": "FDIV S0, S0, S2",
        "0x00bb7aa4": "FCVTZS S1, S0",
        "0x00bb7b54": "FMUL S0, S9, S0",
        "0x00bb7b5c": "FADD D0, D8, D0",
        "0x00bb7be8": "FSUB D0, D0, D1",
    },
    "creatbook_owner": {
        "0x00bb7c68": "ADRP X23, 0x1283000",
        "0x00bb7c6c": "ADD X23, X23, 0xCB0",
        "0x00bb7fac": "LDR X8, [X23]",
        "0x00bb7fb0": "LDR X9, [X8 + 0xB8]",
        "0x00bb7fd4": "LDR S9, [X9 + 0x368]",
    },
}

EXPECTED_ARM64 = {
    "shared_sale_field_rva_initializer": {
        0x00BE1A6C: 0xD00093B6,
        0x00BE1A70: 0x9104A2D6,
        0x00BE1AE4: 0xF94002C1,
        0x00BE1B10: 0xF94002C1,
        0x00B30EF8: 0xF0009934,
        0x00B30EFC: 0x9104A294,
        0x00B30F00: 0xF9400281,
        0x00B30F34: 0xF9400281,
    },
    "sale_type_slot": {
        0x00BB7978: 0xF0009400,
        0x00BB797C: 0x9132C000,
        0x00BB799C: 0xF0009417,
        0x00BB79A0: 0x9132C2F7,
        0x00BB7A64: 0xF94002E8,
        0x00BB7A68: 0xF9405D08,
        0x00BB7A6C: 0xF941A908,
        0x00BB7A28: 0xF9405A60,
        0x00BB7A3C: 0xF9400321,
        0x00BB7A44: 0x97FDCE51,
        0x00BB7A70: 0xB4000DA8,
        0x00BB7A74: 0xB9401909,
        0x00BB7A78: 0x71002D3F,
        0x00BB7A7C: 0x54000D69,
        0x00BB7A80: 0xBD404D00,
    },
    "creatbook_type_slot": {
        0x00BB7C68: 0xF0009417,
        0x00BB7C6C: 0x9132C2F7,
        0x00BB7FAC: 0xF94002E8,
        0x00BB7FB0: 0xF9405D09,
        0x00BB7FD4: 0xBD436929,
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hash_isil_corpus(root: Path) -> tuple[list[Path], str]:
    files = sorted(root.rglob("*.txt"))
    digest = hashlib.sha256()
    for path in files:
        relative = path.relative_to(root).as_posix().encode("utf-8")
        content = path.read_bytes()
        digest.update(len(relative).to_bytes(4, "little"))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, "little"))
        digest.update(content)
    return files, digest.hexdigest()


def scan_gd11_literal_references(files: list[Path], binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]]) -> list[dict]:
    from decode_native_retarspeed_literals import scan_literal_references

    results = []
    for path in files:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        signature = None
        instructions: list[tuple[int, str]] = []

        def flush() -> None:
            if signature is None or not instructions:
                return
            if not any(text.startswith("ADRP ") for _, text in instructions):
                return
            for literal in scan_literal_references(binary, metadata, segments, instructions):
                if literal["value"] == "gd11":
                    results.append({
                        "method": f"{path.relative_to(ASSEMBLY_CSHARP_ISIL).as_posix()}|{signature}",
                        "reference_instructions": literal["reference_instructions"],
                        "storage_address": literal["storage_address"],
                    })

        for line in lines:
            if line.startswith("Method: "):
                flush()
                signature = line[len("Method: "):]
                instructions = []
                continue
            match = re.match(r"\s*0x([0-9A-Fa-f]+)\s+(.*)$", line)
            if match:
                instructions.append((int(match.group(1), 16), match.group(2)))
        flush()
    return results


def pinned_text(path: Path, key: str) -> str:
    actual = sha256(path)
    if actual != EXPECTED_SHA256[key]:
        raise ValueError(f"{path} SHA-256 changed: {actual}")
    return path.read_text(encoding="utf-8")


def instructions_in_method(text: str, signature: str) -> dict[str, str]:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method {signature} is missing")
    end = text.find("\nMethod: ", start + 1)
    body = text[start:] if end < 0 else text[start:end]
    return {
        address.lower(): instruction.strip()
        for address, instruction in re.findall(r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", body, re.MULTILINE)
    }


def verify_instructions(actual: dict[str, str], expected: dict[str, str], label: str) -> None:
    for address, instruction in expected.items():
        if actual.get(address) != instruction:
            raise ValueError(f"{label} {address}: expected {instruction!r}, found {actual.get(address)!r}")


def verify_arm64_words(binary: bytes, expected: dict[int, int], label: str) -> None:
    segments = macho_segments(binary)
    for address, expected_word in expected.items():
        offset = file_offset_for_va(segments, address, 4)
        actual_word = int.from_bytes(binary[offset:offset + 4], "little")
        if actual_word != expected_word:
            raise ValueError(f"{label} {address:#010x}: expected {expected_word:#010x}, found {actual_word:#010x}")


def assert_closure_argument(text: str, method_name: str, call_name: str, native_group: int) -> None:
    start = text.find(f"Method: System.Void {method_name}()")
    if start < 0:
        raise ValueError(f"Closure {method_name} is missing")
    end = text.find("\nMethod: ", start + 1)
    body = text[start:] if end < 0 else text[start:end]
    if f"MOVZ W1, 0x{native_group:X}" not in body or call_name not in body:
        raise ValueError(f"{method_name} no longer binds group {native_group} to {call_name}")
    if "LDP W2, W3, [X19 + 0x10]" not in body:
        raise ValueError(f"{method_name} no longer forwards the captured material index and amount")


def verify_sale_bonus_upgrade_writer(
    root_text: str,
    upgrade_closure_text: str,
    int32_text: str,
    string_text: str,
    mydicint_text: str,
    dns_text: str,
    root_fields: str,
    gongdeeffect: dict,
    binary: bytes,
    metadata: bytes,
    segments: list[tuple[int, int, int, str]],
) -> dict:
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references

    showcrect1 = instructions_in_method(root_text, "System.Void showcrect1()")
    upgrade = instructions_in_method(upgrade_closure_text, "System.Void <showcrect1>b__16()")
    verify_instructions(showcrect1, {
        "0x00ba5e7c": "MOVZ W20, 0x0",
        "0x00ba5ea0": "LDR W9, [X31 + 0x24]",
        "0x00ba5ea4": "ADD W20, W9, 0x1",
        "0x00ba5ea8": "STR W20, [X31 + 0x24]",
        "0x00ba5ec0": "LDR X8, [X8 + 0x350]",
        "0x00ba5ec8": "LDR W9, [X8 + 0x18]",
        "0x00ba5ef0": "LDR W9, [X31 + 0x24]",
        "0x00ba5ef4": "LDR W10, [X8 + 0x18]",
        "0x00ba5ef8": "CMP W9, W10",
        "0x00ba5efc": "B.CS 0xBA63E0",
        "0x00ba5f24": "MOV X22, X0",
        "0x00ba5f2c": "BL 0xBEDEAC",
        "0x00ba6370": "LDR W8, [X31 + 0x24]",
        "0x00ba6374": "STR W8, [X22 + 0x10]",
    }, "root.showcrect1 gd upgrade row construction")
    verify_instructions(upgrade, {
        "0x00bedfcc": "ADRP X24, 0x127F000",
        "0x00bedfd0": "ADD X24, X24, 0x258",
        "0x00bedfd8": "ADD X0, X19, 0x10",
        "0x00bedfe0": "BL 0xF5955C",
        "0x00bedfe8": "LDR X0, [X24]",
        "0x00bedff0": "BL 0xDF466C",
        "0x00bee004": "MOV X0, X20",
        "0x00bee00c": "BL 0xB2B388",
        "0x00bee054": "ADRP X26, 0x127E000",
        "0x00bee058": "ADD X26, X26, 0x4C0",
        "0x00bee064": "BL 0xB2B388",
        "0x00bee06c": "CMP X0, X21",
        "0x00bee070": "B.GE 0xBEE0D8",
        "0x00bee108": "LDR X20, [X8 + 0xB0]",
        "0x00bee110": "LDR X1, [X26]",
        "0x00bee11c": "BL 0xB2B388",
        "0x00bee124": "SUB X2, X0, X21",
        "0x00bee130": "BL 0xB3C924",
        "0x00bee144": "LDR X20, [X8 + 0xB0]",
        "0x00bee148": "ADD X0, X19, 0x10",
        "0x00bee150": "BL 0xF5955C",
        "0x00bee158": "LDR X0, [X24]",
        "0x00bee160": "BL 0xDF466C",
        "0x00bee168": "MOV X21, X0",
        "0x00bee16c": "MOV X0, X20",
        "0x00bee170": "MOV X1, X21",
        "0x00bee178": "BL 0xB2B388",
        "0x00bee180": "ADD X2, X0, 0x1",
        "0x00bee184": "MOV X0, X20",
        "0x00bee188": "MOV X1, X21",
        "0x00bee190": "BL 0xB3C924",
    }, "root.showcrect1 upgrade callback")

    if "public int n; //Field offset: 0x10" not in root_fields:
        raise ValueError("showcrect1 upgrade closure no longer stores its dynamic index at +0x10")
    if gongdeeffect.get("native_array_length") != 12:
        raise ValueError("dns.gongdeeffect is no longer a 12-entry upgrade table")

    get_item = instructions_in_method(mydicint_text, "System.Int64 get_Item(System.String i)")
    set_item = instructions_in_method(mydicint_text, "System.Void set_Item(System.String i, System.Int64 value)")
    int_to_string = instructions_in_method(int32_text, "System.String ToString()")
    concat = instructions_in_method(string_text, "System.String Concat(System.String str0, System.String str1)")
    gongdecost = instructions_in_method(dns_text, "System.Int32 gongdecost(System.Int32 lv)")
    if get_item.get("0x00b2b388") != "SUB X31, X31, 0x40" or set_item.get("0x00b3c924") != "SUB X31, X31, 0x40":
        raise ValueError("mydicint getter/setter entry points changed")
    if int_to_string.get("0x00f5955c") != "STP X22, X21, [X31 - 0x30]!":
        raise ValueError("Int32.ToString no longer matches the upgrade index conversion target")
    if concat.get("0x00df466c") != "STP X22, X21, [X31 - 0x30]!":
        raise ValueError("String.Concat(string,string) no longer matches the upgrade key builder")
    verify_instructions(gongdecost, {
        "0x00b2c370": "TBNZ X0, 0x1F, 0xB2C39C",
        "0x00b2c374": "ADD W8, W0, 0x1",
        "0x00b2c378": "CMP W8, 0x1",
        "0x00b2c380": "CSINC W8, W8, W0, LE",
        "0x00b2c384": "FMOV S0, 1",
        "0x00b2c388": "FMOV S1, 1.5",
        "0x00b2c38c": "FMUL S0, S0, S1",
        "0x00b2c390": "SUBS W8, W8, 0x1",
        "0x00b2c394": "B.NE 0xB2C38C",
        "0x00b2c39c": "FMOV S0, 1",
        "0x00b2c3a0": "FCVTZS W8, S0",
    }, "dns.gongdecost")
    if branch_target(binary, segments, 0x00BEE030) != 0x00B2C370:
        raise ValueError("upgrade callback no longer calls dns.gongdecost")
    if branch_target(binary, segments, 0x00BEDFE0) != 0x00F5955C or branch_target(binary, segments, 0x00BEE150) != 0x00F5955C:
        raise ValueError("upgrade callback Int32.ToString call targets changed")
    if branch_target(binary, segments, 0x00BEDFF0) != 0x00DF466C or branch_target(binary, segments, 0x00BEE160) != 0x00DF466C:
        raise ValueError("upgrade callback String.Concat call targets changed")

    root_literals = scan_literal_references(
        binary, metadata, segments, parse_isil_method(root_text, "System.Void showcrect1()"),
    )
    closure_literals = scan_literal_references(
        binary, metadata, segments, parse_isil_method(upgrade_closure_text, "System.Void <showcrect1>b__16()"),
    )
    gd_dynamic_use = next((item for item in closure_literals
                           if item["value"] == "gd"
                           and item["reference_instructions"] == ["0xbedfcc", "0xbedfd0"]), None)
    gongde_key = next((item for item in closure_literals
                       if item["value"] == "gongde"
                       and item["reference_instructions"] == ["0xbee054", "0xbee058"]), None)
    root_gd_uses = [item for item in root_literals if item["value"] == "gd"]
    if gd_dynamic_use is None or gongde_key is None:
        raise ValueError("showcrect1 upgrade callback no longer resolves gd and gongde key literals")
    if [item["reference_instructions"][0] for item in root_gd_uses] != [
        "0xba3c7c", "0xba6014", "0xba6098", "0xba6130", "0xba61c0",
    ]:
        raise ValueError("root.showcrect1 gd literal reference set changed")

    return {
        "status": "PASS_HASH_PINNED_SHOWCRECT1_GD11_UPGRADE_WRITER_PATH",
        "producer": "root.showcrect1 creates a callback for each dns.gongdeeffect index; callback root+<>c__DisplayClass197_2.<showcrect1>b__16 increments root.sf['gd' + n.ToString()] after the gongde balance check.",
        "source_index": {
            "native_array": "dns.gongdeeffect",
            "native_field_offset": "0x350",
            "array_length": gongdeeffect["native_array_length"],
            "index_range": [0, gongdeeffect["native_array_length"] - 1],
            "closure_field": "root+<>c__DisplayClass197_2.n @ +0x10",
            "construction_and_capture_instructions": {
                key: showcrect1[key] for key in (
                    "0x00ba5e7c", "0x00ba5ea0", "0x00ba5ea4", "0x00ba5ea8", "0x00ba5ec0",
                    "0x00ba5ec8", "0x00ba5ef0", "0x00ba5ef4", "0x00ba5ef8", "0x00ba5efc",
                    "0x00ba5f24", "0x00ba5f2c", "0x00ba6370", "0x00ba6374",
                )
            },
        },
        "key_construction": {
            "pattern": "gd{n}",
            "prefix_literal": gd_dynamic_use,
            "index_conversion": {"method": "System.Int32.ToString()", "call_sites": ["0x00BEDFE0", "0x00BEE150"]},
            "concatenation": {"method": "System.String.Concat(System.String, System.String)", "call_sites": ["0x00BEDFF0", "0x00BEE160"]},
        },
        "resource_gate_and_debit": {
            "key": gongde_key,
            "dictionary": "root.sf @ +0xB0",
            "getter": "mydicint.get_Item(System.String)",
            "cost_method": "dns.gongdecost(System.Int32 lv)",
            "cost_formula": "For lv >= 0, truncate(float32 repeated multiplication of 1.5, lv+1 times); for lv < 0, return 1.",
            "cost_call": "0x00BEE030 BL dns.gongdecost",
            "balance_check_instructions": {key: upgrade[key] for key in ("0x00bee064", "0x00bee06c", "0x00bee070")},
            "debit_writer_instruction": "0x00BEE130 BL mydicint.set_Item; new value is current gongde minus dns.gongdecost(current gd{n} level)",
            "index_11_initial_level_cost": 1,
            "verified_cost_instructions": {key: gongdecost[key] for key in (
                "0x00b2c370", "0x00b2c374", "0x00b2c378", "0x00b2c380", "0x00b2c384",
                "0x00b2c388", "0x00b2c38c", "0x00b2c390", "0x00b2c394", "0x00b2c39c", "0x00b2c3a0",
            )},
        },
        "sale_bonus_writer": {
            "dictionary": "root.sf @ +0xB0",
            "key_expression": "gd + n.ToString()",
            "n_for_sale_bonus": 11,
            "index_11_exists": gongdeeffect["native_array_length"] > 11,
            "read": {key: upgrade[key] for key in ("0x00bee170", "0x00bee178")},
            "increment": upgrade["0x00bee180"],
            "write": {key: upgrade[key] for key in ("0x00bee184", "0x00bee188", "0x00bee190")},
            "resolved_effect_value": gongdeeffect["typed_values"][11],
        },
        "limitations": [
            "Static code proves the index-11 callback can write sf['gd11'] after its balance gate; it does not establish that a particular installed save has completed this upgrade.",
            "Other dynamic or non-managed writers and original-app save/reload parity remain unexamined.",
        ],
    }


def main() -> None:
    root_text = pinned_text(ROOT_ISIL, "root_isil")
    buy_closures = pinned_text(BUY_CLOSURES, "buy_closures")
    sale_closures = pinned_text(SALE_CLOSURES, "sale_closures")
    upgrade_closure_text = WORK_UNLOCK_CLOSURE.read_text(encoding="utf-8")
    root_fields = pinned_text(ROOT_FIELDS, "root_fields")
    dns_fields = pinned_text(DNS_FIELDS, "dns_fields")
    int32_text = pinned_text(INT32_ISIL, "int32_isil")
    string_text = pinned_text(STRING_ISIL, "string_isil")
    mydicint_text = pinned_text(MYDICINT_ISIL, "mydicint_isil")
    dns_text = pinned_text(DNS_ISIL, "dns_isil")
    page_guides = json.loads(pinned_text(PAGE_GUIDES, "page_guides"))
    gongde_localization = json.loads(pinned_text(GONGDE_LOCALIZATION, "gongde_localization"))
    field_bytes = FIELD_CANDIDATES.read_bytes()
    if hashlib.sha256(field_bytes).hexdigest() != EXPECTED_SHA256["field_candidates"]:
        raise ValueError("Native direct-field evidence changed")
    framework_bytes = UNITYFRAMEWORK.read_bytes()
    metadata_bytes = METADATA.read_bytes()
    framework_hash = hashlib.sha256(framework_bytes).hexdigest()
    if framework_hash != EXPECTED_SHA256["unityframework"]:
        raise ValueError(f"UnityFramework SHA-256 changed: {framework_hash}")
    if hashlib.sha256(metadata_bytes).hexdigest() != EXPECTED_SHA256["metadata"]:
        raise ValueError("IL2CPP metadata SHA-256 changed")
    segments = macho_segments(framework_bytes)
    fields = json.loads(field_bytes)

    expected_tables = {
        "saleg": ("Int32[]", "0x2c8", "4c9b11b172da79ca3ba2cdbc4e27a577ce3854632a924c90785fb03e9e9f40f9", [4, 40, 400, 4000, 40000, 400000, 4000000, 40000000]),
        "saler": ("Int32[]", "0x2d0", "4c9b11b172da79ca3ba2cdbc4e27a577ce3854632a924c90785fb03e9e9f40f9", [4, 40, 400, 4000, 40000, 400000, 4000000, 40000000]),
        "gongdeeffect": ("Single[]", "0x350", "cabd6f2fc9ca004c0e334dac6e7821c81508ee59be0ef282d3024d76e0391d6d", [5.0, 0.0, 3.0, 0.0, 4.0, 4.0, 4.0, 4.0, 1.0, -0.25, 4.0, 6.0]),
    }
    direct = {row["name"]: row for row in fields["direct_field_candidates"]}
    for name, (declared_type, offset, blob_hash, values) in expected_tables.items():
        row = direct.get(name)
        if not row or row.get("field_rva_status") != "resolved":
            raise ValueError(f"{name} lacks a resolved direct FieldRVA")
        if (row.get("declared_type"), row.get("native_field_offset"), row.get("field_rva_sha256"), row.get("typed_values")) != (declared_type, offset, blob_hash, values):
            raise ValueError(f"{name} type, offset, blob, or values changed")

    expected_gongde_names = ["靈泉", "", "神獸苑", "", "靈雨台", "聚寶盆", "異火窟", "萬物鼎", "冥思閣", "洗孽池", "地圖室", "鑒寶堂"]
    expected_gongde_descriptions = [
        "每級增加5%宗門全部弟子的修煉效率", "", "每級增加3%宗門全部弟子的武力值", "",
        "每級增加4%宗門全部弟子的種植效率", "每級增加4%宗門全部弟子的挖礦效率",
        "每級增加4%宗門全部弟子的煉丹效率", "每級增加4%宗門全部弟子的煉器效率",
        "每級增加1%宗門全部弟子的突破成功率", "每級減少0.25%宗門全部弟子的死亡率",
        "每級增加4%宗門全部弟子的探索效率", "每級增加6%素材賣出的價格",
    ]
    gongde_coefficients = expected_tables["gongdeeffect"][3]
    for index, (name, description, coefficient) in enumerate(zip(expected_gongde_names, expected_gongde_descriptions, gongde_coefficients)):
        if (gongde_localization.get(f"gd{index}") != name
                or gongde_localization.get(f"gd{index}t") != description):
            raise ValueError(f"Traditional Chinese gd{index}/gd{index}t localization changed")

    ctor = instructions_in_method(root_text, "System.Void .ctor()")
    dns_ctor = instructions_in_method(dns_text, "System.Void .cctor()")
    buy = instructions_in_method(root_text, "System.Void buy(System.Int32 n1, System.Int32 n2, System.Int32 n3)")
    sale = instructions_in_method(root_text, "System.Void sale(System.Int32 n1, System.Int32 n2, System.Int32 n3)")
    creatbook = instructions_in_method(root_text, "System.Int32 creatbook(System.Int32 p0n)")
    verify_instructions(ctor, EXPECTED["ctor"], "root.ctor")
    verify_instructions(dns_ctor, EXPECTED["dns_sale_arrays"], "dns.cctor sale arrays")
    verify_instructions(buy, EXPECTED["buy"], "root.buy")
    verify_instructions(sale, EXPECTED["sale"], "root.sale")
    verify_instructions(creatbook, EXPECTED["creatbook_owner"], "root.creatbook shared type slot")
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    market_literals = scan_literal_references(
        framework_bytes,
        metadata_bytes,
        segments,
        parse_isil_method(root_text, "System.Void sale(System.Int32 n1, System.Int32 n2, System.Int32 n3)"),
    )
    gd11_literal = next((literal for literal in market_literals
                         if literal["value"] == "gd11"
                         and literal["reference_instructions"] == ["0xbb7954", "0xbb7958"]), None)
    if gd11_literal is None:
        raise ValueError("root.sale no longer resolves the gd11 string literal at 0xBB7954")
    isil_files, isil_corpus_hash = hash_isil_corpus(ASSEMBLY_CSHARP_ISIL)
    if len(isil_files) != 161 or isil_corpus_hash != EXPECTED_SHA256["assembly_csharp_isil"]:
        raise ValueError(f"Assembly-CSharp ISIL corpus changed: {len(isil_files)} files, sha256 {isil_corpus_hash}")
    gd11_references = scan_gd11_literal_references(isil_files, framework_bytes, metadata_bytes, segments)
    gd11_reference_groups: dict[str, list[str]] = {}
    for reference in gd11_references:
        gd11_reference_groups.setdefault(reference["method"], []).append(reference["reference_instructions"][0])
    if gd11_reference_groups != EXPECTED_GD11_REFERENCES:
        raise ValueError(f"gd11 managed literal-reference inventory changed: {gd11_reference_groups!r}")
    for label, words in EXPECTED_ARM64.items():
        verify_arm64_words(framework_bytes, words, label)
    root_source_slot = add_target(
        framework_bytes, 0x00BE1A70, 22, adrp_target(framework_bytes, 0x00BE1A6C, 22),
    )
    dns_source_slot = add_target(
        framework_bytes, 0x00B30EFC, 20, adrp_target(framework_bytes, 0x00B30EF8, 20),
    )
    if root_source_slot != dns_source_slot or root_source_slot != 0x01E57128:
        raise ValueError(f"root and dns sale arrays no longer share the FieldRVA source slot: {root_source_slot:#x}, {dns_source_slot:#x}")
    source_offset = file_offset_for_va(segments, root_source_slot, 32)
    source_slot_qwords = [u64(framework_bytes, source_offset + index * 8) for index in range(4)]
    expected_source_slot_qwords = [0x8000005B, 0x8000005D, 0x8000005F, 0x80000061]
    if source_slot_qwords != expected_source_slot_qwords:
        raise ValueError(f"Shared sale FieldRVA initializer slot changed: {source_slot_qwords!r}")
    for offset, field in (("0x2A8", "nsaleg"), ("0x2B0", "nsaler")):
        if f"private Int32[] {field}; //Field offset: {offset}" not in root_fields:
            raise ValueError(f"root.{field} declaration or field offset changed")
    if "public mydicint sf; //Field offset: 0xB0" not in root_fields:
        raise ValueError("root.sf declaration or field offset changed")
    for declaration in (
        "public static Single[] gongdeeffect; //Field offset: 0x350",
        "public static float bookeffectbasem; //Field offset: 0x368",
    ):
        if declaration not in dns_fields:
            raise ValueError(f"dns static field declaration changed: {declaration}")
    sale_bonus_upgrade_path = verify_sale_bonus_upgrade_writer(
        root_text,
        upgrade_closure_text,
        int32_text,
        string_text,
        mydicint_text,
        dns_text,
        root_fields,
        direct["gongdeeffect"],
        framework_bytes,
        metadata_bytes,
        segments,
    )
    assert_closure_argument(buy_closures, "<showbuy>b__0", "root.buy", 0)
    assert_closure_argument(buy_closures, "<showbuy>b__1", "root.buy", 1)
    assert_closure_argument(sale_closures, "<showsale>b__0", "root.sale", 0)
    assert_closure_argument(sale_closures, "<showsale>b__1", "root.sale", 1)
    help_text = page_guides["pages"]["1"]["help_fragments"][0]["text"]
    if "靈草靈材和靈石的交換" not in help_text or "長按" not in help_text:
        raise ValueError("Native page 1 material-market guide text changed")

    evidence = {
        "subject": "Native material market table consumers and local buy/sale transactions",
        "status": "PASS_HASH_PINNED_MARKET_TABLES_AND_TRANSACTION_FLOW",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "app_version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": framework_hash,
        },
        "tables": {
            "saleg": {
                "native_field_offset": "0x2c8", "field_rva_sha256": expected_tables["saleg"][2], "values": expected_tables["saleg"][3],
                "consumer": "dns.saleg and root.nsaleg share one verified FieldRVA initializer source; root.buy/root.sale index root.nsaleg by grass index",
                "shared_initializer_source": {
                    "status": "PASS_SHARED_FIELD_RVA_INITIALIZER_SOURCE",
                    "source_slot_va": f"0x{root_source_slot:08X}",
                    "source_slot_raw_qwords": [f"0x{value:016X}" for value in source_slot_qwords],
                    "dns_cctor": {"initialize_array_calls": ["0x00B30F08"], "destination_field": "dns.saleg @ +0x2c8"},
                    "root_ctor": {"initialize_array_calls": ["0x00BE1AEC"], "destination_field": "root.nsaleg @ +0x2a8"},
                    "raw_arm64_words": {f"0x{address:08X}": f"0x{word:08X}" for address, word in EXPECTED_ARM64["shared_sale_field_rva_initializer"].items()},
                    "mapping_basis": "The raw ADRP/ADD pairs in dns.cctor and root.ctor resolve to the same source slot; both pass the loaded RuntimeHelpers.InitializeArray FieldRVA handle to the pinned helper call, and both arrays resolve to the same 8-value FieldRVA blob.",
                },
            },
            "saler": {
                "native_field_offset": "0x2d0", "field_rva_sha256": expected_tables["saler"][2], "values": expected_tables["saler"][3],
                "consumer": "dns.saler and root.nsaler share one verified FieldRVA initializer source; root.buy/root.sale index root.nsaler by rock index",
                "shared_initializer_source": {
                    "status": "PASS_SHARED_FIELD_RVA_INITIALIZER_SOURCE",
                    "source_slot_va": f"0x{dns_source_slot:08X}",
                    "source_slot_raw_qwords": [f"0x{value:016X}" for value in source_slot_qwords],
                    "dns_cctor": {"initialize_array_calls": ["0x00B30F08", "0x00B30F3C"], "destination_field": "dns.saleg @ +0x2c8; dns.saler @ +0x2d0"},
                    "root_ctor": {"initialize_array_calls": ["0x00BE1AEC", "0x00BE1B18"], "destination_fields": "root.nsaleg @ +0x2a8; root.nsaler @ +0x2b0"},
                    "raw_arm64_words": {f"0x{address:08X}": f"0x{word:08X}" for address, word in EXPECTED_ARM64["shared_sale_field_rva_initializer"].items()},
                    "mapping_basis": "The raw ADRP/ADD pairs in dns.cctor and root.ctor resolve to the same source slot; both pass the loaded RuntimeHelpers.InitializeArray FieldRVA handle to the pinned helper call, and both arrays resolve to the same 8-value FieldRVA blob.",
                },
            },
            "gongdeeffect": {
                "native_field_offset": "0x350",
                "field_rva_sha256": expected_tables["gongdeeffect"][2],
                "value_index_11": 6.0,
                "localized_description": "每級增加6%素材賣出的價格",
                "consumer": "root.sale index 11 is mapped to dns.gongdeeffect through the shared IL2CPP type-initialization slot also used by root.creatbook",
                "owner_identity": {
                    "status": "RESOLVED_SHARED_TYPE_INITIALIZATION_SLOT",
                    "metadata_usage_slot_va": "0x1283CB0",
                    "root_sale_type_slot_addresses": ["0x00BB7978", "0x00BB797C", "0x00BB799C", "0x00BB79A0"],
                    "root_creatbook_same_type_slot_addresses": ["0x00BB7C68", "0x00BB7C6C"],
                    "root_creatbook_raw_arm64_words": {f"0x{address:08X}": f"0x{word:08X}" for address, word in EXPECTED_ARM64["creatbook_type_slot"].items()},
                    "root_creatbook_dns_field_anchor": {"address": "0x00BB7FD4", "instruction": "LDR S9, [X9 + 0x368]", "field_declaration": "dns.bookeffectbasem @ +0x368"},
                    "dns_gongdeeffect_field_declaration": "dns.gongdeeffect @ +0x350",
                    "raw_arm64_words": {f"0x{address:08X}": f"0x{word:08X}" for address, word in EXPECTED_ARM64["sale_type_slot"].items()},
                    "mapping_basis": "root.sale and root.creatbook use the same initialized TypeInfo slot; root.creatbook reads the declared dns.bookeffectbasem field from that type's static_fields, while root.sale reads +0x350 from the same static_fields object.",
                },
                "array_index_guard": {
                    "length_field_offset": "0x18",
                    "data_start_offset": "0x20",
                    "value_index": 11,
                    "element_offset": "0x4C",
                    "required_length": 12,
                    "control_flow": "CBZ rejects a null array; CMP length, 11 followed by B.LS exits when length <= 11.",
                    "verified_instructions": {key: sale[key] for key in (
                        "0x00bb7a6c", "0x00bb7a70", "0x00bb7a74", "0x00bb7a78", "0x00bb7a7c", "0x00bb7a80",
                    )},
                    "raw_arm64_words": {f"0x{address:08X}": f"0x{word:08X}" for address, word in EXPECTED_ARM64["sale_type_slot"].items() if address >= 0x00BB7A64},
                },
            },
        },
        "root_market_contract": {
            "buy": {
                "entry": "0x00BB763C",
                "parameters": {"n1": "0 selects grass0–7; nonzero selects rock0–7", "n2": "material index 0–7", "n3": "requested amount"},
                "unit_price": "selected root.nsale value multiplied by 10",
                "insufficient_money": "clamps the requested amount to truncated(money / unit_price); exits if fewer than one can be bought",
                "writes": "subtracts float32(total unit cost) from money and adds the clamped count to the selected material float key",
                "verified_instructions": {key: buy[key] for key in EXPECTED["buy"]},
            },
            "sale": {
                "entry": "0x00BB7918",
                "parameters": {"n1": "0 selects grass0–7; nonzero selects rock0–7", "n2": "material index 0–7", "n3": "requested amount"},
                "unit_price": "trunc(float32((100 + float32(6 * sf[gd11])) * base_price / 100))",
                "sale_bonus_input": {
                    "object": "root.sf",
                    "field_offset": "0xB0",
                    "key": gd11_literal["value"],
                    "native_string_literal": gd11_literal,
                    "read_call": {"address": "0x00BB7A44", "target": "mydicint.get_Item(System.String)"},
                    "missing_key_behavior": "The hash-pinned mydicint.get_Item returns Int64 zero when the backing dictionary lacks the key.",
                    "lifecycle_gap": "The index-11 showcrect1 upgrade callback is now mapped as a producer of root.sf['gd11']; other possible writers and original-app save/reload parity remain unverified.",
                },
                "insufficient_stock": "clamps requested amount to truncated(material balance); exits if fewer than one can be sold",
                "writes": "adds float32(unit price * count) to money and subtracts the count from the selected material float key",
                "verified_instructions": {key: sale[key] for key in EXPECTED["sale"]},
            },
            "closure_bindings": {"showbuy": {"n1_0": 0, "n1_1": 1}, "showsale": {"n1_0": 0, "n1_1": 1}},
        },
        "gd11_managed_literal_reference_scan": {
            "status": "PASS_HASH_PINNED_161_FILE_ASSEMBLY_CSHARP_SCAN",
            "file_count": len(isil_files),
            "corpus_sha256": isil_corpus_hash,
            "reference_count": len(gd11_references),
            "references_by_method": gd11_references,
            "scope": "Complete direct references to the resolved gd11 IL2CPP string-literal handle in the pinned Assembly-CSharp ISIL corpus. The showcrect1 dynamic gd+n writer is separately followed below; reflection, other dynamic patterns, native-generated writes, remote responses, and serialized data sources remain outside this scan.",
        },
        "gd11_upgrade_writer": sale_bonus_upgrade_path,
        "gongde_facilities": {
            "status": "PASS_HASH_PINNED_TRADITIONAL_CHINESE_GD0_GD11_FACILITY_LABELS_AND_EFFECTS",
            "localization_resource_sha256": EXPECTED_SHA256["gongde_localization"],
            "effect_array": "dns.gongdeeffect @ +0x350, Single[12]",
            "shared_upgrade_callback": "root+<>c__DisplayClass197_2.<showcrect1>b__16; dynamically writes sf['gd' + n.ToString()]",
            "native_callback_indices": list(range(12)),
            "localized_named_entries": [
                {"index": index, "key": f"gd{index}", "name": expected_gongde_names[index],
                 "description": expected_gongde_descriptions[index], "effect_percent_per_level": gongde_coefficients[index]}
                for index in range(12) if expected_gongde_names[index]
            ],
            "blank_callback_rows": [
                {"index": index, "key": f"gd{index}", "name": "", "description": "", "effect_percent_per_level": gongde_coefficients[index]}
                for index in (1, 3)
            ],
            "blank_native_indices": [1, 3],
            "limitations": ["Labels and effect descriptions are localized static assets; the analyzer does not claim live visual layout parity or independently confirm every effect's downstream gameplay consumer."],
        },
        "prototype_scope": {
            "implemented": "Sixteen rows use recovered localized material names and keys, exact recovered base prices, root.buy's tenfold purchase price, root.sale's root.sf['gd11'] sale-bonus level with verified dns.gongdeeffect[11] = 6, affordability/stock clamps, and synchronized local native float maps when available. The production page exposes all twelve shared callback indices: ten named facilities and the two blank-label, zero-coefficient gd1/gd3 rows. The shared showcrect1 callback debits sf.gongde and increments sf['gd' + index]. Safe Int64 level/balance values are preserved, while the level is converted to Int32 only at the dns.gongdecost call. gd0–gd10 effects enter root.rooteffect on the next processed xun; gd11 independently changes the next market quote.",
            "native_map_preservation": "The native importer copies every decoded sf entry; the local save stores nativeSaveMaps unchanged and native ZIP export forwards the complete maps object. Focused tests cover all localized facility indices and coefficients, shared callback/debit semantics, Int64-to-Int32 cost conversion, gd11 quote refresh, local-save round-trip, and encrypted native ZIP round-trip.",
            "not_compared": "Controlled original-app market screen, long-press repeat cadence, and save/reload results after transactions.",
        },
        "limitations": [
            "Transaction code is reconstructed from static ARM64 disassembly; controlled live input/output parity has not been observed.",
            "The sale-price input is root.sf['gd11']; its exact root.sale literal, field offset, dictionary getter, and missing-key result are pinned. The showcrect1 index-11 upgrade callback is now a hash-pinned producer; other possible writers and original-app save/reload parity remain unobserved. The prototype preserves this key across its import/local-save/native-export paths.",
            "The local fresh-game wallet and inventory are prototype defaults. Imported native float maps are used as the authoritative market balances when present.",
            "Long-press bulk repeat timing and the exact original rows/layout have not been compared in the running app.",
        ],
        "source_hashes": {key: value for key, value in EXPECTED_SHA256.items()},
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "output": str(OUTPUT), "tables": len(expected_tables), "materials": 16}, ensure_ascii=False))


if __name__ == "__main__":
    main()
