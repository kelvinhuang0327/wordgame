#!/usr/bin/env python3
"""Pin event-51 acceptance personal-history writers and native formatter branches."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from analyze_native_event51_callbacks import decode_slot
from analyze_native_person_history_formatter import decode_halfword, read_word
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
CALLBACK_REPORT = PROJECT / "research/evidence/native-event51-callback-analysis.json"
YEAR_REPORT = PROJECT / "research/evidence/native-person-history-year-analysis.json"
EVENT59_YEAR_REPORT = PROJECT / "research/evidence/native-person-event59-year-analysis.json"
SLICE = PROJECT / ".research-cache/rea-focus/root-doevent-event51-52.bin"
REA_SNAPSHOT = PROJECT / ".research-cache/rea-focus/root-doevent-event51-52-rea-snapshot.json"
OUTPUT = PROJECT / "research/evidence/native-event51-personal-history-analysis.json"
GAME_SOURCE = PROJECT / "src/game.mjs"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    CALLBACK_REPORT: "edd47e7602d967e72fe8fd89febe3fb8a3e07e941fc7d8c890cee90319f9ade6",
    YEAR_REPORT: "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029",
    EVENT59_YEAR_REPORT: "86f8c15e009c1d3a9ad63c71fc22e472b9501cfe0a55edb62dda06e85cbfb7a8",
    SLICE: "e10d9a16e51855b4c009afa26a8575b8abe6adc2f3939098cb90ca244ee5c8db",
    REA_SNAPSHOT: "553cd5dfbd3edd17597661b7318db1543e7cf3dca906e052eb4b63a16c100753",
}

FIRST_TABLE_VA = 0x01A9A3BA
FIRST_TABLE_BRANCH_BASE = 0x00AF1734
EVENT_BRANCHES = {51: 0x00AF230C, 52: 0x00AF2124}
REA_EVIDENCE_ID = "ev_d8da6e42c03f0c87b1a6d116dd7b23d4328e9e2ac12910eb75bdb7b5ffe975ef"
REA_ENTRY = 0x00BD7A94
REA_END_EXCLUSIVE = 0x00BD8ACC

FORMATTER_RESOURCE_SITES = {
    "event0": (0x00AF2164, 0x00AF2168),
    "event1": (0x00AF21B0, 0x00AF21B4),
    "eventt510": (0x00AF21DC, 0x00AF21E0),
    "name": (0x00AF223C, 0x00AF2240),
    "eventt511": (0x00AF2270, 0x00AF2274),
    "eventt520": (0x00AF22E0, 0x00AF22E4),
    "ieventt510": (0x00AF2424, 0x00AF2428),
    "ieventt511": (0x00AF24BC, 0x00AF24C0),
}

EXPECTED_TEXT = {
    "event0": "第",
    "event1": "年 ",
    "eventt510": "名叫",
    "eventt511": "的年輕人聲稱自己曾受",
    "eventt520": "的恩惠，拜入了他的門下",
    "ieventt510": "歲，拜入",
    "ieventt511": "門下",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def path_label(path: Path) -> str:
    return str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)


def main() -> None:
    observed_hashes = {path_label(path): sha(path.read_bytes()) for path in EXPECTED_HASHES}
    expected_hashes = {path_label(path): expected for path, expected in EXPECTED_HASHES.items()}
    if observed_hashes != expected_hashes:
        raise ValueError(f"source hash mismatch: {observed_hashes}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    root_isil = ROOT_ISIL.read_text(encoding="utf-8")
    infohistory_isil = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    callback_report = json.loads(CALLBACK_REPORT.read_text(encoding="utf-8"))
    year_report = json.loads(YEAR_REPORT.read_text(encoding="utf-8"))
    event59_year_report = json.loads(EVENT59_YEAR_REPORT.read_text(encoding="utf-8"))
    game_source = GAME_SOURCE.read_text(encoding="utf-8")

    if year_report.get("status") != "PERSON_HISTORY_AND_PERSONS_LOG_SERIALIZATION_BINDING_CONFIRMED":
        raise ValueError("person.addhistory year-cache evidence is not passing")
    if year_report.get("method", {}).get("lookup_key") != "year":
        raise ValueError("person.addhistory no longer reads root.ints['year']")
    call_order = event59_year_report.get("verified_call_order", [])
    expected_order = [
        "mainloop0_to_ctoday",
        "mainloop0_to_showlrect0",
        "showlrect0_to_redate",
        "mainloop0_to_root_addday",
        "mainloop0_to_dayevent",
    ]
    observed_order = [item.get("name") for item in call_order]
    if event59_year_report.get("status") != "PASS_HASH_PINNED_EVENT59_NATIVE_YEAR_CACHE_ORDER" \
            or not all(name in observed_order for name in expected_order):
        raise ValueError(f"mainloop year-cache refresh order changed: {observed_order}")
    callback_info = callback_report.get("consumer", {}).get("callbacks", {})
    decline_callback = callback_info.get("no", {})
    if "root.doevent(Int32[])" not in callback_info.get("handler", ""):
        raise ValueError("event51 decline no longer dispatches through root.doevent")
    for anchor in (
        "const yearCapture = [35, 36, 37, 51, 52, 53, 70, 78, 79, 80,",
        "const nativeHistorySequence = [35, 36, 37, 51, 52, 53, 70, 78, 79, 80,",
        "nativeInputPayload: [yearCapture?.nativeYearKnown ? yearCapture.nativeYear : 0, ...payload]",
    ):
        if anchor not in game_source:
            raise ValueError(f"event51/52/53 callback year capture integration changed: {anchor}")

    # Keep REA evidence attached to a byte-exact slice of the shipped image.
    slice_offset = file_offset_for_va(segments, REA_ENTRY, REA_END_EXCLUSIVE - REA_ENTRY)
    expected_slice = binary[slice_offset:slice_offset + REA_END_EXCLUSIVE - REA_ENTRY]
    rea_snapshot = json.loads(REA_SNAPSHOT.read_text(encoding="utf-8"))
    rea_record = next((row for row in rea_snapshot.get("evidence_bundle", {}).get("records", [])
                       if row.get("evidence_id") == REA_EVIDENCE_ID), None)
    if (expected_slice != SLICE.read_bytes()
        or rea_snapshot.get("target", {}).get("sha256") != EXPECTED_HASHES[SLICE]
        or rea_snapshot.get("target", {}).get("entry_point") != hex(REA_ENTRY)
        or rea_snapshot.get("target", {}).get("architecture") != "arm64"
        or rea_record is None
        or rea_record.get("operation") != "analyze_function"
        or rea_record.get("provider", {}).get("id") != "ghidra"):
        raise ValueError("REA evidence is not bound to the expected event-51/52 callback slice")
    body = rea_record.get("normalized_result", {}).get("procedure", {}).get("body", {})
    expected_ranges = [
        {"start": "0xbd7a94", "end": "0xbd7da7"},
        {"start": "0xbd8aa4", "end": "0xbd8acb"},
    ]
    if body.get("ranges") != expected_ranges or body.get("total_bytes") != 828:
        raise ValueError(f"REA callback function body changed: {body}")
    pseudocode = rea_record.get("raw_result", {}).get("value", {}).get("pseudocode", "")
    required_callback_fragments = (
        "*(undefined4 *)(lVar3 + 0x24) = 0x34;",
        "*(undefined4 *)(lVar3 + 0x28) = *(undefined4 *)(unaff_x20 + 0x24);",
        "*(undefined4 *)(lVar3 + 0x2c) = *(undefined4 *)(unaff_x20 + 0x28);",
        "*(undefined4 *)(lVar3 + 0x24) = 0x33;",
        "*(undefined4 *)(lVar3 + 0x28) = *(undefined4 *)(in_stack_00000000 + 0x6c);",
        "*(undefined4 *)(lVar3 + 0x2c) = *(undefined4 *)(unaff_x20 + 0x24);",
        "func_0x00b452a4(in_stack_00000000,lVar3,0);",
    )
    if not all(fragment in pseudocode for fragment in required_callback_fragments):
        raise ValueError("REA pseudocode no longer exposes the event-51/52 payload stores and addhistory calls")

    if callback_report.get("status") != "PASS_HASH_PINNED_EVENT51_TO_52_53_FLOW":
        raise ValueError("event-51 callback report is missing or no longer passing")
    accept = callback_report.get("event52_accept", {})
    if accept.get("call_sites", {}).get("addhistorya") != "0x00BD7C1C -> 0x00B72B70":
        raise ValueError("event-52 sect-history call site changed")
    if year_report.get("status") != "PERSON_HISTORY_AND_PERSONS_LOG_SERIALIZATION_BINDING_CONFIRMED":
        raise ValueError("person.addhistory year evidence is missing or no longer passing")

    # Resolve event IDs through the native infohistory jump table.
    table = add_target(binary, 0x00AF1720, 10, adrp_target(binary, 0x00AF171C, 10))
    if table != FIRST_TABLE_VA:
        raise ValueError(f"personal-history first dispatch table moved: {table:#x}")
    dispatch = {}
    for event_id, expected_target in EVENT_BRANCHES.items():
        entry = table + (event_id - 2) * 2
        halfword = decode_halfword(binary, segments, entry)
        target = FIRST_TABLE_BRANCH_BASE + (halfword << 2)
        if target != expected_target:
            raise ValueError(f"event {event_id} formatter branch changed: {target:#x}")
        if f"0x{target:08X}" not in infohistory_isil:
            raise ValueError(f"event {event_id} formatter is absent from hash-pinned infohistory ISIL")
        dispatch[str(event_id)] = {
            "table_entry_va": hex(entry),
            "halfword": hex(halfword),
            "branch_target_va": hex(target),
        }

    formatter_method = infohistory_isil.split("Method: System.String[] re(System.Int32[] list)", 1)
    if len(formatter_method) != 2:
        raise ValueError("infohistory.re method anchor is missing")
    formatter_method = formatter_method[1].split("\nMethod: ", 1)[0]
    required_formatter_anchors = (
        "0x00AF222C ADD X0, X19, 0x2C",  # event 52 first name: list[3]
        "0x00AF22A4 ADD X0, X19, 0x28",  # event 52 second name: list[2]
        "0x00AF23F8 ADD X0, X19, 0x28",  # event 51 age: list[2]
        "0x00AF2478 ADD X0, X19, 0x2C",  # event 51 benefactor: list[3]
    )
    if not all(anchor in formatter_method for anchor in required_formatter_anchors):
        raise ValueError("event-51/52 personal formatter payload-index order changed")
    if "public int _age; //Field offset: 0x6C" not in person_cs:
        raise ValueError("the event-51 age load no longer maps to person._age at +0x6c")

    decoded_sites = {}
    for key, (adrp_pc, add_pc) in FORMATTER_RESOURCE_SITES.items():
        decoded = decode_slot(binary, metadata, segments, adrp_pc, add_pc)
        if decoded["text"] != key:
            raise ValueError(f"metadata resource key at {adrp_pc:#x} changed: {decoded['text']!r}")
        localized_text = resources.get(key)
        if key in EXPECTED_TEXT and localized_text != EXPECTED_TEXT[key]:
            raise ValueError(f"resource {key} changed: {localized_text!r}")
        decoded_sites[key] = {
            "slot_va": hex(decoded["slot"]),
            "string_literal_handle": hex(decoded["encoded"]),
            "metadata_literal_index": decoded["index"],
            "metadata_key": decoded["text"],
            "localized_text": localized_text,
            "adrp_pc": hex(adrp_pc),
            "add_pc": hex(add_pc),
        }
    if decoded_sites["eventt520"]["localized_text"] != resources.get("eventt520"):
        raise ValueError("eventt520 resource mapping differs from the hash-pinned TextAsset")
    for key in ("eventt510", "eventt511", "eventt520", "ieventt510", "ieventt511"):
        if resources.get(key) != EXPECTED_TEXT[key]:
            raise ValueError(f"personal-history TextAsset resource changed: {key}")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT51_52_PERSONAL_HISTORY_AND_CALLBACK_YEAR_CACHE",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_HASHES[UNITY],
        },
        "source_hashes": observed_hashes,
        "focused_rea": {
            "provider": "Ghidra 12.1.4 via REA",
            "slice_path": str(SLICE.relative_to(PROJECT)),
            "source_va_range": [hex(REA_ENTRY), hex(REA_END_EXCLUSIVE)],
            "source_file_offset": slice_offset,
            "slice_bytes": len(expected_slice),
            "slice_sha256": EXPECTED_HASHES[SLICE],
            "snapshot_path": str(REA_SNAPSHOT.relative_to(PROJECT)),
            "snapshot_sha256": EXPECTED_HASHES[REA_SNAPSHOT],
            "evidence_id": REA_EVIDENCE_ID,
            "function_body_ranges": expected_ranges,
            "function_body_total_bytes": 828,
            "matches_shipped_binary": True,
        },
        "callback_writers": {
            "sect_event52": {"call_site_va": "0x00BD7C1C", "target_va": "0x00B72B70", "payload": [52, "callerId", "newPersonId"]},
            "caller_personal_event52": {
                "owner_person_id": "callerId",
                "addhistory_call_site_va": "0x00BD7CC8",
                "addhistory_target_va": "0x00B452A4",
                "input_payload_before_year_write": [0, 52, "callerId", "newPersonId"],
            },
            "new_person_personal_event51": {
                "owner_person_id": "newPersonId",
                "addhistory_call_site_va": "0x00BD8AA8",
                "addhistory_target_va": "0x00B452A4",
                "input_payload_before_year_write": [0, 51, "newPerson._age", "callerId"],
                "age_source_field": "person._age + 0x6c",
            },
            "year_source": "person.addhistory overwrites input index 0 from root.ints['year']; the replica records the current native year cache for event 51/52/53 callback histories",
            "callback_year_cache_order": {
                "verified_call_order": expected_order,
                "callback_dispatch": callback_info.get("handler"),
                "writer_key": "root.ints['year']",
                "prototype_payload_prefix": "captured nativeYear when known, otherwise native zero sentinel",
                "timing_note": "root.redate runs in showlrect0 before root.addday and root.dayevent in mainloop0; the choice callback writes the value of the cache present at callback time",
            },
        },
        "formatter_dispatch": dispatch,
        "personal_formatters": {
            "51": {
                "input_payload": ["year", 51, "age", "callerId"],
                "output_segments": [
                    "event0 + list[0].ToString() + event1 + list[2].ToString() + ieventt510",
                    "name{list[3]}",
                    "ieventt511",
                ],
                "resource_keys": ["event0", "event1", "ieventt510", "name", "ieventt511"],
                "resource_bindings": {key: decoded_sites[key] for key in ("event0", "event1", "ieventt510", "name", "ieventt511")},
            },
            "52": {
                "input_payload": ["year", 52, "callerId", "newPersonId"],
                "output_segments": [
                    "event0 + list[0].ToString() + event1 + eventt510",
                    "name{list[3]}",
                    "eventt511",
                    "name{list[2]}",
                    "eventt520",
                ],
                "resource_keys": ["event0", "event1", "eventt510", "eventt511", "name", "eventt520"],
                "resource_bindings": {key: decoded_sites[key] for key in ("event0", "event1", "eventt510", "eventt511", "name", "eventt520")},
                "name_order": ["newPersonId", "callerId"],
            },
        },
        "limitations": [
            "The original app was not controlled to observe a live save's root.ints['year'] at the decision callback; source lookup and mainloop order are hash-pinned.",
            "REA is applied to the exact 4,152-byte callback slice; formatter data flow is corroborated by hash-pinned ARM64 instructions and Cpp2IL ISIL, not a whole-framework Ghidra import.",
            "The original app's visual history layout and controlled runtime parity remain unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: event 51/52 personal-history writers, formatters, resources, and focused REA evidence -> {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
