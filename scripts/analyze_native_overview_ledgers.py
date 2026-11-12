#!/usr/bin/env python3
"""Pin the native overview integer keys to their left-panel value slots."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from datetime import datetime
from pathlib import Path

import UnityPy


PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
UNITY = APP_DATA.parent / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP_DATA / "Managed/Metadata/global-metadata.dat"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
GLOBAL_ASSETS = APP_DATA / "globalgamemanagers.assets"
LEVEL0 = APP_DATA / "level0"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
RUNTIME_SCREEN = PROJECT / "research/private/runtime/native-window-20261025.png"
CALENDAR_ANALYSIS = PROJECT / "research/evidence/native-calendar-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-overview-ledgers-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "globalgamemanagers_assets": "9cda83d4974627578305a388ac12d78d3b364c014dac8dca442be2b6dd924269",
    "level0": "8845efdf03d742432398e136eed049c420bfc1eafe6c24f6032506e79fbfa5ed",
    "localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "runtime_screen": "dfb7302ff9b7199940e4a7005d9d9abaa7337cf1775051553d4881344dd2514f",
    "calendar_analysis": "46cfddd888deb81b988b88d60dd4b58a633c94faad9e1e926b8c3e436654d0e5",
}

# Key literal load, integer getter, display formatter, and Transform.Find path
# literal load within root.showlrect0().
ROWS = [
    {"key": "neimen", "key_load": 0x00B65680, "get_item": 0x00B65690,
     "format": 0x00B65698, "value_path_load": 0x00B65640,
     "value_path": "text3/Text", "label_path": "Canvas/root/lrect/content/text3",
     "scene_label": "内门弟子", "localized_label_key": "neimen"},
    {"key": "allneimen", "key_load": 0x00B657D4, "get_item": 0x00B657E4,
     "format": 0x00B657EC, "value_path_load": 0x00B65794,
     "value_path": "text3/textbt/Text", "label_path": "Canvas/root/lrect/content/text3",
     "display_role": "button_text"},
    {"key": "waimen", "key_load": 0x00B6585C, "get_item": 0x00B6586C,
     "format": 0x00B65874, "value_path_load": 0x00B6581C,
     "value_path": "text4/Text", "label_path": "Canvas/root/lrect/content/text4",
     "scene_label": "外门弟子", "localized_label_key": "waimen"},
    {"key": "waimenmax", "key_load": 0x00B65994, "get_item": 0x00B659A4,
     "format": 0x00B659AC, "value_path_load": 0x00B65954,
     "value_path": "text4/textbt/Text", "label_path": "Canvas/root/lrect/content/text4",
     "display_role": "button_text"},
    {"key": "xianzhiwaimen", "key_load": 0x00B65A1C, "get_item": 0x00B65A2C,
     "format": 0x00B65A34, "value_path_load": 0x00B659DC,
     "value_path": "text5/Text", "label_path": "Canvas/root/lrect/content/text5",
     "scene_label": "闲置弟子"},
    {"key": "peoples", "key_load": 0x00B65D40, "get_item": 0x00B65D50,
     "format": 0x00B65D58, "value_path_load": 0x00B65D00,
     "value_path": "text7/textbt/Text", "label_path": "Canvas/root/lrect/content/text7",
     "scene_label": "庇护民众上限", "localized_label_key": "peoples"},
    {"key": "fly", "key_load": 0x00B65DB8, "get_item": 0x00B65DC8,
     "format": 0x00B65DD0, "value_path_load": 0x00B65D78,
     "value_path": "text8/Text", "label_path": "Canvas/root/lrect/content/text8",
     "scene_label": "飞升人数", "localized_label_key": "flynum"},
    {"key": "tianti", "key_load": 0x00B65E30, "get_item": 0x00B65E40,
     "format": 0x00B65E50, "value_path_load": 0x00B65DF0,
     "value_path": "text9/Text", "label_path": "Canvas/root/lrect/content/text9",
     "scene_label": "天梯修复进度", "display_suffix": "/100"},
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def scene_text_values(game_object, by_file_and_id, component_script, visible_utf8_strings):
    values = []
    for pointer in game_object.m_Component:
        component = pointer.component.deref()
        if component.type.name != "MonoBehaviour":
            continue
        script = component_script(component, by_file_and_id)
        if script and script.get("class") == "TextMeshProUGUI":
            values.extend(visible_utf8_strings(component.get_raw_data()))
    return list(dict.fromkeys(values))


def main() -> None:
    paths = {
        "unityframework": UNITY,
        "metadata": METADATA,
        "root_isil": ROOT_ISIL,
        "globalgamemanagers_assets": GLOBAL_ASSETS,
        "level0": LEVEL0,
        "localization": LOCALIZATION,
        "runtime_screen": RUNTIME_SCREEN,
        "calendar_analysis": CALENDAR_ANALYSIS,
    }
    source_hashes = {name: sha256(path) for name, path in paths.items()}
    for name, actual in source_hashes.items():
        require(actual == EXPECTED_SHA256[name], f"{name} digest changed: {actual}")

    sys.path.insert(0, str(PROJECT / "scripts"))
    from analyze_native_combat_team_row_templates import component_script, visible_utf8_strings
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from extract_static_game_data import file_offset_for_va, macho_segments, sign_extend, u32

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    root_method = parse_isil_method(root_text, "System.Void showlrect0()")
    waimenspeeds_method = parse_isil_method(root_text, "System.String waimenspeeds()")
    addday_method = parse_isil_method(root_text, "System.Void addday()")
    mainloop0_method = parse_isil_method(root_text, "System.Void mainloop0()")
    reference_rows = scan_literal_references(
        binary, metadata, macho_segments(binary), root_method
    )
    refs_by_name: dict[str, set[tuple[int, int]]] = {}
    for row in reference_rows:
        pair = tuple(int(value, 16) for value in row["reference_instructions"])
        refs_by_name.setdefault(row["name"], set()).add(pair)
    instructions = dict(root_method)
    waimenspeeds_instructions = dict(waimenspeeds_method)
    addday_instructions = dict(addday_method)
    mainloop0_instructions = dict(mainloop0_method)
    waimenspeed_refs = scan_literal_references(
        binary, metadata, macho_segments(binary), waimenspeeds_method
    )
    waimenspeed_refs_by_name: dict[str, set[tuple[int, int]]] = {}
    for row in waimenspeed_refs:
        pair = tuple(int(value, 16) for value in row["reference_instructions"])
        waimenspeed_refs_by_name.setdefault(row["name"], set()).add(pair)
    require(instructions.get(0x00B65B6C) == "BL 0xB66438",
            "root.showlrect0 no longer calls root.waimenspeeds for the text5 child")
    require(mainloop0_instructions.get(0x00BCD284) == "BL 0xBCD9CC",
            "root.mainloop0 no longer calls root.ctoday at the expected tick site")
    require(mainloop0_instructions.get(0x00BCD28C) == "BL 0xB64D08",
            "root.mainloop0 no longer calls root.showlrect0 after root.ctoday")
    require((0x00B65B30, 0x00B65B34) in refs_by_name.get("text5/textbt/Text", set()),
            "waimenspeeds visible text5/textbt/Text binding changed")
    for name, address in (("waimenspeed", 0x00B66574), ("+", 0x00B666A4),
                          ("/", 0x00B666AC), ("y", 0x00B6669C)):
        require((address, address + 4) in waimenspeed_refs_by_name.get(name, set()),
                f"waimenspeeds literal {name!r} changed at {hex(address)}")
    require(waimenspeeds_instructions.get(0x00B66674) == "BL 0xF5955C",
            "waimenspeeds no longer formats the rate through Int64.ToString")
    require(waimenspeeds_instructions.get(0x00B666D8) == "BL 0xE00DC8",
            "waimenspeeds string concatenation changed")
    require(waimenspeeds_instructions.get(0x00B66504) == "BL 0xB3C18C",
            "waimenspeeds no longer reads the protected-population float ledger")
    for address, expected in (
        (0x00B66514, "FDIV D0, D0, D1"),
        (0x00B66518, "FCVTZS W8, D0"),
        (0x00B6651C, "ADD W8, W8, 0x1"),
        (0x00B66520, "BIC W8, W8, W8, 0x1F"),
        (0x00B66524, "CMP W8, 0x3E8"),
        (0x00B6652C, "CSEL W8, W8, W9, LT"),
        (0x00B66538, "FCMP D0, D1"),
        (0x00B6653C, "CSEL W20, W31, W8, EQ"),
        (0x00B6655C, "BL 0xB2B388"),
        (0x00B66594, "BL 0xB2B388"),
        (0x00B6659C, "B.GE 0xB665F8"),
        (0x00B66668, "BL 0xB3C924"),
    ):
        require(waimenspeeds_instructions.get(address) == expected,
                f"waimenspeeds population/capacity calculation changed at {hex(address)}")
    divisor_words = {
        hex(address): u32(binary, file_offset_for_va(macho_segments(binary), address, 4))
        for address in (0x00B66508, 0x00B6650C)
    }
    require(divisor_words == {"0xb66508": 0xD2C80008, "0xb6650c": 0xF2E811E8},
            f"waimenspeeds population divisor construction changed: {divisor_words}")
    decoded_immediates = []
    for word in divisor_words.values():
        decoded_immediates.append(((word >> 5) & 0xFFFF, (word >> 21) & 0x3))
    population_divisor_bits = 0
    for index, (immediate, halfword) in enumerate(decoded_immediates):
        mask = 0xFFFF << (halfword * 16)
        if index == 0:
            population_divisor_bits = immediate << (halfword * 16)
        else:
            population_divisor_bits = (population_divisor_bits & ~mask) | (immediate << (halfword * 16))
    population_divisor = struct.unpack(">d", population_divisor_bits.to_bytes(8, "big"))[0]
    require(population_divisor == 1000.0,
            f"waimenspeeds population divisor decoded as {population_divisor}")
    bic_word = u32(binary, file_offset_for_va(macho_segments(binary), 0x00B66520, 4))
    bic_shift = (bic_word >> 22) & 0x3
    bic_shift_amount = (bic_word >> 10) & 0x3F
    require(bic_word == 0x0AA87D08 and bic_shift == 0x2 and bic_shift_amount == 31,
            f"waimenspeeds negative-result clamp changed: {hex(bic_word)}")

    addday_refs = scan_literal_references(binary, metadata, macho_segments(binary), addday_method)
    addday_refs_by_name: dict[str, set[tuple[int, int]]] = {}
    for row in addday_refs:
        pair = tuple(int(value, 16) for value in row["reference_instructions"])
        addday_refs_by_name.setdefault(row["name"], set()).add(pair)
    for name, address in (
        ("time", 0x00BD0A70), ("waimenspeed", 0x00BD0AFC),
        ("waimen", 0x00BD0B1C), ("waimenmax", 0x00BD0B80),
    ):
        require((address, address + 4) in addday_refs_by_name.get(name, set()),
                f"root.addday annual recruitment key {name!r} changed at {hex(address)}")
    for address, expected in (
        (0x00BD0A84, "BL 0xB2B388"),
        (0x00BD0A8C, "ADD X2, X0, 0x1"),
        (0x00BD0A98, "BL 0xB3C924"),
        (0x00BD0AEC, "CMP X20, W8, SXTW"),
        (0x00BD0AF0, "B.NE 0xBD0BC8"),
        (0x00BD0B0C, "BL 0xB2B388"),
        (0x00BD0B10, "CBZ X0, 0xBD0BC8"),
        (0x00BD0B30, "BL 0xB2B388"),
        (0x00BD0B50, "ADD X2, X0, X21"),
        (0x00BD0B5C, "BL 0xB3C924"),
        (0x00BD0B90, "BL 0xB2B388"),
        (0x00BD0B94, "CMP X20, X0"),
        (0x00BD0B98, "B.LE 0xBD0BC8"),
        (0x00BD0BB0, "BL 0xB2B388"),
        (0x00BD0BC4, "BL 0xB3C924"),
    ):
        require(addday_instructions.get(address, "").lower() == expected.lower(),
                f"root.addday annual recruitment instruction changed at {hex(address)}")
    for address in (0x00BD0AF0, 0x00BD0B10, 0x00BD0B98):
        word = u32(binary, file_offset_for_va(macho_segments(binary), address, 4))
        is_conditional = word & 0xFF000010 == 0x54000000
        is_cbz_or_cbnz = word & 0x7F000000 == 0x34000000
        require(is_conditional or is_cbz_or_cbnz,
                f"root.addday conditional/zero branch encoding changed at {hex(address)}")
        target = address + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)
        require(target == 0x00BD0BC8,
                f"root.addday annual recruitment branch target changed at {hex(address)}")
    calendar_analysis = json.loads(CALENDAR_ANALYSIS.read_text(encoding="utf-8"))
    calendar_year = calendar_analysis["native_date_mapping"]["year"]
    require(calendar_year.get("formula") == "floor(time / 36) + 1"
            and calendar_year.get("xuns_per_year") == 36,
            "the hash-pinned calendar no longer defines 36 xun per native year")
    waimen_annual_recruitment = {
        "method": "root.addday()",
        "counter": "root.ints[time] increments by exactly one before the annual check",
        "calendar_basis": "new_time == floor(new_time / 36) * 36",
        "xuns_per_year": calendar_year["xuns_per_year"],
        "rate_key": "root.ints[waimenspeed]",
        "rate_refresh_order": {
            "mainloop0_tick_calls": {
                "ctoday": {"address": "0x00BCD284", "target": "0x00BCD9CC"},
                "showlrect0": {"address": "0x00BCD28C", "target": "0x00B64D08"},
            },
            "overview_rate_call": "root.showlrect0 0x00B65B6C -> root.waimenspeeds 0x00B66438",
            "conclusion": "root.adday consumes the saved rate during ctoday; mainloop0 refreshes waimenspeed only after ctoday returns, for a following tick.",
            "status": "HASH_PINNED_MAINLOOP_CALL_ORDER",
        },
        "zero_rate_branch": "waimenspeed == 0 skips the waimen write",
        "operation": "root.ints[waimen] = root.ints[waimen] + root.ints[waimenspeed]",
        "capacity_gate": "if the new waimen value exceeds waimenmax, write waimenmax instead",
        "key_reference_sites": {
            name: hex(address) for name, address in (
                ("time", 0x00BD0A70), ("waimenspeed", 0x00BD0AFC),
                ("waimen", 0x00BD0B1C), ("waimenmax", 0x00BD0B80),
            )
        },
        "rate_read_and_zero_gate": "0x00BD0B0C -> mydicint.get_Item; 0x00BD0B10 skips when zero",
        "addition_and_write": "0x00BD0B50 add current waimen + waimenspeed; 0x00BD0B5C -> mydicint.set_Item",
        "capacity_clamp": "0x00BD0B94 compare new waimen with waimenmax; 0x00BD0BC4 writes the cap when exceeded",
        "native_instructions": {hex(a): addday_instructions[a] for a in (
            0x00BD0AEC, 0x00BD0AF0, 0x00BD0B10, 0x00BD0B50, 0x00BD0B5C,
            0x00BD0B94, 0x00BD0B98, 0x00BD0BC4,
        )},
        "prototype": "advanceNativeWaimenRecruitment consumes the previously saved rate at the incremented 36-xun boundary and clamps to waimenmax; updateNativeWaimenSpeed refreshes the rate after tick processing, matching mainloop0 -> showlrect0",
        "status": "HASH_PINNED_NATIVE_ADDAY_RECRUITMENT_AND_POST_TICK_RATE_REFRESH_ORDER",
    }

    localization = json.loads(LOCALIZATION.read_text(encoding="utf-8"))
    environment = UnityPy.load(str(GLOBAL_ASSETS), str(LEVEL0))
    object_by_file_and_id = {
        (obj.assets_file.name, obj.path_id): obj for obj in environment.objects
    }
    overview_labels = {}
    for obj in environment.objects:
        if obj.assets_file.name != "level0" or obj.type.name != "GameObject":
            continue
        game_object = obj.parse_as_object()
        if game_object.m_Name not in {"text3", "text4", "text5", "text7", "text8", "text9"}:
            continue
        transform = next((
            pointer.component.deref().parse_as_object()
            for pointer in game_object.m_Component
            if pointer.component.deref().type.name == "RectTransform"
        ), None)
        if transform is None:
            continue
        parts = [game_object.m_Name]
        current = transform
        while current.m_Father and current.m_Father.path_id:
            current = current.m_Father.deref().parse_as_object()
            parent = current.m_GameObject.deref().parse_as_object()
            parts.append(parent.m_Name)
        path = "/".join(reversed(parts))
        if path.startswith("Canvas/root/lrect/content/"):
            overview_labels[path] = scene_text_values(
                game_object, object_by_file_and_id, component_script, visible_utf8_strings
            )

    rows = []
    for row in ROWS:
        key = row["key"]
        require((row["key_load"], row["key_load"] + 4) in refs_by_name.get(key, set()),
                f"{key} key literal load changed")
        require((row["value_path_load"], row["value_path_load"] + 4)
                in refs_by_name.get(row["value_path"], set()),
                f"{key} visible Transform.Find path changed")
        require(instructions.get(row["get_item"]) == "BL 0xB2B388",
                f"{key} no longer reads mydicint.get_Item")
        expected_formatter = "BL 0xF5AB70" if key == "tianti" else "BL 0xB66314"
        require(instructions.get(row["format"]) == expected_formatter,
                f"{key} visible value formatter changed")
        output_row = {
            "integer_key": key,
            "key_load": hex(row["key_load"]),
            "mydicint_get_item": hex(row["get_item"]),
            "display_call": hex(row["format"]),
            "display_target": "Int64.ToString()" if key == "tianti" else "root.shownum(Int64)",
            "value_text_path": row["value_path"],
            "value_path_reference": hex(row["value_path_load"]),
            "label_gameobject_path": row["label_path"],
        }
        if "scene_label" in row:
            actual = overview_labels.get(row["label_path"])
            require(actual and row["scene_label"] in actual,
                    f"scene label for {key} changed: {actual}")
            output_row["serialized_scene_label"] = row["scene_label"]
        if "localized_label_key" in row:
            label = localization.get(row["localized_label_key"])
            require(isinstance(label, str) and label,
                    f"localized overview label {row['localized_label_key']} missing")
            output_row["traditional_chinese_label"] = label
        if "display_role" in row:
            output_row["display_role"] = row["display_role"]
        if "display_suffix" in row:
            require((0x00B65E54, 0x00B65E58) in refs_by_name.get("/100", set()),
                    "tianti /100 suffix load changed")
            output_row["display_suffix"] = row["display_suffix"]
        rows.append(output_row)

    require(instructions.get(0x00B65160) == "BL 0xB2B388",
            "native waimen row visibility check changed")
    report = {
        "status": "PASS_HASH_PINNED_NATIVE_OVERVIEW_BINDINGS_WAIMENSPEED_FORMULA_AND_TICK_ORDER",
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4"},
        "source_hashes": source_hashes,
        "rows": rows,
        "runtime_observation": {
            "authority": "controlled-replay",
            "confidence": "observed",
            "rea_evidence_id": "ev_6bb3e11187cdd90052a2b50b2c509916388edda0450401396ae73038728a3b62",
            "capture_target_sha256": "4b8d7973de58af1ac45519615d8318fa7407e50d439464b4de9967bf2cb992f7",
            "screenshot_sha256": "abb9b889ec582c425bb56343adb41fa4c39519fac6165de6d10f5f905c3aea00",
            "app_version": "1.368",
            "app_build": "4",
            "unityframework_sha256": EXPECTED_SHA256["unityframework"],
            "visible_rows": {
                "neimen_allneimen": {"label": "內門弟子", "text": "543/3373"},
                "waimen_waimenmax": {"label": "外門弟子", "text": "8080/8080"},
                "xianzhiwaimen_waimenspeed": {"label": "閒置弟子", "text": "580+0/年"}
            },
            "interpretation": "The runtime UI places allneimen and waimenmax after current member counts as capacities, and displays waimenspeed as a per-year idle-disciple increment. The native tooltip bindings and source templates are documented in native-overview-help-analysis.json; original-app click replay remains unresolved."
        },
        "waimen_speed_display": {
            "method": "root.waimenspeeds()",
            "showlrect0_call": "0x00B65B6C -> 0x00B66438",
            "value_text_path": "text5/textbt/Text",
            "value_path_reference": "0x00B65B30",
            "output_integer_key": "waimenspeed",
            "output_integer_key_reference": "0x00B66574",
            "formatter": "Int64.ToString()",
            "static_suffix": "/y",
            "population_input": "root.floats[people] via mydicfloat.get_Item; missing key is zero",
            "population_divisor": population_divisor,
            "population_divisor_raw_words": divisor_words,
            "calculation": "FCVTZS(people/1000)+1, clamp negative results to zero with BIC ASR #31, then cap at 1000; set zero when the quotient is +infinity or waimen >= waimenmax.",
            "negative_result_clamp": {
                "address": "0x00B66520",
                "raw_word": hex(bic_word),
                "decoded_shift": f"ASR #{bic_shift_amount}",
                "semantics": "W8 & ~(W8 ASR 31); this clears a negative candidate to zero and preserves non-negative candidates."
            },
            "dictionary_write": "mydicint.set_Item(waimenspeed, computedRate)",
            "static_output_shape": "+{computed waimenspeed integer}/y",
            "runtime_output_shape": "+{waimenspeed integer}/年",
            "literal_references": {
                "key": next(row for row in waimenspeed_refs if row["value"] == "waimenspeed" and row["reference_instructions"][0] == "0xb66574"),
                "plus": next(row for row in waimenspeed_refs if row["value"] == "+" and row["reference_instructions"][0] == "0xb666a4"),
                "slash": next(row for row in waimenspeed_refs if row["value"] == "/" and row["reference_instructions"][0] == "0xb666ac"),
                "year": next(row for row in waimenspeed_refs if row["value"] == "y" and row["reference_instructions"][0] == "0xb6669c")
            },
            "native_behavior": "Missing mydicint/mydicfloat keys return zero; the overview computes waimenspeed as min(max(FCVTZS(people/1000)+1, 0), 1000), sets zero for a positive-infinity quotient or a full outer roster, writes it back to ints, and the observed screen renders the static suffix y as 年.",
            "remaining_gap": "The annual waimen-count increase and post-ctoday waimenspeed refresh order are mapped and implemented. Whether and when individual person records are materialized from the aggregate outer pool remains unresolved. Native tooltip source/templates are mapped; original-app click replay is blocked by the currently open sect-master confirmation modal."
        },
        "annual_outer_recruitment": waimen_annual_recruitment,
        "native_behavior": {
            "integer_getter": "mydicint.get_Item(System.String) returns zero for absent keys; native shownum is used except tianti, which is rendered by Int64.ToString().",
            "layout": "root.showlrect0 updates the text3/text4/text5/text7/text8/text9 value paths in Canvas/root/lrect/content; allneimen and waimenmax are written into capacity-button text paths; root.waimenspeeds writes into text5/textbt/Text.",
            "runtime_rendering": "Observed neimen/allneimen and waimen/waimenmax as current-count/capacity pairs (543/3373 and 8080/8080), plus xianzhiwaimen/waimenspeed as 580+0/年 in the running matching build.",
            "prototype_projection": "When imported native integer and float maps exist, render allneimen and waimenmax after current neimen/waimen counts as capacities. At each xun boundary, consume the previously saved waimenspeed in adday, then recompute/write waimenspeed from the post-tick protected-population float and outer-disciple capacity during the modeled showlrect0 refresh for the next tick; missing keys read as zero. Preserve local-only overview rows when the native integer map is absent.",
            "remaining_gap": "Individual person-record creation from the aggregate waimen count, full visual parity, and controlled pixel comparison remain unresolved. Annual ledger updates and native overview tooltip source/templates are mapped separately; an original-app screenshot was captured but the currently open sect-master confirmation modal prevented safe tooltip interaction.",
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "rows": len(rows), "output": str(OUTPUT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
