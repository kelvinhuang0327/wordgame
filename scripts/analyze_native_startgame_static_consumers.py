#!/usr/bin/env python3
"""Trace native initial traits and their root.cgongde display calculation."""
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
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_TRAIT_CALLBACK = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass79_1.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
MYDICINT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
LIST_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
MYDICINT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicint.cs"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
FIELD_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
JOB_ROLE_ANALYSIS = PROJECT / "research/evidence/native-job-role-analysis.json"
PERSON_CONSTRUCTOR_ANALYSIS = PROJECT / "research/evidence/native-person-constructor-defaults-analysis.json"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-startgame-static-consumers-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root_trait_callback": "e8991c67d418f8e33768880822e5939a6ff34be47cedaeca132ec85d93b8398f",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "mydicint_isil": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
    "list_isil": "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "mydicint_cs": "a4e634940a922d008af6be45808ab5335312e18289358de65d0b63607c6b03b7",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "field_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "job_role_analysis": "08381af8e0edaa96d1d15723378c1c769fe1d51fa23d7b9ca77c10dc8c33f46d",
    "resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "person_constructor_analysis": "c506bb32bd30bf83831d846f7bee8a4fd5f9639e237d068d3930a7a2997dfda4",
}
EXPECTED_VALUES = {
    "lg_gd": [-20, -15, -10, -7, -3, -1, 0, 0],
    "tag_start": [0, 1, 2, 3, 4, 5, 6, 7, 8, 19],
    "tag_gd": [-3, -2, -1, -1, -30, -20, -10, -10, -10, -3],
}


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


def require_instructions(actual: dict[str, str], expected: dict[str, str], label: str) -> None:
    for address, instruction in expected.items():
        if actual.get(address.lower()) != instruction:
            raise ValueError(f"{label} {address}: expected {instruction!r}, found {actual.get(address.lower())!r}")


