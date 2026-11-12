#!/usr/bin/env python3
"""Verify the shipped disciple-detail exile button's UnityEvent callback chain."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

import UnityPy

from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
from extract_static_game_data import add_target, adrp_target, file_offset_for_va, macho_segments


PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
UNITY = APP_DATA.parent / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP_DATA / "Managed/Metadata/global-metadata.dat"
SCENE = APP_DATA / "level0"
SCRIPT_ASSETS = APP_DATA / "globalgamemanagers.assets"
CACHE = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
ROOT_DUMP = CACHE / "root.txt"
SHOWINFO_CLOSURE_DUMP = CACHE / "root_NestedType___c__DisplayClass157_0.txt"
SHOWASK_CLOSURE_DUMP = CACHE / "root_NestedType___c__DisplayClass389_0.txt"
ROOT_MAINLOOP_COROUTINE_DUMP = CACHE / "root_NestedType__mainloop_d__332.txt"
EVENTSYSTEM_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.UI/UnityEngine/EventSystems/EventSystem.txt"
STANDALONE_INPUT_MODULE_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.UI/UnityEngine/EventSystems/StandaloneInputModule.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
LOCALIZATION_SAMPLE = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-exile-button-binding-analysis.json"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "global_metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "level0": "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
    "globalgamemanagers_assets": "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "showinfo_closure_isil": "c922d9acf6af5efcde8a3715a56bfabb516d1cbf2cda340d5ee21255eb5b89ff",
    "showask_closure_isil": "97e80d58361473083655be1412b138bc52241e1f68c617e136853ff98b1fdf53",
    "root_fields": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "traditional_chinese_localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "mainloop_coroutine_isil": "bf1a17efb60522b28a3dba104921d8acfc09473641523b04c10bb02188f177e9",
    "event_system_isil": "5764ee32f3c2c0b7309e6372cdfd40f546a18c9d2d419a926299358d02c3862f",
    "standalone_input_module_isil": "036d195d202c829896fabeaac0ea4f86176da533e7c438897461c230aaf59cdb",
}

BUTTON_GO_ID = 799
BUTTON_COMPONENT_ID = 6857
LABEL_GO_ID = 1211
LABEL_COMPONENT_ID = 5935
BUTTON_PATH_LITERAL = (0x00B89284, 0x00B89288)
CALLBACK_METHOD_HANDLE_SITE = (0x00B892E0, 0x00B892E4)
CALLBACK_METHOD_EXPECTED = "<showinfo>b__3"
CALLBACK_TYPE_EXPECTED = "<>c__DisplayClass157_0"
CALLBACK_ENTRY = 0x00BE9C3C
SHOWASK_CALL = 0x00BE9D64
EXILE_LITERAL_SITE = (0x00BE9C78, 0x00BE9C7C)
ASKEXILE_LITERAL_SITE = (0x00BE9C84, 0x00BE9C88)
YESFUNC_LITERAL_SITE = (0x00BE9D3C, 0x00BE9D40)
SHOWASK_YES_CALLBACK_ENTRY = 0x00BF41F8
ROOT_EXILE_ENTRY = 0x00B857F0
SHOWINFO0_SIGNATURE = "System.Void showinfo0(System.Int32 type = 0)"
ROOT_SHOWASK_SIGNATURE = "System.Void showask(System.String text, System.String yesfunc, System.Object yeselm = null, System.String nofunc = , System.Object noelm = null)"
ROOT_SHOWASK_WITH_NAME_SIGNATURE = "System.Void showaskwhitname(System.String[] text, System.String yesfunc, System.Object yeselm = null, System.String nofunc = , System.Object noelm = null, System.Int32 type = 0)"
EXPECTED_CALL_TARGETS = {
    0x00B89294: 0x016F8F94,  # Transform.Find
    0x00B892AC: 0x00C211A4,  # GetComponent<Button>
    0x00B892C4: 0x016FF1B0,  # Button.get_onClick
    0x00B892F4: 0x016FF29C,  # UnityAction constructor
    0x00B89308: 0x016FF37C,  # UnityEvent.AddListener
    0x00B86544: 0x016F8F94,  # showinfo0 Transform.Find("text0/bt")
    0x00B86550: 0x016E8B34,  # Component.get_gameObject
    0x00B86560: 0x016ECC84,  # GameObject.SetActive(false)
    0x00B8E6A4: 0x00B860B8,  # showinfo -> showinfo0 after listener setup
    0x00BE9D64: 0x00B92B70,  # root.showask
    0x00BF4258: 0x016E9E68,  # Component.SendMessage(receiver, method, value)
    0x00BF4270: 0x016E9F5C,  # Component.SendMessage(receiver, method)
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_u32(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def read_u64(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<Q", binary, file_offset_for_va(segments, address, 8))[0]


def direct_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    word = read_u32(binary, segments, address)
    if word & 0x7C000000 != 0x14000000:
        raise ValueError(f"{address:#x} is not B/BL: {word:#010x}")
    immediate = word & 0x03FFFFFF
    if immediate & 0x02000000:
        immediate -= 1 << 26
    return address + (immediate << 2)


def metadata_table(metadata: bytes, index: int) -> tuple[int, int]:
    if struct.unpack_from("<II", metadata, 0) != (0xFAB11BAF, 31):
        raise ValueError("expected IL2CPP global metadata version 31")
    if not 0 <= index < 31:
        raise ValueError(f"invalid metadata table index {index}")
    return struct.unpack_from("<II", metadata, 8 + index * 8)


def metadata_string(metadata: bytes, string_table: tuple[int, int], index: int) -> str:
    start, size = string_table
    if index < 0 or index >= size:
        raise ValueError(f"metadata string index out of range: {index}")
    end = metadata.find(b"\0", start + index, start + size)
    if end < 0:
        raise ValueError(f"unterminated metadata string at index {index}")
    return metadata[start + index:end].decode("utf-8", "replace")


def resolve_method_definition(metadata: bytes, method_index: int) -> dict:
    strings = metadata_table(metadata, 2)
    methods = metadata_table(metadata, 5)
    types = metadata_table(metadata, 19)
    if methods[1] % 36 or types[1] % 88:
        raise ValueError("unexpected IL2CPP v31 method/type table stride")
    method_count = methods[1] // 36
    if not 0 <= method_index < method_count:
        raise ValueError(f"method definition index {method_index} is outside {method_count} rows")
    row = methods[0] + method_index * 36
    name_index, type_index = struct.unpack_from("<ii", metadata, row)
    token = struct.unpack_from("<I", metadata, row + 24)[0]
    if not 0 <= type_index < types[1] // 88:
        raise ValueError(f"declaring type index {type_index} is out of range")
    type_row = types[0] + type_index * 88
    type_name_index, namespace_index = struct.unpack_from("<ii", metadata, type_row)
    namespace = metadata_string(metadata, strings, namespace_index)
    type_name = metadata_string(metadata, strings, type_name_index)
    return {
        "method_definition_index": method_index,
        "method_token": hex(token),
        "declaring_type": f"{namespace}.{type_name}" if namespace else type_name,
        "method_name": metadata_string(metadata, strings, name_index),
    }


def require_literal(references: list[dict], value: str, site: tuple[int, int]) -> dict:
    expected_site = [hex(site[0]), hex(site[1])]
    matches = [row for row in references
               if row.get("value") == value and row.get("reference_instructions") == expected_site]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one {value!r} literal at {expected_site}, got {matches}")
    return matches[0]


def method_body(text: str, signature: str) -> str:
    header = f"Method: {signature}"
    starts = [index for index, line in enumerate(text.splitlines()) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one method block {header!r}, found {len(starts)}")
    lines = text.splitlines()
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines))
                if lines[index].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def raw_script_map(script_file) -> dict[int, dict[str, str | int | None]]:
    result = {}
    for obj in script_file.objects.values():
        if obj.type.name != "MonoScript":
            continue
        try:
            tree = obj.read_typetree()
        except Exception:
            continue
        result[obj.path_id] = {
            "class": tree.get("m_ClassName"),
            "namespace": tree.get("m_Namespace"),
            "assembly": tree.get("m_AssemblyName"),
            "execution_order": tree.get("m_ExecutionOrder"),
        }
    return result


def main() -> None:
    input_paths = {
        "unityframework": UNITY,
        "global_metadata": METADATA,
        "level0": SCENE,
        "globalgamemanagers_assets": SCRIPT_ASSETS,
        "root_isil": ROOT_DUMP,
        "showinfo_closure_isil": SHOWINFO_CLOSURE_DUMP,
        "showask_closure_isil": SHOWASK_CLOSURE_DUMP,
        "root_fields": ROOT_FIELDS,
        "traditional_chinese_localization": LOCALIZATION_SAMPLE,
        "mainloop_coroutine_isil": ROOT_MAINLOOP_COROUTINE_DUMP,
        "event_system_isil": EVENTSYSTEM_DUMP,
        "standalone_input_module_isil": STANDALONE_INPUT_MODULE_DUMP,
    }
    source_hashes = {}
    for key, path in input_paths.items():
        actual = sha256(path)
        if actual != EXPECTED_HASHES[key]:
            raise ValueError(f"source hash changed for {path}: {actual}")
        source_hashes[key] = actual

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    env = UnityPy.load(str(SCENE), str(SCRIPT_ASSETS))
    scene = next(file for file in env.files.values() if getattr(file, "name", "") == "level0")
    script_file = next(file for file in env.files.values()
                       if getattr(file, "name", "") == "globalgamemanagers.assets")
    scripts = raw_script_map(script_file)
    objects = scene.objects
    game_objects = {obj.path_id: obj for obj in objects.values() if obj.type.name == "GameObject"}
    transforms = {obj.path_id: obj.read_typetree() for obj in objects.values()
                  if obj.type.name in ("Transform", "RectTransform")}
    transform_to_game_object = {
        path_id: tree.get("m_GameObject", {}).get("m_PathID")
        for path_id, tree in transforms.items()
    }
    parent_by_game_object = {}
    for tree in transforms.values():
        game_object_id = tree.get("m_GameObject", {}).get("m_PathID")
        parent_id = tree.get("m_Father", {}).get("m_PathID")
        parent_by_game_object[game_object_id] = transform_to_game_object.get(parent_id, 0)

    def object_name(game_object_id: int) -> str | None:
        obj = game_objects.get(game_object_id)
        return obj.read_typetree().get("m_Name") if obj else None

    def hierarchy_path(game_object_id: int) -> str:
        parts, seen = [], set()
        current = game_object_id
        while current and current not in seen:
            seen.add(current)
            parts.append(object_name(current) or f"#{current}")
            current = parent_by_game_object.get(current, 0)
        return "/".join(reversed(parts))

    label_go = game_objects.get(LABEL_GO_ID)
    button_go = game_objects.get(BUTTON_GO_ID)
    if label_go is None or button_go is None:
        raise ValueError("expected shipped label/button GameObjects are missing")
    label_path = hierarchy_path(LABEL_GO_ID)
    button_path = hierarchy_path(BUTTON_GO_ID)
    button_active_self = button_go.read_typetree().get("m_IsActive")
    if button_active_self is not False:
        raise ValueError(f"expected the serialized exile button to start inactive, got {button_active_self!r}")
    if label_path != "Canvas1/allc/info/rect/content/text0/bt/Text":
        raise ValueError(f"exile label hierarchy changed: {label_path}")
    if button_path != "Canvas1/allc/info/rect/content/text0/bt":
        raise ValueError(f"exile button hierarchy changed: {button_path}")
    if parent_by_game_object.get(LABEL_GO_ID) != BUTTON_GO_ID:
        raise ValueError("exile label is no longer a child of the verified Button GameObject")

    component_records = []
    button_component = None
    label_component = None
    for go_id, go in ((BUTTON_GO_ID, button_go), (LABEL_GO_ID, label_go)):
        for component in go.read_typetree().get("m_Component", []):
            component_id = component["component"]["m_PathID"]
            obj = objects.get(component_id)
            if obj is None or obj.type.name != "MonoBehaviour":
                continue
            raw = obj.get_raw_data()
            if len(raw) < 28:
                continue
            script_file_id = struct.unpack_from("<i", raw, 16)[0]
            script_path_id = struct.unpack_from("<q", raw, 20)[0]
            script = scripts.get(script_path_id, {}) if script_file_id == 1 else {}
            row = {"game_object_path_id": go_id, "component_path_id": component_id,
                   "class": script.get("class"), "serialized_bytes": len(raw)}
            component_records.append(row)
            if component_id == BUTTON_COMPONENT_ID:
                button_component = (obj, raw, script)
            if component_id == LABEL_COMPONENT_ID:
                label_component = (obj, raw, script)
    if button_component is None or button_component[2].get("class") != "Button":
        raise ValueError("the original Button component could not be resolved")
    if label_component is None or label_component[2].get("class") != "TextMeshProUGUI":
        raise ValueError("the original TextMeshPro label component could not be resolved")
    label_raw = label_component[1]
    serialized_label = "逐出师门"
    if serialized_label.encode("utf-8") not in label_raw:
        raise ValueError(f"the serialized TMP label no longer contains {serialized_label!r}")
    button_raw = button_component[1]
    if len(button_raw) < 312:
        raise ValueError("serialized Button event payload is too short")
    persistent_count = struct.unpack_from("<i", button_raw, 308)[0]
    if persistent_count != 0:
        raise ValueError(f"expected no serialized Button callbacks, got {persistent_count}")

    event_system_candidates = [
        obj for obj in game_objects.values()
        if obj.read_typetree().get("m_Name") == "EventSystem"
    ]
    if len(event_system_candidates) != 1:
        raise ValueError(f"expected one EventSystem GameObject, found {len(event_system_candidates)}")
    event_system_go = event_system_candidates[0]
    event_system_tree = event_system_go.read_typetree()
    event_system_components = []
    for component_ref in event_system_tree.get("m_Component", []):
        component_id = component_ref["component"]["m_PathID"]
        component = objects.get(component_id)
        if component is None or component.type.name != "MonoBehaviour":
            continue
        raw = component.get_raw_data()
        if len(raw) < 28:
            continue
        enabled = struct.unpack_from("<i", raw, 12)[0] == 1
        script_file_id = struct.unpack_from("<i", raw, 16)[0]
        script_path_id = struct.unpack_from("<q", raw, 20)[0]
        script = scripts.get(script_path_id, {}) if script_file_id == 1 else {}
        event_system_components.append({
            "class": script.get("class"),
            "namespace": script.get("namespace"),
            "assembly": script.get("assembly"),
            "execution_order": script.get("execution_order"),
            "enabled": enabled,
            "component_path_id": component_id,
        })
    by_class = {component["class"]: component for component in event_system_components}
    event_system_component = by_class.get("EventSystem")
    input_module_component = by_class.get("StandaloneInputModule")
    if not event_system_tree.get("m_IsActive"):
        raise ValueError("the shipped EventSystem GameObject is inactive")
    if not event_system_component or event_system_component["enabled"] is not True:
        raise ValueError("the shipped EventSystem component is missing or disabled")
    if event_system_component["execution_order"] != -1000:
        raise ValueError(f"EventSystem execution order changed: {event_system_component}")
    if not input_module_component or input_module_component["enabled"] is not True:
        raise ValueError("the shipped StandaloneInputModule component is missing or disabled")
    if input_module_component["execution_order"] != 0:
        raise ValueError(f"StandaloneInputModule execution order changed: {input_module_component}")

    root_text = ROOT_DUMP.read_text(encoding="utf-8")
    showinfo_closure_text = SHOWINFO_CLOSURE_DUMP.read_text(encoding="utf-8")
    showask_closure_text = SHOWASK_CLOSURE_DUMP.read_text(encoding="utf-8")
    traditional_chinese = json.loads(LOCALIZATION_SAMPLE.read_text(encoding="utf-8"))
    if traditional_chinese.get("exile") != "逐出師門":
        raise ValueError("the pinned Traditional Chinese exile label changed")
    if traditional_chinese.get("askexile") != "確定要將此人逐出師門嗎？":
        raise ValueError("the pinned Traditional Chinese exile prompt changed")
    showinfo_instructions = parse_isil_method(
        root_text, "System.Void showinfo(System.Int32 num, System.Int32 type = 0)"
    )
    showinfo_literals = scan_literal_references(binary, metadata, segments, showinfo_instructions)
    button_path_literal = require_literal(showinfo_literals, "text0/bt", BUTTON_PATH_LITERAL)

    # The listener block uses the path's Button.onClick object and adds a
    # UnityAction whose runtime MethodInfo handle is rooted at this global slot.
    method_slot = add_target(binary, CALLBACK_METHOD_HANDLE_SITE[1], 8,
                             adrp_target(binary, CALLBACK_METHOD_HANDLE_SITE[0], 8))
    method_handle = read_u64(binary, segments, method_slot)
    usage_kind = (method_handle & 0xE0000000) >> 29
    method_index = (method_handle & 0x1FFFFFFF) >> 1
    method_definition = resolve_method_definition(metadata, method_index)
    expected_type = CALLBACK_TYPE_EXPECTED
    if usage_kind != 3:
        raise ValueError(f"expected IL2CPP MethodDef usage kind 3, got {usage_kind}")
    if method_definition["declaring_type"] != expected_type or method_definition["method_name"] != CALLBACK_METHOD_EXPECTED:
        raise ValueError(f"listener MethodInfo no longer resolves to showinfo>b__3: {method_definition}")
    if f"Method: System.Void {CALLBACK_METHOD_EXPECTED}()\n\nDisassembly:\n\t0x{CALLBACK_ENTRY:08X}" not in showinfo_closure_text:
        raise ValueError("the selected native callback entry changed")

    closure_instructions = parse_isil_method(
        showinfo_closure_text, f"System.Void {CALLBACK_METHOD_EXPECTED}()"
    )

    def require_instruction(instructions: list[tuple[int, str]], address: int, fragment: str) -> str:
        matches = [line for pc, line in instructions if pc == address and fragment in line]
        if len(matches) != 1:
            raise ValueError(f"expected {fragment!r} at {address:#x}, got {matches}")
        return matches[0]

    showinfo0_instructions = parse_isil_method(root_text, SHOWINFO0_SIGNATURE)
    showinfo0_literals = scan_literal_references(binary, metadata, segments, showinfo0_instructions)
    hide_path_literal = require_literal(showinfo0_literals, "text0/bt", (0x00B86530, 0x00B86534))
    require_instruction(showinfo0_instructions, 0x00B86544, "BL 0x16F8F94")
    require_instruction(showinfo0_instructions, 0x00B86550, "BL 0x16E8B34")
    require_instruction(showinfo0_instructions, 0x00B86558, "MOVZ W1, 0x0")
    require_instruction(showinfo0_instructions, 0x00B86560, "BL 0x16ECC84")
    listener_add = require_instruction(showinfo_instructions, 0x00B89308, "BL 0x16FF37C")
    detail_refresh = require_instruction(showinfo_instructions, 0x00B8E6A4, "BL 0xB860B8")
    if 0x00B89308 >= 0x00B8E6A4:
        raise ValueError("the detail refresh no longer follows the exile-button listener setup")

    infonum_load = require_instruction(closure_instructions, 0x00BE9D20, "[X8 + 0xE4]")
    yeselm_argument = require_instruction(closure_instructions, 0x00BE9D38, "MOV X3, X0")
    if "public int infonum; //Field offset: 0xE4" not in ROOT_FIELDS.read_text(encoding="utf-8"):
        raise ValueError("root.infonum field offset changed")
    closure_literals = scan_literal_references(binary, metadata, segments, closure_instructions)
    exile_literal = require_literal(closure_literals, "exile", EXILE_LITERAL_SITE)
    askexile_literal = require_literal(closure_literals, "askexile", ASKEXILE_LITERAL_SITE)
    yesfunc_literal = require_literal(closure_literals, "exile", YESFUNC_LITERAL_SITE)
    showask_body = method_body(root_text, ROOT_SHOWASK_SIGNATURE)
    if "\nISIL:\n" not in showask_body:
        raise ValueError("root.showask is missing its ISIL argument/closure flow")
    showask_isil = showask_body.split("\nISIL:\n", 1)[1]
    if "Call root.autoselect" in showask_isil or "Call MonoBehaviour.StartCoroutine" in showask_isil:
        raise ValueError("root.showask unexpectedly starts the native auto-select coroutine")
    showask_whitname_body = method_body(root_text, ROOT_SHOWASK_WITH_NAME_SIGNATURE)
    if "\nISIL:\n" not in showask_whitname_body:
        raise ValueError("root.showaskwhitname is missing its ISIL body")
    showask_whitname_isil = showask_whitname_body.split("\nISIL:\n", 1)[1]
    autoselect_call = showask_whitname_body.find("0x00BD63D8 BL 0xBDCBEC")
    startcoroutine_native_call = showask_whitname_body.find("0x00BD63E8 BL 0x16EE078")
    coroutine_call = showask_whitname_isil.find("Call root.autoselect, X0, X1, X2")
    coroutine_start = showask_whitname_isil.find("Call MonoBehaviour.StartCoroutine, X0, X1", coroutine_call)
    if (autoselect_call < 0 or startcoroutine_native_call < autoselect_call
            or coroutine_call < 0 or coroutine_start < 0 or coroutine_call > coroutine_start):
        raise ValueError("root.showaskwhitname no longer starts root.autoselect before StartCoroutine")
    for operation in (
        "015 Move X25, X3",   # yeselm argument
        "016 Move X24, X2",   # yesfunc argument
        "070 Move X0, X19",
        "071 Move [X0+32], X25",  # yeselm at +0x20
        "074 Move X0, X19",
        "075 Move [X0+40], X24",  # yesfunc at +0x28
    ):
        if operation not in showask_isil:
            raise ValueError(f"root.showask argument-to-closure store changed: {operation}")
    closure_isil = showinfo_closure_text.split("\nISIL:\n", 1)[1]
    if "Call root.showask, X0, X1, X2, X3, X4, X5" not in closure_isil:
        raise ValueError("showinfo>b__3 no longer calls root.showask")

    showask_callback_body = method_body(showask_closure_text, "System.Void <showask>b__0()")
    if "\nISIL:\n" not in showask_callback_body:
        raise ValueError("showask confirmation callback is missing its ISIL body")
    showask_callback_isil = showask_callback_body.split("\nISIL:\n", 1)[1]
    if "Call Component.SendMessage, X0, X1, X2" not in showask_callback_isil:
        raise ValueError("showask confirmation callback no longer uses Component.SendMessage(receiver, method, value)")
    root_fields_text = ROOT_FIELDS.read_text(encoding="utf-8")
    for field in (
        "public int num; //Field offset: 0x28",
        "public string yesfunc; //Field offset: 0x28",
        "public object yeselm; //Field offset: 0x20",
    ):
        if field not in root_fields_text:
            raise ValueError(f"pinned closure field layout changed: {field}")
    if "private void exile(int num) { }" not in ROOT_FIELDS.read_text(encoding="utf-8"):
        raise ValueError("root.exile(int) declaration is missing from the pinned managed listing")
    if f"Method: System.Void exile(System.Int32 num)\n\nDisassembly:\n\t0x{ROOT_EXILE_ENTRY:08X}" not in root_text:
        raise ValueError("root.exile native method entry changed")
    if f"Method: System.Void <showask>b__0()\n\nDisassembly:\n\t0x{SHOWASK_YES_CALLBACK_ENTRY:08X}" not in showask_closure_text:
        raise ValueError("showask confirmation callback native entry changed")
    call_targets = {}
    for site, expected in EXPECTED_CALL_TARGETS.items():
        actual = direct_branch_target(binary, segments, site)
        if actual != expected:
            raise ValueError(f"native BL target changed at {site:#x}: {actual:#x} != {expected:#x}")
        call_targets[hex(site)] = hex(actual)

    event_system_text = EVENTSYSTEM_DUMP.read_text(encoding="utf-8")
    input_module_text = STANDALONE_INPUT_MODULE_DUMP.read_text(encoding="utf-8")
    coroutine_text = ROOT_MAINLOOP_COROUTINE_DUMP.read_text(encoding="utf-8")
    event_system_update = method_body(event_system_text, "System.Void Update()")
    input_module_process = method_body(input_module_text, "System.Void Process()")
    coroutine_move_next = method_body(coroutine_text, "System.Boolean MoveNext()")
    if "0x0194D67C LDR X9, [X8 + 0x248]" not in event_system_update \
            or "0x0194D684 BLR X9" not in event_system_update:
        raise ValueError("EventSystem.Update active-input-module virtual dispatch changed")
    if "0x01954454 STP X20, X19" not in input_module_process:
        raise ValueError("StandaloneInputModule.Process native entry changed")
    mainloop_call = coroutine_move_next.find("Call root.mainloop0")
    wait_call = coroutine_move_next.find("Call WaitForSeconds..ctor")
    if mainloop_call < 0 or wait_call < 0 or mainloop_call >= wait_call:
        raise ValueError("mainloop coroutine no longer calls mainloop0 before yielding WaitForSeconds")
    mainloop0_body = method_body(root_text, "System.Void mainloop0()")
    showlrect0_body = method_body(root_text, "System.Void showlrect0()")
    if "Call root.showlrect0" not in mainloop0_body or "Call root.redate" not in showlrect0_body:
        raise ValueError("mainloop0 -> showlrect0 -> redate cache-refresh chain changed")

    evidence = {
        "evidence_version": 1,
        "finding": "STATIC_LISTENER_CHAIN_AND_HIDDEN_DETAIL_CONTROL_VERIFIED",
        "target": {"application": "/Applications/建立门派.app/Wrapper/ProductName.app",
                   "bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4",
                   "architecture": "arm64", "unity_version": scene.unity_version},
        "source_hashes": source_hashes,
        "scene_button": {
            "serialized_label": serialized_label,
            "traditional_chinese_localized_label": traditional_chinese["exile"],
            "label_game_object_path_id": LABEL_GO_ID,
            "label_component_path_id": LABEL_COMPONENT_ID,
            "label_component_class": label_component[2].get("class"),
            "label_hierarchy_path": label_path,
            "button_game_object_path_id": BUTTON_GO_ID,
            "button_component_path_id": BUTTON_COMPONENT_ID,
            "button_component_class": button_component[2].get("class"),
            "button_hierarchy_path": button_path,
            "serialized_active_self": button_active_self,
            "serialized_persistent_call_count": persistent_count,
            "interpretation": "The scene button starts inactive and serializes no persistent listener. root.showinfo installs the runtime listener, then calls root.showinfo0; the hash-pinned showinfo0 path finds text0/bt and calls GameObject.SetActive(false) when the path resolves. Thus the normal detail refresh leaves the control hidden in the statically traced flow; live click behavior is not observed.",
            "component_inventory": component_records,
        },
        "year_refresh_order": {
            "status": "DERIVED_STATIC_CODE_AND_UNITY_2022_3_LIFECYCLE",
            "scene_event_system": {
                "game_object_path_id": event_system_go.path_id,
                "active_in_scene": event_system_tree["m_IsActive"],
                "components": event_system_components,
            },
            "event_dispatch": {
                "phase": "EventSystem.Update",
                "active_module_dispatch_instruction_range": ["0x0194D67C", "0x0194D684"],
                "virtual_method_slot": "0x248",
                "input_module_method": "StandaloneInputModule.Process()",
                "evidence_files": [
                    ".research-cache/cpp2il-isil/IsilDump/UnityEngine.UI/UnityEngine/EventSystems/EventSystem.txt",
                    ".research-cache/cpp2il-isil/IsilDump/UnityEngine.UI/UnityEngine/EventSystems/StandaloneInputModule.txt",
                ],
                "corroborating_source": "https://github.com/Unity-Technologies/uGUI/blob/main/com.unity.ugui/Runtime/UGUI/EventSystem/EventSystem.cs",
            },
            "mainloop_coroutine": {
                "order": ["root.mainloop0()", "yield WaitForSeconds"],
                "cache_refresh_chain": "root.mainloop0 -> root.showlrect0 -> root.redate",
                "evidence_file": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__mainloop_d__332.txt",
            },
            "derived_same_frame_result": "When the confirmation click is dispatched in EventSystem.Update on a frame where the mainloop coroutine's WaitForSeconds is due, root.exile reads the existing root.ints['year'] cache first; the coroutine resumes after all Update functions and then mainloop0/showlrect0/redate refreshes that cache.",
            "engine_lifecycle_reference": "https://docs.unity3d.com/2022.3/Documentation/Manual/ExecutionOrder.html",
            "interpretation_limit": "This is a lifecycle-based derivation from the shipped scene and hash-pinned native code, not a controlled live click; it identifies the pre-refresh cache rule but not a recorded original-app boundary click.",
        },
        "runtime_listener_binding": {
            "managed_owner": "root.showinfo(System.Int32 num, System.Int32 type = 0)",
            "button_transform_find_path": button_path_literal,
            "native_button_lookup_and_add_listener": {
                "path_lookup_adrp_add": [hex(value) for value in BUTTON_PATH_LITERAL],
                "transform_find_call": "0x00B89294",
                "button_onclick_listener_setup": ["Button.get_onClick", "UnityAction..ctor", "UnityEvent.AddListener"],
                "unity_action_constructor_call": "0x00B892F4",
                "unity_event_add_listener_call": "0x00B89308",
                "method_info_global_slot": hex(method_slot),
                "method_info_usage_handle": hex(method_handle),
                "metadata_usage_kind": "MethodDef",
                "metadata_method": method_definition,
                "native_callback_entry": hex(CALLBACK_ENTRY),
                "raw_arm64_call_targets": {key: call_targets[key] for key in (hex(x) for x in [0x00B89294, 0x00B892AC, 0x00B892C4, 0x00B892F4, 0x00B89308])},
            },
        },
        "runtime_visibility": {
            "status": "HIDDEN_AFTER_DETAIL_REFRESH",
            "button_path": hide_path_literal,
            "setter_method": SHOWINFO0_SIGNATURE,
            "path_lookup_call": "0x00B86544",
            "set_active_false_argument": "0x00B86558",
            "set_active_call": "0x00B86560",
            "listener_add_call_before_detail_refresh": "0x00B89308",
            "detail_refresh_call": "0x00B8E6A4",
            "raw_arm64_call_targets": {key: call_targets[key] for key in (hex(x) for x in [0x00B86544, 0x00B86550, 0x00B86560, 0x00B8E6A4])},
            "scope": "The false setter follows successful path/component resolution without a gameplay-state predicate; this proves the static refresh result, not a live interaction.",
            "live_click_observation": "NOT_OBSERVED",
        },
        "confirmation_and_dispatch": {
            "callback": "root+<>c__DisplayClass157_0.<showinfo>b__3()",
            "localized_confirmation_key": "askexile",
            "localized_confirmation_text": "確定要將此人逐出師門嗎？",
            "confirmation_action_method_name": "exile",
            "confirmation_sendmessage": "root.SendMessage(\"exile\", root.infonum)",
            "selected_person_id_source": {"field": "root.infonum", "offset": "+0xE4", "callback_instruction": infonum_load, "showask_yeselm_instruction": yeselm_argument},
            "showask_call": hex(SHOWASK_CALL),
            "raw_arm64_showask_call_target": call_targets[hex(SHOWASK_CALL)],
            "showask_confirmation_handler": {
                "managed_callback": "root+<>c__DisplayClass389_0.<showask>b__0()",
                "native_entry": hex(SHOWASK_YES_CALLBACK_ENTRY),
                "dispatch": "Component.SendMessage(receiver, yesfunc, yeselm)",
                "captured_yesfunc_field": "<>c__DisplayClass389_0.yesfunc at +0x28",
                "captured_yeselm_field": "<>c__DisplayClass389_0.yeselm at +0x20",
                "raw_arm64_sendmessage_targets": {hex(0x00BF4258): call_targets[hex(0x00BF4258)], hex(0x00BF4270): call_targets[hex(0x00BF4270)]},
            },
            "root_exile_method": {
                "signature": "root.exile(System.Int32 num)",
                "native_entry": hex(ROOT_EXILE_ENTRY),
            },
            "literal_evidence": {
                "button_path": button_path_literal,
                "exile_action": exile_literal,
                "confirmation_prompt_key": askexile_literal,
                "sendmessage_action_name": yesfunc_literal,
            },
        },
        "confirmation_countdown": {
            "status": "STATIC_ROUTE_DIFFERENCE_VERIFIED",
            "exile_confirmation_path": "root.showinfo callback -> root.showask -> Yes/No listeners; the complete hash-pinned root.showask body contains no root.autoselect call or StartCoroutine call.",
            "countdown_prompt_path": "root.showaskwhitname -> root.autoselect -> StartCoroutine; the matching 60-second/immediate mode behavior is pinned by native-autoselect-analysis.json.",
            "exile_countdown": "NOT_STARTED_BY_ROOT_SHOWASK",
            "autoselect_mode_changes_exile_prompt": False,
            "showask_native_call_target": call_targets[hex(SHOWASK_CALL)],
            "showaskwhitname_autoselect_call": {"site": "0xbd63d8", "target": "0xbdcbec"},
            "showaskwhitname_startcoroutine_call": "0x00BD63E8",
            "runtime_limit": "This resolves the native call-path behavior statically; it does not claim a live original-app exile prompt was triggered or visually compared.",
        },
        "year_capture": {
            "status": "DERIVED_PRE_REFRESH_CACHE_CAPTURE",
            "value_source": "The current root.ints['year'] cache at the root.exile call; the UnityEvent confirmation callback runs in EventSystem.Update before the WaitForSeconds coroutine continuation that invokes mainloop0/showlrect0/redate.",
            "reason": "Shipped EventSystem.Update dispatches its active StandaloneInputModule.Process; the shipped mainloop coroutine calls root.mainloop0 before yielding WaitForSeconds. Unity 2022.3 documents that a WaitForSeconds coroutine resumes after all Update functions for that frame. Therefore, when both phases coincide, the click captures the prior cache before that frame's refresh.",
            "native_live_boundary_click": "NOT_OBSERVED",
        },
        "limitations": [
            "This verifies the shipped scene and hash-pinned IL2CPP code path statically; a normal detail refresh hides the button after attaching its listener, but no original-app live click or state outside that refresh flow was observed.",
            "The same-frame order is derived from shipped native code plus Unity 2022.3 lifecycle documentation; no controlled original-app boundary click was captured.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"finding": evidence["finding"], "button_path": button_path,
                      "callback": method_definition, "method_handle": hex(method_handle),
                      "confirm_key": "askexile", "sendmessage": evidence["confirmation_and_dispatch"]["confirmation_sendmessage"],
                      "year_capture": evidence["year_capture"]["status"],
                      "output": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
