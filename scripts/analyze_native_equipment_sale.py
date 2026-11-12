#!/usr/bin/env python3
"""Verify the native equipment sale price table and sale eligibility branch."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
UNITYFRAMEWORK = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
OUTPUT = PROJECT / "research/evidence/native-equipment-sale-analysis.json"

EXPECTED_SHA256 = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
}

EXPECTED_INSTRUCTIONS = {
    "0x00bc1494": "LDR W8, [X22 + 0x38]",
    "0x00bc1498": "ADDS W31, W8, 0x1",
    "0x00bc14a0": "MOV X0, X19",
    "0x00bc14a8": "MOV X2, X21",
    "0x00bc14ac": "BL 0xB9ACE0",
    "0x00bc14cc": "LDR X8, [X8 + 0x2D8]",
    "0x00bc14d4": "LDRSW X9, [X22 + 0x50]",
    "0x00bc14e8": "LDR X8, [X8 + 0x20]",
    "0x00bc14ec": "LDRB W9, [X22 + 0x40]",
    "0x00bc14f0": "ADD X10, X8, X8, 0x3F, LSR",
    "0x00bc14f4": "SBFM X10, X10, 0x1, 0x3F",
    "0x00bc14fc": "CSEL X23, X10, X8, NE",
    "0x00bc156c": "FADD D0, D8, D0",
    "0x00bc1588": "BL 0xB3C234",
    "0x00bc1590": "MOVN W1, 0x1",
    "0x00bc1598": "BL 0xB342DC",
    "0x00bc15a8": "BL 0xB9ACE0",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned_text(path: Path, key: str) -> str:
    actual = sha256(path)
    if actual != EXPECTED_SHA256[key]:
        raise ValueError(f"{path} SHA-256 changed: {actual}")
    return path.read_text(encoding="utf-8")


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


def main() -> None:
    root_text = pinned_text(ROOT_ISIL, "root_isil")
    field_candidates_raw = FIELD_CANDIDATES.read_bytes()
    field_candidates_hash = hashlib.sha256(field_candidates_raw).hexdigest()
    if field_candidates_hash != EXPECTED_SHA256["field_candidates"]:
        raise ValueError(f"{FIELD_CANDIDATES} SHA-256 changed: {field_candidates_hash}")
    unityframework_hash = sha256(UNITYFRAMEWORK)
    if unityframework_hash != EXPECTED_SHA256["unityframework"]:
        raise ValueError(f"{UNITYFRAMEWORK} SHA-256 changed: {unityframework_hash}")

    candidates = json.loads(field_candidates_raw)
    field = next((row for row in candidates["direct_field_candidates"] if row["name"] == "equipsale"), None)
    if field is None:
        raise ValueError("dns.equipsale direct field candidate is missing")
    expected_values = [100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
    if field.get("declared_type") != "Int64[]" or field.get("native_field_offset") != "0x2d8":
        raise ValueError("dns.equipsale type or native field offset changed")
    if field.get("field_rva_sha256") != "0cad2ce69449f534c699febfe2c5e194d68c61c5f7a2b86863d8dc03749c2c59":
        raise ValueError("dns.equipsale FieldRVA hash changed")
    if field.get("typed_values") != expected_values or field.get("native_array_length") != 8:
        raise ValueError("dns.equipsale decoded values or length changed")

    instructions = method_instructions(root_text, "System.Void saleequip(System.Int32[] elm)")
    for address, expected in EXPECTED_INSTRUCTIONS.items():
        actual = instructions.get(address)
        if actual != expected:
            raise ValueError(f"Expected {address} {expected!r}; found {actual!r}")

    evidence = {
        "subject": "Native equipment sale price table and saleequip eligibility",
        "status": "PASS_HASH_PINNED_SALE_PRICE_TABLE_AND_BRANCH",
        "target": {
            "application": "/Applications/建立门派.app/Wrapper/ProductName.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": unityframework_hash,
        },
        "sources": {
            "root_isil_sha256": EXPECTED_SHA256["root_isil"],
            "field_candidates_sha256": field_candidates_hash,
            "field_rva_sha256": field["field_rva_sha256"],
        },
        "dns_equipsale": {
            "declared_type": field["declared_type"],
            "native_field_offset": field["native_field_offset"],
            "initialize_array_call_va": field["initialize_array_call_va"],
            "native_field_store_va": field["native_field_store_va"],
            "native_array_length": field["native_array_length"],
            "values_by_level": expected_values,
        },
        "root_saleequip": {
            "method": "saleequip(System.Int32[] elm)",
            "price_index": "equip.level at +0x50",
            "damage_flag": "equip.mar at +0x40",
            "owner_gate": "only owner -1 enters the sale branch; other owner values refresh the equipment UI and return",
            "price_rule": "dns.equipsale[level], halved for damaged equipment using signed divide-by-two instructions",
            "currency_write": "adds the selected amount to the root money float ledger key",
            "post_credit": "calls equip.set_owner(-2), refreshes equipment UI, and destroys a UI GameObject",
            "owner_write": {
                "instruction": "MOVN W1, 0x1",
                "decoded_int32": -2,
                "setter": "equip.set_owner(System.Int32)",
                "setter_va": "0x00B342DC",
                "record_removal": "not observed in saleequip; owner -2 excludes the record from storage",
            },
            "verified_instructions": {key: instructions[key] for key in EXPECTED_INSTRUCTIONS},
        },
        "prototype_scope": {
            "implemented": "sale action credits the native money ledger, writes owner -2, retains the equipment object in local state, and removes it from the storage view",
            "not_implemented": "controlled original-app UI and saved-game parity",
        },
        "unknowns": [
            "Native save serialization of owner -2 items has not been compared against a controlled original-app sale.",
            "Original runtime UI output and saved-game results have not been compared under a controlled sale action.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "output": str(OUTPUT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
