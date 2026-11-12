#!/usr/bin/env python3
"""Recover static fightbar hierarchy and RectTransform geometry from Unity level0."""

import hashlib
import json
import struct
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
OUTPUT = PROJECT / "research/evidence/native-combat-fightbar-layout.json"
ASSET_NAMES = ("globalgamemanagers.assets", "level0")


def vector2(value):
    return [float(value.x), float(value.y)]


def decode_image(raw):
    """Decode the stripped UnityEngine.UI.Image payload used by this scene."""
    if len(raw) < 136:
        raise RuntimeError(f"Unity UI Image payload is truncated: expected >=136 bytes, got {len(raw)}")
    sprite_file_id = struct.unpack_from("<i", raw, 88)[0]
    sprite_path_id = struct.unpack_from("<q", raw, 92)[0]
    image_type = struct.unpack_from("<i", raw, 100)[0]
    fill_method = struct.unpack_from("<i", raw, 112)[0]
    return {
        "serialized_offsets": {
            "material_pointer": 32,
            "color_rgba": 44,
            "raycast_target": 60,
            "maskable": 80,
            "sprite_pointer": 88,
            "image_type": 100,
            "preserve_aspect": 104,
            "fill_center": 108,
            "fill_method": 112,
            "fill_amount": 116,
            "fill_clockwise": 120,
            "fill_origin": 124,
            "use_sprite_mesh": 128,
            "pixels_per_unit_multiplier": 132,
        },
        "material_pointer": {
            "file_id": struct.unpack_from("<i", raw, 32)[0],
            "path_id": struct.unpack_from("<q", raw, 36)[0],
        },
        "color_rgba": list(struct.unpack_from("<4f", raw, 44)),
        "raycast_target": bool(raw[60]),
        "maskable": bool(raw[80]),
        "sprite_pointer": {"file_id": sprite_file_id, "path_id": sprite_path_id},
        "sprite_assigned": sprite_file_id != 0 or sprite_path_id != 0,
        "image_type": {"value": image_type, "name": {0: "Simple", 1: "Sliced", 2: "Tiled", 3: "Filled"}.get(image_type, "unknown")},
        "preserve_aspect": bool(raw[104]),
        "fill_center": bool(raw[108]),
        "fill_method": {"value": fill_method, "name": {0: "Horizontal", 1: "Vertical", 2: "Radial90", 3: "Radial180", 4: "Radial360"}.get(fill_method, "unknown")},
        "fill_amount": struct.unpack_from("<f", raw, 116)[0],
        "fill_clockwise": bool(raw[120]),
        "fill_origin": struct.unpack_from("<i", raw, 124)[0],
        "use_sprite_mesh": bool(raw[128]),
        "pixels_per_unit_multiplier": struct.unpack_from("<f", raw, 132)[0],
    }


def decode_canvas_scaler(raw):
    """Decode the stripped CanvasScaler payload found in this Unity build."""
    if len(raw) != 80:
        raise RuntimeError(f"unexpected CanvasScaler payload size: expected 80 bytes, got {len(raw)}")
    if struct.unpack_from("<i", raw, 28)[0] != 0:
        raise RuntimeError("CanvasScaler component has a non-empty serialized name; offsets need review")

    ui_scale_mode = struct.unpack_from("<i", raw, 32)[0]
    screen_match_mode = struct.unpack_from("<i", raw, 52)[0]
    physical_unit = struct.unpack_from("<i", raw, 60)[0]
    return {
        "serialized_offsets": {
            "ui_scale_mode": 32,
            "reference_pixels_per_unit": 36,
            "scale_factor": 40,
            "reference_resolution": 44,
            "screen_match_mode": 52,
            "match_width_or_height": 56,
            "physical_unit": 60,
            "fallback_screen_dpi": 64,
            "default_sprite_dpi": 68,
            "dynamic_pixels_per_unit": 72,
            "preset_info_is_world": 76,
        },
        "ui_scale_mode": {
            "value": ui_scale_mode,
            "name": {0: "ConstantPixelSize", 1: "ScaleWithScreenSize", 2: "ConstantPhysicalSize"}.get(ui_scale_mode, "unknown"),
        },
        "reference_pixels_per_unit": struct.unpack_from("<f", raw, 36)[0],
        "scale_factor": struct.unpack_from("<f", raw, 40)[0],
        "reference_resolution": list(struct.unpack_from("<2f", raw, 44)),
        "screen_match_mode": {
            "value": screen_match_mode,
            "name": {0: "MatchWidthOrHeight", 1: "Expand", 2: "Shrink"}.get(screen_match_mode, "unknown"),
        },
        "match_width_or_height": struct.unpack_from("<f", raw, 56)[0],
        "physical_unit": physical_unit,
        "fallback_screen_dpi": struct.unpack_from("<f", raw, 64)[0],
        "default_sprite_dpi": struct.unpack_from("<f", raw, 68)[0],
        "dynamic_pixels_per_unit": struct.unpack_from("<f", raw, 72)[0],
        "preset_info_is_world": bool(raw[76]),
    }


