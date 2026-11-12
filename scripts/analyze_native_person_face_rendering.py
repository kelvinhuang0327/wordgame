#!/usr/bin/env python3
"""Pin the native face layer map, sprite families, and prefab depth order."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import UnityPy

from decode_native_retarspeed_literals import read_literal
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    macho_segments,
)

PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/faceCamera_NestedType__creatface_d__46.txt"
FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/faceCamera.cs"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
STARTING_ROSTER = PROJECT / "research/evidence/native-starting-roster-analysis.json"
GENERATION = PROJECT / "research/evidence/native-person-face-generation-analysis.json"
ASSET_EVIDENCE = PROJECT / "research/evidence/recreation-assets.json"
OUTPUT = PROJECT / "research/evidence/native-person-face-rendering-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-face-rendering-disassembly.txt"
RGBMA_ANALYSIS = PROJECT / "research/evidence/native-person-rgbma-shader-analysis.json"
PALETTE_ANALYSIS = PROJECT / "research/evidence/native-person-palette-analysis.json"
SAVE_FORMAT_ANALYSIS = PROJECT / "research/evidence/native-save-format-analysis.json"

EXPECTED_ISIL_SHA256 = "041c7b38b213f924e75afe7128a16667443407b5d0ce267691a545599014e47a"
EXPECTED_FIELDS_SHA256 = "9182873d388f79a954b9ef2094ed4bfa983db4493a22cf8a554e7a7aaf759867"
EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_PERSON_FIELDS_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
LAYER_LITERAL_SITES = {
    "atlas_prefix": (0x00B39BD8, 8, "body/c"),
    "child_family_prefix": (0x00B39EBC, 8, "c"),
    "separator": (0x00B39EC8, 8, "_"),
    "body": (0x00B39C70, 8, "body"),
    "ear": (0x00B39CE8, 24, "ear"),
    "brow": (0x00B3A674, 8, "brow"),
    "mouth": (0x00B3A76C, 8, "mou"),
    "eye": (0x00B3A87C, 8, "eye"),
    "eye_detail": (0x00B3A96C, 8, "eyeb"),
    "front_hair": (0x00B3AAA4, 8, "fhair"),
    "back_hair": (0x00B3AC7C, 8, "bhair"),
    "cloth": (0x00B3AF2C, 8, "cloth"),
    "tattoo0": (0x00B3ADB8, 8, "tattoo0"),
    "tattoo5": (0x00B3ADE8, 8, "tattoo5"),
}
EXPECTED_FIELD_OFFSETS = {
    "bodym": "0x20", "eyem": "0x28", "hairm": "0x30", "clothm": "0x38", "normalm": "0x40",
    "bodyRenderer": "0x50", "earRenderer": "0x58", "earBackRenderer": "0x60",
    "backHairRenderer": "0x68", "frontHairRenderer": "0x70", "browRenderer": "0x78",
    "mouthRenderer": "0x80", "eyeRenderer": "0x88", "eyeBaseRenderer": "0x90", "clothRenderer": "0x98",
    "tattooRenderer": "0xa0", "tattooBackRenderer": "0xa8",
}
EXPECTED_PREFAB_DEPTHS = {
    "body": 9.0,
    "tattoo": 8.5,
    "bhair": 8.0,
    "ear": 7.0,
    "ear_1": 6.57,
    "cloth": 6.0,
    "brow": 5.0,
    "eye": 4.0,
    "eyeb": 3.0,
    "mou": 2.0,
    "fhair": 1.0,
    "tattoo0": 0.5,
}
EXPECTED_PREFAB_TRANSFORM = {
    "position_xy": [0.0, 0.0],
    "rotation_xyzw": [0.0, 0.0, 0.0, 1.0],
    "scale_xyz": [1.0, 1.0, 1.0],
}
EXPECTED_COROUTINE_FIELDS = {"elm": "0x28", "age": "0x30", "fami": "0x34"}
TATTOO_SPRITES = ("c3_tattoo0", "c3_tattoo5", "c4_tattoo0", "c4_tattoo5")
TABLE_TO_PART = {
    "c_bodyn": "body", "c_bhairn": "bhair", "c_fhairn": "fhair", "c_clothn": "cloth",
    "c_brown": "brow", "c_eyen": "eye", "c_moun": "mou",
}


def digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def rounded_transform_value(value: float) -> float:
    value = float(value)
    if abs(value) < 0.00005:
        return 0.0
    return round(value, 4)


def check_sources() -> tuple[bytes, bytes, str, str]:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    isil = ISIL.read_bytes()
    fields = FIELDS.read_bytes()
    expected = {
        "UnityFramework": (digest(binary), EXPECTED_UNITY_SHA256),
        "global-metadata.dat": (digest(metadata), EXPECTED_METADATA_SHA256),
        "faceCamera.creatface ISIL": (digest(isil), EXPECTED_ISIL_SHA256),
        "faceCamera Cpp2IL fields": (digest(fields), EXPECTED_FIELDS_SHA256),
    }
    for name, (actual, required) in expected.items():
        if actual != required:
            raise ValueError(f"{name} SHA-256 mismatch: expected {required}, got {actual}")
    return binary, metadata, digest(isil), digest(fields)


def verify_palette_vector_mapping(palette_analysis: dict, target: dict) -> dict:
    """Check the native creator palette tuples against their 22-slot writers."""
    if any(palette_analysis["target"].get(key) != target.get(key) for key in (
        "bundle_id", "version", "build", "architecture", "unityframework_sha256", "metadata_sha256",
    )):
        raise ValueError("native palette analysis and face rendering evidence target different builds")

    saved = palette_analysis["analysis"]["saved_palette_selection"]
    inputs = saved["selector_input_sources"]
    writers = saved["vector_palette_writers"]
    expected_slots = {"bodycolor": [10, 11, 12], "eyecolor": [13, 14, 15]}
    verified = {}
    for color, slots in expected_slots.items():
        input_slots = [item["appearance_vector_slot"] for item in inputs[color]]
        callbacks = writers[color]
        callback_slots = [[item["appearance_vector_slot"] for item in callback["writes"]] for callback in callbacks]
        if input_slots != slots or len(callbacks) != 2 or any(written != slots for written in callback_slots):
            raise ValueError(f"native {color} selector vector slots or callback writers changed")
        verified[color] = {
            "appearance_vector_slots": slots,
            "selector_count": len(palette_analysis["analysis"][color]["selector_rows"]),
            "writer_callbacks": [callback["method"] for callback in callbacks],
        }

    if inputs["array_data_offset"] != "0x20" or inputs["array_element_size"] != 4:
        raise ValueError("native palette selector slots no longer match IL2CPP array layout")
    return verified


def recover_literals(binary: bytes, metadata: bytes) -> list[dict]:
    segments = macho_segments(binary)
    values = []
    for name, (adrp_pc, register, expected_value) in LAYER_LITERAL_SITES.items():
        target = add_target(binary, adrp_pc + 4, register, adrp_target(binary, adrp_pc, register))
        literal = read_literal(binary, metadata, target, segments)
        if literal["value"] != expected_value:
            raise ValueError(f"{name} literal mismatch: expected {expected_value!r}, got {literal['value']!r}")
        values.append({"name": name, "adrp_va": hex(adrp_pc), "storage_va": hex(target), **literal})
    return values


def parse_native_fields(source: str) -> dict[str, str]:
    fields = {}
    for name in EXPECTED_FIELD_OFFSETS:
        match = re.search(rf"\b{re.escape(name)}; //Field offset: (0x[0-9A-Fa-f]+)", source)
        if not match:
            raise ValueError(f"Cpp2IL faceCamera fields do not include {name}")
        fields[name] = match.group(1).lower()
        if fields[name] != EXPECTED_FIELD_OFFSETS[name]:
            raise ValueError(f"{name} field moved: expected {EXPECTED_FIELD_OFFSETS[name]}, got {fields[name]}")
    return fields


def parse_coroutine_fields(source: str) -> dict[str, str]:
    fields = {}
    for name, expected in EXPECTED_COROUTINE_FIELDS.items():
        match = re.search(rf"\b{re.escape(name)}; //Field offset: (0x[0-9A-Fa-f]+)", source)
        if not match:
            raise ValueError(f"Cpp2IL faceCamera coroutine fields do not include {name}")
        fields[name] = match.group(1).lower()
        if fields[name] != expected:
            raise ValueError(f"faceCamera coroutine {name} field moved: expected {expected}, got {fields[name]}")
    return fields


def verify_tattoo_route(isil: str) -> dict:
    required_fragments = (
        "0x00B39BA8 LDR W9, [X19 + 0x30]",
        "0x00B39BB0 CMP W9, 0xE",
        "0x00B3AA28 MOV X23, X19",
        "0x00B3AA2C LDR W8, [X23 + 0x34]!",
        "0x00B3AD78 LDR W8, [X23]",
        "0x00B3AD7C CMP W8, 0x6",
        "0x00B3AD84 CMP W8, 0xA",
        "0x00B3AD8C CMP W8, 0x7",
        "0x00B3ADB8 ADRP X8, 0x1336000",
        "0x00B3ADC4 LDR X0, [X20 + 0xA8]",
        "0x00B3ADE8 ADRP X8, 0x1336000",
    )
    missing = [fragment for fragment in required_fragments if fragment not in isil]
    if missing:
        raise ValueError(f"faceCamera tattoo route evidence changed: missing {missing}")
    return {
        "age_field_offset": EXPECTED_COROUTINE_FIELDS["age"],
        "fami_field_offset": EXPECTED_COROUTINE_FIELDS["fami"],
        "adult_gate": "age > 14; ages 0..14 branch before the selector-driven adult sprite route",
        "renderer_fields": {"fami_7": "tattooRenderer@0xa0", "fami_6": "tattooBackRenderer@0xa8"},
        "routes": [
            {"fami": 7, "appearance_vector_slot": 1, "sprite_suffix": "tattoo0", "game_object": "tattoo", "position_z": 8.5, "material": "Sprites-Default"},
            {"fami": 6, "appearance_vector_slot": 1, "sprite_suffix": "tattoo5", "game_object": "tattoo0", "position_z": 0.5, "material": "rgbma", "rgbma_parameters": {"_Hue": 0.0, "_Sat": 1.0, "_Val": 1.0}},
        ],
        "other_fami_values": "Both tattoo renderers are disabled before the family selector; values other than 6 and 7 do not enable a tattoo in this block.",
        "sprite_frames": [192, 192],
    }


def verify_person_portrait_routes(root_isil: str, person_fields_source: str, starting_roster: dict) -> dict:
    source_hashes = starting_roster.get("source_hashes", {})
    if source_hashes.get("root_isil") != EXPECTED_ROOT_ISIL_SHA256:
        raise ValueError("native starting-roster evidence does not pin the expected root ISIL build")
    if source_hashes.get("person_layout") != EXPECTED_PERSON_FIELDS_SHA256:
        raise ValueError("native starting-roster evidence does not pin the expected person field layout")
    person_fami = re.search(r"\b_fami; //Field offset: (0x[0-9A-Fa-f]+)", person_fields_source)
    if not person_fami or person_fami.group(1).lower() != "0x94":
        raise ValueError("native person._fami field is missing or moved")

    routes = (
        ("showface", "System.Void showface(UnityEngine.Transform t0, System.Int32 p0n)", "X22"),
        ("showinfo", "System.Void showinfo(System.Int32 num, System.Int32 type = 0)", "X8"),
        ("showtempperson", "System.Void showtempperson(System.Int32 p0n)", "X20"),
    )
    verified_routes = []
    for name, signature, receiver in routes:
        header = f"Method: {signature}"
        start = root_isil.find(header)
        if start < 0:
            raise ValueError(f"hash-pinned root ISIL does not contain {name}")
        end = root_isil.find("\nMethod: ", start + len(header))
        body = root_isil[start:] if end < 0 else root_isil[start:end]
        family_load = f"Move W4, [{receiver}+148]"
        call = "Call faceCamera.addface, X0, X1, X2, X3, X4"
        if family_load not in body or call not in body or body.index(family_load) > body.index(call):
            raise ValueError(f"root.{name} no longer passes person._fami to faceCamera.addface")
        verified_routes.append({
            "method": f"root.{name}",
            "fami_source_field": "person._fami",
            "person_field_offset": "0x94",
            "il_instruction": family_load,
            "callee": "faceCamera.addface(Int32[], age, Image, fami)",
        })
    return {
        "root_isil_sha256": EXPECTED_ROOT_ISIL_SHA256,
        "person_fields_sha256": EXPECTED_PERSON_FIELDS_SHA256,
        "verified_routes": verified_routes,
        "interpretation": "Native roster (showface), selected-person detail (showinfo), and temporary-person (showtempperson) renderers pass the saved person._fami field into faceCamera.addface; the browser must forward fami on equivalent person portraits.",
    }


def face_limits(generation: dict) -> dict[str, dict[str, int]]:
    tables = generation["analysis"]["tables"]
    result = {}
    for family, type_index in (("c1", 0), ("c2", 1), ("c3", 0), ("c4", 1)):
        part_limits = {}
        for part in ("body", "ear", "brow", "eye", "eyeb", "mou", "bhair", "fhair", "cloth"):
            if family in {"c1", "c2"} or part == "ear":
                part_limits[part] = 0
            else:
                table = "c_eyen" if part == "eyeb" else next(
                    name for name, mapped_part in TABLE_TO_PART.items() if mapped_part == part
                )
                part_limits[part] = tables[table]["values_by_type_3_then_4"][type_index]
        result[family] = part_limits
    return result


def prefab_layers(environment) -> list[dict]:
    game_objects = [obj for obj in environment.objects if obj.type.name == "GameObject"]
    roots = []
    for obj in game_objects:
        try:
            game_object = obj.parse_as_object()
            if game_object.m_Name == "faceCamera":
                roots.append(game_object)
        except Exception:
            continue
    if len(roots) != 1:
        raise ValueError(f"expected one faceCamera prefab root, found {len(roots)}")

    records = []
    transform_ptr = next((ptr for ptr in roots[0].m_Components if type(ptr.read()).__name__ == "Transform"), None)
    if transform_ptr is None:
        raise ValueError("faceCamera prefab root has no Transform")
    transform = transform_ptr.read()
    for child_ptr in transform.m_Children:
        child_transform = child_ptr.read()
        child_game_object = child_transform.m_GameObject.read()
        child_components = [ptr.read() for ptr in child_game_object.m_Components]
        renderers = [component for component in child_components if type(component).__name__ == "SpriteRenderer"]
        if not renderers:
            continue
        renderer = renderers[0]
        position = child_transform.m_LocalPosition
        rotation = child_transform.m_LocalRotation
        scale = child_transform.m_LocalScale
        materials = []
        rgbma_parameters = None
        for pointer in renderer.m_Materials:
            try:
                material = pointer.read()
                materials.append(material.m_Name)
                if material.m_Name == "rgbma":
                    saved_floats = dict(material.m_SavedProperties.m_Floats)
                    rgbma_parameters = {name: float(saved_floats[name]) for name in ("_Hue", "_Sat", "_Val")}
            except Exception:
                materials.append("unresolved")
        sprite = renderer.m_Sprite.read() if renderer.m_Sprite else None
        record = {
            "game_object": child_game_object.m_Name,
            "local_position_xyz": [rounded_transform_value(value) for value in (position.x, position.y, position.z)],
            "local_rotation_xyzw": [rounded_transform_value(value) for value in (rotation.x, rotation.y, rotation.z, rotation.w)],
            "local_scale_xyz": [rounded_transform_value(value) for value in (scale.x, scale.y, scale.z)],
            "position_z": round(float(position.z), 3),
            "sorting_order": int(renderer.m_SortingOrder),
            "sorting_layer_id": int(renderer.m_SortingLayerID),
            "renderer_enabled": bool(renderer.m_Enabled),
            "default_sprite": sprite.m_Name if sprite else None,
            "default_materials": materials,
            "default_rgbma_parameters": rgbma_parameters,
        }
        records.append(record)
    observed = {entry["game_object"]: entry["position_z"] for entry in records}
    for name, depth in EXPECTED_PREFAB_DEPTHS.items():
        if observed.get(name) != depth:
            raise ValueError(f"faceCamera prefab {name} depth mismatch: expected {depth}, got {observed.get(name)}")
    for record in records:
        observed_transform = {
            "position_xy": record["local_position_xyz"][:2],
            "rotation_xyzw": record["local_rotation_xyzw"],
            "scale_xyz": record["local_scale_xyz"],
        }
        if observed_transform != EXPECTED_PREFAB_TRANSFORM:
            raise ValueError(
                f"faceCamera prefab {record['game_object']} transform changed: "
                f"expected {EXPECTED_PREFAB_TRANSFORM}, got {observed_transform}"
            )
    return records


def main() -> None:
    binary, metadata, isil_sha, fields_sha = check_sources()
    literals = recover_literals(binary, metadata)
    native_fields = parse_native_fields(FIELDS.read_text())
    coroutine_fields = parse_coroutine_fields(FIELDS.read_text())
    tattoo_route = verify_tattoo_route(ISIL.read_text())
    root_isil_bytes = ROOT_ISIL.read_bytes()
    person_fields_bytes = PERSON_FIELDS.read_bytes()
    if digest(root_isil_bytes) != EXPECTED_ROOT_ISIL_SHA256:
        raise ValueError("root ISIL SHA-256 mismatch while verifying the person portrait family routes")
    if digest(person_fields_bytes) != EXPECTED_PERSON_FIELDS_SHA256:
        raise ValueError("person Cpp2IL fields SHA-256 mismatch while verifying the family field offset")
    person_portrait_routes = verify_person_portrait_routes(
        root_isil_bytes.decode(), person_fields_bytes.decode(), json.loads(STARTING_ROSTER.read_text()),
    )
    generation = json.loads(GENERATION.read_text())
    palette_analysis = json.loads(PALETTE_ANALYSIS.read_text())
    palette_vector_mapping = verify_palette_vector_mapping(palette_analysis, generation["target"])
    save_format = json.loads(SAVE_FORMAT_ANALYSIS.read_text())
    vector_result = generation["analysis"]["result_vector"]
    if vector_result["native_type"] != "Int32[22]" or vector_result["output_count"] != 22 or vector_result["pid_index"] != 0:
        raise ValueError("native appearance generation no longer places person ID in slot 0 of Int32[22]")
    if save_format["target"]["unityframework_sha256"] != generation["target"]["unityframework_sha256"]:
        raise ValueError("native save format and appearance generation evidence target different UnityFramework builds")
    if "JsonUtility {re:[...]} envelope" not in save_format["confirmed_format"]["observed_plaintext_layouts"]:
        raise ValueError("native save parser no longer verifies the JsonUtility re-array envelope")
    selector_inputs = palette_analysis["analysis"]["saved_palette_selection"]["selector_input_sources"]
    if selector_inputs["source_dictionary"] != "dns.personsface":
        raise ValueError("native creator no longer reads per-person appearance vectors from dns.personsface")
    saved_appearance_mapping = {
        "native_save_table": "persons_face",
        "record_payload_field": "re",
        "vector_type": "Int32[22]",
        "person_id_vector_slot": vector_result["pid_index"],
        "runtime_lookup_dictionary": "dns.personsface",
        "runtime_lookup_field_offset": selector_inputs["source_dictionary_field_offset"],
        "join_rule": "Match the saved vector's slot 0 to person.id; skip malformed or ambiguous vectors.",
    }
    limits = face_limits(generation)
    asset_hashes = {
        name: digest((APP_DATA / name).read_bytes())
        for name in ("resources.assets", "sharedassets0.assets")
    }
    unitypy = UnityPy.load(str(APP_DATA / "resources.assets"), str(APP_DATA / "sharedassets0.assets"))
    sprites = {}
    for obj in unitypy.objects:
        if obj.type.name == "Sprite":
            try:
                sprite = obj.parse_as_object()
                sprites.setdefault(sprite.m_Name, obj)
            except Exception:
                continue
    required = {
        f"{family}_{part}{index}"
        for family, parts in limits.items()
        for part, maximum in parts.items()
        for index in range(maximum + 1)
    }
    missing = sorted(required - set(sprites))
    if missing:
        raise ValueError(f"native face sprites missing from source assets: {missing}")
    source_dimensions = {}
    for name in sorted(required):
        sprite = sprites[name].parse_as_object()
        source_dimensions[name] = [round(sprite.m_Rect.width), round(sprite.m_Rect.height)]
        if source_dimensions[name] != [192, 192]:
            raise ValueError(f"unexpected native face frame size for {name}: {source_dimensions[name]}")
    missing_tattoos = sorted(set(TATTOO_SPRITES) - set(sprites))
    if missing_tattoos:
        raise ValueError(f"native tattoo sprites missing from source assets: {missing_tattoos}")
    tattoo_source_dimensions = {}
    for name in TATTOO_SPRITES:
        sprite = sprites[name].parse_as_object()
        tattoo_source_dimensions[name] = [round(sprite.m_Rect.width), round(sprite.m_Rect.height)]
        if tattoo_source_dimensions[name] != [192, 192]:
            raise ValueError(f"unexpected native tattoo frame size for {name}: {tattoo_source_dimensions[name]}")
    face_geometry_names = sorted(required | set(TATTOO_SPRITES))
    source_geometry = {}
    for name in face_geometry_names:
        sprite = sprites[name].parse_as_object()
        geometry = {
            "source_frame": [round(sprite.m_Rect.width), round(sprite.m_Rect.height)],
            "pivot": [round(float(sprite.m_Pivot.x), 5), round(float(sprite.m_Pivot.y), 5)],
            "pixels_per_unit": round(float(sprite.m_PixelsToUnits), 5),
        }
        if geometry != {"source_frame": [192, 192], "pivot": [0.5, 0.5], "pixels_per_unit": 100.0}:
            raise ValueError(f"native face sprite geometry changed for {name}: {geometry}")
        source_geometry[name] = geometry

    layers = prefab_layers(unitypy)
    default_cloth = next((layer for layer in layers if layer["game_object"] == "cloth"), None)
    if default_cloth is None or not default_cloth["renderer_enabled"]:
        raise ValueError("faceCamera prefab cloth renderer is missing or disabled")
    if default_cloth["default_sprite"] != "c4_cloth8":
        raise ValueError(f"faceCamera prefab default cloth sprite changed: {default_cloth['default_sprite']!r}")
    if default_cloth["default_rgbma_parameters"] != {"_Hue": 0.0, "_Sat": 1.0, "_Val": 1.0}:
        raise ValueError(f"faceCamera prefab default cloth material parameters changed: {default_cloth['default_rgbma_parameters']!r}")
    rgbma_analysis = json.loads(RGBMA_ANALYSIS.read_text())
    if rgbma_analysis["sources"]["sharedassets0_assets_sha256"] != asset_hashes["sharedassets0.assets"]:
        raise ValueError("rgbma shader analysis and face-rendering evidence target different Unity asset bytes")
    manifest = json.loads(ASSET_EVIDENCE.read_text())["native_face_layers"]
    exported_hashes = {name: asset["sha256"] for name, asset in manifest["assets"].items()}
    if set(exported_hashes) != required:
        raise ValueError("exported face sprite manifest does not cover the complete native selector index range")
    tattoo_manifest = manifest["tattoo_layers"]
    tattoo_exports = tattoo_manifest["assets"]
    if set(tattoo_exports) != set(TATTOO_SPRITES) or tattoo_manifest["expected_count"] != 4 or tattoo_manifest["exported_count"] != 4:
        raise ValueError("exported tattoo manifest does not cover all four native face tattoo sprites")
    if tattoo_manifest["missing"] or any(item["source_frame"] != [192, 192] for item in tattoo_exports.values()):
        raise ValueError("exported tattoo manifest reports missing or unexpected source frames")
    for name, geometry in source_geometry.items():
        exported = manifest["assets"].get(name) or tattoo_exports.get(name)
        if exported is None or any(exported.get(key) != value for key, value in geometry.items()):
            raise ValueError(f"exported sprite geometry does not match the Unity source for {name}")
    if any(manifest["source_analysis_target"][key] != generation["target"][key]
           for key in ("bundle_id", "version", "build", "architecture", "unityframework_sha256", "metadata_sha256")):
        raise ValueError("face sprite manifest and appearance generation evidence target different builds")

    result = {
        "schema_version": 1,
        "target": generation["target"],
        "sources": {
            "UnityFramework_sha256": EXPECTED_UNITY_SHA256,
            "global_metadata_sha256": EXPECTED_METADATA_SHA256,
            "Cpp2IL_ISIL_sha256": isil_sha,
            "Cpp2IL_faceCamera_fields_sha256": fields_sha,
            "Cpp2IL_root_ISIL_sha256": EXPECTED_ROOT_ISIL_SHA256,
            "Cpp2IL_person_fields_sha256": EXPECTED_PERSON_FIELDS_SHA256,
            "resources_assets_sha256": asset_hashes["resources.assets"],
            "sharedassets0_assets_sha256": asset_hashes["sharedassets0.assets"],
            "appearance_generation_analysis": str(GENERATION.relative_to(PROJECT)),
            "native_person_palette_analysis": str(PALETTE_ANALYSIS.relative_to(PROJECT)),
            "native_save_format_analysis": str(SAVE_FORMAT_ANALYSIS.relative_to(PROJECT)),
            "export_manifest": str(ASSET_EVIDENCE.relative_to(PROJECT)),
        },
        "native_face_camera_fields": native_fields,
        "native_face_camera_coroutine_fields": coroutine_fields,
        "native_person_portrait_fami_routes": person_portrait_routes,
        "raw_string_literal_references": literals,
        "selector_index_limits_by_family": limits,
        "sprite_assets": {
            "expected_count": len(required),
            "exported_count": len(exported_hashes),
            "missing": missing,
            "frame_size": [192, 192],
            "source_frame_dimensions": source_dimensions,
            "export_sha256": exported_hashes,
        },
        "face_sprite_geometry": {
            "sprite_count": len(source_geometry),
            "source_frame": [192, 192],
            "pivot": [0.5, 0.5],
            "pixels_per_unit": 100.0,
            "export_manifest_matches_source": True,
        },
        "face_camera_prefab_layers": layers,
        "native_tattoo_route": tattoo_route,
        "tattoo_sprite_assets": {
            "expected_count": len(TATTOO_SPRITES),
            "exported_count": len(tattoo_exports),
            "missing": missing_tattoos,
            "frame_size": [192, 192],
            "source_frame_dimensions": tattoo_source_dimensions,
            "export_sha256": {name: item["sha256"] for name, item in tattoo_exports.items()},
        },
        "face_camera_prefab_cloth_default": {
            "game_object": default_cloth["game_object"],
            "renderer_enabled": default_cloth["renderer_enabled"],
            "sprite": default_cloth["default_sprite"],
            "material": default_cloth["default_materials"][0],
            "rgbma_parameters": default_cloth["default_rgbma_parameters"],
            "interpretation": "The shipped prefab begins with an enabled cloth renderer, c4_cloth8, and neutral RGBMA parameters. The slot-9 sentinel branch does not clear or disable this renderer; earlier/runtime overrides and final rendered pixels still require comparison.",
        },
        "browser_model": {
            "layer_stack_back_to_front": ["body", "fami-7 tattoo", "back-hair", "ear", "ear-back", "cloth", "brow", "eye", "eye-detail", "mouth", "front-hair", "fami-6 tattoo"],
            "child_route": "c1/c2 families with selector index 0 at age <= 14",
            "adult_route": "c3/c4 family and native vector indices at age >= 15",
            "color_inputs": "four HSV triplets from native vector slots are bound to the exact native _Hue/_Sat/_Val Material.SetFloat string properties; raw ARM64 and IL2CPP StringLiteral analysis verifies all 12 callsites and their integer scaling, while the color transform is algebraically derived from the bundled Metal fragment shader",
            "rgbma_shader_analysis": str(RGBMA_ANALYSIS.relative_to(PROJECT)),
            "palette_selector_vector_mapping": {
                "analysis": str(PALETTE_ANALYSIS.relative_to(PROJECT)),
                "body_and_eye": palette_vector_mapping,
                "preview_behavior": "The creator palette page applies selected native body/eye selector rows to a copied 22-slot vector for preview; it does not persist the edited vector to a disciple.",
            },
            "saved_person_appearance_import": saved_appearance_mapping,
            "limitations": [
                "The matrix preserves the recovered shader algebra but not intermediate GPU half-float rounding; Unity color-space transfer and original-app rendered pixels are not compared.",
                "The exact native _Hue/_Sat/_Val parameters, vector slots, scaling, and string-overload call targets are statically verified; controlled original-app pixel parity is not available.",
                "person.facekey/facevalue list semantics remain unmapped; the 22-slot appearance vector is stored separately in persons_face and joined by its slot-0 person ID. Palette preview edits are temporary copies and do not persist to a disciple.",
                "Tattoo selection, sprite layers, and prefab child x/y, rotation, and scale are statically mapped; portrait-cache behavior and controlled original-app screenshots remain unverified.",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")

    disassembly_lines = [
        "Source: faceCamera+<creatface>d__46::MoveNext, hash-pinned Cpp2IL ISIL.",
        f"UnityFramework SHA-256: {EXPECTED_UNITY_SHA256}",
        f"global-metadata.dat SHA-256: {EXPECTED_METADATA_SHA256}",
        f"ISIL SHA-256: {isil_sha}",
        f"Cpp2IL field source SHA-256: {fields_sha}",
        "Native appearance save join: persons_face record.re is Int32[22]; slot 0 is person.id; runtime lookup is dns.personsface Dictionary<Int32, Int32[]> at +0x40.",
        "The face renderer keeps shader material values from the saved vector and uses the observed fixed ear0 sprite route.",
        f"Verified face sprite geometry: {len(source_geometry)} sprites use 192x192 source frames, pivot (0.5, 0.5), and 100 pixels per unit; export manifest matches the Unity objects.",
        "Tattoo route: coroutine age +0x30 gates out age <= 14; adult fami +0x34 selects fami=7 -> tattooRenderer (+0xA0), literal tattoo0 and prefab child tattoo z=8.5, or fami=6 -> tattooBackRenderer (+0xA8), literal tattoo5 and prefab child tattoo0 z=0.5. Both renderers are disabled before these branches.",
        "",
        "Raw ARM64 ADRP/ADD references resolved through IL2CPP metadata string-literal handles:",
    ]
    disassembly_lines.extend(
        f"  {item['adrp_va']} -> {item['storage_va']} = {item['value']!r}"
        for item in literals
    )
    disassembly_lines.extend([
        "",
        "Verified faceCamera renderer fields (Cpp2IL offsets):",
        *[f"  {name}: {offset}" for name, offset in native_fields.items()],
        "",
        "Verified faceCamera prefab child transforms, renderer depths, and defaults:",
        *[f"  {item['game_object']}: position={item['local_position_xyz']}, rotation={item['local_rotation_xyzw']}, scale={item['local_scale_xyz']}, sortingOrder={item['sorting_order']}, enabled={item['renderer_enabled']}, sprite={item['default_sprite']}, material={','.join(item['default_materials'])}, rgbma={item['default_rgbma_parameters']}"
          for item in layers],
        "",
        "Verified tattoo branch literals and full-frame exports:",
        *[f"  fami={route['fami']} -> {route['sprite_suffix']} ({route['game_object']} z={route['position_z']}); assets={','.join(name for name in TATTOO_SPRITES if name.endswith(route['sprite_suffix']))}"
          for route in tattoo_route["routes"]],
        "",
        "Verified native person portrait callers pass person._fami (field +0x94):",
        *[f"  {route['method']}: {route['il_instruction']} -> {route['callee']}"
          for route in person_portrait_routes["verified_routes"]],
    ])
    DISASSEMBLY_OUTPUT.write_text("\n".join(disassembly_lines) + "\n")
    print(json.dumps({"face_sprites": len(required), "tattoo_sprites": len(tattoo_exports), "sprite_geometry_count": len(source_geometry), "person_portrait_fami_routes": len(person_portrait_routes["verified_routes"]), "prefab_layers": len(layers), "literal_strings": len(literals), "evidence": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
