#!/usr/bin/env python3
"""Recover the static Unity hierarchy and layout of the native fightteam panel."""

import hashlib
import json
import struct
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
OUTPUT = PROJECT / "research/evidence/native-combat-team-panel-layout.json"
ASSET_NAMES = ("globalgamemanagers.assets", "level0")
TARGET_PATH = "Canvas1/allc/fightteam"


def vector2(value):
    return [float(value.x), float(value.y)]


def visible_utf8_strings(raw):
    """Read printable UTF-8 Unity strings whose serialized byte length is intact."""
    values = []
    for offset in range(0, len(raw) - 4):
        size = struct.unpack_from("<I", raw, offset)[0]
        if not 0 < size <= len(raw) - offset - 4:
            continue
        try:
            value = raw[offset + 4:offset + 4 + size].decode("utf-8")
        except UnicodeDecodeError:
            continue
        if value and value.isprintable() and any("\u3400" <= char <= "\u9fff" for char in value):
            values.append(value)
    return list(dict.fromkeys(values))


def component_script(component, object_by_file_and_id):
    raw = component.get_raw_data()
    file_id, path_id = struct.unpack_from("<Iq", raw, 16)
    if file_id <= 0:
        return None
    external = component.assets_file.externals[file_id - 1]
    external_name = Path(str(external.path)).name
    script_object = object_by_file_and_id.get((external_name, path_id))
    if not script_object or script_object.type.name != "MonoScript":
        return None
    script = script_object.parse_as_object()
    return {
        "class": script.m_ClassName,
        "namespace": script.m_Namespace,
        "assembly": script.m_AssemblyName,
    }


def main():
    environment = UnityPy.load(*[str(APP_DATA / name) for name in ASSET_NAMES])
    object_by_file_and_id = {
        (obj.assets_file.name, obj.path_id): obj for obj in environment.objects
    }
    source_hashes = {
        name: hashlib.sha256((APP_DATA / name).read_bytes()).hexdigest()
        for name in ASSET_NAMES
    }

    roots = []
    for obj in environment.objects:
        if obj.assets_file.name != "level0" or obj.type.name != "GameObject":
            continue
        game_object = obj.parse_as_object()
        if game_object.m_Name != "fightteam":
            continue
        transform = next((
            component.component.deref().parse_as_object()
            for component in game_object.m_Component
            if component.component.deref().type.name == "RectTransform"
        ), None)
        if transform is None:
            continue

        hierarchy = []
        current = transform
        for _ in range(32):
            current_game_object = current.m_GameObject.deref().parse_as_object()
            hierarchy.append(current_game_object.m_Name)
            parent = current.m_Father
            if not parent or not parent.path_id:
                break
            current = parent.deref().parse_as_object()
        else:
            raise RuntimeError("fightteam hierarchy exceeded 32 levels")
        if "/".join(reversed(hierarchy)) == TARGET_PATH:
            roots.append((obj, transform))

    if len(roots) != 1:
        raise RuntimeError(f"expected one {TARGET_PATH} object, found {len(roots)}")

    root_object, root_transform = roots[0]
    nodes = []
    stack = [root_transform]
    while stack:
        transform = stack.pop()
        game_object = transform.m_GameObject.deref().parse_as_object()
        path_parts = []
        current = transform
        for _ in range(32):
            path_parts.append(current.m_GameObject.deref().parse_as_object().m_Name)
            parent = current.m_Father
            if not parent or not parent.path_id:
                break
            current = parent.deref().parse_as_object()
        else:
            raise RuntimeError("fightteam descendant hierarchy exceeded 32 levels")
        path = "/".join(reversed(path_parts))

        components = []
        text_values = []
        for component_pointer in game_object.m_Component:
            component = component_pointer.component.deref()
            component_entry = {"type": component.type.name}
            if component.type.name == "MonoBehaviour":
                component_entry["script"] = component_script(component, object_by_file_and_id)
                text_values.extend(visible_utf8_strings(component.get_raw_data()))
            components.append(component_entry)

        nodes.append({
            "path": path,
            "size_delta": vector2(transform.m_SizeDelta),
            "anchored_position": vector2(transform.m_AnchoredPosition),
            "anchor_min": vector2(transform.m_AnchorMin),
            "anchor_max": vector2(transform.m_AnchorMax),
            "pivot": vector2(transform.m_Pivot),
            "components": components,
            "serialized_visible_text": list(dict.fromkeys(text_values)),
        })
        stack.extend(child.deref().parse_as_object() for child in transform.m_Children)

    by_path = {node["path"]: node for node in nodes}
    required = {
        f"{TARGET_PATH}/rect": "ScrollRect",
        f"{TARGET_PATH}/Image": "Image",
        f"{TARGET_PATH}/healbt": "Button",
        f"{TARGET_PATH}/enterbt": "Button",
    }
    for path, class_name in required.items():
        node = by_path.get(path)
        if not node or not any(
            component.get("script", {}).get("class") == class_name
            for component in node["components"]
        ):
            raise RuntimeError(f"could not verify {class_name} at {path}")

    expected_text = {
        f"{TARGET_PATH}/healbt/Text": "治疗全部",
        f"{TARGET_PATH}/enterbt/Text": "确定",
    }
    for path, label in expected_text.items():
        if label not in by_path.get(path, {}).get("serialized_visible_text", []):
            raise RuntimeError(f"could not verify serialized label {label!r} at {path}")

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
            "root_path": TARGET_PATH,
            "root_path_id": root_object.path_id,
            "nodes": nodes,
            "scope": "Static fightteam hierarchy, component classes, serialized UTF-8 labels, and RectTransform geometry only; runtime visibility, generated rows, sprite rendering, callback bindings, and live text values are not decoded.",
        },
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if OUTPUT.exists():
        if OUTPUT.read_text() != payload:
            raise RuntimeError(f"{OUTPUT} differs from the deterministic Unity asset analysis")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(payload)
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "root_path_id": root_object.path_id,
        "nodes": len(nodes),
        "labels": expected_text,
        "source_hashes": source_hashes,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
