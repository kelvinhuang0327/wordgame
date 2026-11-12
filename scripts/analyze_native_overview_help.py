#!/usr/bin/env python3
"""Pin the original overview guide resource, scene button, and prototype binding."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
PRODUCT_APP = APP_DATA.parent
SCENE = APP_DATA / "level0"
SCRIPT_ASSETS = APP_DATA / "globalgamemanagers.assets"
UNITYFRAMEWORK = PRODUCT_APP / "Frameworks/UnityFramework.framework/UnityFramework"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_DECLARATIONS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
DNS_DECLARATIONS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
PERSON_DECLARATIONS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
AUTO_RECRUITMENT_ANALYSIS = PROJECT / "research/evidence/native-autorecruitment-analysis.json"
MYDICSTRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicstring.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
METADATA = APP_DATA / "Managed/Metadata/global-metadata.dat"
PROTOTYPE_CONTENT = PROJECT / "src/native-help-content.mjs"
PROTOTYPE_TOOLTIP = PROJECT / "src/native-overview-help.mjs"
PROTOTYPE_UI = PROJECT / "src/main.mjs"
UI_TEST = PROJECT / "test/ui.test.mjs"
OUTPUT = PROJECT / "research/evidence/native-overview-help-analysis.json"
HOME_DYNAMIC_ANALYSIS = PROJECT / "research/evidence/native-home-page-dynamic-values-analysis.json"
POPULATION_ANALYSIS = PROJECT / "research/evidence/native-population-capacity-analysis.json"
PROTOTYPE_DATA = PROJECT / "src/data.mjs"

EXPECTED_HASHES = {
    SCENE: "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
    SCRIPT_ASSETS: "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    UNITYFRAMEWORK: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    LOCALIZATION: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    ROOT_DECLARATIONS: "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    DNS_DECLARATIONS: "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    PERSON_DECLARATIONS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    MYDICSTRING_ISIL: "d684875b887ede57e4337da890ab48d4c1f6a8e1e54f3f8c291d3926abb2eb6a",
    STRING_ISIL: "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
}
EXPECTED_HELP = (
    "所有<color=#FFF670>黃色</color>的文字都可以點擊查看詳細\n"
    "開始的時候，請以生產還春丹補充武力值來反覆前往不危險的區域進行除魔衛道，以此積攢初始的素材吧\n"
    "手動編隊介面可以順便使用還春丹補充隊員的武力值\n"
    "為了宗門而儘早開始煉製法寶，然後給所有人裝上加強的裝備吧\n"
    "少許積攢一些基礎素材後，可以考慮將主峰修葺一下，這樣就可以派遣外門弟子自動生產素材了\n"
    "想要生產高級素材和讓內門弟子自動煉製丹藥法器，就修葺對應的峰吧\n"
    "一開始的資源太少，將提升突破率的丹藥集中給宗門中天賦更好的弟子以確保宗門的延續吧\n"
    "不在宗門內擔任職位的弟子每旬要領取靈石來輔助修煉，所以宗門的擴張速度也要適度，一下子增加太多弟子，可能會養不起呢"
)
CALLBACK = "Method: System.Void <showlrect>b__96_0()"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_script_names(script_file) -> dict[int, dict[str, str | None]]:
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
        }
    return result


def main() -> None:
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"source hash mismatch for {path}: expected {expected}, got {actual}")

    localized = json.loads(LOCALIZATION.read_text(encoding="utf-8"))
    native_text = localized.get("helpcontent")
    if native_text != EXPECTED_HELP:
        raise ValueError("localized helpcontent changed from the pinned Traditional Chinese text")

    env = UnityPy.load(str(SCENE), str(SCRIPT_ASSETS))
    scene = next(file for file in env.files.values() if getattr(file, "name", "") == "level0")
    script_file = next(file for file in env.files.values()
                       if getattr(file, "name", "") == "globalgamemanagers.assets")
    scripts = read_script_names(script_file)
    game_objects = {obj.path_id: obj for obj in scene.objects.values()
                    if obj.type.name == "GameObject"}
    transforms = {obj.path_id: obj.read_typetree() for obj in scene.objects.values()
                  if obj.type.name in ("Transform", "RectTransform")}

    def object_name(path_id: int) -> str | None:
        obj = game_objects.get(path_id)
        return obj.read_typetree().get("m_Name") if obj else None

    game_object_by_transform = {}
    for transform_id, tree in transforms.items():
        game_object_id = tree.get("m_GameObject", {}).get("m_PathID")
        game_object_by_transform[transform_id] = game_object_id
    parent_by_game_object = {}
    for tree in transforms.values():
        game_object_id = tree.get("m_GameObject", {}).get("m_PathID")
        parent_id = tree.get("m_Father", {}).get("m_PathID")
        parent_by_game_object[game_object_id] = game_object_by_transform.get(parent_id, 0)

    def hierarchy_path(game_object_id: int) -> str:
        names = []
        seen = set()
        current = game_object_id
        while current and current not in seen:
            seen.add(current)
            name = object_name(current)
            if name:
                names.append(name)
            current = parent_by_game_object.get(current, 0)
        return "/".join(reversed(names))

    help_buttons = []
    for obj in scene.objects.values():
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        if len(raw) < 28:
            continue
        game_object_id = struct.unpack_from("<q", raw, 4)[0]
        script_file_id = struct.unpack_from("<i", raw, 16)[0]
        script_path_id = struct.unpack_from("<q", raw, 20)[0]
        script = scripts.get(script_path_id, {}) if script_file_id == 1 else {}
        path = hierarchy_path(game_object_id)
        if script.get("class") == "Button" and path.endswith("/text0/helpbt"):
            serialized_bytes = len(raw)
            if serialized_bytes == 308:
                persistent_call_count = None
            elif serialized_bytes >= 312:
                persistent_call_count = struct.unpack_from("<i", raw, 308)[0]
                if persistent_call_count < 0 or persistent_call_count > 32:
                    raise ValueError(f"invalid helpbt serialized callback count {persistent_call_count}")
            else:
                raise ValueError(f"unexpected helpbt Button payload length {serialized_bytes}")
            help_buttons.append({
                "component_path_id": obj.path_id,
                "game_object_path_id": game_object_id,
                "class": script["class"],
                "hierarchy_path": path,
                "serialized_bytes": serialized_bytes,
                "persistent_call_count": persistent_call_count,
            })
    expected_button_path = "Canvas/root/lrect/content/text0/helpbt"
    if len(help_buttons) != 1 or help_buttons[0]["hierarchy_path"] != expected_button_path:
        raise ValueError(f"expected one original guide button at {expected_button_path}, got {help_buttons}")
    if help_buttons[0]["persistent_call_count"] not in (None, 0):
        raise ValueError(f"expected no serialized helpbt callback, got {help_buttons[0]['persistent_call_count']}")

    isil = ROOT_ISIL.read_text(encoding="utf-8")
    callback_start = isil.find(CALLBACK)
    if callback_start < 0:
        raise ValueError("native root.showlrect guide callback was not found")
    callback_end = isil.find("\nMethod: ", callback_start + len(CALLBACK))
    callback_body = isil[callback_start:callback_end if callback_end >= 0 else None]
    if "Call root.showtip, X0, X1" not in callback_body:
        raise ValueError("guide callback no longer forwards its resolved text to root.showtip")

    native_content = PROTOTYPE_CONTENT.read_text(encoding="utf-8")
    prototype_ui = PROTOTYPE_UI.read_text(encoding="utf-8")
    prototype_tooltip = PROTOTYPE_TOOLTIP.read_text(encoding="utf-8")
    ui_test = UI_TEST.read_text(encoding="utf-8")
    expected_plain = [line.replace("<color=#FFF670>", "").replace("</color>", "")
                      for line in EXPECTED_HELP.splitlines()]
    for paragraph in expected_plain:
        if paragraph not in native_content:
            raise ValueError(f"prototype is missing native help paragraph: {paragraph}")
    for required in ("native-help-open", "native-help-close", "data-native-help-key=\"helpcontent\""):
        if required not in prototype_ui:
            raise ValueError(f"prototype UI binding is missing: {required}")
    if "overview opens the localized native guide without changing the save" not in ui_test:
        raise ValueError("focused source-backed UI acceptance test is missing")

    sys.path.insert(0, str(PROJECT / "scripts"))
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from extract_static_game_data import branch_target, macho_segments

    binary = UNITYFRAMEWORK.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    row_callbacks = {
        3: ("allneimen", "text3/textbt/Text"),
        4: ("waimenmax", "text4/textbt/Text"),
        5: ("waimenspeed", "text5/textbt/Text"),
        6: ("peoplespeed", "text6/textbt/Text"),
        7: ("peoples", "text7/textbt/Text"),
    }
    callback_rows = []
    for callback_index, (key, value_path) in row_callbacks.items():
        signature = f"System.Void <showlrect>b__96_{callback_index}()"
        instructions = parse_isil_method(isil, signature)
        body_start = isil.index(f"Method: {signature}")
        body_end = isil.find("\nMethod: ", body_start + 1)
        body = isil[body_start:body_end if body_end >= 0 else None]
        if "Call mydicstring.get_Item, X0, X1" not in body or "Call root.showtip, X0, X1" not in body:
            raise ValueError(f"overview callback {signature} no longer resolves and displays help text")
        references = scan_literal_references(binary, metadata, segments, instructions)
        matching = [row for row in references if row["value"] == key]
        if len(matching) != 2:
            raise ValueError(f"overview callback {signature} no longer reads the expected {key!r} key twice")
        callback_rows.append({
            "callback": f"root.<showlrect>b__96_{callback_index}",
            "help_dictionary_key": key,
            "matching_value_text_path": value_path,
            "path_link_confidence": "derived from the shared help key and showlrect0 value path; original-app click replay was not performed",
            "calls": "mydicstring.get_Item(key) -> root.showtip(text)",
            "callback_key_literal_references": [row["reference_instructions"] for row in matching],
        })

    speed_method = parse_isil_method(isil, "System.String waimenspeeds()")
    speed_references = scan_literal_references(binary, metadata, segments, speed_method)
    speed_help_text = localized.get("help_waimenspeed")
    if speed_help_text != "從庇護民眾中每年獲取外門弟子":
        raise ValueError("native waimenspeed tooltip resource changed")
    if not any(row["value"] == "help_waimenspeed" for row in speed_references):
        raise ValueError("root.waimenspeeds no longer reads the help_waimenspeed source string")
    speed_body_start = isil.index("Method: System.String waimenspeeds()")
    speed_body_end = isil.find("\nMethod: ", speed_body_start + 1)
    speed_body = isil[speed_body_start:speed_body_end if speed_body_end >= 0 else None]
    if "Call mydicstring.set_Item" not in speed_body or "native-overview-tooltip-open" not in prototype_ui:
        raise ValueError("native annual outer-disciple help projection is missing its source or UI action")
    if speed_help_text not in prototype_tooltip or "resourceKey: 'help_waimenspeed'" not in prototype_tooltip:
        raise ValueError("prototype waimenspeed help content is not pinned to its resource key and exact text")
    overview_bindings = scan_literal_references(
        binary, metadata, segments, parse_isil_method(isil, "System.Void showlrect0()")
    )
    overview_value_paths = {row["value"] for row in overview_bindings}
    for _, value_path in row_callbacks.values():
        if value_path not in overview_value_paths:
            raise ValueError(f"native overview value path {value_path!r} is not source-bound")

    # allneimen is not a static localized paragraph. root.ctoday builds it
    # from runtime state and helper strings, so pin the builder before adding
    # any UI projection of its tooltip.
    allneimen_signature = "System.Void ctoday()"
    allneimen_method = parse_isil_method(isil, allneimen_signature)
    allneimen_instructions = dict(allneimen_method)
    allneimen_references = scan_literal_references(
        binary, metadata, segments, allneimen_method
    )
    if allneimen_instructions.get(0x00BCF25C) != "BL 0xA549C4":
        raise ValueError("root.ctoday no longer allocates the pinned allneimen string array")
    if allneimen_instructions.get(0x00BCF254) != "LDR X0, [X8]" or allneimen_instructions.get(0x00BCF250) != "ADD X8, X8, 0x250":
        raise ValueError("root.ctoday allneimen array allocation setup changed")
    if allneimen_instructions.get(0x00BCF258) != "MOVZ W1, 0x8":
        raise ValueError("root.ctoday allneimen builder is no longer an eight-element array")

    allneimen_calls = {
        0x00BCF27C: (0x00B3CF6C, "mydicstring.get_Item(System.String i)"),
        0x00BCF2D8: (0x00DF466C, "System.String Concat(System.String str0, System.String str1)"),
        0x00BCF4B8: (0x00E00EB4, "System.String Concat(System.String[] values)"),
        0x00BCF4D4: (0x00B3D03C, "mydicstring.set_Item(System.String i, System.String value)"),
    }
    for call_site, (target, _) in allneimen_calls.items():
        if branch_target(binary, segments, call_site) != target:
            raise ValueError(f"root.ctoday allneimen call target changed at {call_site:#x}")
        if allneimen_instructions.get(call_site, "").lower() != f"bl 0x{target:x}":
            raise ValueError(f"root.ctoday ISIL call target changed at {call_site:#x}")

    helper_methods = [
        (MYDICSTRING_ISIL, "System.String get_Item(System.String i)", 0x00B3CF6C),
        (MYDICSTRING_ISIL, "System.Void set_Item(System.String i, System.String value)", 0x00B3D03C),
        (STRING_ISIL, "System.String Concat(System.String str0, System.String str1)", 0x00DF466C),
        (STRING_ISIL, "System.String Concat(System.String[] values)", 0x00E00EB4),
    ]
    for helper_path, signature, expected_entry in helper_methods:
        helper_body = parse_isil_method(helper_path.read_text(encoding="utf-8"), signature)
        if helper_body[0][0] != expected_entry:
            raise ValueError(f"native helper entry changed for {signature}")

    root_declarations = ROOT_DECLARATIONS.read_text(encoding="utf-8")
    if "private Int32[] ctl; //Field offset: 0x298" not in root_declarations:
        raise ValueError("root.ctoday's dynamic count source is no longer pinned as root.ctl")
    if allneimen_instructions.get(0x00BCF318) != "LDR X8, [X19 + 0x298]":
        raise ValueError("root.ctoday no longer reads root.ctl in the allneimen builder")
    allneimen_builder_instructions = {
        0x00BCE3BC: "LDR X2, [X20]",
        0x00BCE3C4: "BL 0xB3D03C",
        0x00BCEF6C: "LDR W11, [X11 + 0x20]",
        0x00BCEF70: "CMP W11, 0x1",
        0x00BCEF74: "B.LT 0xBCEEE0",
        0x00BCEF90: "LDR W8, [X8 + 0x20]",
        0x00BCEF94: "CMP W8, 0x1",
        0x00BCEF98: "B.LT 0xBCF248",
        0x00BCF2F8: "BL 0xCC027C",
        0x00BCF318: "LDR X8, [X19 + 0x298]",
        0x00BCF33C: "BL 0xF5955C",
        0x00BCF388: "BL 0xCC027C",
        0x00BCF3D4: "BL 0xCC027C",
        0x00BCF3FC: "LDR X8, [X8 + 0x278]",
        0x00BCF420: "BL 0xF5955C",
        0x00BCF46C: "BL 0xCC027C",
        0x00BCF4B8: "BL 0xE00EB4",
        0x00BCF4D4: "BL 0xB3D03C",
    }
    for instruction, expected in allneimen_builder_instructions.items():
        if allneimen_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.ctoday allneimen output instruction changed at {instruction:#x}")

    ctl1_counter_instructions = {
        0x00BCEC7C: "LDR W8, [X21 + 0x90]",
        0x00BCEC80: "CMP W8, 0x1",
        0x00BCEC84: "B.LT 0xBCECA4",
        0x00BCECA4: "LDR X8, [X19 + 0x2A0]",
        0x00BCECBC: "ADD X8, X8, X9, 0x2, LSL",
        0x00BCECC0: "LDR W9, [X8 + 0x20]",
        0x00BCECC4: "ADD W9, W9, 0x1",
        0x00BCECC8: "STR W9, [X8 + 0x20]",
    }
    for instruction, expected in ctl1_counter_instructions.items():
        if allneimen_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.ctoday ctl1 eligibility counter changed at {instruction:#x}")

    array_slots = [
        {"index": 0, "store_instruction": "0x00BCF294", "source": "root.helps.get_Item(\"allneimen\")"},
        {"index": 1, "store_instruction": "0x00BCF310", "source": "dns.af.get_Item(\"level_l\" + index)"},
        {"index": 2, "store_instruction": "0x00BCF354", "source": "root.ctl[index].ToString()"},
        {"index": 3, "store_instruction": "0x00BCF3A0", "source": "dns.af.get_Item(\"helpallneimen0\")"},
        {"index": 4, "store_instruction": "0x00BCF3EC", "source": "dns.af.get_Item(\"helpallneimen1\")"},
        {"index": 5, "store_instruction": "0x00BCF438", "source": "dns.apprentice[index].ToString()"},
        {"index": 6, "store_instruction": "0x00BCF484", "source": "dns.af.get_Item(\"helpallneimen2\")"},
        {"index": 7, "store_instruction": "0x00BCF4A8", "source": "newline literal"},
    ]
    expected_stores = {
        0x00BCF294: "STR X1, [X0 + 0x20]!",
        0x00BCF310: "STR X1, [X0 + 0x28]!",
        0x00BCF354: "STR X1, [X0 + 0x30]!",
        0x00BCF3A0: "STR X1, [X0 + 0x38]!",
        0x00BCF3EC: "STR X1, [X0 + 0x40]!",
        0x00BCF438: "STR X1, [X0 + 0x48]!",
        0x00BCF484: "STR X1, [X0 + 0x50]!",
        0x00BCF4A8: "STR X1, [X0 + 0x58]!",
    }
    for instruction, expected in expected_stores.items():
        if allneimen_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.ctoday allneimen array slot changed at {instruction:#x}")
    dns_declarations = DNS_DECLARATIONS.read_text(encoding="utf-8")
    person_declarations = PERSON_DECLARATIONS.read_text(encoding="utf-8")
    if "public static Dictionary<String, String> af; //Field offset: 0x18" not in dns_declarations:
        raise ValueError("dns.af localization dictionary field is no longer pinned")
    if "public static Int32[] apprentice; //Field offset: 0x278" not in dns_declarations:
        raise ValueError("dns.apprentice per-realm apprentice limit table is no longer pinned")
    if "private Int32[] ctl1; //Field offset: 0x2A0" not in root_declarations:
        raise ValueError("root.ctoday's second per-level eligibility counter is no longer pinned")
    if "public int _job; //Field offset: 0x90" not in person_declarations:
        raise ValueError("person._job source for the ctl1 eligibility predicate is no longer pinned")
    auto_recruitment = json.loads(AUTO_RECRUITMENT_ANALYSIS.read_text(encoding="utf-8"))
    apprentice_table = auto_recruitment["route"]["live_apprentice_limit"]["native_limit_table"]
    expected_apprentice_limits = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]
    if apprentice_table.get("values_by_level_l") != expected_apprentice_limits:
        raise ValueError("dns.apprentice values used by allneimen changed from the hash-pinned native table")
    if apprentice_table.get("field_rva_sha256") != "75be9a630f6d4877a7882aaa5de079889f43d9ae4174910ff6120c81f31d2e47":
        raise ValueError("dns.apprentice FieldRVA source changed")
    if [localized.get(f"level_l{index}") for index in range(10)] != [
        "練氣", "築基", "金丹", "元嬰", "出竅", "分神", "合體", "渡劫", "大乘", "飛升",
    ] or "level_l10" in localized:
        raise ValueError("the localized allneimen level labels no longer cover exactly indices 0..9")
    newline = next((row for row in allneimen_references
                    if row["value"] == "\n" and row["reference_instructions"][0] == "0xbcf498"), None)
    if newline is None:
        raise ValueError("root.ctoday allneimen output no longer ends each generated line with a newline")
    if not any(row["value"] == "allneimen" and row["reference_instructions"][0] == "0xbce3b0"
               for row in allneimen_references):
        raise ValueError("root.ctoday no longer initializes the allneimen help key before appending level rows")
    if not any(row["value"] == "" and row["reference_instructions"][0] == "0xbce360"
               for row in allneimen_references):
        raise ValueError("root.ctoday no longer seeds the dynamic allneimen help map with an empty string")

    allneimen_help_keys = {
        "helpallneimen0": {"text": localized.get("helpallneimen0"), "builder_reference": 0x00BCF36C},
        "helpallneimen1": {"text": localized.get("helpallneimen1"), "builder_reference": 0x00BCF3B8},
        "helpallneimen2": {"text": localized.get("helpallneimen2"), "builder_reference": 0x00BCF450},
    }
    for key, details in allneimen_help_keys.items():
        if not details["text"]:
            raise ValueError(f"localized allneimen source fragment {key!r} is missing")
        if not any(
            row["value"] == key and row["reference_instructions"][0] == hex(details["builder_reference"])
            for row in allneimen_references
        ):
            raise ValueError(f"root.ctoday no longer reads {key!r} at its pinned builder site")
    if not any(
        row["value"] == "allneimen" and row["reference_instructions"][0] == "0xbcf268"
        for row in allneimen_references
    ) or not any(
        row["value"] == "allneimen" and row["reference_instructions"][0] == "0xbcf4c0"
        for row in allneimen_references
    ):
        raise ValueError("root.ctoday no longer reads and writes the allneimen help dictionary key")

    allneimen_builder = {
        "method": "root.ctoday()",
        "method_source_sha256": sha256(ROOT_ISIL),
        "help_dictionary_key": "allneimen",
        "string_array": {
            "allocation_instruction": "0x00BCF258",
            "length": 8,
            "element_allocation_call": "0x00BCF25C -> 0x00A549C4",
        },
        "calls": [
            {"instruction": hex(call_site), "target": hex(target), "managed_method": method}
            for call_site, (target, method) in allneimen_calls.items()
        ],
        "localized_fragments": [
            {"key": key, **details, "builder_reference": hex(details["builder_reference"])}
            for key, details in allneimen_help_keys.items()
        ],
        "output_shape": {
            "array_slots": array_slots,
            "format": "{localized level}{root.ctl[level]}人各可收{dns.apprentice[level]}名弟子\n",
            "initial_help_value": "",
            "emit_condition": "root.ctl[level] >= 1 and root.ctl1[level] >= 1",
            "counter_semantics": {
                "root.ctl": "increments for each person satisfying _live=true, ispet=false, _guest=false, _fly=false, and _leave=false",
                "root.ctl1": "increments for the same five-filter subset only when person._job < 1; 0x00BCEC84 branches to the ctl1[level] increment at 0x00BCECA4..0x00BCECC8",
                "person_job_field": "person._job Int32 at +0x90",
            },
            "counter_fields": [
                {"field": "root.ctl", "offset": "0x298", "value_slot": 2},
                {"field": "root.ctl1", "offset": "0x2A0", "purpose": "per-level line-emission guard"},
            ],
            "level_name_dictionary": "dns.af at static field offset 0x18, key level_l + level index",
            "apprentice_limit_table": {
                "field": "dns.apprentice", "offset": "0x278", "value_slot": 5,
                "values_by_level_l": apprentice_table["values_by_level_l"],
                "field_rva_sha256": apprentice_table["field_rva_sha256"],
                "rendered_level_indices": list(range(10)),
            },
            "newline_literal_reference": "0x00BCF498",
        },
        "runtime_data_source": {
            "field": "root.ctl",
            "type": "Int32[]",
            "field_offset": "0x298",
            "access_instruction": "0x00BCF318",
            "dictionary_reads": "mydicstring.get_Item",
        },
        "result_write_instruction": "0x00BCF4D4",
        "status": "HASH_PINNED_TEMPLATE_AND_COUNTERS_WITH_LIVE_PROTOTYPE_REGENERATION",
        "prototype_value_source": "Rebuilt from game.disciples when all live/pet/guest/fly/leave flags, nativeLevelL, and nativeJob inputs are known; falls back to game.nativeSaveMaps.helps.allneimen when any input is unresolved",
        "remaining_gap": "Controlled original-app tooltip click replay and exact popup visual parity remain unresolved; indices outside the ten localized level labels intentionally fall back to saved native text.",
    }

    # Identify the native writers for the two dynamic population tips. Their
    # map values are preserved in imported saves, but this source pin does not
    # claim that the full runtime string templates have been reconstructed.
    ctoday_help_instructions = dict(allneimen_method)
    peoples_help_writes = {
        0x00BCF764: "peoples-key dynamic builder write",
        0x00BCFA70: "peoples-key dynamic builder write",
    }
    peoples_help_refs = {
        row["reference_instructions"][0]: row["value"]
        for row in allneimen_references
    }
    for call_site, label in peoples_help_writes.items():
        if ctoday_help_instructions.get(call_site, "").lower() != "bl 0xb3d03c":
            raise ValueError(f"root.ctoday {label} changed at {call_site:#x}")
        if branch_target(binary, segments, call_site) != 0x00B3D03C:
            raise ValueError(f"root.ctoday {label} target changed at {call_site:#x}")
    for literal_site in (0x00BCF750, 0x00BCFA5C):
        if peoples_help_refs.get(hex(literal_site)) != "peoples":
            raise ValueError(f"root.ctoday no longer binds the peoples help key at {literal_site:#x}")
    if "public mydicstring helps; //Field offset: 0xB8" not in root_declarations:
        raise ValueError("root.helps dictionary field is no longer pinned")
    if "public static Int32[] peoples; //Field offset: 0x280" not in dns_declarations:
        raise ValueError("dns.peoples protected-population caps are no longer pinned")

    cw2speed_signature = "System.Void cw2speed()"
    cw2speed_instructions = dict(parse_isil_method(isil, cw2speed_signature))
    cw2speed_refs = scan_literal_references(
        binary, metadata, segments, parse_isil_method(isil, cw2speed_signature)
    )
    cw2speed_ref_sites = {
        (row["reference_instructions"][0], row["value"])
        for row in cw2speed_refs
    }
    for site in ("0xbd2f44", "0xbd2c20"):
        if (site, "peoplespeed") not in cw2speed_ref_sites:
            raise ValueError(f"root.cw2speed peoplespeed source key changed at {site}")
    if ("0xbd316c", "nopeoplespeed") not in cw2speed_ref_sites:
        raise ValueError("root.cw2speed no-worker localized branch changed")
    if localized.get("nopeoplespeed") != "沒有伏魔堂外門弟子在持續進行保護民眾的行為":
        raise ValueError("the localized no-peoplespeed help fragment changed")
    for instruction, expected in {
        0x00BD2FC0: "LDR X20, [X19 + 0xB8]",
        0x00BD3140: "LDR X1, [X28]",
        0x00BD316C: "ADRP X8, 0x129B000",
        0x00BD3180: "BL 0xCC027C",
        0x00BD3198: "BL 0xB3D03C",
    }.items():
        if cw2speed_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.cw2speed dynamic help writer changed at {instruction:#x}")
    if branch_target(binary, segments, 0x00BD3198) != 0x00B3D03C:
        raise ValueError("root.cw2speed no longer writes the dynamic help through mydicstring.set_Item")
    additional_writer_methods = {
        "System.Void cwaimen()": {
            "key": "waimenmax",
            "key_sites": [0x00BD4BD0],
            "write_sites": [0x00BD4BE4],
        },
    }
    for signature, writer in additional_writer_methods.items():
        method_instructions = dict(parse_isil_method(isil, signature))
        method_references = scan_literal_references(
            binary, metadata, segments, parse_isil_method(isil, signature)
        )
        for site in writer["key_sites"]:
            if not any(row["value"] == writer["key"]
                       and int(row["reference_instructions"][0], 16) == site
                       for row in method_references):
                raise ValueError(f"{signature} no longer binds the {writer['key']} help key at {site:#x}")
        for site in writer["write_sites"]:
            if method_instructions.get(site, "").lower() != "bl 0xb3d03c":
                raise ValueError(f"{signature} help-map writer changed at {site:#x}")
            if branch_target(binary, segments, site) != 0x00B3D03C:
                raise ValueError(f"{signature} help-map writer target changed at {site:#x}")

    # Pin the full dynamic waimenmax tooltip template and its native scalar.
    cwaimen_signature = "System.Void cwaimen()"
    cwaimen_instructions = dict(parse_isil_method(isil, cwaimen_signature))
    cwaimen_refs = scan_literal_references(
        binary, metadata, segments, parse_isil_method(isil, cwaimen_signature)
    )
    cwaimen_ref_sites = {
        (row["reference_instructions"][0], row["value"])
        for row in cwaimen_refs
    }
    cwaimen_localized = {
        "0xbd47d0": ("base", "基礎"),
        "0xbd4848": ("w0", "主峰"),
        "0xbd4938": ("w2", "伏魔峰"),
        "0xbd4a14": ("w5", "丹鼎峰"),
        "0xbd4af0": ("w6", "百器峰"),
    }
    for site, (key, expected_text) in cwaimen_localized.items():
        if (site, key) not in cwaimen_ref_sites or localized.get(key) != expected_text:
            raise ValueError(f"root.cwaimen localized template key {key!r} changed at {site}")
    cwaimen_values = {
        "0xbd48ac": "work0lv",
        "0xbd4994": "work2lv",
        "0xbd4a70": "work5lv",
        "0xbd4b4c": "work6lv",
    }
    for site, key in cwaimen_values.items():
        if (site, key) not in cwaimen_ref_sites:
            raise ValueError(f"root.cwaimen no longer reads {key!r} at {site}")
    if ("0xbd4820", " 10\n") not in cwaimen_ref_sites:
        raise ValueError("root.cwaimen base capacity prefix changed")
    if ("0xbd488c", " ") not in cwaimen_ref_sites or ("0xbd4910", "\n") not in cwaimen_ref_sites:
        raise ValueError("root.cwaimen facility separator or line ending changed")
    for instruction, expected in {
        0x00BD47B4: "MOVZ W1, 0x12",
        0x00BD47B8: "BL 0xA549C4",
        0x00BD4808: "STR X1, [X22 + 0x20]!",
        0x00BD4830: "STR X1, [X0 + 0x28]!",
        0x00BD4874: "STR X1, [X22 + 0x30]!",
        0x00BD489C: "STR X1, [X0 + 0x38]!",
        0x00BD48F8: "STR X0, [X22 + 0x40]!",
        0x00BD4920: "STR X1, [X0 + 0x48]!",
        0x00BD4964: "STR X1, [X22 + 0x50]!",
        0x00BD4984: "STR X1, [X0 + 0x58]!",
        0x00BD49DC: "STR X0, [X22 + 0x60]!",
        0x00BD49FC: "STR X1, [X0 + 0x68]!",
        0x00BD4A40: "STR X1, [X22 + 0x70]!",
        0x00BD4A60: "STR X1, [X0 + 0x78]!",
        0x00BD4AB8: "STR X0, [X22 + 0x80]!",
        0x00BD4AD8: "STR X1, [X0 + 0x88]!",
        0x00BD4B1C: "STR X1, [X22 + 0x90]!",
        0x00BD4B3C: "STR X1, [X0 + 0x98]!",
        0x00BD4B94: "STR X0, [X22 + 0xA0]!",
        0x00BD4BB4: "STR X1, [X0 + 0xA8]!",
        0x00BD4BC4: "BL 0xE00EB4",
        0x00BD4BE4: "BL 0xB3D03C",
    }.items():
        if cwaimen_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.cwaimen tooltip array changed at {instruction:#x}")
    home_dynamic = json.loads(HOME_DYNAMIC_ANALYSIS.read_text(encoding="utf-8"))
    house_level_value = next((row for row in home_dynamic["dynamic_sites"]
                              if row.get("candidate_field") == "houselvup"), None)
    if not house_level_value or house_level_value.get("read_offset") != "0x2A0" \
            or house_level_value.get("candidate_native_value") != 30:
        raise ValueError("dns.houselvup=30 is no longer backed by the native dynamic-value analysis")
    prototype_data = PROTOTYPE_DATA.read_text(encoding="utf-8")
    if "houselvup: 30" not in prototype_data:
        raise ValueError("prototype does not expose the hash-pinned dns.houselvup scalar")

    waimenmax_builder = {
        "method": cwaimen_signature,
        "help_key": "waimenmax",
        "string_array": {"allocation_instruction": "0x00BD47B4", "length": 18},
        "format": "基礎 10\\n主峰 {work0lv × dns.houselvup}\\n伏魔峰 {work2lv × dns.houselvup}\\n丹鼎峰 {work5lv × dns.houselvup}\\n百器峰 {work6lv × dns.houselvup}\\n",
        "native_scalar": {
            "field": "dns.houselvup",
            "offset": "0x2A0",
            "value": 30,
            "evidence": str(HOME_DYNAMIC_ANALYSIS.relative_to(PROJECT)),
        },
        "integer_inputs": cwaimen_values,
        "result_write_instruction": "0x00BD4BE4",
        "status": "HASH_PINNED_TEMPLATE_WITH_LIVE_PROTOTYPE_REGENERATION",
    }

    # Pin ctoday's peoples help reset, per-realm rows, ctl/ctl1 guard, and
    # separate ascended-population row.
    population_analysis = json.loads(POPULATION_ANALYSIS.read_text(encoding="utf-8"))
    population_caps = population_analysis["table"]["values"]
    if population_caps != [100, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000, 300000, 300000]:
        raise ValueError("dns.peoples cap table no longer matches the pinned native FieldRVA values")
    if "peoples: [100, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000, 300000, 300000]" not in prototype_data:
        raise ValueError("prototype dns.peoples table changed from the pinned native cap values")
    for site in ("0xbce348", "0xbce390", "0xbcf750", "0xbcfa5c"):
        if peoples_help_refs.get(site) != "peoples":
            raise ValueError(f"root.ctoday peoples map access changed at {site}")
    if peoples_help_refs.get("0xbce360") != "":
        raise ValueError("root.ctoday no longer resets the dynamic peoples help to an empty string")
    peoples_template_instructions = {
        0x00BCF56C: "MOVZ W1, 0x7",
        0x00BCF570: "BL 0xA549C4",
        0x00BCF5A8: "STR X1, [X0 + 0x20]!",
        0x00BCF614: "STR X1, [X0 + 0x28]!",
        0x00BCF658: "STR X1, [X0 + 0x30]!",
        0x00BCF6A4: "STR X1, [X0 + 0x38]!",
        0x00BCF6C8: "STR X1, [X0 + 0x40]!",
        0x00BCF714: "STR X1, [X0 + 0x48]!",
        0x00BCF738: "STR X1, [X0 + 0x50]!",
        0x00BCF748: "BL 0xE00EB4",
        0x00BCF764: "BL 0xB3D03C",
        0x00BCF88C: "MOVZ W1, 0x7",
        0x00BCF890: "BL 0xA549C4",
        0x00BCF8C8: "STR X1, [X0 + 0x20]!",
        0x00BCF924: "STR X1, [X0 + 0x28]!",
        0x00BCF96C: "STR X1, [X0 + 0x30]!",
        0x00BCF9B8: "STR X1, [X0 + 0x38]!",
        0x00BCF9DC: "STR X1, [X0 + 0x40]!",
        0x00BCFA20: "STR X1, [X0 + 0x48]!",
        0x00BCFA44: "STR X1, [X0 + 0x50]!",
        0x00BCFA54: "BL 0xE00EB4",
        0x00BCFA70: "BL 0xB3D03C",
    }
    for instruction, expected in peoples_template_instructions.items():
        if allneimen_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.ctoday peoples tooltip template changed at {instruction:#x}")
    peoples_ref_sites = {
        (row["reference_instructions"][0], row["value"])
        for row in allneimen_references
    }
    for site, key in (("0xbcf5cc", "level_l"), ("0xbcf670", "ren"),
                      ("0xbcf6b8", " x "), ("0xbcf728", "\n"),
                      ("0xbcf8f0", "level_l9"), ("0xbcf934", "fly"),
                      ("0xbcf984", "ren"), ("0xbcf9cc", " x "),
                      ("0xbcfa34", "\n")):
        if (site, key) not in peoples_ref_sites:
            raise ValueError(f"root.ctoday peoples tooltip fragment {key!r} changed at {site}")
    for instruction, expected in {
        0x00BCEF6C: "LDR W11, [X11 + 0x20]",
        0x00BCEF70: "CMP W11, 0x1",
        0x00BCEF74: "B.LT 0xBCEEE0",
        0x00BCEF78: "LDR X8, [X19 + 0x2A0]",
        0x00BCEF90: "LDR W8, [X8 + 0x20]",
        0x00BCEF94: "CMP W8, 0x1",
        0x00BCEF98: "B.LT 0xBCF248",
        0x00BCF7C8: "LDRSW X22, [X8 + 0x44]",
        0x00BCF7CC: "ADRP X8, 0x129D000",
        0x00BCFA00: "ADD X0, X8, 0x44",
    }.items():
        if allneimen_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.ctoday peoples input or line-emission guard changed at {instruction:#x}")
    peoples_builder = {
        "method": "root.ctoday()",
        "help_key": "peoples",
        "help_reset": "empty string before rows are appended",
        "per_realm_array": {"allocation_instruction": "0x00BCF56C", "length": 7},
        "per_realm_format": "{level_l[index]}{root.ctl[index]}人 x {dns.peoples[index]}\\n",
        "per_realm_emit_condition": "root.ctl[index] >= 1 and root.ctl1[index] >= 1",
        "per_realm_array_slots": [
            "existing help text", "localized level_l label", "ctl Int32.ToString()",
            "localized ren", "literal ' x '", "dns.peoples[index].ToString()", "newline",
        ],
        "ascended_array": {"allocation_instruction": "0x00BCF88C", "length": 7},
        "ascended_format": "飛升{root.ints[fly]}人 x {dns.peoples[9]}\\n",
        "ascended_line_condition": "appended after the per-realm loop, including when fly is zero",
        "ascended_cap_table_index": 9,
        "population_caps": population_caps,
        "write_instructions": ["0x00BCF764", "0x00BCFA70"],
        "status": "HASH_PINNED_TEMPLATE_WITH_LIVE_PROTOTYPE_REGENERATION",
    }

    # Pin the active and no-worker branches of the native peoplespeed builder.
    cw2speed_dynamic_refs = {
        (row["reference_instructions"][0], row["value"])
        for row in cw2speed_refs
    }
    for site, key in (("0xbd2c08", "w2"), ("0xbd3020", "waimen"),
                      ("0xbd30a4", "ren"), ("0xbd2e98", " x "),
                      ("0xbd2f44", "peoplespeed"), ("0xbd316c", "nopeoplespeed")):
        if (site, key) not in cw2speed_dynamic_refs:
            raise ValueError(f"root.cw2speed peoplespeed fragment {key!r} changed at {site}")
    if localized.get("w2") != "伏魔峰" or localized.get("waimen") != "外門弟子" \
            or localized.get("ren") != "人" \
            or localized.get("nopeoplespeed") != "沒有伏魔堂外門弟子在持續進行保護民眾的行為":
        raise ValueError("localized root.cw2speed peoplespeed fragments changed")
    people_rate = next((row for row in home_dynamic["dynamic_sites"]
                        if row.get("candidate_field") == "work2_people"), None)
    if not people_rate or people_rate.get("read_offset") != "0x2A8" \
            or people_rate.get("candidate_native_value") != 0.02:
        raise ValueError("dns.work2_people=0.02 is no longer backed by native dynamic-value evidence")
    if "work2_people: 0.02" not in prototype_data:
        raise ValueError("prototype does not expose the hash-pinned dns.work2_people scalar")
    peoplespeed_template_instructions = {
        0x00BD2C34: "CMP X0, 0x1",
        0x00BD2C38: "B.LT 0xBD3148",
        0x00BD2FC8: "MOVZ W1, 0x6",
        0x00BD2FCC: "BL 0xA549C4",
        0x00BD3008: "STR X1, [X0 + 0x20]!",
        0x00BD304C: "STR X1, [X0 + 0x28]!",
        0x00BD308C: "STR X1, [X0 + 0x30]!",
        0x00BD30D0: "STR X1, [X22 + 0x38]!",
        0x00BD30F0: "STR X1, [X22 + 0x40]!",
        0x00BD3124: "STR X1, [X0 + 0x48]!",
        0x00BD316C: "ADRP X8, 0x129B000",
        0x00BD3180: "BL 0xCC027C",
        0x00BD3198: "BL 0xB3D03C",
    }
    for instruction, expected in peoplespeed_template_instructions.items():
        if cw2speed_instructions.get(instruction, "").lower() != expected.lower():
            raise ValueError(f"root.cw2speed peoplespeed output changed at {instruction:#x}")
    peoplespeed_builder = {
        "method": cw2speed_signature,
        "help_key": "peoplespeed",
        "active_array": {"allocation_instruction": "0x00BD2FC8", "length": 6},
        "active_format": "{localized w2}{localized waimen}{root.ints[w2]}人 x {dns.work2_people.ToString()}",
        "active_rate": {"field": "dns.work2_people", "offset": "0x2A8", "single_value": 0.02},
        "no_worker_condition": "root.ints[w2] < 1",
        "no_worker_text": localized["nopeoplespeed"],
        "no_worker_reference": "0x00BD316C",
        "write_instruction": "0x00BD3198",
        "status": "HASH_PINNED_TEMPLATE_WITH_LIVE_PROTOTYPE_REGENERATION",
    }
    dynamic_help_producers = {
        "waimenmax": {
            "method": "root.cwaimen()",
            "help_map_field": "root.helps +0xB8",
            "write_instruction": "0x00BD4BE4 -> mydicstring.set_Item",
            "key_literal_reference": "0x00BD4BD0 -> waimenmax",
            "template": waimenmax_builder,
        },
        "peoples": {
            "method": "root.ctoday()",
            "help_map_field": "root.helps +0xB8",
            "write_instructions": [hex(site) for site in peoples_help_writes],
            "key_literal_references": [hex(site) for site in (0x00BCF750, 0x00BCFA5C)],
            "template": peoples_builder,
        },
        "peoplespeed": {
            "method": cw2speed_signature,
            "help_map_field": "root.helps +0xB8",
            "write_instruction": "0x00BD3198 -> mydicstring.set_Item",
            "key_literal_reference": "0x00BD2F44 -> peoplespeed",
            "template": peoplespeed_builder,
        },
    }
    if "native waimenspeed overview value opens its localized row help without changing the save" not in ui_test:
        raise ValueError("focused waimenspeed help interaction test is missing")
    if "native overview tooltips regenerate supported templates and escape imported fallback text" not in ui_test:
        raise ValueError("focused dynamic overview tooltip test is missing")
    for test_name in (
        "waimenmax and peoplespeed help rebuild from known native integer inputs",
        "peoples help rebuilds eligible realm lines and the native ascended-population line",
    ):
        if test_name not in ui_test:
            raise ValueError(f"focused state-regenerated tooltip test is missing: {test_name}")
    if "getNativeOverviewTooltip(game, key)" not in prototype_ui or "capacityTooltip" not in prototype_ui:
        raise ValueError("prototype does not read dynamic overview row help from the native save map")
    if "valueTooltip" not in prototype_ui or "data-help-key=\"peoplespeed\"" not in prototype_ui:
        raise ValueError("prototype does not bind peoples and peoplespeed overview values to help")
    for builder in ("buildNativeWaimenmaxHelp", "buildNativePeoplespeedHelp", "buildNativePeoplesHelp"):
        if f"function {builder}" not in prototype_tooltip:
            raise ValueError(f"prototype is missing the state-based tooltip builder {builder}")
    for key, title in {
        "allneimen": "內門弟子",
        "waimenmax": "外門弟子",
        "peoplespeed": "受庇護百姓",
        "peoples": "庇護人數上限",
    }.items():
        if f"{key}: '{title}'" not in prototype_tooltip:
            raise ValueError(f"prototype dynamic tooltip title is missing or changed for {key!r}")

    result = {
        "status": "PASS_HASH_PINNED_NATIVE_OVERVIEW_HELP_BINDING",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "unity_version": scene.unity_version},
        "resource": {
            "path": str(LOCALIZATION.relative_to(PROJECT)),
            "sha256": sha256(LOCALIZATION),
            "key": "helpcontent",
            "paragraph_count": len(expected_plain),
            "original_rich_text": native_text,
        },
        "scene_button": {
            "scene_path": str(SCENE),
            "scene_sha256": sha256(SCENE),
            "component": help_buttons[0],
            "serialized_button_event": "no persistent callback serialized; root.showlrect supplies the runtime listener",
        },
        "callback": {
            "method": "root.<showlrect>b__96_0",
            "instruction_source": str(ROOT_ISIL.relative_to(PROJECT)),
            "source_sha256": sha256(ROOT_ISIL),
            "calls": "root.showtip(resolved help text)",
            "key": "helpcontent",
            "key_binding_basis": "Cpp2IL callback mapping in the hash-pinned root method; key text is independently present in the shipped localization asset",
        },
        "row_tooltips": {
            "callbacks": callback_rows,
            "allneimen_builder": allneimen_builder,
            "dynamic_help_producers": dynamic_help_producers,
            "implemented_dynamic_help_map_keys": ["allneimen", "waimenmax", "peoplespeed", "peoples"],
            "dynamic_builders": {
                "waimenmax": waimenmax_builder,
                "peoplespeed": peoplespeed_builder,
                "peoples": peoples_builder,
            },
            "waimenspeed": {
                "resource_key": "help_waimenspeed",
                "text": speed_help_text,
                "builder_method": "root.waimenspeeds",
                "builder_writes_help_dictionary_key": "waimenspeed",
                "prototype_action": "native-overview-tooltip-open",
                "prototype_value_path": "text5/textbt/Text",
                "scope": "The waimenspeed annual-rate control opens exact localized text. allneimen, waimenmax, peoplespeed, and peoples regenerate from known native roster or ledger inputs and fall back to imported text when inputs are unknown; absent text leaves the tooltip unavailable.",
            },
        },
        "prototype": {
            "content_module": str(PROTOTYPE_CONTENT.relative_to(PROJECT)),
            "tooltip_content_module": str(PROTOTYPE_TOOLTIP.relative_to(PROJECT)),
            "ui_module": str(PROTOTYPE_UI.relative_to(PROJECT)),
            "ui_test": str(UI_TEST.relative_to(PROJECT)),
            "scope": "Title-adjacent trigger opens the 8 localized paragraphs; waimenspeed opens its exact localized tooltip; all four dynamic row tips regenerate from complete native inputs and fall back to imported strings when inputs are unresolved. Line breaks and HTML escaping are preserved, and help overlays close without changing the save.",
        },
        "source_hashes": {
            str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): sha256(path)
            for path in EXPECTED_HASHES
        },
        "limitations": [
            "The source writers and templates for all four dynamic help-map keys are pinned. The prototype rebuilds each supported template only when its native inputs are known, otherwise it uses non-empty imported help text. Original-app click replay remains open, and exact native popup visuals are not matched.",
            "Static evidence establishes the source binding; the prototype interaction is verified by the focused DOM test rather than a controlled original-app click replay.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "help_button_path": help_buttons[0]["hierarchy_path"],
        "paragraph_count": len(expected_plain),
        "mapped_row_callbacks": len(callback_rows),
        "implemented_row_tooltips": 5,
        "evidence": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
