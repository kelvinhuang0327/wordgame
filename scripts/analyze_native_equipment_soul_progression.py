#!/usr/bin/env python3
"""Verify dns.soul and dns.lv_soul consumers in person.addday."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-equipment-soul-progression-analysis.json"
UNITYFRAMEWORK = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
RANDOM_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
EQUIP_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
DATA_SOURCE = PROJECT / "src/data.mjs"
PERSON_CCOND_EVIDENCE = PROJECT / "research/evidence/native-person-ccond-analysis.json"
EXPECTED_PERSON_CCOND_EVIDENCE_SHA256 = "fa2398098fc32482709fe630fc056046a5b1d1edfae3567870c417f559378b12"
SOUL_FACE_EVIDENCE = PROJECT / "research/evidence/native-equipment-soul-face-analysis.json"

EXPECTED = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "random_isil": "31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "equip_cs": "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530",
    "static_data": "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
}


def read_pinned(path: Path, key: str) -> bytes:
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != EXPECTED[key]:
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
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", body, re.MULTILINE
        )
    }


def require_instruction(instructions: dict[str, str], address: str, expected: str) -> None:
    actual = instructions.get(address.lower())
    if actual != expected:
        raise ValueError(f"Expected {address} {expected!r}; found {actual!r}")


def main() -> None:
    ccond_evidence_raw = PERSON_CCOND_EVIDENCE.read_bytes()
    ccond_evidence_sha256 = hashlib.sha256(ccond_evidence_raw).hexdigest()
    if ccond_evidence_sha256 != EXPECTED_PERSON_CCOND_EVIDENCE_SHA256:
        raise ValueError("native person.ccond evidence changed; refresh the soul progression cross-reference pin")
    ccond_evidence = json.loads(ccond_evidence_raw)
    addequipeff = ccond_evidence.get("person_addequipeff", {})
    if addequipeff.get("raw_slice_sha256") != "608c7fe5f5f11e846ffce58c35ad14a127d446f97f06a49e396f05750260e6b3":
        raise ValueError("person.addequipeff ARM64 method slice is not pinned to the expected soul refresh helper")
    soul_face_evidence_raw = SOUL_FACE_EVIDENCE.read_bytes()
    soul_face_evidence_sha256 = hashlib.sha256(soul_face_evidence_raw).hexdigest()
    soul_face_evidence = json.loads(soul_face_evidence_raw)
    soul_face_generation = soul_face_evidence.get("dns_randomsoulface", {})
    soul_face_completion = soul_face_evidence.get("person_addday_completion", {})
    runtime_face_dictionary = soul_face_evidence.get("runtime_face_dictionary", {})
    if soul_face_evidence.get("status") != "PASS_HASH_PINNED_SOUL_FACE_GENERATION_AND_QUEUE" \
        or soul_face_generation.get("raw_slice", {}).get("sha256") != "f0b90b88b35834827b503b78bde88a09f4ffe6c56b56d521f192b794f14337ed" \
        or soul_face_evidence.get("native_save_queue", {}).get("raw_slice", {}).get("sha256") != "a39177e24027a3327b40369a24de0a893d7f329eb2e9058c6a5b69a08c2bcaec" \
        or runtime_face_dictionary.get("target_collection") != "dns.equipsface[equip.type][equip.id]" \
        or soul_face_completion.get("equipment_id_source") != "equip.id at +0x10 (prototype nativeId when present)" \
        or soul_face_completion.get("save_queue_category_source") != "equip.type at +0x2C":
        raise ValueError("dns.randomsoulface and root.savenewequipface evidence is not pinned to the expected soul completion flow")

    pinned_paths = {
        "unityframework": UNITYFRAMEWORK,
        "person_isil": PERSON_ISIL,
        "root_isil": ROOT_ISIL,
        "dns_isil": DNS_ISIL,
        "random_isil": RANDOM_ISIL,
        "person_cs": PERSON_CS,
        "dns_cs": DNS_CS,
        "equip_cs": EQUIP_CS,
        "static_data": STATIC_DATA,
        "field_candidates": FIELD_CANDIDATES,
    }
    sources = {key: read_pinned(path, key) for key, path in pinned_paths.items()}
    person_text = sources["person_isil"].decode("utf-8")
    root_text = sources["root_isil"].decode("utf-8")
    dns_text = sources["dns_isil"].decode("utf-8")
    random_text = sources["random_isil"].decode("utf-8")
    person_cs = sources["person_cs"].decode("utf-8")
    dns_cs = sources["dns_cs"].decode("utf-8")
    equip_cs = sources["equip_cs"].decode("utf-8")
    static = json.loads(sources["static_data"])
    candidates = json.loads(sources["field_candidates"])
    data_source = DATA_SOURCE.read_text(encoding="utf-8")
    addday = method_instructions(person_text, "System.Void addday()")
    save_new_equip = method_instructions(root_text, "System.Void savenewequip(equip e1)")
    dns_ctor = method_instructions(dns_text, "System.Void .cctor()")
    unity_random_value = method_instructions(random_text, "System.Single get_value()")

    arrays = {
        "soul": static["static_arrays"]["soul"],
        "lv_soul": static["static_arrays"]["lv_soul"],
    }
    expected_values = {
        "soul": [0, 0, 0, 0, 0, 0, 120000, 36000, 36000],
        "lv_soul": list(range(1, 12)),
    }
    expected_offsets = {"soul": "0x250", "lv_soul": "0x258"}
    expected_array_sizes = {"soul": 9, "lv_soul": 11}
    for name, field in arrays.items():
        if field.get("dns_field_offset") != expected_offsets[name]:
            raise ValueError(f"dns.{name} field offset changed")
        if field.get("native", {}).get("native_array_length") != expected_array_sizes[name]:
            raise ValueError(f"dns.{name} native array length changed")
        if field.get("field_rva", {}).get("values_int32") != expected_values[name]:
            raise ValueError(f"dns.{name} static values changed")
        if f"public static Int32[] {name}; //Field offset: {expected_offsets[name]}" not in dns_cs:
            raise ValueError(f"Cpp2IL declaration for dns.{name} changed")
    if "public static int effectlength; //Field offset: 0x380" not in dns_cs:
        raise ValueError("Cpp2IL declaration for dns.effectlength changed")

    expected_candidate_uses = {
        "soul": "person.addday.slot4.soul_threshold_by_equipment_level",
        "lv_soul": "person.addday.slot4.soul_gain_by_person_level",
    }
    recovered_candidates = {
        row["name"]: row for row in candidates["direct_field_candidates"]
    }
    for name, use in expected_candidate_uses.items():
        if recovered_candidates[name].get("native_field_offset") != expected_offsets[name]:
            raise ValueError(f"Static candidate dns.{name} offset changed")
        fragment = f"{name}: Object.freeze({{"
        field_start = data_source.find(fragment)
        field_end = data_source.find("}),", field_start)
        if field_start < 0 or field_end < 0 or f"runtimeUse: '{use}'" not in data_source[field_start:field_end]:
            raise ValueError(f"Prototype candidate dns.{name} consumer annotation changed")

    for declaration in (
        "public Int32[] equip; //Field offset: 0xC8",
        "public int _level_l; //Field offset: 0xD8",
    ):
        if declaration not in person_cs:
            raise ValueError(f"Pinned person field declaration changed: {declaration}")
    for declaration in (
        "public bool soulb; //Field offset: 0x29",
        "public int level; //Field offset: 0x50",
        "public int soul; //Field offset: 0x54",
    ):
        if declaration not in equip_cs:
            raise ValueError(f"Pinned equipment field declaration changed: {declaration}")

    for address, instruction in {
        "0x00b30cc0": "BL 0xE86EB0",
        "0x00b30ccc": "STR X19, [X8 + 0x250]",
        "0x00b30cf4": "BL 0xE86EB0",
        "0x00b30d00": "STR X19, [X8 + 0x258]",
    }.items():
        require_instruction(dns_ctor, address, instruction)

    for address, instruction in {
        "0x00b0d3a8": "LDRB W8, [X19 + 0x158]",
        "0x00b0d3ac": "TBNZ X8, 0x0, 0xB0D75C",
        "0x00b0d3b0": "LDR X8, [X19 + 0xC8]",
        "0x00b0d3bc": "CMP W9, 0x4",
        "0x00b0d3c4": "LDR W8, [X8 + 0x30]",
        "0x00b0d3cc": "B.EQ 0xB0D75C",
        "0x00b0d4a8": "LDR W8, [X21 + 0x50]",
        "0x00b0d4ac": "CMP W8, 0x6",
        "0x00b0d4b4": "LDRB W8, [X21 + 0x29]",
        "0x00b0d4b8": "TBNZ X8, 0x0, 0xB0D75C",
        "0x00b0d4c4": "LDR W22, [X21 + 0x54]",
        "0x00b0d4e0": "LDR X9, [X8 + 0x258]",
        "0x00b0d4e8": "LDRSW X10, [X19 + 0xD8]",
        "0x00b0d4f8": "ADD X9, X9, X10, 0x2, LSL",
        "0x00b0d4fc": "LDR W9, [X9 + 0x20]",
        "0x00b0d500": "ADD W9, W9, W22",
        "0x00b0d504": "STR W9, [X21 + 0x54]",
        "0x00b0d508": "LDR X8, [X8 + 0x250]",
        "0x00b0d510": "LDRSW X10, [X21 + 0x50]",
        "0x00b0d520": "ADD X8, X8, X10, 0x2, LSL",
        "0x00b0d524": "LDR W8, [X8 + 0x20]",
        "0x00b0d528": "CMP W9, W8",
        "0x00b0d52c": "B.LT 0xB0D75C",
        "0x00b0d530": "MOVZ W8, 0x1",
        "0x00b0d534": "STRB W8, [X21 + 0x29]",
        "0x00b0d53c": "BL 0x16E6848",
        "0x00b0d540": "FMOV S1, 0.5",
        "0x00b0d544": "FCMP S0, S1",
        "0x00b0d548": "MOVZ W8, 0x3",
        "0x00b0d54c": "MOVZ W9, 0x4",
        "0x00b0d550": "CSEL W22, W9, W8, GT",
        "0x00b0d5fc": "FMOV S8, 3",
        "0x00b0d624": "LDR S0, [X8 + 0x20]",
        "0x00b0d628": "FMUL S0, S0, S8",
        "0x00b0d62c": "STR S0, [X8 + 0x20]",
        "0x00b0d648": "LDRSW X9, [X8 + 0x380]",
        "0x00b0d678": "BL 0xB7765C",
        "0x00b0d680": "STRB W8, [X21 + 0x28]",
        "0x00b0d684": "MOV X0, X19",
        "0x00b0d68c": "BL 0xB3F500",
        "0x00b0d6ac": "BL 0xB9ACE0",
        "0x00b0d6d8": "MOVZ W9, 0x21",
        "0x00b0d6dc": "STR W9, [X1 + 0x24]",
        "0x00b0d6e8": "LDR W8, [X21 + 0x10]",
        "0x00b0d6ec": "STR W8, [X1 + 0x28]",
        "0x00b0d6f8": "BL 0xB452A4",
        "0x00b0d724": "MOVZ W9, 0x21",
        "0x00b0d728": "STR W9, [X1 + 0x20]",
        "0x00b0d734": "LDUR W9, [X19 + 0x28]",
        "0x00b0d738": "STR W9, [X1 + 0x24]",
        "0x00b0d744": "LDR W8, [X21 + 0x10]",
        "0x00b0d748": "STR W8, [X1 + 0x28]",
        "0x00b0d758": "BL 0xB72B70",
    }.items():
        require_instruction(addday, address, instruction)
    for address, instruction in {
        "0x016E6848": "STP X20, X19, [X31 - 0x20]!",
        "0x016E6858": "LDR X0, [X19 + 0x2E8]",
        "0x016E6868": "BR X0",
    }.items():
        require_instruction(unity_random_value, address, instruction)

    for address, instruction in {
        "0x00b776a8": "STRB W31, [X19 + 0x28]",
        "0x00b776ac": "MOV X0, X19",
        "0x00b776b0": "MOVZ X1, 0x0",
        "0x00b776b4": "BL 0x173EC80",
        "0x00b776dc": "LDRSW X9, [X19 + 0x2C]",
        "0x00b7771c": "B 0xB29F14",
    }.items():
        require_instruction(save_new_equip, address, instruction)
    for address, instruction in {
        "0x00b0d678": "BL 0xB7765C",
        "0x00b0d67c": "MOVZ W8, 0x1",
        "0x00b0d680": "STRB W8, [X21 + 0x28]",
        "0x00b0d68c": "BL 0xB3F500",
        "0x00b0d6a0": "LDR W2, [X21 + 0x10]",
        "0x00b0d6a4": "MOVZ W1, 0x4",
        "0x00b0d6ac": "BL 0xB9ACE0",
    }.items():
        require_instruction(addday, address, instruction)
    if "public static mylist<String>[] saveequipsface; //Field offset: 0xA0" not in dns_cs:
        raise ValueError("dns.saveequipsface field declaration or native offset changed")
    if "public bool onchange; //Field offset: 0x28" not in equip_cs or "public int type; //Field offset: 0x2C" not in equip_cs:
        raise ValueError("equip.onchange or equip.type field declaration changed")
    native_save_queue = soul_face_evidence.get("native_save_queue", {})
    if native_save_queue.get("behavior") != "JsonUtility.ToJson(face) is appended to the selected type's List<String>." \
        or native_save_queue.get("target_collection") != "dns.saveequipsface[equip.type]" \
        or native_save_queue.get("dns_field_offset") != "0xA0":
        raise ValueError("savenewequipface queue semantics are not pinned to the expected native collection")

    evidence = {
        "subject": "Native dns.soul and dns.lv_soul progression in person.addday",
        "status": "PASS_HASH_PINNED_STATIC_RECOVERY_AND_CONSUMER",
        "target": {
            "application": "/Applications/建立门派.app/Wrapper/ProductName.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED["unityframework"],
        },
        "person_addday_equipment_soul_progression": {
            "method": "person.addday()",
            "slot_index": 4,
            "slot_description": "fifth equipment slot",
            "native_gate": "non-guest person; equip[4] exists; equipment.level >= 6; equipment.soulb == false",
            "per_call_update": "equipment.soul += dns.lv_soul[person._level_l]",
            "completion_gate": "updated equipment.soul >= dns.soul[equipment.level]",
            "completion_write": "equipment.soulb = true",
            "tables": {
                "soul": {
                    "offset": "0x250",
                    "values": arrays["soul"]["field_rva"]["values_int32"],
                    "consumer_role": "threshold indexed by equipped item level",
                    "initializer_calls": {"initialize_array": "0x00B30CC0", "static_store": "0x00B30CCC"},
                },
                "lv_soul": {
                    "offset": "0x258",
                    "values": arrays["lv_soul"]["field_rva"]["values_int32"],
                    "consumer_role": "per-addday gain indexed by person._level_l",
                    "initializer_calls": {"initialize_array": "0x00B30CF4", "static_store": "0x00B30D00"},
                },
            },
            "equipment_fields": {"level": "0x50", "soul": "0x54", "soulb": "0x29"},
            "person_fields": {"equip": "0xC8", "_level_l": "0xD8", "_guest": "0x158"},
            "verified_instructions": {address: addday[address.lower()] for address in (
                "0x00b0d3a8", "0x00b0d3ac", "0x00b0d3b0", "0x00b0d3bc",
                "0x00b0d3c4", "0x00b0d3cc", "0x00b0d4a8", "0x00b0d4ac",
                "0x00b0d4b4", "0x00b0d4b8", "0x00b0d4c4", "0x00b0d4e0",
                "0x00b0d4e8", "0x00b0d4f8", "0x00b0d4fc", "0x00b0d500",
                "0x00b0d504", "0x00b0d508", "0x00b0d510", "0x00b0d520",
                "0x00b0d524", "0x00b0d528", "0x00b0d52c", "0x00b0d530",
                "0x00b0d534", "0x00b0d53c", "0x00b0d540", "0x00b0d544",
                "0x00b0d548", "0x00b0d54c", "0x00b0d550", "0x00b0d5fc",
                "0x00b0d624", "0x00b0d628", "0x00b0d62c", "0x00b0d648",
                "0x00b0d678", "0x00b0d680", "0x00b0d684", "0x00b0d68c", "0x00b0d6ac",
                "0x00b0d6d8", "0x00b0d6dc", "0x00b0d6e8", "0x00b0d6ec",
                "0x00b0d6f8", "0x00b0d724", "0x00b0d728", "0x00b0d734",
                "0x00b0d738", "0x00b0d744", "0x00b0d748", "0x00b0d758",
            )},
            "completion_branch": {
                "selector": {
                    "random_method": "UnityEngine.Random.get_value()",
                    "comparison": "Random.value > 0.5 selects code 4; otherwise code 3",
                    "instructions": ["0x00B0D53C", "0x00B0D540", "0x00B0D544", "0x00B0D548", "0x00B0D54C", "0x00B0D550"],
                },
                "equipment_effects": {
                    "vector_field_offset": "0x20",
                    "vector_length_field": "dns.effectlength at 0x380",
                    "per_value_multiplier": 3.0,
                    "instructions": ["0x00B0D5FC", "0x00B0D624", "0x00B0D628", "0x00B0D62C", "0x00B0D648"],
                },
                "history": {
                    "event_id": 33,
                    "personal_input_payload": [0, 33, "equipment.id"],
                    "sect_payload": [33, "person.id", "equipment.id"],
                    "instructions": ["0x00B0D6D8", "0x00B0D6DC", "0x00B0D6E8", "0x00B0D6EC", "0x00B0D6F8", "0x00B0D724", "0x00B0D728", "0x00B0D734", "0x00B0D738", "0x00B0D744", "0x00B0D748", "0x00B0D758"],
                },
                "soul_face": {
                    "method": "dns.randomsoulface(type)",
                    "face_selector_values": [3, 4],
                    "result_vector": "Int32[22]",
                    "draw_count": 6,
                    "equipment_id_index": 0,
                    "equipment_id_source": "equip.id at +0x10",
                    "runtime_face_dictionary": "dns.equipsface[equip.type][equip.id] via Dictionary.set_Item",
                    "save_method": "root.savenewequipface(face, type)",
                    "save_collection": "dns.saveequipsface[equip.type]",
                    "queue_category_source": "equip.type at +0x2C",
                    "instructions": ["0x00B0D56C", "0x00B0D580", "0x00B0D584", "0x00B0D5D0", "0x00B0D5E4", "0x00B0D5F0"],
                    "analysis": "research/evidence/native-equipment-soul-face-analysis.json",
                },
                "savenewequip": {
                    "method": "root.savenewequip(equip)",
                    "order": [
                        "set equip.onchange=false",
                        "serialize equip with JsonUtility.ToJson",
                        "select dns.saveequipsface[equip.type]",
                        "append the serialized string to the selected List<String>",
                    ],
                    "queue_field_offset": "dns.saveequipsface at 0xA0",
                    "equipment_fields": {"onchange": "0x28", "type": "0x2C"},
                    "person_addday_caller_order": [
                        "call root.savenewequip at 0x00B0D678",
                        "restore equip.onchange=true at 0x00B0D680",
                        "refresh effects through person.addequipeff at 0x00B0D68C",
                    ],
                    "instructions": ["0x00B776A8", "0x00B776B4", "0x00B776DC", "0x00B7771C", "0x00B0D678", "0x00B0D680", "0x00B0D68C"],
                    "analysis": "research/evidence/native-equipment-soul-face-analysis.json",
                    "prototype_scope": "Serialized category queue append is modeled; subsequent queue transport/flush and server-side persistence are not established.",
                },
                "equipment_panel_refresh": {
                    "method": "root.flashequipbt(type, num)",
                    "arguments": {"type": 4, "num": "equipment.id at +0x10"},
                    "call_order": "Called after savenewequip, onchange restoration, and person.addequipeff.",
                    "instructions": ["0x00B0D6A0", "0x00B0D6A4", "0x00B0D6AC"],
                    "prototype_scope": "The disciple detail re-renders the fifth-slot gear's soul progress and the awakened x3 effect state; original Unity child-control updates, portrait rendering, and animation are not established.",
                },
                "unresolved_helper_bodies": ["0x00B9ACE0"],
            },
        },
        "prototype": {
            "consumer_annotation": "Both static tables are now identified in NATIVE_STATIC_FIELD_CANDIDATES.",
            "runtime_behavior": "PARTIALLY_MODELED; advanceSeason adds the verified fifth-slot soul gain and threshold, six-draw 22-slot randomsoulface payload, native-ID keyed category face map, JSON-string save queue indexed by equip.type, 3x complete equipment-effect vector update, condition-gated effect refresh, and event-33 personal/sect history payloads. UI exposes soul progress and modeled awakenings.",
            "unmodeled_completion_behavior": [
                "The generated face vector and its runtime/save collections are modeled, but its final mapping into the original equipment portrait renderer remains unresolved.",
                "person.addequipeff at 0x00B3F500 is modeled with its recovered per-item person.ccond gate, c1 scaling, and effect-tail rebuild; records without full nativeConditions retain an explicitly incomplete estimate. The savenewequip JSON-string append to the category queue is modeled; queue transport/flush and server-side persistence are unknown. person.addday calls flashequipbt with category 4 and the native equipment ID after refreshing effects; the prototype re-renders the fifth-slot soul state, while exact Unity child controls, portrait mapping, and animation remain unresolved.",
                "UnityEngine.Random is injected from the prototype RNG; Unity's original shared random stream was not replayed.",
            ],
        },
        "sources": [
            {"path": "research/evidence/native-person-ccond-analysis.json", "sha256": ccond_evidence_sha256},
            {"path": "research/evidence/native-equipment-soul-face-analysis.json", "sha256": soul_face_evidence_sha256},
            {"path": "Frameworks/UnityFramework.framework/UnityFramework", "sha256": EXPECTED["unityframework"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt", "sha256": EXPECTED["person_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt", "sha256": EXPECTED["root_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt", "sha256": EXPECTED["dns_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt", "sha256": EXPECTED["random_isil"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs", "sha256": EXPECTED["person_cs"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs", "sha256": EXPECTED["dns_cs"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs", "sha256": EXPECTED["equip_cs"]},
            {"path": "research/evidence/recovered-static-game-data.json", "sha256": EXPECTED["static_data"]},
            {"path": "research/evidence/native-static-data-candidates.json", "sha256": EXPECTED["field_candidates"]},
            {"path": "src/data.mjs", "sha256": hashlib.sha256(DATA_SOURCE.read_bytes()).hexdigest()},
            {"path": "src/game.mjs", "sha256": hashlib.sha256((PROJECT / "src/game.mjs").read_bytes()).hexdigest()},
            {"path": "src/main.mjs", "sha256": hashlib.sha256((PROJECT / "src/main.mjs").read_bytes()).hexdigest()},
        ],
        "known_limits": [
            "The downstream portrait presentation/equipment lookup, save-queue transport/flush, and exact flashequipbt child-control and animation behavior remain unresolved.",
            "No controlled original-app runtime comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"verified dns.soul/lv_soul person.addday consumers; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
