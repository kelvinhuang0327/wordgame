#!/usr/bin/env python3
"""Verify the native level-indexed equipment type and ID tables."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from decode_native_retarspeed_literals import resolve_literal_handle
from extract_static_game_data import add_target, adrp_target, macho_segments

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
EQUIP_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
MYOBJ_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/myobj.cs"
MYOBJ_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/myobj.txt"
EQUIP_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/equip.txt"
COND_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/cond.txt"
DICTIONARY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
RANDOM_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
RESOURCES_TW = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-gold-equipment-identity-analysis.json"
LEGACY_CREATION_ANALYSIS = PROJECT / "research/evidence/native-legacy-creation-analysis.json"
PERSON_CCOND_ANALYSIS = PROJECT / "research/evidence/native-person-ccond-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "equip_cs": "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530",
    "myobj_cs": "d1b11d9e19aab7bbf03ba6cafbd7e8f497d34ba99425480ab85aaac02b8a2be7",
    "myobj_isil": "3bc8ab267fb66e9b7269e8ad0318384ce587d1b0974652502efbb55644b3d072",
    "equip_isil": "10a36808fc505cfc6f233fd7ad8f7ebb9ee1ceef9c21a2b0bacff30a21c81f75",
    "cond_isil": "94d58250adf1510dbf28ee381f44bdd6323d6060e6348cba9f8606849fa6e260",
    "legacy_creation_analysis": "89212ac8848a8234f502f4917474b058579c0e2698cac7c75064038c3de86922",
    "person_ccond_analysis": "fa2398098fc32482709fe630fc056046a5b1d1edfae3567870c417f559378b12",
    "dictionary_isil": "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "random_isil": "31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b",
    "resources_tw": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
ETYPES = [0, 3, 4, 0, 1, 2, 3, 3, 1, 4]
EIDS = [99999, 99999, 99999, 99999, 99999, 99999, 99998, 99997, 99998, 99998]
EFFECT_OVERRIDES = [
    {}, {0: 1000}, {2: 500}, {8: 70}, {9: -100}, {10: 800},
    {6: 800, 7: 800}, {4: 400, 5: 400}, {0: 500, 8: 70}, {0: 500, 2: 500},
]
EXP_THRESHOLDS = [100, 218, 810, 1260, 2520, 6480, 10040, 43200, 144000, 144000]
GOLD_EQUIPMENT_NAMES = [None, "仙靈暖玉", "混元破天劍", "清心冠", "萬鸞金衣", "乘風仙履", "異火靈佩", "息壤玉環", "曦光靈甲", "太一劍"]
GOLD_EQUIPMENT_SOUL_NAMES = [None, "開陽", "瑤光", "玉衡", "天權", "天璣", "天璇", "天樞", "天乙", "紫微"]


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


def verify_instructions(label: str, actual: dict[str, str], expected: dict[str, str]) -> dict[str, str]:
    for address, instruction in expected.items():
        if actual.get(address.lower()) != instruction:
            raise ValueError(f"{label} {address}: expected {instruction!r}, found {actual.get(address.lower())!r}")
    return {address: actual[address.lower()] for address in expected}


def decode_literal_reference(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                             adrp_pc: int, add_pc: int, register: int, expected: str) -> dict:
    page = adrp_target(binary, adrp_pc, register)
    slot = add_target(binary, add_pc, register, page)
    literal = resolve_literal_handle(binary, metadata, slot, segments)
    if literal is None or literal["value"] != expected:
        raise ValueError(f"literal at {adrp_pc:#x}/{add_pc:#x} did not resolve to {expected!r}: {literal!r}")
    return {
        "adrp_instruction_va": hex(adrp_pc),
        "add_instruction_va": hex(add_pc),
        "global_string_literal_slot_va": hex(slot),
        "metadata_literal_index": literal["literal_index"],
        "metadata_encoded_usage": literal["encoded_usage"],
        "value": literal["value"],
    }


def main() -> None:
    paths = (
        (UNITY, "unityframework"), (METADATA, "metadata"), (DNS_ISIL, "dns_isil"),
        (PERSON_ISIL, "person_isil"), (DNS_CS, "dns_cs"), (PERSON_CS, "person_cs"),
        (EQUIP_CS, "equip_cs"), (MYOBJ_CS, "myobj_cs"), (MYOBJ_ISIL, "myobj_isil"),
        (EQUIP_ISIL, "equip_isil"), (COND_ISIL, "cond_isil"),
        (LEGACY_CREATION_ANALYSIS, "legacy_creation_analysis"),
        (PERSON_CCOND_ANALYSIS, "person_ccond_analysis"),
        (DICTIONARY_ISIL, "dictionary_isil"),
        (RANDOM_ISIL, "random_isil"), (FIELD_CANDIDATES, "field_candidates"),
        (RESOURCES_TW, "resources_tw"),
    )
    for path, key in paths:
        pinned(path, key)

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    resources = json.loads(RESOURCES_TW.read_text(encoding="utf-8"))
    counter_key_literal = decode_literal_reference(binary, metadata, segments, 0x00B43E0C, 0x00B43E10, 21, "tianti")
    equipment_name_prefix = decode_literal_reference(binary, metadata, segments, 0x00B2C524, 0x00B2C528, 0, "tianti")
    soul_name_prefix = decode_literal_reference(binary, metadata, segments, 0x00B2C530, 0x00B2C534, 0, "tiantis")
    if counter_key_literal["global_string_literal_slot_va"] != "0x1e70d40":
        raise ValueError(f"counter key literal slot changed: {counter_key_literal}")
    if equipment_name_prefix["global_string_literal_slot_va"] != counter_key_literal["global_string_literal_slot_va"]:
        raise ValueError(f"gold equipment name prefix no longer shares the tianti literal: {equipment_name_prefix}")
    if soul_name_prefix["global_string_literal_slot_va"] != "0x1e70d48":
        raise ValueError(f"gold equipment soul-name prefix slot changed: {soul_name_prefix}")
    if resources.get("tianti") != "天梯修復進度":
        raise ValueError(f"Traditional Chinese tianti label changed: {resources.get('tianti')!r}")
    for index in range(1, 10):
        if resources.get(f"tianti{index}") != GOLD_EQUIPMENT_NAMES[index]:
            raise ValueError(f"Traditional Chinese tianti{index} name changed")
        if resources.get(f"tiantis{index}") != GOLD_EQUIPMENT_SOUL_NAMES[index]:
            raise ValueError(f"Traditional Chinese tiantis{index} soul name changed")

    dns_text = DNS_ISIL.read_text(encoding="utf-8")
    person_text = PERSON_ISIL.read_text(encoding="utf-8")
    golden = method_instructions(dns_text, "equip goldequip(System.Int32 lv)")
    lvup = method_instructions(person_text, "System.Int32 lvup()")
    canlvup = method_instructions(person_text, "System.Boolean canlvup()")
    addday = method_instructions(person_text, "System.Void addday()")
    myobj = method_instructions(MYOBJ_ISIL.read_text(encoding="utf-8"), "System.Void .ctor()")
    equip = method_instructions(EQUIP_ISIL.read_text(encoding="utf-8"), "System.Void set_owner(System.Int32 value)")
    dictionary_text = DICTIONARY_ISIL.read_text(encoding="utf-8")
    dictionary_set = method_instructions(dictionary_text, "System.Void set_Item(TKey key, TValue value)")
    dictionary_contains = method_instructions(dictionary_text, "System.Boolean ContainsKey(TKey key)")
    dictionary_get = method_instructions(dictionary_text, "TValue get_Item(TKey key)")
    random_range = method_instructions(RANDOM_ISIL.read_text(encoding="utf-8"),
                                       "System.Int32 Range(System.Int32 minInclusive, System.Int32 maxExclusive)")
    equip_constructor = method_instructions(EQUIP_ISIL.read_text(encoding="utf-8"), "System.Void .ctor()")
    condition_constructor = method_instructions(COND_ISIL.read_text(encoding="utf-8"), "System.Void .ctor()")

    legacy_creation = json.loads(LEGACY_CREATION_ANALYSIS.read_text(encoding="utf-8"))
    person_ccond = json.loads(PERSON_CCOND_ANALYSIS.read_text(encoding="utf-8"))
    condition_constructor_report = legacy_creation.get("condition_constructor", {})
    expected_conditions = {"c0": [1] * 2, "c1": [1] * 8, "c2": [1] * 8, "c3": [1] * 9, "c4": [1] * 6}
    if legacy_creation.get("target", {}).get("unityframework_sha256") != EXPECTED_SHA256["unityframework"]:
        raise ValueError("condition constructor analysis targets a different UnityFramework")
    if legacy_creation.get("inputs", {}).get("cpp2il_cond", {}).get("sha256") != EXPECTED_SHA256["cond_isil"]:
        raise ValueError("condition constructor analysis does not pin the expected cond.txt")
    if condition_constructor_report.get("method") != "cond..ctor()" or condition_constructor_report.get("entry") != "0x00B33C04":
        raise ValueError(f"condition constructor identity changed: {condition_constructor_report!r}")
    for name, values in expected_conditions.items():
        if condition_constructor_report.get("arrays", {}).get(name, {}).get("values") != values:
            raise ValueError(f"condition constructor defaults changed for {name}")
    unconstrained_semantics = person_ccond.get("condition_arrays", {}).get("value_semantics", {}).get("1_or_other", "")
    if "unconstrained" not in unconstrained_semantics:
        raise ValueError(f"person.ccond value 1 is no longer verified as unconstrained: {unconstrained_semantics!r}")
    condition_sites = verify_instructions("cond..ctor", condition_constructor, {
        "0x00b33c6c": "MOVZ W1, 0x2",
        "0x00b33c84": "MOVZ W8, 0x1",
        "0x00b33c88": "STR W8, [X1 + 0x20]",
        "0x00b33cac": "STR W8, [X1 + 0x24]",
        "0x00b33cc0": "MOVZ W1, 0x8",
        "0x00b33cec": "MOVZ W1, 0x8",
        "0x00b33d18": "MOVZ W1, 0x9",
        "0x00b33d44": "MOVZ W1, 0x6",
    })
    equipment_constructor_sites = verify_instructions("equip..ctor", equip_constructor, {
        "0x00b2c9b4": "B 0xB34048",
    })

    verified_sites = {
        "dns.goldequip": verify_instructions("dns.goldequip", golden, {
            "0x00b2c570": "BL 0xB2C898",
            "0x00b2c58c": "LDR X20, [X8 + 0x18]",
            "0x00b2c5f0": "LDR X9, [X8 + 0x388]",
            "0x00b2c5f8": "LDRSW X10, [X31 + 0x4]",
            "0x00b2c5fc": "LDR W11, [X9 + 0x18]",
            "0x00b2c600": "CMP W10, W11",
            "0x00b2c608": "ADD X9, X9, X10, 0x2, LSL",
            "0x00b2c60c": "LDRSW X9, [X9 + 0x20]",
            "0x00b2c610": "STR W9, [X19 + 0x2C]",
            "0x00b2c614": "LDR X11, [X8 + 0x390]",
            "0x00b2c61c": "LDR W12, [X11 + 0x18]",
            "0x00b2c620": "CMP W10, W12",
            "0x00b2c628": "ADD X10, X11, X10, 0x2, LSL",
            "0x00b2c62c": "LDR W10, [X10 + 0x20]",
            "0x00b2c630": "STR W10, [X19 + 0x10]",
            "0x00b2c678": "STR W31, [X19 + 0x30]",
            "0x00b2c67c": "MOVZ W8, 0x7",
            "0x00b2c680": "STR W8, [X19 + 0x50]",
            "0x00b2c684": "MOVN W8, 0x1",
            "0x00b2c688": "STR W8, [X19 + 0x3C]",
            "0x00b2c718": "MOVZ W10, 0x43FA0000",
            "0x00b2c71c": "STR W10, [X8 + 0x20]",
            "0x00b2c728": "STR W10, [X8 + 0x28]",
            "0x00b2c75c": "MOVZ W9, 0x43FA0000",
            "0x00b2c760": "STR W9, [X8 + 0x28]",
            "0x00b2c7e4": "MOVZ W9, 0x447A0000",
            "0x00b2c7e8": "STR W9, [X8 + 0x20]",
            "0x00b2c7fc": "B 0xB2C864",
            "0x00b2c78c": "MOVZ W9, 0xC2C80000",
            "0x00b2c790": "STR W9, [X8 + 0x44]",
            "0x00b2c840": "MOVZ W9, 0x44480000",
            "0x00b2c844": "STR W9, [X8 + 0x48]",
            "0x00b2c7bc": "MOVZ W10, 0x44480000",
            "0x00b2c7c0": "STR W10, [X8 + 0x38]",
            "0x00b2c7cc": "STR W10, [X8 + 0x3C]",
            "0x00b2c814": "MOVZ W10, 0x43C80000",
            "0x00b2c818": "STR W10, [X8 + 0x30]",
            "0x00b2c824": "STR W10, [X8 + 0x34]",
            "0x00b2c85c": "MOVZ W10, 0x43FA0000",
            "0x00b2c860": "STR W10, [X8 + 0x20]",
            "0x00b2c86c": "MOVZ W9, 0x428C0000",
            "0x00b2c870": "STR W9, [X8 + 0x40]",
        }),
        "person.lvup": verify_instructions("person.lvup", lvup, {
            "0x00b43eac": "CMP X0, 0x65",
            "0x00b43eb0": "B.LT 0xB43F34",
            "0x00b43f20": "MOVZ W8, 0x64",
            "0x00b43f30": "BL 0xCC0444",
            "0x00b43f6c": "CMP W0, 0xA",
            "0x00b43f70": "B.GE 0xB44128",
            "0x00b44128": "MOVZ W8, 0x1",
            "0x00b44130": "MOVZ W8, 0xCCCD",
            "0x00b44134": "MOVK W8, 0xCCCC0000",
            "0x00b44148": "CMP W0, 0x64",
            "0x00b44150": "CSEL W22, W8, W9, CC",
            "0x00b4412c": "STUR W8, [X29 - 0x80]",
            "0x00b44168": "LDUR W8, [X29 - 0x80]",
            "0x00b4416c": "ADD W8, W8, 0x1",
            "0x00b44174": "CMP W8, W22",
            "0x00b44178": "B.GT 0xB43F74",
            "0x00b441e0": "ADD X8, X10, X12, 0x3, LSL",
            "0x00b441e4": "LDR X0, [X8 + 0x20]",
            "0x00b441ec": "ADD X8, X9, X11, 0x2, LSL",
            "0x00b441f0": "LDR W8, [X8 + 0x20]",
            "0x00b44200": "BL 0xCC0DE4",
            "0x00b44204": "TBNZ X0, 0x0, 0xB44168",
            "0x00b442a4": "LDUR W0, [X29 - 0x80]",
            "0x00b442a8": "BL 0xB2C4D4",
            "0x00b442c0": "MOV X21, X0",
            "0x00b442e0": "LDR W8, [X21 + 0x10]",
            "0x00b442fc": "BL 0xCC0444",
            "0x00b445bc": "MOV X0, X21",
            "0x00b445c0": "MOVN W1, 0x0",
            "0x00b445c4": "BL 0xB342DC",
        }),
        "person.addday": verify_instructions("person.addday", addday, {
            "0x00b0d818": "BL 0xB42180",
        }),
        "person.addday_levelup_gate": verify_instructions("person.addday", addday, {
            "0x00b0d808": "BL 0xB44FE8",
            "0x00b0d80c": "CBZ W0, 0xB0D824",
            "0x00b0d818": "BL 0xB42180",
        }),
        "person.canlvup": verify_instructions("person.canlvup", canlvup, {
            "0x00b45014": "LDR S8, [X19 + 0xD4]",
            "0x00b45028": "LDR X8, [X8 + 0x218]",
            "0x00b45030": "LDRSW X9, [X19 + 0xD8]",
            "0x00b45034": "LDR W10, [X8 + 0x18]",
            "0x00b45038": "CMP W9, W10",
            "0x00b4503c": "B.CS 0xB450A4",
            "0x00b45040": "ADD X8, X8, X9, 0x2, LSL",
            "0x00b45044": "LDR S0, [X8 + 0x20]",
            "0x00b45048": "SCVTF S0, S0",
            "0x00b4504c": "FCMP S8, S0",
            "0x00b45050": "CSET W0, GE",
        }),
        "person.lvup_progress": verify_instructions("person.lvup", lvup, {
            "0x00b43c28": "MOVZ W0, 0x7",
            "0x00b43c2c": "MOVZ W1, 0xE",
            "0x00b43c34": "BL 0x16E6780",
            "0x00b43e1c": "BL 0xB2B388",
            "0x00b43e5c": "ADD X8, X23, W20, SXTW",
            "0x00b43e80": "BL 0xCC0444",
            "0x00b43eac": "CMP X0, 0x65",
            "0x00b43f20": "MOVZ W8, 0x64",
            "0x00b43f30": "BL 0xCC0444",
            "0x00b43f68": "BL 0xB2B388",
            "0x00b43f70": "B.GE 0xB44128",
        }),
        "dns.goldequip_names": verify_instructions("dns.goldequip", golden, {
            "0x00b2c5a8": "BL 0xDF466C",
            "0x00b2c5c8": "BL 0xCC027C",
            "0x00b2c5d8": "STR X1, [X0 + 0x48]!",
            "0x00b2c6b0": "BL 0xDF466C",
            "0x00b2c6c8": "BL 0xCC027C",
            "0x00b2c6d4": "STR X1, [X0 + 0x58]!",
        }),
        "unity_random_range": verify_instructions("UnityEngine.Random.Range", random_range, {
            "0x016e6780": "STP X22, X21, [X31 - 0x30]!",
            "0x016e67b4": "MOV X20, X0",
            "0x016e67bc": "MOV X21, X1",
        }),
    }

    constructor_sites = verify_instructions("myobj..ctor", myobj, {
        "0x00b340a4": "BL 0xB33C04",
        "0x00b340ac": "STR X20, [X0 + 0x18]!",
        "0x00b340bc": "MOVZ W1, 0xB",
        "0x00b340c0": "BL 0xA549C4",
        "0x00b340cc": "STR X1, [X0 + 0x20]!",
    })
    condition_field_accesses = {
        address: instruction for address, instruction in golden.items()
        if re.search(r"\[X19\s*\+\s*0x18\]", instruction, re.IGNORECASE)
    }
    if condition_field_accesses:
        raise ValueError(f"dns.goldequip now accesses the inherited condition field: {condition_field_accesses}")
    owner_sites = verify_instructions("equip.set_owner", equip, {
        "0x00b34348": "TBNZ X20, 0x1F, 0xB343E0",
        "0x00b343e0": "STR W20, [X19 + 0x38]",
    })
    inventory_sites = {
        "Dictionary<TKey,TValue>.ContainsKey": verify_instructions("Dictionary.ContainsKey", dictionary_contains, {
            "0x00cc0de4": "STP X26, X25, [X31 - 0x50]!",
        }),
        "Dictionary<TKey,TValue>.set_Item": verify_instructions("Dictionary.set_Item", dictionary_set, {
            "0x00cc0444": "STP X28, X27, [X31 - 0x60]!",
        }),
        "Dictionary<TKey,TValue>.get_Item": verify_instructions("Dictionary.get_Item", dictionary_get, {
            "0x00cc027c": "STP X28, X27, [X31 - 0x60]!",
        }),
    }

    declarations = {
        "dns.cs": (
            (DNS_CS, "public static Int32[] exp; //Field offset: 0x218"),
            (DNS_CS, "public static Int32[] etypes; //Field offset: 0x388"),
            (DNS_CS, "public static Int32[] eids; //Field offset: 0x390"),
        ),
        "equip.cs": ((EQUIP_CS, "public int type; //Field offset: 0x2C"),),
        "myobj.cs": ((MYOBJ_CS, "public int id; //Field offset: 0x10"),),
        "person.cs": (
            (PERSON_CS, "public float _exp; //Field offset: 0xD4"),
            (PERSON_CS, "public int _level_l; //Field offset: 0xD8"),
        ),
    }
    for label, required in declarations.items():
        for path, declaration in required:
            if declaration not in path.read_text(encoding="utf-8"):
                raise ValueError(f"{label} declaration changed: {declaration}")

    field_data = json.loads(FIELD_CANDIDATES.read_text(encoding="utf-8"))
    native_fields = {row["name"]: row for row in field_data["direct_field_candidates"]}
    expected = {
        "exp": {
            "declared_type": "Int32[]", "native_field_offset": "0x218", "field_rva_status": "resolved",
            "field_rva_sha256": "03adfa3c2d4d53920fddbca0f98baf9549fc56869a36d142e3e682a76a3500a8",
            "native_array_length": len(EXP_THRESHOLDS), "typed_values": EXP_THRESHOLDS,
        },
        "etypes": {
            "declared_type": "Int32[]", "native_field_offset": "0x388", "field_rva_status": "resolved",
            "field_rva_sha256": "52a7570800fa89aba687c5bb39d88a31dc9ef2a796d692cb9fe635bf8ba85390",
            "native_array_length": len(ETYPES), "typed_values": ETYPES,
        },
        "eids": {
            "declared_type": "Int32[]", "native_field_offset": "0x390", "field_rva_status": "resolved",
            "field_rva_sha256": "9ef18eb38d24ae34bf0aad642c7ce04f9a19330d78d3f4796b9dbf4a360a5ead",
            "native_array_length": len(EIDS), "typed_values": EIDS,
        },
    }
    for name, required in expected.items():
        if name not in native_fields or any(native_fields[name].get(key) != value for key, value in required.items()):
            raise ValueError(f"dns.{name} FieldRVA metadata or values changed")

    mapping = [{
        "level_index": index,
        "type": ETYPES[index],
        "id": EIDS[index],
        "name_key": f"tianti{index}" if index > 0 else None,
        "localized_name": GOLD_EQUIPMENT_NAMES[index],
        "soul_name_key": f"tiantis{index}" if index > 0 else None,
        "localized_soul_name": GOLD_EQUIPMENT_SOUL_NAMES[index],
        "type1": 0,
        "level": 7,
        "maker": -2,
        "effect_length": 11,
        "effect_overrides": EFFECT_OVERRIDES[index],
    } for index in range(len(ETYPES))]
    evidence = {
        "status": "PASS_HASH_PINNED_GOLD_EQUIPMENT_TIANTI_PROGRESS_NAMES_AND_CONDITIONS",
        "subject": "dns.goldequip payload/names and person.lvup tianti progress/reward flow",
        "target": {
            "bundle_id": "com.hydrozoa.bac", "app_version": "1.368", "build": "4", "architecture": "arm64",
            "unityframework_sha256": EXPECTED_SHA256["unityframework"],
            "metadata_sha256": EXPECTED_SHA256["metadata"],
        },
        "tables": {
            "etypes": {"field": "dns.etypes", "type": "Int32[]", "offset": "0x388", "field_rva_sha256": native_fields["etypes"]["field_rva_sha256"], "values": ETYPES, "destination": "equip.type at +0x2C"},
            "eids": {"field": "dns.eids", "type": "Int32[]", "offset": "0x390", "field_rva_sha256": native_fields["eids"]["field_rva_sha256"], "values": EIDS, "destination": "equip.id (base myobj field at +0x10)"},
            "level_index_mapping": mapping,
        },
        "consumer_path": {
            "method": "dns.goldequip(System.Int32 lv)",
            "semantics": "Bounds-checks lv against dns.etypes/eids; writes identity, type1=0, level=7, maker=-2 and index-specific effects; it resolves tianti{lv} into equip._name and tiantis{lv} into equip.soulname.",
            "caller": "person.lvup() passes its loop index to dns.goldequip; person.addday() calls person.lvup().",
            "prototype_helpers": ["getNativeGoldEquipmentIdentity(level)", "getNativeGoldEquipmentKnownPayload(level)"],
            "verified_instruction_sites": {
                **verified_sites,
                "equip..ctor_condition_path": equipment_constructor_sites,
                "myobj..ctor": constructor_sites,
                "cond..ctor": condition_sites,
            },
            "condition_construction": {
                "field": "myobj.cond at +0x18",
                "constructor_chain": [
                    "dns.goldequip calls equip..ctor at 0x00B2C898",
                    "equip..ctor branches to base myobj..ctor at 0x00B34048",
                    "myobj..ctor creates cond via cond..ctor at 0x00B33C04 and stores it at +0x18",
                ],
                "defaults": expected_conditions,
                "interpretation": "Every condition entry defaults to 1; person.ccond treats values other than 0 and 2 as unconstrained. dns.goldequip has no direct access to the inherited condition field after construction, so the constructor defaults remain on the generated gold item.",
                "analysis_source": "research/evidence/native-legacy-creation-analysis.json",
                "analysis_sha256": EXPECTED_SHA256["legacy_creation_analysis"],
                "condition_semantics_analysis": "research/evidence/native-person-ccond-analysis.json",
                "condition_semantics_sha256": EXPECTED_SHA256["person_ccond_analysis"],
                "value_one_semantics": unconstrained_semantics,
                "cond_isil_sha256": EXPECTED_SHA256["cond_isil"],
                "condition_field_accesses_after_constructor": condition_field_accesses,
            },
            "name_resolution": {
                "name_prefix": equipment_name_prefix,
                "soul_name_prefix": soul_name_prefix,
                "dictionary_lookup_method": "Dictionary<TKey,TValue>.get_Item(TKey key) at 0x00CC027C",
                "name_destination": "equip._name at +0x48",
                "soul_name_destination": "equip.soulname at +0x58",
                "localized_label_key": "tianti",
                "localized_label": resources["tianti"],
                "resource_sha256": EXPECTED_SHA256["resources_tw"],
            },
        },
        "award_flow": {
            "method": "person.lvup()",
            "counter_key": {
                **counter_key_literal,
                "name": "tianti",
                "localized_label": resources["tianti"],
                "status": "RESOLVED_HASH_PINNED",
            },
            "progress_update": {
                "trigger": "person.addday calls person.canlvup(); canlvup returns _exp >= dns.exp[_level_l] for an in-range native level; only true enters person.lvup.",
                "eligibility_method": "person.canlvup",
                "eligibility_predicate": "person._exp >= dns.exp[person._level_l]",
                "eligibility_thresholds": {
                    "field": "dns.exp",
                    "field_offset": "0x218",
                    "field_rva_sha256": native_fields["exp"]["field_rva_sha256"],
                    "values": EXP_THRESHOLDS,
                    "person_exp_offset": "0xD4",
                    "person_level_index": "_level_l at +0xD8",
                },
                "random_method": "UnityEngine.Random.Range(System.Int32 minInclusive, System.Int32 maxExclusive)",
                "random_call": "person.lvup passes minInclusive=7 and maxExclusive=14; possible gains are 7 through 13.",
                "update_rule": "Adds the random gain to mydicint key tianti and writes the result back.",
                "cap_rule": "After the increment, a value >=101 is written as 100 before award lookup.",
                "prototype_helper": "getNativeTiantiProgressPlan(currentProgress, progressGain, existingIdentities)",
            },
            "counter_rule": "If the first mydicint lookup is >=101, person.lvup writes 100 and then reads the counter again. The award loop runs only when that later value is >=10.",
            "index_rule": "Iterates level indexes 1 through min(floor(counter/10), 9); index 0 is not in this loop.",
            "duplicate_rule": "For each index, checks dns.equips[etypes[index]].ContainsKey(eids[index]); an existing category/id pair skips creation.",
            "grant_rule": "For a missing pair, calls dns.goldequip(index), stores the result in the category/id dictionary, then calls equip.set_owner(-1).",
            "prototype_helper": "getNativeGoldEquipmentAwardPlan(counterValue, existingIdentities)",
            "verified_instruction_sites": {
                "person.lvup": {address: instruction for address, instruction in verified_sites["person.lvup"].items()
                                 if int(address, 16) >= 0x00B43EAC},
                "person.canlvup": verified_sites["person.canlvup"],
                "inventory_dictionary": inventory_sites,
                "equip.set_owner": owner_sites,
            },
            "mapped_examples": [
                {"counter": 9, "eligible_level_indexes": []},
                {"counter": 10, "eligible_level_indexes": [1]},
                {"counter": 29, "eligible_level_indexes": [1, 2]},
                {"counter": 100, "eligible_level_indexes": list(range(1, 10))},
                {"counter": 101, "effective_counter": 100, "eligible_level_indexes": list(range(1, 10))},
            ],
        },
        "source_hashes": EXPECTED_SHA256,
        "limitations": [
            "The person.canlvup threshold predicate is mapped and modeled when native inputs are known; Unity Random state/call order, full person.lvup outcome flow, save conversion, and complete UI interaction remain incomplete. The prototype applies tianti rewards on its explicitly selected native-level-up path, but full native level-up eligibility and shared random-stream parity are not reproduced.",
            "Static analysis does not establish controlled original-app runtime or exact reward-screen parity; equipped-slot conflict behavior remains outside this path.",
            "Static analysis does not establish controlled original-app runtime or equipment-screen parity.",
        ],
    }
    OUTPUT.write_text(f"{json.dumps(evidence, ensure_ascii=False, indent=2)}\n", encoding="utf-8")
    print(json.dumps({
        "status": evidence["status"], "table_values": len(ETYPES) + len(EIDS),
        "verified_instruction_sites": sum(map(len, verified_sites.values())),
        "verified_constructor_sites": len(constructor_sites) + len(equipment_constructor_sites) + len(condition_sites),
        "verified_inventory_sites": sum(map(len, inventory_sites.values())),
        "verified_owner_sites": len(owner_sites),
        "level_indexes": len(mapping), "report": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
