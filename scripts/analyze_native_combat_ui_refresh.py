#!/usr/bin/env python3
"""Separate native combat UI roster refresh from battle progress/settlement."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_SOURCE = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
ASSEMBLY_SOURCE = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp"
OBJECT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Object.txt"
MONOBEHAVIOUR_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/MonoBehaviour.txt"
ANIMATOR_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.AnimationModule/UnityEngine/Animator.txt"
PANEL_LAYOUT = PROJECT / "research/evidence/native-combat-team-panel-layout.json"
OUTPUT = PROJECT / "research/evidence/native-combat-ui-refresh-analysis.json"

EXPECTED_HASHES = {
    ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Object.txt": "1de72e276fc504d77f4556ffc27f525095b5dcdbe270e890b40bf5b11720beb6",
    ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/MonoBehaviour.txt": "d0918aa575720a3ec122065c62548f0d9b96d44377217a4078d6155640c63925",
    ".research-cache/cpp2il-isil/IsilDump/UnityEngine.AnimationModule/UnityEngine/Animator.txt": "29415613a063b541abd8224402972e5ffec006c6ee024c22b21873e4f8d9d9f6",
    "research/evidence/native-combat-team-panel-layout.json": "81e26028b8c5c91b0321838efad85139877a3e06f79b50e1c9c131df150b1f22",
}
EXPECTED_ASSEMBLY_SOURCE_MANIFEST_SHA256 = "2af2c0ed4d514dc6994b54caa50a1739cf27be6fa0c062747afef70702b51d10"

sys.path.insert(0, str(PROJECT / "scripts"))
from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    macho_segments,
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def method_calls(instructions: list[tuple[int, str]]) -> list[dict]:
    calls = []
    for pc, instruction in instructions:
        match = re.fullmatch(r"BL 0x([0-9A-Fa-f]+)", instruction)
        if match:
            calls.append({"pc": hex(pc), "target": hex(int(match.group(1), 16))})
    return calls


def instruction_at(instructions: list[tuple[int, str]], address: int) -> str:
    matches = [instruction for pc, instruction in instructions if pc == address]
    if len(matches) != 1:
        raise ValueError(f"expected one instruction at {address:#x}, found {len(matches)}")
    return matches[0]


def entry_points(path: Path, include: re.Pattern[str]) -> dict[str, int]:
    lines = path.read_text(errors="replace").splitlines()
    result = {}
    for index, line in enumerate(lines):
        if not line.startswith("Method: ") or not include.search(line[8:]):
            continue
        entry = next((re.match(r"\s*(0x[0-9A-Fa-f]+)", row) for row in lines[index + 1:index + 12]
                      if re.match(r"\s*0x[0-9A-Fa-f]+", row)), None)
        if entry:
            result[line[8:]] = int(entry.group(1), 16)
    return result


def run() -> dict:
    hashes = {name: sha256(PROJECT / name) for name in EXPECTED_HASHES}
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    unity_hash = sha256(UNITY)
    metadata_hash = sha256(METADATA)
    if unity_hash != EXPECTED_UNITY_SHA256:
        raise ValueError(f"UnityFramework SHA-256 changed: {unity_hash}")
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError(f"global-metadata SHA-256 changed: {metadata_hash}")

    root_text = ROOT_DUMP.read_text(errors="replace")
    framework = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(framework)

    signatures = {
        "mainloop0": "System.Void mainloop0()",
        "gofight": "System.Void gofight()",
        "ccrect0": "System.Void ccrect0()",
        "ctoday": "System.Void ctoday()",
        "showfightteam": "System.Void showfightteam()",
        "show10fightteam": "System.Void show10fightteam()",
        "showfightteam0": "System.Void showfightteam0()",
    }
    methods = {key: parse_isil_method(root_text, signature) for key, signature in signatures.items()}
    expected_entries = {
        "mainloop0": 0x00BCD220,
        "gofight": 0x00B79FE8,
        "ccrect0": 0x00BD1224,
        "ctoday": 0x00BCD9CC,
        "showfightteam": 0x00B7A4D4,
        "show10fightteam": 0x00B7C76C,
        "showfightteam0": 0x00B7D3B0,
    }
    for name, expected in expected_entries.items():
        if methods[name][0][0] != expected:
            raise ValueError(f"{name} entry changed: expected {expected:#x}, got {methods[name][0][0]:#x}")

    literal_values = {
        name: list(dict.fromkeys(
            row["value"] for row in scan_literal_references(framework, metadata, segments, instructions)
        ))
        for name, instructions in methods.items()
    }
    if "multpagenum" not in literal_values["mainloop0"] or "fightbar" in literal_values["mainloop0"]:
        raise ValueError("mainloop0 roster-page key no longer resolves to multpagenum")
    if instruction_at(methods["mainloop0"], 0x00BCD3D4) != "CMP X0, 0x1" or \
            instruction_at(methods["mainloop0"], 0x00BCD3D8) != "B.NE 0xBCD3E8" or \
            instruction_at(methods["mainloop0"], 0x00BCD3E0) != "BL 0xB7D3B0":
        raise ValueError("mainloop0 multpagenum==1 branch to showfightteam0 changed")
    if "fightbar" not in literal_values["gofight"] or "fightbar" not in literal_values["ccrect0"]:
        raise ValueError("combat start/settlement fightbar references changed")
    if not {"fightteam/rect/content", "fightteam/Text", "bt", "atk", "healt"}.issubset(
        set(literal_values["showfightteam0"])
    ):
        raise ValueError("showfightteam0 roster-panel literal set changed")
    if not {"fightteam", "rect/content", "chooseteambt", "chooseteambt0", "healbt"}.issubset(
        set(literal_values["showfightteam"])
    ) or "chooseteambt" not in literal_values["show10fightteam"]:
        raise ValueError("fight-team UI builder prefab/path literals changed")

    expected_row_refresh_calls = {
        0x00B7D614: 0x016F8E38,
        0x00B7D66C: 0x016F9294,
        0x00B7D688: 0x016F0ED0,
        0x00B7D6A0: 0x00E02704,
        0x00B7D6AC: 0x00E004E4,
        0x00B7D6C8: 0x00F59908,
        0x00B7D7B8: 0x019396FC,
        0x00B7D7D8: 0x019396FC,
    }
    for pc, target in expected_row_refresh_calls.items():
        instruction = instruction_at(methods["showfightteam0"], pc)
        match = re.fullmatch(r"BL 0x([0-9A-Fa-f]+)", instruction)
        if not match or int(match.group(1), 16) != target:
            raise ValueError(f"showfightteam0 row-refresh call changed at {pc:#x}")

    object_entries = entry_points(OBJECT_DUMP, re.compile(r"\b(?:Instantiate|InstantiateAsync|Destroy)\("))
    coroutine_entries = entry_points(MONOBEHAVIOUR_DUMP, re.compile(r"\bStartCoroutine(?:_Auto)?\("))
    animator_entries = entry_points(ANIMATOR_DUMP, re.compile(r"\bPlay\("))
    effect_api_entries = {
        **{f"Object.{name}": address for name, address in object_entries.items()},
        **{f"MonoBehaviour.{name}": address for name, address in coroutine_entries.items()},
        **{f"Animator.{name}": address for name, address in animator_entries.items()},
    }
    effect_targets = set(effect_api_entries.values())
    calls = {name: method_calls(instructions) for name, instructions in methods.items()}
    api_intersections = {
        name: [
            {**call, "api": next(label for label, address in effect_api_entries.items()
                                  if address == int(call["target"], 16))}
            for call in method_calls(instructions) if int(call["target"], 16) in effect_targets
        ]
        for name, instructions in methods.items()
    }
    for name in ("gofight", "ccrect0", "showfightteam0"):
        if api_intersections[name]:
            raise ValueError(f"unexpected instantiate/coroutine/animation call in {name}: {api_intersections[name]}")

    show_team_calls = {int(call["target"], 16) for call in calls["showfightteam"]}
    show_page_calls = {int(call["target"], 16) for call in calls["show10fightteam"]}
    start_targets = set(coroutine_entries.values())
    instantiate_targets = {address for name, address in object_entries.items()
                           if re.search(r"\bInstantiate(?:Async)?\(", name)}
    if not (show_team_calls & start_targets and show_team_calls & instantiate_targets):
        raise ValueError("showfightteam no longer starts its UI-loading coroutine and creates row controls")
    if not (show_page_calls & start_targets and show_page_calls & instantiate_targets):
        raise ValueError("show10fightteam no longer combines UI row creation with coroutine calls")

    mainloop_calls = {int(call["target"], 16) for call in calls["mainloop0"]}
    ccrect_calls = {int(call["target"], 16) for call in calls["ccrect0"]}
    ctoday_calls = {int(call["target"], 16) for call in calls["ctoday"]}
    if 0x00B7D3B0 not in mainloop_calls or 0x00B7D3B0 in ccrect_calls:
        raise ValueError("showfightteam0 caller relationship changed")
    if 0x00BD1224 not in ctoday_calls:
        raise ValueError("ctoday no longer calls ccrect0")

    panel = json.loads(PANEL_LAYOUT.read_text())
    if panel["target"].get("version") != "1.368 build 4":
        raise ValueError("serialized panel layout is not the same shipped build")
    nodes = {node["path"]: node for node in panel["analysis"]["nodes"]}
    required_paths = {
        "Canvas1/allc/fightteam/Text",
        "Canvas1/allc/fightteam/enterbt/Text",
        "Canvas1/allc/fightteam/healbt/Text",
        "Canvas1/allc/fightteam/rect/content",
    }
    if not required_paths.issubset(nodes):
        raise ValueError("serialized fightteam panel is missing expected controls")
    panel_text = {
        path: nodes[path].get("serialized_visible_text", [])
        for path in required_paths
    }
    flat_text = " ".join(value for values in panel_text.values() for value in values)
    if "治疗全部" not in flat_text or "还春丹" not in flat_text:
        raise ValueError("serialized fightteam panel no longer identifies heal-all controls")
    content_path = "Canvas1/allc/fightteam/rect/content"
    content_children = [path for path in nodes if path.startswith(content_path + "/")]

    source_files = sorted(ASSEMBLY_SOURCE.rglob("*.cs"))
    source_manifest = "".join(
        f"{path.relative_to(ASSEMBLY_SOURCE).as_posix()} {sha256(path)}\n" for path in source_files
    )
    source_manifest_hash = hashlib.sha256(source_manifest.encode()).hexdigest()
    if source_manifest_hash != EXPECTED_ASSEMBLY_SOURCE_MANIFEST_SHA256:
        raise ValueError(f"Assembly-CSharp source manifest changed: {source_manifest_hash}")
    iterator_names = sorted(set(
        name for path in source_files
        for name in re.findall(r"class <([^>]+)>d__\d+\s*:", path.read_text(errors="replace"))
    ))
    fight_named_iterators = [name for name in iterator_names if re.search(r"fight|battle|combat", name, re.I)]
    if fight_named_iterators:
        raise ValueError(f"unexpected fight-named Assembly-CSharp iterators: {fight_named_iterators}")

    return {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": panel["target"]["version"],
            "unityframework_sha256": unity_hash,
            "metadata_sha256": metadata_hash,
        },
        "inputs": {
            **hashes,
            ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/source_manifest_sha256": source_manifest_hash,
            ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/source_file_count": len(source_files),
        },
        "analysis": {
            "method_entries": {name: hex(instructions[0][0]) for name, instructions in methods.items()},
            "mainloop0_page_key": "multpagenum",
            "mainloop0_literals": literal_values["mainloop0"],
            "mainloop0_calls_showfightteam0": "0x00BCD3E0",
            "ccrect0_entry": "0x00BD1224",
            "ccrect0_calls_showfightteam0": False,
            "ctoday_calls_ccrect0": True,
            "gofight_literals": literal_values["gofight"],
            "ccrect0_literals": literal_values["ccrect0"],
            "showfightteam0_literals": literal_values["showfightteam0"],
            "showfightteam0_ui_row_calls": {
                "get_child_count": "0x00B7D614",
                "get_child": "0x00B7D66C",
                "get_game_object_name": "0x00B7D688",
                "filter_prefix_and_parse_id": ["0x00B7D69C", "0x00B7D6AC", "0x00B7D6B4", "0x00B7D6C8"],
                "toggle_selectable": ["0x00B7D7B8", "0x00B7D7D8"],
                "instantiation_or_coroutine_or_animator_calls": api_intersections["showfightteam0"],
            },
            "roster_ui_methods": {
                "showfightteam_starts_coroutine": True,
                "showfightteam_instantiates_rows": True,
                "show10fightteam_starts_coroutine": True,
                "show10fightteam_instantiates_rows": True,
                "showfightteam_literals": literal_values["showfightteam"],
                "show10fightteam_literals": literal_values["show10fightteam"],
            },
            "combat_start_and_settlement_effect_apis": {
                name: api_intersections[name] for name in ("gofight", "ccrect0")
            },
            "root_assembly_fight_named_iterators": fight_named_iterators,
            "root_assembly_iterator_count": len(iterator_names),
            "fightteam_panel": {
                "heal_control_text": panel_text,
                "serialized_content_child_paths": content_children,
            },
            "verified": [
                "mainloop0 reads multpagenum and calls showfightteam0 when that page key equals one; this is a roster-page refresh, not a fightbar trigger.",
                "ctoday calls ccrect0 separately; ccrect0 does not call showfightteam0.",
                "showfightteam0 walks existing fightteam/rect/content child objects, filters bt-prefixed row names, parses their numeric suffixes, reads mapped data, and updates existing row controls.",
                "The serialized fightteam panel contains healing instructions, heal-all and confirm controls; its serialized content has no row children before runtime population.",
                "The combat-prefixed UI builders showfightteam and show10fightteam are the root methods that create roster controls and start coroutines; gofight and ccrect0 have no direct Object.Instantiate, StartCoroutine, or Animator.Play calls.",
                "The complete generated Assembly-CSharp iterator-name inventory has no fight, battle, or combat named state machine.",
            ],
            "limitations": [
                "This static result does not establish whether an unrelated Unity component or runtime-only path animates combat actors; no controlled combat-state screenshot/replay was captured.",
                "The no-coroutine finding is name-scoped to generated Assembly-CSharp iterator state machines; it is not proof that every third-party or Unity animation path is absent.",
                "Static serialized content and Cpp2IL evidence do not establish runtime row ordering, visibility, or exact pixels.",
            ],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh-evidence", action="store_true")
    args = parser.parse_args()
    report = run()
    if args.refresh_evidence:
        OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        print(f"PASS: wrote {OUTPUT.relative_to(PROJECT)}")
    else:
        if not OUTPUT.exists() or json.loads(OUTPUT.read_text()) != report:
            raise SystemExit("evidence report is absent or stale; rerun with --refresh-evidence")
        print(f"PASS: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
