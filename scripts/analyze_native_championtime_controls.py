#!/usr/bin/env python3
"""Map the shipped championtime seed, display, and button-gating flow."""

from __future__ import annotations

import hashlib
import json
import re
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
    file_offset_for_va,
    macho_segments,
    sha256,
)
from decode_native_retarspeed_literals import scan_literal_references  # noqa: E402

ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ENTERCHAMPION_STATE_MACHINE = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__enterchampion_d__149.txt"
SELECTABLE = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.UI/UnityEngine/UI/Selectable.txt"
EQUIP_CLASS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
STATIC_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
OUTPUT = PROJECT / "research/evidence/native-championtime-controls-analysis.json"
EXPECTED_ROOT_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_ENTERCHAMPION_SHA256 = "648654cb8d7aff0972498f8fb6dce790abab959aff0c89ac1b0a8b640e934a3e"
EXPECTED_SELECTABLE_SHA256 = "35a5a8e16ff01fc026acf306b97406d8b81b81a6b9acef8c4def83e12528a796"
EXPECTED_EQUIP_CLASS_SHA256 = "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530"

EXPECTED_WORDS = {
    0x00B6F3B4: 0x97FEEFF5,  # mydicint.get_Item, preceding gate value
    0x00B6F3B8: 0xF1000C1F,  # CMP gate value with 3
    0x00B6F3BC: 0x5400010B,  # B.LT to hidden-button/countdown path
    0x00B6F3D0: 0x97FEEFEE,  # mydicint.get_Item championtime
    0x00B6F3D4: 0xF100041F,  # CMP championtime with 1
    0x00B6F3D8: 0x54000C0D,  # B.LE to visible-button path
    0x00B6F410: 0x942DF61D,  # GameObject.SetActive(false), gamebt
    0x00B6F448: 0x942DF60F,  # GameObject.SetActive(true), gametext
    0x00B6F590: 0x942DF5BD,  # GameObject.SetActive(true), gamebt
    0x00B6F5C8: 0x942DF5AF,  # GameObject.SetActive(false), gametext
    0x00B6F5E4: 0x97FEEF69,  # mydicint.get_Item freeequip
    0x00B6F5E8: 0xF100041F,  # CMP freeequip with 1
    0x00B6F5EC: 0x5400034B,  # B.LT to disabled championship-button path
    0x00B6F608: 0x97FEEF60,  # mydicint.get_Item allneimen
    0x00B6F628: 0x97FEEF58,  # mydicint.get_Item neimen
    0x00B6F62C: 0xEB0002BF,  # CMP allneimen with neimen
    0x00B6F630: 0x5400012D,  # B.LE to disabled championship-button path
    0x00B6F64C: 0x52800021,  # MOVZ W1, 1, enable interactable
    0x00B6F66C: 0x52800001,  # MOVZ W1, 0, disable interactable
    0x00B6F674: 0x94372822,  # UnityEngine.UI.Selectable.set_interactable
    0x00BCFAC8: 0x52800016,  # initialize freeequip accumulator
    0x00BCFADC: 0xF100173F,  # CMP category index with 5
    0x00BCFAE0: 0x540014A0,  # B.EQ after the five equip categories
    0x00BCFCE0: 0x39410108,  # load equip.mar at +0x40
    0x00BCFCE4: 0x52000108,  # invert mar to count undamaged equipment
    0x00BCFCE8: 0x0B0802D6,  # add undamaged flag to freeequip accumulator
    0x00BCFD88: 0x93407EC2,  # pass freeequip count to ints map setter
    0x00BCFD90: 0x97FDB2E5,  # mydicint.set_Item freeequip
    0x00BCDCE8: 0x94000D4F,  # root.ctoday -> root.ccrect0
    0x00BCDCF0: 0x9400116A,  # root.ctoday -> root.ccrect1
    0x00BD13C8: 0xF1000C1F,  # CMP waimen with 3
    0x00BD13CC: 0x5400010B,  # B.LT, skips the championtime floor check
    0x00B82760: 0xB981B122,  # dns.championtime load
    0x00B82770: 0x97FEE86D,  # mydicint.set_Item championtime
    0x00BD13E0: 0x97FD67EA,  # mydicint.get_Item championtime
    0x00BD13E4: 0xF100081F,  # CMP championtime with 2
    0x00BD13E8: 0x5400034B,  # B.LT secondary gate
    0x00BD1400: 0x97FD67E2,  # mydicint.get_Item championtime before decrement
    0x00BD140C: 0xD1000402,  # SUB X2, X0, 1
    0x00BD1418: 0x97FDAD43,  # mydicint.set_Item decremented championtime
    0x00BD142C: 0x97FD67D7,  # mydicint.get_Item after decrement
    0x00BD1430: 0xF100001F,  # CMP decremented championtime with 0
    0x00BD1434: 0x540000EC,  # B.GT skips floor write
    0x00BD144C: 0x97FDAD36,  # mydicint.set_Item floor value 1
}

