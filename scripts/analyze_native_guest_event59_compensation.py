#!/usr/bin/env python3
"""Verify the hash-pinned native event-59 compensation calculation."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-guest-event59-compensation-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "history_isil": "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
LV_MONEY = [0.10000000149011612, 1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 10000000]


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


def verify_instructions(actual: dict[str, str], expected: dict[str, str]) -> dict[str, str]:
    for address, instruction in expected.items():
        if actual.get(address.lower()) != instruction:
            raise ValueError(f"person.addday {address}: expected {instruction!r}, found {actual.get(address.lower())!r}")
    return {address: actual[address.lower()] for address in expected}


def main() -> None:
    for path, key in (
        (UNITY, "unityframework"), (METADATA, "metadata"), (PERSON_ISIL, "person_isil"),
        (HISTORY_ISIL, "history_isil"),
        (PERSON_CS, "person_cs"), (DNS_CS, "dns_cs"),
        (FIELD_CANDIDATES, "field_candidates"), (RESOURCES, "resources"),
    ):
        pinned(path, key)

    person_text = PERSON_ISIL.read_text(encoding="utf-8")
    history_text = HISTORY_ISIL.read_text(encoding="utf-8")
    instructions = method_instructions(person_text, "System.Void addday()")
    verified_instructions = verify_instructions(instructions, {
        # Partial event-59 selection gates and the friends list path.
        "0x00b0f460": "LDR X0, [X19 + 0xC0]",
        "0x00b0f474": "MOVZ W8, 0xA",
        "0x00b0f480": "BL 0xD028EC",
        "0x00b0f484": "TBNZ X0, 0x0, 0xB0F88C",
        "0x00b0f488": "LDR X0, [X19 + 0xC0]",
        "0x00b0f490": "LDR X2, [X23]",
        "0x00b0f494": "MOVZ W8, 0xD",
        "0x00b0f4a0": "BL 0xD028EC",
        "0x00b0f4a4": "TBNZ X0, 0x0, 0xB0F88C",
        "0x00b0f4a8": "LDR W8, [X19 + 0x94]",
        "0x00b0f4ac": "ORR W8, W8, 0x2",
        "0x00b0f4b0": "CMP W8, 0x6",
        "0x00b0f4c0": "BL 0xB46B6C",
        "0x00b0f4c4": "LDR X8, [X19 + 0x140]",
        "0x00b0f4d0": "CMP W8, 0x1",
        "0x00b0f4d8": "UCVTF S0, W8",
        "0x00b0f4e0": "MOVK W8, 0xBC230000",
        "0x00b0f4f4": "BL 0x16E6724",
        "0x00b0f528": "BL 0xD0192C",
        "0x00b0f574": "LDRB W8, [X21 + 0x136]",
        "0x00b0f57c": "LDR W8, [X21 + 0xD8]",
        "0x00b0f580": "LDR W9, [X19 + 0xD8]",
        "0x00b0f584": "CMP W8, W9",
        "0x00b0f5a4": "BL 0xD028EC",
        "0x00b0f5cc": "LDRSW X9, [X19 + 0xD8]",
        # lv_money load, Unity float range, integer conversions, and multiply.
        "0x00b0f5c4": "LDR X8, [X8 + 0x298]",
        "0x00b0f5dc": "ADD X8, X8, X9, 0x2, LSL",
        "0x00b0f5e0": "LDR S8, [X8 + 0x20]",
        "0x00b0f5e4": "MOVZ W8, 0xCCCD",
        "0x00b0f5e8": "MOVK W8, 0x3F4C0000",
        "0x00b0f5ec": "FMOV S0, W8",
        "0x00b0f5f0": "MOVZ W8, 0x999A",
        "0x00b0f5f4": "MOVK W8, 0x3F990000",
        "0x00b0f5f8": "FMOV S1, W8",
        "0x00b0f600": "BL 0x16E6724",
        "0x00b0f604": "FCVTZS X8, S8",
        "0x00b0f608": "MOVZ W9, 0x64",
        "0x00b0f60c": "MUL X8, X8, X9",
        "0x00b0f610": "SCVTF S1, X8",
        "0x00b0f628": "FMUL S0, S0, S1",
        "0x00b0f62c": "FCVTZS X8, S0",
        # The amount is deducted from root.floats["money"], then floored at 0.
        "0x00b0f670": "SCVTF D1, X24",
        "0x00b0f674": "FSUB D0, D0, D1",
        "0x00b0f680": "BL 0xB3C234",
        "0x00b0f6e4": "FCMP D0, 0x0",
        "0x00b0f6e8": "B.PL 0xB0F724",
        "0x00b0f684": "MOVN W8, 0x80000000",
        "0x00b0f688": "CMP X24, X8",
        "0x00b0f68c": "CSET W22, GT",
        "0x00b0f6ac": "CSEL X24, X8, X24, GT",
        "0x00b0f718": "FMOV D0, X31",
        "0x00b0f720": "BL 0xB3C234",
        "0x00b0f750": "STR W9, [X1 + 0x24]",
        "0x00b0f75c": "LDR W9, [X19 + 0x94]",
        "0x00b0f76c": "LDUR W9, [X19 + 0x28]",
        "0x00b0f77c": "STR W20, [X1 + 0x30]",
        "0x00b0f788": "STR W24, [X1 + 0x34]",
        "0x00b0f794": "STR W22, [X1 + 0x38]",
        "0x00b0f7a0": "BL 0xB452A4",
        "0x00b0f7e0": "STR W9, [X1 + 0x20]",
        "0x00b0f7ec": "LDR W9, [X19 + 0x94]",
        "0x00b0f7fc": "LDUR W9, [X19 + 0x28]",
        "0x00b0f80c": "STR W20, [X1 + 0x2C]",
        "0x00b0f818": "STR W24, [X1 + 0x30]",
        "0x00b0f824": "STR W22, [X1 + 0x34]",
        "0x00b0f834": "BL 0xB72B70",
        "0x00b0f83c": "BL 0x16E6848",
        "0x00b0f840": "FMOV S1, 0.5",
        "0x00b0f844": "FCMP S0, S1",
        "0x00b0f858": "MOVZ W8, 0x13",
        "0x00b0f864": "BL 0xD028EC",
        "0x00b0f878": "BL 0xB4056C",
        "0x00b0f888": "BL 0xB4066C",
    })

    history_instructions = method_instructions(history_text, "System.String[] re(System.Int32[] list)")
    verified_history_instructions = verify_instructions(history_instructions, {
        "0x00ad2354": "ADRP X8, 0x1398000",
        "0x00ad2388": "ADD X0, X31, 0x20",
        "0x00ad2404": "ADRP X24, 0x1399000",
        "0x00ad2450": "ADRP X8, 0x1398000",
        "0x00ad2480": "BL 0xE00EB4",
        "0x00ad24a8": "ADD X0, X8, 0x28",
        "0x00ad24b8": "ADRP X8, 0x139A000",
        "0x00ad250c": "MOVZ W1, 0x2",
        "0x00ad2524": "ADD X0, X8, 0x2C",
        "0x00ad2534": "ADRP X8, 0x139C000",
        "0x00ad2550": "MOVZ W1, 0x3",
        "0x00ad255c": "CMP W8, 0x6",
        "0x00ad2568": "LDR W8, [X8 + 0x34]",
        "0x00ad25ec": "ADD X0, X8, 0x24",
        "0x00ad26a4": "ADRP X8, 0x139F000",
        "0x00ad26dc": "ADRP X8, 0x139C000",
        "0x00ad2718": "MOVZ W1, 0x4",
    })

    person_cs = PERSON_CS.read_text(encoding="utf-8")
    dns_cs = DNS_CS.read_text(encoding="utf-8")
    for declaration in (
        "public int _fami; //Field offset: 0x94",
        "public List<Int32> tags; //Field offset: 0xC0",
        "public int _level_l; //Field offset: 0xD8",
        "public List<Int32> friends; //Field offset: 0x140",
    ):
        if declaration not in person_cs:
            raise ValueError(f"person field declaration changed: {declaration}")
    if "public static Single[] lv_money; //Field offset: 0x298" not in dns_cs:
        raise ValueError("dns.lv_money declaration changed")

    fields = json.loads(FIELD_CANDIDATES.read_text(encoding="utf-8"))
    candidate = next((row for row in fields["direct_field_candidates"] if row["name"] == "lv_money"), None)
    expected_candidate = {
        "declared_type": "Single[]", "native_field_offset": "0x298", "field_rva_status": "resolved",
        "field_rva_sha256": "e5985aa8e08bf8c9988ce25dc9e6521804c3089066157dbb35735c32478ff06d",
        "native_array_length": len(LV_MONEY), "typed_values": LV_MONEY,
    }
    if candidate is None or any(candidate.get(key) != value for key, value in expected_candidate.items()):
        raise ValueError("dns.lv_money FieldRVA metadata or values changed")

    sys.path.insert(0, str(PROJECT / "scripts"))
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from extract_static_game_data import macho_segments

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    references = scan_literal_references(
        binary, metadata, macho_segments(binary), parse_isil_method(person_text, "System.Void addday()"),
    )
    money_reference = next((row for row in references if row.get("value") == "money"
                            and row.get("reference_instructions", [None])[0] == "0xb0f654"), None)
    if money_reference is None:
        raise ValueError("person.addday no longer loads the money ledger key at 0x00B0F654")

    history_references = scan_literal_references(
        binary, metadata, macho_segments(binary),
        parse_isil_method(history_text, "System.String[] re(System.Int32[] list)"),
    )
    expected_history_keys = {
        "event0": "0xad2354", "event1": "0xad23b4", "fami": "0xad2404", "de": "0xad2450",
        "info": "0xad24b8", "eventt590": "0xad24ec", "name": "0xad2534",
        "eventt591": "0xad25a4", "eventt592": "0xad2644", "wan": "0xad26a4", "money": "0xad26dc",
    }
    verified_history_references = {}
    for key, site in expected_history_keys.items():
        reference = next((row for row in history_references if row.get("value") == key
                          and site in row.get("reference_instructions", [])), None)
        if reference is None:
            raise ValueError(f"history.re event-59 formatter no longer references {key!r} at {site}")
        verified_history_references[key] = {"site": site, "value": reference["value"]}

    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    expected_text = {
        "eventt590": "打上山門，聲稱",
        "eventt591": "對其始亂終棄並拿出了證據，為了維護和",
        "eventt592": "的關係，不得不賠償了對方",
        "money": "靈石",
    }
    if any(resources.get(key) != value for key, value in expected_text.items()):
        raise ValueError("Event-59 or money localization changed")

    evidence = {
        "status": "PASS_HASH_PINNED_EVENT59_COMPENSATION_PATH",
        "subject": "person.addday event 59 indexed compensation deduction",
        "target": {
            "bundle_id": "com.hydrozoa.bac", "app_version": "1.368", "build": "4", "architecture": "arm64",
            "unityframework_sha256": EXPECTED_SHA256["unityframework"],
            "metadata_sha256": EXPECTED_SHA256["metadata"],
        },
        "table": {
            "field": "dns.lv_money", "type": "Single[]", "native_field_offset": "0x298",
            "field_rva_sha256": candidate["field_rva_sha256"], "values": LV_MONEY,
            "index": "person._level_l at +0xD8",
        },
        "amount_formula": {
            "pseudocode": "truncate_to_int64(float32(UnityRandomRange(0.8f, 1.2f) * float32(truncate_to_int64(dns.lv_money[level]) * 100)))",
            "verified_operations": [
                "Loads dns.lv_money[person._level_l] after a bounds check.",
                "Calls UnityEngine.Random.Range with float32 bounds 0.8 and 1.2.",
                "Truncates the Single table value to int64, multiplies by 100, and converts that integer to float32.",
                "Multiplies by the random Single and truncates the result to int64.",
            ],
            "prototype_helper": "calculateNativeGuestEvent59CompensationAmount(level, normalizedUnitSample)",
            "helper_scope": "Reproduces the arithmetic for a supplied normalized draw; it does not reproduce Unity's RNG stream.",
            "rng_evidence": {
                "path": "research/evidence/native-unity-rng-boundary-analysis.json",
                "range_formula": "min * r + max * (1 - r)",
                "scope": "hash-pinned float Range core; process seed and cross-system call order remain unresolved",
            },
        },
        "verified_instruction_sites": verified_instructions,
        "event_context": {
            "verified_partial_gates": [
                "Requires event tags 10 and 13 to be absent from the person's tags list.",
                "Checks (_fami | 2) == 6.",
                "Calls person.clearfriends, then uses the person's friends list for selection.",
                "Requires at least one remaining friend; selects by truncating Unity Random.Range(0, friendCount - 0.01f).",
                "Rejects a selected person with _leave=true, a lower _level_l, or a friends list containing the actor ID.",
            ],
            "ledger": {
                "key": "money", "key_reference": money_reference,
                "effect": "Subtracts the computed amount from root.floats[money] and writes zero when the result is negative.",
            },
            "partner_history_and_effects": {
                "history_target": "selected friend",
                "personal_payload": "[year, 59, actor.fami, actor.id, selectedFriend.id, displayAmount, displayFlag]",
                "sect_payload": "[59, actor.fami, actor.id, selectedFriend.id, displayAmount, displayFlag]",
                "post_history_roll": "Unity Random.value is sampled; when < 0.5 and actor tag 19 is absent, defriends(selectedFriend.id) then setenemy(selectedFriend.id) is called.",
                "display_amount": "If the computed amount exceeds Int32.MaxValue, the history amount is divided by 100 and displayFlag is set; otherwise the amount is preserved and the flag is zero.",
            },
            "localized_text": {key: resources[key] for key in ("eventt590", "eventt591", "eventt592", "money")},
        },
        "source_hashes": EXPECTED_SHA256,
        "sect_history_formatter": {
            "method": "history.re(System.Int32[] list)",
            "payload": "[59, fami, actorId, selectedFriendId, displayAmount, displayFlag]",
            "output_segments": [
                "event0 + year + event1 + fami + fami{list[1]} + de",
                "info{list[2]}",
                "eventt590",
                "name{list[3]}",
                "when list[5] == 1: eventt591 + fami + fami{list[1]} + eventt592 + list[4] + wan + money",
            ],
            "localized_resource_references": verified_history_references,
            "verified_instruction_sites": verified_history_instructions,
            "resource_values": {
                key: resources[key] for key in (
                    "event0", "event1", "eventt590", "eventt591", "eventt592",
                    "fami", "fami4", "fami5", "fami6", "de", "wan", "money",
                )
            },
            "limitations": [
                "history.re reads the native year cache at formatting time; event-time cache refresh parity is unresolved.",
                "Root source-name info click styling and controlled original-app visual comparison are unresolved.",
            ],
        },
        "limitations": [
            "The normalized draw uses the hash-pinned Unity float Range core; process RNG seed and cross-system call-order parity remain unresolved.",
            "The native global random call order and event-time year-cache refresh timing are not reproduced by the prototype.",
            "Static analysis and localization extraction do not establish controlled original-app runtime or UI parity.",
        ],
    }
    OUTPUT.write_text(f"{json.dumps(evidence, ensure_ascii=False, indent=2)}\n", encoding="utf-8")
    print(json.dumps({
        "status": evidence["status"], "table_values": len(LV_MONEY),
        "verified_instruction_sites": len(verified_instructions),
        "money_literal_site": money_reference["reference_instructions"],
        "report": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
