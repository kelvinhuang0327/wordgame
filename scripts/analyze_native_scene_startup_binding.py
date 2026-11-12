#!/usr/bin/env python3
"""Audit whether the shipped Unity scene serializes the new-game entry callback."""

import hashlib
import json
import os
import struct
import tempfile
from collections import Counter
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
SCENE_PATH = APP_DATA / "level0"
SCRIPT_PATH = APP_DATA / "globalgamemanagers.assets"
CPP2IL_PATH = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
OUTPUT_PATH = PROJECT / "research/evidence/native-scene-startup-button-event-analysis.json"
CALLBACK_NAMES = ("startgame9", "newgame")
EXPECTED_SOURCE_SHA256 = {
    SCENE_PATH: "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
    SCRIPT_PATH: "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    CPP2IL_PATH: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
}


def align4(offset):
    return (offset + 3) & ~3


def read_serialized_string(raw, offset):
    length = struct.unpack_from("<i", raw, offset)[0]
    offset += 4
    if length < 0 or offset + length > len(raw):
        raise ValueError(f"invalid serialized string length {length} at {offset - 4}")
    value = raw[offset:offset + length].decode("utf-8")
    return value, align4(offset + length)


def parse_persistent_calls(raw):
    # The observed UnityEngine.UI.Button serialized layout omits the empty
    # ButtonClickedEvent tail for 308-byte records and stores its call-array
    # count at byte 308 when the tail is present.
    if len(raw) == 308:
        return None, []
    if len(raw) < 312:
        raise ValueError(f"unexpected short Button payload: {len(raw)} bytes")
    count = struct.unpack_from("<i", raw, 308)[0]
    if count < 0 or count > 32:
        raise ValueError(f"invalid persistent-call count {count}")
    offset = 312
    calls = []
    for _ in range(count):
        target_file_id, target_path_id = struct.unpack_from("<iQ", raw, offset)
        offset += 12
        target_type, offset = read_serialized_string(raw, offset)
        method_name, offset = read_serialized_string(raw, offset)
        mode = struct.unpack_from("<i", raw, offset)[0]
        offset += 4
        argument_file_id, argument_path_id = struct.unpack_from("<iQ", raw, offset)
        offset += 12
        argument_type, offset = read_serialized_string(raw, offset)
        int_argument = struct.unpack_from("<i", raw, offset)[0]
        offset += 4
        float_argument = struct.unpack_from("<f", raw, offset)[0]
        offset += 4
        string_argument, offset = read_serialized_string(raw, offset)
        bool_argument = bool(raw[offset])
        offset = align4(offset + 1)
        call_state = struct.unpack_from("<i", raw, offset)[0]
        offset += 4
        calls.append({
            "target_file_id": target_file_id,
            "target_path_id": target_path_id,
            "target_assembly_type_name": target_type,
            "method_name": method_name,
            "mode": mode,
            "argument_file_id": argument_file_id,
            "argument_path_id": argument_path_id,
            "argument_assembly_type_name": argument_type,
            "int_argument": int_argument,
            "float_argument": float_argument,
            "string_argument": string_argument,
            "bool_argument": bool_argument,
            "call_state": call_state,
        })
    if offset != len(raw):
        raise ValueError(f"persistent-call parse ended at {offset}, payload is {len(raw)} bytes")
    return count, calls


