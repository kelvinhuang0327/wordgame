#!/usr/bin/env python3
"""Join same-index workunlock callbacks to serialized Unity scene block labels."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/evidence"
OUTPUT = EVIDENCE / "native-workunlock-scene-association-analysis.json"
INPUTS = {
    "consumer": EVIDENCE / "native-workunlock-consumer-analysis.json",
    "scene": EVIDENCE / "native-workunlock-scene-panel-analysis.json",
}
CALLBACK_SOURCE = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass197_0.txt"
CALLBACK_SOURCE_SHA256 = "0445b69ebefbf57fd5abfe0452f931310e6dbe1f697989063f0a840ea3679876"
WRITER_CALLBACK = "System.Void <showcrect1>b__10()"
EXPECTED_SCENE_CONTENT = {
    0: ["采药人", "掘矿人", "屋舍", "护山大阵", "藏书阁阁主"],
    1: ["买入", "卖出"],
    7: ["灵泉", "神兽苑", "冥思阁", "洗孽池", "鉴宝堂", "地图室", "花肥坑", "聚宝盆", "异火窟", "万神鼎"],
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(value: bool, message: str) -> None:
    if not value:
        raise ValueError(message)


def block_labels(block: dict) -> list[str]:
    return [row["serialized_text"] for row in block.get("texts_beneath_c0", [])]


def method_body(source: str, method: str) -> str:
    marker = f"Method: {method}"
    require(source.count(marker) == 1, f"expected one callback method {method}")
    body = source.split(marker, 1)[1].split("\nMethod:", 1)[0]
    require("Call root.showchoosewriter, X0" in body,
            "showcrect1 writer callback no longer calls root.showchoosewriter")
    return body


def main() -> None:
    consumer = json.loads(INPUTS["consumer"].read_text())
    scene = json.loads(INPUTS["scene"].read_text())
    require(consumer["target"]["bundle_id"] == scene["target"]["bundle_id"], "bundle identity mismatch")
    require(consumer["target"]["version"] == scene["target"]["version"], "app version mismatch")
    require(consumer["target"]["build"] == scene["target"]["build"], "app build mismatch")

    mapping = consumer["analysis"]["ui_setup_evidence"]["purchase_button_mapping"]
    require("block{row}/bt" in mapping and "matching row callback" in mapping,
            "workunlock row-to-scene button mapping is not explicit")
    callback_source = CALLBACK_SOURCE.read_text()
    require(digest(CALLBACK_SOURCE) == CALLBACK_SOURCE_SHA256,
            "generated showcrect1 callback source hash changed")
    method_body(callback_source, WRITER_CALLBACK)
    row_ids = scene["hierarchy"]["block_game_object_path_ids"]
    require(set(row_ids) == {str(index) for index in range(8)}, "serialized scene does not contain all 8 indexed blocks")

    rows = []
    for index_text, path_id in row_ids.items():
        index = int(index_text)
        block = scene["serialized_panel_content"][index_text]
        require(block["game_object_path_id"] == path_id, f"block {index} path ID does not match the hierarchy")
        labels = block_labels(block)
        if index in EXPECTED_SCENE_CONTENT:
            expected = EXPECTED_SCENE_CONTENT[index]
            require(all(any(text == label or text.startswith(label + " ") for text in labels) for label in expected),
                    f"block {index} native labels changed")
            rows.append({
                "workunlock_row": index,
                "scene_block": f"block{index}",
                "scene_game_object_path_id": path_id,
                "serialized_labels": expected,
                "authority": "serialized TextMeshPro scene labels joined through exact same-index row-to-block callback path",
                "facility_name_or_unlock_effect": "not established",
            })

    require(len(rows) == len(EXPECTED_SCENE_CONTENT), "not all previously unidentified rows were mapped")
    report = {
        "status": "PASS_HASH_PINNED_WORKUNLOCK_ROW_SCENE_ASSOCIATIONS",
        "target": {
            "bundle_id": consumer["target"]["bundle_id"],
            "version": consumer["target"]["version"],
            "build": consumer["target"]["build"],
            "unityframework_sha256": consumer["target"]["unityframework_sha256"],
            "level0_sha256": scene["target"]["level0_sha256"],
        },
        "inputs": [
            {"path": path.relative_to(ROOT).as_posix(), "sha256": digest(path)}
            for path in INPUTS.values()
        ],
        "join": {
            "native_ui_binding": mapping,
            "native_scene_parent": scene["hierarchy"]["path"],
            "row_to_block_rule": "showcrect1 binds row N to blockN/bt; serialized scene blockN content is projected for N=0,1,7.",
            "writer_selector_callback": {
                "source": CALLBACK_SOURCE.relative_to(ROOT).as_posix(),
                "sha256": CALLBACK_SOURCE_SHA256,
                "method": WRITER_CALLBACK,
                "callee": "root.showchoosewriter",
                "authority": "hash-pinned generated closure body; callback is in the showcrect1 closure",
                "game_object_binding": "unresolved; this does not prove attachment to block0/c0/bt1",
            },
            "rows": rows,
        },
        "limitations": [
            "Serialized values include test/sample state; only static labels were projected.",
            "Rows 0, 1, and 7 are associated with scene content, not assigned a single facility name.",
            "A showcrect1 closure callback opens the writer chooser, but its exact serialized child binding is unresolved.",
            "The join does not establish each row's post-unlock production effect or controlled runtime transition.",
            "This is static evidence, not a live screenshot or original-app interaction capture.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("PASS: workunlock rows 0, 1, and 7 map to same-index serialized scene labels")
    print("PASS: no physical facility name or post-unlock effect was inferred")
    print(f"PASS: wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
