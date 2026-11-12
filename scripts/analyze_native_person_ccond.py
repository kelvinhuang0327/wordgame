#!/usr/bin/env python3
"""Verify the native person.ccond rule against the pinned 1.368 build."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_UNITY_SHA256,
    UNITY,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-person-ccond-analysis.json"
GHIDRA_PATH = PROJECT / "research/evidence/native-person-ccond-ghidra-evidence.json"
TARGET = {
    "app": "/Applications/建立门派.app",
    "bundle_id": "com.hydrozoa.bac",
    "version": "1.368 build 4",
    "architecture": "arm64",
    "unityframework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
}
GHIDRA_FILE_SHA256 = "3fb6bb9c951c89519a0d4662365455186633e8f4482a16d277cc36e8c20faa42"
CPP2IL_INPUTS = {
    "person": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt",
        "sha256": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    },
    "cond": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/cond.txt",
        "sha256": "94d58250adf1510dbf28ee381f44bdd6323d6060e6348cba9f8606849fa6e260",
    },
    "root": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
        "sha256": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    },
    "equip": {
        "path": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/equip.txt",
        "sha256": "10a36808fc505cfc6f233fd7ad8f7ebb9ee1ceef9c21a2b0bacff30a21c81f75",
    },
}
TYPE_METADATA = {
    "path": PROJECT / "research/evidence/il2cpp-game-types.json",
    "sha256": "fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb",
}
DEATH_ANALYSIS = {
    "path": PROJECT / "research/evidence/native-person-death-analysis.json",
    "sha256": "236986b87efedb089f9d301a5507b9f1c4df2dcbaddebef819a5522e776da99d",
    "deadfly_evidence_sha256": "6387ce9100c3433672cec9423398566da844d0aa7b4f661cf81783dfa99ebe54",
}
DEADFLY_GHIDRA_PATH = PROJECT / "research/evidence/native-person-deadfly-ghidra-evidence.json"
PERSON_EFFECT_EVIDENCE = {
    "path": PROJECT / "research/evidence/native-person-effect-vectors-analysis.json",
    "sha256": "dd7c10bc48c683e6954790ad539a38f0d82b2c27f3f001ce9effb0a9f1ee5417",
}
PROCEDURES = {
    "person.ccond": {
        "entry": "0x00B3FBD4",
        "length": 0x544,
        "slice_sha256": "b3e3db7bf4ee82568ed301486705c08fc14220230e84e3bdb7f3aa1f476ba63a",
        "evidence_id": "ev_35919d975e7189503adf39f911f5b84941f1737f91e915e40e781489eadfdd8c",
    },
    "person.addlegacyeff": {
        "entry": "0x00B3F8A8",
        "length": 0x32C,
        "slice_sha256": "00ee567a3aa063dc133e624141ac0e5a9db04f86390f80ea5db4833bb5c33c58",
        "evidence_id": "ev_c57a72baebba47fa057e4304ef7c811963abf7803cfe51b849942475883c9ac8",
    },
}
EQUIPMENT_EFFECT_REFRESH = {
    "entry": "0x00B3F500",
    "end": "0x00B3F868",
    "length": 0x368,
    "slice_sha256": "608c7fe5f5f11e846ffce58c35ad14a127d446f97f06a49e396f05750260e6b3",
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_instruction(binary, segments, address):
    offset = file_offset_for_va(segments, address, 4)
    return struct.unpack_from("<I", binary, offset)[0]


def require_tokens(text, tokens, source):
    missing = [token for token in tokens if token not in text]
    if missing:
        raise ValueError(f"{source} is missing expected evidence tokens: {missing}")


def method_body(text, signature):
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line.startswith("Method: ")]
    for position, start in enumerate(starts):
        if lines[start] == f"Method: {signature}":
            end = starts[position + 1] if position + 1 < len(starts) else len(lines)
            return "\n".join(lines[start:end])
    raise ValueError(f"Cpp2IL listing has no method {signature}")


def load_pinned_text(name, pin):
    raw = pin["path"].read_bytes()
    digest = sha256(raw)
    if digest != pin["sha256"]:
        raise ValueError(f"{name} listing SHA-256 changed: expected {pin['sha256']}, got {digest}")
    return raw.decode("utf-8"), {
        "path": str(pin["path"].relative_to(PROJECT)),
        "sha256": digest,
        "byte_length": len(raw),
    }


def main():
    raw_binary = UNITY.read_bytes()
    unity_hash = sha256(raw_binary)
    if unity_hash != EXPECTED_UNITY_SHA256 or unity_hash != TARGET["unityframework_sha256"]:
        raise ValueError("UnityFramework SHA-256 differs from the pinned 1.368 build 4 target")
    segments = macho_segments(raw_binary)

    slices = {}
    for name, pin in PROCEDURES.items():
        address = int(pin["entry"], 16)
        offset = file_offset_for_va(segments, address, pin["length"])
        digest = sha256(raw_binary[offset:offset + pin["length"]])
        if digest != pin["slice_sha256"]:
            raise ValueError(f"{name} source slice SHA-256 changed")
        slices[name] = {**pin, "file_offset": offset}

    equipment_effect_start = int(EQUIPMENT_EFFECT_REFRESH["entry"], 16)
    equipment_effect_offset = file_offset_for_va(segments, equipment_effect_start, EQUIPMENT_EFFECT_REFRESH["length"])
    equipment_effect_slice = raw_binary[equipment_effect_offset:equipment_effect_offset + EQUIPMENT_EFFECT_REFRESH["length"]]
    if sha256(equipment_effect_slice) != EQUIPMENT_EFFECT_REFRESH["slice_sha256"]:
        raise ValueError("person.addequipeff source slice SHA-256 changed")

    words = {
        "person.ccond": {
            "person_equip_array_length": (0x00B3FC34, 0xB9401909),
            "person_equip_slot_four": (0x00B3FC40, 0xB9403108),
            "slot_four_item_type_scalar": (0x00B3FD2C, 0xB9403115),
            "person_linggen_scalar": (0x00B3FE44, 0xB9408289),
            "person_level_l_scalar": (0x00B3FEA8, 0xB940DA8B),
        },
        "root.createquip": {
            "type_and_type1_pair_store": (0x00B770CC, 0x2905A27C),
            "maker_store": (0x00B770D4, 0xB9003E69),
            "level_store": (0x00B770D0, 0xB9005275),
        },
    }
    for group in words.values():
        for label, (address, expected) in group.items():
            actual = read_instruction(raw_binary, segments, address)
            if actual != expected:
                raise ValueError(f"{label} ARM64 word changed at {address:#x}: {actual:#010x}")

    listings = {}
    texts = {}
    for name, pin in CPP2IL_INPUTS.items():
        texts[name], listings[name] = load_pinned_text(name, pin)
    metadata_raw = TYPE_METADATA["path"].read_bytes()
    if sha256(metadata_raw) != TYPE_METADATA["sha256"]:
        raise ValueError("IL2CPP type metadata evidence SHA-256 changed")
    metadata = json.loads(metadata_raw)

    ccond_listing = method_body(texts["person"], "System.Boolean ccond(cond c0)")
    addlegacy_listing = method_body(texts["person"], "System.Void addlegacyeff()")
    addequipeff_listing = method_body(texts["person"], "System.Void addequipeff()")
    ctor_listing = method_body(texts["cond"], "System.Void .ctor()")
    createquip_listing = method_body(texts["root"], "equip createquip(System.Int32 lv, System.Int32 maker, System.Int32 type0 = -1)")
    deadfly_listing = method_body(texts["person"], "System.Void deadfly()")
    set_legacy_listing = method_body(texts["person"], "System.Void set_legacy(System.Int32 value)")
    require_tokens(ccond_listing, (
        "0x00B3FC40 LDR W8, [X8 + 0x30]",
        "0x00B3FD2C LDR W21, [X8 + 0x30]",
        "0x00B3FEE0 LDR X8, [X19 + 0x30]",
        "0x00B3FEC0 LDR W11, [X9, X8, LSL #2]",
    ), "person.ccond disassembly")
    require_tokens(ctor_listing, (
        "0x00B33C6C MOVZ W1, 0x2",
        "0x00B33CC0 MOVZ W1, 0x8",
        "0x00B33CEC MOVZ W1, 0x8",
        "0x00B33D18 MOVZ W1, 0x9",
        "0x00B33D44 MOVZ W1, 0x6",
    ), "cond..ctor disassembly")
    require_tokens(createquip_listing, (
        "0x00B770CC STP W28, W8, [X19 + 0x2C]",
        "0x00B770D0 STR W21, [X19 + 0x50]",
        "0x00B770D4 STR W9, [X19 + 0x3C]",
    ), "root.createquip disassembly")
    require_tokens(deadfly_listing, (
        "0x00B46408 BL 0xB3FBD4",
        "0x00B4640C CBZ W0, 0xB462EC",
        "Call person.ccond, X0, X1",
        "Move [X0+208], W8",
        "Call person.addlegacyeff, X0",
    ), "person.deadfly disassembly and ISIL")
    require_tokens(set_legacy_listing, (
        "0x00B40120 STR W1, [X0 + 0xD0]",
        "0x00B4012C B 0xB3F8A8",
        "Call person.addlegacyeff, X0",
    ), "person.set_legacy disassembly and ISIL")
    require_tokens(addlegacy_listing, (
        "0x00B3F958 MOVI V0.16B, 0x0",
        "0x00B3F960 STP V0, V0, [X12 - 0x10]",
        "0x00B3F984 STR W31, [X8], #0x4",
        "0x00B3FA2C BL 0xB3FBD4",
        "0x00B3FA58 CMP W8, 0x2",
        "0x00B3FAF8 FDIV S8, S0, S1",
        "0x00B3FB04 FMOV S8, 1",
        "0x00B3FB08 MOVZ W22, 0x8",
        "0x00B3FB7C FMUL S0, S8, S0",
        "0x00B3FB80 FADD S0, S9, S0",
        "0x00B3FB84 STR S0, [X23, X22, LSL #2]",
        "0x00B3FBA8 LDRSW X9, [X8 + 0x380]",
    ), "person.addlegacyeff disassembly")
    require_tokens(addequipeff_listing, (
        "0x00B3F624 CMP X22, 0x5",
        "0x00B3F6A4 LDR X1, [X21 + 0x18]",
        "0x00B3F6AC BL 0xB3FBD4",
        "0x00B3F6B4 LDRB W8, [X21 + 0x40]",
        "0x00B3F6B8 TBNZ X8, 0x0, 0xB3F620",
        "0x00B3F748 FDIV S8, S1, S0",
        "0x00B3F76C LDRSW X8, [X8 + 0x380]",
        "0x00B3F7A8 FMUL S1, S8, S1",
        "0x00B3F7AC FADD S0, S0, S1",
        "0x00B3F7B0 STR S0, [X8, X27, LSL #2]",
    ), "person.addequipeff disassembly")

    equipment_effect_words = {
        "five_slot_loop": (0x00B3F624, 0xF10016DF),
        "ccond_call": (0x00B3F6AC, 0x9400014A),
        "damaged_equipment_check": (0x00B3F6B8, 0x3707FB48),
        "factor_division": (0x00B3F748, 0x1E201828),
        "effect_vector_length": (0x00B3F76C, 0xB9838108),
        "effect_multiply": (0x00B3F7A8, 0x1E210901),
        "effect_accumulate": (0x00B3F7AC, 0x1E212800),
        "effect_store": (0x00B3F7B0, 0xBC3B7900),
    }
    for label, (address, expected) in equipment_effect_words.items():
        actual = read_instruction(raw_binary, segments, address)
        if actual != expected:
            raise ValueError(f"{label} ARM64 word changed at {address:#x}: {actual:#010x}")

    person_effect_raw = PERSON_EFFECT_EVIDENCE["path"].read_bytes()
    if sha256(person_effect_raw) != PERSON_EFFECT_EVIDENCE["sha256"]:
        raise ValueError("native person effect-vector evidence SHA-256 changed")
    person_effect_evidence = json.loads(person_effect_raw)
    person_effect_vectors = person_effect_evidence.get("person_effect_vectors", {})
    if person_effect_vectors.get("length") != 11:
        raise ValueError("native person effect-vector width is no longer 11")
    effect2_field = next((field for field in person_effect_vectors.get("fields", [])
                          if field.get("name") == "_effect2"), None)
    if effect2_field != {
        "name": "_effect2",
        "offset": "0x108",
        "allocation_length_immediate": "0xB",
        "allocation_call_va": "0x00B4CD48",
    }:
        raise ValueError("native _effect2 field evidence changed")

    metadata_types = metadata.get("game_types", [])
    equip_type = next((item for item in metadata_types if item.get("name") == "equip"), None)
    if equip_type is None:
        raise ValueError("IL2CPP type evidence is missing equip")
    equip_fields = {field.get("name"): field for field in equip_type.get("fields", [])}
    if not {"type", "type1", "_owner", "maker"}.issubset(equip_fields):
        raise ValueError("IL2CPP equip field names changed")

    death_analysis_raw = DEATH_ANALYSIS["path"].read_bytes()
    if sha256(death_analysis_raw) != DEATH_ANALYSIS["sha256"]:
        raise ValueError("person death analysis evidence SHA-256 changed")
    death_analysis = json.loads(death_analysis_raw)
    deadfly_pin = death_analysis.get("evidence", {}).get("person_deadfly", {})
    if deadfly_pin.get("file_sha256") != DEATH_ANALYSIS["deadfly_evidence_sha256"]:
        raise ValueError("person.deadfly analysis evidence identity changed")
    deadfly_evidence_raw = DEADFLY_GHIDRA_PATH.read_bytes()
    if sha256(deadfly_evidence_raw) != DEATH_ANALYSIS["deadfly_evidence_sha256"]:
        raise ValueError("person.deadfly Ghidra evidence SHA-256 changed")
    deadfly_evidence = json.loads(deadfly_evidence_raw)
    deadfly_record = next((record for record in deadfly_evidence.get("records", [])
                           if record.get("parameters", {}).get("procedure", "").lower() == "0xb45bc0"), None)
    if deadfly_record is None or deadfly_record.get("provider", {}).get("id") != "ghidra":
        raise ValueError("person.deadfly Ghidra procedure evidence is missing")

    evidence_raw = GHIDRA_PATH.read_bytes()
    evidence_hash = sha256(evidence_raw)
    if evidence_hash != GHIDRA_FILE_SHA256:
        raise ValueError(f"Ghidra evidence file SHA-256 changed: expected {GHIDRA_FILE_SHA256}, got {evidence_hash}")
    bundle = json.loads(evidence_raw)
    if len(bundle.get("records", [])) != len(PROCEDURES):
        raise ValueError("Ghidra evidence must contain exactly ccond and addlegacyeff")
    records = {}
    for record in bundle["records"]:
        address = record.get("parameters", {}).get("procedure")
        name = next((key for key, pin in PROCEDURES.items() if pin["entry"].lower() == str(address).lower()), None)
        if name is None:
            raise ValueError(f"unexpected Ghidra procedure in evidence: {address}")
        pin = PROCEDURES[name]
        if (record.get("evidence_id") != pin["evidence_id"]
                or record.get("subject", {}).get("digest", {}).get("sha256") != pin["slice_sha256"]
                or record.get("provider", {}).get("id") != "ghidra"):
            raise ValueError(f"{name} Ghidra evidence identity changed")
        records[name] = record

    ccond_pseudo = records["person.ccond"]["raw_result"]["value"]
    addlegacy_pseudo = records["person.addlegacyeff"]["raw_result"]["value"]
    require_tokens(ccond_pseudo, (
        "if (*(int *)(lVar4 + 0x30) == -1)",
        "uVar3 = (ulong)*(uint *)(CONCAT44(uStack_3c,local_40) + 0x30);",
        "if (iVar2 == 3)",
        "if (iVar2 == 4)",
        "param_1 + 0x88",
        "param_1 + 0x80",
        "param_1 + 0xd8",
        "if (*piVar6 == 0)",
        "*piVar6 == 2",
    ), "person.ccond Ghidra pseudocode")
    require_tokens(addlegacy_pseudo, (
        "param_1 + 0xf8",
        "param_1 + 0x108",
        "param_1 + 0xd0",
    ), "person.addlegacyeff Ghidra pseudocode")

    result = {
        "evidence_version": 1,
        "target": TARGET,
        "authority": "REA Ghidra pseudocode and Cpp2IL ARM64 listings, checked against hash-pinned UnityFramework instruction slices",
        "inputs": {
            **listings,
            "il2cpp_type_metadata": {
                "path": str(TYPE_METADATA["path"].relative_to(PROJECT)),
                "sha256": TYPE_METADATA["sha256"],
            },
            "person_death_analysis": {
                "path": str(DEATH_ANALYSIS["path"].relative_to(PROJECT)),
                "sha256": DEATH_ANALYSIS["sha256"],
                "deadfly_evidence_path": str(DEADFLY_GHIDRA_PATH.relative_to(PROJECT)),
                "deadfly_evidence_sha256": DEATH_ANALYSIS["deadfly_evidence_sha256"],
                "deadfly_evidence_id": deadfly_record["evidence_id"],
            },
            "ghidra_evidence": {
                "path": str(GHIDRA_PATH.relative_to(PROJECT)),
                "sha256": evidence_hash,
                "records": {
                    name: {
                        "evidence_id": records[name]["evidence_id"],
                        "entry": PROCEDURES[name]["entry"],
                        "slice_sha256": PROCEDURES[name]["slice_sha256"],
                    }
                    for name in PROCEDURES
                },
            },
            "person_effect_vectors": {
                "path": str(PERSON_EFFECT_EVIDENCE["path"].relative_to(PROJECT)),
                "sha256": PERSON_EFFECT_EVIDENCE["sha256"],
            },
            "unityframework_sha256": unity_hash,
        },
        "condition_arrays": {
            "lengths": {f"c{index}": length for index, length in enumerate((2, 8, 8, 9, 6))},
            "native_fields": {f"c{index}": hex(0x10 + index * 8) for index in range(5)},
            "value_semantics": {
                "0": "forbid the selected sex/flag/scalar value",
                "1_or_other": "no comparison branch; treated as unconstrained by person.ccond",
                "2": "require the selected sex/flag/scalar value",
            },
            "c0": "For sex code 3, c0 index 0 is selected; for sex code 4, index 1 is selected; other returned sex codes skip c0.",
            "c1": "Each of eight person lgs flags is checked against the same c1 index: 0 forbids a present flag and 2 requires it.",
            "c2": "The scalar person._linggen at +0x80 is the selected index in c2[8].",
            "c3": "The scalar person._level_l at +0xD8 is the selected index in c3[9].",
            "c4": {
                "scalar_source": "The fifth person.equip entry; -1 supplies the native no-item sentinel, otherwise the looked-up item integer at +0x30 is used.",
                "likely_field_name": "equip.type1",
                "field_name_status": "INFERRED: root.createquip stores a pair at +0x2C/+0x30 and IL2CPP metadata declares adjacent Int32 fields type/type1; the metadata report does not include direct instance offsets.",
                "length": 6,
            },
            "returns_true_only_after_all_present_arrays_pass": True,
        },
        "person_deadfly_legacy": {
            "static_flow": "For each apprentice with empty _legacy, deadfly calls root.checklive, retrieves the source legacy condition, and invokes person.ccond. A matching apprentice receives the source legacy ID through the native legacy setter and person.addlegacyeff; Ghidra flow continues the apprentice loop, so this is not limited to the equipment heir.",
            "setter_behavior": "person.set_legacy stores the ID, sets the native changed flag, then calls person.addlegacyeff.",
            "unresolved": [
                "The full source legacy records/effect arrays are not available as a verified local dataset.",
                "The recovered addlegacyeff effect-vector rule is implemented as a pure helper but is not connected to deadfly because native legacy record identity, source records, and heir state are not represented.",
                "The controlled original-app display/history result for events 17/18 remains unobserved.",
                "The product label and persisted value source for equip object +0x30 remain inferred from the createquip store/layout pair.",
            ],
        },
        "person_addlegacyeff": {
            "destination": "person._effect2",
            "destination_field_offset": "0x108",
            "vector_length": 11,
            "initialization": "Clears the native _effect2 vector before looking up and checking the assigned legacy record.",
            "condition_gate": "Calls person.ccond(legacy.cond); a mismatch returns with the cleared effect vector.",
            "linggen_factor": {
                "numerator": "count of active person.lgs[i] where legacy.cond.c1[i] == 2",
                "denominator": "count of active person.lgs flags",
                "when_numerator_is_zero": 1,
                "otherwise": "float32(numerator / denominator)",
            },
            "effect_write": "For i from 8 through dns.effectlength - 1 (10), float32(_effect2[i] + float32(legacy.effect[i] * factor)); _effect2 was cleared first.",
            "raw_instruction_range": "0x00B3F8A8-0x00B3FBD0",
            "raw_slice_sha256": PROCEDURES["person.addlegacyeff"]["slice_sha256"],
            "verification": "Hash-pinned Cpp2IL listing and UnityFramework method slice, checked against the native 11-slot field analysis and Ghidra function identity.",
        },
        "person_addequipeff": {
            "destination": "person._effect1",
            "destination_field_offset": "0x100",
            "vector_length": 11,
            "slot_loop": "Iterates person.equip[0..4]; missing equipment, failed person.ccond(equip.cond), or equip.mar=true skips that item's effect contribution.",
            "condition_gate": "Calls person.ccond with each equipped item's cond before checking the damaged flag.",
            "linggen_factor": {
                "numerator": "count of active person.lgs[i] where equipment.cond.c1[i] == 2",
                "denominator": "count of active person.lgs flags",
                "when_numerator_is_zero": 1,
                "otherwise": "float32(numerator / denominator)",
            },
            "effect_write": "For i from 8 through dns.effectlength - 1 (10), float32(_effect1[i] + float32(equipment.effect[i] * factor)); _effect1 is cleared before the five-slot rebuild.",
            "raw_instruction_range": f"{EQUIPMENT_EFFECT_REFRESH['entry']}-{EQUIPMENT_EFFECT_REFRESH['end']}",
            "raw_slice_sha256": EQUIPMENT_EFFECT_REFRESH["slice_sha256"],
            "verified_instruction_words": {label: {"address": hex(address), "word": hex(word)} for label, (address, word) in equipment_effect_words.items()},
            "verification": "Hash-pinned ARM64 method slice and Cpp2IL listing; ccond behavior is independently pinned by the person.ccond evidence in this report.",
        },
        "prototype": {
            "helpers": [
                "src/game.mjs:nativePersonMatchesCondition",
                "src/game.mjs:calculateNativeLegacyEffects",
                "src/game.mjs:applyNativeLegacyEffects",
                "src/game.mjs:nativeEquipmentConditionMatch",
                "src/game.mjs:getNativeEquipmentEffectTotals",
                "src/game.mjs:refreshNativePersonEffectVectors",
            ],
            "ccond_result_domain": [True, False, None],
            "effect_result_domain": ["applied", "condition-mismatch", "unknown-native-legacy-inputs"],
            "unknown_behavior": "Returns unknown when a required condition, effect vector, native lgs array, or native effect-vector width is missing or malformed.",
            "equipment_effect_integration": "Imported equipment with complete nativeConditions now passes the recovered person.ccond gate before its effect tail is added; mismatches are excluded, while missing inputs retain the prior estimated contribution and mark totals incomplete.",
            "integration_status": "The comparator and addlegacyeff vector mutation are implemented for an explicitly supplied, fully known record; equipment effect totals now use the recovered condition gate. deadfly integration awaits verified native record IDs/data and explicit inherited-legacy state.",
        },
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Verified ccond arrays {result['condition_arrays']['lengths']}, addequipeff equipment gating, the addlegacyeff vector rule, two Ghidra method slices, and the deadfly inheritance cross-reference; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
