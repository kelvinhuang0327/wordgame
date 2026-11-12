#!/usr/bin/env python3
"""Extract hash-pinned serialized UI text beneath the native workunlock panels."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import UnityPy


PROJECT = Path(__file__).resolve().parents[1]
DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
LEVEL0 = DATA / "level0"
OUTPUT = PROJECT / "research/evidence/native-workunlock-scene-panel-analysis.json"
EXPECTED_LEVEL0_SHA256 = "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed"
EXPECTED_ROWS = {
    0: 1180,
    1: 1458,
    2: 98,
    3: 405,
    4: 754,
    5: 830,
    6: 816,
    7: 1620,
}


def serialized_cjk_strings(raw: bytes) -> list[str]:
    """Read plausible length-prefixed UTF-8 strings and keep CJK text values."""
    values: list[tuple[int, str]] = []
    for offset in range(max(0, len(raw) - 4)):
        byte_length = int.from_bytes(raw[offset : offset + 4], "little")
        end = offset + 4 + byte_length
        if not 2 <= byte_length <= 4096 or end > len(raw):
            continue
        try:
            value = raw[offset + 4 : end].decode("utf-8")
        except UnicodeDecodeError:
            continue
        if not any("\u3400" <= char <= "\u9fff" for char in value):
            continue
        if any(not char.isprintable() for char in value):
            continue
        values.append((offset, value.strip()))

    # A later offset can decode a suffix of a real string when the preceding
    # bytes happen to look like a length. Prefer the longest containing value.
    selected: list[tuple[int, str]] = []
    for offset, value in sorted(values, key=lambda item: (-len(item[1]), item[0])):
        if not value or any(value in existing for _, existing in selected):
            continue
        selected.append((offset, value))
    return [value for _, value in sorted(selected)]


def main() -> None:
    digest = hashlib.sha256(LEVEL0.read_bytes()).hexdigest()
    if digest != EXPECTED_LEVEL0_SHA256:
        raise ValueError(f"level0 SHA-256 changed: expected {EXPECTED_LEVEL0_SHA256}, got {digest}")

    env = UnityPy.load(str(DATA))
    game_objects = {}
    transforms = {}
    transform_to_game_object = {}
    game_object_to_transform = {}

    for obj in env.objects:
        if obj.type.name != "GameObject":
            continue
        try:
            game_objects[obj.path_id] = obj.read()
        except Exception:
            continue

    for game_object_id, game_object in game_objects.items():
        for component_ref in game_object.m_Component:
            component = component_ref.component.deref()
            if component.type.name not in ("Transform", "RectTransform"):
                continue
            try:
                transforms[component.path_id] = component.read()
                transform_to_game_object[component.path_id] = (game_object_id, game_object.m_Name)
                game_object_to_transform[game_object_id] = component.path_id
            except Exception:
                continue

    def hierarchy(game_object_id: int) -> list[str]:
        names = [game_objects[game_object_id].m_Name]
        current_id = game_object_id
        while current_id in game_object_to_transform:
            transform = transforms[game_object_to_transform[current_id]]
            parent_id = transform.m_Father.path_id
            parent = transform_to_game_object.get(parent_id)
            if parent is None:
                break
            current_id, parent_name = parent
            names.append(parent_name)
        return list(reversed(names))

    candidates = []
    for game_object_id, game_object in game_objects.items():
        if game_object.m_Name != "content":
            continue
        transform_id = game_object_to_transform.get(game_object_id)
        transform = transforms.get(transform_id)
        if transform is None:
            continue
        children = {
            transform_to_game_object[child.path_id][1]: transform_to_game_object[child.path_id][0]
            for child in transform.m_Children
            if child.path_id in transform_to_game_object
        }
        row_children = {
            row: children.get(f"block{row}")
            for row in range(8)
        }
        if all(row_children[row] is not None for row in range(8)):
            candidates.append((game_object_id, row_children))

    matching = [
        (content_id, rows)
        for content_id, rows in candidates
        if hierarchy(content_id)[-4:] == ["root", "crect1", "rect", "content"]
    ]
    if len(matching) != 1:
        raise ValueError(f"expected one root/crect1/rect/content list, found {len(matching)}")
    content_id, row_game_object_ids = matching[0]
    for row, expected_id in EXPECTED_ROWS.items():
        if row_game_object_ids[row] != expected_id:
            raise ValueError(
                f"block{row} GameObject changed: expected path_id {expected_id}, "
                f"got {row_game_object_ids[row]}"
            )

    rows: dict[str, dict] = {}

    def collect_texts(game_object_id: int, path: list[str], visited: set[int], found: list[dict]) -> None:
        if game_object_id in visited:
            return
        visited.add(game_object_id)
        game_object = game_objects[game_object_id]
        for component_ref in game_object.m_Component:
            component = component_ref.component.deref()
            if component.type.name != "MonoBehaviour":
                continue
            try:
                header = component.parse_monobehaviour_head()
                script = header.m_Script.deref_parse_as_object()
                script_name = f"{script.m_Namespace}.{script.m_ClassName}".strip(".")
                if script_name != "TMPro.TextMeshProUGUI":
                    continue
                raw = component.get_raw_data()
                for value in serialized_cjk_strings(raw):
                    found.append({
                        "game_object_path": "/".join(path),
                        "component_path_id": component.path_id,
                        "component_sha256": hashlib.sha256(raw).hexdigest(),
                        "script": script_name,
                        "serialized_text": value,
                    })
            except Exception:
                continue

        transform_id = game_object_to_transform.get(game_object_id)
        transform = transforms.get(transform_id)
        if transform:
            for child in transform.m_Children:
                child_info = transform_to_game_object.get(child.path_id)
                if child_info:
                    collect_texts(child_info[0], path + [child_info[1]], visited, found)

    for row, game_object_id in row_game_object_ids.items():
        found: list[dict] = []
        collect_texts(game_object_id, [f"block{row}"], set(), found)
        rows[str(row)] = {
            "game_object_path_id": game_object_id,
            "texts_beneath_c0": [item for item in found if f"block{row}/c0/" in item["game_object_path"]],
            "all_serialized_texts": found,
        }

    row0_text = " ".join(x["serialized_text"] for x in rows["0"]["texts_beneath_c0"])
    row1_paths = [x["game_object_path"] for x in rows["1"]["texts_beneath_c0"]]
    row7_text = " ".join(x["serialized_text"] for x in rows["7"]["texts_beneath_c0"])
    if not all(text in row0_text for text in ("采药人", "掘矿人", "屋舍", "护山大阵", "藏书阁阁主")):
        raise ValueError("serialized block0 management labels changed")
    if not all(any(f"/{name}/" in f"/{path}/" for path in row1_paths) for name in ("buybt", "salebt")):
        raise ValueError("serialized block1 resource purchase/sale controls changed")
    if not all(text in row7_text for text in ("灵泉", "神兽苑", "冥思阁", "洗孽池", "鉴宝堂", "地图室", "花肥坑", "聚宝盆", "异火窟", "万神鼎")):
        raise ValueError("serialized block7 benefit-facility labels changed")

    result = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unity_version": "2022.3.62f3",
            "level0_sha256": digest,
            "unitypy_version": UnityPy.__version__,
        },
        "hierarchy": {
            "content_game_object_path_id": content_id,
            "path": hierarchy(content_id),
            "block_game_object_path_ids": row_game_object_ids,
        },
        "serialized_panel_content": rows,
        "derived_page_content": {
            "block0": "Contains serialized labels for medicine and mining workers, housing, mountain defense, and a library manager; this supports a sect management/home page interpretation.",
            "block1": "Contains g0–g7 and r0–r7 resource cards with buybt/salebt controls; this supports a resource trading page interpretation.",
            "block7": "Contains ten named facility upgrades with sect-wide effect descriptions; this supports a sect-wide benefit facilities page interpretation.",
        },
        "limitations": [
            "These are serialized TextMeshPro defaults from level0, not a controlled runtime capture; numeric values such as lv99 and huge costs are clearly sample state and may be overwritten by code.",
            "The panel contents narrow the function of blocks 0, 1, and 7, but do not expose an exact physical facility title for the corresponding dns.workunlock row.",
            "The exact same-index row-to-W2–W6 link for blocks 2–6 is established independently by the hash-pinned click callback, not inferred from their serialized sample text.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "source_sha256": digest,
        "content_path": hierarchy(content_id),
        "mapped_rows": len(rows),
        "static_content_hints": ["block0 management", "block1 resource trading", "block7 sect-wide benefit facilities"],
        "physical_workunlock_names_for_0_1_7": "unresolved",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
