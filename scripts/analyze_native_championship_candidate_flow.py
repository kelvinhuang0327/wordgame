#!/usr/bin/env python3
"""Pin the shipped static candidate and decision path after prize selection."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import UnityPy

from decode_native_calendar import decode_global_string
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    METADATA,
    macho_segments,
)


ROOT = Path(__file__).resolve().parents[1]
FRAMEWORK = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
SCENE = APP_DATA / "level0"
GLOBAL_ASSETS = APP_DATA / "globalgamemanagers.assets"
ROOT_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
CHAMPION_CLOSURE = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass152_0.txt"
MASTER_CHOICE_CLOSURE = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass229_0.txt"
SHOWASK_CLOSURE = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass389_0.txt"
PERSON_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_CS = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
EQUIP_CS = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
ROOT_CS = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PATH_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/IO/Path.txt"
DATETIME_FORMAT_INFO_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Globalization/DateTimeFormatInfo.txt"
RANDOM_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt"
RESOURCES = ROOT / "research/private/samples/resources.assets-40-af.json"
APPRENTICE_LIMIT_ANALYSIS = ROOT / "research/evidence/native-autorecruitment-analysis.json"
ITEMTOHOME_ANALYSIS = ROOT / "research/evidence/native-itemtohome-callers-analysis.json"
PRIZE_SELECTOR_ANALYSIS = ROOT / "research/evidence/native-championship-prize-selector-analysis.json"
DISCHAMPION_REA_SLICE = ROOT / ".research-cache/rea-focus/root-dischampion.bin"
DISCHAMPION_REA_SNAPSHOT = ROOT / ".research-cache/rea-focus/root-dischampion-rea-snapshot.json"
REPORT = ROOT / "research/evidence/native-championship-candidate-flow-analysis.json"

DISCHAMPION_REA_START = 0x00B83BD4
DISCHAMPION_REA_END = 0x00B8488C
DISCHAMPION_REA_EVIDENCE_ID = "ev_0968cb29d666dab36e7dc9d8a39fc6a3f2451d56a2a344ed67b415882ecefa01"
DISCHAMPION_REA_SLICE_SHA256 = "3c6afab2eaf148b3a9d5f905ee149b6ed0611c28276e52f9f5b5a597662cd1f5"
DISCHAMPION_REA_SNAPSHOT_SHA256 = "bea0605df8de2831e2827dde112299c6d48c97017b6960a97f4a16adcda9bfa5"

EXPECTED = {
    "unity_framework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "level0_scene": "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
    "global_assets": "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "champion_closure_isil": "bc64358e1c992458497ea95a598876190b8e6e2621cdb323e7282a5ab1d3a719",
    "master_choice_closure_isil": "c0670498de79721911393e6c04c43c1774fc56cbff162e3da282d3feeb15a378",
    "showask_closure_isil": "97e80d58361473083655be1412b138bc52241e1f68c617e136853ff98b1fdf53",
    "global_metadata": EXPECTED_METADATA_SHA256,
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "equip_cs": "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "path_isil": "d1e7d89185e7ce2ca6cc059fc93ac80e163111620586e8a0b02305fd668d8082",
    "datetime_format_info_isil": "e0bd618e9dd16b9f631d79b8074d2ec845cec198ed9d024ea17fad60096af684",
    "random_isil": "31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b",
    "localized_resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "apprentice_limit_analysis": "2060d02eb1f3a660cc522c62b95b99782010809aeb9c16a7c2147c8bda0e2d29",
    "itemtohome_analysis": "c0611d5ea52098468a5c15a669b4ddfe4b32576b264a5f8ad2cc05cef2741e0c",
    "rea_dischampion_slice": DISCHAMPION_REA_SLICE_SHA256,
    "rea_dischampion_snapshot": DISCHAMPION_REA_SNAPSHOT_SHA256,
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def il2cpp_section_file_offset(address: int) -> tuple[int, int, int]:
    """Map an ARM64 image-relative address through otool's Mach-O section table."""
    result = subprocess.run(
        ["xcrun", "otool", "-arch", "arm64", "-l", str(FRAMEWORK)],
        check=True, capture_output=True, text=True,
    )
    segment = next((block for block in re.split(r"Load command \d+\s*\n", result.stdout)
                    if "cmd LC_SEGMENT_64" in block and "segname __TEXT" in block), None)
    if segment is None:
        raise ValueError("ARM64 __TEXT segment not found in otool load commands")
    initprot_match = re.search(r"initprot\s+(0x[0-9a-fA-F]+)", segment)
    if initprot_match is None or int(initprot_match.group(1), 16) != 0x5:
        raise ValueError("ARM64 __TEXT is not the expected read/execute-only segment")
    for block in segment.split("Section\n")[1:]:
        name = re.search(r"sectname\s+(\S+)", block)
        segname = re.search(r"segname\s+(\S+)", block)
        addr = re.search(r"\baddr\s+(0x[0-9a-fA-F]+)", block)
        size = re.search(r"\bsize\s+(0x[0-9a-fA-F]+)", block)
        offset = re.search(r"\boffset\s+(\d+)", block)
        if not all((name, segname, addr, size, offset)):
            continue
        section_addr = int(addr.group(1), 16)
        section_size = int(size.group(1), 16)
        if (name.group(1) == "il2cpp" and segname.group(1) == "__TEXT"
                and section_addr <= address < section_addr + section_size):
            file_offset = int(offset.group(1)) + address - section_addr
            return file_offset, section_addr, section_size
    raise ValueError(f"address 0x{address:08X} is not mapped by __TEXT,__il2cpp")


def read_threshold_operand(address: int) -> dict[str, object]:
    file_offset, section_addr, section_size = il2cpp_section_file_offset(address)
    if address % 4 != 0 or address + 8 > section_addr + section_size:
        raise ValueError(f"threshold address 0x{address:08X} is outside the aligned ARM64 section range")
    raw = FRAMEWORK.read_bytes()[file_offset:file_offset + 8]
    if len(raw) != 8:
        raise ValueError(f"short read for threshold operand at 0x{address:08X}")
    return {
        "virtual_address": f"0x{address:08X}",
        "section": "__TEXT,__il2cpp",
        "section_start": f"0x{section_addr:X}",
        "section_end": f"0x{section_addr + section_size:X}",
        "file_offset": f"0x{file_offset:X}",
        "section_size": section_size,
        "raw_bytes": raw.hex(),
        "uint64_bits": f"0x{int.from_bytes(raw, 'little'):016X}",
        "little_endian_double": struct.unpack("<d", raw)[0],
    }


