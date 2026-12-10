#!/usr/bin/env python3
"""Verify the native savetime selector and savegameloop countdown path."""

from __future__ import annotations

import json
import hashlib
import re
import sys
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    METADATA, UNITY, add_target, adrp_target, branch_target,
    file_offset_for_va, macho_segments, sha256, u32,
)

ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ISIL_DIRECTORY = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
STATIC_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
FRESH_START = PROJECT / "research/evidence/native-fresh-start-work-defaults-analysis.json"
GAME_TYPES = PROJECT / "research/evidence/il2cpp-game-types.json"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-autosave-interval-analysis.json"

EXPECTED_HASHES = {
    "unity_framework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "global_metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "static_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
    "fresh_start_analysis": "9a01cb3a6fea25d65e8e5b5c413e5277170323893d043c60b93fc32d2dba95bf",
    "game_types": "fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb",
    "traditional_chinese_localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
EXPECTED_ISIL_INVENTORY_SHA256 = "92c2ea663d7cf1c9598e26fefe333076a4b33e975b7415daa9713ff5d49103bf"


def method_block(source: str, signature: str) -> str:
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines) if line == f"Method: {signature}"), None)
    if start is None:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def census_dayevent_callers() -> tuple[list[dict[str, object]], list[str], dict[str, object]]:
    paths = sorted(ISIL_DIRECTORY.glob("*.txt"))
    if len(paths) != 161:
        raise ValueError(f"Expected 161 Assembly-CSharp ISIL files, found {len(paths)}")
    file_hashes = {path.name: sha256(path.read_bytes()) for path in paths}
    manifest = "\n".join(f"{name} {digest}" for name, digest in file_hashes.items()).encode()
    manifest_hash = hashlib.sha256(manifest).hexdigest()
    if manifest_hash != EXPECTED_ISIL_INVENTORY_SHA256:
        raise ValueError(
            "Assembly-CSharp ISIL corpus changed: "
            f"expected {EXPECTED_ISIL_INVENTORY_SHA256}, got {manifest_hash}"
        )

    call_sites: list[dict[str, object]] = []
    for path in paths:
        current_method = ""
        for line in path.read_text().splitlines():
            if line.startswith("Method: "):
                current_method = line.removeprefix("Method: ").strip()
            match = re.match(r"\s*(\d+)\s+Call root\.dayevent, X0\s*$", line)
            if match:
                recursive = current_method == "System.Void dayevent()"
                call_sites.append({
                    "source_file": path.name,
                    "method_signature": current_method,
                    "instruction_index": int(match.group(1)),
                    "recursive": recursive,
                })
    call_sites.sort(key=lambda site: (
        str(site["source_file"]), str(site["method_signature"]), int(site["instruction_index"]),
    ))
    if len(call_sites) != 8:
        raise ValueError(f"Expected 8 direct root.dayevent call sites, found {len(call_sites)}")
    if sum(bool(site["recursive"]) for site in call_sites) != 1:
        raise ValueError("Expected exactly one root.dayevent self-recursive call site")

    def caller_label(site: dict[str, object]) -> str:
        file_name = str(site["source_file"])
        method = str(site["method_signature"])
        method = re.sub(r"^System\.(?:Void|Boolean) ", "", method)
        prefix = "root" if file_name == "root.txt" else Path(file_name).stem
        return f"{prefix}.{method}"

    external_callers = sorted({caller_label(site) for site in call_sites if not site["recursive"]})
    return call_sites, external_callers, {
        "file_count": len(paths),
        "sha256": manifest_hash,
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root = ROOT.read_text()
    root_cs = ROOT_CS.read_text()
    candidates_bytes = STATIC_CANDIDATES.read_bytes()
    fresh_bytes = FRESH_START.read_bytes()
    types_bytes = GAME_TYPES.read_bytes()
    localization_bytes = LOCALIZATION.read_bytes()
    hashes = {
        "unity_framework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil": sha256(root.encode()),
        "root_cs": sha256(root_cs.encode()),
        "static_candidates": sha256(candidates_bytes),
        "fresh_start_analysis": sha256(fresh_bytes),
        "game_types": sha256(types_bytes),
        "traditional_chinese_localization": sha256(localization_bytes),
    }
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")
    if "public mydicint sf; //Field offset: 0xB0" not in root_cs:
        raise ValueError("root.sf is no longer the mydicint field at +0xB0")

    candidates = json.loads(candidates_bytes)
    fresh = json.loads(fresh_bytes)
    game_types = json.loads(types_bytes)
    localization = json.loads(localization_bytes)
    savetime = next(
        (item for item in candidates["direct_field_candidates"] if item.get("name") == "savetime"),
        None,
    )
    if savetime is None or savetime.get("typed_values") != [36, 180, 1080, 3600]:
        raise ValueError("Native savetime array values changed")
    display_labels = [localization.get(f"time{index}") for index in range(4)]
    if localization.get("config1") != "存檔時間" or display_labels != ["每1年", "每5年", "每30年", "每100年"]:
        raise ValueError("Traditional Chinese savetime selector labels changed")
    if savetime.get("native_field_offset") != "0x168" or savetime.get("native_array_length") != 4:
        raise ValueError("Native savetime field layout changed")
    dns = next((item for item in game_types["game_types"] if item.get("name") == "dns"), None)
    dns_field = next((field for field in dns["fields"] if field.get("name") == "savetime"), None) if dns else None
    if dns_field is None or dns_field.get("token") != "0x4000033":
        raise ValueError("IL2CPP dns.savetime field declaration changed")

    fresh_defaults = fresh["fresh_w2_w6_count_defaults"]
    setter_keys = fresh_defaults["startgame_direct_integer_setter_keys"]
    setter_addresses = fresh_defaults["startgame_direct_integer_setter_instructions"]
    if len(setter_keys) != len(setter_addresses) or setter_keys[-1] != "savetime" or setter_addresses[-1] != "0xb5802c":
        raise ValueError("Fresh-start savetime setter mapping changed")

    segments = macho_segments(binary)
    get_word = lambda address: u32(binary, file_offset_for_va(segments, address, 4))
    key_pointer = add_target(binary, 0x00B5801C, 8, adrp_target(binary, 0x00B58018, 8))
    if key_pointer != 0x01E6F848:
        raise ValueError(f"Fresh-start savetime key pointer changed: {key_pointer:#x}")
    fresh_value_word = get_word(0x00B58024)
    if fresh_value_word != 0x52800022:
        raise ValueError(f"Fresh-start savetime index changed: {fresh_value_word:#010x}")
    setter_target = branch_target(binary, segments, 0x00B5802C)
    if setter_target != 0x00B3C924:
        raise ValueError(f"Fresh-start savetime setter target changed: {setter_target:#x}")
    if "0x00B58010 LDR X0, [X19 + 0xB0]" not in root:
        raise ValueError("Fresh-start savetime map receiver is no longer root.sf at +0xB0")
    sf_load_word = get_word(0x00B58010)
    if sf_load_word != 0xF9405A60:
        raise ValueError(f"Fresh-start root.sf load changed: {sf_load_word:#010x}")

    save_loop = method_block(root, "System.Void savegameloop()")
    day_event = method_block(root, "System.Void dayevent()")
    main_loop = method_block(root, "System.Void mainloop0()")
    flash = method_block(root, "System.Void flashsavetime()")
    dayevent_call_sites, dayevent_callers, dayevent_corpus = census_dayevent_callers()
    checks = {
        "save_loop_reads_dns_savetime_array": "LDR X20, [X9 + 0x168]" in save_loop,
        "save_loop_reads_selected_index": "BL 0xB2B388" in save_loop,
        "save_loop_loads_selected_interval": "LDR W8, [X8 + 0x20]" in save_loop and "STR W8, [X19 + 0x28C]" in save_loop,
        "save_loop_decrements_countdown": "SUB W8, W8, 0x1" in save_loop and "STR W8, [X19 + 0x28C]" in save_loop,
        "save_loop_starts_fast_save_coroutine": "BL 0x16EE078" in save_loop,
        "dayevent_calls_save_loop": "Call root.savegameloop, X0" in day_event,
        "mainloop_calls_dayevent": "Call root.dayevent, X0" in main_loop,
        "settings_refresh_scans_four_options": "CMP W8, 0x4" in flash and "BL 0xB2B388" in flash,
    }
    if not all(checks.values()):
        raise ValueError(f"Native autosave control-flow check failed: {checks}")

    raw_addresses = [
        0x00B58010, 0x00B58018, 0x00B5801C, 0x00B58020, 0x00B58024, 0x00B5802C,
        0x00BCD118, 0x00BCD11C, 0x00BCD120, 0x00BCD124, 0x00BCD160,
        0x00BCD178, 0x00BCD190, 0x00BCD194, 0x00BCD1D4, 0x00BCD1F8,
        0x00BCD200, 0x00BCD204,
    ]
    instruction_words = {f"0x{address:08x}": f"0x{get_word(address):08x}" for address in raw_addresses}
    if branch_target(binary, segments, 0x00BCD178) != 0x00B2B388:
        raise ValueError("savegameloop selector lookup target changed")
    if branch_target(binary, segments, 0x00BCD1F8) != 0x016EE078:
        raise ValueError("savegameloop quick-save coroutine scheduler target changed")

    evidence = {
        "status": "PASS_HASH_PINNED_NATIVE_AUTOSAVE_SELECTOR_AND_COUNTDOWN",
        "date": date.today().isoformat(),
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "architecture": "ARM64"},
        "source_sha256": hashes,
        "selector": {
            "key": "savetime",
            "field": "dns.savetime",
            "localized_setting_label": localization["config1"],
            "metadata_token": dns_field["token"],
            "native_field_offset": savetime["native_field_offset"],
            "array_length": savetime["native_array_length"],
            "options": [
                {"index": index, "key": "savetime", "displayLabel": display_labels[index], "dayEventCalls": calls}
                for index, calls in enumerate(savetime["typed_values"])
            ],
            "fresh_game_default_index": 1,
            "fresh_game_default_day_event_calls": 180,
            "native_map_field": "root.sf",
            "native_map_field_type": "mydicint",
            "native_map_field_offset": "0xB0",
            "native_map_load_instruction": "0x00B58010",
            "fresh_default_evidence": {
                "setter_instruction": "0x00B5802C",
                "key_pointer_in_load_sequence": hex(key_pointer),
                "value_instruction": "0x00B58024",
                "value": 1,
                "set_item_target": hex(setter_target),
            },
        },
        "countdown": {
            "method": "root.savegameloop",
            "counter_field_offset": "0x28C",
            "unit": "root.savegameloop invocations, reached through root.dayevent",
            "selected_value_use": "loads dns.savetime[index] into the root countdown when the countdown is nonpositive",
            "per_invocation_behavior": "decrements a positive countdown once; when nonpositive, creates and schedules the qsavegame0 coroutine, then decrements the reloaded interval",
            "dayevent_callers_verified": dayevent_callers,
            "dayevent_direct_call_site_count": len(dayevent_call_sites),
            "dayevent_direct_call_sites": dayevent_call_sites,
            "dayevent_caller_corpus": dayevent_corpus,
            "settings_refresh_option_count": 4,
            "control_flow_checks": checks,
            "raw_arm64_instruction_words": instruction_words,
        },
        "prototype_boundary": {
            "setting_stored_as": "nativeAutoSaveIntervalIndex plus nativeSaveMaps.sf.savetime; existing ints.savetime is kept as a compatibility mirror",
            "browser_persistence": "prototype persists browser state after each state change",
            "native_disk_save_timing_recreated": False,
        },
        "limitations": [
            "Static ARM64 and Cpp2IL evidence recovers selector values, fresh-start index, countdown units and quick-save coroutine scheduling.",
            "The original settings screen and shipped Traditional Chinese labels were observed; countdown completion and native file-write timing were not compared in the runtime.",
            "root.dayevent can be invoked from multiple callbacks; one countdown step is one savegameloop invocation, not necessarily one calendar xun.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(f"{evidence['status']}: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
