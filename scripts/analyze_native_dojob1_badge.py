#!/usr/bin/env python3
"""Map the serialized job1 label and its layout in the installed Unity scene."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
TMP_TEXT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Unity.TextMeshPro/TMPro/TMP_Text.cs"
TMP_UGUI = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Unity.TextMeshPro/TMPro/TextMeshProUGUI.cs"
OUTPUT = PROJECT / "research/evidence/native-dojob1-badge-analysis.json"
ASSET_HASHES = {
    "resources.assets": "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
    "sharedassets0.assets": "26597fa3d95024b5c34678b6b82285058e95e60c7b5fd739533ddeeea281d916",
    "globalgamemanagers": "940fbcc85b0a6b4b5896c76c18eec23dd589986c109c1b6dba714c0ce80d29a2",
    "globalgamemanagers.assets": "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    "level0": "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
}
TMP_HASHES = {
    "TMP_Text.cs": "226224069bdb5abd33bf38a8ebebf3cccfa562d6cc4a86e6870c0bbd6cdcfbd5",
    "TextMeshProUGUI.cs": "a3582e628bd73518607baae0f00d7314eb98e0bd1456637f02b81d16c5efc84d",
}
EXPECTED_INSTANCES = {
    ("resources.assets", 400, "facebt1"),
    ("resources.assets", 425, "facebt0"),
    ("level0", 730, "facebt0"),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xy(value) -> list[float]:
    return [round(float(value.x), 4), round(float(value.y), 4)]


def script_pointer(raw: bytes) -> tuple[int, int]:
    if len(raw) < 28:
        raise ValueError("MonoBehaviour payload is shorter than its base header")
    file_id = int.from_bytes(raw[16:20], "little", signed=True)
    path_id = int.from_bytes(raw[20:28], "little", signed=True)
    return file_id, path_id


def serialized_text(raw: bytes, expected: str) -> dict:
    encoded = expected.encode("utf-8")
    offsets = [match.start() for match in re.finditer(re.escape(encoded), raw)]
    if len(offsets) != 1:
        raise ValueError(f"Expected one serialized {expected!r} text literal, found {len(offsets)}")
    offset = offsets[0]
    if offset < 4:
        raise ValueError("Text literal is missing its serialized string length")
    declared_length = int.from_bytes(raw[offset - 4:offset], "little")
    if declared_length != len(encoded):
        raise ValueError(f"Serialized text length mismatch: {declared_length} != {len(encoded)}")
    return {"literal": expected, "utf8_byte_length": declared_length, "payload_offset": offset}


def main() -> None:
    for filename, expected in ASSET_HASHES.items():
        actual = sha256(DATA / filename)
        if actual != expected:
            raise ValueError(f"{filename} SHA-256 changed: expected {expected}, got {actual}")
    for path, expected in ((TMP_TEXT, TMP_HASHES["TMP_Text.cs"]), (TMP_UGUI, TMP_HASHES["TextMeshProUGUI.cs"])):
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"{path.name} SHA-256 changed: expected {expected}, got {actual}")

    tmp_text_source = TMP_TEXT.read_text(encoding="utf-8")
    tmp_ugui_source = TMP_UGUI.read_text(encoding="utf-8")
    if "protected string m_text; //Field offset: 0xD8" not in tmp_text_source:
        raise ValueError("Hash-pinned TMP_Text declaration no longer identifies m_text")
    if "public class TextMeshProUGUI : TMP_Text" not in tmp_ugui_source:
        raise ValueError("TextMeshProUGUI no longer inherits TMP_Text")

    asset_names = ["resources.assets", "sharedassets0.assets", "globalgamemanagers",
                   "globalgamemanagers.assets", "level0"]
    environment = UnityPy.load(*[str(DATA / name) for name in asset_names])
    if UnityPy.__version__ != "1.25.0":
        raise ValueError(f"Unexpected UnityPy version: {UnityPy.__version__}")

    scripts = {}
    for obj in environment.objects:
        if obj.type.name != "MonoScript":
            continue
        script = obj.parse_as_object()
        scripts.setdefault(obj.path_id, []).append({
            "file": obj.assets_file.name,
            "name": script.m_Name,
            "class": script.m_ClassName,
            "assembly": script.m_AssemblyName,
            "namespace": script.m_Namespace,
        })

    instances = []
    for obj in environment.objects:
        if obj.type.name != "GameObject":
            continue
        game_object = obj.parse_as_object()
        if game_object.m_Name != "job1":
            continue
        rect_transform = None
        scripts_found = []
        label_text = None
        for component_ref in game_object.m_Component:
            component_ptr = component_ref.component
            if component_ptr.type.name == "RectTransform":
                rect_transform = component_ptr.read()
            elif component_ptr.type.name == "MonoBehaviour":
                component = component_ptr.deref()
                raw = component.get_raw_data()
                script_file_id, script_path_id = script_pointer(raw)
                candidates = scripts.get(script_path_id, [])
                matching = [item for item in candidates if item["class"] in {"Outline", "TextMeshProUGUI"}]
                if not matching:
                    continue
                script = matching[0]
                scripts_found.append({
                    "script": script,
                    "external_file_id": script_file_id,
                    "component_path_id": component.path_id,
                    "serialized_size": len(raw),
                })
                if script["class"] == "TextMeshProUGUI":
                    label_text = serialized_text(raw, "掌门")
        if rect_transform is None or label_text is None:
            raise ValueError(f"job1 object lacks its RectTransform or serialized label: {obj.assets_file.name}:{obj.path_id}")
        parent_transform = rect_transform.m_Father.deref_parse_as_object()
        parent_game_object = parent_transform.m_GameObject.deref_parse_as_object()
        instance = {
            "asset_file": obj.assets_file.name,
            "game_object_path_id": obj.path_id,
            "name": game_object.m_Name,
            "serialized_active_default": bool(game_object.m_IsActive),
            "parent_game_object": {
                "name": parent_game_object.m_Name,
                "path_id": parent_transform.m_GameObject.path_id,
            },
            "rect_transform": {
                "anchored_position": xy(rect_transform.m_AnchoredPosition),
                "size_delta": xy(rect_transform.m_SizeDelta),
                "anchor_min": xy(rect_transform.m_AnchorMin),
                "anchor_max": xy(rect_transform.m_AnchorMax),
            },
            "label_text": label_text,
            "components": scripts_found,
        }
        instances.append(instance)

    observed = {(row["asset_file"], row["game_object_path_id"], row["parent_game_object"]["name"]) for row in instances}
    if observed != EXPECTED_INSTANCES:
        raise ValueError(f"job1 scene instances changed: {sorted(observed)}")
    if any(row["label_text"]["literal"] != "掌门" for row in instances):
        raise ValueError("job1 scene label changed")
    level0 = next(row for row in instances if row["asset_file"] == "level0")
    if level0["rect_transform"] != {
        "anchored_position": [35.5, -25.0],
        "size_delta": [44.78, 19.68],
        "anchor_min": [0.5, 0.5],
        "anchor_max": [0.5, 0.5],
    }:
        raise ValueError(f"level0 job1 layout changed: {level0['rect_transform']}")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_DOJOB1_SCENE_LABEL_AND_LAYOUT",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "unity_version": "2022.3.62f3"},
        "source_hashes": {
            **{name: sha256(DATA / name) for name in ASSET_HASHES},
            **{path.name: sha256(path) for path in (TMP_TEXT, TMP_UGUI)},
        },
        "unitypy_version": UnityPy.__version__,
        "managed_text_basis": "The component resolves to TextMeshProUGUI, which derives from TMP_Text where m_text is declared; its serialized payload contains one length-prefixed UTF-8 literal 掌门. This associates the literal with the label, while UnityPy does not decode the remaining custom MonoBehaviour fields.",
        "scene_instances": instances,
        "visual_interpretation": {
            "fact": "Each observed job1 GameObject has a TextMeshProUGUI literal 掌门 and a RectTransform. The live level0 instance is a child of facebt0 at anchored position [35.5,-25.0] with size [44.78,19.68].",
            "inference": "The facebt0/facebt1 parent names indicate a founder face-choice button; the exact rendered pixels, colors, and font appearance are not established by this serialized-object inspection.",
            "native_toggle": "The hash-pinned root.showface trace in native-starting-roster-analysis.json activates this job1 child when person.dojob1 is true and deactivates it when false.",
        },
        "limitations": [
            "Serialized defaults do not establish the final runtime state after root.showface runs.",
            "This static scene inspection does not establish screenshot pixel parity or any later portrait behavior outside this scene path.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "job1_instances": len(instances), "scene_parent": level0["parent_game_object"]["name"], "label": level0["label_text"]["literal"], "layout": level0["rect_transform"], "report": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
