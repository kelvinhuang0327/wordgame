#!/usr/bin/env python3
"""Pin the clean-game person registry and sect-master identity from startup code."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from decode_native_calendar import decode_global_string
from extract_static_game_data import file_offset_for_va, macho_segments, u32

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
PERSON_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
ASSEMBLY_ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
UNITY_GAMEOBJECT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/GameObject.txt"
UNITY_TRANSFORM_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Transform.txt"
UNITY_COMPONENT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Component.txt"
ROOT_CALLBACKS = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass79_0.txt"
OUTPUT = PROJECT / "research/evidence/native-starting-roster-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "person_layout": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "unity_gameobject_isil": "cf033fc2a46e497b8b8bbaccc762e17865b63c5f685de041cb4a8f35f2e250f8",
    "unity_transform_isil": "81d9a4f3374450752309766a17fd60eb0fadffcccda76938afe338ddd9c29d35",
    "unity_component_isil": "1914b874501c7bb04b2425e4aa9f0bd81065343d07980305b687bc8c6710936c",
    "root_callbacks": "7c0dc55e48eb71ab033cf6e1a29c03dc4e19173b1cdf151d90958d556016a183",
}
EXPECTED_ASSEMBLY_ISIL_INVENTORY = {
    "file_count": 161,
    "sha256": "357e52cebc01bbacfecc893f65d38e68b7566a13335f76e10fc11378bff7a589",
}
EXPECTED_DOJOB1_DIRECT_STORES = {
    ("root.txt", "0x00B57FCC"),
    ("root.txt", "0x00BA1E1C"),
    ("root.txt", "0x00BA1FB8"),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned(path: Path, name: str) -> str:
    actual = digest(path)
    expected = EXPECTED_SHA256[name]
    if actual != expected:
        raise ValueError(f"{path} SHA-256 changed: expected {expected}, got {actual}")
    return actual


def method_block(text: str, signature: str) -> str:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method is missing: {signature}")
    end = text.find("\nMethod: ", start + 1)
    return text[start:] if end < 0 else text[start:end]


def instruction_map(block: str) -> dict[str, str]:
    return {
        address.lower(): instruction.strip()
        for address, instruction in re.findall(r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", block, re.MULTILINE)
    }


def require(actual: dict[str, str], expected: dict[str, str], label: str) -> None:
    for address, instruction in expected.items():
        got = actual.get(address.lower())
        if got != instruction:
            raise ValueError(f"{label} {address}: expected {instruction!r}, got {got!r}")


def direct_calls(block: str) -> list[tuple[str, str]]:
    return re.findall(r"^\s*(0x[0-9A-Fa-f]+)\s+BL\s+(.+?)\s*$", block, re.MULTILINE)


def scan_dojob1_accesses() -> tuple[dict, list[dict[str, str]], list[dict[str, str]]]:
    files = sorted(ASSEMBLY_ISIL_DIR.rglob("*.txt"))
    inventory_hash = hashlib.sha256()
    reads: list[dict[str, str]] = []
    stores: list[dict[str, str]] = []
    field_ref = re.compile(r"\[X\d+ \+ 0x135\]", re.IGNORECASE)
    for path in files:
        relative = path.relative_to(ASSEMBLY_ISIL_DIR).as_posix()
        raw = path.read_bytes()
        encoded_path = relative.encode("utf-8")
        inventory_hash.update(len(encoded_path).to_bytes(4, "little"))
        inventory_hash.update(encoded_path)
        inventory_hash.update(len(raw).to_bytes(8, "little"))
        inventory_hash.update(raw)
        current_method = ""
        for line in raw.decode("utf-8", errors="replace").splitlines():
            if line.startswith("Method: "):
                current_method = line.removeprefix("Method: ")
                continue
            match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+([A-Z0-9.]+)\s+(.+?)\s*$", line)
            if not match or not field_ref.search(match.group(3)):
                continue
            record = {
                "file": relative,
                "method": current_method,
                "address": f"0x{int(match.group(1), 16):08X}",
                "instruction": f"{match.group(2)} {match.group(3)}",
            }
            if match.group(2).upper().startswith("STR"):
                stores.append(record)
            elif match.group(2).upper().startswith("LDR"):
                reads.append(record)
    inventory = {"file_count": len(files), "sha256": inventory_hash.hexdigest()}
    if inventory != EXPECTED_ASSEMBLY_ISIL_INVENTORY:
        raise ValueError(f"Assembly-CSharp ISIL inventory changed: {inventory}")
    observed_stores = {(row["file"], row["address"]) for row in stores}
    if observed_stores != EXPECTED_DOJOB1_DIRECT_STORES:
        raise ValueError(f"person.dojob1 direct store sites changed: {sorted(observed_stores)}")
    return inventory, reads, stores


def main() -> None:
    source_hashes = {
        "unityframework": pinned(UNITY, "unityframework"),
        "metadata": pinned(METADATA, "metadata"),
        "root_isil": pinned(ROOT_ISIL, "root_isil"),
        "dns_cs": pinned(DNS_CS, "dns_cs"),
        "person_layout": pinned(PERSON_LAYOUT, "person_layout"),
        "unity_gameobject_isil": pinned(UNITY_GAMEOBJECT_ISIL, "unity_gameobject_isil"),
        "unity_transform_isil": pinned(UNITY_TRANSFORM_ISIL, "unity_transform_isil"),
        "unity_component_isil": pinned(UNITY_COMPONENT_ISIL, "unity_component_isil"),
        "root_callbacks": pinned(ROOT_CALLBACKS, "root_callbacks"),
    }
    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    callbacks_text = ROOT_CALLBACKS.read_text(encoding="utf-8")
    methods = {
        name: method_block(root_text, signature)
        for name, signature in {
            "varinit": "System.Void varinit()",
            "newgame": "System.Void newgame()",
            "startgame9": "System.Void startgame9()",
            "startgame": "System.Void startgame()",
            "disstartgame": "System.Void disstartgame()",
            "startgame1": "System.Void startgame1()",
            "startgame2": "System.Void startgame2()",
        }.items()
    }
    showface = method_block(root_text, "System.Void showface(UnityEngine.Transform t0, System.Int32 p0n)")
    callback_b7 = method_block(callbacks_text, "System.Void <startgame>b__7()")
    instructions = {name: instruction_map(block) for name, block in methods.items()}

    require(instructions["varinit"], {
        "0x00b4f044": "LDR X0, [X8 + 0x30]",
        "0x00b4f080": "BL 0xCC0D74",
        "0x00b4f08c": "LDR X0, [X8 + 0x38]",
        "0x00b4f098": "BL 0xCC0D74",
    }, "root.varinit DNS registry clears")
    require(instructions["startgame9"], {
        "0x00b59524": "BL 0xB4EE50",
        "0x00b595b0": "B 0xB566D0",
    }, "root.startgame9 startup route")
    require(instructions["startgame"], {
        "0x00b5700c": "BL 0xB4EE50",
        "0x00b57160": "BL 0xA54B84",
        "0x00b5716c": "BL 0xB4CA48",
        "0x00b57228": "LDR X0, [X28]",
        "0x00b57230": "LDR X0, [X8 + 0x30]",
        "0x00b57238": "LDR X2, [X22]",
        "0x00b57248": "STR W31, [X31 + 0x38]",
        "0x00b5724c": "ADD X1, X31, 0x38",
        "0x00b57250": "BL 0xCC0444",
        "0x00b57fc0": "LDR X8, [X22]",
        "0x00b57fc4": "CBZ X8, 0xB58BDC",
        "0x00b57fc8": "MOVZ W9, 0x1",
        "0x00b57fcc": "STRB W9, [X8 + 0x135]",
        "0x00b57f68": "LDR X21, [X8 + 0x40]",
        "0x00b57f6c": "MOVZ W0, 0x3",
        "0x00b57f70": "MOVZ W1, 0x0",
        "0x00b57f78": "BL 0xB2BB2C",
    }, "root.startgame founder registry insertion")

    showface_instructions = instruction_map(showface)
    require(showface_instructions, {
        "0x00bbd9d0": "LDRB W24, [X22 + 0x135]",
        "0x00bbd9e8": "BL 0x16F8F94",
        "0x00bbd9ec": "CMP W24, 0x1",
        "0x00bbd9f0": "B.NE 0xBBDA0C",
        "0x00bbda04": "MOVZ W1, 0x1",
        "0x00bbda08": "B 0xBBDA20",
        "0x00bbda1c": "MOVZ W1, 0x0",
        "0x00bbda24": "BL 0x16ECC84",
    }, "root.showface dojob1 child visibility")
    unity_api_methods = {
        "gameobject": (UNITY_GAMEOBJECT_ISIL, "System.Void SetActive(System.Boolean value)", "0x016ECC84"),
        "transform": (UNITY_TRANSFORM_ISIL, "UnityEngine.Transform Find(System.String n)", "0x016F8F94"),
        "component": (UNITY_COMPONENT_ISIL, "UnityEngine.GameObject get_gameObject()", "0x016E8B34"),
    }
    for label, (path, signature, expected_address) in unity_api_methods.items():
        unity_text = path.read_text(encoding="utf-8")
        api_instructions = instruction_map(method_block(unity_text, signature))
        if expected_address.lower() not in api_instructions:
            raise ValueError(f"Unity {label} API method moved from {expected_address}")

    startgame_calls = direct_calls(methods["startgame"])
    person_ctor_sites = [address.lower() for address, callee in startgame_calls if callee == "0xB4CA48"]
    if person_ctor_sites != ["0x00b56f14", "0x00b5716c"]:
        raise ValueError(f"root.startgame person constructors changed: {person_ctor_sites}")
    if any(callee.lower() == "0xb55a30" for _, callee in startgame_calls):
        raise ValueError("root.startgame now directly calls root.creatperson")

    # startgame() uses the first person only as a name shell and inserts the
    # second, configured sect master into dns.persons under dictionary key 0.
    require(instructions["startgame"], {
        "0x00b56f14": "BL 0xB4CA48",
        "0x00b56f68": "STR X1, [X0 + 0x18]!",
        "0x00b56fa4": "STR X1, [X0 + 0x20]!",
        "0x00b5719c": "STR X1, [X25 + 0x18]!",
        "0x00b571b4": "STR X1, [X0 + 0x20]!",
    }, "founder name transfer")

    root_cs = (PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs").read_text(encoding="utf-8")
    dns_cs = DNS_CS.read_text(encoding="utf-8")
    if "public static Dictionary<Int32, person> persons; //Field offset: 0x30" not in dns_cs:
        raise ValueError("dns.persons declaration no longer maps static field +0x30")
    if "public static Dictionary<Int32, person> persons0; //Field offset: 0x38" not in dns_cs:
        raise ValueError("dns.persons0 declaration no longer maps static field +0x38")
    person_layout = PERSON_LAYOUT.read_text(encoding="utf-8")
    if "public bool dojob1; //Field offset: 0x135" not in person_layout:
        raise ValueError("person.dojob1 declaration no longer maps field +0x135")
    binary = UNITY.read_bytes()
    segments = macho_segments(binary)
    expected_dojob1_words = {
        0x00B57FC0: 0xF94002C8,
        0x00B57FC4: 0xB40060C8,
        0x00B57FC8: 0x52800029,
        0x00B57FCC: 0x3904D509,
    }
    raw_dojob1_words = {}
    for address, expected in expected_dojob1_words.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        if actual != expected:
            raise ValueError(f"founder dojob1 instruction changed at {address:#x}: {actual:#010x}")
        raw_dojob1_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    expected_showface_words = {
        0x00BBD9D0: 0x3944D6D8,
        0x00BBD9D4: 0x90009588,
        0x00BBD9D8: 0x911B0108,
        0x00BBD9E8: 0x942CED6B,
        0x00BBD9EC: 0x7100071F,
        0x00BBD9F0: 0x540000E1,
        0x00BBDA04: 0x52800021,
        0x00BBDA08: 0x14000006,
        0x00BBDA1C: 0x52800001,
        0x00BBDA24: 0x942CBC98,
    }
    raw_showface_words = {}
    for address, expected in expected_showface_words.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        if actual != expected:
            raise ValueError(f"showface dojob1 instruction changed at {address:#x}: {actual:#010x}")
        raw_showface_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    metadata = METADATA.read_bytes()
    dojob1_child_name = decode_global_string(
        binary, metadata, segments, "showface_dojob1_child_name",
        (0x00BBD9D4, 0x00BBD9D8, 8, 0x01E6D6C0, "job1"),
    )
    if "private void disstartgame()" not in root_cs or "private void startgame1()" not in root_cs:
        raise ValueError("startup callback method declarations changed")

    assembly_isil_inventory, dojob1_reads, dojob1_stores = scan_dojob1_accesses()

    startup_continuation = {
        "newgame_calls_startgame": "Call root.startgame" in methods["newgame"],
        "startgame9_calls_varinit_before_startgame": methods["startgame9"].index("Call root.varinit") < methods["startgame9"].index("Call root.startgame"),
        "startgame_calls_varinit_before_founder_allocation": methods["startgame"].index("0x00B5700C BL 0xB4EE50") < methods["startgame"].index("0x00B57160 BL 0xA54B84"),
        "startgame_button_calls_disstartgame": "Call root.disstartgame" in callback_b7,
        "disstartgame_calls_startgame1": "Call root.startgame1" in methods["disstartgame"],
        "startgame1_calls_showstartgame1": "Call root.showstartgame1" in methods["startgame1"],
    }
    if not all(startup_continuation.values()):
        raise ValueError(f"startup path changed: {startup_continuation}")

    for name in ("disstartgame", "startgame1"):
        calls = direct_calls(methods[name])
        if any(callee.lower() in {"0xb4ca48", "0xb55a30"} for _, callee in calls):
            raise ValueError(f"{name} now directly creates another person")

    evidence = {
        "status": "PASS_HASH_PINNED_NATIVE_STARTER_ROSTER_FOUNDER_ID_AND_DOJOB1",
        "subject": "The person registry and sect-master identity populated by the native clean new-game startup path.",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "app_version": "1.368",
            "build": 4,
            "architecture": "arm64",
            "unityframework_sha256": source_hashes["unityframework"],
            "metadata_sha256": source_hashes["metadata"],
        },
        "startup_routes": {
            "root.newgame": "calls root.startgame; root.startgame calls root.varinit before allocating the founder",
            "root.startgame9": "calls root.varinit and then root.startgame; root.startgame performs its own fresh registry reset before founder allocation",
            "post_start_click": "root.<startgame>b__7 calls root.disstartgame, which calls root.startgame1; this direct path has no additional person constructor or root.creatperson call",
            "verified_edges": startup_continuation,
        },
        "native_registry": {
            "field": "dns.persons",
            "static_field_offset": "0x30",
            "type": "Dictionary<Int32, person>",
            "fresh_reset": {
                "method": "root.varinit()",
                "clears_persons_at": "0x00B4F080",
                "clears_persons0_at": "0x00B4F098",
                "dictionary_clear_target": "0x00CC0D74",
            },
            "starter_insert": {
                "method": "root.startgame()",
                "dictionary_add_site": "0x00B57250",
                "dictionary_add_target": "0x00CC0444",
                "value": "the fresh person pointer in X22, configured as the sect master before startgame returns",
                "key": 0,
                "key_basis": "W31 is stored as the Int32 dictionary key immediately before Dictionary.Add",
            },
            "result": "one sect-master record is inserted into the newly cleared dns.persons registry; no sample/seed-disciple insert occurs in this immediate startup path",
        },
        "founder": {
            "native_id": 0,
            "name_source": "root.startgame first creates a temporary person name shell and copies its namel/namef fields into the configured founder; the final source value and default name are UI/runtime-dependent and not pinned here",
            "second_person_constructor_site": "0x00B5716C",
            "person_setters": {"linggen": 6, "age": 15, "fami": 0, "level_l": 1, "level_s": 0, "job": 1},
            "dojob1": {
                "field": "person.dojob1",
                "field_offset": "0x135",
                "value": True,
                "method": "root.startgame()",
                "store_site": "0x00B57FCC",
                "raw_arm64_words": raw_dojob1_words,
                "same_person_basis": "X22 still holds the configured founder reference: root.startgame passes the object loaded from [X22] to dns.persons.Add with key 0 at 0x00B57238–0x00B57250, and the later [X22] load is stored to person.dojob1 before startgame returns.",
                "direct_field_access_inventory": "dojob1_field_access_scan",
            },
            "person_constructor_sites_in_startgame": person_ctor_sites,
            "temporary_name_shell_constructor_site": "0x00B56F14",
            "temporary_name_shell_fields_copied": {"namel": "0x00B56F68", "namef": "0x00B56FA4"},
        },
        "dojob1_field_access_scan": {
            "field": "person.dojob1",
            "field_offset": "0x135",
            "scope": "Direct ARM64 memory operands in all Assembly-CSharp Cpp2IL ISIL files; helper-mediated or reflective writes are outside this scan.",
            "assembly_isil_inventory": assembly_isil_inventory,
            "direct_store_count": len(dojob1_stores),
            "direct_stores": dojob1_stores,
            "direct_read_count": len(dojob1_reads),
            "direct_reads": dojob1_reads,
        },
        "dojob1_display": {
            "method": "root.showface(UnityEngine.Transform t0, System.Int32 p0n)",
            "field": "person.dojob1",
            "field_offset": "0x135",
            "read_site": "0x00BBD9D0",
            "child_object_name": dojob1_child_name,
            "find_transform_call": {"site": "0x00BBD9E8", "target": "UnityEngine.Transform.Find(System.String n) at 0x016F8F94"},
            "get_gameobject_call": {"site": "0x00BBDA00", "target": "UnityEngine.Component.get_gameObject() at 0x016E8B34"},
            "set_active_call": {"site": "0x00BBDA24", "target": "UnityEngine.GameObject.SetActive(System.Boolean value) at 0x016ECC84"},
            "behavior": "root.showface compares dojob1 with 1 and sets the child named job1 active for true, inactive for false.",
            "raw_arm64_words": raw_showface_words,
            "scene_asset_evidence": "research/evidence/native-dojob1-badge-analysis.json",
            "visual_asset_status": "The level0 job1 child is mapped to a TextMeshProUGUI label 掌门 at anchored position [35.5,-25.0] and size [44.78,19.68]; runtime font appearance and pixel output remain unverified.",
        },
        "source_hashes": source_hashes,
        "limitations": [
            "This is a static trace of the app's clean-start registry path; no controlled new-game click sequence or resulting original save was observed.",
            "The app's scene callback selecting root.newgame versus root.startgame9 remains unmapped, though both verified candidate routes converge on root.startgame and its own varinit reset.",
            "The trace establishes the direct DNS person insertion and reviewed startup callbacks; it does not claim Unity RNG, final generated founder name, or unrelated helper-side effects outside the mapped call flow.",
            "root.startgame2 is the later xun processing path and is outside the initial registry count after root.startgame completes.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "founder_id": evidence["founder"]["native_id"], "founder_dojob1": evidence["founder"]["dojob1"]["value"], "direct_dojob1_stores": evidence["dojob1_field_access_scan"]["direct_store_count"], "portrait_child": evidence["dojob1_display"]["child_object_name"]["literal"], "portrait_child_asset_status": evidence["dojob1_display"]["visual_asset_status"], "initial_dns_persons_count": 1, "report": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
