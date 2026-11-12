#!/usr/bin/env python3
"""Pin root.showlrect0's native negative-money balance clamp."""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from decode_native_work_resource_keys import (
    EXPECTED_ROOT_DUMP_SHA256,
    GLOBALS,
    decode_literal,
)
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    adrp_target,
    add_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
OUTPUT = PROJECT / "research/evidence/native-money-display-clamp-analysis.json"
ENTRY = 0x00B6536C
KEY_ADD = 0x00B65370
GET_ITEM_CALL = 0x00B65380
SIGN_COMPARE = 0x00B65384
NONNEGATIVE_BRANCH = 0x00B65388
SET_ITEM_CALL = 0x00B653C0


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def method_body(dump: str, signature: str) -> str:
    marker = f"Method: {signature}\n"
    start = dump.find(marker)
    if start < 0:
        raise ValueError(f"missing hash-pinned method {signature}")
    end = dump.find("\nMethod: ", start + len(marker))
    return dump[start:end if end >= 0 else None]


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_dump = ROOT_DUMP.read_text(encoding="utf-8")
    hashes = {
        "unityframework": sha256(binary),
        "metadata": sha256(metadata),
        "root_isil": sha256(ROOT_DUMP.read_bytes()),
    }
    require(hashes["unityframework"] == EXPECTED_UNITY_SHA256, "UnityFramework digest changed")
    require(hashes["metadata"] == EXPECTED_METADATA_SHA256, "global-metadata digest changed")
    require(hashes["root_isil"] == EXPECTED_ROOT_DUMP_SHA256, "Cpp2IL root ISIL digest changed")

    body = method_body(root_dump, "System.Void showlrect0()")
    expected_isil = (
        "0x00B65378 LDR X1, [X22]",
        "0x00B65380 BL 0xB3C18C",
        "0x00B65384 FCMP D0, 0x0",
        "0x00B65388 B.PL 0xB653C4",
        "0x00B653B4 LDR X1, [X22]",
        "0x00B653B8 FMOV D0, X31",
        "0x00B653C0 BL 0xB3C234",
    )
    for instruction in expected_isil:
        require(instruction in body, f"root.showlrect0 clamp instruction changed: {instruction}")

    segments = macho_segments(binary)
    expected_words = {
        ENTRY: 0xB0009856,
        KEY_ADD: 0x910C82D6,
        0x00B65378: 0xF94002C1,
        GET_ITEM_CALL: 0x97FF5B83,
        SIGN_COMPARE: 0x1E602008,
        NONNEGATIVE_BRANCH: 0x540001E5,
        0x00B653B4: 0xF94002C1,
        0x00B653B8: 0x9E6703E0,
        SET_ITEM_CALL: 0x97FF5B9D,
    }
    raw_checks = {}
    for address, expected in expected_words.items():
        actual = struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]
        require(actual == expected, f"raw ARM64 instruction changed at {address:#x}: {actual:#010x}")
        raw_checks[hex(address)] = hex(actual)

    key_address = add_target(binary, KEY_ADD, 22, adrp_target(binary, ENTRY, 22))
    require(key_address == GLOBALS["money"], f"showlrect0 key is not the pinned money literal: {key_address:#x}")
    literal = decode_literal(binary, metadata, segments, "money", key_address)
    get_target = branch_target(binary, segments, GET_ITEM_CALL)
    set_target = branch_target(binary, segments, SET_ITEM_CALL)
    require(get_target == 0x00B3C18C, f"unexpected mydicfloat.get_Item target: {get_target:#x}")
    require(set_target == 0x00B3C234, f"unexpected mydicfloat.set_Item target: {set_target:#x}")

    report = {
        "evidence_version": 1,
        "status": "PASS_HASH_PINNED_NATIVE_OVERVIEW_MONEY_NEGATIVE_CLAMP",
        "checked_at": "2026-10-29",
        "subject": "原生主畫面金錢餘額負值歸零",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["unityframework"],
            "metadata_sha256": hashes["metadata"],
        },
        "finding": {
            "method": "root.showlrect0()",
            "entry": "0x00B64D08",
            "key": literal["literal"],
            "key_global_va": hex(key_address),
            "get_item": {"address": hex(GET_ITEM_CALL), "target": hex(get_target)},
            "condition": "Read the Double balance and compare it with 0. B.PL skips the write for nonnegative values; a negative value falls through to set_Item.",
            "write": {"address": hex(SET_ITEM_CALL), "target": hex(set_target), "value": 0.0},
            "rule": "When the native overview update reads money < 0, it writes money = 0. Existing nonnegative balances are unchanged.",
            "raw_instruction_words": raw_checks,
            "string_literal_evidence": literal,
        },
        "prototype_delta": {
            "implemented": "Rendering the imported native overview now clamps a negative money float to zero and synchronizes nativeFloats, nativeSaveMaps.floats, and resources.stones.",
            "scope": "Imported native float-map mode only; local prototype-only saves retain their existing resource behavior.",
        },
        "sources": {
            "root_isil": {"path": str(ROOT_DUMP.relative_to(PROJECT)), "sha256": hashes["root_isil"]},
            "unityframework": {"path": str(UNITY), "sha256": hashes["unityframework"]},
            "global_metadata": {"path": str(METADATA), "sha256": hashes["metadata"]},
        },
        "limitations": [
            "This proves the money balance clamp only; it does not map the visible money trend-arrow caller. root.moneyspeeds() reads moneyspeed, but no direct call site was found in the searched ISIL text corpus.",
            "The analysis establishes the in-memory map write. It does not establish autosave timing or every other path that may alter money.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "output": str(OUTPUT.relative_to(PROJECT)), "key": literal["literal"], "write_target": hex(set_target)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