EXPECTED_CHAMPIONTIME_REFERENCES = {
    "System.Void startgame()": [0x00B56BDC, 0x00B570BC],
    "System.Void showcrect00()": [0x00B6ECE0, 0x00B6F3A4],
    "System.Void showchampion1()": [0x00B823B8, 0x00B82750],
    "System.Void ccrect0()": [0x00BD134C, 0x00BD13B4],
}

EXPECTED_WAIMEN_REFERENCES = {
    "System.Void showcrect00()": [0x00B6ECA4, 0x00B6F394],
    "System.Void ccrect0()": [0x00BD1340, 0x00BD13AC],
}

EXPECTED_CHAMPIONSHIP_ENTRY_REFERENCES = {
    "freeequip": [0x00B6EBA8, 0x00B6F5D4],
    "neimen": [0x00B6EC14, 0x00B6F618],
    "allneimen": [0x00B6ECF8, 0x00B6F5F8],
}

EXPECTED_FREEEQUIP_REFERENCES = [0x00BCDB74, 0x00BCFD7C]


def raw_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def parse_methods(text: str) -> dict[str, list[tuple[int, str]]]:
    methods: dict[str, list[tuple[int, str]]] = {}
    method = None
    instructions: list[tuple[int, str]] = []

    def store() -> None:
        if method is not None:
            methods[method] = instructions[:]

    for line in text.splitlines():
        if line.startswith("Method: "):
            store()
            method = line[len("Method: "):]
            instructions = []
            continue
        match = re.match(r"\s*0x([0-9A-Fa-f]+)\s+(.*)$", line)
        if match:
            instructions.append((int(match.group(1), 16), match.group(2)))
    store()
    return methods


def method_literal_refs(
    binary: bytes,
    metadata: bytes,
    segments: list[tuple[int, int, int, str]],
    instructions: list[tuple[int, str]],
    method: str,
    literal: str,
) -> list[dict]:
    return [
        {"method": method, **reference}
        for reference in scan_literal_references(binary, metadata, segments, instructions)
        if reference["name"] == literal
    ]


def method_text(source: str, signature: str) -> str:
    header = f"Method: {signature}"
    start = source.find(header)
    if start < 0:
        raise ValueError(f"missing hash-pinned method {header!r}")
    end = source.find("\nMethod: ", start + len(header))
    return source[start:end if end >= 0 else len(source)]


