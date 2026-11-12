#!/usr/bin/env python3
"""Verify the fresh-start face editor's native callback and vector mappings."""
from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
STARTUP_CLOSURES = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass79_0.txt"
FACE_EDITOR_CLOSURES = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass80_0.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-37-af.json"
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
GLOBAL_ASSETS = APP_DATA / "globalgamemanagers.assets"
LEVEL0 = APP_DATA / "level0"
FACE_GENERATION = PROJECT / "research/evidence/native-person-face-generation-analysis.json"
PALETTE = PROJECT / "research/evidence/native-person-palette-analysis.json"
RENDERING = PROJECT / "research/evidence/native-person-face-rendering-analysis.json"
MAIN = PROJECT / "src/main.mjs"
GAME = PROJECT / "src/game.mjs"
TEST = PROJECT / "test/ui.test.mjs"
OUTPUT = PROJECT / "research/evidence/native-startup-face-editor-analysis.json"

EXPECTED_HASHES = {
    STARTUP_CLOSURES: "7c0dc55e48eb71ab033cf6e1a29c03dc4e19173b1cdf151d90958d556016a183",
    FACE_EDITOR_CLOSURES: "73ff6650c8ef4ac25f2ff33438269672224fe1574b8d7ef41d198fa52b21051b",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    LOCALIZATION: "262068affe6550f5fa885142e581f7be0fa8667bb905f298927dc7dbd5383934",
    LEVEL0: "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_method(source: str, method_number: int) -> str:
    name = f"<startgame>b__{method_number}()"
    matches = list(re.finditer(r"(?m)^Method: .*?$", source))
    for index, match in enumerate(matches):
        if name in match.group(0):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
            return source[match.start():end]
    raise ValueError(f"Missing startgame callback {name}")


def extract_named_method(source: str, method_name: str) -> str:
    matches = list(re.finditer(r"(?m)^Method: .*?$", source))
    for index, match in enumerate(matches):
        if method_name in match.group(0):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
            return source[match.start():end]
    raise ValueError(f"Missing native editor callback {method_name}")


def require_fragments(label: str, block: str, fragments: list[str]) -> None:
    missing = [fragment for fragment in fragments if fragment not in block]
    if missing:
        raise ValueError(f"{label} no longer contains expected evidence: {missing}")


def read_native_slider_configs() -> dict[str, dict[str, object]]:
    if not GLOBAL_ASSETS.is_file() or not LEVEL0.is_file():
        raise FileNotFoundError(f"Expected shipped Unity assets under {APP_DATA}")
    environment = UnityPy.load(str(GLOBAL_ASSETS), str(LEVEL0))
    objects = [obj for obj in environment.objects if obj.assets_file.name == "level0"]
    slider_configs: dict[str, dict[str, object]] = {}
    for category in ("face7", "face9", "face10", "face12"):
        root_obj = next((obj for obj in objects if obj.type.name == "GameObject" and obj.read().m_Name == category), None)
        if root_obj is None:
            raise ValueError(f"Native level0 is missing {category}")
        root = root_obj.read()
        root_transform = next(component.deref().read() for component in root.m_Components
                              if component.deref().type.name == "RectTransform")
        if len(root_transform.m_Children) != 1:
            raise ValueError(f"Native {category} no longer owns exactly one slider")
        slider_transform = root_transform.m_Children[0].deref().read()
        slider_go = slider_transform.m_GameObject.deref().read()
        if slider_go.m_Name != "Slider":
            raise ValueError(f"Native {category} child is {slider_go.m_Name}, not Slider")
        component = next(component.deref() for component in slider_go.m_Components
                         if component.deref().type.name == "MonoBehaviour")
        common_fields = component.read_typetree(check_read=False)
        script_path_id = common_fields["m_Script"]["m_PathID"]
        slider_script = next((obj for obj in environment.objects
                              if obj.type.name == "MonoScript"
                              and obj.assets_file.name == "globalgamemanagers.assets"
                              and obj.path_id == script_path_id), None)
        if slider_script is None or slider_script.read().m_ClassName != "Slider":
            raise ValueError(f"Native {category} component is not UnityEngine.UI.Slider")
        raw = component.get_raw_data()
        if len(raw) != 356:
            raise ValueError(f"Native {category} slider payload length changed: {len(raw)}")
        minimum, maximum, whole_numbers, value = struct.unpack_from("<ffB3xf", raw, 336)
        slider_configs[category] = {
            "game_object_path_id": root_obj.path_id,
            "slider_game_object_path_id": slider_transform.m_GameObject.m_PathID,
            "slider_component_path_id": component.path_id,
            "script": "UnityEngine.UI.Slider",
            "minimum": minimum,
            "maximum": maximum,
            "whole_numbers": bool(whole_numbers),
            "serialized_default": value,
            "position": [round(root_transform.m_AnchoredPosition.x, 4), round(root_transform.m_AnchoredPosition.y, 4)],
            "size": [round(root_transform.m_SizeDelta.x, 4), round(root_transform.m_SizeDelta.y, 4)],
            "slider_position": [round(slider_transform.m_AnchoredPosition.x, 4), round(slider_transform.m_AnchoredPosition.y, 4)],
            "slider_size": [round(slider_transform.m_SizeDelta.x, 4), round(slider_transform.m_SizeDelta.y, 4)],
        }
    expected = {
        "face7": (0.0, 360.0, True, 0.0),
        "face9": (20.0, 200.0, True, 20.0),
        "face10": (20.0, 200.0, True, 20.0),
        "face12": (0.0, 360.0, True, 0.0),
    }
    for key, expected_values in expected.items():
        config = slider_configs[key]
        actual_values = (config["minimum"], config["maximum"], config["whole_numbers"], config["serialized_default"])
        if actual_values != expected_values:
            raise ValueError(f"Native {key} slider configuration changed: {actual_values}")
    return slider_configs


def main() -> None:
    source_key = lambda path: str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)
    hashes = {source_key(path): sha256(path) for path in EXPECTED_HASHES}
    for path, expected in EXPECTED_HASHES.items():
        if hashes[source_key(path)] != expected:
            raise ValueError(f"Hash-pinned source changed: {path}")

    closure_source = STARTUP_CLOSURES.read_text(encoding="utf-8")
    editor_source = FACE_EDITOR_CLOSURES.read_text(encoding="utf-8")
    root_source = ROOT_ISIL.read_text(encoding="utf-8")
    startup_editor = extract_named_method(root_source, "showcreatface()")
    startup_face_initialization = extract_named_method(root_source, "startface()")
    require_fragments("native startup editor slider binding", startup_editor, ["UnityEvent.AddListener", "Call root.startface, X0"])
    if startup_face_initialization.count("Call Material.SetFloat") != 12:
        raise ValueError("Native startface no longer applies four HSV material triplets")
    male = extract_method(closure_source, 1)
    female = extract_method(closure_source, 2)
    editor = extract_method(closure_source, 3)
    for label, block, native_type in (("male", male, 3), ("female", female, 4)):
        require_fragments(label, block, [
            "Call dns.randomface, X0, X1",
            f"MOVZ W0, 0x{native_type:X}",
            "MOVZ W1, 0x0",
            "BL 0xB2BB2C",
            f"MOVZ W9, 0x{native_type:X}",
            "STR W9, [X8 + 0x64]",
            "Call root.showmalebt, X0",
        ])
    require_fragments("change-face callback", editor, ["Call root.showcreatface, X0"])

    native_color_sliders = [
        {"method": "b__16(System.Single v)", "category": "face7", "slot": 16, "array_offset": "0x60", "minimum": 0, "maximum": 360, "material": "hair", "component": "hue", "scale": 1},
        {"method": "b__17(System.Single v)", "category": "face9", "slot": 17, "array_offset": "0x64", "minimum": 20, "maximum": 200, "material": "hair", "component": "saturation", "scale": 100},
        {"method": "b__18(System.Single v)", "category": "face10", "slot": 18, "array_offset": "0x68", "minimum": 20, "maximum": 200, "material": "hair", "component": "value", "scale": 100},
        {"method": "b__21(System.Single v)", "category": "face12", "slot": 19, "array_offset": "0x6C", "minimum": 0, "maximum": 360, "material": "cloth", "component": "hue", "scale": 1},
    ]
    for item in native_color_sliders:
        callback = extract_named_method(editor_source, item["method"])
        require_fragments(item["method"], callback, [
            f"STR W21, [X8 + {item['array_offset']}]",
            "Call Material.SetFloat",
        ])
        if item["scale"] == 100:
            require_fragments(item["method"], callback, ["MOVZ W8, 0x42C80000", "FDIV S0, S0, S1"])
        elif "FDIV S0, S0, S1" in callback:
            raise ValueError(f"Native {item['method']} unexpectedly scales the stored value")

    level0_slider_configs = read_native_slider_configs()

    localized = json.loads(LOCALIZATION.read_text(encoding="utf-8"))
    labels = {
        "face0": "脸型", "face1": "肤色", "face2": "眼睛", "face3": "瞳色",
        "face4": "眉形", "face5": "唇形", "face6": "发型（前）", "face7": "发色",
        "face8": "发型（后）", "face9": "发灰度", "face10": "发亮度",
        "face11": "服装", "face12": "服色",
    }
    for key, value in {"startgame_changefacebt_Text": "修改相貌", **labels}.items():
        if localized.get(key) != value:
            raise ValueError(f"Localized native face label changed: {key}")

    face_generation = json.loads(FACE_GENERATION.read_text(encoding="utf-8"))
    native_table_slots = {
        item["table"]: item["output_index"]
        for item in face_generation["analysis"]["ordered_table_draws"]
    }
    face_slot_mapping = {
        "face0": {"slot": 2, "table": "c_bodyn"},
        "face2": {"slot": 5, "table": "c_eyen"},
        "face4": {"slot": 4, "table": "c_brown"},
        "face5": {"slot": 6, "table": "c_moun"},
        "face6": {"slot": 8, "table": "c_fhairn"},
        "face8": {"slot": 7, "table": "c_bhairn"},
        "face11": {"slot": 9, "table": "c_clothn"},
    }
    for key, mapping in face_slot_mapping.items():
        if native_table_slots.get(mapping["table"]) != mapping["slot"]:
            raise ValueError(f"Native appearance table no longer maps {key} to slot {mapping['slot']}")

    palette = json.loads(PALETTE.read_text(encoding="utf-8"))
    palette_mapping = palette["analysis"]["saved_palette_selection"]["selector_input_sources"]
    expected_color_slots = {"bodycolor": [10, 11, 12], "eyecolor": [13, 14, 15]}
    actual_color_slots = {
        kind: [entry["appearance_vector_slot"] for entry in palette_mapping[kind]]
        for kind in expected_color_slots
    }
    if actual_color_slots != expected_color_slots:
        raise ValueError(f"Native body/eye palette slots changed: {actual_color_slots}")
    if len(palette["analysis"]["bodycolor"]["palette_rows_rgba"]) != 8:
        raise ValueError("Native body palette row count changed")
    if len(palette["analysis"]["eyecolor"]["palette_rows_rgba"]) != 9:
        raise ValueError("Native eye palette row count changed")

    main_source = MAIN.read_text(encoding="utf-8")
    game_source = GAME.read_text(encoding="utf-8")
    test_source = TEST.read_text(encoding="utf-8")
    require_fragments("prototype startup editor", main_source, [
        "NATIVE_START_FACE_SELECTORS",
        "NATIVE_START_FACE_SLIDERS",
        "data-native-start-face-slider",
        "refreshNativeStartFacePortraits",
        "nativePersonAppearanceWithColorPalette(kind, nativeStartAppearance, index)",
        "founderAppearance: [...nativeStartAppearance]",
    ])
    require_fragments("founder appearance persistence", game_source, [
        "options?.founderAppearance",
        "nativeAppearance: founderAppearance",
    ])
    require_fragments("startup editor regression", test_source, [
        "[2, 4, 5, 6, 7, 8, 9]",
        "[16, 17, 18, 19]",
        "all remaining native face-part selectors are retained",
        "native hair hue/grayness/brightness and clothing hue sliders write their exact appearance vector slots",
        "selected native body palette writes its HSV tuple",
    ])

    rendering = json.loads(RENDERING.read_text(encoding="utf-8"))
    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_STARTUP_FACE_EDITOR_13_OF_13_CONTROLS",
        "target": face_generation["target"],
        "evidence": {
            "sources": {
                source_key(STARTUP_CLOSURES): {"sha256": hashes[source_key(STARTUP_CLOSURES)]},
                source_key(FACE_EDITOR_CLOSURES): {"sha256": hashes[source_key(FACE_EDITOR_CLOSURES)]},
                source_key(ROOT_ISIL): {"sha256": hashes[source_key(ROOT_ISIL)]},
                str(LOCALIZATION.relative_to(PROJECT)): {"sha256": hashes[source_key(LOCALIZATION)]},
                source_key(LEVEL0): {"sha256": hashes[source_key(LEVEL0)]},
                "face_generation": "research/evidence/native-person-face-generation-analysis.json",
                "palette": "research/evidence/native-person-palette-analysis.json",
                "rendering": "research/evidence/native-person-face-rendering-analysis.json",
            },
            "unity_slider_reader": {"library": "UnityPy", "version": UnityPy.__version__, "payload_fields_offset": 336},
            "fresh_start_callbacks": {
                "male": {"native_type": 3, "person_sex_field_offset": "0x64", "calls": ["dns.randomface(3, 0)", "root.showmalebt"]},
                "female": {"native_type": 4, "person_sex_field_offset": "0x64", "calls": ["dns.randomface(4, 0)", "root.showmalebt"]},
                "edit_face": "root.startgame callback b__3 calls root.showcreatface",
            },
        },
        "prototype_mapping": {
            "implemented_category_keys": [f"face{index}" for index in range(13)],
            "unimplemented_native_category_keys": [],
            "face_part_vector_slots": face_slot_mapping,
            "palette_vector_slots": expected_color_slots,
            "native_slider_vector_slots": [16, 17, 18, 19],
            "native_color_sliders": [
                {
                    **item,
                    "native_unity_slider": level0_slider_configs[item["category"]],
                    "vector_slot_confidence": "derived-from-ordered-slider-bindings-and-callback-array-writes",
                }
                for item in native_color_sliders
            ],
            "native_slider_value_unit": "integer hue degrees; saturation/brightness are percent divided by 100 for shader input",
            "cloth_saturation_brightness_slots": [20, 21],
            "cloth_saturation_brightness_ui": "no matching startup Slider object or callback found; original generated values are retained",
            "body_palette_rows": 8,
            "eye_palette_rows": 9,
            "native_portrait_renderer": "src/native-person-face-renderer.mjs",
            "founder_save_field": "disciples[0].nativeAppearance",
        },
        "verification": {
            "startup_gender_callback_static_mapping": "PASS",
            "change_face_callback_mapping": "PASS",
            "localized_native_category_labels": "PASS",
            "face_index_tables_and_slots": "PASS",
            "body_eye_palette_vector_slots": "PASS",
            "hair_cloth_slider_ranges_and_ordered_vector_writers": "PASS",
            "startup_slider_input_writes_native_slots": "PASS",
            "startup_slider_input_invokes_preview_refresh": "PASS_STATIC_CALLSITE",
            "prototype_startup_and_save_wiring": "PASS",
            "ui_regression_assertions": "PASS",
        },
        "limitations": [
            "The local startup preview uses a seeded local integer provider; UnityEngine.Random state and seeded initial appearance parity remain unresolved.",
            "The original UI slider-to-callback association is derived from ordered native bindings plus the category objects; the callback's vector offsets and scaling are directly checked.",
            "Original-app interactive new-game save acceptance and rendered pixel parity are not established by this static analysis.",
            "The startup page does not reproduce editing an already-saved disciple, and the cloth saturation/brightness values have no startup controls in the recovered scene.",
            *rendering["browser_model"]["limitations"],
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "implemented_categories": len(report["prototype_mapping"]["implemented_category_keys"]),
                      "remaining_categories": report["prototype_mapping"]["unimplemented_native_category_keys"],
                      "sliders": {key: {"min": value["minimum"], "max": value["maximum"], "default": value["serialized_default"]}
                                  for key, value in level0_slider_configs.items()},
                      "report": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
