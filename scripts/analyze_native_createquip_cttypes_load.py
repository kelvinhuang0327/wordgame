#!/usr/bin/env python3
"""Read-only audit of Unity load-time replacement of root.cttypes.

Checks the pinned UnityFramework before any address-based evidence is accepted.
The installed app and project evidence are read only; the sole output is the
named JSON report.  When invoked with the system Python 3.9, this script
re-executes itself under the repository's pinned Python 3.12 UnityPy runtime.
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
DATA = APP / "Data"
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = DATA / "Managed/Metadata/global-metadata.dat"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
CTTYPES_REPORT = PROJECT / "research/evidence/native-createquip-cttypes-analysis.json"
SCENE_REPORT = PROJECT / "research/evidence/native-scene-startup-binding-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-createquip-cttypes-load-analysis.json"

UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED = {
    "level0": "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
    "globalgamemanagers.assets": "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    "globalgamemanagers": "940fbcc85b0a6b4b5896c76c18eec23dd589986c109c1b6dba714c0ce80d29a2",
    "resources.assets": "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
    "sharedassets0.assets": "26597fa3d95024b5c34678b6b82285058e95e60c7b5fd739533ddeeea281d916",
    "UnityFramework": UNITY_SHA256,
    "global-metadata.dat": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "cttypes-analysis.json": "f1142ca9b19e3918bb53e5d91cbd92e66c379be7fb520b852ec49668053d2902",
    "scene-startup-binding-analysis.json": "f556502f61d1e2166732bd6a6c659c47fe03c60a742fe296cab0c1c39f10d921",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_record(path: Path, expected: str | None = None) -> dict:
    raw = path.read_bytes()
    actual = digest(raw)
    if expected and actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: expected {expected}, got {actual}")
    return {"path": str(path), "bytes": len(raw), "sha256": actual}


def llvm_instruction_evidence(binary_path: Path, binary: bytes, address: int) -> dict:
    word = struct.unpack_from("<I", binary, address)[0]
    tool = subprocess.run(["xcrun", "--find", "llvm-objdump"], check=True,
                          capture_output=True, text=True).stdout.strip()
    result = subprocess.run(
        [tool, "--disassemble", f"--start-address=0x{address:x}",
         f"--stop-address=0x{address + 4:x}", str(binary_path)],
        check=True, capture_output=True, text=True,
    )
    match = None
    for line in result.stdout.splitlines():
        candidate = __import__("re").match(r"^\s*([0-9a-fA-F]+):\s+([0-9a-fA-F]{8})\s+(.+)$", line)
        if candidate and int(candidate.group(1), 16) == address:
            match = candidate
            break
    if match is None or int(match.group(2), 16) != word:
        raise ValueError(f"LLVM/raw instruction mismatch at 0x{address:X}")
    return {
        "address": f"0x{address:08X}",
        "file_offset": address,
        "raw_word": f"0x{word:08X}",
        "llvm": " ".join(match.group(3).split()),
    }


def main() -> int:
    # Required first identity gate: no address references or report writes precede it.
    framework = UNITY.read_bytes()
    framework_sha = digest(framework)
    if framework_sha != UNITY_SHA256:
        print(f"FAIL: UnityFramework SHA-256 mismatch: {framework_sha}", file=sys.stderr)
        return 2

    if sys.version_info < (3, 12):
        vpython = PROJECT / ".venv/bin/python"
        if not vpython.is_file():
            print("FAIL: pinned UnityPy Python 3.12 runtime is unavailable", file=sys.stderr)
            return 2
        os.execv(str(vpython), [str(vpython), "-B", str(Path(__file__).resolve())])

    for label, path in {
        "global-metadata.dat": METADATA,
        "cttypes-analysis.json": CTTYPES_REPORT,
        "scene-startup-binding-analysis.json": SCENE_REPORT,
        "root.txt": ROOT_DUMP,
        "root.cs": ROOT_CS,
    }.items():
        file_record(path, EXPECTED[label])

    try:
        import UnityPy
    except Exception as exc:  # pragma: no cover - environment failure path
        raise RuntimeError(f"UnityPy import failed under {sys.executable}: {exc}") from exc

    source_paths = {
        "UnityFramework": UNITY,
        "level0": DATA / "level0",
        "globalgamemanagers.assets": DATA / "globalgamemanagers.assets",
        "globalgamemanagers": DATA / "globalgamemanagers",
        "resources.assets": DATA / "resources.assets",
        "sharedassets0.assets": DATA / "sharedassets0.assets",
        "global-metadata.dat": METADATA,
        "cttypes-analysis.json": CTTYPES_REPORT,
        "scene-startup-binding-analysis.json": SCENE_REPORT,
        "root.txt": ROOT_DUMP,
        "root.cs": ROOT_CS,
    }
    source_records = {name: file_record(path, EXPECTED[name]) for name, path in source_paths.items()}

    # Format-aware Unity SerializedFile parse of all files under the installed Data tree.
    env = UnityPy.load(str(DATA))
    serialized_files = [f for f in env.files.values() if hasattr(f, "objects")]
    by_name = {f.name: f for f in serialized_files}
    required_assets = {"level0", "globalgamemanagers.assets", "globalgamemanagers",
                       "resources.assets", "sharedassets0.assets"}
    if not required_assets.issubset(by_name):
        raise ValueError(f"UnityPy did not inventory required serialized files: {sorted(required_assets - set(by_name))}")

    script_names = {}
    for obj in by_name["globalgamemanagers.assets"].objects.values():
        if obj.type.name == "MonoScript":
            try:
                tree = obj.read_typetree()
            except Exception:
                continue
            script_names[obj.path_id] = {
                "class": tree.get("m_ClassName"),
                "namespace": tree.get("m_Namespace"),
                "assembly": tree.get("m_AssemblyName"),
            }

    root_objects = []
    for asset in serialized_files:
        for obj in asset.objects.values():
            if obj.type.name != "MonoBehaviour":
                continue
            raw = obj.get_raw_data()
            if len(raw) < 28:
                continue
            game_object_path_id = struct.unpack_from("<q", raw, 4)[0]
            script_file_id = struct.unpack_from("<i", raw, 16)[0]
            script_path_id = struct.unpack_from("<q", raw, 20)[0]
            script = script_names.get(script_path_id, {}) if script_file_id == 1 else {}
            if script.get("class") == "root":
                root_objects.append({
                    "asset": asset.name,
                    "mono_behaviour_path_id": obj.path_id,
                    "game_object_path_id": game_object_path_id,
                    "script_pointer": {"file_id": script_file_id, "path_id": script_path_id},
                    "script": script,
                    "raw_payload_bytes": len(raw),
                    "raw_payload_sha256": digest(raw),
                    "raw_payload_hex": raw.hex(),
                    "unitypy_object": obj,
                })
    if len(root_objects) != 1 or root_objects[0]["asset"] != "level0":
        raise ValueError(f"expected one serialized root MonoBehaviour in level0, observed {[(r['asset'], r['mono_behaviour_path_id']) for r in root_objects]}")
    root_object = root_objects[0]
    root_reader = next(o for o in by_name["level0"].objects.values()
                       if o.path_id == root_object["mono_behaviour_path_id"])
    try:
        root_type_tree = root_reader.read_typetree()
        type_tree_result = {"status": "decoded", "fields": sorted(root_type_tree)}
    except Exception as exc:
        type_tree_result = {
            "status": "UNRESOLVED",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "available_base_header_bytes": 32,
            "object_payload_bytes": root_object["raw_payload_bytes"],
            "meaning": "UnityPy identifies the serialized MonoBehaviour object and its base references, but the build supplies no parseable custom root type tree for the remaining payload.",
        }

    scene = by_name["level0"]
    root_game_object = scene.objects.get(root_object["game_object_path_id"])
    if root_game_object is None or root_game_object.type.name != "GameObject":
        raise ValueError("root MonoBehaviour's GameObject pointer does not resolve in level0")
    game_object_tree = root_game_object.read_typetree()
    if game_object_tree.get("m_Name") != "root":
        raise ValueError(f"root script MonoBehaviour now points to GameObject named {game_object_tree.get('m_Name')!r}")

    manager = by_name["globalgamemanagers"]
    build_settings = [o for o in manager.objects.values() if o.type.name == "BuildSettings"]
    if len(build_settings) != 1:
        raise ValueError(f"expected one BuildSettings object, got {len(build_settings)}")
    build_settings_tree = build_settings[0].read_typetree()
    build_scenes = build_settings_tree.get("scenes", [])

    root_raw = bytes.fromhex(root_object.pop("raw_payload_hex"))
    root_object.pop("unitypy_object")
    root_object["base_header_observation"] = {
        "hide_flags_u32_at_0": struct.unpack_from("<I", root_raw, 0)[0],
        "game_object_path_id_i64_at_4": struct.unpack_from("<q", root_raw, 4)[0],
        "enabled_u8_at_12": root_raw[12],
        "script_file_id_i32_at_16": struct.unpack_from("<i", root_raw, 16)[0],
        "script_path_id_i64_at_20": struct.unpack_from("<q", root_raw, 20)[0],
        "base_header_end_offset": 32,
    }

    scene_report = json.loads(SCENE_REPORT.read_text())
    cttypes_report = json.loads(CTTYPES_REPORT.read_text())
    if scene_report["scene_inventory"]["root_components"] != [{
        "mono_behaviour_path_id": 7029,
        "game_object_path_id": 996,
        "game_object_name": "root",
        "script_path_id": 273,
        "script": {"class": "root", "namespace": "", "assembly": "Assembly-CSharp"},
    }]:
        raise ValueError("pinned scene-binding report root object identity changed")
    if cttypes_report["binary"]["sha256"] != UNITY_SHA256:
        raise ValueError("pinned constructor/access report targets another UnityFramework")

    raw_native_crosscheck = [
        llvm_instruction_evidence(UNITY, framework, address)
        for address in (0x00BE159C, 0x00B76DB0, 0x00B76DD0)
    ]
    expected_native = {
        0x00BE159C: "str x20, [x19, #0x170]",
        0x00B76DB0: "ldr x8, [x19, #0x170]",
        0x00B76DD0: "ldr s1, [x8, #0x20]",
    }
    for row in raw_native_crosscheck:
        address = int(row["address"], 16)
        if not row["llvm"].lower().startswith(expected_native[address]):
            raise ValueError(f"LLVM instruction semantics changed at {row['address']}: {row['llvm']}")

    # Re-derive the raw object pointer and custom type-tree failure independently of prior reports.
    if (root_object["mono_behaviour_path_id"], root_object["game_object_path_id"],
        root_object["script_pointer"]) != (7029, 996, {"file_id": 1, "path_id": 273}):
        raise ValueError("raw scene object identity disagrees with pinned root component")
    if type_tree_result["status"] != "UNRESOLVED":
        raise ValueError("expected the custom root type tree to remain unresolved in this build")

    rea_evidence = {
        "operation": "REA inspect_artifact summary for the installed ProductName.app",
        "evidence_id": "ev_43263f6b6cf44a0c141ef26dcf2846510bfc804090ebe9fae7ff2e66968c7421",
        "artifact_path": str(APP),
        "artifact_sha256": "7886cdac4f1f5db8a3f28197c544ecca5fb9c810b827efb702468dc567206be4",
        "graph_sha256": "c4beea63f0d843260dca4b43c3b5e5fb9f09a82216d9a6417bebbe3aacb1dc1f",
        "source_coverage": "complete container-entry inventory (185 entries); REA artifact inventory explicitly limits itself to static inventory and format-specific semantics were not derived from it.",
        "unity_asset_parser_capability": "REA bundle-resources lane accepts plist, Interface Builder, Assets.car and keyed archives; Unity SerializedFile/type-tree parsing is not an available operation in that lane. REA inspect_artifact on this directory provided only inventory, not Unity object fields.",
    }

    report = {
        "schema_version": 1,
        "status": "UNRESOLVED_LOAD_TIME_OVERRIDE",
        "question": "Does Unity scene/object loading or root initialization replace root.cttypes constructor values before root.createquip reads them?",
        "scope": "Read-only installed-package scene, serialized object, type-tree availability, BuildSettings scene selection, root-owner native field accesses, and startup evidence. No app launch, user-save reads, RNG call graph, or product source changes.",
        "sources": source_records,
        "rea_formatted_inventory": rea_evidence,
        "asset_parse": {
            "parser": "UnityPy",
            "version": UnityPy.__version__,
            "python": sys.version.split()[0],
            "serialized_files_in_Data": sorted({f.name for f in serialized_files}),
            "installed_build_scenes": {
                "source_asset": {"path": str(DATA / "globalgamemanagers"), "sha256": source_records["globalgamemanagers"]["sha256"]},
                "object_type": "BuildSettings",
                "object_path_id": build_settings[0].path_id,
                "scene_paths": build_scenes,
                "scene_file": "level0",
            },
            "root_scene_object": root_object,
            "root_scene_object_raw_bytes_hex": root_raw.hex(),
            "root_game_object_serialized_fields": {
                "object_type": "GameObject",
                "path_id": root_game_object.path_id,
                "type_tree_fields": sorted(game_object_tree),
                "m_Name": game_object_tree.get("m_Name"),
                "component_pointers": game_object_tree.get("m_Component"),
                "evidence_asset": {"path": str(DATA / "level0"), "sha256": source_records["level0"]["sha256"]},
            },
            "root_monobehaviour_custom_type_tree": type_tree_result,
        },
        "observations": [
            {
                "id": "O1_ROOT_SCENE_OBJECT",
                "kind": "observation",
                "claim": "The sole serialized MonoBehaviour resolving to the `root` MonoScript is path ID 7029 in `level0`; it points to GameObject path ID 996 named `root`; its script PPtr is file ID 1/path ID 273, resolved to Assembly-CSharp.root.",
                "evidence": {"asset": source_records["level0"], "script_table_asset": source_records["globalgamemanagers.assets"], "object": root_object},
            },
            {
                "id": "O2_TYPE_TREE_FAILURE",
                "kind": "observation",
                "claim": "UnityPy resolves the MonoBehaviour's 32-byte base header and 172-byte payload, but `read_typetree()` raises `ValueError: Expected to read 172 bytes, but only read 32 bytes`; the serialized custom root fields and their field labels are therefore not decoded.",
                "evidence": {"asset": source_records["level0"], "object_path_id": 7029, "raw_payload_bytes": root_object["raw_payload_bytes"], "raw_payload_sha256": root_object["raw_payload_sha256"], "failure": type_tree_result},
            },
            {
                "id": "O3_BUILD_SCENE",
                "kind": "observation",
                "claim": "BuildSettings object path ID is recorded in globalgamemanagers and lists only Assets/Scenes/start.unity, whose installed serialized scene is `level0`.",
                "evidence": {"asset": source_records["globalgamemanagers"], "object_type": "BuildSettings", "object_path_id": build_settings[0].path_id, "scenes": build_scenes},
            },
            {
                "id": "O4_NATIVE_FIELD_WRITES",
                "kind": "observation",
                "claim": "The pinned complete generated root-owner listing records one cttypes field store: root..ctor at 0x00BE159C (`STR X20, [X19,#0x170]`); createquip reads the array reference at 0x00B76DB0 and its selected float element at 0x00B76DD0. Constructor FieldRVA bytes decode to [3.99f, 3.99f, 3.99f, 3.99f, 5.99f].",
                "evidence": {"report_path": str(CTTYPES_REPORT), "report_sha256": source_records["cttypes-analysis.json"]["sha256"], "accesses": cttypes_report["native_field_accesses"]["reads_and_writes"], "initial_values": cttypes_report["initialization"]["allocation"], "source_binary": source_records["UnityFramework"], "independent_raw_and_llvm_decode": raw_native_crosscheck},
            },
            {
                "id": "O5_NO_SERIALIZEFIELD_DECLARATION",
                "kind": "observation",
                "claim": "The pinned Cpp2IL root.cs declares `private Single[] cttypes` at field offset 0x170 without a shown SerializeField annotation; this is only a declaration-level observation and cannot substitute for decoding the actual scene payload or all load-time/reflection writers.",
                "evidence": {"path": str(ROOT_CS), "sha256": source_records["root.cs"]["sha256"], "declaration": "private Single[] cttypes; //Field offset: 0x170"},
            },
        ],
        "inferences": [
            {
                "id": "I1_CONSTRUCTOR_BASELINE",
                "claim": "The native constructor establishes the five FieldRVA-backed defaults for a newly constructed root instance; createquip's indexed reads are consistent with those defaults if no load/deserialization/reflection/native mutation subsequently replaces the reference or elements.",
                "basis": ["O4_NATIVE_FIELD_WRITES"],
                "confidence": "conditional",
            },
        ],
        "unknowns": [
            {
                "id": "U1_SERIALIZED_CTTYPES_VALUE",
                "status": "UNRESOLVED",
                "question": "Does the root MonoBehaviour custom serialized payload encode a cttypes replacement or element values?",
                "why_unresolved": "The concrete root type tree is not available/decodable from installed `level0`; UnityPy reports only the 32-byte base header consumed from a 172-byte object. Raw bytes are preserved, but without the type tree/field layout they cannot be safely attributed to cttypes.",
                "missing_capability_or_asset": "A decoder or matching Unity type-tree/schema for the build's root MonoBehaviour payload (including any stripped TypeTree data/schema needed to parse the remainder of `level0` path ID 7029).",
                "bounded_assets_checked": ["level0", "globalgamemanagers.assets", "globalgamemanagers", "resources.assets", "sharedassets0.assets"],
                "boundary": "The installed Unity Data tree had those five SerializedFiles; no standalone prefab files or additional scene files were inventoried there. This does not cover external downloads, runtime-created objects, reflection, managed field injection, or memory mutation.",
            },
            {
                "id": "U2_EXTERNAL_LOAD_WRITERS",
                "status": "UNRESOLVED",
                "question": "Can Unity deserialization, reflection, another managed path, plugin, or runtime code replace root.cttypes after construction?",
                "why_unresolved": "The root custom payload could not be typed, and static census of root-owned generated methods does not cover Unity's generic object deserialization machinery, external reflection/native writes, or runtime execution ordering.",
                "evidence_boundary": "The existing root owner census found only the constructor store and createquip load at field offset 0x170; it is not a whole-process or runtime writer proof.",
            },
        ],
        "conclusion": "UNRESOLVED: constructor values are confirmed, and no later direct root-owner field store was found in the pinned class dump, but installation-package evidence does not decode root MonoBehaviour path ID 7029's custom type tree/payload. Therefore it cannot establish whether scene load supplies an override or prove that runtime reads preserve the constructor values.",
        "research_boundaries": [
            "No original app launch or runtime capture.",
            "No user save, preferences, or sandbox data read.",
            "No runtime reflection or memory instrumentation.",
            "No claim that private/no-SerializeField declaration or bounded static searches prove absence of load-time replacement.",
            "No RNG call graph analysis.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: UnityFramework SHA-256 matches pinned target")
    print(f"UnityFramework SHA-256: {framework_sha}")
    print(f"root MonoBehaviour: level0 path_id={root_object['mono_behaviour_path_id']} -> GameObject path_id={root_object['game_object_path_id']} (root)")
    print(f"root custom type tree: {type_tree_result['status']} ({type_tree_result.get('error')})")
    print("load-time override conclusion: UNRESOLVED")
    print(f"report: {OUTPUT}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(2)