def main() -> None:
    binary, metadata, root = UNITY.read_bytes(), METADATA.read_bytes(), ROOT.read_text()
    enterchampion_bytes = ENTERCHAMPION_STATE_MACHINE.read_bytes()
    selectable_bytes = SELECTABLE.read_bytes()
    equip_class_bytes = EQUIP_CLASS.read_bytes()
    hashes = {
        "unity_framework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil": sha256(root.encode()),
        "enterchampion_state_machine_isil": sha256(enterchampion_bytes),
        "selectable_isil": sha256(selectable_bytes),
        "equip_class_cpp2il": sha256(equip_class_bytes),
    }
    if hashes["unity_framework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 changed")
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata SHA-256 changed")
    if hashes["root_isil"] != EXPECTED_ROOT_SHA256:
        raise ValueError("root ISIL SHA-256 changed")
    if hashes["enterchampion_state_machine_isil"] != EXPECTED_ENTERCHAMPION_SHA256:
        raise ValueError("enterchampion state-machine ISIL SHA-256 changed")
    if hashes["selectable_isil"] != EXPECTED_SELECTABLE_SHA256:
        raise ValueError("UnityEngine.UI.Selectable ISIL SHA-256 changed")
    if hashes["equip_class_cpp2il"] != EXPECTED_EQUIP_CLASS_SHA256:
        raise ValueError("equip Cpp2IL field-layout output SHA-256 changed")

    methods = parse_methods(root)
    selected = {
        name: methods[f"System.Void {name}()"]
        for name in ("startgame", "showcrect00", "showchampion1", "ccrect0", "ctoday")
    }
    reference_sites: dict[str, list[dict]] = {}
    for name in ("startgame", "showcrect00", "showchampion1", "ccrect0"):
        instructions = selected[name]
        signature = f"System.Void {name}()"
        references = method_literal_refs(
            binary, metadata, macho_segments(binary), instructions, signature, "championtime"
        )
        sites = [int(reference["reference_instructions"][0], 16) for reference in references]
        if sites != EXPECTED_CHAMPIONTIME_REFERENCES[signature]:
            raise ValueError(f"{signature} championtime literal sites changed: {sites}")
        reference_sites[name] = references

    waimen_reference_sites: dict[str, list[dict]] = {}
    for signature, expected_sites in EXPECTED_WAIMEN_REFERENCES.items():
        name = signature.removeprefix("System.Void ").removesuffix("()")
        references = method_literal_refs(
            binary, metadata, macho_segments(binary), selected[name], signature, "waimen"
        )
        sites = [int(reference["reference_instructions"][0], 16) for reference in references]
        if sites != expected_sites or any(reference["value"] != "waimen" for reference in references):
            raise ValueError(f"{signature} waimen literal sites changed: {sites}")
        waimen_reference_sites[name] = references

    championship_entry_reference_sites: dict[str, list[dict]] = {}
    showcrect00_instructions = selected["showcrect00"]
    for literal, expected_sites in EXPECTED_CHAMPIONSHIP_ENTRY_REFERENCES.items():
        references = method_literal_refs(
            binary, metadata, macho_segments(binary), showcrect00_instructions,
            "System.Void showcrect00()", literal
        )
        sites = [int(reference["reference_instructions"][0], 16) for reference in references]
        if sites != expected_sites or any(reference["value"] != literal for reference in references):
            raise ValueError(f"showcrect00 {literal} literal sites changed: {sites}")
        championship_entry_reference_sites[literal] = references

    freeequip_references = method_literal_refs(
        binary, metadata, macho_segments(binary), selected["ctoday"],
        "System.Void ctoday()", "freeequip"
    )
    freeequip_sites = [int(reference["reference_instructions"][0], 16) for reference in freeequip_references]
    if freeequip_sites != EXPECTED_FREEEQUIP_REFERENCES:
        raise ValueError(f"ctoday freeequip literal sites changed: {freeequip_sites}")

    segments = macho_segments(binary)
    words = {address: raw_word(binary, segments, address) for address in EXPECTED_WORDS}
    for address, expected in EXPECTED_WORDS.items():
        if words[address] != expected:
            raise ValueError(f"ARM64 instruction changed at {address:#x}: {words[address]:#010x}")

    static = json.loads(STATIC_CANDIDATES.read_text())["recovered"]["dns.championtime"]
    if static["native_field_offset"] != "0x1b0" or static["value"] != 360:
        raise ValueError("dns.championtime initializer evidence changed")

    showcrect00 = dict(selected["showcrect00"])
    showchampion1 = dict(selected["showchampion1"])
    ccrect0 = dict(selected["ccrect0"])
    if showcrect00.get(0x00B6F3D0) != "BL 0xB2B388" or showcrect00.get(0x00B6F3D4) != "CMP X0, 0x1":
        raise ValueError("showcrect00 championtime lookup/comparison changed")
    if showcrect00.get(0x00B6F3D8) != "B.LE 0xB6F558":
        raise ValueError("showcrect00 championtime branch changed")
    if (showcrect00.get(0x00B6F5E8) != "CMP X0, 0x1"
            or showcrect00.get(0x00B6F5EC) != "B.LT 0xB6F654"):
        raise ValueError("showcrect00 freeequip interactability threshold changed")
    if (showcrect00.get(0x00B6F62C) != "CMP X21, X0"
            or showcrect00.get(0x00B6F630) != "B.LE 0xB6F654"):
        raise ValueError("showcrect00 allneimen/neimen vacancy branch changed")
    selectable = parse_methods(selectable_bytes.decode())
    if (selectable.get("System.Void set_interactable(System.Boolean value)", [])[0][0] != 0x019396FC
            or showcrect00.get(0x00B6F674) != "BL 0x19396FC"):
        raise ValueError("showcrect00 button interactability call target changed")
    ctoday = dict(selected["ctoday"])
    if (ctoday.get(0x00BCFADC) != "CMP X25, 0x5"
            or ctoday.get(0x00BCFCE0) != "LDRB W8, [X8 + 0x40]"
            or ctoday.get(0x00BCFCE4) != "EOR W8, W8, 0x1"
            or ctoday.get(0x00BCFCE8) != "ADD W22, W22, W8"
            or ctoday.get(0x00BCFD90) != "BL 0xB3C924"):
        raise ValueError("ctoday freeequip five-category undamaged-item counter changed")
    if (ctoday.get(0x00BCDCE8) != "BL 0xBD1224"
            or ctoday.get(0x00BCDCF0) != "BL 0xBD2298"
            or ctoday.get(0x00BCEBC4) != "BL 0xB41070"
            or ctoday.get(0x00BCEBD0) != "BL 0xB0CDA8"
            or ctoday.get(0x00BCEDE4) != "BL 0xB41070"
            or ctoday.get(0x00BCEE24) != "BL 0xB0CDA8"
            or not (0x00BCDCF0 < 0x00BCEBC4 < 0x00BCEBD0 < 0x00BCFAC8
                    and 0x00BCDCF0 < 0x00BCEDE4 < 0x00BCEE24 < 0x00BCFAC8)
            or not (0x00BCDCE8 < 0x00BCFCE0 < 0x00BCFD90)):
        raise ValueError("ctoday ccrect0/ccrect1, person.addday, and later freeequip recount order changed")
    equip_class = equip_class_bytes.decode()
    if not re.search(r"public bool mar; //Field offset: 0x40", equip_class):
        raise ValueError("equip.mar field offset changed")
    if showchampion1.get(0x00B82760) != "LDRSW X2, [X9 + 0x1B0]" or showchampion1.get(0x00B82770) != "BL 0xB3C924":
        raise ValueError("showchampion1 static-value reset path changed")
    if ccrect0.get(0x00BD13E4) != "CMP X0, 0x2" or ccrect0.get(0x00BD13E8) != "B.LT 0xBD1450":
        raise ValueError("ccrect0 championtime comparison changed")
    if ccrect0.get(0x00BD140C) != "SUB X2, X0, 0x1" or ccrect0.get(0x00BD1434) != "B.GT 0xBD1450":
        raise ValueError("ccrect0 championtime decrement/clamp control changed")
    if ccrect0.get(0x00BD1444) != "MOVZ W2, 0x1" or ccrect0.get(0x00BD144C) != "BL 0xB3C924":
        raise ValueError("ccrect0 championtime floor write changed")

    scene_callback = method_text(root, "System.Void <showcrect0>b__106_4()")
    accept_callback = method_text(root, "System.Void <showchampion>b__147_3()")
    cancel_callback = method_text(root, "System.Void <showchampion>b__147_4()")
    if "0x00BE2300 B 0xB7E70C" not in scene_callback or "Call root.showchampion, X0" not in scene_callback:
        raise ValueError("championship scene entry callback no longer reaches root.showchampion")
    if ("Call <enterchampion>d__149..ctor, X0, X1" not in accept_callback
            or "Call MonoBehaviour.StartCoroutine, X0, X1" not in accept_callback):
        raise ValueError("championship acceptance callback coroutine path changed")
    if "Call root.cancelchampion, X0" not in cancel_callback:
        raise ValueError("championship cancellation callback changed")
    enterchampion_move_next = method_text(enterchampion_bytes.decode(), "System.Boolean MoveNext()")
    enterchampion_instructions = dict(parse_methods(enterchampion_bytes.decode())["System.Boolean MoveNext()"])
    if (enterchampion_instructions.get(0x00BFAC04) != "BL 0xB82100"
            or "Call root.showchampion1, X0" not in enterchampion_move_next):
        raise ValueError("enterchampion state-4 reset call to root.showchampion1 changed")

    mainloop0_text = method_text(root, "System.Void mainloop0()")
    ctoday_text = method_text(root, "System.Void ctoday()")
    if mainloop0_text.count("Call root.ctoday, X0") != 1 or ctoday_text.count("Call root.ccrect0, X0") != 1:
        raise ValueError("mainloop0 -> ctoday -> ccrect0 per-xun countdown path changed")

    evidence = {
        "status": "PASS_HASH_PINNED_CHAMPIONSHIP_ENTRY_VISIBILITY_INTERACTABILITY_AND_COUNTDOWN",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "architecture": "ARM64"},
        "source_sha256": hashes,
        "static_field": {
            "name": "dns.championtime",
            "declared_type": "Int32",
            "native_field_offset": static["native_field_offset"],
            "initialized_value": static["value"],
            "startgame_seed": {
                "method": "root.startgame",
                "load_instruction": "0x00B570B8",
                "dictionary_key": "championtime",
                "set_item_instruction": "0x00B570D0",
            },
            "showchampion1_reset": {
                "method": "root.showchampion1",
                "field_load_instruction": "0x00B82760",
                "dictionary_key_literal": "0x00B82750",
                "set_item_instruction": "0x00B82770",
                "behavior": "copies dns.championtime into root.ints[\"championtime\"] in the showchampion1 path.",
                "enterchampion_callsite": {
                    "method": "root.<enterchampion>d__149.MoveNext",
                    "state_field_comparison": "state == 4",
                    "instruction": "0x00BFAC04",
                    "target": "root.showchampion1",
                    "behavior": "the accepted-challenge coroutine reaches state 4 and calls showchampion1, which performs the verified 360 reset.",
                },
            },
        },
        "showcrect00_control": {
            "method": "root.showcrect00",
            "scene_object_paths": {
                "challenge_button": "crect0/content/block1/gamebt",
                "countdown_text": "crect0/content/block1/gametext",
            },
            "dictionary_lookup_instruction": "0x00B6F3D0",
            "comparison": "championtime <= 1",
            "branch_instruction": "0x00B6F3D8",
            "threshold_path": {
                "target": "0x00B6F558",
                "button_gameobject_active": True,
                "countdown_gameobject_active": False,
                "set_active_instructions": ["0x00B6F590", "0x00B6F5C8"],
            },
            "remaining_path": {
                "target": "0x00B6F3DC",
                "button_gameobject_active": False,
                "countdown_gameobject_active": True,
                "set_active_instructions": ["0x00B6F410", "0x00B6F448"],
                "display_suffix_literal": "s",
                "text_format": "integer countdown value concatenated with the literal suffix s",
            },
            "preceding_gate": {
                "dictionary_key": "waimen",
                "comparison": "prior lookup value < 3",
                "branch_instruction": "0x00B6F3BC",
                "interpretation": "A prior gate routes to the remaining-time UI before the championtime <= 1 branch is evaluated.",
            },
            "interactability_controls": {
                "entry_visible_when": "waimen >= 3 and championtime <= 1",
                "entry_button_object_path": "crect0/content/block1/gamebt",
                "freeequipment_counter": {
                    "dictionary_key": "freeequip",
                    "comparison": "freeequip >= 1",
                    "lookup_instruction": "0x00B6F5E4",
                    "comparison_instruction": "0x00B6F5E8",
                    "failure_branch": "0x00B6F5EC -> 0x00B6F654",
                    "recount": {
                        "method": "root.ctoday",
                        "categories": "dns.equips[0] through dns.equips[4]",
                        "predicate": "equip.mar == false",
                        "mar_field_offset": "0x40",
                        "owner_filter": "none in the counter predicate",
                        "after_callbacks": ["root.ccrect0", "root.ccrect1"],
                        "call_instructions": ["0x00BCDCE8", "0x00BCDCF0"],
                        "set_item_instruction": "0x00BCFD90",
                    },
                },
                "inner_door_capacity": {
                    "dictionary_keys": ["allneimen", "neimen"],
                    "comparison": "allneimen > neimen",
                    "lookup_instructions": ["0x00B6F608", "0x00B6F628"],
                    "comparison_instruction": "0x00B6F62C",
                    "failure_branch": "0x00B6F630 -> 0x00B6F654 when allneimen <= neimen",
                },
                "result": "Both additional conditions set UnityEngine.UI.Selectable.interactable on the challenge button; failure does not hide the entry or restore countdown text.",
                "set_interactable_call": "0x00B6F674 -> UnityEngine.UI.Selectable.set_interactable(Boolean)",
            },
        },
        "showchampion_callback_chain": {
            "scene_entry_callback": {
                "method": "root.<showcrect0>b__106_4",
                "method_start": "0x00BE22E0",
                "showchampion_call_instruction": "0x00BE2300",
                "effect": "plays the click sound and branches to root.showchampion",
            },
            "challenge_dialog_accept_callback": {
                "method": "root.<showchampion>b__147_3",
                "method_start": "0x00BE35EC",
                "effects": [
                    "constructs <enterchampion>d__149",
                    "starts the coroutine with MonoBehaviour.StartCoroutine",
                ],
                "countdown_reset_callsite": "root.<enterchampion>d__149.MoveNext state 4 -> root.showchampion1 at 0x00BFAC04",
            },
            "challenge_dialog_cancel_callback": {
                "method": "root.<showchampion>b__147_4",
                "method_start": "0x00BE3678",
                "effect": "calls root.cancelchampion",
            },
            "reset_relation": "the accepted challenge callback starts enterchampion; its MoveNext state-4 path calls showchampion1, which copies dns.championtime=360 into root.ints[championtime]. Exact wall-clock UI timing and controlled runtime replay are not established.",
        },
        "ccrect0_secondary_control": {
            "method": "root.ccrect0",
            "preceding_gate": {
                "dictionary_key": "waimen",
                "comparison": "waimen < 3",
                "branch_instruction": "0x00BD13CC",
                "effect": "skips the championtime < 2 floor guard and enters the decrement path",
            },
            "dictionary_lookup_instruction": "0x00BD13E0",
            "comparison": "championtime < 2",
            "branch_instruction": "0x00BD13E8",
            "target": "0x00BD1450",
            "countdown_update": {
                "call_cadence": "one root.ccrect0 call per root.mainloop0 -> root.ctoday xun update",
                "decrement": "championtime -= 1",
                "low_value_behavior": {
                    "when_waimen_at_least_3": "values below 2 are held; after decrement, values <= 0 are set to 1",
                    "when_waimen_below_3": "the < 2 guard is skipped, but after decrement values <= 0 are still set to 1",
                },
                "decrement_instruction": "0x00BD140C",
                "decrement_store_instruction": "0x00BD1418",
                "post_decrement_comparison": "championtime > 0",
                "floor_value": 1,
                "floor_store_instruction": "0x00BD144C",
            },
            "branch_effect": "updates the championtime countdown before the remainder of ccrect0",
        },
        "championtime_literal_reference_sites": reference_sites,
        "waimen_literal_reference_sites": waimen_reference_sites,
        "championship_entry_literal_reference_sites": championship_entry_reference_sites,
        "freeequip_recount_literal_reference_sites": freeequip_references,
        "freeequip_refresh_order": {
            "status": "PASS_HASH_PINNED_CTODAY_CALL_ORDER",
            "native_order": [
                "root.ctoday -> root.ccrect0 at 0x00BCDCE8",
                "root.ctoday -> root.ccrect1 at 0x00BCDCF0",
                "person.cday call site at 0x00BCEBC4",
                "person.addday call site at 0x00BCEBD0",
                "alternate person.cday call site at 0x00BCEDE4",
                "alternate person.addday call site at 0x00BCEE24",
                "root.ctoday initializes the five-category freeequip accumulator at 0x00BCFAC8",
                "root.ctoday writes ints[freeequip] at 0x00BCFD90",
            ],
            "interpretation": "The per-xun freeequip recount runs after the ccrect0/ccrect1 work and the person.addday call sites. Undamaged equipment created on a same-xun adday path is therefore visible to the refreshed counter before ctoday returns.",
            "controlled_original_app_replay": "NOT_PERFORMED",
        },
        "countdown_tick_path": {
            "single_xun_call_chain": ["root.mainloop0", "root.ctoday", "root.ccrect0"],
            "mainloop0_to_ctoday_calls": 1,
            "ctoday_to_ccrect0_calls": 1,
            "interpretation": "each processed xun update invokes one ccrect0 countdown update",
        },
        "instruction_words": [{"address": hex(address), "word": hex(value)} for address, value in sorted(words.items())],
        "limitations": [
            "The countdown decrement is mapped to one call per processed xun; exact original-app phase and displayed suffix semantics have not been compared at runtime.",
            "The challenge entry, dialog accept/cancel callbacks, and state-4 reset call are hash-pinned. Exact coroutine wall-clock timing, opponent/round generation, accepted-challenge outcome, and controlled runtime replay remain unresolved.",
            "The hash-pinned ctoday call order places freeequip recount after person.adday, including same-xun creator equipment. Controlled original-app replay and save/reload parity remain unvalidated. Candidate generation parity, match schedule, result, prize transfer timing, and recruitment remain incomplete.",
            "No controlled original-app input/output comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print("Verified championship entry visibility/interactability gates, countdown, championtime reset, and showchampion callback chain.")


if __name__ == "__main__":
    main()