def write_atomic(path, text):
    descriptor, temporary_path = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            output.write(text)
        os.replace(temporary_path, path)
    except Exception:
        try:
            os.unlink(temporary_path)
        except OSError:
            pass
        raise


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    for path, expected in EXPECTED_SOURCE_SHA256.items():
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"source hash mismatch for {path}: expected {expected}, got {actual}")
    env = UnityPy.load(str(SCENE_PATH), str(SCRIPT_PATH))
    scene = next(f for f in env.files.values() if getattr(f, "name", "") == "level0")
    script_file = next(f for f in env.files.values()
                       if getattr(f, "name", "") == "globalgamemanagers.assets")

    script_names = {}
    for obj in script_file.objects.values():
        if obj.type.name != "MonoScript":
            continue
        try:
            tree = obj.read_typetree()
            script_names[obj.path_id] = {
                "class": tree.get("m_ClassName"),
                "namespace": tree.get("m_Namespace"),
                "assembly": tree.get("m_AssemblyName"),
            }
        except Exception:
            continue

    game_objects = {obj.path_id: obj for obj in scene.objects.values()
                    if obj.type.name == "GameObject"}
    mono_behaviours = [obj for obj in scene.objects.values()
                       if obj.type.name == "MonoBehaviour"]
    component_counts = {}
    roots = []
    button_rows = []
    game_object_name_cache = {}
    serialized_name_hits = {name: {"utf8": 0, "utf16le": 0} for name in CALLBACK_NAMES}
    button_tree_error = None

    def game_object_name(path_id):
        if path_id not in game_object_name_cache:
            game_object = game_objects.get(path_id)
            try:
                game_object_name_cache[path_id] = game_object.read_typetree().get("m_Name") if game_object else None
            except Exception:
                game_object_name_cache[path_id] = None
        return game_object_name_cache[path_id]

    for obj in mono_behaviours:
        raw = obj.get_raw_data()
        if len(raw) < 28:
            continue
        game_object_path_id = struct.unpack_from("<q", raw, 4)[0]
        script_file_id = struct.unpack_from("<i", raw, 16)[0]
        script_path_id = struct.unpack_from("<q", raw, 20)[0]
        script = script_names.get(script_path_id, {}) if script_file_id == 1 else {}
        class_name = script.get("class")
        if class_name:
            component_counts[class_name] = component_counts.get(class_name, 0) + 1
        if class_name == "root":
            roots.append({
                "mono_behaviour_path_id": obj.path_id,
                "game_object_path_id": game_object_path_id,
                "game_object_name": game_object_name(game_object_path_id),
                "script_path_id": script_path_id,
                "script": script,
            })

        for name in CALLBACK_NAMES:
            serialized_name_hits[name]["utf8"] += raw.count(name.encode("utf-8"))
            serialized_name_hits[name]["utf16le"] += raw.count(name.encode("utf-16le"))

        if class_name == "Button" and button_tree_error is None:
            try:
                obj.read_typetree()
            except Exception as error:
                button_tree_error = f"{type(error).__name__}: {error}"

        if class_name == "Button":
            button_name = game_object_name(game_object_path_id)
            persistent_count, calls = parse_persistent_calls(raw)
            parsed_calls = []
            for call in calls:
                target = scene.objects.get(call["target_path_id"]) if call["target_file_id"] == 0 else None
                target_raw = target.get_raw_data() if target is not None and target.type.name == "MonoBehaviour" else b""
                target_script_path_id = struct.unpack_from("<q", target_raw, 20)[0] if len(target_raw) >= 28 else None
                target_script = script_names.get(target_script_path_id, {})
                target_game_object_path_id = struct.unpack_from("<q", target_raw, 4)[0] if len(target_raw) >= 28 else None
                parsed_calls.append({
                    **call,
                    "target_component_type": target.type.name if target is not None else None,
                    "target_component_class": target_script.get("class"),
                    "target_game_object_name": game_object_name(target_game_object_path_id),
                })
            button_rows.append({
                "path_id": obj.path_id,
                "game_object_name": button_name,
                "serialized_bytes": len(raw),
                "persistent_call_count": persistent_count,
                "persistent_calls": parsed_calls,
            })

    cpp2il = CPP2IL_PATH.read_text()
    declared_methods = {
        name: cpp2il.count(f"Method: System.Void {name}()")
        for name in CALLBACK_NAMES
    }
    cpp2il_methods = {
        "path": str(CPP2IL_PATH.relative_to(PROJECT)),
        "sha256": sha256(CPP2IL_PATH),
        "declared_void_method_counts": declared_methods,
    }

    button_sizes = Counter(row["serialized_bytes"] for row in button_rows)
    button_call_profile = Counter(
        "event-tail-omitted" if row["persistent_call_count"] is None else str(row["persistent_call_count"])
        for row in button_rows
    )
    persistent_button_events = [
        {"button_path_id": row["path_id"], "button_game_object_name": row["game_object_name"], **call}
        for row in button_rows for call in row["persistent_calls"]
    ]
    if len(button_rows) != 403 or button_call_profile != {
        "event-tail-omitted": 143, "0": 247, "1": 13,
    }:
        raise ValueError(f"Button serialized layout changed: rows={len(button_rows)}, profile={button_call_profile}")
    if len(persistent_button_events) != 13 or any(
        call["method_name"] != "dis"
        or call["target_component_class"] != "dishelp"
        or call["mode"] != 1
        or call["call_state"] != 2
        for call in persistent_button_events
    ):
        raise ValueError("Unexpected persistent Button callback found")
    game_button = next((row for row in button_rows if row["game_object_name"] == "gamebt"), None)

    evidence = {
        "date": "2026-10-22",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "unity_version": scene.unity_version,
        },
        "source_files": [
            {"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in (SCENE_PATH, SCRIPT_PATH)
        ],
        "scene_inventory": {
            "game_object_count": len(game_objects),
            "mono_behaviour_count": len(mono_behaviours),
            "button_component_count": component_counts.get("Button", 0),
            "root_components": roots,
            "button_typetree_error_example": button_tree_error,
            "callback_name_scan": {
                "scope": "raw serialized MonoBehaviour payloads in level0",
                "encoding_checks": ["UTF-8", "UTF-16LE"],
                "results": serialized_name_hits,
            },
            "persistent_button_events": {
                "scope": "all serialized UnityEngine.UI.Button components in level0; UnityEvent persistent-call records decoded from raw payloads",
                "decoder_contract": {
                    "serialized_event_tail_offset": 308,
                    "tail_omitted_payload_bytes": 308,
                    "empty_call_array_payload_bytes": 312,
                    "one_persistent_call_payload_bytes": 408,
                    "call_record_fields": ["target PPtr", "target assembly type", "method name", "mode", "argument PPtr", "argument assembly type", "int", "float", "string", "bool", "call state"],
                },
                "button_count": len(button_rows),
                "payload_bytes_by_length": {str(length): count for length, count in sorted(button_sizes.items())},
                "persistent_call_count_profile": dict(button_call_profile),
                "decoded_call_count": len(persistent_button_events),
                "decoded_calls": persistent_button_events,
                "new_game_button": {
                    "game_object_name": "gamebt",
                    "path_id": game_button["path_id"] if game_button else None,
                    "persistent_call_count": game_button["persistent_call_count"] if game_button else None,
                    "serialized_bytes": game_button["serialized_bytes"] if game_button else None,
                },
                "interpretation": "The 13 serialized persistent callbacks all target dishelp.dis. The gamebt Button has no serialized event tail; this does not exclude runtime-added listeners.",
            },
        },
        "managed_listing": cpp2il_methods,
        "finding": "SCENE_BINDING_UNRESOLVED",
        "limitations": [
            "No clear-text startgame9 or newgame name was found in the scanned level0 MonoBehaviour payloads; this does not prove the scene has no callback.",
            "The persistent Button UnityEvent records were decoded from the observed raw serialized layout, but UnityPy still cannot provide a Button type tree.",
            "All 13 serialized persistent callbacks target dishelp.dis; the gamebt component has no serialized event tail, but runtime-added listeners remain outside the scene data.",
            "Runtime-added listeners, indirect delegates, other scenes, and other serialized assets are outside this audit.",
            "The root.newgame versus root.startgame9 entry route remains unverified; do not use this negative string scan to select a route.",
        ],
    }
    write_atomic(OUTPUT_PATH, json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": evidence["finding"],
        "scene": str(SCENE_PATH),
        "game_objects": len(game_objects),
        "mono_behaviours": len(mono_behaviours),
        "buttons": component_counts.get("Button", 0),
        "root_components": roots,
        "callback_name_scan": serialized_name_hits,
        "button_typetree_error_example": button_tree_error,
        "evidence": str(OUTPUT_PATH.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
