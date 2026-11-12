#!/usr/bin/env python3
"""Verify dns.shop category-selection upper bounds from the shipped ARM64 build."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
LOCALIZED_RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-shop-catalog-analysis.json"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "localized_resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
SHOP_VALUES = [3, 3, 10, 10, 10]
SHOP_TITLE_VALUES = {
    "buy0": "靈草全種類包",
    "buy1": "靈材全種類包",
    "buy2": "10億靈石",
}
SHOP_TITLE_SITES = {
    "buy0": {"reference": 0x00B62E20, "lookup": 0x00B62E3C, "setter": 0x00B62E58},
    "buy1": {"reference": 0x00B62EB8, "lookup": 0x00B62ED4, "setter": 0x00B62EF0},
    "buy2": {"reference": 0x00B62F50, "lookup": 0x00B62F6C, "setter": 0x00B62F88},
}
EXPECTED_TITLE_WORDS = {
    0x00B62E20: 0xF0009828, 0x00B62E24: 0x9117C108,
    0x00B62E28: 0xF9400101, 0x00B62E3C: 0x94057510,
    0x00B62E48: 0xF94002C8, 0x00B62E4C: 0xF9428D09,
    0x00B62E50: 0xF9429102, 0x00B62E54: 0xAA1603E0,
    0x00B62E58: 0xD63F0120,
    0x00B62EB8: 0xF0009828, 0x00B62EBC: 0x9117E108,
    0x00B62EC0: 0xF9400101, 0x00B62ED4: 0x940574EA,
    0x00B62EE0: 0xF94002C8, 0x00B62EE4: 0xF9428D09,
    0x00B62EE8: 0xF9429102, 0x00B62EEC: 0xAA1603E0,
    0x00B62EF0: 0xD63F0120,
    0x00B62F50: 0xF0009828, 0x00B62F54: 0x91180108,
    0x00B62F58: 0xF9400101, 0x00B62F6C: 0x940574C4,
    0x00B62F78: 0xF94002C8, 0x00B62F7C: 0xF9428D09,
    0x00B62F80: 0xF9429102, 0x00B62F84: 0xAA1603E0,
    0x00B62F88: 0xD63F0120,
}
EXPECTED_WORDS = {
    0x00B62C58: 0xF9417108,  # showshop0 loads dns.shop
    0x00B62C64: 0xB940190A,  # bounds-checks the category index against array length
    0x00B62C74: 0x8B090908,  # addresses dns.shop[categoryIndex]
    0x00B62C78: 0x91008100,
    0x00BDEF5C: 0xF9417138,  # buydrug loads dns.shop
    0x00BDEF84: 0xB9401B08,  # reads native array length
    0x00BDEF88: 0x6B08001F,  # validates category index
    0x00BDEF90: 0x8B20CB08,  # addresses dns.shop[categoryIndex]
    0x00BDEF94: 0xB9402108,  # loads category's item-count bound
    0x00BDEF98: 0x6B0802DF,  # compares selected item index to bound
    0x00BDEF9C: 0x5400030A,  # rejects selected item index >= bound
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    sys.path.insert(0, str(PROJECT / "scripts"))
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from extract_static_game_data import (
        EXPECTED_UNITY_SHA256,
        file_offset_for_va,
        macho_segments,
        u32,
    )

    unity = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_bytes = ROOT_ISIL.read_bytes()
    candidate_bytes = FIELD_CANDIDATES.read_bytes()
    resource_bytes = LOCALIZED_RESOURCES.read_bytes()
    hashes = {
        "unityframework": sha256(unity),
        "metadata": sha256(metadata),
        "root_isil": sha256(root_bytes),
        "field_candidates": sha256(candidate_bytes),
        "localized_resources": sha256(resource_bytes),
    }
    for name, expected in EXPECTED_HASHES.items():
        require(hashes[name] == expected, f"{name} hash changed: expected {expected}, got {hashes[name]}")
    require(hashes["unityframework"] == EXPECTED_UNITY_SHA256, "UnityFramework identity changed")

    candidates = json.loads(candidate_bytes)
    shop = next((row for row in candidates["direct_field_candidates"] if row.get("name") == "shop"), None)
    require(shop is not None, "dns.shop FieldRVA candidate is missing")
    require(shop.get("declared_type") == "Int32[]" and shop.get("native_field_offset") == "0x2e0",
            "dns.shop type or field offset changed")
    require(shop.get("native_array_length") == len(SHOP_VALUES)
            and shop.get("typed_values") == SHOP_VALUES
            and shop.get("field_rva_status") == "resolved",
            "dns.shop resolved array contents changed")

    root = root_bytes.decode("utf-8")
    showshop_instructions = parse_isil_method(root, "System.Void showshop0(System.Int32 type)")
    showshop = dict(showshop_instructions)
    buydrug = dict(parse_isil_method(root, "System.Void buydrug()"))
    required_showshop = {
        0x00B62C58: "LDR X8, [X8 + 0x2E0]",
        0x00B62C64: "LDR W10, [X8 + 0x18]",
        0x00B62C74: "ADD X8, X8, X9, 0x2, LSL",
        0x00B62C78: "ADD X0, X8, 0x20",
    }
    required_buydrug = {
        0x00BDEF5C: "LDR X24, [X9 + 0x2E0]",
        0x00BDEF84: "LDR W8, [X24 + 0x18]",
        0x00BDEF88: "CMP W0, W8",
        0x00BDEF90: "ADD X8, X24, W0, 0x2, SXTW",
        0x00BDEF94: "LDR W8, [X8 + 0x20]",
        0x00BDEF98: "CMP W22, W8",
        0x00BDEF9C: "B.GE 0xBDEFFC",
    }
    for address, instruction in required_showshop.items():
        require(showshop.get(address) == instruction,
                f"root.showshop0 instruction changed at {address:#x}: {showshop.get(address)!r}")
    for address, instruction in required_buydrug.items():
        require(buydrug.get(address) == instruction,
                f"root.buydrug instruction changed at {address:#x}: {buydrug.get(address)!r}")

    segments = macho_segments(unity)
    literal_references = scan_literal_references(unity, metadata, segments, showshop_instructions)
    title_reference_rows = {}
    for reference in literal_references:
        site = int(reference["reference_instructions"][0], 16)
        for key, sites in SHOP_TITLE_SITES.items():
            if site == sites["reference"]:
                require(reference["name"] == key,
                        f"root.showshop0 literal changed at {site:#x}: {reference['name']!r}")
                title_reference_rows[key] = reference
    require(set(title_reference_rows) == set(SHOP_TITLE_VALUES),
            f"expected title literal references for {sorted(SHOP_TITLE_VALUES)}, got {sorted(title_reference_rows)}")

    localized_resources = json.loads(resource_bytes)
    require({key: localized_resources.get(key) for key in SHOP_TITLE_VALUES} == SHOP_TITLE_VALUES,
            "Traditional Chinese store title resources changed")

    required_title_isil = {}
    for key, sites in SHOP_TITLE_SITES.items():
        reference = sites["reference"]
        lookup = sites["lookup"]
        setter = sites["setter"]
        required_title_isil.update({
            reference: f"ADRP X8, 0x1307000",
            reference + 4: f"ADD X8, X8, 0x{0x5F0 + 8 * list(SHOP_TITLE_SITES).index(key):X}",
            reference + 8: "LDR X1, [X8]",
            lookup: "BL 0xCC027C",
            setter - 16: "LDR X8, [X22]",
            setter - 12: "LDR X9, [X8 + 0x518]",
            setter - 8: "LDR X2, [X8 + 0x520]",
            setter - 4: "MOV X0, X22",
            setter: "BLR X9",
        })
    for address, instruction in required_title_isil.items():
        require(showshop.get(address) == instruction,
                f"root.showshop0 title lookup/setter instruction changed at {address:#x}: {showshop.get(address)!r}")

    words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = u32(unity, file_offset_for_va(segments, address, 4))
        require(actual == expected, f"Raw ARM64 word changed at {address:#x}: {actual:#010x}")
        words[f"0x{address:08x}"] = f"0x{actual:08x}"
    title_words = {}
    for address, expected in EXPECTED_TITLE_WORDS.items():
        actual = u32(unity, file_offset_for_va(segments, address, 4))
        require(actual == expected, f"Raw ARM64 title word changed at {address:#x}: {actual:#010x}")
        title_words[f"0x{address:08x}"] = f"0x{actual:08x}"

    categories = [
        {"category_index": index, "exclusive_selection_upper_bound": upper_bound,
         "nonnegative_selection_preview": list(range(upper_bound))}
        for index, upper_bound in enumerate(SHOP_VALUES)
    ]
    evidence = {
        "status": "PASS_HASH_PINNED_SHOP_CATEGORY_BOUNDS_AND_TITLE_RESOURCES",
        "date": date.today().isoformat(),
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "architecture": "ARM64"},
        "source_sha256": hashes,
        "field": {"name": "dns.shop", "type": "Int32[]", "native_field_offset": "0x2E0",
                  "values": SHOP_VALUES},
        "categories": categories,
        "localized_title_resources": [
            {
                "key": key,
                "label": SHOP_TITLE_VALUES[key],
                "root_showshop0_reference_instructions": title_reference_rows[key]["reference_instructions"],
                "il2cpp_literal_storage_address": title_reference_rows[key]["storage_address"],
                "il2cpp_literal_index": title_reference_rows[key]["literal_index"],
                "localization_lookup_call": hex(SHOP_TITLE_SITES[key]["lookup"]),
                "ui_dynamic_call_site": hex(SHOP_TITLE_SITES[key]["setter"]),
            }
            for key in SHOP_TITLE_VALUES
        ],
        "title_evidence": {
            "localized_resource_sha256": hashes["localized_resources"],
            "raw_arm64_instruction_words": title_words,
            "ui_target_contract": "Each localized key is resolved by root.showshop0 then passed through a corresponding indirect call using vtable slots +0x518/+0x520; the exact Unity component type is not established here.",
        },
        "consumer_contract": {
            "display_method": "root.showshop0(System.Int32 type)",
            "purchase_guard_method": "root.buydrug()",
            "purchase_guard": "The parsed category value selects dns.shop[category]; root.buydrug branches away when the root.fishes integer selection is greater than or equal to that entry.",
            "lower_bound": "This comparison does not establish rejection of negative values; the complete input-validation path is not mapped.",
            "category_names_and_product_prices": "unresolved; the three localized title labels are not proven to map to any of the five dns.shop indices, and do not establish product prices or payment semantics",
            "raw_arm64_instruction_words": words,
        },
        "limitations": [
            "The table and branch establish exclusive upper bounds for root.fishes under each parsed category; the nonnegative value lists are previews, not proof of a lower-bound guard. Three store title labels are recovered, but category-to-title mapping, item descriptions, payment prices, receipts and server behavior remain unresolved.",
            "No payment request or transaction was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{evidence['status']}: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
