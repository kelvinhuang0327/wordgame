#!/usr/bin/env python3
"""Recover the two serialized Unity combat-roster row templates."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

import UnityPy


ROOT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
OUTPUT = ROOT / "research/evidence/native-combat-team-row-templates-analysis.json"
ASSET_NAMES = ("globalgamemanagers.assets", "resources.assets")
EXPECTED_HASHES = {
    "globalgamemanagers.assets": "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    "resources.assets": "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
}
TEMPLATES = {"chooseteambt": 367, "chooseteambt0": 446}


def vector2(value):
    return [float(value.x), float(value.y)]


def visible_utf8_strings(raw: bytes) -> list[str]:
    values = []
    for offset in range(max(0, len(raw) - 4)):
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
    if file_id <= 0 or file_id > len(component.assets_file.externals):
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


def template_nodes(environment, object_by_file_and_id, name: str, expected_path_id: int) -> list[dict]:
    roots = [
        obj for obj in environment.objects
        if obj.assets_file.name == "resources.assets"
        and obj.type.name == "GameObject"
        and obj.path_id == expected_path_id
        and obj.parse_as_object().m_Name == name
    ]
    if len(roots) != 1:
        raise RuntimeError(f"expected one {name} row template at path id {expected_path_id}; found {len(roots)}")

    root = roots[0]
    root_game_object = root.parse_as_object()
    root_transform = next((
        component.component.deref().parse_as_object()
        for component in root_game_object.m_Component
        if component.component.deref().type.name == "RectTransform"
    ), None)
    if root_transform is None:
        raise RuntimeError(f"{name} row template has no RectTransform")

    nodes = []
    stack = [(root_transform, name)]
    while stack:
        transform, path = stack.pop()
        game_object = transform.m_GameObject.deref().parse_as_object()
        components = []
        text_values = []
        for component_pointer in game_object.m_Component:
            component = component_pointer.component.deref()
            entry = {"type": component.type.name}
            if component.type.name == "MonoBehaviour":
                entry["script"] = component_script(component, object_by_file_and_id)
                text_values.extend(visible_utf8_strings(component.get_raw_data()))
            components.append(entry)

        transform_path_id = next(
            component_pointer.component.path_id
            for component_pointer in game_object.m_Component
            if component_pointer.component.deref().type.name == "RectTransform"
        )
        nodes.append({
            "path": path,
            "path_id": transform_path_id,
            "size_delta": vector2(transform.m_SizeDelta),
            "anchored_position": vector2(transform.m_AnchoredPosition),
            "components": components,
            "serialized_visible_text": list(dict.fromkeys(text_values)),
        })
        stack.extend(
            (child.deref().parse_as_object(), f"{path}/{child.deref().parse_as_object().m_GameObject.deref().parse_as_object().m_Name}")
            for child in transform.m_Children
        )
    return nodes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh-evidence",
        action="store_true",
        help="replace the pinned JSON report after an intentional analyzer change",
    )
    args = parser.parse_args()
    asset_paths = [str(APP_DATA / name) for name in ASSET_NAMES]
    environment = UnityPy.load(*asset_paths)
    source_hashes = {
        name: hashlib.sha256((APP_DATA / name).read_bytes()).hexdigest()
        for name in ASSET_NAMES
    }
    for name, expected in EXPECTED_HASHES.items():
        if source_hashes[name] != expected:
            raise SystemExit(f"{name}: expected SHA-256 {expected}, got {source_hashes[name]}")

    object_by_file_and_id = {
        (obj.assets_file.name, obj.path_id): obj for obj in environment.objects
    }
    rows = {}
    for name, path_id in TEMPLATES.items():
        nodes = template_nodes(environment, object_by_file_and_id, name, path_id)
        rows[name] = {
            "root_path_id": path_id,
            "nodes": nodes,
        }

    def node_text(row_name: str, child: str) -> list[str]:
        path = f"{row_name}/{child}"
        return next(node["serialized_visible_text"] for node in rows[row_name]["nodes"] if node["path"] == path)

    def node_has_button(row_name: str, child: str = "") -> bool:
        path = row_name if not child else f"{row_name}/{child}"
        node = next(node for node in rows[row_name]["nodes"] if node["path"] == path)
        return any(component.get("script", {}).get("class") == "Button" for component in node["components"])

    if "领队" not in node_text("chooseteambt0", "text1"):
        raise RuntimeError("the leader-marked row template no longer serializes 领队 at text1")
    if not node_has_button("chooseteambt"):
        raise RuntimeError("the ordinary row template no longer has its root Button")
    if node_has_button("chooseteambt0"):
        raise RuntimeError("the leader-marked row unexpectedly has a root Button")
    for name in TEMPLATES:
        if not node_has_button(name, "namebt"):
            raise RuntimeError(f"{name} no longer contains the namebt Button")
        if not node_has_button(name, "bt"):
            raise RuntimeError(f"{name} no longer contains the treatment Button")
    if not any("Button" in [component.get("script", {}).get("class") for component in node["components"]]
               for node in rows["chooseteambt0"]["nodes"] if node["path"] == "chooseteambt0/bt"):
        raise RuntimeError("the leader-marked row template no longer contains its treatment Button")
    if "领队" in node_text("chooseteambt", "text0"):
        raise RuntimeError("the ordinary row unexpectedly contains the leader label")

    report = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368 build 4",
            "asset_files": source_hashes,
        },
        "analysis": {
            "source": "UnityPy serialized-object inspection of resources.assets and globalgamemanagers.assets",
            "row_templates": rows,
            "comparison": {
                "ordinary_template": "chooseteambt",
                "leader_marked_template": "chooseteambt0",
                "leader_label": "领队",
                "ordinary_root_has_button": node_has_button("chooseteambt"),
                "leader_root_has_button": node_has_button("chooseteambt0"),
                "both_templates_have_name_button": all(node_has_button(name, "namebt") for name in TEMPLATES),
                "both_templates_have_treatment_button": all(node_has_button(name, "bt") for name in TEMPLATES),
                "treatment_button_path": "chooseteambt0/bt",
                "ordinary_template_has_leader_label": False,
            },
            "scope": "Static row-template names, hierarchy, component types, serialized text, and RectTransform geometry only. The ordinary template has a root Button while the leader-marked template does not; both retain namebt and treatment Buttons. This does not establish which runtime person receives the templates, whether the master is auto-included, selection persistence, or callback binding.",
        },
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if OUTPUT.exists() and not args.refresh_evidence:
        if OUTPUT.read_text() != payload:
            raise SystemExit(
                f"{OUTPUT} differs from the deterministic Unity asset analysis; "
                "review the changes, then rerun with --refresh-evidence"
            )
    else:
        OUTPUT.write_text(payload)
    print(json.dumps({
        "output": str(OUTPUT.relative_to(ROOT)),
        "templates": {name: len(item["nodes"]) for name, item in rows.items()},
        "leader_label": "领队",
        "source_hashes": source_hashes,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
