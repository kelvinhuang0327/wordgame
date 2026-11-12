#!/usr/bin/env python3
"""Verify the statically recovered combat-button/progress path for build 1.368."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
    u32,
)

ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYDICINT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
EVIDENCE = PROJECT / "research/evidence/native-combat-gofight-ghidra-evidence.json"
OUTPUT = PROJECT / "research/evidence/native-combat-gofight-analysis.json"
EXPECTED_STATIC_DATA_SHA256 = "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246"

EXPECTED_SOURCE_HASHES = {
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "dns.txt": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "dns.cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "mydicint.txt": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
}

EVIDENCE_IDS = {
    "gofight_pseudocode": "ev_814579e00c7d2a7b148642aaa14311e69bfc76e01517116e00c7d24d9dc205b3",
    "gofight_callees": "ev_18541056cb15a85d003a316c7155fc91913b93783b247a599526d61c3c90c633",
    "gofight_callers": "ev_ae5d2637d48e697c914c4bc7f865b5c417a2d81cebc1ad0c7b7771453f0dd1f8",
    "h_damage": "ev_beb7e4bd4a53be2c691d09a6190290959fa9233845499eaa1ffa9c71f642ea71",
    "h_setdamage": "ev_f2e691f2239159b7a2f8ba3c9719f9aa58488ec0cbb51a1efa6c162188e9cdae",
}

EXPECTED_CALLS = {
    0x00BE295C: 0x00BDCCD4,  # playsebt
    0x00B7A114: 0x00B3C924,  # mydicint.set_Item
    0x00B7A31C: 0x00B2B388,  # mydicint.get_Item
    0x00B7A358: 0x00B2BA28,  # two-float state writer
}
EXPECTED_DIRECT_BRANCHES = {
    0x00BE296C: 0x00B79FE8,  # callback tail-branches to root.gofight
}
EXPECTED_WORDS = {
    0x00BE295C: 0x97FFE8DE,
    0x00BE296C: 0x17FE5D9F,
    0x00B7A114: 0x97FF0A04,
    0x00B7A31C: 0x97FEC41B,
    0x00B7A358: 0x97FEC5B4,
}

STRING_HANDLES = {
    "fightbar": 0x01E6BDC8,
    "fightbar/Image": 0x01E6BDD0,
    "fightbt": 0x01E6BDF0,
    "bt0": 0x01E69510,
    "bt1": 0x01E69520,
    "bt2": 0x01E69558,
    "rbt": 0x01E6F2C8,
    "lbt": 0x01E6D9B8,
}
EXPECTED_STRING_GLOBALS = {
    "fightbar": "DAT_01e6bdc8",
    "fightbar/Image": "DAT_01e6bdd0",
    "fightbt": "DAT_01e6bdf0",
    "bt0": "DAT_01e69510",
    "bt1": "DAT_01e69520",
    "bt2": "DAT_01e69558",
    "rbt": "DAT_01e6f2c8",
    "lbt": "DAT_01e6d9b8",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return u32(binary, file_offset_for_va(segments, address, 4))


def direct_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0x7C000000 != 0x14000000:
        raise ValueError(f"{pc:#x} is not a direct B/BL instruction: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def require_text(body: str, lines: list[str], name: str) -> None:
    missing = [line for line in lines if line not in body]
    if missing:
        raise ValueError(f"{name}: expected Cpp2IL evidence missing: {missing}")


def decode_string_usage(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                        name: str, address: int) -> dict:
    file_offset = file_offset_for_va(segments, address, 8)
    encoded = struct.unpack_from("<Q", binary, file_offset)[0]
    kind = (encoded & 0xE0000000) >> 29
    if kind != 5:
        raise ValueError(f"{name}: expected IL2CPP string-literal usage kind 5, got {kind}")
    literal_index = (encoded & 0x1FFFFFFF) >> 1
    table_offset, table_size = struct.unpack_from("<II", metadata, 8)
    data_offset, data_size = struct.unpack_from("<II", metadata, 16)
    entry = table_offset + literal_index * 8
    if entry + 8 > table_offset + table_size:
        raise ValueError(f"{name}: string-literal index {literal_index} is out of range")
    byte_length, data_index = struct.unpack_from("<II", metadata, entry)
    if data_index + byte_length > data_size:
        raise ValueError(f"{name}: string-literal bytes extend beyond metadata")
    value = metadata[data_offset + data_index:data_offset + data_index + byte_length].decode("utf-8")
    if value != name:
        raise ValueError(f"{name}: expected literal {name!r}, got {value!r}")
    return {
        "address": hex(address),
        "file_offset": hex(file_offset),
        "encoded_usage": hex(encoded),
        "usage_kind": kind,
        "metadata_string_literal_index": literal_index,
        "literal": value,
    }


def main() -> None:
    inputs = {
        "unityframework": UNITY.read_bytes(),
        "global_metadata": METADATA.read_bytes(),
        "root.txt": ROOT_DUMP.read_bytes(),
        "root.cs": ROOT_FIELDS.read_bytes(),
        "dns.txt": DNS_DUMP.read_bytes(),
        "dns.cs": DNS_FIELDS.read_bytes(),
        "mydicint.txt": MYDICINT_DUMP.read_bytes(),
        "static_game_data": STATIC_DATA.read_bytes(),
        "ghidra_evidence": EVIDENCE.read_bytes(),
    }
    hashes = {name: sha256(data) for name, data in inputs.items()}
    if hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned 1.368 target")
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat SHA-256 differs from the pinned 1.368 target")
    for name, expected in EXPECTED_SOURCE_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")
    if hashes["static_game_data"] != EXPECTED_STATIC_DATA_SHA256:
        raise ValueError("Recovered static game data differs from its hash-pinned extraction")
    static_data = json.loads(inputs["static_game_data"])
    fighttime = static_data["static_scalars"]["fighttime"]
    if fighttime.get("value") != 6 or fighttime.get("native_field_offset") != "0x1e8":
        raise ValueError("fighttime table value or native field offset changed")

    evidence = json.loads(inputs["ghidra_evidence"])
    if evidence["target"]["sha256"] != EXPECTED_UNITY_SHA256:
        raise ValueError("Ghidra evidence targets a different UnityFramework build")
    if evidence["provider"].get("id") != "ghidra" or evidence["provider"].get("version") != "12.1.4":
        raise ValueError("Expected focused Ghidra 12.1.4 evidence")
    queries = evidence["queries"]
    for name, expected_id in EVIDENCE_IDS.items():
        if queries[name]["evidence_id"] != expected_id:
            raise ValueError(f"Ghidra evidence id changed for {name}")
        if queries[name]["subject_sha256"] != EXPECTED_UNITY_SHA256:
            raise ValueError(f"Ghidra evidence subject hash changed for {name}")

    root_text = inputs["root.txt"].decode("utf-8")
    root_fields = inputs["root.cs"].decode("utf-8")
    dns_text = inputs["dns.txt"].decode("utf-8")
    dns_fields = inputs["dns.cs"].decode("utf-8")
    mydicint_text = inputs["mydicint.txt"].decode("utf-8")
    gofight = method_body(root_text, "System.Void gofight()")
    callback = method_body(root_text, "System.Void <showcrect0>b__106_11()")
    getter = method_body(mydicint_text, "System.Int64 get_Item(System.String i)")
    setter = method_body(mydicint_text, "System.Void set_Item(System.String i, System.Int64 value)")
    vector_helper = method_body(dns_text, "UnityEngine.Vector2 cv2(System.Single x, System.Single y)")
    require_text(gofight, [
        "0x00B7A104 LDRSW X2, [X8 + 0x1E8]",
        "0x00B7A108 LDR X1, [X23]",
        "0x00B7A114 BL 0xB3C924",
        "0x00B7A31C BL 0xB2B388",
        "0x00B7A32C LDR S9, [X8 + 0x1E8]",
        "0x00B7A344 FDIV S0, S0, S2",
        "0x00B7A34C FSUB S0, S2, S0",
        "0x00B7A358 BL 0xB2BA28",
        "0x00B7A364 BL 0x16F6DCC",
        "0x00B7A308 LDR X0, [X19 + 0xA8]",
        "Call dns.cv2, V0, V1",
        "Call RectTransform.set_sizeDelta, X0, X1",
    ], "root.gofight")
    require_text(callback, [
        "0x00BE295C BL 0xBDCCD4",
        "0x00BE296C B 0xB79FE8",
    ], "root.<showcrect0>b__106_11")
    require_text(getter, ["0x00B2B388"], "mydicint.get_Item")
    require_text(setter, ["0x00B3C924"], "mydicint.set_Item")
    require_text(vector_helper, [
        "0x00B2BA80 STR S9, [X8 + 0x108]",
        "0x00B2BA84 STR S8, [X8 + 0x10C]",
        "0x00B2BA88 FMOV S0, S9",
        "0x00B2BA8C FMOV S1, S8",
    ], "dns.cv2")
    if "public mydicint ints; //Field offset: 0xA8" not in root_fields:
        raise ValueError("root.ints field declaration at offset 0xA8 changed")
    if "private static Vector2 v2; //Field offset: 0x108" not in dns_fields:
        raise ValueError("dns.v2 static field declaration at offset 0x108 changed")
    if "public static int fighttime; //Field offset: 0x1E8" not in dns_fields:
        raise ValueError("dns.fighttime static field declaration at offset 0x1E8 changed")

    ghidra_pseudocode = queries["gofight_pseudocode"]["normalized_result"]
    for name, symbol in EXPECTED_STRING_GLOBALS.items():
        if symbol not in ghidra_pseudocode:
            raise ValueError(f"Ghidra gofight pseudocode no longer references {symbol} ({name})")
    if queries["gofight_callers"]["normalized_result"] != ["0xbe294c"]:
        raise ValueError("Ghidra's resolved direct caller set changed")
    callees = queries["gofight_callees"]["normalized_result"]
    if not {"0xb3c924", "0xb2b388", "0xb2ba28"}.issubset(set(callees)):
        raise ValueError("Ghidra's resolved direct callee set no longer includes the dictionary/state helpers")
    if queries["gofight_callees"].get("relationship_coverage", {}).get("status") != "complete":
        raise ValueError("Ghidra direct-call relationship coverage is not marked complete")

    binary = inputs["unityframework"]
    segments = macho_segments(binary)
    instruction_words: dict[str, str] = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        instruction_words[hex(address)] = hex(actual)
    calls: dict[str, str] = {}
    for address, expected_target in EXPECTED_CALLS.items():
        actual_target = branch_target(binary, segments, address)
        if actual_target != expected_target:
            raise ValueError(f"ARM64 BL at {address:#x}: expected {expected_target:#x}, got {actual_target:#x}")
        calls[hex(address)] = hex(actual_target)
    branches: dict[str, str] = {}
    for address, expected_target in EXPECTED_DIRECT_BRANCHES.items():
        actual_target = direct_branch_target(binary, segments, address)
        if actual_target != expected_target:
            raise ValueError(f"ARM64 B at {address:#x}: expected {expected_target:#x}, got {actual_target:#x}")
        branches[hex(address)] = hex(actual_target)

    literal_usage = {
        name: decode_string_usage(binary, inputs["global_metadata"], segments, name, address)
        for name, address in STRING_HANDLES.items()
    }
    if "DAT_01e6bdc8" not in ghidra_pseudocode or "1.0 - (float)lVar1 / (float)iVar3" not in ghidra_pseudocode:
        raise ValueError("Ghidra pseudocode no longer shows the fightbar lookup and ratio expression")
    if "*(undefined4 *)(lVar1 + 0x108) = param_1" not in queries["h_setdamage"]["normalized_result"]:
        raise ValueError("Ghidra helper write at offset +0x108 changed")
    if "*(undefined4 *)(lVar1 + 0x10c) = param_2" not in queries["h_setdamage"]["normalized_result"]:
        raise ValueError("Ghidra helper write at offset +0x10c changed")

    result = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["unityframework"],
            "metadata_sha256": hashes["global_metadata"],
        },
        "analysis": {
            "scope": "Static trace of the combat-button callback and root.gofight; this does not recover combat resolution.",
            "button_callback": {
                "method": "root.<showcrect0>b__106_11",
                "entry": "0x00BE294C",
                "sequence": ["root.playsebt", "tail-branch root.gofight"],
                "gofight_entry": "0x00B79FE8",
            },
            "gofight": {
                "stored_field": "root.ints at +0xA8",
                "dns_static_fields": {
                    "fighttime": {"name": "dns.fighttime", "type": "System.Int32", "offset": "0x1E8", "value": fighttime["value"]},
                    "vector_return_storage": {"name": "dns.v2", "type": "UnityEngine.Vector2", "offset": "0x108", "component_offsets": ["0x108", "0x10C"]},
                },
                "dictionary_actions": [
                    "Reads dns.fighttime at static-field offset +0x1E8 (value 6) and writes it to root.ints under fightbar.",
                    "Reads fightbar and computes 1 - dictionary_value / dns.fighttime before passing the scaled first component and zero to dns.cv2.",
                ],
                "referenced_ui_literals": list(literal_usage),
                "resolved_direct_callees": queries["gofight_callees"]["normalized_result"],
                "observed_helper_b2b388": "mydicint.get_Item dictionary lookup wrapper by exact Cpp2IL method address/signature.",
                "observed_helper_b2ba28": "The direct callee is dns.cv2(System.Single x, System.Single y): it stores both components in dns.v2 at +0x108/+0x10C and returns them as UnityEngine.Vector2; gofight passes that value to RectTransform.set_sizeDelta for fightbar/Image.",
                "observed_body_boundary": "This body covers the fight button, initial fightbar value and fightbar/Image sizeDelta update; it contains no recovered victory/defeat, damage, death, or reward settlement rule.",
            },
            "progress_initialization": {
                "dictionary_key": "fightbar",
                "value": fighttime["value"],
                "fighttime_field_offset": fighttime["native_field_offset"],
                "fighttime_field_name": "dns.fighttime",
                "remaining_fraction": "1 - 6 / 6 = 0",
                "write_call_address": "0x00B7A114",
                "evidence": "root.gofight loads the integer at singleton +0x1E8, pairs it with the fightbar key, and writes it through mydicint.set_Item; the value and offset are read from the hash-pinned dns extraction.",
            },
            "progress_normalization": {
                "expression": "1 - fightbar / fighttime",
                "fightbar_key": "fightbar",
                "fighttime_value": fighttime["value"],
                "field_offset": fighttime["native_field_offset"],
                "field_name": "dns.fighttime",
                "native_time_unit": "unknown",
                "verified_load_addresses": ["0x00B7A32C", "0x00B7A104"],
                "verified_arithmetic_addresses": ["0x00B7A340", "0x00B7A344", "0x00B7A34C"],
                "evidence": "Cpp2IL ARM64 instructions and Ghidra pseudocode agree on the fightbar lookup, fighttime divisor, and 1 - value/fighttime calculation; units and later cadence remain unresolved.",
            },
            "caller_scope": "Ghidra reports one resolved direct caller at 0xBE294C. Its call-relationship coverage explicitly excludes unresolved computed/indirect references, so this is not proof that no other indirect caller exists.",
        },
        "evidence": {
            "ghidra_evidence_file": str(EVIDENCE.relative_to(PROJECT)),
            "ghidra_evidence_ids": EVIDENCE_IDS,
            "cpp2il_sources": {
                "root.txt": hashes["root.txt"],
                "root.cs": hashes["root.cs"],
                "dns.txt": hashes["dns.txt"],
                "dns.cs": hashes["dns.cs"],
                "mydicint.txt": hashes["mydicint.txt"],
                "recovered-static-game-data.json": hashes["static_game_data"],
            },
            "decoded_string_usage_handles": literal_usage,
            "instruction_words": instruction_words,
            "verified_direct_calls": calls,
            "verified_tail_branches": branches,
            "ghidra_analysis_profile_digest": evidence["provider"]["analysis_profile_digest"],
        },
        "limitations": [
            "Ghidra pseudocode is a decompiler output, not original source code.",
            "Only resolved direct call relationships are covered; indirect/computed call edges remain unknown.",
            "No original-app launch, interaction, or runtime comparison was performed.",
            "Battle outcome, damage, death, reward side effects, and exact party cap remain unresolved.",
            "The native time unit and subsequent fightbar update cadence are unresolved; the dns.v2 return buffer identity does not establish any combat damage semantics.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "verified_string_literals": len(literal_usage),
        "verified_instruction_words": len(instruction_words),
        "verified_direct_calls": len(calls),
        "verified_tail_branches": len(branches),
        "gofight_entry": "0x00B79FE8",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
