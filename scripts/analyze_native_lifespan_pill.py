#!/usr/bin/env python3
"""Verify the native lifespan-pill mutation and history calls from pinned artifacts."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-lifespan-pill-analysis.json"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYDICFLOAT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicfloat.txt"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
BACKEND_REPORT = PROJECT / "research/evidence/native-backend-boundaries-analysis.json"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
PERSON_HISTORY_YEAR = PROJECT / "research/evidence/native-person-history-year-analysis.json"
HISTORY_TEXT_ANALYSIS = PROJECT / "research/evidence/native-history-text-resources-analysis.json"

EXPECTED = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "mydicfloat_isil": "f3a98d77741970620da5bcd547fdafd1a08b1925b5b04494dc9ae9f8203c03cd",
    "static_data": "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    "backend_report": "55d2482bbea2977af4702d88500105a7b167571d1bf29a3e77c8e50afd064c5c",
    "localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "person_history_year": "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029",
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read_pinned(path: Path, expected_hash: str) -> bytes:
    raw = path.read_bytes()
    actual = sha256(raw)
    if actual != expected_hash:
        raise ValueError(f"{path.relative_to(PROJECT)} SHA-256 changed: {actual}")
    return raw


def method_lines(disassembly: str, signature: str) -> dict[str, str]:
    start = disassembly.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method {signature} was not found")
    next_method = disassembly.find("\nMethod: ", start + 1)
    body = disassembly[start:] if next_method < 0 else disassembly[start:next_method]
    return {
        address.lower(): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", body, flags=re.MULTILINE
        )
    }


def method_isil(disassembly: str, signature: str) -> str:
    start = disassembly.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method {signature} was not found")
    next_method = disassembly.find("\nMethod: ", start + 1)
    body = disassembly[start:] if next_method < 0 else disassembly[start:next_method]
    marker = body.find("\nISIL:\n")
    if marker < 0:
        raise ValueError(f"Cpp2IL ISIL for {signature} was not found")
    return body[marker + len("\nISIL:\n"):]


def require_instruction(instructions: dict[str, str], address: str, expected: str) -> None:
    actual = instructions.get(address.lower())
    if actual != expected:
        raise ValueError(f"Expected {address} {expected!r}, got {actual!r}")


def main() -> None:
    root_raw = read_pinned(ROOT_ISIL, EXPECTED["root_isil"])
    person_raw = read_pinned(PERSON_ISIL, EXPECTED["person_isil"])
    root_cs_raw = read_pinned(ROOT_CS, EXPECTED["root_cs"])
    person_cs_raw = read_pinned(PERSON_CS, EXPECTED["person_cs"])
    dns_raw = read_pinned(DNS_ISIL, EXPECTED["dns_isil"])
    dns_cs_raw = read_pinned(DNS_CS, EXPECTED["dns_cs"])
    mydicfloat_raw = read_pinned(MYDICFLOAT_ISIL, EXPECTED["mydicfloat_isil"])
    static_data_raw = read_pinned(STATIC_DATA, EXPECTED["static_data"])
    backend_raw = read_pinned(BACKEND_REPORT, EXPECTED["backend_report"])
    localization_raw = read_pinned(LOCALIZATION, EXPECTED["localization"])
    person_history_year_raw = read_pinned(PERSON_HISTORY_YEAR, EXPECTED["person_history_year"])
    history_text_raw = HISTORY_TEXT_ANALYSIS.read_bytes()
    root = root_raw.decode("utf-8")
    person = person_raw.decode("utf-8")
    root_cs = root_cs_raw.decode("utf-8")
    person_cs = person_cs_raw.decode("utf-8")
    dns = dns_raw.decode("utf-8")
    dns_cs = dns_cs_raw.decode("utf-8")
    mydicfloat = mydicfloat_raw.decode("utf-8")
    static_data = json.loads(static_data_raw)
    backend = json.loads(backend_raw)
    person_history_year = json.loads(person_history_year_raw)
    history_text = json.loads(history_text_raw)
    if (person_history_year.get("status") != "PERSON_HISTORY_AND_PERSONS_LOG_SERIALIZATION_BINDING_CONFIRMED"
            or person_history_year.get("method", {}).get("lookup_key") != "year"
            or person_history_year.get("method", {}).get("constructed_json_row", {}).get("derived_shape")
            != "[person.id, root.ints['year'], payload[1], payload[2], ...]"):
        raise ValueError("The pinned person.addhistory root-year capture evidence changed")
    sect_event_93 = history_text.get("native_sect_lifespan_pill_history_event93", {})
    history_text_source_hashes = history_text.get("source_hashes", {})
    if (history_text.get("status") != "PASS_HASH_PINNED_RESOURCE_CANDIDATE_INVENTORY"
            or history_text.get("target", {}).get("unityframework_sha256") != EXPECTED["unityframework"]
            or history_text_source_hashes.get(str(ROOT_ISIL.relative_to(PROJECT))) != EXPECTED["root_isil"]
            or history_text_source_hashes.get(str(PERSON_HISTORY_YEAR.relative_to(PROJECT))) != EXPECTED["person_history_year"]
            or history_text.get("history_formatter", {}).get("direct_call_site")
            != "root.addhistorya(System.Int32[] list)"
            or sect_event_93.get("writer_method")
            != "root.useitem2(System.String) -> root.addhistorya(System.Int32[])"
            or sect_event_93.get("writer_payload") != [93, "discipleId"]
            or sect_event_93.get("return_shape", {}).get("ordered_output_segments", [None])[0]
            != "event0 + root.ints['year'].ToString() + event1"):
        raise ValueError("The pinned sect event-93 year and writer evidence changed")
    history_text_projection = {
        "unityframework_sha256": history_text["target"]["unityframework_sha256"],
        "root_isil_sha256": history_text_source_hashes[str(ROOT_ISIL.relative_to(PROJECT))],
        "person_history_year_sha256": history_text_source_hashes[str(PERSON_HISTORY_YEAR.relative_to(PROJECT))],
        "history_formatter_direct_call_site": history_text["history_formatter"]["direct_call_site"],
        "event93_method": sect_event_93["method"],
        "event93_writer_method": sect_event_93["writer_method"],
        "event93_writer_payload": sect_event_93["writer_payload"],
        "event93_ordered_output_segments": sect_event_93["return_shape"]["ordered_output_segments"],
    }
    history_text_projection_sha256 = sha256(json.dumps(
        history_text_projection, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8"))

    useitem2 = method_lines(root, "System.Void useitem2(System.String text)")
    useitemv = method_lines(root, "System.Void useitemv(System.Int32 p0n, System.Int32 num)")
    buydrug0 = method_lines(root, "System.Void buydrug0(System.String text)")
    dns_ctor = method_lines(dns, "System.Void .cctor()")
    mydicfloat_set = method_lines(mydicfloat, "System.Void set_Item(System.String i, System.Double value)")
    item_use_flow = method_isil(
        root, "System.Void useitemv(System.Int32 p0n, System.Int32 num)"
    )
    shop_entry = method_isil(root, "System.Void showshop()")
    purchase_flow = method_isil(root, "System.Void buydrug()")
    age_max = method_lines(person, "System.Int32 agemax()")
    agedrug_setter = method_lines(person, "System.Void set_agedrug(System.Int32 value)")
    live_setter = method_lines(person, "System.Void set_live(System.Boolean value)")
    feel_setter = method_lines(person, "System.Void set_feel(System.Int32 value)")
    attack_setter = method_lines(person, "System.Void set_atk(System.Int32 value)")
    friends_setter = method_lines(person, "System.Void setfriends(System.Int32 id0)")
    friends_setter0 = method_lines(person, "System.Void setfriends0(System.Int32 id0)")

    if "Call root.showask" not in item_use_flow:
        raise ValueError("The native item-use flow no longer calls root.showask")
    if "Call root.showshop0" not in shop_entry:
        raise ValueError("The native shop entry no longer routes through root.showshop0")
    if "Call root.getpost" not in purchase_flow or "Call MonoBehaviour.StartCoroutine" not in purchase_flow:
        raise ValueError("The native drug purchase no longer uses its verified backend coroutine")
    if "public Int32[] drugs; //Field offset: 0x78" not in root_cs:
        raise ValueError("The pinned root.drugs Int32[] field declaration changed")
    if ("public int _atk; //Field offset: 0xEC" not in person_cs
            or "public int atkmax; //Field offset: 0x11C" not in person_cs):
        raise ValueError("The pinned current/max attack field declarations changed")
    relationship_fields = {
        "partner": "public int partner; //Field offset: 0xA4",
        "friends": "public List<Int32> friends; //Field offset: 0x140",
        "refriends": "public List<Int32> refriends; //Field offset: 0x148",
    }
    if any(declaration not in person_cs for declaration in relationship_fields.values()):
        raise ValueError("The pinned partner/friends/refriends field declarations changed")

    shopmoney = static_data["static_scalars"]["shopmoney"]
    if (shopmoney.get("value") != 1_000_000_000
            or shopmoney.get("native_field_offset") != "0x2f0"
            or shopmoney.get("native", {}).get("initializer_va") != "0xb3101c"
            or shopmoney.get("native", {}).get("store_va") != "0xb31024"):
        raise ValueError("dns.shopmoney static initializer mapping changed")
    if "public static long shopmoney; //Field offset: 0x2F0" not in dns_cs:
        raise ValueError("The pinned dns.shopmoney declaration changed")
    for address, instruction in {
        "0x00b3101c": "MOVZ W9, 0xCA00",
        "0x00b31020": "MOVK W9, 0x3B9A0000",
        "0x00b31024": "STR X9, [X8 + 0x2F0]",
    }.items():
        require_instruction(dns_ctor, address, instruction)
    if not any(item.get("method") == "buydrug" and item.get("route") == "buydrug.php"
               for item in backend.get("php_route_references", [])):
        raise ValueError("The pinned backend report no longer maps buydrug to buydrug.php")

    for address, instruction in {
        "0x00b959a0": "LDR W8, [X20 + 0x70]",
        "0x00b959a4": "ADD W1, W8, 0x1",
        "0x00b959b0": "BL 0xB3F39C",
        "0x00b959d8": "MOVZ W9, 0x5D",
        "0x00b959dc": "STR W9, [X1 + 0x20]",
        "0x00b959e8": "LDR W8, [X20 + 0x28]",
        "0x00b959ec": "STR W8, [X1 + 0x24]",
        "0x00b959f4": "BL 0xB72B70",
        "0x00b95a18": "MOVZ W8, 0x5D",
        "0x00b95a1c": "B 0xB95ACC",
        "0x00b95acc": "STR W8, [X1 + 0x24]",
        "0x00b95ad0": "MOV X0, X20",
        "0x00b95ad8": "BL 0xB452A4",
        "0x00b95ae0": "MOVZ W1, 0x1",
        "0x00b95ae8": "BL 0xB3F0C0",
        "0x00b95af0": "ADD W1, W8, 0x64",
        "0x00b95afc": "BL 0xB40294",
        "0x00b95b00": "LDR W8, [X20 + 0xA4]",
        "0x00b95b58": "BL 0xB404C8",
        "0x00b95b5c": "LDR W8, [X21 + 0xA4]",
        "0x00b95b60": "LDR W9, [X20 + 0x28]",
        "0x00b95b64": "CMP W8, W9",
        "0x00b95b68": "B.EQ 0xB95C70",
        "0x00b95b6c": "MOVN W8, 0x0",
        "0x00b95b70": "STR W8, [X20 + 0xA4]",
        "0x00b95b98": "MOVZ W9, 0x93",
        "0x00b95ba8": "LDR W9, [X20 + 0x28]",
        "0x00b95bb8": "LDR W8, [X21 + 0x28]",
        "0x00b95bc4": "BL 0xB72B70",
        "0x00b95be8": "MOVZ W9, 0x93",
        "0x00b95c18": "BL 0xB452A4",
        "0x00b95c3c": "MOVZ W9, 0x93",
        "0x00b95c6c": "BL 0xB452A4",
        "0x00b95c70": "LDR X0, [X20 + 0x148]",
        "0x00b95ca4": "B.GE 0xB95D3C",
        "0x00b95cec": "CBZ W0, 0xB95C90",
        "0x00b95d34": "BL 0xB402EC",
        "0x00b95d3c": "LDR W1, [X20 + 0x11C]",
        "0x00b95d48": "BL 0xB40234",
    }.items():
        require_instruction(useitem2, address, instruction)

    for address, instruction in {
        "0x00b950ac": "LDR X8, [X19 + 0x78]",
        "0x00b950b4": "LDRSW X9, [X31 + 0xC]",
        "0x00b950c4": "ADD X8, X8, X9, 0x2, LSL",
        "0x00b950c8": "LDR W8, [X8 + 0x20]",
    }.items():
        require_instruction(useitemv, address, instruction)
    for address, instruction in {
        "0x00bdf1cc": "LDR X22, [X19 + 0x78]",
        "0x00bdf1fc": "STR W9, [X22 + 0x20]",
        "0x00bdf200": "LDR X22, [X19 + 0x78]",
        "0x00bdf23c": "STR W9, [X22 + 0x24]",
        "0x00bdf5a4": "LDR X8, [X0 + 0xB8]",
        "0x00bdf5a8": "LDR D9, [X8 + 0x2F0]",
        "0x00bdf5c4": "LDR X8, [X0 + 0xB8]",
        "0x00bdf5c8": "LDR D9, [X8 + 0x2F0]",
        "0x00bdf5f4": "SCVTF D0, D9",
        "0x00bdf5f8": "FADD D0, D8, D0",
        "0x00bdf60c": "LDR X1, [X21]",
        "0x00bdf614": "BL 0xB3C234",
    }.items():
        require_instruction(buydrug0, address, instruction)
    require_instruction(mydicfloat_set, "0x00b3c234", "SUB X31, X31, 0x50")

    for address, instruction in {
        "0x00b40b68": "LDR W9, [X19 + 0x70]",
        "0x00b40b6c": "MOVZ W10, 0x64",
        "0x00b40b70": "MADD W8, W9, W10, W8",
    }.items():
        require_instruction(age_max, address, instruction)
    require_instruction(agedrug_setter, "0x00b3f39c", "STR W1, [X0 + 0x70]")
    for address, instruction in {
        "0x00b3f108": "STRB W20, [X19 + 0x60]",
        "0x00b3f110": "STRB W8, [X19 + 0x10]",
    }.items():
        require_instruction(live_setter, address, instruction)
    for address, instruction in {
        "0x00b40294": "STR W1, [X0 + 0x138]",
        "0x00b4029c": "STRB W8, [X0 + 0x10]",
    }.items():
        require_instruction(feel_setter, address, instruction)
    for address, instruction in {
        "0x00b40234": "STR W1, [X0 + 0xEC]",
        "0x00b4023c": "STRB W8, [X0 + 0x10]",
    }.items():
        require_instruction(attack_setter, address, instruction)
    for address, instruction in {
        "0x00b4034c": "LDR W8, [X19 + 0x9C]",
        "0x00b40358": "LDR W8, [X19 + 0xA0]",
        "0x00b403e4": "LDR X0, [X19 + 0x140]",
        "0x00b40444": "LDR X0, [X21 + 0x148]",
        "0x00b404a4": "MOVZ W8, 0x1",
        "0x00b404a8": "STRB W8, [X19 + 0x10]",
        "0x00b404ac": "STRB W8, [X21 + 0x10]",
    }.items():
        require_instruction(friends_setter, address, instruction)
    for address, instruction in {
        "0x00b40510": "LDR X0, [X20 + 0x140]",
        "0x00b40520": "B.LT 0xB40548",
        "0x00b40544": "BL 0xB4056C",
        "0x00b40550": "BL 0xB402EC",
    }.items():
        require_instruction(friends_setter0, address, instruction)

    localization = json.loads(localization_raw)
    if "仙靈延寿丹" not in localization.get("drug1", ""):
        raise ValueError("The localized lifespan-pill name changed")
    if "100年" not in localization.get("askuseitem1", ""):
        raise ValueError("The localized +100-year confirmation changed")
    if localization.get("asknodrug1") != "當前未持有仙靈延寿丹，要前往商店購買嗎？":
        raise ValueError("The localized no-stock shop prompt changed")
    if localization.get("noshop") != "測試版暫不開放這個功能":
        raise ValueError("The localized test-version store restriction changed")
    if "壽元" not in localization.get("eventbt0", ""):
        raise ValueError("The localized lifespan event text changed")

    evidence = {
        "subject": "Native longevity pill useitem2 path",
        "status": "PASS_HASH_PINNED_STATIC_RECOVERY",
        "target": {
            "application": "/Applications/建立門派.app/Wrapper/ProductName.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED["unityframework"],
            "architecture": "arm64",
        },
        "sources": [
            {
                "path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
                "sha256": EXPECTED["root_isil"],
                "derived_from_unityframework_sha256": EXPECTED["unityframework"],
                "method": "root.useitem2(System.String)",
                "instructions": {address: useitem2[address] for address in (
                    "0x00b959a0", "0x00b959a4", "0x00b959b0", "0x00b959d8",
                    "0x00b959dc", "0x00b959e8", "0x00b959ec", "0x00b959f4",
                    "0x00b95a18", "0x00b95acc", "0x00b95ad0", "0x00b95ad8",
                )},
                "resolved_calls": {
                    "0x00B3F39C": "person.set_agedrug(System.Int32)",
                    "0x00B72B70": "root.addhistorya(System.Int32[])",
                    "0x00B452A4": "person.addhistory(System.Int32[])",
                    "0x00B3F0C0": "person.set_live(System.Boolean)",
                    "0x00B40294": "person.set_feel(System.Int32)",
                },
                "successful_lifespan_branch_continuation": {
                    "event_93_personal_history_then_branch": {
                        address: useitem2[address] for address in (
                            "0x00b95a18", "0x00b95a1c", "0x00b95acc", "0x00b95ad8",
                        )
                    },
                    "live_and_feel_writes": {
                        address: useitem2[address] for address in (
                            "0x00b95ae0", "0x00b95ae8", "0x00b95aec", "0x00b95af0", "0x00b95afc",
                        )
                    },
                    "attack_restore": {
                        "instructions": {address: useitem2[address] for address in (
                            "0x00b95d3c", "0x00b95d40", "0x00b95d48",
                        )},
                        "person.set_atk": {address: attack_setter[address] for address in (
                            "0x00b40234", "0x00b4023c",
                        )},
                        "field_declarations": {
                            "_atk": "public int _atk; //Field offset: 0xEC",
                            "atkmax": "public int atkmax; //Field offset: 0x11C",
                        },
                        "interpretation": "After the relationship-history loop completes, the successful useitem2 path loads person.atkmax and calls set_atk; the setter writes _atk and sets onchange. The previous _atk value is not read by this write, so the prototype does not require it as an input.",
                    },
                    "partner_and_refriends_reconciliation": {
                        "useitem2_instructions": {address: useitem2[address] for address in (
                            "0x00b95b00", "0x00b95b58", "0x00b95b5c", "0x00b95b60",
                            "0x00b95b64", "0x00b95b68", "0x00b95b6c", "0x00b95b70",
                            "0x00b95b98", "0x00b95ba8", "0x00b95bb8",
                            "0x00b95be8", "0x00b95c3c",
                            "0x00b95bc4", "0x00b95c18", "0x00b95c6c", "0x00b95c70",
                            "0x00b95ca4", "0x00b95cec", "0x00b95d34",
                        )},
                        "field_declarations": relationship_fields,
                        "person.setfriends": {address: friends_setter[address] for address in (
                            "0x00b4034c", "0x00b40358", "0x00b403e4", "0x00b40444",
                            "0x00b404a4", "0x00b404a8", "0x00b404ac",
                        )},
                        "person.setfriends0": {address: friends_setter0[address] for address in (
                            "0x00b40510", "0x00b40520", "0x00b40544", "0x00b40550",
                        )},
                        "resolved_calls": {
                            "0x00B404C8": "person.setfriends0(System.Int32)",
                            "0x00B402EC": "person.setfriends(System.Int32)",
                            "0x00B72B70": "root.addhistorya(System.Int32[])",
                            "0x00B452A4": "person.addhistory(System.Int32[])",
                        },
                        "interpretation": "When the pill user has a partner, native useitem2 resolves that partner and calls setfriends0 with the pill-user ID. It compares partner.partner with the pill-user ID; equality branches directly to the shared refriends loop and skips all three related-history writes. Otherwise it clears the pill user's partner field, then writes sect and two personal records using the ARM64 immediate 0x93 (decimal 147) with [147, pillUserId, partnerId]. The ordinary item-use records earlier in the same method remain event 93 (immediate 0x5D). It subsequently walks the pill user's refriends list and calls setfriends for each resolvable person; these setters synchronize friend/refriend lists and mark both people changed. The loop runs before the atkmax restore. The prototype applies these consequences only when the mapped relationship records and referenced people are complete.",
                    },
                    "setter_effects": {
                        "person.set_live": {address: live_setter[address] for address in (
                            "0x00b3f108", "0x00b3f110",
                        )},
                        "person.set_feel": {address: feel_setter[address] for address in (
                            "0x00b40294", "0x00b4029c",
                        )},
                        "person.set_atk": {address: attack_setter[address] for address in (
                            "0x00b40234", "0x00b4023c",
                        )},
                    },
                    "interpretation": "After event-93 personal history, the kind-1 branch flows into person.set_live(true), then computes current feel + 100 and calls person.set_feel; both setters mark the person changed.",
                },
                "related_item_and_shop_flow": {
                    "root.useitemv(System.Int32, System.Int32)": "calls root.showask",
                    "root.showshop()": "routes to root.showshop0",
                    "root.buydrug()": "calls root.getpost and starts a coroutine",
                    "backend_route": "buydrug.php, verified by the hash-pinned backend-boundaries analyzer",
                    "note": "Static evidence establishes these flows and localized strings separately; the exact asknodrug1 callback-to-shop binding remains unresolved.",
                },
                "native_drug_inventory": {
                    "root_field": "root.drugs is Int32[] at field offset 0x78 in the hash-pinned Cpp2IL declaration.",
                    "useitemv": "Reads the selected drugs array slot using the num argument as the element index.",
                    "buydrug0": "The backend response writes the first and second array slots at offsets 0x20 and 0x24, corresponding to Int32[] indexes 0 and 1.",
                    "useitem2": "The item-use branch with kind value 1 increments agedrug and writes event 93.",
                    "mapping": "Index 1 is derived for the localized drug1 lifespan pill; the serialized UI callback value was not recovered.",
                },
                "shopmoney_response_adjustment": {
                    "native_field": "dns.shopmoney",
                    "declared_type": "Int64",
                    "field_offset": "0x2F0",
                    "static_value": shopmoney["value"],
                    "initializer_instructions": {
                        address: dns_ctor[address] for address in ("0x00b3101c", "0x00b31020", "0x00b31024")
                    },
                    "consumer": "root.buydrug0(System.String text)",
                    "consumer_instructions": {
                        address: buydrug0[address] for address in (
                            "0x00bdf5a8", "0x00bdf5c8", "0x00bdf5f4", "0x00bdf5f8", "0x00bdf614",
                        )
                    },
                    "storage_method": "mydicfloat.set_Item(System.String, System.Double) at 0x00B3C234",
                    "operation": "Convert dns.shopmoney to Double, add it to a previously read mydicfloat value, then store through mydicfloat.set_Item.",
                    "backend_route": "buydrug.php",
                    "limitations": [
                        "The response key's product meaning, server calculation, purchase acceptance, and transaction side effects are not established by this client-side path.",
                        "No server request was sent; external response behavior remains unverified.",
                    ],
                },
                "interpretation": "The useitem2 branch increments agedrug, records event 93 (0x5D) in sect history with the disciple ID, then creates a second event-93 entry and calls person.addhistory. The pinned person.addhistory evidence confirms that it writes root.ints['year'] into the personal event payload; the prototype now preserves that captured year.",
            },
            {
                "path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs",
                "sha256": EXPECTED["root_cs"],
                "field": "public Int32[] drugs; //Field offset: 0x78",
                "interpretation": "Cpp2IL declares the native root.drugs inventory as an integer array.",
            },
            {
                "path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs",
                "sha256": EXPECTED["dns_cs"],
                "field": "public static long shopmoney; //Field offset: 0x2F0",
                "interpretation": "The native static field is an Int64; its static initializer and runtime load are pinned separately.",
            },
            {
                "path": "research/evidence/recovered-static-game-data.json",
                "sha256": EXPECTED["static_data"],
                "field": "dns.shopmoney",
                "value": shopmoney["value"],
                "native_field_offset": shopmoney["native_field_offset"],
            },
            {
                "path": "research/evidence/native-backend-boundaries-analysis.json",
                "sha256": EXPECTED["backend_report"],
                "route": {"method": "buydrug", "route": "buydrug.php"},
                "server_behavior": "NOT VERIFIED; no request was sent",
            },
            {
                "path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt",
                "sha256": EXPECTED["person_isil"],
                "derived_from_unityframework_sha256": EXPECTED["unityframework"],
                "methods": {
                    "person.agemax()": {address: age_max[address] for address in (
                        "0x00b40b68", "0x00b40b6c", "0x00b40b70",
                    )},
                    "person.set_agedrug(System.Int32)": {
                        "0x00b3f39c": agedrug_setter["0x00b3f39c"],
                    },
                    "person.setfriends(System.Int32)": {address: friends_setter[address] for address in (
                        "0x00b4034c", "0x00b40358", "0x00b403e4", "0x00b40444",
                        "0x00b404a4", "0x00b404a8", "0x00b404ac",
                    )},
                    "person.setfriends0(System.Int32)": {address: friends_setter0[address] for address in (
                        "0x00b40510", "0x00b40520", "0x00b40544", "0x00b40550",
                    )},
                },
                "interpretation": "agemax adds agedrug * 100 to the realm/layer age-table value; each successful pill use therefore extends the maximum age by 100 years. setfriends and setfriends0 implement the native friend/refriend synchronization used by the pill path.",
            },
            {
                "path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs",
                "sha256": EXPECTED["person_cs"],
                "fields": {
                    "_atk": "public int _atk; //Field offset: 0xEC",
                    "atkmax": "public int atkmax; //Field offset: 0x11C",
                    **relationship_fields,
                },
                "interpretation": "The current attack setter writes native _atk from the stored atkmax field; the current value is not an input to the restoration. Native partner/friends/refriends fields are also pinned for the relationship side effects.",
            },
            {
                "path": "research/evidence/native-person-history-year-analysis.json",
                "sha256": EXPECTED["person_history_year"],
                "method": "person.addhistory(System.Int32[] list)",
                "year_key": person_history_year["method"]["lookup_key"],
                "serialized_row_shape": person_history_year["method"]["constructed_json_row"]["derived_shape"],
                "interpretation": "At the event call, person.addhistory overwrites personal-history payload element 0 with root.ints['year']; event 93 now retains that mapped value.",
            },
            {
                "path": "research/evidence/native-history-text-resources-analysis.json",
                "semantic_fingerprint_sha256": history_text_projection_sha256,
                "verified_projection": history_text_projection,
                "interpretation": "The sect event-93 writer passes [93, discipleId] through root.addhistorya to history.re; its formatter reads root.ints['year'] at call time and builds the year/name/event segments. The event-time refresh order and a separate archive destination remain unresolved.",
            },
            {
                "path": "research/private/samples/resources.assets-40-af.json",
                "sha256": EXPECTED["localization"],
                "keys": ["drug1", "askuseitem1", "asknodrug1", "noshop", "eventbt0"],
                "values": {key: localization.get(key) for key in (
                    "drug1", "askuseitem1", "asknodrug1", "noshop", "eventbt0",
                )},
            },
        ],
        "derived_facts": [
            "useitem2 increments the disciple agedrug field by one in the successful item-use branch.",
            "The subsequent agemax calculation multiplies agedrug by 100 and adds it to the table age limit.",
            "The same successful branch writes event 93 to both root.addhistorya and person.addhistory.",
            "The hash-pinned person.addhistory analysis confirms that personal-history rows store root.ints['year']; event-93 records retain that native year for display and save round trips.",
            "The hash-pinned sect event-93 formatter reads root.ints['year'] at history.re call time; useitem2 sends [93, discipleId] through root.addhistorya before the personal addhistory write.",
            "After the event-93 personal-history write, the successful kind-1 branch calls person.set_live(true) and person.set_feel(currentFeel + 100); both setters set onchange=true.",
            "After the relationship-history loop, root.useitem2 loads the native atkmax field and calls person.set_atk; this setter overwrites _atk and sets onchange=true without reading the old _atk value.",
            "When a partner exists, root.useitem2 calls person.setfriends0 and compares partner.partner to the pill-user ID. A reciprocal link skips the related-history block; a nonreciprocal link clears the user's partner field and emits decimal event 147 (ARM64 immediate 0x93) with [147, userId, partnerId] to sect and both personal histories. Refriends synchronization then continues before attack restoration.",
            "Localized confirmation text describes one pill adding 100 years; the no-stock text offers a shop flow whose inventory acquisition rules are not modeled here.",
            "root.drugs is an Int32[] field; useitemv indexes it by num and buydrug0 updates slots 0 and 1. The age-drug branch is kind 1, so index 1 is used for the localized drug1 pill while the exact serialized callback value remains unknown.",
            "The item-use method calls root.showask, root.showshop routes through root.showshop0, and root.buydrug uses a backend coroutine; static evidence does not resolve the exact no-stock prompt callback binding.",
            "root.buydrug0 adds dns.shopmoney (1,000,000,000) to a previously read mydicfloat value before storing it; the response-key meaning and remote transaction semantics remain unknown.",
            "The localized test-version string says the store feature is not open; the prototype presents it after the no-stock prompt is accepted and does not simulate a purchase.",
        ],
        "prototype": {
            "stock_model": "resources.drugs mirrors native root.drugs as an integer array; the lifespan pill uses inferred slot 1. Version-22 resources.longevityPills counts migrate into slot 1.",
            "action_model": "Consumes one known stock item, increments agedrug, extends the computed maximum age by 100, restores live=true, adds 100 feel with native Int32 wrapping, restores current attack from maxAttack, marks onchange, and appends normal personal and sect event-93 records. With a partner, it emits related event 147 only when partner.partner does not point back; the reciprocal branch retains the partner and skips related-history writes. The UI asks the localized no-stock question when count is zero and shows the localized test-version store restriction if accepted; with stock, it asks before use.",
            "history_year_capture": "Normal event-93 output uses the mapped root.ints['year']; the nonreciprocal partner branch's event-147 personal records also capture that year via person.addhistory. Event-147 sect formatting is not mapped, while native event-time refresh order remains unresolved.",
            "unmodeled": [
                "Exact serialized UI callback value for native drug slot 1 and no-stock prompt binding.",
                "Acquisition conditions, prices, and backend/IAP behavior; purchase responses are remote and are not simulated.",
                "The remote shopmoney adjustment is documented from the client callback but is not applied locally because the response-key meaning and server transaction result are unresolved.",
                "Native event-time year refresh order, the separate sect-chronicle archive destination, and controlled original-app history rendering.",
                "Relationship consequences are applied only when partner/friends/refriends records and referenced people are fully mapped; malformed or partial relation inputs remain unresolved and are not mutated.",
                "Controlled original-app input/output comparison and pixel parity.",
            ],
        },
        "authority": "shipped-artifact",
        "confidence": "derived",
        "runtime_comparison": "NOT_RUN",
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
