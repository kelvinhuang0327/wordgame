#!/usr/bin/env python3
"""Verify the native per-level protected-population cap and xun aggregate."""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYDICINT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicint.cs"
MYDICINT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
FRESH_START = PROJECT / "research/evidence/native-fresh-start-work-defaults-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-population-capacity-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "mydicint_cs": "a4e634940a922d008af6be45808ab5335312e18289358de65d0b63607c6b03b7",
    "mydicint_isil": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
PEOPLES = [100, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000, 300000, 300000]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pinned(path: Path, key: str) -> bytes:
    data = path.read_bytes()
    actual = sha256(data)
    if actual != EXPECTED_SHA256[key]:
        raise ValueError(f"{path} SHA-256 changed: {actual}")
    return data


def method_instructions(text: str, signature: str) -> dict[str, str]:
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
        if actual.get(address.lower()) != instruction:
            raise ValueError(f"{label} {address}: expected {instruction!r}, found {actual.get(address.lower())!r}")


def main() -> None:
    for path, key in (
        (UNITY, "unityframework"), (METADATA, "metadata"), (ROOT_ISIL, "root_isil"),
        (ROOT_CS, "root_cs"), (PERSON_CS, "person_cs"), (DNS_CS, "dns_cs"),
        (MYDICINT_CS, "mydicint_cs"), (MYDICINT_ISIL, "mydicint_isil"),
        (FIELD_CANDIDATES, "field_candidates"), (RESOURCES, "resources"),
    ):
        pinned(path, key)

    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    int_map_text = MYDICINT_ISIL.read_text(encoding="utf-8")
    root_showinfo = method_instructions(root_text, "System.Void showinfo0(System.Int32 type = 0)")
    root_showlrect0 = method_instructions(root_text, "System.Void showlrect0()")
    root_shownum = method_instructions(root_text, "System.String shownum(System.Int64 num)")
    root_ctoday = method_instructions(root_text, "System.Void ctoday()")
    root_ctor = method_instructions(root_text, "System.Void .ctor()")
    int_map_getter = method_instructions(int_map_text, "System.Int64 get_Item(System.String i)")
    verify_instructions(root_showinfo, {
        "0x00b86f1c": "LDR X8, [X8 + 0x280]",
        "0x00b86f24": "LDRSW X9, [X20 + 0xD8]",
        "0x00b86f2c": "CMP W9, W10",
        "0x00b86f38": "ADD X8, X8, X9, 0x2, LSL",
        "0x00b86f44": "BL 0xF5955C",
    }, "root.showinfo0")
    verify_instructions(root_showlrect0, {
        "0x00b65dac": "LDR X0, [X19 + 0xA8]",
        "0x00b65db0": "CBZ X0, 0xB65344",
        "0x00b65dc0": "LDR X1, [X8]",
        "0x00b65dc8": "BL 0xB2B388",
        "0x00b65dcc": "MOV X1, X0",
        "0x00b65dd0": "BL 0xB66314",
        "0x00b65dd4": "CBZ X21, 0xB65344",
        "0x00b65dec": "BLR X9",
    }, "root.showlrect0 ints.peoples display")
    verify_instructions(root_shownum, {
        "0x00b66370": "MOVZ W8, 0x270F",
        "0x00b66374": "CMP X19, X8",
        "0x00b66378": "B.LE 0xB66418",
        "0x00b6638c": "UCVTF D0, X19",
        "0x00b66390": "MOVZ X9, 0x8800",
        "0x00b66394": "MOVK X9, 0x40C30000",
        "0x00b66398": "FMOV D1, X9",
        "0x00b6639c": "FDIV D0, D0, D1",
        "0x00b663b0": "BL 0xF3E114",
        "0x00b663d8": "ADRP X8, 0x130B000",
        "0x00b663dc": "ADD X8, X8, 0x8A0",
        "0x00b663fc": "MOV X0, X19",
        "0x00b66418": "ADD X0, X31, 0x10",
        "0x00b66420": "BL 0xF5AB70",
    }, "root.shownum")
    verify_instructions(root_ctoday, {
        "0x00bcdcf4": "LDR X8, [X19 + 0x2A0]",
        "0x00bcdd08": "LDR X9, [X19 + 0x298]",
        "0x00bcdd58": "MOVI V0.16B, 0x0",
        "0x00bcdd60": "STP V0, V0, [X14 - 0x10]",
        "0x00bcdd64": "STP V0, V0, [X13 - 0x10]",
        "0x00bceba0": "LDRB W8, [X21 + 0x78]",
        "0x00bceba4": "TBNZ X8, 0x0, 0xBCEA74",
        "0x00bceba8": "LDRB W8, [X21 + 0x158]",
        "0x00bcebac": "TBZ X8, 0x0, 0xBCEBD8",
        "0x00bcebb0": "LDRB W8, [X21 + 0x60]",
        "0x00bcebb4": "CMP W8, 0x1",
        "0x00bcebb8": "B.NE 0xBCEA80",
        "0x00bcebd8": "LDRB W8, [X21 + 0x68]",
        "0x00bcebdc": "TBNZ X8, 0x0, 0xBCEA80",
        "0x00bcebe0": "LDRB W9, [X21 + 0x60]",
        "0x00bcebe4": "LDRB W8, [X21 + 0x136]",
        "0x00bcebe8": "TBZ X9, 0x0, 0xBCEC90",
        "0x00bcebec": "TBNZ X8, 0x0, 0xBCEC94",
        "0x00bcebf8": "LDRSW X9, [X21 + 0xD8]",
        "0x00bcec10": "ADD W9, W9, 0x1",
        "0x00bcf500": "LDR X8, [X8 + 0x280]",
        "0x00bcf508": "LDRSW X9, [X31 + 0xBC]",
        "0x00bcf518": "LDR X10, [X19 + 0x298]",
        "0x00bcf52c": "ADD X8, X8, X9, 0x2, LSL",
        "0x00bcf530": "LDR W8, [X8 + 0x20]",
        "0x00bcf534": "ADD X9, X10, X9, 0x2, LSL",
        "0x00bcf538": "LDR W9, [X9 + 0x20]",
        "0x00bcf548": "MUL W8, W9, W8",
        "0x00bcf558": "BL 0xB3C924",
    }, "root.ctoday")
    verify_instructions(root_ctoday, {
        "0x00bcf548": "MUL W8, W9, W8",
        "0x00bcf54c": "ADD X2, X0, W8, SXTW",
        "0x00bcf558": "BL 0xB3C924",
    }, "root.ctoday Int64 update")
    verify_instructions(root_ctor, {
        "0x00be1aa0": "MOVZ W1, 0xE",
        "0x00be1aa4": "BL 0xA549C4",
        "0x00be1aac": "STR X0, [X19 + 0x298]",
    }, "root.ctor")
    verify_instructions(int_map_getter, {
        "0x00b2b3e8": "BL 0xCC0DE4",
        "0x00b2b3ec": "CBZ W0, 0xB2B428",
        "0x00b2b428": "MOVZ X0, 0x0",
        "0x00b2b43c": "RET",
    }, "mydicint.get_Item missing-key default")

    root_cs = ROOT_CS.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    dns_cs = DNS_CS.read_text(encoding="utf-8")
    mydicint_cs = MYDICINT_CS.read_text(encoding="utf-8")
    if "public mydicint ints; //Field offset: 0xA8" not in root_cs:
        raise ValueError("root.ints declaration changed")
    if "public List<Int32>[] workpeople; //Field offset: 0x290" not in root_cs:
        raise ValueError("root.workpeople declaration changed")
    if "private Int32[] ctl; //Field offset: 0x298" not in root_cs:
        raise ValueError("root.ctl declaration changed")
    if "public Dictionary<String, Int64> re; //Field offset: 0x10" not in mydicint_cs:
        raise ValueError("mydicint storage type changed")
    if "public long get_Item(string i)" not in mydicint_cs or "public void set_Item(string i, long value)" not in mydicint_cs:
        raise ValueError("mydicint Int64 getter/setter declarations changed")
    if "public int _level_l; //Field offset: 0xD8" not in person_cs:
        raise ValueError("person._level_l declaration changed")
    for declaration in (
        "public bool _live; //Field offset: 0x60",
        "public bool _fly; //Field offset: 0x68",
        "public bool ispet; //Field offset: 0x78",
        "public bool _leave; //Field offset: 0x136",
        "public bool _guest; //Field offset: 0x158",
    ):
        if declaration not in person_cs:
            raise ValueError(f"person filter field changed: {declaration}")
    if "public static Int32[] peoples; //Field offset: 0x280" not in dns_cs:
        raise ValueError("dns.peoples declaration changed")

    candidate_evidence = json.loads(FIELD_CANDIDATES.read_text(encoding="utf-8"))
    candidate = next((row for row in candidate_evidence["direct_field_candidates"] if row["name"] == "peoples"), None)
    expected_candidate = {
        "declared_type": "Int32[]", "native_field_offset": "0x280", "field_rva_status": "resolved",
        "field_rva_sha256": "4df9e539b66d9758b4fe74de64ce520365945bbb7c4355fb24dca4e9d8909d8e",
        "native_array_length": len(PEOPLES), "typed_values": PEOPLES,
    }
    if candidate is None or any(candidate.get(key) != value for key, value in expected_candidate.items()):
        raise ValueError("dns.peoples FieldRVA metadata or values changed")

    sys.path.insert(0, str(PROJECT / "scripts"))
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from extract_static_game_data import file_offset_for_va, macho_segments, u32

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    showinfo_refs = scan_literal_references(
        binary, metadata, segments,
        parse_isil_method(root_text, "System.Void showinfo0(System.Int32 type = 0)"),
    )
    showlrect0_refs = scan_literal_references(binary, metadata, segments, parse_isil_method(root_text, "System.Void showlrect0()"))
    shownum_refs = scan_literal_references(binary, metadata, segments, parse_isil_method(root_text, "System.String shownum(System.Int64 num)"))
    ctoday_refs = scan_literal_references(binary, metadata, segments, parse_isil_method(root_text, "System.Void ctoday()"))

    def require_reference(references: list[dict], site: str, method: str) -> dict:
        expected_site = site.lower()
        found = next((row for row in references if row["value"] == "peoples" and row["reference_instructions"][0] == expected_site), None)
        if not found:
            raise ValueError(f"{method} no longer loads the native peoples resource at {site}")
        return found

    showinfo_literal = require_reference(showinfo_refs, "0xb86efc", "root.showinfo0")
    sidebar_peoples_literal = require_reference(showlrect0_refs, "0xb65d40", "root.showlrect0")
    ctoday_literal = require_reference(ctoday_refs, "0xbcf53c", "root.ctoday")
    shownum_pattern = next((row for row in shownum_refs if row["value"] == "0.00" and row["reference_instructions"][0] == "0xb6637c"), None)
    shownum_wan_literal = next((row for row in shownum_refs if row["value"] == "wan" and row["reference_instructions"][0] == "0xb663d8"), None)
    if not shownum_pattern or not shownum_wan_literal:
        raise ValueError("root.shownum format or wan suffix literal changed")
    raw_shownum_words = {
        address: u32(binary, file_offset_for_va(segments, address, 4))
        for address in (0xB66370, 0xB66374, 0xB66378, 0xB66390, 0xB66394, 0xB66398, 0xB6639C)
    }
    expected_shownum_words = {
        0xB66370: 0x5284E1E8, 0xB66374: 0xEB08027F, 0xB66378: 0x5400050D,
        0xB66390: 0xD2D10009, 0xB66394: 0xF2E81869, 0xB66398: 0x9E670121,
        0xB6639C: 0x1E611800,
    }
    if raw_shownum_words != expected_shownum_words:
        raise ValueError(f"root.shownum raw ARM64 words changed: {raw_shownum_words}")
    native_divisor_bits = 0x40C3880000000000
    native_divisor = struct.unpack(">d", native_divisor_bits.to_bytes(8, "big"))[0]
    if native_divisor != 10_000:
        raise ValueError("root.shownum division constant no longer decodes to 10,000")
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    if resources.get("peoples") != "庇護人數上限 " or resources.get("wan") != "萬":
        raise ValueError("Localized peoples label or wan suffix changed")

    startup_methods = {
        "root.newgame": "System.Void newgame()",
        "root.startgame9": "System.Void startgame9()",
        "root.startgame": "System.Void startgame()",
        "root.varinit": "System.Void varinit()",
    }
    startup_references = {}
    for name, signature in startup_methods.items():
        references = scan_literal_references(binary, metadata, segments, parse_isil_method(root_text, signature))
        peoples_references = [row for row in references if row["value"] == "peoples"]
        if peoples_references:
            raise ValueError(f"{name} now references the peoples integer key: {peoples_references}")
        startup_references[name] = {"peoples_literal_references": 0}
    fresh_start = json.loads(FRESH_START.read_text(encoding="utf-8"))
    fresh_int_map = fresh_start["fresh_w2_target_deputy_progress_defaults"]["fresh_dictionary_fields"]["ints"]
    if fresh_int_map.get("field_offset") != "0xA8" or fresh_int_map.get("empty_on_construction") is not True:
        raise ValueError("fresh root.ints dictionary is no longer verified empty at construction")
    fresh_direct_keys = fresh_start["fresh_w2_w6_count_defaults"]["startgame_direct_integer_setter_keys"]
    if "peoples" in fresh_direct_keys:
        raise ValueError("startgame direct integer setter inventory now includes peoples")

    evidence = {
        "status": "PASS_HASH_PINNED_NATIVE_PEOPLES_SIDEBAR_SHOWNUM_AND_INT64_XUN_UPDATE",
        "subject": "Native protected-population cap, aggregate sidebar display format, fresh balance, and root.ctoday Int64 aggregate write",
        "target": {
            "bundle_id": "com.hydrozoa.bac", "app_version": "1.368", "build": "4", "architecture": "arm64",
            "unityframework_sha256": EXPECTED_SHA256["unityframework"],
            "metadata_sha256": EXPECTED_SHA256["metadata"],
            "mydicint_isil_sha256": EXPECTED_SHA256["mydicint_isil"],
            "mydicint_cs_sha256": EXPECTED_SHA256["mydicint_cs"],
        },
        "table": {
            "field": "dns.peoples", "native_field_offset": "0x280", "type": "Int32[]",
            "field_rva_sha256": candidate["field_rva_sha256"], "values": PEOPLES,
            "index": "person._level_l at +0xD8", "display_label_key": "peoples",
            "display_label": resources["peoples"], "showinfo0_literal_reference": showinfo_literal,
        },
        "native_display_path": {
            "method": "root.showinfo0(System.Int32 type = 0)",
            "verified_instruction_sites": {
                address: root_showinfo[address.lower()]
                for address in ("0x00B86F1C", "0x00B86F24", "0x00B86F2C", "0x00B86F38", "0x00B86F44")
            },
            "semantics": "Bounds-checks person._level_l, reads dns.peoples[person._level_l], converts the value to text, and appends it after the peoples localization label.",
        },
        "sidebar_aggregate_display_path": {
            "method": "root.showlrect0()",
            "native_integer_field": "root.ints at +0xA8",
            "key": "peoples",
            "label": resources["peoples"],
            "value_formatter": "root.shownum(Int64)",
            "shownum_rule": {
                "raw_arm64_words": {hex(address): hex(word) for address, word in raw_shownum_words.items()},
                "signed_integer_branch": "value <= 9,999 returns the Int64's integer text without grouping or a suffix",
                "large_value_branch": "value > 9,999 converts to Double, divides by 10,000, formats with 0.00, and appends the localized wan suffix",
                "divisor": native_divisor,
                "format_literal": shownum_pattern,
                "suffix_literal": shownum_wan_literal,
                "suffix": resources["wan"],
            },
            "verified_instruction_sites": {
                address: root_showlrect0[address.lower()]
                for address in ("0x00B65DAC", "0x00B65DC0", "0x00B65DC8", "0x00B65DD0", "0x00B65DEC")
            },
            "peoples_literal_reference": sidebar_peoples_literal,
            "missing_key_behavior": "mydicint.get_Item returns Int64 zero; a fresh native integer map without peoples displays 0",
        },
        "native_aggregate_path": {
            "method": "root.ctoday()", "resource_literal_reference": ctoday_literal,
            "count_field": "root.ctl at +0x298 (Int32[14]), not root.workpeople at +0x290",
            "counter_reset": "root.ctoday clears root.ctl and root.ctl1 before rebuilding the roster counts",
            "person_filters": ["_live is true", "ispet is false", "_guest is false", "_fly is false", "_leave is false"],
            "ledger_type": "root.ints at +0xA8 is mydicint; mydicint.re at +0x10 is Dictionary<String, Int64> and set_Item accepts Int64.",
            "product_and_sum": "Each cap × ctl product is an ARM64 W-register multiply (Int32 wrap), sign-extended and added to the existing Int64 balance.",
            "semantics": "root.ctoday increments ctl[person._level_l] for each live, non-pet, non-guest, non-flying, non-leaving person. It then iterates dns.peoples, multiplies each cap by ctl[i], sign-extends each Int32 product into the current Int64 ints[peoples] value, and writes the Int64 result.",
            "prototype_status": "The xun update is modeled when the native int map and all roster flags and eligible nativeLevelL values are known. A missing peoples key starts at the verified mydicint.get_Item default of zero; unsupported or unsafe Int64 values leave the map unchanged.",
            "verified_instruction_sites": {
                address: root_ctoday[address.lower()]
                for address in ("0x00BCDCD4", "0x00BCDD08", "0x00BCDD58", "0x00BCDD60", "0x00BCDD64", "0x00BCEBA0", "0x00BCEBA4", "0x00BCEBA8", "0x00BCEBAC", "0x00BCEBB0", "0x00BCEBB4", "0x00BCEBB8", "0x00BCEBD8", "0x00BCEBDC", "0x00BCEBE0", "0x00BCEBE4", "0x00BCEBE8", "0x00BCEBEC", "0x00BCEBF8", "0x00BCEC10", "0x00BCF500", "0x00BCF508", "0x00BCF518", "0x00BCF52C", "0x00BCF530", "0x00BCF534", "0x00BCF538", "0x00BCF548", "0x00BCF558")
            },
        },
        "fresh_start_balance": {
            "routes": ["root.newgame", "root.startgame9"],
            "fresh_integer_dictionary": "root.ints +0xA8 is constructed empty by root.varinit",
            "direct_startgame_peoples_writes": 0,
            "startup_method_literal_scan": startup_references,
            "mydicint_missing_key_value": 0,
            "effective_ints_peoples_before_first_ctoday": 0,
            "first_update": "root.ctoday reads zero for the absent key, adds this xun's aggregate, and creates the key with set_Item",
        },
        "source_hashes": {key: EXPECTED_SHA256[key] for key in EXPECTED_SHA256},
        "limitations": [
            "The original main-sidebar display and number format are statically reconstructed; no controlled native-screen capture was available for pixel/layout comparison.",
            "The ints.peoples aggregate is separate from the visible float resource; controlled original-app aggregate output and other native cday behaviors remain outside this evidence.",
        ],
    }
    OUTPUT.write_text(f"{json.dumps(evidence, ensure_ascii=False, indent=2)}\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "table_values": len(PEOPLES), "report": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
