#!/usr/bin/env python3
"""Verify the native root.ints[year] value read by event-59 history writes."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    branch_target,
    macho_segments,
    sha256,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
EVENT59_REPORT = PROJECT / "research/evidence/native-guest-event59-compensation-analysis.json"
YEAR_REPORT = PROJECT / "research/evidence/native-person-history-year-analysis.json"
TIME_LOOP_REPORT = PROJECT / "research/evidence/native-time-loop-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-person-event59-year-analysis.json"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "event59_report": "209b2498365a93fb3570b7be1d4adeeda9dd308c77a1760cb6bdab0a799fb364",
    "year_report": "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029",
    "time_loop_report": "6892b9aa77d3f2ae0465c2e1415ff1ab7c93cc5b6d7fb6d4fd0940b7b64b1925",
}

EXPECTED_CALLS = {
    "mainloop0_to_ctoday": (0x00BCD284, 0x00BCD9CC),
    "mainloop0_to_showlrect0": (0x00BCD28C, 0x00B64D08),
    "showlrect0_to_redate": (0x00B65404, 0x00B65F6C),
    "mainloop0_to_root_addday": (0x00BCD444, 0x00BD0954),
    "mainloop0_to_dayevent": (0x00BCD44C, 0x00B93298),
    "ctoday_person_addday_live": (0x00BCEBD0, 0x00B0CDA8),
    "ctoday_person_addday_other": (0x00BCEE24, 0x00B0CDA8),
    "person_addday_event59_to_addhistory": (0x00B0F7A0, 0x00B452A4),
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line == f"Method: {signature}"]
    require(len(starts) == 1, f"expected exactly one Cpp2IL method {signature!r}, found {len(starts)}")
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def verify_call(binary: bytes, segments: list[tuple[int, int, int, str]], body: str,
                name: str, pc: int, expected_target: int) -> dict:
    actual_target = branch_target(binary, segments, pc)
    require(actual_target == expected_target,
            f"{name} target changed at {pc:#x}: {actual_target:#x}")
    pattern = rf"^\s*0x{pc:08X}\s+BL\s+0x{expected_target:X}\s*$"
    require(re.search(pattern, body, re.MULTILINE | re.IGNORECASE) is not None,
            f"Cpp2IL disassembly anchor missing for {name} at {pc:#x}")
    return {"name": name, "call_site_va": hex(pc), "target_va": hex(actual_target)}


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    require(sha256(binary) == EXPECTED_UNITY_SHA256, "UnityFramework SHA-256 changed")
    require(sha256(metadata) == EXPECTED_METADATA_SHA256, "global metadata SHA-256 changed")

    source_paths = {
        "root_isil": ROOT_ISIL,
        "person_isil": PERSON_ISIL,
        "event59_report": EVENT59_REPORT,
        "year_report": YEAR_REPORT,
        "time_loop_report": TIME_LOOP_REPORT,
    }
    source_hashes = {}
    for key, path in source_paths.items():
        data = path.read_bytes()
        actual = sha256(data)
        require(actual == EXPECTED_HASHES[key], f"{key} SHA-256 changed: {actual}")
        source_hashes[key] = actual

    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    person_text = PERSON_ISIL.read_text(encoding="utf-8")
    writer_report = json.loads(EVENT59_REPORT.read_text(encoding="utf-8"))
    year_report = json.loads(YEAR_REPORT.read_text(encoding="utf-8"))
    time_report = json.loads(TIME_LOOP_REPORT.read_text(encoding="utf-8"))
    require(writer_report["event_context"]["partner_history_and_effects"]["personal_payload"]
            == "[year, 59, actor.fami, actor.id, selectedFriend.id, displayAmount, displayFlag]",
            "event-59 personal writer schema changed")
    require(int(year_report["method"]["entry_va"], 16) == 0xB452A4,
            "person.addhistory method entry changed")
    require(year_report["method"]["dictionary_field"] == "root.ints",
            "person.addhistory dictionary field changed")
    require(year_report["calendar_semantics"]["year_key"] == "year",
            "person.addhistory year-cache key changed")
    require(year_report["method"]["writes_lookup_result_to"]
            == "the caller-supplied history payload array element 0 (data offset +0x20)",
            "person.addhistory cached-year write changed")
    require(time_report["mainloop"]["mainloop0_body_order"]["call_order"] == [
        {"method": "System.Void mainloop0()", "call_address": "0x00BCD284", "calls": "System.Void ctoday()"},
        {"method": "System.Void ctoday()", "call_address": "0x00BCDCF0", "calls": "System.Void ccrect1()"},
        {"method": "System.Void ccrect1()", "call_address": "0x00BD25D4", "calls": "person.addhistory(event 12)"},
        {"method": "System.Void mainloop0()", "call_address": "0x00BCD28C", "calls": "System.Void showlrect0()"},
        {"method": "System.Void showlrect0()", "call_address": "0x00B65404", "calls": "root.redate"},
        {"method": "System.Void mainloop0()", "call_address": "0x00BCD444", "calls": "root.addday"},
        {"method": "System.Void mainloop0()", "call_address": "0x00BCD44C", "calls": "root.dayevent"},
    ], "mainloop call-order evidence changed")

    bodies = {
        "mainloop0": method_body(root_text, "System.Void mainloop0()"),
        "ctoday": method_body(root_text, "System.Void ctoday()"),
        "showlrect0": method_body(root_text, "System.Void showlrect0()"),
        "person_addday": method_body(person_text, "System.Void addday()"),
    }
    expected_body = {
        "mainloop0_to_ctoday": "mainloop0",
        "mainloop0_to_showlrect0": "mainloop0",
        "showlrect0_to_redate": "showlrect0",
        "mainloop0_to_root_addday": "mainloop0",
        "mainloop0_to_dayevent": "mainloop0",
        "ctoday_person_addday_live": "ctoday",
        "ctoday_person_addday_other": "ctoday",
        "person_addday_event59_to_addhistory": "person_addday",
    }
    calls = []
    for name, (pc, target) in EXPECTED_CALLS.items():
        calls.append(verify_call(binary, segments, bodies[expected_body[name]], name, pc, target))

    # Event 59 allocates its seven-value person.addhistory input, stores 59 at
    # element 1, then invokes the shared writer that prepends root.ints[year].
    require("0x00B0F730 MOVZ W1, 0x7" in bodies["person_addday"]
            and "0x00B0F734 BL 0xA549C4" in bodies["person_addday"],
            "event-59 seven-element personal-history array allocation changed")
    require("0x00B0F74C MOVZ W9, 0x3B" in bodies["person_addday"]
            and "0x00B0F750 STR W9, [X1 + 0x24]" in bodies["person_addday"],
            "event-59 personal-history event code store changed")

    order = time_report["mainloop"]["mainloop0_body_order"]["call_order"]
    ctoday_pc = next(int(call["call_address"], 16) for call in order if call["calls"] == "System.Void ctoday()")
    show_pc = next(int(call["call_address"], 16) for call in order if call["calls"] == "System.Void showlrect0()")
    redate_pc = next(int(call["call_address"], 16) for call in order if call["calls"] == "root.redate")
    require(ctoday_pc < show_pc and redate_pc == 0xB65404,
            "mainloop no longer invokes ctoday before showlrect0 -> root.redate")

    output = {
        "status": "PASS_HASH_PINNED_EVENT59_NATIVE_YEAR_CACHE_ORDER",
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "target": {
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "metadata_sha256": EXPECTED_METADATA_SHA256,
        },
        "event59_writer": {
            "method": "person.addday()",
            "entry_va": "0x00B0CDA8",
            "history_write_call_va": "0x00B0F7A0",
            "history_write_target_va": "0x00B452A4",
            "personal_input": writer_report["event_context"]["partner_history_and_effects"]["personal_payload"],
            "time_of_year_read": "person.addhistory reads root.ints['year'] at the writer call",
        },
        "verified_call_order": calls,
        "timing": {
            "order": [
                "mainloop0 calls ctoday",
                "ctoday calls person.addday, including the event-59 writer path",
                "ctoday returns; mainloop0 calls showlrect0",
                "showlrect0 calls root.redate and refreshes ints['year']",
                "mainloop0 later calls root.addday and advances ints['time']",
            ],
            "event59_year_source": "The year in the event-59 personal record is the cached root.ints['year'] value left by the preceding redate refresh, before this xun's redate.",
            "year_boundary_implication": "At time 360 with cached year 10, an event-59 record written during ctoday uses year 10; the later redate refreshes the cache to year 11.",
        },
        "source_hashes": source_hashes,
        "limitations": [
            "This proves the year-cache read order and value source, not the event-59 probability or Unity RNG stream/call-order parity.",
            "The exact display date label is not serialized in person.history; local event-date labels remain separate from the verified native formatter year.",
            "Controlled original-app event replay and rendered-text comparison remain unrun.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "calls_checked": len(calls), "output": str(OUTPUT)}))


if __name__ == "__main__":
    main()