def main() -> None:
    for path, key in (
        (UNITY, "unityframework"), (METADATA, "metadata"), (ROOT_ISIL, "root_isil"),
        (ROOT_TRAIT_CALLBACK, "root_trait_callback"), (PERSON_ISIL, "person_isil"), (MYDICINT_ISIL, "mydicint_isil"),
        (LIST_ISIL, "list_isil"), (PERSON_CS, "person_cs"), (MYDICINT_CS, "mydicint_cs"), (DNS_CS, "dns_cs"), (ROOT_CS, "root_cs"),
        (FIELD_CANDIDATES, "field_candidates"), (JOB_ROLE_ANALYSIS, "job_role_analysis"), (RESOURCES, "resources"),
        (PERSON_CONSTRUCTOR_ANALYSIS, "person_constructor_analysis"),
    ):
        pinned(path, key)

    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    trait_callback_text = ROOT_TRAIT_CALLBACK.read_text(encoding="utf-8")
    person_text = PERSON_ISIL.read_text(encoding="utf-8")
    mydicint_text = MYDICINT_ISIL.read_text(encoding="utf-8")
    list_text = LIST_ISIL.read_text(encoding="utf-8")
    startgame = method_instructions(root_text, "System.Void startgame()")
    cgongde = method_instructions(root_text, "System.Int64 cgongde()")
    showtagrect = method_instructions(root_text, "System.Void showtagrect()")
    get_item = method_instructions(mydicint_text, "System.Int64 get_Item(System.String i)")
    trait_callback = method_instructions(trait_callback_text, "System.Void <startgame>b__8()")
    require_instructions(trait_callback, {
        "0x00bf57cc": "LDR W9, [X19 + 0x10]",
        "0x00bf57dc": "BL 0xD028EC",
        "0x00bf57e4": "CBZ W0, 0xBF581C",
        "0x00bf5814": "BL 0xD04348",
        "0x00bf5830": "BL 0xB3F434",
        "0x00bf5848": "BL 0xB5D034",
    }, "root.<startgame>b__8")
    addtag = method_instructions(person_text, "System.Void addtag(System.Int32 n)")
    require_instructions(addtag, {
        "0x00b3f470": "LDR X0, [X19 + 0xC0]",
        "0x00b3f484": "STR W20, [X31 + 0xC]",
        "0x00b3f48c": "BL 0xB29F14",
    }, "person.addtag")
    list_contains = method_instructions(list_text, "System.Boolean Contains(T item)")
    list_remove = method_instructions(list_text, "System.Boolean Remove(T item)")
    if list_contains.get("0x00d028ec") is None or list_remove.get("0x00d04348") is None:
        raise ValueError("List<T>.Contains/Remove method entries changed")
    require_instructions(startgame, {
        "0x00b57164": "MOV X25, X0",
        "0x00b57170": "MOV X22, X26",
        "0x00b57174": "STR X25, [X22 + 0x18]!",
        "0x00b57184": "LDR X25, [X22]",
        "0x00b571a0": "MOV X0, X25",
        "0x00b57254": "LDR X0, [X22]",
        "0x00b57258": "CBZ X0, 0xB58BDC",
        "0x00b5725c": "MOVZ W1, 0x6",
        "0x00b57264": "BL 0xB3F3E4",
        "0x00b57268": "LDR X0, [X22]",
        "0x00b57270": "MOVZ W1, 0xF",
        "0x00b57278": "BL 0xB3F384",
        "0x00b5727c": "LDR X0, [X22]",
        "0x00b57284": "MOVZ W1, 0x0",
        "0x00b5728c": "BL 0xB3F424",
        "0x00b57290": "LDR X0, [X22]",
        "0x00b57298": "MOVZ W1, 0x1",
        "0x00b572a0": "BL 0xB40150",
        "0x00b572a4": "LDR X0, [X22]",
        "0x00b572ac": "MOVZ W1, 0x0",
        "0x00b572b4": "BL 0xB40210",
        "0x00b572b8": "LDR X0, [X22]",
        "0x00b572c0": "MOVZ W1, 0x1",
        "0x00b572c8": "BL 0xB3F40C",
        "0x00b57fa0": "LDR X0, [X19 + 0xB0]",
        "0x00b57fa8": "ADRP X8, 0x1315000",
        "0x00b57fac": "ADD X8, X8, 0x4C0",
        "0x00b57fb0": "LDR X1, [X8]",
        "0x00b57fb4": "MOVZ W2, 0x3",
        "0x00b57fbc": "BL 0xB3C924",
        "0x00b58538": "LDR X8, [X8 + 0x260]",
        "0x00b58540": "LDRSW X9, [X9 + 0x80]",
        "0x00b58550": "ADD X8, X8, X9, 0x2, LSL",
        "0x00b585b0": "LDR W8, [X8 + 0x20]",
        "0x00b585b4": "TBNZ X8, 0x1F, 0xB585D4",
        "0x00b58e70": "LDR X8, [X8 + 0x288]",
        "0x00b58e84": "ADD X0, X8, X25",
        "0x00b58e8c": "BL 0xF5955C",
        "0x00b58f34": "LDR X8, [X8 + 0x288]",
        "0x00b58fb4": "ADD X8, X8, X20, 0x2, LSL",
        "0x00b58fc0": "BL 0xF5955C",
    }, "root.startgame")
    require_instructions(cgongde, {
        "0x00b59974": "LDR X0, [X19 + 0xB0]",
        "0x00b59994": "BL 0xB2B388",
        "0x00b599c4": "LDR X23, [X8 + 0x260]",
        "0x00b599e8": "LDRSW X8, [X8 + 0x80]",
        "0x00b59a00": "ADD X8, X23, X8, 0x2, LSL",
        "0x00b59a04": "LDRSW X8, [X8 + 0x20]",
        "0x00b59a38": "LDR X9, [X8 + 0x290]",
        "0x00b59a64": "LDR X9, [X8 + 0x288]",
        "0x00b59a80": "LDR W25, [X9, X23, LSL #2]",
        "0x00b59aa0": "LDR X0, [X8 + 0xC0]",
        "0x00b59ab4": "BL 0xD028EC",
        "0x00b59a14": "LDRSW X8, [X8, X23, LSL #2]",
        "0x00b59a18": "ADD X19, X19, X8",
    }, "root.cgongde")
    require_instructions(showtagrect, {
        "0x00b5d1d4": "BL 0xB59910",
        "0x00b5d1e4": "BL 0xF5AB70",
    }, "root.showtagrect")
    require_instructions(get_item, {
        "0x00b2b3d0": "LDR X0, [X20 + 0x10]",
        "0x00b2b3e8": "BL 0xCC0DE4",
        "0x00b2b3ec": "CBZ W0, 0xB2B428",
        "0x00b2b428": "MOVZ X0, 0x0",
        "0x00b2b43c": "RET",
    }, "mydicint.get_Item")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    dns_cs = DNS_CS.read_text(encoding="utf-8")
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    mydicint_cs = MYDICINT_CS.read_text(encoding="utf-8")
    if "public int _linggen; //Field offset: 0x80" not in person_cs:
        raise ValueError("person._linggen declaration changed")
    person_setters = {
        "linggen": method_instructions(person_text, "System.Void set_linggen(System.Int32 value)"),
        "age": method_instructions(person_text, "System.Void set_age(System.Int32 value)"),
        "fami": method_instructions(person_text, "System.Void set_fami(System.Int32 value)"),
        "level_l": method_instructions(person_text, "System.Void set_level_l(System.Int32 value)"),
        "level_s": method_instructions(person_text, "System.Void set_level_s(System.Int32 value)"),
        "job": method_instructions(person_text, "System.Void set_job(System.Int32 value)"),
    }
    exp_setter = method_instructions(person_text, "System.Void set_exp(System.Single value)")
    require_instructions(exp_setter, {"0x00b40138": "STR S0, [X0 + 0xD4]"}, "person.set_exp")
    require_instructions(person_setters["linggen"], {
        "0x00b3f3e4": "CMP W1, 0x7",
        "0x00b3f3e8": "MOVZ W8, 0x7",
        "0x00b3f3ec": "CSEL W8, W1, W8, LT",
        "0x00b3f3f0": "BIC W8, W8, W8, 0x1F",
        "0x00b3f3f4": "STR W8, [X0 + 0x80]",
        "0x00b3f3f8": "MOVZ W8, 0x1",
        "0x00b3f3fc": "STRB W8, [X0 + 0x10]",
        "0x00b3f400": "RET",
    }, "person.set_linggen")
    require_instructions(person_setters["age"], {"0x00b3f384": "STR W1, [X0 + 0x6C]"}, "person.set_age")
    require_instructions(person_setters["fami"], {"0x00b3f424": "STR W1, [X0 + 0x94]"}, "person.set_fami")
    require_instructions(person_setters["level_l"], {"0x00b40150": "STR W1, [X0 + 0xD8]"}, "person.set_level_l")
    require_instructions(person_setters["level_s"], {"0x00b4021c": "STR W8, [X0 + 0xE8]"}, "person.set_level_s")
    require_instructions(person_setters["job"], {"0x00b3f40c": "STR W1, [X0 + 0x90]"}, "person.set_job")
    if "public List<Int32> tags; //Field offset: 0xC0" not in person_cs:
        raise ValueError("person.tags declaration changed")
    if "public static Int32[] lg_gd; //Field offset: 0x260" not in dns_cs:
        raise ValueError("dns.lg_gd declaration changed")
    if "public static Int32[] tag_start; //Field offset: 0x288" not in dns_cs:
        raise ValueError("dns.tag_start declaration changed")
    if "public static Int32[] tag_gd; //Field offset: 0x290" not in dns_cs:
        raise ValueError("dns.tag_gd declaration changed")
    if "public mydicint ints; //Field offset: 0xA8" not in root_cs or "public mydicint sf; //Field offset: 0xB0" not in root_cs:
        raise ValueError("root.ints/root.sf declarations changed")
    if "public Dictionary<String, Int64> re; //Field offset: 0x10" not in mydicint_cs:
        raise ValueError("mydicint backing dictionary declaration changed")

    fields = json.loads(FIELD_CANDIDATES.read_text(encoding="utf-8"))
    direct = {row["name"]: row for row in fields["direct_field_candidates"]}
    expected_field_meta = {
        "lg_gd": ("0x260", "ac68df2d1d25a03541b19b20be334cc0a5cc274ae9ac5b7bc9c1e6a74e6424c5"),
        "tag_start": ("0x288", "153b40acdc66d50cf314ce0d1fde06bde957368344ed7c1bddd6d44208780cab"),
        "tag_gd": ("0x290", "7a0a92f94b9cff20ec6cfa012d832dda0ce09245e8f72ac1a622cfbf424c6bf5"),
    }
    for name, values in EXPECTED_VALUES.items():
        row = direct.get(name)
        offset, blob_hash = expected_field_meta[name]
        if (row is None or row.get("declared_type") != "Int32[]" or row.get("native_field_offset") != offset
                or row.get("field_rva_status") != "resolved" or row.get("field_rva_sha256") != blob_hash
                or row.get("typed_values") != values):
            raise ValueError(f"dns.{name} FieldRVA type, offset, hash or values changed")

    job_roles = json.loads(JOB_ROLE_ANALYSIS.read_text(encoding="utf-8"))
    if (job_roles.get("target", {}).get("framework_sha256") != EXPECTED_SHA256["unityframework"]
            or job_roles.get("target", {}).get("metadata_sha256") != EXPECTED_SHA256["metadata"]):
        raise ValueError("native job-role report targets a different UnityFramework or metadata build")
    job_one = next((row for row in job_roles.get("method_evidence", {}).get("role_title_decoder", {}).get("core_codes", [])
                    if row.get("code") == 1), None)
    if not job_one or job_one.get("literal_key") != "job1" or job_one.get("title") != "掌門":
        raise ValueError("native job code 1 no longer resolves to the localized 掌門 role")

    constructor_report = json.loads(PERSON_CONSTRUCTOR_ANALYSIS.read_text(encoding="utf-8"))
    constructor_exp = next((row for row in constructor_report.get("zero_initialized_person_fields", [])
                            if row.get("field") == "_exp"), None)
    constructor_expspeed = next((row for row in constructor_report.get("zero_initialized_person_fields", [])
                                 if row.get("field") == "_expspeed"), None)
    constructor_eventnum = constructor_report.get("explicit_constructor_defaults", {}).get("eventnum_and_partner0")
    constructor_lgs = next((row for row in constructor_report.get("constructor_arrays", [])
                            if row.get("field") == "lgs"), None)
    constructor_books = next((row for row in constructor_report.get("constructor_collections", [])
                              if row.get("field") == "books"), None)
    if (constructor_report.get("status") != "PASS_HASH_PINNED_PERSON_CONSTRUCTOR_DEFAULTS"
            or constructor_report.get("target", {}).get("unityframework_sha256") != EXPECTED_SHA256["unityframework"]
            or not constructor_exp or constructor_exp.get("offset") != "0xd4" or constructor_exp.get("value") != 0.0
            or constructor_exp.get("direct_store_scan") != {"constructor": [], "creator": []}
            or not constructor_expspeed or constructor_expspeed.get("offset") != "0x118"
            or constructor_expspeed.get("value") != 0.0
            or constructor_expspeed.get("direct_store_scan") != {"constructor": [], "creator": []}
            or not constructor_eventnum or constructor_eventnum.get("field_offset") != "0x160"
            or constructor_eventnum.get("value_per_field", {}).get("eventnum") != -1
            or not constructor_lgs or constructor_lgs.get("offset") != "0x88"
            or constructor_lgs.get("element_type") != "System.Boolean"
            or constructor_lgs.get("length") != 8
            or constructor_lgs.get("initial_values") != [False] * 8
            or not constructor_books or constructor_books.get("offset") != "0xB8"
            or constructor_books.get("element_type") != "System.Int32"
            or constructor_books.get("initial_ids") != []
            or constructor_books.get("list_empty_state", {}).get("count_offset") != "0x18"
            or constructor_books.get("list_empty_state", {}).get("parameterless_constructor_no_count_store") != []):
        raise ValueError("person constructor report no longer proves fresh exp/eventnum/lgs/books defaults for this build")
    if ("public Boolean[] lgs; //Field offset: 0x88" not in person_cs
            or "public List<Int32> books; //Field offset: 0xB8" not in person_cs):
        raise ValueError("person.lgs or person.books declaration changed")

    require_instructions(startgame, {
        "0x00b57160": "BL 0xA54B84",
        "0x00b5716c": "BL 0xB4CA48",
    }, "root.startgame fresh founder allocation/constructor")
    if any(re.search(r"\bBL\s+0x0?B40138\b", instruction, re.IGNORECASE) for instruction in startgame.values()):
        raise ValueError("root.startgame unexpectedly calls person.set_exp")
    direct_exp_stores = [
        {"address": address, "instruction": instruction}
        for address, instruction in startgame.items()
        if re.search(r"\b(?:STR|STUR|STP)(?:B|H|S|D|Q)?\b.*\[X\w+ \+ 0xD4\]", instruction, re.IGNORECASE)
    ]
    direct_eventnum_stores = [
        {"address": address, "instruction": instruction}
        for address, instruction in startgame.items()
        if re.search(r"\b(?:STR|STUR|STP)(?:B|H|S|D|Q)?\b.*\[X\w+ \+ 0x160\]", instruction, re.IGNORECASE)
    ]
    if direct_exp_stores or direct_eventnum_stores:
        raise ValueError(f"root.startgame now directly writes constructor defaults: exp={direct_exp_stores}, eventnum={direct_eventnum_stores}")

    sys.path.insert(0, str(PROJECT / "scripts"))
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from extract_static_game_data import macho_segments

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    refs = scan_literal_references(binary, metadata, macho_segments(binary), parse_isil_method(root_text, "System.Void startgame()"))
    cgongde_refs = scan_literal_references(binary, metadata, macho_segments(binary), parse_isil_method(root_text, "System.Int64 cgongde()"))
    showtagrect_refs = scan_literal_references(binary, metadata, macho_segments(binary), parse_isil_method(root_text, "System.Void showtagrect()"))

    def require_literal(value: str, address: str, method_refs: list[dict], method: str) -> dict:
        site = address.lower()
        result = next((ref for ref in method_refs if ref["value"] == value and ref["reference_instructions"][0] == site), None)
        if result is None:
            raise ValueError(f"{method} no longer references literal {value!r} at {site}")
        return result

    tagbt_literal = require_literal("tagbt", "0xb58e94", refs, "root.startgame")
    tag_literal = require_literal("tag", "0xb5906c", refs, "root.startgame")
    fresh_gongde_base_literal = require_literal("gongde", "0xb57fa8", refs, "root.startgame")
    gongde_literal = require_literal("gongde", "0xb5868c", refs, "root.startgame")
    cgongde_key_literal = require_literal("gongde", "0xb59954", cgongde_refs, "root.cgongde")
    showtagrect_label_literal = require_literal("gongde", "0xb5d0dc", showtagrect_refs, "root.showtagrect")
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    localized_tags = {str(tag_id): resources.get(f"tag{tag_id}") for tag_id in EXPECTED_VALUES["tag_start"]}
    if any(not label for label in localized_tags.values()):
        raise ValueError("A dns.tag_start id has no matching localized tag{ID} label")
    localized_descriptions = {str(tag_id): resources.get(f"tag{tag_id}c") for tag_id in EXPECTED_VALUES["tag_start"]}
    if any(not description for description in localized_descriptions.values()):
        raise ValueError("A dns.tag_start id has no matching localized tag{ID}c description")

    evidence = {
        "status": "PASS_HASH_PINNED_STARTGAME_GONGDE_CONSUMER_PATHS",
        "subject": "Native initial-trait selection and root.cgongde display calculation",
        "target": {
            "bundle_id": "com.hydrozoa.bac", "app_version": "1.368", "build": "4", "architecture": "arm64",
            "unityframework_sha256": EXPECTED_SHA256["unityframework"],
            "metadata_sha256": EXPECTED_SHA256["metadata"],
        },
        "consumers": {
            "founder_initialization": {
                "method": "root.startgame()",
                "semantics": "root.startgame allocates a fresh person, calls person..ctor(), stores and reloads that reference through the X22 collection slot, then assigns linggen=6, age=15, fami=0, level_l=1, level_s=0, and job=1 before the initial-trait selection screen is shown. The constructor-created books List<Int32> begins with Count=0.",
                "values": {"linggen_id": 6, "age": 15, "fami": 0, "level_l": 1, "level_s": 0, "job": 1},
                "constructor_defaults": {
                    "analysis": "research/evidence/native-person-constructor-defaults-analysis.json",
                    "analysis_sha256": EXPECTED_SHA256["person_constructor_analysis"],
                    "fresh_allocation_and_ctor": {
                        "allocation": startgame["0x00b57160"],
                        "constructor": startgame["0x00b5716c"],
                        "constructor_target": "person..ctor() at 0x00B4CA48",
                    },
                    "exp": {
                        "field": "person._exp",
                        "offset": "0xd4",
                        "value": 0.0,
                        "basis": "fresh IL2CPP allocation plus the hash-pinned constructor report's empty direct-store scans; root.startgame contains no direct +0xd4 store and does not call person.set_exp",
                        "setter_store": exp_setter["0x00b40138"],
                        "root_startgame_setter_calls": [],
                        "root_startgame_direct_stores": direct_exp_stores,
                    },
                    "nativeExpSpeed": {
                        "field": "person._expspeed / prototype nativeExpSpeed",
                        "offset": "0x118",
                        "value": 0.0,
                        "basis": "root.startgame constructs the founder through person..ctor; the hash-pinned constructor report finds no direct +0x118 store in person..ctor or root.creatperson",
                        "constructor_analysis": "research/evidence/native-person-constructor-defaults-analysis.json",
                        "constructor_analysis_sha256": EXPECTED_SHA256["person_constructor_analysis"],
                        "scope": "fresh-person construction only; original loadgame behavior for missing or malformed serialized _expspeed is unverified",
                    },
                    "eventnum": {
                        "field": "person.eventnum / prototype eventNum",
                        "offset": "0x160",
                        "value": -1,
                        "basis": "person..ctor explicitly stores -1 to the packed eventnum/partner0 pair; root.startgame contains no direct +0x160 store",
                        "packed_native_partner0": {"offset": "0x164", "value": -1},
                        "root_startgame_direct_stores": direct_eventnum_stores,
                    },
                    "native_book_ids": {
                        "field": "person.books / prototype nativeBookIds",
                        "offset": "0xb8",
                        "element_type": "System.Int32",
                        "initial_ids": [],
                        "initial_count": 0,
                        "constructor_analysis": "research/evidence/native-person-constructor-defaults-analysis.json",
                        "constructor_analysis_sha256": EXPECTED_SHA256["person_constructor_analysis"],
                        "basis": "root.startgame constructs the founder through person..ctor; the hash-pinned constructor initializes an empty List<Int32> at +0xB8, and its Count getter reads a zero-initialized +0x18 size field",
                        "confidence": "derived-static-path",
                        "limitation": "This establishes the fresh constructor state only; loaded/seeded book lists require their own input evidence, and later gameplay can append book IDs.",
                    },
                },
                "native_linggen_flags": {
                    "field": "person.lgs / prototype nativeLinggenFlags",
                    "offset": "0x88",
                    "element_type": "System.Boolean",
                    "length": 8,
                    "initial_values": [False] * 8,
                    "constructor_analysis": "research/evidence/native-person-constructor-defaults-analysis.json",
                    "constructor_analysis_sha256": EXPECTED_SHA256["person_constructor_analysis"],
                    "set_linggen_effect": {
                        "writes": {"linggen": "person._linggen +0x80", "onchange": "person.onchange +0x10"},
                        "does_not_write_lgs": True,
                        "instruction_sites": ["0x00B3F3E4", "0x00B3F3F4", "0x00B3F3FC"],
                    },
                    "initial_trait_callback_effect": "toggles person.tags through List<Int32>.Contains/Remove or person.addtag; lgs is not modified by the callback path",
                    "basis": "fresh Boolean[8] constructor allocation, root.startgame founder route, and hash-pinned set_linggen and initial-trait callback bodies",
                    "confidence": "derived-static-path",
                    "limitations": [
                        "This establishes the constructor defaults and analyzed new-game path; it is not a controlled original-runtime observation.",
                        "Writes hidden inside unrelated or opaque helper callees are not excluded.",
                        "Unity RNG parity and original-app save comparison remain unverified.",
                    ],
                },
                "job_role": {"code": 1, "literal_key": "job1", "localized_title": "掌門", "evidence": "research/evidence/native-job-role-analysis.json"},
                "person_reference_storage": {
                    "returned_pointer": startgame["0x00b57164"],
                    "collection_slot_write": startgame["0x00b57174"],
                    "slot_reload": startgame["0x00b57184"],
                    "setter_receiver": startgame["0x00b571a0"],
                },
                "setter_fields": {"linggen": "person._linggen +0x80", "age": "person._age +0x6C", "fami": "person._fami +0x94", "level_l": "person._level_l +0xD8", "level_s": "person._level_s +0xE8", "job": "person._job +0x90"},
                "verified_instructions": {
                    "root.startgame": {address: startgame[address.lower()] for address in (
                        "0x00B57160", "0x00B57164", "0x00B5716C", "0x00B57170", "0x00B57174", "0x00B57184", "0x00B571A0",
                        "0x00B57254", "0x00B57258", "0x00B5725C", "0x00B57264", "0x00B57268", "0x00B57270", "0x00B57278",
                        "0x00B5727C", "0x00B57284", "0x00B5728C", "0x00B57290", "0x00B57298", "0x00B572A0",
                        "0x00B572A4", "0x00B572AC", "0x00B572B4", "0x00B572B8", "0x00B572C0", "0x00B572C8")},
                    "person.set_linggen": {address: person_setters["linggen"][address.lower()] for address in (
                        "0x00B3F3E4", "0x00B3F3E8", "0x00B3F3EC", "0x00B3F3F0", "0x00B3F3F4", "0x00B3F3F8", "0x00B3F3FC", "0x00B3F400")},
                    "person.set_job": {"0x00B3F40C": person_setters["job"]["0x00b3f40c"]},
                },
                "prototype_status": "The native new-game founder receives the verified constructor projection including eight false lgs flags, an empty nativeBookIds list, exp=0.0, nativeExpSpeed=0.0 and eventNum=-1, then linggenId 6 (四靈根), age 15, fami 0, level_l 1, level_s 0, and job code 1 (掌門).",
            },
            "tag_start": {
                "native_field_offset": "0x288", "field_rva_sha256": expected_field_meta["tag_start"][1],
                "values": EXPECTED_VALUES["tag_start"], "method": "root.startgame()",
                "semantics": "root.startgame reads the Int32 array, constructs tagbt{ID} object names, and references tag{ID} localized labels for the listed IDs.",
                "native_string_literals": {"button_prefix": tagbt_literal, "label_prefix": tag_literal},
                "localized_labels": localized_tags,
                "localized_descriptions": localized_descriptions,
                "verified_callback": {
                    "method": "root.<startgame>b__8()",
                    "captured_value": "dns.tag_start[index]",
                    "when_already_selected": "List<Int32>.Remove(n) from person.tags",
                    "when_not_selected": "person.addtag(n), which accesses person.tags at +0xC0",
                    "refresh": "root.showtagrect()",
                    "instruction_anchors": {
                        address: trait_callback[address.lower()]
                        for address in ("0x00BF57CC", "0x00BF57DC", "0x00BF57E4", "0x00BF5814", "0x00BF5830", "0x00BF5848")
                    },
                    "person_addtag_instruction_anchors": {
                        address: addtag[address.lower()]
                        for address in ("0x00B3F470", "0x00B3F484", "0x00B3F48C")
                    },
                    "collection_method_entries": {
                        "List<T>.Contains": list_contains["0x00d028ec"],
                        "List<T>.Remove": list_remove["0x00d04348"],
                    },
                },
                "prototype_status": "The prototype exposes all 10 native IDs and localized names/descriptions, toggles the starting leader's tags, and displays each exact tag_gd delta plus the complete native gongde total including the verified founder linggen term. Controlled original UI parity remains unresolved.",
            },
            "gongde": {
                "method": "root.cgongde() rendered by root.showtagrect()",
                "semantics": "root.cgongde returns root.sf['gongde'] + dns.lg_gd[person._linggen] + the sum of dns.tag_gd[i] for each index where dns.tag_start[i] is present in person.tags.",
                "fresh_start_base": {
                    "field": "root.sf",
                    "field_offset": "0xB0",
                    "key": fresh_gongde_base_literal["value"],
                    "value": 3,
                    "semantics": "root.startgame writes the value 3 to root.sf['gongde'] before the native trait screen is shown.",
                    "native_string_literal": fresh_gongde_base_literal,
                    "instruction_anchors": {
                        address: startgame[address.lower()]
                        for address in ("0x00B57FA0", "0x00B57FB4", "0x00B57FBC")
                    },
                },
                "trait_adjustments": [
                    {"index": index, "trait_id": trait_id, "gongde_delta": EXPECTED_VALUES["tag_gd"][index]}
                    for index, trait_id in enumerate(EXPECTED_VALUES["tag_start"])
                ],
                "native_string_literals": {"cgongde_base_key": cgongde_key_literal, "showtagrect_label": showtagrect_label_literal},
                "missing_base_key_behavior": {
                    "method": "mydicint.get_Item(System.String)",
                    "semantics": "The accessor checks the backing Dictionary<String, Int64>; when the key is absent, its false branch returns Int64 zero.",
                    "instruction_anchors": {
                        address: get_item[address.lower()]
                        for address in ("0x00B2B3D0", "0x00B2B3E8", "0x00B2B3EC", "0x00B2B428", "0x00B2B43C")
                    },
                },
                "verified_instructions": {
                    "cgongde": {
                        address: cgongde[address.lower()]
                        for address in ("0x00B59974", "0x00B59994", "0x00B599C4", "0x00B599E8", "0x00B59A00", "0x00B59A04", "0x00B59A38", "0x00B59A64", "0x00B59A80", "0x00B59AA0", "0x00B59AB4", "0x00B59A14", "0x00B59A18")
                    },
                    "showtagrect": {
                        address: showtagrect[address.lower()]
                        for address in ("0x00B5D1D4", "0x00B5D1E4")
                    },
                },
                "prototype_status": "Fresh-start root.sf['gongde']=3, founder linggenId 6 and selected trait terms are now combined into the complete static root.cgongde total on the new-game screen. Controlled original UI and save parity remain unresolved.",
            },
            "lg_gd": {
                "native_field_offset": "0x260", "field_rva_sha256": expected_field_meta["lg_gd"][1],
                "values": EXPECTED_VALUES["lg_gd"], "method": "root.startgame()",
                "semantics": "root.startgame indexes dns.lg_gd by person._linggen and branches on its sign; root.cgongde also adds dns.lg_gd[person._linggen] to the displayed gongde value.",
                "native_string_literal": gongde_literal,
                "prototype_status": "The static adjustment and fresh root.sf['gongde']=3 base are mapped; root.startgame initializes the founder _linggen to 6, so dns.lg_gd[6] contributes 0.",
            },
        },
        "verified_instructions": {
            address: startgame[address.lower()]
            for address in ("0x00B58538", "0x00B58540", "0x00B585B0", "0x00B585B4", "0x00B58E70", "0x00B58E84", "0x00B58E8C", "0x00B58F34", "0x00B58FB4", "0x00B58FC0")
        },
        "source_hashes": EXPECTED_SHA256,
        "limitations": [
            "The hash-pinned static trace does not establish controlled original-app input/output behavior, UI layout parity, or save serialization parity.",
            "exp=0.0 is inferred from fresh IL2CPP zero-initialization and the absence of a direct startgame write/set_exp call; indirect helper-callee writes are not ruled out.",
            "nativeExpSpeed=0.0 is sourced from the hash-pinned person constructor zero-init scan; it does not establish loadgame behavior for missing or malformed serialized _expspeed.",
            "Other gameplay consumers of these tags, initial native linggen flags, and Unity RNG behavior remain unverified.",
        ],
    }
    OUTPUT.write_text(f"{json.dumps(evidence, ensure_ascii=False, indent=2)}\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "founder_linggen_id": 6, "founder_job": "掌門", "tag_start_ids": len(EXPECTED_VALUES["tag_start"]), "tag_gd_values": len(EXPECTED_VALUES["tag_gd"]), "gongde_deltas": EXPECTED_VALUES["tag_gd"], "report": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
