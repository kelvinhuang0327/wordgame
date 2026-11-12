#!/usr/bin/env python3
"""Verify the tianti threshold controlling person.lvup's deadfly call."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from analyze_native_person_death import decode_b_cond_target, decode_bl_target, decode_tbz_target, read_instruction
from decode_native_calendar import METADATA, decode_global_string
from extract_static_game_data import EXPECTED_METADATA_SHA256, EXPECTED_UNITY_SHA256, UNITY, file_offset_for_va, macho_segments


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-cday-high-realm-deadfly-gate-analysis.json"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
MYDICINT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
EXPECTED_PERSON_ISIL_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
EXPECTED_MYDICINT_ISIL_SHA256 = "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989"
EXPECTED_PERSON_FIELDS_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
TARGET = {
    "app": "/Applications/建立门派.app",
    "version": "1.368 build 4",
    "unityframework_sha256": EXPECTED_UNITY_SHA256,
    "metadata_sha256": EXPECTED_METADATA_SHA256,
    "architecture": "arm64",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require_sha(path: Path, expected: str, label: str) -> bytes:
    raw = path.read_bytes()
    actual = sha256(raw)
    if actual != expected:
        raise ValueError(f"{label} SHA-256 changed: expected {expected}, got {actual}")
    return raw


def main() -> None:
    binary = require_sha(UNITY, EXPECTED_UNITY_SHA256, "UnityFramework")
    metadata = require_sha(METADATA, EXPECTED_METADATA_SHA256, "global-metadata.dat")
    person_isil = require_sha(PERSON_ISIL, EXPECTED_PERSON_ISIL_SHA256, "person ISIL")
    mydicint_isil = require_sha(MYDICINT_ISIL, EXPECTED_MYDICINT_ISIL_SHA256, "mydicint ISIL")
    person_fields = require_sha(PERSON_FIELDS, EXPECTED_PERSON_FIELDS_SHA256, "person fields")
    person_text = person_isil.decode("utf-8")
    mydicint_text = mydicint_isil.decode("utf-8")
    person_fields_text = person_fields.decode("utf-8")
    if "Method: System.Void deadfly()" not in person_text:
        raise ValueError("Pinned person ISIL no longer declares person.deadfly")
    if "Method: System.Int64 get_Item(System.String i)" not in mydicint_text:
        raise ValueError("Pinned mydicint ISIL no longer declares Int64 get_Item(String)")
    if "public int lvuptime; //Field offset: 0x168" not in person_fields_text:
        raise ValueError("Pinned person type no longer identifies +0x168 as lvuptime")

    segments = macho_segments(binary)
    tianti_literals = [
        decode_global_string(
            binary,
            metadata,
            segments,
            name,
            (adrp, add, register, 0x1E70D40, "tianti"),
        )
        for name, adrp, add, register in [
            ("tianti_increment_key", 0xB43E0C, 0xB43E10, 21),
            ("tianti_deadfly_gate_key", 0xB43F5C, 0xB43F60, 8),
        ]
    ]

    sites = {
        "ascension_clear_lvuptime": 0xB43B0C,
        "tianti_lookup": 0xB43F68,
        "tianti_compare_10": 0xB43F6C,
        "skip_deadfly_if_at_least_10": 0xB43F70,
        "deadfly_call": 0xB4411C,
        "deadfly_guest_gate": 0xB45CA8,
        "gameend_unequal_branch": 0xB43FB0,
        "gameend_true_branch": 0xB43FEC,
    }
    words = {name: read_instruction(binary, segments, address) for name, address in sites.items()}
    expected_words = {
        "ascension_clear_lvuptime": 0xB9016A7F,
        "tianti_lookup": 0x97FF9D08,
        "tianti_compare_10": 0x7100281F,
        "skip_deadfly_if_at_least_10": 0x54000DCA,
        "deadfly_call": 0x940006A9,
        "deadfly_guest_gate": 0x37005C48,
    }
    for name, expected in expected_words.items():
        if words[name] != expected:
            raise ValueError(f"Instruction changed at {sites[name]:#x}: expected {expected:#010x}, got {words[name]:#010x}")

    lookup_target = decode_bl_target(sites["tianti_lookup"], words["tianti_lookup"])
    skip_target = decode_b_cond_target(sites["skip_deadfly_if_at_least_10"], words["skip_deadfly_if_at_least_10"])
    deadfly_target = decode_bl_target(sites["deadfly_call"], words["deadfly_call"])
    if (lookup_target, skip_target, deadfly_target) != (0xB2B388, 0xB44128, 0xB45BC0):
        raise ValueError("The raw person.lvup lookup, threshold branch, or deadfly target changed")
    if not re.search(r"Method: System\.Void deadfly\(\).*?0x00B45BC0", person_text, re.S):
        raise ValueError("Pinned person ISIL no longer anchors deadfly at 0xB45BC0")
    if not re.search(r"Method: System\.Int64 get_Item\(System\.String i\).*?0x00B2B388", mydicint_text, re.S):
        raise ValueError("Pinned mydicint ISIL no longer anchors get_Item at 0xB2B388")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_TIANTI_DEADFLY_GATE_AND_LVUPTIME_RESET",
        "target": TARGET,
        "authority": "Exact installed UnityFramework ARM64 bytes, pinned Cpp2IL ISIL, and metadata StringLiteral decoding",
        "source_pins": {
            "unityframework_sha256": sha256(binary),
            "metadata_sha256": sha256(metadata),
            "person_isil": {"path": str(PERSON_ISIL.relative_to(PROJECT)), "sha256": sha256(person_isil)},
            "mydicint_isil": {"path": str(MYDICINT_ISIL.relative_to(PROJECT)), "sha256": sha256(mydicint_isil)},
            "person_fields": {"path": str(PERSON_FIELDS.relative_to(PROJECT)), "sha256": sha256(person_fields)},
        },
        "native_behavior": {
            "high_realm_ascension_reset": {
                "field": "person.lvuptime",
                "offset": "0x168",
                "field_declaration": "public int lvuptime; //Field offset: 0x168",
                "store_site": hex(sites["ascension_clear_lvuptime"]),
                "store_instruction": hex(words["ascension_clear_lvuptime"]),
                "effect": "Write zero to lvuptime in the high-realm ascension sequence before set_live(false).",
            },
            "shared_tail_gate": "The non-guest person.lvup tail reads the updated ints['tianti'] value at 0xB43F68.",
            "literal_decoding": tianti_literals,
            "threshold": {
                "key": "tianti",
                "comparison": "updated tianti >= 10 branches around person.deadfly; the call path is taken when updated tianti < 10, subject to initialized native state and surrounding null guards.",
                "compare_site": hex(sites["tianti_compare_10"]),
                "compare_instruction": hex(words["tianti_compare_10"]),
                "branch_site": hex(sites["skip_deadfly_if_at_least_10"]),
                "branch_instruction": hex(words["skip_deadfly_if_at_least_10"]),
                "branch_target": hex(skip_target),
            },
            "deadfly_call": {
                "site": hex(sites["deadfly_call"]),
                "instruction": hex(words["deadfly_call"]),
                "target": hex(deadfly_target),
                "person_method_entry": "0x00B45BC0",
                "guest_gate_site": hex(sites["deadfly_guest_gate"]),
                "guest_gate_word": hex(words["deadfly_guest_gate"]),
            },
            "subbranches": {
                "gameend_unequal_target": hex(decode_b_cond_target(sites["gameend_unequal_branch"], words["gameend_unequal_branch"])),
                "gameend_true_target": hex(decode_tbz_target(sites["gameend_true_branch"], words["gameend_true_branch"])),
                "convergence": "Both side branches rejoin at 0xB4407C before the person.deadfly call; the tianti >= 10 branch skips it at 0xB44128.",
            },
        },
        "prototype_mapping": {
            "source": "src/game.mjs",
            "behavior": "After a successful non-guest high-realm tianti update, call the mapped deadfly equipment/apprentice/legacy/job helpers only when effectiveProgress < 10. Guests skip the tail. Unknown tianti state leaves deadfly outcome explicitly unknown.",
            "regression": "test/game.test.mjs: advanceSeason applies the native cday high-realm forced lvup and early-return gates",
        },
        "limitations": [
            "The full non-guest history/relationship tail is still partial, and other RNG call ordering is not established.",
            "Full Unity RNG state parity and controlled original-app behavior are unverified.",
        ],
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "deadfly_gate": report["native_behavior"]["threshold"], "output": str(OUTPUT.relative_to(PROJECT))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
