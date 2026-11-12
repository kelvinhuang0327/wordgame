#!/usr/bin/env python3
"""Pin the native shopma material-reward display and ledger-credit flow."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
RESOURCE = PROJECT / "research/private/samples/resources.assets-40-af.json"
CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
OUTPUT = PROJECT / "research/evidence/native-shopma-rewards-analysis.json"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "global_metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "shop_closure_isil": "b95926ea6a1229f3c063e8369925dff103fec882b204ae5e43902a1cf289a741",
    "shopma_field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "traditional_chinese_resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
SHOPMA_VALUES = [10_000_000, 1_000, 1_000, 1_000, 1_000, 500, 100, 30]
EXPECTED_WORDS = {
    0x00BF93DC: 0xF9417509,  # b__0 reads dns.shopma from dns.static_fields
    0x00BF9518: 0x8B090D08,  # shopma[index] Int64 element address
    0x00BF951C: 0x91008100,
    0x00BF97A4: 0xF9417509,  # b__1 reads dns.shopma
    0x00BF98E0: 0x8B090D08,
    0x00BF98E4: 0x91008100,
    0x00BDF2F8: 0xF9417508,  # buy response handler reads dns.shopma
    0x00BDF378: 0x8B090D08,
    0x00BDF37C: 0xFD401100,  # load shopma[index]
    0x00BDF380: 0x5E61D800,
    0x00BDF384: 0x1E602900,  # add reward amount to existing balance
    0x00BDF394: 0x97FD73A8,  # mydicfloat.set_Item
    0x00BDF418: 0x9000949B,  # native rock resource key
    0x00BDF4BC: 0x8B090D08,
    0x00BDF4C0: 0xFD401100,
    0x00BDF4C4: 0x5E61D800,
    0x00BDF4C8: 0x1E602900,
    0x00BDF4D8: 0x97FD7357,  # mydicfloat.set_Item
}

sys.path.insert(0, str(PROJECT / "scripts"))
from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256, EXPECTED_UNITY_SHA256, file_offset_for_va, macho_segments, u32,
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def method_instructions(text: str, signature: str) -> dict[int, str]:
    return {address: instruction for address, instruction in parse_isil_method(text, signature)}


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_path = ISIL / "root.txt"
    closure_path = ISIL / "root_NestedType___c__DisplayClass94_0.txt"
    root_bytes = root_path.read_bytes()
    closure_bytes = closure_path.read_bytes()
    resource_bytes = RESOURCE.read_bytes()
    candidate_bytes = CANDIDATES.read_bytes()
    observed_hashes = {
        "unityframework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil": sha256(root_bytes),
        "shop_closure_isil": sha256(closure_bytes),
        "shopma_field_candidates": sha256(candidate_bytes),
        "traditional_chinese_resources": sha256(resource_bytes),
    }
    for name, expected in EXPECTED_HASHES.items():
        require(observed_hashes[name] == expected,
                f"{name} hash changed: expected {expected}, got {observed_hashes[name]}")
    require(observed_hashes["unityframework"] == EXPECTED_UNITY_SHA256, "UnityFramework identity changed")
    require(observed_hashes["global_metadata"] == EXPECTED_METADATA_SHA256, "metadata identity changed")

    root = root_bytes.decode("utf-8")
    closure = closure_bytes.decode("utf-8")
    candidates = json.loads(candidate_bytes)
    direct = next((field for field in candidates["direct_field_candidates"] if field.get("name") == "shopma"), None)
    require(direct is not None, "dns.shopma FieldRVA candidate is missing")
    require(direct.get("declared_type") == "Int64[]" and direct.get("native_field_offset") == "0x2e8",
            "dns.shopma type or field offset changed")
    require(direct.get("typed_values") == SHOPMA_VALUES and direct.get("native_array_length") == 8,
            "dns.shopma vector changed")

    resources = json.loads(resource_bytes)
    require(resources.get("shopma") == "包括" and resources.get("shopma0") == "個",
            "Native shopma heading or count unit changed")
    require(resources.get("shopma1") == "購買的物資僅能在這個輪回內使用，沒用完就進入下個輪回的話這些物資不會保留",
            "Native shopma reincarnation-expiry note changed")
    grass_names = [resources.get(f"g{index}") for index in range(8)]
    rock_names = [resources.get(f"r{index}") for index in range(8)]
    require(all(isinstance(name, str) and name for name in grass_names + rock_names),
            "A localized grass/rock reward item name is missing")

    segments = macho_segments(binary)
    instruction_words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        require(actual == expected, f"Raw ARM64 instruction changed at {address:#x}: {actual:#010x}")
        instruction_words[f"0x{address:08x}"] = f"0x{actual:08x}"

    root_instructions = method_instructions(root, "System.Void buydrug0(System.String text)")
    require(root_instructions.get(0x00BDF2F8) == "LDR X8, [X8 + 0x2E8]", "buy response shopma read moved")
    require(root_instructions.get(0x00BDF378) == "ADD X8, X8, X9, 0x3, LSL"
            and root_instructions.get(0x00BDF37C) == "LDR D0, [X8 + 0x20]"
            and root_instructions.get(0x00BDF380) == "SCVTF D0, D0"
            and root_instructions.get(0x00BDF384) == "FADD D0, D8, D0"
            and root_instructions.get(0x00BDF394) == "BL 0xB3C234",
            "grass reward loop no longer adds shopma[index] to mydicfloat")
    require(root_instructions.get(0x00BDF4BC) == "ADD X8, X8, X9, 0x3, LSL"
            and root_instructions.get(0x00BDF4C0) == "LDR D0, [X8 + 0x20]"
            and root_instructions.get(0x00BDF4C4) == "SCVTF D0, D0"
            and root_instructions.get(0x00BDF4C8) == "FADD D0, D8, D0"
            and root_instructions.get(0x00BDF4D8) == "BL 0xB3C234",
            "rock reward loop no longer adds shopma[index] to mydicfloat")
    require("0x00BDF2D4 ADRP X27, 0x128D000" in root
            and "0x00BDF2D8 ADD X27, X27, 0x510" in root
            and "0x00BDF418 ADRP X27, 0x1290000" in root
            and "0x00BDF41C ADD X27, X27, 0x600" in root,
            "buy response grass/rock prefix construction changed")

    closure_signatures = ["System.Void <showshop0>b__0()", "System.Void <showshop0>b__1()"]
    closure_instructions = {signature: method_instructions(closure, signature) for signature in closure_signatures}
    for signature, load, index_address, element_address, prefix_address in [
        (closure_signatures[0], 0x00BF93DC, 0x00BF9518, 0x00BF951C, 0x00BF92D8),
        (closure_signatures[1], 0x00BF97A4, 0x00BF98E0, 0x00BF98E4, 0x00BF96AC),
    ]:
        instructions = closure_instructions[signature]
        require(instructions.get(load) == "LDR X9, [X8 + 0x2E8]", f"{signature} shopma table read changed")
        require(instructions.get(index_address) == "ADD X8, X8, X9, 0x3, LSL"
                and instructions.get(element_address) == "ADD X0, X8, 0x20",
                f"{signature} no longer indexes one Int64 reward per row")
        require(prefix_address in instructions, f"{signature} localized material-key prefix load is missing")

    literal_text = {}
    for signature, instructions, file in [
        ("System.Void buydrug0(System.String text)", root_instructions, root),
        *((signature, closure_instructions[signature], closure) for signature in closure_signatures),
    ]:
        refs = scan_literal_references(binary, metadata, segments, parse_isil_method(file, signature))
        literal_text[signature] = {tuple(ref["reference_instructions"]): ref["value"] for ref in refs}
    require(literal_text["System.Void buydrug0(System.String text)"].get(("0xbdf2d4", "0xbdf2d8")) == "grass",
            "Native grass reward ledger key prefix changed")
    require(literal_text["System.Void buydrug0(System.String text)"].get(("0xbdf418", "0xbdf41c")) == "rock",
            "Native rock reward ledger key prefix changed")
    for signature, expected_prefix in zip(closure_signatures, ("g", "r")):
        refs = literal_text[signature]
        prefix_pair = ("0xbf92d8", "0xbf92dc") if expected_prefix == "g" else ("0xbf96ac", "0xbf96b0")
        require(refs.get(prefix_pair) == expected_prefix, f"{signature} localized item-name prefix changed")
        require(expected_prefix in {refs.get(("0xbf92d8", "0xbf92dc")), refs.get(("0xbf96ac", "0xbf96b0"))},
                f"{signature} display key prefix is not tied to its localized item names")

    output = {
        "status": "PASS_HASH_PINNED_SHOPMA_REWARD_DISPLAY_AND_LEDGER_FLOW",
        "date": date.today().isoformat(),
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "architecture": "ARM64"},
        "source_sha256": observed_hashes,
        "field": {"key": "shopma", "type": "Int64[]", "native_field_offset": "0x2E8", "values": SHOPMA_VALUES},
        "reward_bundles": [
            {"group": "grass", "name_key_prefix": "g", "ledger_key_prefix": "grass",
             "items": [{"index": index, "name": grass_names[index], "ledger_key": f"grass{index}", "quantity": quantity}
                       for index, quantity in enumerate(SHOPMA_VALUES)]},
            {"group": "rock", "name_key_prefix": "r", "ledger_key_prefix": "rock",
             "items": [{"index": index, "name": rock_names[index], "ledger_key": f"rock{index}", "quantity": quantity}
                       for index, quantity in enumerate(SHOPMA_VALUES)]},
        ],
        "display_contract": {
            "methods": closure_signatures,
            "unit_resource": resources["shopma0"],
            "heading_resource": resources["shopma"],
            "expiry_note_resource": resources["shopma1"],
            "raw_arm64_instruction_words": instruction_words,
            "description": "showshop0 b__0/b__1 render each indexed shopma amount with the corresponding localized gN/rN material name.",
        },
        "credit_contract": {
            "method": "root.buydrug0(System.String text)",
            "grass_key_prefix": "grass",
            "rock_key_prefix": "rock",
            "operation": "loads the current mydicfloat balance, adds shopma[index], and writes the result back to the same resource ledger key",
            "key_template": "{grass|rock}{index}",
            "raw_arm64_instruction_words": instruction_words,
        },
        "prototype_boundary": {
            "implemented": "The local market page displays the exact grass/rock reward quantities, localized names, unit and reincarnation-expiry note.",
            "not_implemented": "The native external payment product, receipt validation and remote success/failure protocol are not emulated; the local page does not grant these items.",
        },
        "limitations": [
            "Static ARM64 and Cpp2IL evidence establishes the reward-vector display and corresponding float-ledger addition, but not the external payment provider's product price, receipt validation or rejection behavior.",
            "No controlled original-app purchase or transaction was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{output['status']}: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
