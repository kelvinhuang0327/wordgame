#!/usr/bin/env python3
"""Export a small, documented set of local recreation assets from 建立门派.app."""

import hashlib
import json
from pathlib import Path

import UnityPy
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
OUTPUT = PROJECT / "public/assets"
EVIDENCE = PROJECT / "research/evidence/recreation-assets.json"
FACE_ANALYSIS = PROJECT / "research/evidence/native-person-face-generation-analysis.json"

# Unity object names are source identifiers from the installed app. The logo and
# background retain their original pixels; character parts remain layered PNGs.
ASSETS = {
    "bg": "sect-background.png",
    "logo": "title-screen.png",
    "bt": "button-frame.png",
    "tabbt0": "tab-inactive.png",
    "tabbt1": "tab-active.png",
    "playbt0": "play-button-inactive.png",
    "playbt1": "play-button-active.png",
    "list": "list-frame.png",
    "arrowl": "arrow-left.png",
    "arrowr": "arrow-right.png",
    "drug": "pill-icon.png",
    "line": "divider-horizontal.png",
    "vline": "divider-vertical.png",
    "helpbt": "help-button.png",
    "c1_body0": "avatar-body.png",
    "c1_cloth0": "avatar-robe-blue.png",
    "c2_cloth0": "avatar-robe-rose.png",
    "c3_cloth0": "avatar-robe-green.png",
    "c1_ear0": "avatar-ears.png",
    "c1_fhair0": "avatar-hair-front.png",
    "c1_bhair0": "avatar-hair-back.png",
    "c1_eye0": "avatar-eyes.png",
    "c1_eyeb0": "avatar-pupils.png",
    "c1_brow0": "avatar-brows.png",
    "c1_mou0": "avatar-mouth.png",
}

AVATARS = {
    "blue": "c1",
    "rose": "c2",
    "green": "c3",
}
AVATAR_LAYERS = (
    "bhair0", "body0", "ear0", "eye0", "eyeb0", "brow0", "mou0", "cloth0", "fhair0",
)

FACE_SPRITE_TABLE = {
    "body": "c_bodyn",
    "ear": None,
    "brow": "c_brown",
    "eye": "c_eyen",
    "eyeb": "c_eyen",
    "mou": "c_moun",
    "bhair": "c_bhairn",
    "fhair": "c_fhairn",
    "cloth": "c_clothn",
}
TATTOO_SPRITES = ("c3_tattoo0", "c3_tattoo5", "c4_tattoo0", "c4_tattoo5")


def source_hashes() -> dict[str, str]:
    return {
        name: hashlib.sha256((APP_DATA / name).read_bytes()).hexdigest()
        for name in ("resources.assets", "sharedassets0.assets")
    }


def face_index_limits() -> dict[str, dict[str, int]]:
    analysis = json.loads(FACE_ANALYSIS.read_text())
    tables = analysis["analysis"]["tables"]
    result = {}
    for family, type_index in (("c1", 0), ("c2", 1), ("c3", 0), ("c4", 1)):
        limits = {}
        for part, table_name in FACE_SPRITE_TABLE.items():
            limits[part] = 0 if table_name is None or family in {"c1", "c2"} else tables[table_name]["values_by_type_3_then_4"][type_index]
        result[family] = limits
    return result


def compose_full_sprite(sprite, frame_size: tuple[int, int]) -> Image.Image:
    width, height = frame_size
    image = sprite.image.convert("RGBA")
    offset = sprite.m_RD.textureRectOffset
    x = round(offset.x)
    y = round(height - offset.y - image.height)
    canvas = Image.new("RGBA", frame_size)
    canvas.alpha_composite(image, (x, y))
    return canvas


def face_sprite_geometry(sprite, name: str) -> dict:
    pivot = [round(float(sprite.m_Pivot.x), 5), round(float(sprite.m_Pivot.y), 5)]
    pixels_per_unit = round(float(sprite.m_PixelsToUnits), 5)
    if pivot != [0.5, 0.5] or pixels_per_unit != 100:
        raise SystemExit(
            f"Unexpected native face sprite geometry for {name}: "
            f"pivot={pivot}, pixels_per_unit={pixels_per_unit}"
        )
    return {"pivot": pivot, "pixels_per_unit": pixels_per_unit}