def method_body(lines: list[str], signature: str) -> list[str]:
    start = next((i for i, line in enumerate(lines) if line.startswith("Method: ") and signature in line), None)
    if start is None:
        raise ValueError(f"method not found: {signature}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return lines[start:end]


def isil(body: list[str]) -> list[str]:
    marker = next((i for i, line in enumerate(body) if line.strip() == "ISIL:"), None)
    if marker is None:
        raise ValueError("method has no ISIL section")
    return body[marker + 1:]


def disassembly(body: list[str]) -> list[str]:
    marker = next((i for i, line in enumerate(body) if line.strip() == "Disassembly:"), None)
    end = next((i for i, line in enumerate(body) if line.strip() == "ISIL:"), None)
    if marker is None or end is None or end <= marker:
        raise ValueError("method has no bounded disassembly section")
    return body[marker + 1:end]


def require_call(body: list[str], call: str, *, minimum: int = 1) -> None:
    count = sum(call in line for line in body)
    if count < minimum:
        raise ValueError(f"expected at least {minimum} `{call}` calls, found {count}")


def require_ordered(body: list[str], fragments: tuple[str, ...], label: str) -> None:
    cursor = 0
    for fragment in fragments:
        found = next((i for i in range(cursor, len(body)) if fragment in body[i]), None)
        if found is None:
            raise ValueError(f"{label}: ordered instruction anchor not found: {fragment}")
        cursor = found + 1


def stores_to_person_offset(body: list[str], offset: str) -> list[str]:
    """Return non-stack ARM64 stores to a field offset in one method body."""
    pattern = re.compile(
        rf"^\s*0x[0-9A-Fa-f]+\s+(?:STR(?:B|H)?|STUR(?:B|H)?|STP|STNP)\s+.*"
        rf"\[(?:X(?:[0-9]|[12][0-9]|30)) \+ {re.escape(offset)}\]"
    )
    return [line.strip() for line in body if pattern.search(line)]


def inspect_root_scene_bindings() -> dict[str, object]:
    """Decode the serialized public GameObject references on the shipped root component."""
    environment = UnityPy.load(str(SCENE), str(GLOBAL_ASSETS))
    scene = next((asset for asset in environment.files.values()
                  if getattr(asset, "name", "") == "level0"), None)
    global_assets = next((asset for asset in environment.files.values()
                          if getattr(asset, "name", "") == "globalgamemanagers.assets"), None)
    if scene is None or global_assets is None:
        raise ValueError("expected level0 and globalgamemanagers.assets in UnityPy inventory")

    script_classes: dict[int, str | None] = {}
    for obj in global_assets.objects.values():
        if obj.type.name != "MonoScript":
            continue
        try:
            script_classes[obj.path_id] = obj.read_typetree().get("m_ClassName")
        except Exception:
            continue

    scene_objects = {obj.path_id: obj for obj in scene.objects.values()}
    root_components = []
    for obj in scene.objects.values():
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        if len(raw) < 28:
            continue
        script_file_id = struct.unpack_from("<i", raw, 16)[0]
        script_path_id = struct.unpack_from("<q", raw, 20)[0]
        if script_file_id == 1 and script_classes.get(script_path_id) == "root":
            root_components.append((obj, raw))
    if len(root_components) != 1:
        raise ValueError(f"expected one root MonoBehaviour in level0, found {len(root_components)}")

    root_component, raw = root_components[0]
    root_game_object_id = struct.unpack_from("<q", raw, 4)[0]
    root_game_object = scene_objects.get(root_game_object_id)
    if root_game_object is None or root_game_object.type.name != "GameObject":
        raise ValueError("root MonoBehaviour does not reference a level0 GameObject")
    root_object_name = root_game_object.parse_as_object().m_Name
    if root_object_name != "root":
        raise ValueError(f"expected root GameObject named root, got {root_object_name!r}")

    # The raw MonoBehaviour header occupies bytes 0..31. Cpp2IL field offsets
    # and serialized reference order pin these six consecutive public fields.
    field_layout = (
        ("space0", 0x40), ("this1", 0x48), ("canvas4", 0x50),
        ("canvas3", 0x58), ("canvas2", 0x60), ("facecamera0", 0x68),
    )
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    references = {}
    for index, (field_name, managed_offset) in enumerate(field_layout):
        declaration = f"public GameObject {field_name}; //Field offset: 0x{managed_offset:X}"
        if declaration not in root_cs:
            raise ValueError(f"Cpp2IL root field declaration changed: {declaration}")
        offset = 32 + index * 12
        if len(raw) < offset + 12:
            raise ValueError(f"root MonoBehaviour payload is too short for {field_name}")
        file_id, path_id = struct.unpack_from("<iq", raw, offset)
        target = scene_objects.get(path_id) if file_id == 0 and path_id != 0 else None
        target_name = None
        target_type = None
        if target is not None:
            target_type = target.type.name
            if target_type == "GameObject":
                target_name = target.parse_as_object().m_Name
        references[field_name] = {
            "serialized_offset": offset,
            "file_id": file_id,
            "path_id": path_id,
            "target_type": target_type,
            "target_name": target_name,
            "is_null": path_id == 0,
        }
    this1 = references["this1"]
    expected_this1 = {
        "serialized_offset": 44,
        "file_id": 0,
        "path_id": 520,
        "target_type": "GameObject",
        "target_name": "allc",
        "is_null": False,
    }
    if this1 != expected_this1:
        raise ValueError(f"unexpected serialized root.this1 binding: {this1}")
    return {
        "scene_file": "level0",
        "scene_sha256": sha256(SCENE),
        "root_component_path_id": root_component.path_id,
        "root_game_object_path_id": root_game_object_id,
        "root_game_object_name": root_object_name,
        "root_component_count": len(root_components),
        "serialized_fields": references,
        "post_history_ui_cleanup": "root.this1 is the nonnull GameObject allc; native championship history writes occur before this UI cleanup branch",
        "scope": "shipped level0 scene serialization; root.this1 binds the post-settlement UI cleanup route",
    }


def inspect_rea_dischampion_apprentice_append() -> dict[str, object]:
    """Verify the narrow REA/Ghidra dossier against the shipped UnityFramework bytes."""
    expected_size = DISCHAMPION_REA_END - DISCHAMPION_REA_START
    source_offset, section_start, section_size = il2cpp_section_file_offset(DISCHAMPION_REA_START)
    if DISCHAMPION_REA_END > section_start + section_size:
        raise ValueError("REA dischampion slice exceeds the mapped __TEXT,__il2cpp section")
    raw_slice = FRAMEWORK.read_bytes()[source_offset:source_offset + expected_size]
    if len(raw_slice) != expected_size or raw_slice != DISCHAMPION_REA_SLICE.read_bytes():
        raise ValueError("REA dischampion slice no longer matches the hash-pinned UnityFramework bytes")
    slice_hash = sha256(DISCHAMPION_REA_SLICE)
    if slice_hash != DISCHAMPION_REA_SLICE_SHA256:
        raise ValueError(f"REA dischampion slice digest changed: {slice_hash}")
    snapshot_hash = sha256(DISCHAMPION_REA_SNAPSHOT)
    if snapshot_hash != DISCHAMPION_REA_SNAPSHOT_SHA256:
        raise ValueError(f"REA dischampion snapshot digest changed: {snapshot_hash}")

    snapshot = json.loads(DISCHAMPION_REA_SNAPSHOT.read_text(encoding="utf-8"))
    target = snapshot.get("target", {})
    if (target.get("architecture") != "arm64"
            or target.get("format") != "raw-binary"
            or target.get("entry_point") != "0xb83bd4"
            or target.get("sha256") != slice_hash):
        raise ValueError("REA snapshot target does not identify the pinned ARM64 dischampion slice")
    provider = snapshot.get("binding", {}).get("provider", {})
    if provider.get("id") != "ghidra" or provider.get("version") != "12.1.4":
        raise ValueError("REA snapshot is not the expected Ghidra 12.1.4 analysis")
    record = next((item for item in snapshot.get("evidence_bundle", {}).get("records", [])
                  if item.get("evidence_id") == DISCHAMPION_REA_EVIDENCE_ID), None)
    if record is None or record.get("operation") != "analyze_function":
        raise ValueError("REA function evidence record is missing")
    result = record.get("normalized_result", {})
    pseudocode = result.get("pseudocode", "")
    assembly = result.get("assembly", [])
    if not isinstance(pseudocode, str) or not assembly:
        raise ValueError("REA function dossier lacks pseudocode or instruction evidence")
    append_expression = re.compile(
        r"local_d0\s*=\s*iVar15,\s*"
        r"func_0x00b29f14\(\*\(long \*\)\(lVar7 \+ 0xb0\),"
        r"&local_d0,_DAT_01e43248\),\s*lVar2\s*!=\s*0"
    )
    if not append_expression.search(pseudocode):
        raise ValueError("REA pseudocode no longer shows candidate ID passed to List.Add on master +0xB0")
    ordered_assembly = (
        "0xb83ea8: ldr x0, [x22, #0xb0]",
        "0xb83ebc: str w23, [sp, #0x30]",
        "0xb83ec4: bl 0x00b29f14",
        "0xb83ed4: bl 0x00b485c4",
    )
    cursor = 0
    for fragment in ordered_assembly:
        found = next((i for i in range(cursor, len(assembly)) if fragment in assembly[i]), None)
        if found is None:
            raise ValueError(f"REA dischampion instruction order changed: {fragment}")
        cursor = found + 1
    append_to_itemtohome = pseudocode[
        pseudocode.find("func_0x00b29f14"):
        pseudocode.find("func_0x00b485c4")
    ]
    if "Contains" in append_to_itemtohome or "0x00d028ec" in append_to_itemtohome.lower():
        raise ValueError("REA dischampion append branch unexpectedly gained a duplicate-membership guard")

    return {
        "evidence_id": DISCHAMPION_REA_EVIDENCE_ID,
        "provider": "REA / Ghidra 12.1.4",
        "snapshot": str(DISCHAMPION_REA_SNAPSHOT.relative_to(ROOT)),
        "snapshot_sha256": snapshot_hash,
        "slice": str(DISCHAMPION_REA_SLICE.relative_to(ROOT)),
        "slice_sha256": slice_hash,
        "source_artifact_sha256": EXPECTED["unity_framework"],
        "source_file_offset": f"0x{source_offset:X}",
        "source_virtual_range": f"0x{DISCHAMPION_REA_START:08X}..0x{DISCHAMPION_REA_END:08X}",
        "field": "person.apprentices",
        "field_offset": "+0xB0",
        "field_type": "List<Int32>",
        "append_call": "List<Int32>.Add (native target 0x00B29F14)",
        "candidate_id_expression": "iVar15 is copied to local_d0 and passed by reference as the List.Add value",
        "ordering": [
            "resolve selected master list at +0xB0",
            "pass candidate ID to List.Add at 0x00B83EC4",
            "call person.itemtohome at 0x00B83ED4",
        ],
        "route_condition": "selected-master route with nonnull resolved master and nonnull apprentices list",
        "no_master_route": "branches around this append",
        "deduplication_guard_in_route": False,
        "limitations": [
            "The full 34 MB UnityFramework function analysis exceeded the REA client deadline; this dossier analyzes a byte-exact 3,256-byte ARM64 slice.",
            "Ghidra's callee inventory reports 115 unresolved call targets in this recovered function; the dossier supports the local field and append sequence, not a complete call graph.",
            "List<Int32> field type is cross-checked against hash-pinned Cpp2IL person.cs, and native target 0x00B29F14 is cross-checked against person.setmaster's Contains-then-Add sequence.",
        ],
    }


def main() -> None:
    sources = {
        "unity_framework": FRAMEWORK,
        "level0_scene": SCENE,
        "global_assets": GLOBAL_ASSETS,
        "root_isil": ROOT_ISIL,
        "champion_closure_isil": CHAMPION_CLOSURE,
        "master_choice_closure_isil": MASTER_CHOICE_CLOSURE,
        "showask_closure_isil": SHOWASK_CLOSURE,
        "global_metadata": METADATA,
        "person_isil": PERSON_ISIL,
        "person_cs": PERSON_CS,
        "equip_cs": EQUIP_CS,
        "root_cs": ROOT_CS,
        "path_isil": PATH_ISIL,
        "datetime_format_info_isil": DATETIME_FORMAT_INFO_ISIL,
        "random_isil": RANDOM_ISIL,
        "localized_resources": RESOURCES,
        "apprentice_limit_analysis": APPRENTICE_LIMIT_ANALYSIS,
        "itemtohome_analysis": ITEMTOHOME_ANALYSIS,
        "rea_dischampion_slice": DISCHAMPION_REA_SLICE,
        "rea_dischampion_snapshot": DISCHAMPION_REA_SNAPSHOT,
    }
    hashes = {name: sha256(path) for name, path in sources.items()}
    mismatches = {name: {"expected": EXPECTED[name], "observed": digest}
                  for name, digest in hashes.items() if digest != EXPECTED[name]}
    if mismatches:
        raise ValueError(f"source digest mismatch: {mismatches}")
    root_scene_bindings = inspect_root_scene_bindings()
    rea_dischampion_append = inspect_rea_dischampion_apprentice_append()

    root_lines = ROOT_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    closure_lines = CHAMPION_CLOSURE.read_text(encoding="utf-8", errors="replace").splitlines()
    master_choice_lines = MASTER_CHOICE_CLOSURE.read_text(encoding="utf-8", errors="replace").splitlines()
    showask_closure_lines = SHOWASK_CLOSURE.read_text(encoding="utf-8", errors="replace").splitlines()
    person_lines = PERSON_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    person_cs = PERSON_CS.read_text(encoding="utf-8", errors="replace")
    if "public List<Int32> apprentices; //Field offset: 0xB0" not in person_cs:
        raise ValueError("Cpp2IL person.apprentices List<Int32> field mapping at +0xB0 not found")
    itemtohome_report = json.loads(ITEMTOHOME_ANALYSIS.read_text(encoding="utf-8"))
    prize_selector_report = json.loads(PRIZE_SELECTOR_ANALYSIS.read_text(encoding="utf-8"))
    prize_picker = prize_selector_report.get("native_prize_picker", {})
    prize_eligibility = prize_picker.get("prize_eligibility", {})
    prize_categories = prize_picker.get("category_source", {}).get("categories_read")
    if (prize_selector_report.get("status") != "PASS_HASH_PINNED_NATIVE_CHAMPIONSHIP_PRIZE_PICKER_AND_ELIGIBILITY"
            or prize_categories != ["0", "1", "2", "3", "4"]
            or prize_eligibility.get("native_rule") != (
                "Across the five dns.equips category dictionaries, prize entries require "
                "equip._owner == -1 and equip.mar == false."
            )):
        raise ValueError("hash-pinned championship prize-selector evidence is missing or incomplete")
    random_lines = RANDOM_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    equip_cs = EQUIP_CS.read_text(encoding="utf-8", errors="replace")
    root_cs = ROOT_CS.read_text(encoding="utf-8", errors="replace")
    path_lines = PATH_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    datetime_format_info_lines = DATETIME_FORMAT_INFO_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    threshold_fami3 = read_threshold_operand(0x00EBA9C8)
    threshold_fami2 = read_threshold_operand(0x00ECCC20)
    showchampion1_body = method_body(root_lines, "showchampion1()")
    showchampion1 = isil(showchampion1_body)
    showchampion1_asm = disassembly(showchampion1_body)
    creatperson_body = method_body(root_lines, "creatperson(System.Int32 type, System.Int32 level)")
    creatperson = isil(creatperson_body)
    creatperson_asm = disassembly(creatperson_body)
    dischampion_body = method_body(root_lines, "dischampion()")
    dischampion = isil(dischampion_body)
    dischampion_asm = disassembly(dischampion_body)
    person_ctor_asm = disassembly(method_body(person_lines, ".ctor()"))
    root_set_onloop_asm = disassembly(method_body(root_lines, "set_onloop(System.Boolean value)"))
    person_itemtohome = isil(method_body(person_lines, "itemtohome()"))
    person_addhistory = isil(method_body(person_lines, "addhistory(System.Int32[] list)"))
    choose_master = isil(method_body(root_lines, "showchoosemaster(person p0)"))
    choose_master_asm = disassembly(method_body(root_lines, "showchoosemaster(person p0)"))
    show10job = isil(method_body(root_lines, "show10job(System.Int32 type0)"))
    dischoose_master = isil(method_body(root_lines, "dischoosemaster(System.Int32 num)"))
    choose_master_row_callback = isil(method_body(master_choice_lines, "<show10job>b__2()"))
    person_setmaster = isil(method_body(person_lines, "setmaster(System.Int32 p0n)"))
    person_get_age_asm = disassembly(method_body(person_lines, "get_age()"))
    person_get_level_l_asm = disassembly(method_body(person_lines, "get_level_l()"))
    person_setmaster_asm = disassembly(method_body(person_lines, "setmaster(System.Int32 p0n)"))
    random_int_range = method_body(random_lines, "Range(System.Int32 minInclusive, System.Int32 maxExclusive)")
    dismiss_master_callback = isil(method_body(root_lines, "<showchoosemaster>b__154_0()"))
    choose_callback = isil(method_body(closure_lines, "<showchampion1>b__0()"))
    decision_callback = isil(method_body(closure_lines, "<showchampion1>b__1()"))
    decision_callback_asm = disassembly(method_body(closure_lines, "<showchampion1>b__1()"))
    showask_yes_callback = isil(method_body(showask_closure_lines, "<showask>b__0()"))
    showask_no_callback = isil(method_body(showask_closure_lines, "<showask>b__1()"))

    binary = FRAMEWORK.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    decision_literals = {
        "no_master_prompt_key": decode_global_string(
            binary, metadata, segments, "asknomaster",
            (0x00BE9508, 0x00BE950C, 8, 0x1E68DA8, "asknomaster"),
        ),
        "affirmative_handler": decode_global_string(
            binary, metadata, segments, "dischampion",
            (0x00BE9530, 0x00BE9534, 8, 0x1E6A758, "dischampion"),
        ),
        "negative_handler": decode_global_string(
            binary, metadata, segments, "empty negative handler",
            (0x00BE953C, 0x00BE9540, 8, 0x1E582B0, ""),
        ),
    }

    require_call(showchampion1, "Call Random.get_value", minimum=3)
    require_call(showchampion1, "Call root.creatperson")
    require_call(showchampion1, "Call Random.Range", minimum=2)
    require_call(showchampion1, "Call person.set_age")
    require_call(showchampion1, "Call person.set_fami", minimum=3)
    require_call(showchampion1, "Call person.addtag")
    require_call(showchampion1, "Call root.createquip", minimum=2)
    require_call(showchampion1, "Call equip.set_owner", minimum=2)
    require_call(showchampion1, "Call person.setequip", minimum=2)
    require_call(showchampion1, "Call person.set_level_l")
    require_call(showchampion1, "Call person.set_level_s")
    require_call(showchampion1, "Call mydicint.set_Item", minimum=2)
    require_call(creatperson, "Call person..ctor")

    for field, offset in (("_live", "0x60"), ("_job", "0x90"), ("onevent", "0x13C")):
        if f"//Field offset: {offset}" not in person_cs or not re.search(
            rf"public (?:bool|int) {re.escape(field)}; //Field offset: {re.escape(offset)}", person_cs
        ):
            raise ValueError(f"Cpp2IL person.{field} field mapping at +{offset} not found")
    require_ordered(person_ctor_asm, (
        "0x00B4CB2C MOVZ W26, 0x1",
        "0x00B4CBD4 STRB W26, [X19 + 0x60]",
    ), "person constructor explicitly initializes _live=true")
    candidate_state_methods = {
        "person..ctor": person_ctor_asm,
        "root.creatperson": creatperson_asm,
        "root.showchampion1": showchampion1_asm,
        "root.dischampion": dischampion_asm,
    }
    candidate_field_rewrites = {}
    live_stores = {
        method: stores_to_person_offset(body, "0x60")
        for method, body in candidate_state_methods.items()
    }
    if live_stores["person..ctor"] != [
        "0x00B4CBD4 STRB W26, [X19 + 0x60]"
    ] or any(live_stores[method] for method in ("root.creatperson", "root.showchampion1", "root.dischampion")):
        raise ValueError(f"unexpected candidate _live writes: {live_stores}")
    for field, offset in (("_job", "0x90"), ("onevent", "0x13C")):
        direct_stores = {
            method: stores_to_person_offset(body, offset)
            for method, body in candidate_state_methods.items()
        }
        if any(direct_stores.values()):
            raise ValueError(f"unexpected candidate {field} direct field stores: {direct_stores}")
        candidate_field_rewrites[field] = {
            "offset": f"+{offset}",
            "constructor_default": 0,
            "prototype_value": 0,
            "direct_stores_in_constructor_creator_showchampion1_or_dischampion": direct_stores,
        }
    for method, body in (("root.creatperson", creatperson), ("root.showchampion1", showchampion1), ("root.dischampion", dischampion)):
        if any(call in line for call in ("Call person.set_live", "Call person.set_job") for line in body):
            raise ValueError(f"unexpected _live/_job setter call in {method}")
    candidate_lifecycle_baseline = {
        "constructor": "creatperson calls person..ctor before root.showchampion1 applies candidate age, family, tags, equipment, and levels",
        "live": {
            "field": "person._live",
            "offset": "+0x60",
            "value": True,
            "basis": "person..ctor writes 1 with MOVZ W26, 0x1 then STRB W26 at 0x00B4CBD4; creatperson, showchampion1, and dischampion contain no further direct store or person.set_live call",
        },
        "job": {
            "field": "person._job",
            **candidate_field_rewrites["_job"],
            "basis": "fresh IL2CPP object zero-initialization; constructor, creator, showchampion1, and dischampion have no direct field store or person.set_job call",
        },
        "onevent": {
            "field": "person.onevent",
            **candidate_field_rewrites["onevent"],
            "basis": "fresh IL2CPP object zero-initialization; constructor, creator, showchampion1, and dischampion have no direct field store",
        },
        "prototype_projection": {"alive": True, "nativeJob": 0, "onevent": False},
        "scope": "mapped candidate lifecycle fields only; remaining generated person fields and native RNG parity stay partial",
        "callback_closure": {
            "dischampion_callsite": "0x00B84844 calls root.set_onloop(true) after the branch-specific settlement and shipped-scene UI cleanup",
            "root_field": "root._onloop at +0x288 is written from the true argument by root.set_onloop",
            "prototype_projection": "the completed callback is marked resolved-partial and no longer blocks season progression; unresolved settlement effects remain visible",
        },
    }

    age_context = next((showchampion1[i - 3:i + 4] for i, line in enumerate(showchampion1)
                        if "Call Random.Range" in line and i >= 3
                        and any("Move W0, 15" in earlier for earlier in showchampion1[i - 3:i])
                        and any("Move W1, 40" in earlier for earlier in showchampion1[i - 3:i])), None)
    if age_context is None or not any("Call person.set_age" in line for line in showchampion1):
        raise ValueError("candidate age range 15..40 (exclusive upper bound) not found")
    if not any("Move W9, 7" in "\n".join(showchampion1[max(0, i - 6):i])
               and "Subtract W2, W9, W8" in "\n".join(showchampion1[max(0, i - 6):i])
               for i, line in enumerate(showchampion1) if "Call root.creatperson" in line):
        raise ValueError("candidate root.creatperson second-argument subtraction not found")
    if not any("Move W8, 3" in "\n".join(showchampion1[i:i + 10])
               and "Move W9, 4" in "\n".join(showchampion1[i:i + 10])
               for i, line in enumerate(showchampion1) if "Call Random.get_value" in line):
        raise ValueError("candidate type selection constants 3/4 not found")
    require_ordered(showchampion1_asm, (
        "BL 0x16E6848",
        "FMOV S1, 0.5",
        "FCMP S0, S1",
        "MOVZ W8, 0x3",
        "MOVZ W9, 0x4",
        "CSEL W20, W9, W8, MI",
        "MOVZ W0, 0xF",
        "MOVZ W1, 0x28",
        "BL 0x16E6780",
    ), "candidate type and age generation")
    if not random_int_range:
        raise ValueError("UnityEngine.Random.Range(int minInclusive, int maxExclusive) overload not found")
    if "public int level; //Field offset: 0x50" not in equip_cs:
        raise ValueError("Cpp2IL equip.level field mapping at +0x50 not found")
    if "public GameObject this1; //Field offset: 0x48" not in root_cs:
        raise ValueError("Cpp2IL root.this1 GameObject field mapping at +0x48 not found")
    if threshold_fami3["uint64_bits"] != "0xAA0003E197EE67D7":
        raise ValueError(f"unexpected first family threshold bytes: {threshold_fami3}")
    if threshold_fami2["uint64_bits"] != "0x528000E3AA1403E1":
        raise ValueError(f"unexpected second family threshold bytes: {threshold_fami2}")
    if not any("0x00EBA9C8 BL 0xA54924" in line for line in path_lines):
        raise ValueError("first LDR target no longer overlaps the Cpp2IL System.IO.Path instruction map")
    if not any("0x00ECCC20 MOV X1, X20" in line for line in datetime_format_info_lines):
        raise ValueError("second LDR target no longer overlaps the Cpp2IL DateTimeFormatInfo instruction map")
    require_ordered(showchampion1_asm, (
        "BL 0x16E6848",
        "FCVT S8, S0",
        "LDR D9, [X8 + 0x9C8]",
        "FCMP D8, D9",
        "B.HI 0xB82668",
        "BL 0x16E6848",
        "FCMP D0, D9",
        "B.PL 0xB82618",
    ), "family and tag threshold branches")
    require_ordered(showchampion1_asm, (
        "ADRP X8, 0xECC000",
        "LDR D0, [X8 + 0xC20]",
        "FCMP D8, D0",
        "B.LS 0xB82690",
        "MOVZ W1, 0x1",
        "BL 0xB3F424",
        "B 0xB826E0",
        "MOVZ W1, 0x2",
        "BL 0xB3F424",
    ), "second family threshold and branch polarity")
    require_ordered(showchampion1_asm, (
        "LDR W8, [X22 + 0x50]",
        "MOVZ W9, 0x7",
        "SUB W2, W9, W8",
        "MOV X0, X28",
        "MOV X1, X20",
        "BL 0xB55A30",
    ), "candidate level from selected prize equip.level")
    require_ordered(showchampion1_asm, (
        "LDR W8, [X22 + 0x50]",
        "ADD W8, W8, 0x2",
        "CMP W8, 0x6",
        "MOVZ W9, 0x6",
        "CSEL W1, W8, W9, LT",
        "MOV X0, X28",
        "MOVN W2, 0x0",
        "MOVN W3, 0x0",
        "BL 0xB76BF0",
    ), "first conditional prize-level equipment")
    require_ordered(showchampion1_asm, (
        "LDR W1, [X22 + 0x50]",
        "MOV X0, X28",
        "MOVN W2, 0x0",
        "MOVN W3, 0x0",
        "BL 0xB76BF0",
    ), "second conditional prize-level equipment")
    require_ordered(showchampion1_asm, (
        "MOVZ W8, 0xAE14",
        "MOVK W8, 0x40FF0000",
        "FMOV S1, W8",
        "FMOV S0, W31",
        "BL 0x16E6724",
        "FCVTZS W8, S0",
        "MOV X0, X20",
        "BL 0xB40210",
    ), "candidate secondary level float range and truncation")
    require_ordered(creatperson_asm, (
        "0x00B55F1C BL 0x16E6848",
        "0x00B55FFC BL 0x16E6724",
        "0x00B56114 BL 0x16E6848",
    ), "special-scalar linggen, lgs composition, then tag draws")
    require_ordered(creatperson_asm, (
        "0x00B55F1C BL 0x16E6848",
        "0x00B5608C BL 0x16E6724",
        "0x00B56114 BL 0x16E6848",
    ), "ordinary-scalar linggen, lgs composition, then tag draws")

    require_call(choose_callback, "Call root.showchoosemaster")
    require_call(decision_callback, "Call root.dischampion")
    require_call(decision_callback, "Call root.showask")
    require_ordered(decision_callback_asm, (
        "LDR W8, [X8 + 0x98]",
        "ADDS W31, W8, 0x1",
        "B.EQ 0xBE94E0",
        "B 0xB83BD4",
    ), "championship master-selected versus no-master decision")
    require_call(showask_yes_callback, "Call Component.SendMessage")
    require_ordered(showask_no_callback, (
        "Call String.op_Inequality",
        "Compare W0, 0",
        "JumpIfEqual",
    ), "empty no-handler comparison")
    require_call(showask_no_callback, "Call Component.SendMessage")
    if (decision_literals["no_master_prompt_key"]["literal"] != "asknomaster"
            or decision_literals["affirmative_handler"]["literal"] != "dischampion"
            or decision_literals["negative_handler"]["literal"] != ""):
        raise ValueError("no-master dialog prompt or callback literals changed")
    require_call(choose_master, "Call root.checklive")
    require_call(choose_master, "Call person.apprenticescount")
    require_call(choose_master, "Call root.setjobbts")
    require_call(dismiss_master_callback, "Call root.dischoosemaster")
    require_call(choose_master_row_callback, "Call root.dischoosemaster")
    require_call(show10job, "Call root.checklivewithonevent")
    if not any(
        any("Move W8, [X22+40]" in line for line in show10job[i:i + 4])
        and any("Move [X24+16], W8" in line for line in show10job[i:i + 5])
        for i in range(len(show10job))
    ):
        raise ValueError("master-choice row person ID capture not found in root.show10job")
    require_call(choose_master_row_callback, "Move W1, [X19+16]")
    if not any("Move [X8+152], W20" in line for line in dischoose_master):
        raise ValueError("dischoosemaster selection write to candidate offset +0x98 not found")
    if not any("Move [X19+152], W20" in line for line in person_setmaster):
        raise ValueError("person.setmaster backing write at offset +0x98 not found")
    require_ordered(choose_master_asm, (
        "BL 0xB409B0",
        "LDR X8, [X8 + 0x278]",
        "LDRSW X9, [X22 + 0xD8]",
        "ADD X8, X8, X9, 0x2, LSL",
        "LDR W8, [X8 + 0x20]",
        "CMP W23, W8",
        "B.GE 0xB84CB8",
        "LDR W8, [X21 + 0x6C]",
        "CMP W8, 0xE",
        "B.GT 0xB84AC8",
    ), "showchoosemaster eligibility")
    require_ordered(person_get_age_asm, ("LDR W0, [X0 + 0x6C]",), "person.get_age field mapping")
    require_ordered(person_get_level_l_asm, ("LDR W0, [X0 + 0xD8]",), "person.get_level_l field mapping")
    require_ordered(person_setmaster_asm, ("STR W20, [X19 + 0x98]",), "person.setmaster field mapping")
    require_ordered(person_setmaster_asm, (
        "0x00B4BF98 LDR X0, [X20 + 0xB0]",
        "0x00B4BFB8 BL 0xD028EC",
        "0x00B4BFC0 LDR X0, [X20 + 0xB0]",
        "0x00B4BFE0 BL 0xB29F14",
    ), "person.setmaster Contains-then-List.Add mapping for List<Int32>")
    require_call(dischampion, "Call person.itemtohome")
    require_call(dischampion, "Call root.addhistorya", minimum=2)
    require_call(dischampion, "Call person.addhistory", minimum=2)
    require_call(dischampion, "Call person.setequip", minimum=2)
    require_call(dischampion, "Call equip.set_owner", minimum=2)
    require_call(dischampion, "Call root.set_onloop")
    require_ordered(dischampion_asm, (
        "0x00B83DE8 LDR W27, [X8 + 0x98]",
        "0x00B83DF4 ADDS W31, W27, 0x1",
        "0x00B83DF8 B.EQ 0xB846FC",
        "0x00B83ED4 BL 0xB485C4",
    ), "master decision before itemtohome branch")
    require_ordered(dischampion_asm, (
        "0x00B83EA8 LDR X0, [X22 + 0xB0]",
        "0x00B83EBC STR W23, [X31 + 0x30]",
        "0x00B83EC4 BL 0xB29F14",
        "0x00B83ED4 BL 0xB485C4",
    ), "selected-master candidate append before itemtohome")
    require_ordered(dischampion_asm, (
        "0x00B8403C BL 0xB3F4B0",
        "0x00B840E0 BL 0xB342DC",
    ), "selected prize person.setequip then equip.set_owner")
    require_ordered(dischampion, (
        "Move W9, 14",
        "Move [X1+32], W9",
        "Move [X1+36], W23",
        "Move [X1+40], W27",
        "Call root.addhistorya",
        "Move W8, 14",
        "Move [X23+36], W8",
        "Move [X23+40], W0",
        "Move [X23+44], W0",
        "Move [X23+48], W27",
        "Move [X23+52], W8",
        "Call person.addhistory",
        "Move W9, 15",
        "Move [X1+36], W9",
        "Move [X1+40], W10",
        "Call person.addhistory",
    ), "selected-master sect, candidate and master histories")
    require_ordered(dischampion_asm, (
        "0x00B84688 MOVZ W9, 0x10",
        "0x00B8468C STR W9, [X1 + 0x20]",
        "0x00B84698 STR W27, [X1 + 0x24]",
        "0x00B846A4 STR W10, [X1 + 0x28]",
        "0x00B846AC BL 0xB72B70",
        "0x00B846B8 BL 0xB41070",
        "0x00B846F0 LDR X0, [X26 + 0x48]",
        "0x00B846F4 CBNZ X0, 0xB84800",
    ), "selected-master event 16 [16,masterId,candidateId], cday, then UI cleanup check")
    require_ordered(dischampion_asm, (
        "0x00B846FC CBNZ W8, 0xB84708",
        "0x00B84768 MOVZ W8, 0xF",
        "0x00B8476C STR W8, [X1 + 0x20]",
        "0x00B84774 BL 0xB72B70",
        "0x00B847EC MOVN W1, 0x1",
        "0x00B847F4 BL 0xB342DC",
        "0x00B847F8 LDR X0, [X26 + 0x48]",
        "0x00B847FC CBZ X0, 0xB84868",
    ), "no-master event 15 [15], prize-owner write, then UI cleanup check")
    require_ordered(dischampion_asm, (
        "0x00B84800 MOVZ X1, 0x0",
        "0x00B84804 BL 0x16ECB80",
        "0x00B84838 BL 0x16ECC84",
        "0x00B8483C MOV X0, X26",
        "0x00B84840 MOVZ W1, 0x1",
        "0x00B84844 BL 0xB4D9DC",
    ), "dischampion closes the shipped UI and restores root.onloop=true")
    require_ordered(root_set_onloop_asm, (
        "0x00B4DA54 STRB W20, [X19 + 0x288]",
    ), "root.set_onloop field mapping")
    if "private bool _onloop; //Field offset: 0x288" not in root_cs:
        raise ValueError("Cpp2IL root._onloop field mapping at +0x288 not found")
    require_ordered(person_addhistory, (
        "Call mydicint.get_Item",
        "Move [X19+32], W0",
        "Call Array.CopyTo",
    ), "person.addhistory year prefix")
    require_ordered(dischampion_asm, (
        "0x00B847EC MOVN W1, 0x1",
        "0x00B847F4 BL 0xB342DC",
    ), "no-master prize equip.set_owner(-2)")
    require_call(person_itemtohome, "Call equip.set_owner")
    require_call(person_itemtohome, "Call person.addequipeff")
    require_call(person_itemtohome, "Call person.addbookeff")
    require_call(person_itemtohome, "Call person.addlegacyeff")
    if itemtohome_report["method"]["name"] != "person.itemtohome()":
        raise ValueError("hash-pinned itemtohome analysis does not describe person.itemtohome")
    require_call(dischoose_master, "Call MonoBehaviour.StartCoroutine")

    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    resource_keys = (
        "champion0", "champion1", "champion2", "eventt140", "eventt141", "eventt142",
        "ieventt140", "ieventt141", "ieventt142", "ieventt143",
        "eventt150", "ieventt150", "ieventt151", "eventt160", "eventt161",
        "help_champion", "asknomaster", "choosemasterbt0",
    )
    localized = {key: resources[key] for key in resource_keys}
    if localized["champion1"] != "舉辦" or localized["champion2"] != "宗門大比中":
        raise ValueError("championship action/status localization changed")
    if any(not localized[key] for key in resource_keys):
        raise ValueError("a championship localization key is empty")

    apprentice_report = json.loads(APPRENTICE_LIMIT_ANALYSIS.read_text(encoding="utf-8"))
    apprentice_limit_table = apprentice_report["route"]["live_apprentice_limit"]["native_limit_table"]
    expected_apprentice_limits = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]
    if (apprentice_limit_table.get("field") != "dns.apprentice"
            or apprentice_limit_table.get("native_field_offset") != "0x278"
            or apprentice_limit_table.get("values_by_level_l") != expected_apprentice_limits):
        raise ValueError("hash-pinned dns.apprentice limit table does not match the expected native values")

    report = {
        "status": "PASS_HASH_PINNED_CHAMPIONSHIP_CANDIDATE_DECISION_AND_MASTER_APPEND_STATIC_FLOW",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "architecture": "ARM64"},
        "sources": {
            name: {"path": str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path), "sha256": hashes[name]}
            for name, path in sources.items()
        },
        "evidence_dependencies": {
            "prize_selector": {
                "path": str(PRIZE_SELECTOR_ANALYSIS.relative_to(ROOT)),
                "sha256": sha256(PRIZE_SELECTOR_ANALYSIS),
                "status": prize_selector_report["status"],
                "native_rule": prize_eligibility["native_rule"],
            },
            "rea_dischampion_apprentice_append": {
                "snapshot": rea_dischampion_append["snapshot"],
                "snapshot_sha256": rea_dischampion_append["snapshot_sha256"],
                "slice": rea_dischampion_append["slice"],
                "slice_sha256": rea_dischampion_append["slice_sha256"],
                "evidence_id": rea_dischampion_append["evidence_id"],
                "provider": rea_dischampion_append["provider"],
                "field": rea_dischampion_append["field"],
                "field_offset": rea_dischampion_append["field_offset"],
                "field_type": rea_dischampion_append["field_type"],
                "append_call": rea_dischampion_append["append_call"],
                "ordering": rea_dischampion_append["ordering"],
                "route_condition": rea_dischampion_append["route_condition"],
                "no_master_route": rea_dischampion_append["no_master_route"],
                "deduplication_guard_in_route": rea_dischampion_append["deduplication_guard_in_route"],
                "limitations": rea_dischampion_append["limitations"],
            },
        },
        "native_flow": {
            "scene_bindings": root_scene_bindings,
            "candidate_generation": {
                "method": "root.showchampion1",
                "entry_address": "0x00B82100",
                "per_invocation": "one root.creatperson call is present in the method body",
                "person_lifecycle_baseline": candidate_lifecycle_baseline,
                "type_argument": "Random.value < 0.5 selects 4; values >= 0.5 select 3, from FCMP/CSEL condition codes",
                "second_creatperson_argument": "root.creatperson(type, level) receives level=7-selectedPrize.level; the selected record's +0x50 field is equip.level in the hash-pinned Cpp2IL type output",
                "age": "Random.Range(int minInclusive=15, maxExclusive=40) is passed to person.set_age, so the generated integer age is 15 through 39",
                "family_and_tag": "The raw LDR D9 operand at 0x00EBA9C8 decodes from the shipped read/execute __TEXT,__il2cpp bytes as -2.182141200360371e-106; Unity Random.value is within [0,1], so B.HI skips set_fami(3), the conditional second Random.value/addtag(5), and the first equipment path. The separate raw LDR D0 operand at 0x00ECCC20 decodes as 2.546847816024859e+89; B.LS always selects set_fami(2) for D8 in [0,1]. The exact operand bytes and double interpretations are hash-pinned, although both locations also map to instructions in the Cpp2IL managed-method dump",
                "equipment": "root.createquip has signature (lv, maker, type0). With the resolved threshold branches, the first call at lv=min(selectedPrize.level+2,6), maker=-1, type0=-1 is skipped; the second call at lv=selectedPrize.level, maker=-1, type0=-1 is reached on the ordinary non-null path. Its returned item is assigned owner=-1 and attached with person.setequip(type,id). Null-return behavior, generated properties, and selected-prize transfer timing remain unresolved",
                "levels": "person.set_level_l(0) is observed. Random.Range(float minInclusive=0.0, maxInclusive=7.99) feeds FCVTZS truncation before person.set_level_s, giving ordinary finite outputs 0 through 7",
                "mapped_creatperson_random_order": "After dns.randomface and root.creatname, root.creatperson draws the weighted scalar linggen at 0x00B55F1C, then one conditional lgs-composition range (special scalar at 0x00B55FFC or ordinary scalar at 0x00B5608C), then begins the random-tag loop at 0x00B56114. The prototype now invokes its corresponding helpers in scalar-linggen, lgs-flags, tag order. Unity global RNG state and distribution parity remain unresolved.",
                "storage": "the created person and generated UI records are written with mydicint.set_Item; exact dictionary key semantics remain partly unresolved",
            },
            "candidate_actions": {
                "choose_callback": "root.<showchampion1>b__0 calls root.showchoosemaster with a captured person",
                "decision_callback": "root.<showchampion1>b__1 checks a captured person field at +0x98; one branch calls root.dischampion, another calls root.showask",
                "master_decision": {
                    "master_id_set": "root.<showchampion1>b__1 invokes root.dischampion directly when the candidate's +0x98 master ID is not -1",
                    "master_id_unset": "when the candidate's +0x98 master ID is -1, it opens root.showask with localized key asknomaster",
                    "prompt": localized["asknomaster"],
                    "affirmative_handler": decision_literals["affirmative_handler"]["literal"],
                    "negative_handler": decision_literals["negative_handler"]["literal"],
                    "negative_behavior": "root.showask's no callback compares nofunc with the empty string and sends no message when nofunc is empty",
                    "static_references": decision_literals,
                },
                "showchoosemaster": "calls root.checklive, person.apprenticescount, and root.setjobbts while constructing the master-choice UI",
                "master_choice_row": "root.show10job captures the listed person's ID at +0x40 into the row callback; <show10job>b__2 passes that captured ID to root.dischoosemaster",
                "dischoosemaster": "resolves the pending event person from the root dictionary, writes the selected row ID into that person's +0x98 field, then starts a UI cleanup coroutine",
                "master_field": "person.setmaster writes the same +0x98 offset; this maps the selection write to the person's master ID. The direct chooser write does not call person.setmaster, so setter side effects are not assumed",
                "master_eligibility": "showchoosemaster checks each master candidate with root.checklive, counts live apprentices through person.apprenticescount, and includes the row only when that count is strictly below dns.apprentice[master._level_l]; the pending candidate age must be strictly greater than 14",
                "master_apprentice_limits": apprentice_limit_table["values_by_level_l"],
                "master_apprentice_append": rea_dischampion_append,
                "dischampion": "The selected-master branch calls person.itemtohome, writes sect event 14 [14,candidateId,masterId], candidate event 14 [year,14,prizeType,prizeId,masterId,candidateAge], and master event 15 [year,15,candidateId], then person.setequip/equip.set_owner and sect event 16 [16,masterId,candidateId]; it calls person.cday before the root.this1 UI cleanup check. The no-master branch writes sect event 15 [15] before assigning the selected prize owner to -2, then checks root.this1 for the UI cleanup path. root.this1 does not gate either history write.",
                "dischampion_routes": {
                    "master_selected": "When candidate +0x98 is not -1, the selected master is resolved and candidate ID is appended directly to master.apprentices (+0xB0, List<Int32>) by List.Add at 0x00B83EC4, before person.itemtohome at 0x00B83ED4. This path has no Contains/dedup guard. The pinned itemtohome method assigns each known equipped item's owner to the person ID and refreshes equipment, book, and legacy effects. The route appends sect event 14 [14,candidateId,masterId], candidate personal event 14 [year,14,prizeType,prizeId,masterId,candidateAge], and master personal event 15 [year,15,candidateId]. person.addhistory prepends root.ints['year'] at the writer boundary. It then calls person.setequip(type,id), equip.set_owner(candidateId), appends sect event 16 [16,masterId,candidateId] at 0x00B84688-0x00B846AC, and calls person.cday. The root.this1 check at 0x00B846F0 is after these writes and enters UI cleanup when nonnull.",
                    "no_master": "When candidate +0x98 is -1, control branches to 0x00B846FC before the selected-master list append and person.itemtohome, so this route skips both effects. It appends single-field sect event 15 [15] at 0x00B84768-0x00B84774, then reads the selected prize from temptype/tempnum and calls equip.set_owner(-2) at 0x00B847F4. The root.this1 check at 0x00B847F8 occurs after the history and owner writes and controls the UI cleanup path; it does not gate event 15. The shipped level0 scene binds root.this1 at +0x48 to nonnull GameObject allc, so cleanup runs and root.set_onloop(true) follows. Other roster membership/order, history effects and remaining person mutations remain unresolved.",
                },
            },
            "localized_records": localized,
        },
        "raw_threshold_operands": {
            "fami3_and_tag5_gate": threshold_fami3,
            "fami1_vs_fami2_gate": threshold_fami2,
            "unity_random_value_semantics": {
                "range": "[0.0, 1.0], inclusive",
                "source": "https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Random-value.html",
            },
            "derived_branch_result": "for every Unity Random.value in [0,1], skip set_fami(3), tag 5 and first equip; select fami 2 and reach second equip at selectedPrize.level",
            "caveat": "The two LDR addresses also map to instructions in the Cpp2IL managed-method dump. Their exact read-only shipped bytes are treated as the loaded operands, not as named source constants.",
        },
        "prototype_mapping": {
            "implemented": [
                "entry gate", "localized prize picker", "local prize selection",
                "verified championtime reset to 360", "partial candidate generation",
                "candidate and known master-choice rows in the battle UI",
                "direct selected-master field write at candidate offset +0x98",
                "verified asknomaster confirmation with its empty negative callback",
                "selected-master route appends the candidate ID to master.apprentices (+0xB0) before person.itemtohome; no-master route skips this append",
                "selected-master dischampion route applies the independently pinned itemtohome owner/effect update when equipment inputs are known",
                "master-selected dischampion route equips the chosen prize in its category slot and transfers its owner; no-master route sets the prize owner to -2",
                "selected-master dischampion route appends sect event 14, candidate personal event 14, master personal event 15, and welcome-gift sect event 16 [16,masterId,candidateId]",
                "no-master dischampion route appends the single-field sect event 15 [15] before setting prize owner -2",
                "candidate person..ctor lifecycle baseline: live=true, native job=0, onevent=false; the mapped generation and decision methods preserve these fields",
                "both decision routes complete the shipped UI callback and call root.set_onloop(true); local season progression is no longer held by a resolved partial result",
            ],
            "partially_modeled": [
                "createNativeChampionshipCandidate follows the mapped type, creator-level, age, family, equipment, level_s, live/job/onevent baseline, and verified creatperson scalar-linggen/lgs/tag draw order; Unity global RNG parity and remaining person fields stay unknown",
                "getNativeChampionshipMasterEligibility enforces candidate age >14 and known live-master/apprentice-cap gates; unknown level or relationship data stays unresolved",
                "setNativeChampionshipMasterSelection writes the selected ID directly to masterId and marks that it mirrors dischoosemaster at +0x98 without calling person.setmaster",
                "resolveNativeChampionshipDecision records the exact selected-master or confirmed-no-master choice; the selected-master branch raw-appends candidate ID to the known apprentices list before itemtohome, with missing-list state left unavailable",
                "the selected-master path applies itemtohome followed by the selected-prize equip/owner write; the no-master path skips itemtohome and sets the selected prize owner to -2",
                "sect events 15 and 16 are pinned to the no-master failure and selected-master gift routes; the shipped level0 root.this1 binding resolves the later UI cleanup path",
            ],
            "not_modeled": [
                "inner-door vacancy gate",
                "complete candidate fields, Unity global RNG and cross-method call-order parity",
                "complete setjobbts row enumeration",
                "post-decision roster membership/order beyond the verified master apprentice append; other personal histories and remaining person mutations",
                "the prize transfer before dischampion, match schedule, and match outcome",
                "controlled original-app flow comparison",
            ],
        },
        "analysis_limits": [
            "Cpp2IL ISIL is a static reconstruction of the pinned shipped ARM64 binary, not original source.",
            "The no-master confirmation literals are resolved from raw ARM64 ADRP/ADD instruction pairs, global-metadata.dat usage handles, and the extracted Traditional Chinese resources. Cpp2IL's printed ADRP targets are not treated as literal addresses.",
            "The candidate type, family/tag branch polarities, equipment arguments and numeric thresholds are read from the hash-pinned ARM64 instructions and mapped __TEXT,__il2cpp bytes. Both numeric operands overlap instruction addresses in the managed-method dump; they are exact loaded bytes, not separately named constant-pool values.",
            "Unity Random.value's inclusive [0,1] range is taken from Unity 2022.3's official API documentation. This resolves the family/tag/equipment branches but not the rest of the global Unity RNG state or call-order parity.",
            "The hash-pinned level0 root.this1 PPtr is a post-settlement UI cleanup input, not an event-15 gate. The scene binds it to allc; no separate controlled runtime scene transition was captured.",
            "Three REA instruction inspections hit the Ghidra 330-second startup deadline, so the threshold mapping is established from local otool section mapping, raw bytes and hash-pinned ISIL rather than fresh Ghidra xrefs.",
            "Full-function REA analysis on the 34 MB UnityFramework exceeded the 450-second client deadline. A byte-exact 3,256-byte slice at 0x00B83BD4 was then analyzed with Ghidra 12.1.4; the snapshot pins the selected-master List.Add sequence, while 115 unresolved call destinations limit global call-graph coverage.",
            "No controlled original-app interaction or save mutation was performed.",
        ],
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "report": str(REPORT.relative_to(ROOT)), "source_sha256": hashes}, ensure_ascii=False))


if __name__ == "__main__":
    main()
