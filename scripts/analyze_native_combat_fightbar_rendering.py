#!/usr/bin/env python3
"""Resolve the native fightbar's null-sprite rendering path from its exact build."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_calendar import metadata_literal  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)

APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
LAYOUT_EVIDENCE = PROJECT / "research/evidence/native-combat-fightbar-layout.json"
OUTPUT = PROJECT / "research/evidence/native-combat-fightbar-rendering-analysis.json"
CPP2IL = PROJECT / ".research-cache/cpp2il-isil/IsilDump"
IMAGE_DUMP = CPP2IL / "UnityEngine.UI/UnityEngine/UI/Image.txt"
GRAPHIC_DUMP = CPP2IL / "UnityEngine.UI/UnityEngine/UI/Graphic.txt"
ROOT_DUMP = CPP2IL / "Assembly-CSharp/root.txt"
FACE_CACHE_DUMP = CPP2IL / "Assembly-CSharp/FaceCacheBinding.txt"

ASSET_NAMES = ("globalgamemanagers.assets", "level0", "resources.assets", "sharedassets0.assets")
EXPECTED_DUMP_HASHES = {
    "Image.txt": "76695d69c3f66c26519e2fa79f22c1d37209d56a080b6ccd038f8687d0fc2904",
    "Graphic.txt": "8c938e6d7f0327a6a301aeb32b6cb6aabf1e90c31f205c3fd16d8f69b4df14de",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "FaceCacheBinding.txt": "9f4b1427de7cc7efec36855f093f40967d57c8bbfb4ccd3a59494dbfc089e2dd",
}

# Cpp2IL names the loaded ADRP page; these references are independently
# resolved from raw ARM64 ADRP/ADD instructions and metadata string literals.
REFRESHDISPLAY_STRING_SITES = {
    "display_flag": (0x00B4E980, 0x00B4E984, 8, "display"),
    "enabled_button": (0x00B4E988, 0x00B4E98C, 25, "bt1"),
    "enabled_animation": (0x00B4E998, 0x00B4E99C, 22, "Normal"),
    "disabled_button": (0x00B4E9A0, 0x00B4E9A4, 21, "bt0"),
    "disabled_animation": (0x00B4E9A8, 0x00B4E9AC, 28, "Disabled"),
    "background_game_object": (0x00B4E9B0, 0x00B4E9B4, 27, "allbgImage"),
    "background_sprite_enabled": (0x00B4EAB8, 0x00B4EABC, 22, "bg1"),
    "background_sprite_disabled": (0x00B4ED2C, 0x00B4ED30, 8, "bg"),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def method_address(body: str) -> str:
    match = re.search(r"Disassembly:\s*\n\s*(0x[0-9A-Fa-f]+)", body)
    if not match:
        raise ValueError("Cpp2IL method has no native disassembly address")
    return match.group(1)


def direct_branch_target(binary: bytes, segments, address: int) -> tuple[int, str]:
    offset = file_offset_for_va(segments, address, 4)
    instruction = int.from_bytes(binary[offset:offset + 4], "little")
    opcode = instruction & 0xFC000000
    if opcode not in (0x14000000, 0x94000000):
        raise ValueError(f"{address:#x} is not an ARM64 B/BL instruction: {instruction:#010x}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2), f"0x{instruction:08x}"


def decode_string_reference(binary: bytes, metadata: bytes, segments, site) -> dict:
    adrp_pc, add_pc, register, expected = site
    address = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    offset = file_offset_for_va(segments, address, 8)
    usage = int.from_bytes(binary[offset:offset + 8], "little")
    usage_kind = (usage & 0xE0000000) >> 29
    if usage_kind != 5:
        raise ValueError(f"{adrp_pc:#x}: expected string-literal usage kind 5, got {usage_kind}")
    literal_index = (usage & 0x1FFFFFFF) >> 1
    value, byte_length, data_index = metadata_literal(metadata, literal_index)
    if value != expected:
        raise ValueError(f"{adrp_pc:#x}: expected {expected!r}, got {value!r}")
    return {
        "literal": value,
        "metadata_string_literal_index": literal_index,
        "byte_length": byte_length,
        "metadata_data_index": data_index,
        "global_va": hex(address),
        "reference_instruction_addresses": [hex(adrp_pc), hex(add_pc)],
    }


def scan_call_sites(directory: Path, needle: str) -> list[dict]:
    sites = []
    for path in sorted(directory.rglob("*.txt")):
        current_method = ""
        for line_number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            method = re.match(r"Method: (.+)", line)
            if method:
                current_method = method.group(1)
            if needle in line:
                sites.append({"file": path.name, "method": current_method, "line": line_number})
    return sites


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    if sha256(binary) != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework hash changed; refresh the pinned native evidence first")
    if sha256(metadata) != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat hash changed; refresh the pinned native evidence first")

    dump_paths = {
        "Image.txt": IMAGE_DUMP,
        "Graphic.txt": GRAPHIC_DUMP,
        "root.txt": ROOT_DUMP,
        "FaceCacheBinding.txt": FACE_CACHE_DUMP,
    }
    dump_bytes = {name: path.read_bytes() for name, path in dump_paths.items()}
    dump_hashes = {name: sha256(data) for name, data in dump_bytes.items()}
    for name, expected in EXPECTED_DUMP_HASHES.items():
        if dump_hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {dump_hashes[name]}")

    image_text = dump_bytes["Image.txt"].decode()
    graphic_text = dump_bytes["Graphic.txt"].decode()
    root_text = dump_bytes["root.txt"].decode()
    image_render_method = method_body(image_text, "System.Void OnPopulateMesh(UnityEngine.UI.VertexHelper toFill)")
    image_main_texture_method = method_body(image_text, "UnityEngine.Texture get_mainTexture()")
    graphic_render_method = method_body(graphic_text, "System.Void OnPopulateMesh(UnityEngine.UI.VertexHelper vh)")
    graphic_enable_method = method_body(graphic_text, "System.Void OnEnable()")
    refreshdisplay_method = method_body(root_text, "System.Void refreshdisplay()")

    if "Call Graphic.OnPopulateMesh" not in image_render_method:
        raise ValueError("UnityEngine.UI.Image null-sprite fallback no longer calls Graphic.OnPopulateMesh")
    if "Call Texture2D.get_whiteTexture" not in graphic_enable_method:
        raise ValueError("Graphic's default white texture initialization was not found")
    if graphic_render_method.count("Call VertexHelper.AddVert") != 4 or graphic_render_method.count("Call VertexHelper.AddTriangle") != 2:
        raise ValueError("Graphic.OnPopulateMesh no longer generates the expected four-vertex, two-triangle quad")
    if "BLR X9" not in image_main_texture_method or "0x0179005C" not in image_main_texture_method:
        raise ValueError("Image mainTexture no longer falls back to the base Graphic texture")
    if refreshdisplay_method.count("Call Image.set_sprite") != 2 or refreshdisplay_method.count("Call Resources.Load") != 2:
        raise ValueError("root.refreshdisplay Sprite assignment branches changed")

    binary_segments = macho_segments(binary)
    image_fallback_target, image_fallback_word = direct_branch_target(binary, binary_segments, 0x017913F8)
    quad_vertex_call_sites = [0x0178BCD4, 0x0178BD00, 0x0178BD2C, 0x0178BD58]
    quad_triangle_call_sites = [0x0178BD70, 0x0178BD98]
    quad_vertex_targets = [direct_branch_target(binary, binary_segments, pc)[0] for pc in quad_vertex_call_sites]
    quad_triangle_targets = [direct_branch_target(binary, binary_segments, pc)[0] for pc in quad_triangle_call_sites]
    white_texture_target, white_texture_word = direct_branch_target(binary, binary_segments, 0x0178A54C)
    if image_fallback_target != 0x0178BC40:
        raise ValueError(f"Image null-Sprite fallback branches to {image_fallback_target:#x}, expected Graphic.OnPopulateMesh")
    if quad_vertex_targets != [0x01945370] * 4 or quad_triangle_targets != [0x019455B4] * 2:
        raise ValueError("Graphic quad vertex/triangle calls no longer match the pinned disassembly")
    if white_texture_target != 0x016D4948:
        raise ValueError(f"Graphic default texture call changed: {white_texture_target:#x}")

    string_references = {
        name: decode_string_reference(binary, metadata, binary_segments, site)
        for name, site in REFRESHDISPLAY_STRING_SITES.items()
    }
    setter_sites = scan_call_sites(CPP2IL / "Assembly-CSharp", "Call Image.set_sprite")
    override_sprite_sites = scan_call_sites(CPP2IL / "Assembly-CSharp", "Call Image.set_overrideSprite")
    image_color_sites = scan_call_sites(CPP2IL / "Assembly-CSharp", "Call Graphic.set_color")
    setter_counts = {}
    for site in setter_sites:
        setter_counts[site["file"]] = setter_counts.get(site["file"], 0) + 1
    if setter_counts != {"root.txt": 2, "FaceCacheBinding.txt": 3}:
        raise ValueError(f"unexpected Assembly-CSharp Image.set_sprite callers: {setter_counts}")
    if override_sprite_sites or image_color_sites:
        raise ValueError("unexpected game-code Image overrideSprite/color setter calls")

    environment = UnityPy.load(*[str(APP_DATA / name) for name in ASSET_NAMES])
    unity_versions = sorted({asset.unity_version for asset in environment.files.values()})
    if unity_versions != ["2022.3.62f3"]:
        raise ValueError(f"unexpected Unity asset versions: {unity_versions}")
    object_by_file_and_id = {
        (obj.assets_file.name, obj.path_id): obj for obj in environment.objects
    }
    fightbar_image_component_ids = set()
    fightbar_components = []
    for obj in environment.objects:
        if obj.assets_file.name != "level0" or obj.type.name != "GameObject":
            continue
        game_object = obj.parse_as_object()
        if game_object.m_Name != "fightbar":
            continue
        component_types = []
        for component_pointer in game_object.m_Component:
            component = component_pointer.component.deref()
            component_types.append(component.type.name)
            if component.type.name != "MonoBehaviour":
                continue
            raw = component.get_raw_data()
            file_id, script_path_id = struct.unpack_from("<Iq", raw, 16)
            if file_id <= 0:
                continue
            external_name = Path(str(component.assets_file.externals[file_id - 1].path)).name
            script_object = object_by_file_and_id.get((external_name, script_path_id))
            if not script_object or script_object.type.name != "MonoScript":
                continue
            script = script_object.parse_as_object()
            if script.m_ClassName == "Image" and script.m_Namespace == "UnityEngine.UI":
                fightbar_image_component_ids.add(component.path_id)
        fightbar_components.append({"game_object_path_id": obj.path_id, "types": component_types})
    if len(fightbar_image_component_ids) != 7:
        raise ValueError(f"expected seven fightbar Image components, got {len(fightbar_image_component_ids)}")

    component_pointer_references = []
    for obj in environment.objects:
        if obj.assets_file.name != "level0" or obj.type.name != "MonoBehaviour" or obj.path_id in fightbar_image_component_ids:
            continue
        raw = obj.get_raw_data()
        for offset in range(0, len(raw) - 12, 4):
            file_id, path_id = struct.unpack_from("<Iq", raw, offset)
            if file_id == 0 and path_id in fightbar_image_component_ids:
                component_pointer_references.append({
                    "asset_file": obj.assets_file.name,
                    "component_path_id": obj.path_id,
                    "referenced_fightbar_image_path_id": path_id,
                    "serialized_offset": offset,
                })
    if component_pointer_references:
        raise ValueError(f"another serialized MonoBehaviour references a fightbar Image: {component_pointer_references}")

    clips = []
    for obj in environment.objects:
        if obj.type.name != "AnimationClip":
            continue
        clip = obj.parse_as_object()
        pptr_curves = getattr(clip, "m_PPtrCurves", None) or []
        float_curves = getattr(clip, "m_FloatCurves", None) or []
        fightbar_curves = []
        for curve in float_curves:
            path = curve.get("path", "") if isinstance(curve, dict) else getattr(curve, "path", "")
            attribute = curve.get("attribute", "") if isinstance(curve, dict) else getattr(curve, "attribute", "")
            if "fightbar" in path.lower():
                fightbar_curves.append({"path": path, "attribute": attribute})
        clips.append({
            "asset_file": obj.assets_file.name,
            "path_id": obj.path_id,
            "name": getattr(clip, "m_Name", ""),
            "sprite_reference_curve_count": len(pptr_curves),
            "fightbar_float_curves": fightbar_curves,
        })
    if len(clips) != 37 or sum(item["sprite_reference_curve_count"] for item in clips) != 0:
        raise ValueError("AnimationClip Sprite reference curve inventory changed")
    if any(item["fightbar_float_curves"] for item in clips):
        raise ValueError("an AnimationClip contains a fightbar-bound float curve")

    layout = json.loads(LAYOUT_EVIDENCE.read_text())
    instances = layout["analysis"]["instances"]
    if len(instances) != 7 or any(
        item["serialized_image"]["sprite_assigned"]
        or item["serialized_image"]["color_rgba"] != [1.0, 1.0, 1.0, 1.0]
        for item in instances
    ):
        raise ValueError("fightbar Images no longer share a white tint and null Sprite")

    report = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368 build 4",
            "unity_version": unity_versions[0],
            "unity_framework_sha256": sha256(binary),
            "global_metadata_sha256": sha256(metadata),
            "unity_asset_files": {
                name: sha256((APP_DATA / name).read_bytes()) for name in ASSET_NAMES
            },
            "cpp2il_dumps": dump_hashes,
        },
        "analysis": {
            "compiled_image_fallback": {
                "method": "UnityEngine.UI.Image.OnPopulateMesh(UnityEngine.UI.VertexHelper)",
                "native_address": method_address(image_render_method),
                "image_dump": str(IMAGE_DUMP.relative_to(PROJECT)),
                "null_active_sprite_path": "calls UnityEngine.UI.Graphic.OnPopulateMesh",
                "base_graphic_method": "UnityEngine.UI.Graphic.OnPopulateMesh(UnityEngine.UI.VertexHelper)",
                "base_graphic_native_address": method_address(graphic_render_method),
                "default_texture_initialization_method": {
                    "name": "UnityEngine.UI.Graphic.OnEnable",
                    "native_address": method_address(graphic_enable_method),
                    "call": "Texture2D.get_whiteTexture",
                },
                "base_quad": {"vertices": 4, "triangles": 2, "color_source": "Graphic.color"},
                "default_texture": "Texture2D.get_whiteTexture",
                "verified_arm64_branches": {
                    "image_to_graphic_on_populate_mesh": {
                        "instruction_address": "0x017913F8",
                        "instruction_word": image_fallback_word,
                        "target": hex(image_fallback_target),
                    },
                    "graphic_vertex_add_calls": [
                        {"instruction_address": hex(pc), "target": hex(target)}
                        for pc, target in zip(quad_vertex_call_sites, quad_vertex_targets)
                    ],
                    "graphic_triangle_add_calls": [
                        {"instruction_address": hex(pc), "target": hex(target)}
                        for pc, target in zip(quad_triangle_call_sites, quad_triangle_targets)
                    ],
                    "graphic_white_texture_call": {
                        "instruction_address": "0x0178A54C",
                        "instruction_word": white_texture_word,
                        "target": hex(white_texture_target),
                    },
                },
                "serialization": {
                    "fightbar_images": len(instances),
                    "all_sprite_pointers_null": True,
                    "all_tints_white": True,
                },
                "conclusion": "A null active Sprite takes the compiled base-Graphic quad path, which uses the default white texture and the serialized white tint; no Sprite asset is required for the native white fightbar segment.",
            },
            "sprite_assignment_audit": {
                "assembly_csharp_direct_set_sprite_call_count": len(setter_sites),
                "call_sites_by_file": setter_counts,
                "direct_call_sites": setter_sites,
                "refreshdisplay": {
                    "native_method": "root.refreshdisplay",
                    "set_sprite_calls": 2,
                    "game_object_find_literal": string_references["background_game_object"]["literal"],
                    "resources_load_literals": [
                        string_references["background_sprite_enabled"]["literal"],
                        string_references["background_sprite_disabled"]["literal"],
                    ],
                    "meaning": "The two calls assign the global allbgImage background in the bg1/bg branches.",
                },
                "other_direct_callers": {
                    "FaceCacheBinding": 3,
                    "meaning": "Portrait image cache binding.",
                },
                "fightbar_targeted_direct_calls": 0,
                "direct_override_sprite_setter_calls": len(override_sprite_sites),
                "direct_image_color_setter_calls": len(image_color_sites),
                "fightbar_image_components": fightbar_components,
                "serialized_external_component_reference_count": len(component_pointer_references),
                "compiled_assembly_csharp_method": str(ROOT_DUMP.relative_to(PROJECT)),
                "string_references": string_references,
            },
            "animation_audit": {
                "source_assets": list(ASSET_NAMES),
                "animation_clip_count": len(clips),
                "sprite_reference_curve_count": sum(item["sprite_reference_curve_count"] for item in clips),
                "fightbar_bound_float_curve_count": sum(len(item["fightbar_float_curves"]) for item in clips),
                "clips": clips,
            },
            "remaining_visual_limits": [
                "original runtime Screen.width and its device-pixel mapping",
                "controlled original-app screenshot and input/output parity",
            ],
            "scope": "Compiled Unity UI behavior, serialized fightbar Image state, all direct Assembly-CSharp Image.set_sprite call sites, and Sprite/float animation curves in the four shipped Unity asset files. Does not claim original-app screenshot parity or combat timing parity.",
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "unity_version": unity_versions[0],
        "fightbar_images": len(instances),
        "animation_clips": len(clips),
        "sprite_reference_curves": sum(item["sprite_reference_curve_count"] for item in clips),
        "direct_sprite_setter_counts": setter_counts,
        "compiled_fallback": report["analysis"]["compiled_image_fallback"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
