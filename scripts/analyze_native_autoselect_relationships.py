#!/usr/bin/env python3
"""Verify the hash-pinned relationship-prompt auto-select path for app 1.368."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
ROOT_CS = Path(__file__).resolve().parents[1] / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
DNS_CS = Path(__file__).resolve().parents[1] / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
EXPECTED_UNITY = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_DNS_CS = "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701"
ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
EXPECTED_DUMPS = {
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root_NestedType__autoselect_d__388.txt": "e5e63f084784ae29e2be4f3c59db41cc590771a128dca002d5a0315a0249e52e",
    "dns.txt": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
}
RESOURCE = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-autoselect-analysis.json"

sys.path.insert(0, str(PROJECT / "scripts"))
from extract_static_game_data import adrp_target, file_offset_for_va, macho_segments  # noqa: E402


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def instruction(binary: bytes, segments: list, address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def main() -> None:
    binary = UNITY.read_bytes()
    unity_hash = sha256(binary)
    require(unity_hash == EXPECTED_UNITY, f"Unexpected UnityFramework hash: {unity_hash}")
    segments = macho_segments(binary)

    dumps = {}
    dump_text = {}
    for name, expected_hash in EXPECTED_DUMPS.items():
        raw = (ISIL_DIR / name).read_bytes()
        actual_hash = sha256(raw)
        require(actual_hash == expected_hash, f"Unexpected Cpp2IL dump hash for {name}: {actual_hash}")
        dumps[name] = actual_hash
        dump_text[name] = raw.decode("utf-8")

    root = dump_text["root.txt"]
    coroutine = dump_text["root_NestedType__autoselect_d__388.txt"]
    person = dump_text["person.txt"]
    root_cs_bytes = ROOT_CS.read_bytes()
    root_cs = root_cs_bytes.decode("utf-8")
    require(sha256(root_cs_bytes) == "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
            "Unexpected DiffableCs root.cs hash")
    require("public mydicint sf; //Field offset: 0xB0" in root_cs,
            "root.sf is no longer the mydicint field at +0xB0")
    dns_cs_bytes = DNS_CS.read_bytes()
    dns_cs = dns_cs_bytes.decode("utf-8")
    require(sha256(dns_cs_bytes) == EXPECTED_DNS_CS, "Unexpected DiffableCs dns.cs hash")
    require("public static int autoselecttime; //Field offset: 0x170" in dns_cs,
            "dns.autoselecttime field layout changed")
    require("public static int fueffect; //Field offset: 0x174" in dns_cs,
            "dns.fueffect field layout changed")
    require("Method: System.Void showaskwhitname" in root, "Missing prompt caller method")
    require("Method: System.Void <showcrect4>b__288_10()" in root, "Missing autoselect=0 callback")
    require("Method: System.Void <showcrect4>b__288_11()" in root, "Missing autoselect=1 callback")
    require("Method: System.Boolean MoveNext()" in coroutine, "Missing auto-select coroutine")

    # Verify the native timer initializer through the raw ADRP/LDR/STR sequence.
    timer_page = 0x1A41000
    require(instruction(binary, segments, 0xB2F698) == 0xD0007889, "Unexpected dns.cctor ADRP instruction")
    require(adrp_target(binary, 0xB2F698, 9) == timer_page, "Unexpected dns.cctor timer literal page")
    require(instruction(binary, segments, 0xB2F69C) == 0xFD446120, "Unexpected dns.cctor timer literal load")
    require(instruction(binary, segments, 0xB2F6A0) == 0xFD00B900, "Unexpected dns.cctor timer field store")
    timer_va = timer_page + 0x8C0
    timer_offset = file_offset_for_va(segments, timer_va, 8)
    timer_seconds, adjacent_field = struct.unpack_from("<ii", binary, timer_offset)
    require((timer_seconds, adjacent_field) == (60, -1), "Unexpected dns.autoselecttime/fueffect static values")
    require("0x00B2F6A0 STR D0, [X8 + 0x170]" in dump_text["dns.txt"],
            "The dns.cctor paired autoselecttime/fueffect store changed")
    require("0x00B41FC4 LDR W8, [X8 + 0x174]" in person,
            "person.cday dns.fueffect read changed")

    # Raw ARM64 instruction words anchor the branch and the 0/1 setting callbacks.
    raw_anchors = {
        "startgame.autoselect_root_sf_load": [0xB57FD0, instruction(binary, segments, 0xB57FD0)],
        "callback_zero.root_sf_load": [0xBE3FD4, instruction(binary, segments, 0xBE3FD4)],
        "callback_one.root_sf_load": [0xBE403C, instruction(binary, segments, 0xBE403C)],
        "dns.cctor.autoselecttime_page": [0xB2F698, instruction(binary, segments, 0xB2F698)],
        "dns.cctor.autoselecttime_load": [0xB2F69C, instruction(binary, segments, 0xB2F69C)],
        "dns.cctor.autoselecttime_store": [0xB2F6A0, instruction(binary, segments, 0xB2F6A0)],
        "autoselect.lookup_mode": [0xBFA69C, instruction(binary, segments, 0xBFA69C)],
        "autoselect.zero_selects_countdown": [0xBFA6A0, instruction(binary, segments, 0xBFA6A0)],
        "autoselect.countdown_decrement": [0xBFA7C0, instruction(binary, segments, 0xBFA7C0)],
        "showcrect4.callback_zero_value": [0xBE3FE8, instruction(binary, segments, 0xBE3FE8)],
        "showcrect4.callback_one_value": [0xBE4050, instruction(binary, segments, 0xBE4050)],
    }
    for address, word in ((0xBFA610, 0xB9417108), (0xBFA69C, 0x97FCC33B),
                          (0xBFA6A0, 0xB40003E0), (0xBFA7C0, 0x51000508),
                          (0xB57FD0, 0xF9405A60), (0xBE3FD4, 0xF9405A60),
                          (0xBE403C, 0xF9405A60),
                          (0xBE3FE8, 0xD2800002), (0xBE4050, 0x52800022)):
        require(instruction(binary, segments, address) == word, f"Raw instruction mismatch at {address:#x}")

    resources = json.loads(RESOURCE.read_text(encoding="utf-8"))
    require(resources.get("config6") == "自動選擇", "Unexpected config6 resource")
    require(resources.get("helpconfig6") == "彈框選項一分鐘後自動選擇拒絕", "Unexpected helpconfig6 resource")
    require("0x00B57FE4 MOVZ W2, 0x1" in root and "0x00B57FEC BL 0xB3C924" in root, "Fresh-game autoselect=1 write not found")
    require("0x00B57FD0 LDR X0, [X19 + 0xB0]" in root, "Fresh-game autoselect receiver is no longer root.sf at +0xB0")
    require("0x00BE3FD4 LDR X0, [X19 + 0xB0]" in root, "Setting callback autoselect=0 receiver is no longer root.sf at +0xB0")
    require("0x00BE403C LDR X0, [X19 + 0xB0]" in root, "Setting callback autoselect=1 receiver is no longer root.sf at +0xB0")
    require("0x00BE3FE8 MOVZ X2, 0x0" in root and "0x00BE3FF0 BL 0xB3C924" in root, "Setting callback autoselect=0 write not found")
    require("0x00BE4050 MOVZ W2, 0x1" in root and "0x00BE4058 BL 0xB3C924" in root, "Setting callback autoselect=1 write not found")
    require("0x00BFA610 LDR W8, [X8 + 0x170]" in coroutine, "Coroutine dns.autoselecttime read not found")
    require("0x00BFA6A0 CBZ X0, 0xBFA71C" in coroutine, "Zero mode branch to countdown not found")
    require("0x00BFA7C0 SUB W8, W8, 0x1" in coroutine, "One-second countdown decrement not found")
    require("0x00BFA6B0 STRB W31, [X20 + 0x2B8]" in coroutine, "Auto-select-running flag clear not found")

    result = {
        "status": "PASS_HASH_PINNED_STATIC_ANALYSIS",
        "checked_at": datetime.now(ZoneInfo("Asia/Taipei")).isoformat(timespec="seconds"),
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "unityframework_sha256": unity_hash},
        "inputs": {
            "unityframework": str(UNITY),
            "cpp2il_isil_sha256": dumps,
            "root_cs_sha256": sha256(root_cs_bytes),
            "dns_cs_sha256": sha256(dns_cs_bytes),
            "localization_resource": {"path": str(RESOURCE.relative_to(PROJECT)), "sha256": sha256(RESOURCE.read_bytes())},
        },
        "native_timer": {
            "autoselecttime_virtual_address": hex(timer_va),
            "autoselecttime_file_offset": hex(timer_offset),
            "autoselecttime_seconds": timer_seconds,
            "adjacent_dns_field_value": adjacent_field,
            "fueffect": {
                "field": "dns.fueffect",
                "field_offset": "0x174",
                "static_value": adjacent_field,
                "initializer": "dns.cctor 64-bit STR D0 at 0x00B2F6A0 writes autoselecttime=60 and adjacent fueffect=-1",
                "person_cday_read": "0x00B41FC4 LDR W8, [X8 + 0x174]",
                "runtime_mutation_observed": False,
            },
            "localized_setting": resources["config6"],
            "localized_help": resources["helpconfig6"],
        },
        "mode_mapping": {
            "native_map_field": "root.sf",
            "native_map_field_type": "mydicint",
            "native_map_field_offset": "0xB0",
            "fresh_start_map_load_instruction": "0x00B57FD0",
            "mode_zero": "Wait one second per iteration, update the visible countdown from 60 seconds, then invoke the supplied no callback on expiry.",
            "mode_one": "Invoke the supplied no callback immediately when the coroutine starts.",
            "fresh_game_default": 1,
            "settings_callbacks": {"showcrect4_b288_10": 0, "showcrect4_b288_11": 1},
        },
        "raw_arm64_instruction_words": {name: {"va": hex(address), "word_le": f"0x{word:08x}"} for name, (address, word) in raw_anchors.items()},
        "limitations": [
            "The original app was inspected read-only; the automatic choice was not triggered in the native runtime.",
            "The app's help text describes a one-minute refusal but does not describe the immediate mode; the runtime branch mapping above follows the native instructions and the two setting callback writes.",
            "Whether native countdown state survives app suspension or scene changes was not verified.",
            "The prototype countdown state is in memory and restarts at 60 seconds after a browser reload.",
            "dns.fueffect's static initializer is hash-pinned to -1; controlled runtime mutation was not observed and external writers were not exhaustively ruled out.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "output": str(OUTPUT.relative_to(PROJECT)), "seconds": timer_seconds, "mode": result["mode_mapping"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
