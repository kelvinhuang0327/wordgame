#!/usr/bin/env python3
"""Pin the personal infohistory formatter branch for lifespan-pill event 93."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from analyze_native_person_history_formatter import decode_halfword
from extract_static_game_data import UNITY, add_target, adrp_target, macho_segments


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
PERSON_HISTORY_YEAR = PROJECT / "research/evidence/native-person-history-year-analysis.json"
LIFESPAN_REPORT = PROJECT / "research/evidence/native-lifespan-pill-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-event93-personal-history-analysis.json"

EXPECTED_HASHES = {
    "unityframework": (UNITY, "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"),
    "infohistory_isil": (INFOHISTORY, "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14"),
    "resource_export": (RESOURCE_EXPORT, "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"),
    "person_history_year_report": (PERSON_HISTORY_YEAR, "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029"),
    "lifespan_writer_report": (LIFESPAN_REPORT, "c66eb026b5c6f4c1ca3895604f8bce2bd189b6881791fb80dfa0ea3841c8aa96"),
}


def read_pinned(path: Path, expected: str) -> tuple[bytes, str]:
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        raise ValueError(f"{path.relative_to(PROJECT)} SHA-256 changed: {actual}")
    return raw, actual


def method_lines(source: str, signature: str) -> dict[int, str]:
    start = source.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method {signature} was not found")
    next_method = source.find("\nMethod: ", start + 1)
    body = source[start:] if next_method < 0 else source[start:next_method]
    return {
        int(address, 16): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", body, flags=re.MULTILINE
        )
    }


def main() -> None:
    sources = {}
    loaded = {}
    for name, (path, expected) in EXPECTED_HASHES.items():
        loaded[name], sources[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)] = read_pinned(path, expected)

    instructions = method_lines(
        loaded["infohistory_isil"].decode("utf-8"),
        "System.String[] re(System.Int32[] list)",
    )
    binary = loaded["unityframework"]
    segments = macho_segments(binary)
    table = add_target(binary, 0x00AF89D0, 10, adrp_target(binary, 0x00AF89CC, 10))
    entry = table + (93 - 78) * 2
    halfword = decode_halfword(binary, segments, entry)
    target = 0x00AF89E4 + (halfword << 2)
    if (table, entry, halfword, target) != (0x001A9A452, 0x001A9A470, 0x134D, 0x00AFD718):
        raise ValueError(f"event93 dispatch changed: {table:#x}, {entry:#x}, {halfword:#x}, {target:#x}")

    anchors = {
        0x00AFD724: "MOVZ W1, 0x1",
        0x00AFD728: "BL 0xA549C4",
        0x00AFD758: "ADRP X8, 0x136D000",
        0x00AFD75C: "ADD X8, X8, 0xF30",
        0x00AFD774: "BL 0xCC027C",
        0x00AFD784: "ADD X0, X19, 0x20",
        0x00AFD78C: "BL 0xF5955C",
        0x00AFD7A4: "ADRP X8, 0x136D000",
        0x00AFD7A8: "ADD X8, X8, 0xF40",
        0x00AFD7B8: "BL 0xCC027C",
        0x00AFD7D0: "ADRP X8, 0x136E000",
        0x00AFD7D4: "ADD X8, X8, 0x968",
        0x00AFD7E4: "BL 0xCC027C",
        0x00AFD7F8: "MOVZ X4, 0x0",
        0x00AFD7FC: "BL 0xE00DC8",
        0x00AFD80C: "MOVZ X1, 0x0",
        0x00AFD810: "BL 0x9465BC",
    }
    changed = {
        hex(address): instructions.get(address)
        for address, expected in anchors.items()
        if instructions.get(address) != expected
    }
    if changed:
        raise ValueError(f"event93 personal formatter anchors changed: {changed}")

    resources = json.loads(loaded["resource_export"])
    if resources.get("eventt930") != "使用仙靈延寿丹增加壽元，解除了休眠":
        raise ValueError("same-build eventt930 resource changed")
    writer = json.loads(loaded["lifespan_writer_report"])
    person_year = json.loads(loaded["person_history_year_report"])
    if writer.get("status") != "PASS_HASH_PINNED_STATIC_RECOVERY":
        raise ValueError("the event-93 writer report is not hash-pinned")
    if person_year.get("method", {}).get("constructed_json_row", {}).get("derived_shape") != (
        "[person.id, root.ints['year'], payload[1], payload[2], ...]"
    ):
        raise ValueError("person.addhistory no longer pins the saved native year position")

    output = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT93_PERSONAL_FORMATTER_BRANCH",
        "source_hashes": sources,
        "event_id": 93,
        "dispatch": {
            "method": "infohistory.re(System.Int32[] list)",
            "table_va": hex(table),
            "entry_va": hex(entry),
            "halfword": hex(halfword),
            "branch_base_va": "0x00AF89E4",
            "branch_target_va": hex(target),
        },
        "writer_input": {
            "personal_writer": "root.useitem2(System.String) -> person.addhistory(System.Int32[])",
            "saved_persons_log_row": "[person.id, root.ints['year'], 93]",
            "formatter_input": ["root.ints['year']", 93],
        },
        "formatter": {
            "output_array_length": 1,
            "output_array_slot": 0,
            "ordered_output": ["event0 + list[0].ToString() + event1 + eventt930"],
            "branch_call_sites": {hex(address): instruction for address, instruction in anchors.items()},
            "event_text": {
                "key": "eventt930",
                "text": resources["eventt930"],
                "mapping_confidence": "derived-from-event-93-branch-and-same-build-resource-candidate",
            },
        },
        "limitations": [
            "The branch's static resource lookup slot is pinned; eventt930 is selected from the same-build event-93 resource candidate rather than an independent live localization lookup trace.",
            "Original-app personal-history line wrapping and controlled rendering remain unobserved.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: infohistory event 93 dispatches to {target:#x}; one output entry contains year + eventt930")


if __name__ == "__main__":
    main()
