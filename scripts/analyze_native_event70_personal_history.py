#!/usr/bin/env python3
"""Pin the native event-70 personal-history writer and formatter branch."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from analyze_native_event69_leave_history import decode_history_target, string_binding, verify_call
from analyze_native_event70_history import adr_target
from analyze_native_person_history_formatter import method_body, read_word
from extract_static_game_data import METADATA, UNITY, add_target, adrp_target, macho_segments

PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
WRITER_REPORT = PROJECT / "research/evidence/native-doevent-71-72-analysis.json"
EVENT69_REPORT = PROJECT / "research/evidence/native-event69-leave-history-analysis.json"
EVENT70_REPORT = PROJECT / "research/evidence/native-event70-history-analysis.json"
RESOURCE_MODULE = PROJECT / "src/native-history-resource-candidates.mjs"
OUTPUT = PROJECT / "research/evidence/native-event70-personal-history-analysis.json"

EXPECTED_HASHES = {
    str(UNITY): "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    str(METADATA): "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    str(INFOHISTORY_ISIL.relative_to(PROJECT)): "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    str(WRITER_REPORT.relative_to(PROJECT)): "2c8b83d0e9534c27505d65e4a3ac7cae442e4e4f41de6a3d44b17bae151b3f87",
    str(EVENT69_REPORT.relative_to(PROJECT)): "b17ca0ea17b6aec6ab42d1d9826291d19005329a877f47d794dede64b84e4f3c",
    str(EVENT70_REPORT.relative_to(PROJECT)): "c0754a4a7c163704158fbca29cfb86e48bef423a330fdf7438d03d1341863f93",
    str(RESOURCE_MODULE.relative_to(PROJECT)): "8798464a277d2b906ca125af72182a775d46fdd14672283e1cf24d00e8cdffe8",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def instruction_at(lines: list[str], address: int) -> str:
    prefix = f"\t0x{address:08X} "
    for line in lines:
        if line.startswith(prefix):
            return line[len(prefix):]
    raise ValueError(f"missing infohistory instruction at {address:#x}")


def main() -> None:
    for relative_path, expected_hash in EXPECTED_HASHES.items():
        actual_hash = sha256(PROJECT / relative_path) if not Path(relative_path).is_absolute() else sha256(Path(relative_path))
        if actual_hash != expected_hash:
            raise ValueError(f"pinned source changed: {relative_path} ({actual_hash})")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    infohistory_text = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    infohistory = method_body(infohistory_text, "System.String[] re(System.Int32[] list)").splitlines()

    table_base = add_target(binary, 0x00AF1720, 10, adrp_target(binary, 0x00AF171C, 10))
    branch_base = adr_target(binary, 0x00AF1724, 11)
    event70_dispatch = decode_history_target(binary, segments, table_base, branch_base, 70, 70 - 2)
    if (table_base != 0x001A9A3BA or branch_base != 0x00AF1734
        or event70_dispatch != {
            "event_id": 70,
            "table_index": 68,
            "entry_va": "0x1a9a442",
            "entry_halfword": "0x1757",
            "branch_target_va": "0xaf7490",
        }):
        raise ValueError(f"event-70 personal infohistory dispatch changed: {event70_dispatch}")

    writer_report = json.loads(WRITER_REPORT.read_text(encoding="utf-8"))
    expiry = writer_report["leave_event_lifecycle"]["person_leaveevent"]["event_70_expiry"]
    history = expiry["history"]
    if (history.get("personal_input_payload") != [0, 70, "candidateId", "sourceId"]
        or history.get("personal_addhistory_call") != "0x00B47DC4"):
        raise ValueError("event-70 personal history writer payload changed")

    event69_report = json.loads(EVENT69_REPORT.read_text(encoding="utf-8"))
    generic_writer = event69_report["history_writers"]["personal"]
    if (generic_writer.get("method") != "person.addhistory(System.Int32[] list)"
        or generic_writer.get("year_source", {}).get("write_va") != "0x00B4539C"
        or generic_writer.get("year_source", {}).get("basis", "").find("root.ints['year']") < 0):
        raise ValueError("generic person.addhistory year-prefix writer evidence changed")

    event70_report = json.loads(EVENT70_REPORT.read_text(encoding="utf-8"))
    resource_bindings = event70_report.get("formatter", {}).get("resource_bindings", {})
    for key, adrp_pc, add_pc, register in (
        ("event0", 0x00AF74D0, 0x00AF74D4, 8),
        ("event1", 0x00AF751C, 0x00AF7520, 8),
        ("name", 0x00AF7578, 0x00AF757C, 21),
        ("eventt700", 0x00AF75AC, 0x00AF75B0, 8),
        ("eventt701", 0x00AF761C, 0x00AF7620, 8),
    ):
        binding = string_binding(binary, segments, metadata, key, adrp_pc, add_pc, register)
        recorded_binding = resource_bindings.get(key)
        if recorded_binding is None or recorded_binding.get("string_literal_handle") != binding["handle"]:
            raise ValueError(f"event-70 personal resource binding changed: {key}")
        resource_bindings[key] = binding

    expected_instructions = {
        0x00AF7490: "ADRP X8, 0x133D000",
        0x00AF749C: "MOVZ W1, 0x5",
        0x00AF74FC: "ADD X0, X19, 0x20",
        0x00AF7504: "BL 0xF5955C",
        0x00AF7544: "BL 0xE00B40",
        0x00AF7554: "MOVZ X1, 0x0",
        0x00AF7568: "ADD X0, X19, 0x28",
        0x00AF7588: "BL 0xDF466C",
        0x00AF7594: "MOVZ W1, 0x1",
        0x00AF75AC: "ADRP X8, 0x1374000",
        0x00AF75D0: "BL 0x9465BC",
        0x00AF75E0: "ADD X0, X19, 0x2C",
        0x00AF75F8: "BL 0xDF466C",
        0x00AF7604: "MOVZ W1, 0x3",
        0x00AF761C: "ADRP X8, 0x1374000",
        0x00AF7640: "BL 0x9465BC",
    }
    actual_instructions = {hex(pc): instruction_at(infohistory, pc) for pc in expected_instructions}
    if any(actual_instructions[hex(pc)] != expected for pc, expected in expected_instructions.items()):
        raise ValueError(f"event-70 personal formatter instruction sequence changed: {actual_instructions}")

    call_targets = {
        0x00AF7504: 0x00F5955C,
        0x00AF7530: 0x00CC027C,
        0x00AF7544: 0x00E00B40,
        0x00AF7558: 0x009465BC,
        0x00AF7570: 0x00F5955C,
        0x00AF7588: 0x00DF466C,
        0x00AF75C0: 0x00CC027C,
        0x00AF75D0: 0x009465BC,
        0x00AF75E8: 0x00F5955C,
        0x00AF75F8: 0x00DF466C,
        0x00AF7608: 0x009465BC,
        0x00AF7630: 0x00CC027C,
        0x00AF7640: 0x009465BC,
    }
    for call_pc, target in call_targets.items():
        verify_call(binary, segments, call_pc, target)

    raw_words = {
        hex(pc): f"0x{read_word(binary, segments, pc):08x}"
        for pc in (0x00AF7490, 0x00AF74FC, 0x00AF7504, 0x00AF7544, 0x00AF7558,
                   0x00AF7568, 0x00AF7588, 0x00AF7598, 0x00AF75D0, 0x00AF75E0,
                   0x00AF75F8, 0x00AF7608, 0x00AF761C, 0x00AF7630, 0x00AF7640)
    }
    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT70_PERSONAL_HISTORY_WRITER_AND_FORMATTER",
        "target": {"application": "/Applications/建立门派.app", "version": "1.368", "build": "4"},
        "writer": {
            "method": "person.leaveevent event-70 success branch",
            "call_va": "0x00B47DC4",
            "payload_before_person_addhistory": [0, 70, "candidateId", "sourceId"],
            "stored_payload": ["root.ints['year']", 70, "candidateId", "sourceId"],
            "history_row_shape": ["historyPersonId", "nativeYear", 70, "candidateId", "sourceId"],
            "year_capture": "person.addhistory overwrites list[0] with root.ints['year'] before appending the same array to person.history",
            "history_owner": "sourceId",
        },
        "dispatch": event70_dispatch,
        "formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "branch_va": "0x00AF7490",
            "string_array_length": 5,
            "ordered_output_segments": [
                "event0 + list[0].ToString() + event1",
                "name{list[2]}",
                "eventt700",
                "name{list[3]}",
                "eventt701",
            ],
            "name_token_flow": "list[2] and list[3] are converted to strings, prefixed with the StringLiteral key 'name', and resolved through the native history-text lookup",
            "optional_tail_gate": "list.Length > 2 emits output slots 3 and 4; the verified event-70 writer supplies four integers",
            "resource_bindings": resource_bindings,
            "localized_text": {
                key: resource_bindings[key].get("localized_text", key)
                for key in ("event0", "event1", "eventt700", "eventt701")
            },
        },
        "raw_arm64_instruction_words": raw_words,
        "verified_call_targets": {hex(pc): hex(target) for pc, target in call_targets.items()},
        "source_hashes": EXPECTED_HASHES,
        "limitations": [
            "The formatter is pinned statically; no controlled original-app event-70 replay or visual comparison was performed.",
            "The sect-history formatter separately reads the current global year; this report covers the personal-history payload, which captures the event year in person.addhistory.",
            "Event-70 candidate dictionary slot parity and Unity global RNG parity remain unresolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: event-70 personal payload, captured year, five formatter slots, resource handles and ARM64 calls pinned")


if __name__ == "__main__":
    main()