def main() -> None:
    if not APP_DATA.is_dir():
        raise SystemExit(f"App data not found: {APP_DATA}")

    input_hashes = source_hashes()
    face_limits = face_index_limits()
    environment = UnityPy.load(
        str(APP_DATA / "resources.assets"),
        str(APP_DATA / "sharedassets0.assets"),
    )
    found = {}
    sprites = {}
    sprite_objects = {}
    for obj in environment.objects:
        if obj.type.name not in ("Sprite", "Texture2D"):
            continue
        try:
            value = obj.parse_as_object()
            name = value.m_Name
            if obj.type.name == "Sprite" and name not in sprites:
                sprites[name] = value
                sprite_objects[name] = obj
            if name not in ASSETS or name in found:
                continue
            expected_type = "Texture2D" if name in {"bg", "logo"} else "Sprite"
            if obj.type.name != expected_type:
                continue
            image = value.image
            target = OUTPUT / ASSETS[name]
            target.parent.mkdir(parents=True, exist_ok=True)
            image.save(target)
            payload = target.read_bytes()
            found[name] = {
                "source_file": obj.assets_file.name,
                "path_id": obj.path_id,
                "type": obj.type.name,
                "output": str(target.relative_to(PROJECT)),
                "width": image.width,
                "height": image.height,
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        except Exception as error:  # Preserve successful exports and explain omissions.
            found[name] = {"error": f"{type(error).__name__}: {error}"}

    for color, prefix in AVATARS.items():
        names = [f"{prefix}_{layer}" for layer in AVATAR_LAYERS]
        missing_layers = [name for name in names if name not in sprites]
        if missing_layers:
            found[f"avatar_{color}"] = {"error": f"Missing sprite layers: {', '.join(missing_layers)}"}
            continue

        first = sprites[names[0]]
        width = round(first.m_Rect.width)
        height = round(first.m_Rect.height)
        canvas = Image.new("RGBA", (width, height))
        for name in names:
            sprite = sprites[name]
            image = sprite.image.convert("RGBA")
            offset = sprite.m_RD.textureRectOffset
            # Unity stores sprite offsets from the bottom-left; Pillow uses top-left.
            x = round(offset.x)
            y = round(height - offset.y - image.height)
            canvas.alpha_composite(image, (x, y))

        target = OUTPUT / f"avatar-{color}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(target)
        payload = target.read_bytes()
        found[f"avatar_{color}"] = {
            "source_sprites": names,
            "canvas": [width, height],
            "output": str(target.relative_to(PROJECT)),
            "sha256": hashlib.sha256(payload).hexdigest(),
        }

    exported_face_layers = {}
    missing_face_layers = []
    for family, parts in face_limits.items():
        expected_names = [
            f"{family}_{part}{index}"
            for part, maximum in parts.items()
            for index in range(maximum + 1)
        ]
        family_missing = [name for name in expected_names if name not in sprites]
        if family_missing:
            missing_face_layers.extend(family_missing)
            continue
        family_sprites = [sprites[name] for name in expected_names]
        frame_sizes = {(round(sprite.m_Rect.width), round(sprite.m_Rect.height)) for sprite in family_sprites}
        if len(frame_sizes) != 1:
            raise SystemExit(f"Inconsistent {family} face sprite frame sizes: {sorted(frame_sizes)}")
        frame_size = next(iter(frame_sizes))
        for part, maximum in parts.items():
            for index in range(maximum + 1):
                name = f"{family}_{part}{index}"
                sprite = sprites.get(name)
                if sprite is None:
                    missing_face_layers.append(name)
                    continue
                target = OUTPUT / "face" / f"{name}.png"
                target.parent.mkdir(parents=True, exist_ok=True)
                compose_full_sprite(sprite, frame_size).save(target)
                obj = sprite_objects[name]
                output_bytes = target.read_bytes()
                rect = sprite.m_Rect
                texture_rect = sprite.m_RD.textureRect
                offset = sprite.m_RD.textureRectOffset
                exported_face_layers[name] = {
                    "source_name": name,
                    "source_file": obj.assets_file.name,
                    "path_id": obj.path_id,
                    "family": family,
                    "part": part,
                    "selector_index": index,
                    "source_frame": [round(rect.width), round(rect.height)],
                    **face_sprite_geometry(sprite, name),
                    "texture_rect": [round(texture_rect.width), round(texture_rect.height)],
                    "texture_rect_offset_bottom_left": [round(offset.x), round(offset.y)],
                    "output": str(target.relative_to(PROJECT)),
                    "width": frame_size[0],
                    "height": frame_size[1],
                    "sha256": hashlib.sha256(output_bytes).hexdigest(),
                }

    exported_tattoos = {}
    missing_tattoos = []
    for name in TATTOO_SPRITES:
        sprite = sprites.get(name)
        if sprite is None:
            missing_tattoos.append(name)
            continue
        frame_size = (round(sprite.m_Rect.width), round(sprite.m_Rect.height))
        if frame_size != (192, 192):
            raise SystemExit(f"Unexpected native tattoo frame size for {name}: {frame_size}")
        target = OUTPUT / "face" / f"{name}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        compose_full_sprite(sprite, frame_size).save(target)
        obj = sprite_objects[name]
        output_bytes = target.read_bytes()
        rect = sprite.m_Rect
        texture_rect = sprite.m_RD.textureRect
        offset = sprite.m_RD.textureRectOffset
        exported_tattoos[name] = {
            "source_name": name,
            "source_file": obj.assets_file.name,
            "path_id": obj.path_id,
            "family": name[:2],
            "part": "tattoo",
            "selector_index": int(name.rsplit("tattoo", 1)[1]),
            "source_frame": [round(rect.width), round(rect.height)],
            **face_sprite_geometry(sprite, name),
            "texture_rect": [round(texture_rect.width), round(texture_rect.height)],
            "texture_rect_offset_bottom_left": [round(offset.x), round(offset.y)],
            "output": str(target.relative_to(PROJECT)),
            "width": frame_size[0],
            "height": frame_size[1],
            "sha256": hashlib.sha256(output_bytes).hexdigest(),
        }

    missing = sorted((set(ASSETS) - set(found)) | {f"avatar_{color}" for color in AVATARS if f"avatar_{color}" not in found or "error" in found[f"avatar_{color}"]})
    evidence = {
        "source_app": "/Applications/建立门派.app",
        "bundle_id": "com.hydrozoa.bac",
        "app_version": "1.368",
        "unity_version": "2022.3.62f3",
        "unitypy_version": UnityPy.__version__,
        "source_asset_sha256": input_hashes,
        "assets": found,
        "native_face_layers": {
            "source_analysis": str(FACE_ANALYSIS.relative_to(PROJECT)),
            "source_analysis_target": json.loads(FACE_ANALYSIS.read_text())["target"],
            "full_frame_composition": "Sprite.textureRect pixels alpha-composited into m_Rect at the recorded textureRectOffset; Unity bottom-left offsets are inverted for PNG top-left coordinates.",
            "index_limits_by_family": face_limits,
            "assets": exported_face_layers,
            "missing": sorted(missing_face_layers),
            "expected_count": sum(maximum + 1 for parts in face_limits.values() for maximum in parts.values()),
            "exported_count": len(exported_face_layers),
            "tattoo_layers": {
                "assets": exported_tattoos,
                "missing": sorted(missing_tattoos),
                "expected_count": len(TATTOO_SPRITES),
                "exported_count": len(exported_tattoos),
                "frame_size": [192, 192],
            },
            "limitations": ["The local SVG filter uses an algebraic RGB matrix derived from the bundled compiled rgbma Metal shader; half-float rounding, Unity color-space transfer, and original-app pixel parity remain unverified.",
                            "Portrait-cache behavior and controlled original-app pixel parity remain unverified; faceCamera prefab transforms are recorded in native-person-face-rendering-analysis.json."],
        },
        "missing": missing,
        "distribution_note": "These images were extracted from the locally installed app for this private prototype.",
    }
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"exported": len(found) - len(missing), "missing": missing}, ensure_ascii=False))
    print(json.dumps({"face_layers_exported": len(exported_face_layers), "face_layers_missing": sorted(missing_face_layers)}, ensure_ascii=False))
    print(json.dumps({"tattoo_layers_exported": len(exported_tattoos), "tattoo_layers_missing": sorted(missing_tattoos)}, ensure_ascii=False))
    if missing or missing_face_layers or missing_tattoos or len(exported_face_layers) != evidence["native_face_layers"]["expected_count"] or len(exported_tattoos) != len(TATTOO_SPRITES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