def transform_hierarchy(transform):
    hierarchy = []
    current = transform
    for _ in range(32):
        current_game_object = current.m_GameObject.deref().parse_as_object()
        hierarchy.append(current_game_object.m_Name)
        parent_pointer = current.m_Father
        if not parent_pointer or not parent_pointer.path_id:
            return "/".join(reversed(hierarchy))
        current = parent_pointer.deref().parse_as_object()
    raise RuntimeError("Unity Transform hierarchy exceeded 32 levels")


def main():
    environment = UnityPy.load(*[str(APP_DATA / name) for name in ASSET_NAMES])
    object_by_file_and_id = {
        (obj.assets_file.name, obj.path_id): obj for obj in environment.objects
    }
    source_hashes = {
        name: hashlib.sha256((APP_DATA / name).read_bytes()).hexdigest()
        for name in ASSET_NAMES
    }

    instances = []
    for obj in environment.objects:
        if obj.assets_file.name != "level0" or obj.type.name != "GameObject":
            continue
        game_object = obj.parse_as_object()
        if game_object.m_Name != "fightbar":
            continue

        transform = None
        image_script = None
        image_data = None
        for component_pointer in game_object.m_Component:
            component = component_pointer.component.deref()
            if component.type.name == "RectTransform":
                transform = component.parse_as_object()
            elif component.type.name == "MonoBehaviour":
                # MonoBehaviour has no embedded type tree in this build. The
                # serialized header stores its m_Script PPtr at byte offset 16.
                raw = component.get_raw_data()
                file_id, path_id = struct.unpack_from("<Iq", raw, 16)
                if file_id <= 0:
                    continue
                external = component.assets_file.externals[file_id - 1]
                external_name = Path(str(external.path)).name
                script_object = object_by_file_and_id.get((external_name, path_id))
                if script_object and script_object.type.name == "MonoScript":
                    script = script_object.parse_as_object()
                    image_script = {
                        "class": script.m_ClassName,
                        "namespace": script.m_Namespace,
                        "assembly": script.m_AssemblyName,
                        "source_pointer": {"file_id": file_id, "path_id": path_id},
                    }
                    if script.m_ClassName == "Image" and script.m_Namespace == "UnityEngine.UI":
                        image_data = decode_image(raw)

        if transform is None:
            raise RuntimeError(f"fightbar GameObject {obj.path_id} has no RectTransform")

        instances.append({
            "path_id": obj.path_id,
            "hierarchy": transform_hierarchy(transform),
            "size_delta": vector2(transform.m_SizeDelta),
            "anchored_position": vector2(transform.m_AnchoredPosition),
            "graphic": image_script,
            "serialized_image": image_data,
        })

    preview_path = "Canvas/root/crect0/content/block4/fightbar"
    preview = next((item for item in instances if item["hierarchy"] == preview_path), None)
    if preview is None or preview["graphic"] is None:
        raise RuntimeError("could not resolve the root.gofight Image component")

    canvas_scalers = []
    for obj in environment.objects:
        if obj.assets_file.name != "level0" or obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        file_id, script_path_id = struct.unpack_from("<Iq", raw, 16)
        if file_id <= 0:
            continue
        external_name = Path(str(obj.assets_file.externals[file_id - 1].path)).name
        script_object = object_by_file_and_id.get((external_name, script_path_id))
        if not script_object or script_object.type.name != "MonoScript":
            continue
        script = script_object.parse_as_object()
        if script.m_ClassName != "CanvasScaler" or script.m_Namespace != "UnityEngine.UI":
            continue

        game_object_path_id = struct.unpack_from("<Iq", raw, 0)[1]
        game_object = object_by_file_and_id[("level0", game_object_path_id)].parse_as_object()
        components = {
            component_pointer.component.deref().type.name: component_pointer.component.deref()
            for component_pointer in game_object.m_Component
        }
        if "Canvas" not in components or "RectTransform" not in components:
            raise RuntimeError(f"CanvasScaler {obj.path_id} has no Canvas/RectTransform component")
        canvas = components["Canvas"].parse_as_object()
        canvas_scalers.append({
            "path_id": obj.path_id,
            "hierarchy": transform_hierarchy(components["RectTransform"].parse_as_object()),
            "game_object_name": game_object.m_Name,
            "settings": decode_canvas_scaler(raw),
            "canvas": {
                "enabled": bool(canvas.m_Enabled),
                "render_mode": {0: "ScreenSpaceOverlay", 1: "ScreenSpaceCamera", 2: "WorldSpace"}.get(canvas.m_RenderMode, "unknown"),
                "target_display": canvas.m_TargetDisplay,
                "sorting_order": canvas.m_SortingOrder,
                "pixel_perfect": canvas.m_PixelPerfect,
            },
        })

    main_canvas = next((item for item in canvas_scalers if item["game_object_name"] == "Canvas"), None)
    if main_canvas is None or main_canvas["hierarchy"] != "Canvas":
        raise RuntimeError("could not resolve the root fightbar CanvasScaler")
    scaler = main_canvas["settings"]
    if scaler["ui_scale_mode"]["value"] != 1 or scaler["screen_match_mode"]["value"] != 0 or scaler["match_width_or_height"] != 0:
        raise RuntimeError("root fightbar CanvasScaler no longer uses width-matched screen scaling")

    reference_width = scaler["reference_resolution"][0]
    reference_height = scaler["reference_resolution"][1]
    report = {
        "schema_version": 1,
        "target": {
            "path": str(APP_DATA),
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368 build 4",
            "asset_files": source_hashes,
        },
        "analysis": {
            "source": "UnityPy serialized-object inspection of level0 and globalgamemanagers.assets",
            "preview_fightbar": preview,
            "instances": instances,
            "canvas_scalers": canvas_scalers,
            "fightbar_scale": {
                "canvas_hierarchy": main_canvas["hierarchy"],
                "reference_resolution": [reference_width, reference_height],
                "formula": "screen_width / reference_resolution_width",
                "reference_unit_to_screen_pixel": f"Unity unit × screen_width / {reference_width:g}",
                "fightbar_width_formula": f"{preview['size_delta'][0]:.10g} × screen_width / {reference_width:g}",
                "fightbar_height_formula": f"{preview['size_delta'][1]:g} × screen_width / {reference_width:g}",
                "match_width_or_height": 0,
                "formula_source": "https://github.com/Unity-Technologies/uGUI/blob/main/com.unity.ugui/Documentation~/script-CanvasScaler.md",
                "runtime_screen_width": None,
                "note": "Scale behavior is resolved from the serialized CanvasScaler and Unity uGUI documentation; the original runtime screen resolution and screenshot pixel parity remain unverified.",
            },
            "scope": "Static hierarchy, Image script identity and appearance, RectTransform dimensions, and CanvasScaler settings. The width-based scale formula is resolved; original runtime screen resolution, Image runtime assignment/update, and input/output parity remain unresolved.",
        },
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(payload)
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "instances": len(instances),
        "canvas_scalers": len(canvas_scalers),
        "preview": preview,
        "preview_image": preview["serialized_image"],
        "fightbar_scale": report["analysis"]["fightbar_scale"],
        "source_hashes": source_hashes,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
