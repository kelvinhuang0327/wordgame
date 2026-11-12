#!/usr/bin/env python3
"""Verify event-71 personal-history writers and formatter from the shipped build."""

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
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)
from decode_native_calendar import metadata_literal  # noqa: E402
from analyze_native_person_history_formatter import (  # noqa: E402
    FIRST_TABLE_BRANCH_BASE,
    SECOND_TABLE_BRANCH_BASE,
    decode_halfword,
    decode_string_literal_handle,
    decode_movz_w,
)


OUTPUT = PROJECT / "research/evidence/native-event71-personal-history-analysis.json"
REA_BUNDLE = PROJECT / ".research-cache/rea-focus/infohistory-event71-87-evidence.json"
REA_CALLBACK_EVIDENCE = PROJECT / ".research-cache/rea-focus/event71-doevent-evidence.json"
REA_EVENT87_BUNDLE = PROJECT / ".research-cache/rea-focus/infohistory-event87-corrected-evidence.json"
REA_TOKEN_REPORT = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
GAME_SOURCE = PROJECT / "src/game.mjs"
ARCHIVE_SOURCE = PROJECT / "src/native-archive-view.mjs"
DISPLAY_SOURCE = PROJECT / "src/native-history-display.mjs"

REA_EVENT71_EVIDENCE_ID = "ev_d4fec73af965df06e0938ee34ea596844829732354a38f0abc5ddfdcdf369e00"
REA_EVENT87_EVIDENCE_ID = "ev_0595d9a576ea1c0cf0c9056a42e407bcb0432ff6c93f140710f733fc1a27c2b4"
REA_ROOT_DOEVENT_EVIDENCE_ID = "ev_856daab38e44ae4ae46ef4bc32008d091f292d9df071d9bd8efec75ec508299f"
HISTORY_TOKEN_REPORT_SHA256 = "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2"
TEXT_ASSET_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
FIRST_TABLE_VA = 0x01A9A3BA
SECOND_TABLE_VA = 0x01A9A452


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def find_evidence(bundle: dict, evidence_id: str) -> dict:
    matches = [record for record in bundle.get("records", [])
               if record.get("evidence_id") == evidence_id]
    require(len(matches) == 1, f"REA evidence record is missing or duplicated: {evidence_id}")
    return matches[0]


def assembly_map(record: dict) -> dict[int, str]:
    result = record.get("normalized_result", {})
    return {
        int(line.split(":", 1)[0], 16): line
        for line in result.get("assembly", [])
        if ":" in line
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    game_source = GAME_SOURCE.read_text(encoding="utf-8")
    archive_source = ARCHIVE_SOURCE.read_text(encoding="utf-8")
    display_source = DISPLAY_SOURCE.read_text(encoding="utf-8")
    hashes = {
        "unity_framework": sha256(UNITY),
        "global_metadata": sha256(METADATA),
        "text_asset": sha256(TEXT_ASSET),
        "rea_evidence_bundle": sha256(REA_BUNDLE),
        "rea_callback_evidence": sha256(REA_CALLBACK_EVIDENCE),
        "rea_event87_evidence_bundle": sha256(REA_EVENT87_BUNDLE),
        "prototype_game_source": sha256(GAME_SOURCE),
        "prototype_archive_source": sha256(ARCHIVE_SOURCE),
        "prototype_display_source": sha256(DISPLAY_SOURCE),
    }
    require(hashes["unity_framework"] == EXPECTED_UNITY_SHA256, "UnityFramework SHA-256 changed")
    require(hashes["global_metadata"] == EXPECTED_METADATA_SHA256, "global-metadata.dat SHA-256 changed")
    require(hashes["text_asset"] == TEXT_ASSET_SHA256, "personal-history TextAsset SHA-256 changed")

    event71_entry_va = 0x00AF6F58
    event71_table_entry_va = FIRST_TABLE_VA + (71 - 2) * 2
    event71_halfword = decode_halfword(binary, segments, event71_table_entry_va)
    event71_target_va = FIRST_TABLE_BRANCH_BASE + (event71_halfword << 2)
    require(event71_target_va == event71_entry_va, "event-71 formatter dispatch target changed")
    event87_table_entry_va = SECOND_TABLE_VA + (87 - 78) * 2
    event87_halfword = decode_halfword(binary, segments, event87_table_entry_va)
    event87_target_va = SECOND_TABLE_BRANCH_BASE + (event87_halfword << 2)
    require(event87_target_va == 0x00AFE200, "event-87 formatter dispatch target changed")

    rea_bundle = json.loads(REA_BUNDLE.read_text(encoding="utf-8"))
    rea_event87_bundle = json.loads(REA_EVENT87_BUNDLE.read_text(encoding="utf-8"))
    text_asset = json.loads(TEXT_ASSET.read_text(encoding="utf-8"))
    event71_rea = find_evidence(rea_bundle, REA_EVENT71_EVIDENCE_ID)
    event87_rea = find_evidence(rea_event87_bundle, REA_EVENT87_EVIDENCE_ID)
    require(event71_rea.get("subject", {}).get("digest", {}).get("sha256")
            == "bebc184a653f151ed832913273bf08ac40d9acf4fcd7a78aae61dc4f14733cb1",
            "event-71 REA slice digest changed")
    require(event87_rea.get("subject", {}).get("digest", {}).get("sha256")
            == "d424b9412cfa332f12aa9773e1c083458cca7e8820bba64820ce1e66d3587d82",
            "event-87 REA slice digest changed")
    event87_resource_candidate = text_asset.get("ieventt870")
    require(event87_resource_candidate == "在宗門內出生",
            "event-87 ieventt870 candidate text changed")
    literal_table_offset, literal_table_size = struct.unpack_from("<II", metadata, 8)
    event87_literal_indices = [
        index for index in range(literal_table_size // 8)
        if metadata_literal(metadata, index)[0] == "ieventt870"
    ]
    require(event87_literal_indices, "event-87 resource key is missing from the metadata literal table")
    event87_literal_handles = [(5 << 29) | (index << 1) | 1 for index in event87_literal_indices]
    event87_literal_handle_hits = {
        hex(handle): binary.count(struct.pack("<I", handle))
        for handle in event87_literal_handles
    }
    event87_assembly_record = next(
        record for record in rea_event87_bundle.get("records", [])
        if record.get("operation") == "inspect_analysis_view"
        and record.get("parameters", {}).get("parent_evidence_id") == REA_EVENT87_EVIDENCE_ID
        and record.get("parameters", {}).get("view", {}).get("facet") == "assembly"
    )
    event87_assembly = {
        int(line.split(":", 1)[0], 16): line
        for line in event87_assembly_record.get("normalized_result", {}).get("item", [])
        if isinstance(line, str) and ":" in line
    }
    expected_event87_instructions = {
        0x00AFE200: "adrp x8, 0x1e34000",
        0x00AFE20C: "mov w1, #0x1",
        0x00AFE210: "bl 0x00a549c4",
        0x00AFE25C: "bl 0x00cc027c",
        0x00AFE274: "bl 0x00f5955c",
        0x00AFE2A0: "bl 0x00cc027c",
        0x00AFE2CC: "bl 0x00cc027c",
        0x00AFE2E4: "bl 0x00e00dc8",
        0x00AFE2F8: "bl 0x009465bc",
        0x00AFE2FC: "b 0x00af9b94",
    }
    for address, fragment in expected_event87_instructions.items():
        require(fragment in event87_assembly.get(address, "").lower(),
                f"event-87 formatter instruction changed at {address:#x}")
    require(event87_rea.get("normalized_result", {}).get("procedure", {}).get("body", {}).get("total_bytes") == 256,
            "event-87 Ghidra function body coverage changed")
    event87_string_sites = {
        "event0": {"slot_va": 0x01E6AF30, "key_load_pc": 0x00AFE240, "call_pc": 0x00AFE25C},
        "event1": {"slot_va": 0x01E6AF40, "key_load_pc": 0x00AFE28C, "call_pc": 0x00AFE2A0},
        "ieventt870": {"slot_va": 0x01E6CE38, "key_load_pc": 0x00AFE2B8, "call_pc": 0x00AFE2CC},
    }
    event87_resource_bindings = {}
    for key, site in event87_string_sites.items():
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, site["slot_va"], 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        require(literal == key, f"event-87 StringLiteral at {site['slot_va']:#x} changed")
        require(text_asset.get(key) is not None, f"event-87 resource text missing for {key}")
        event87_resource_bindings[key] = {
            "global_string_literal_slot_va": hex(site["slot_va"]),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "localized_text": text_asset[key],
            "key_load_instruction_va": hex(site["key_load_pc"]),
            "shared_helper_call_site_va": hex(site["call_pc"]),
        }
    require(event87_literal_indices == [event87_resource_bindings["ieventt870"]["metadata_string_literal_index"]],
            "event-87 TextAsset key and native literal index no longer match")
    require(event87_literal_handle_hits.get(event87_resource_bindings["ieventt870"]["string_literal_handle"]) == 1,
            "event-87 StringLiteral handle must occur exactly once in UnityFramework")

    event71_assembly = assembly_map(event71_rea)
    expected_event71_instructions = {
        0x00AF6F58: "adrp x8, 0x1e34000",
        0x00AF6F64: "mov w1, #0x2",
        0x00AF6F68: "bl 0x00a549c4",
        0x00AF6FCC: "bl 0x00f5955c",
        0x00AF703C: "bl 0x00e00dc8",
        0x00AF7050: "bl 0x009465bc",
        0x00AF7080: "bl 0x00df466c",
        0x00AF7090: "bl 0x009465bc",
    }
    for address, fragment in expected_event71_instructions.items():
        require(fragment in event71_assembly.get(address, "").lower(),
                f"event-71 formatter instruction changed at {address:#x}")
    require(event71_rea.get("normalized_result", {}).get("procedure", {}).get("body", {}).get("total_bytes") == 320,
            "event-71 Ghidra function body coverage changed")

    resource_sites = {
        "event0": {"slot_va": 0x01E6AF30, "adrp_pc": 0x00AF6F98, "add_pc": 0x00AF6F9C,
                    "load_pc": 0x00AF6FA0, "call_pc": 0x00AF6FB4},
        "event1": {"slot_va": 0x01E6AF40, "adrp_pc": 0x00AF6FE4, "add_pc": 0x00AF6FE8,
                    "load_pc": 0x00AF6FEC, "call_pc": 0x00AF6FF8},
        "eventt710": {"slot_va": 0x01E6B818, "adrp_pc": 0x00AF7010, "add_pc": 0x00AF7014,
                       "load_pc": 0x00AF7018, "call_pc": 0x00AF7024},
        "info": {"slot_va": 0x01E6CF80, "adrp_pc": 0x00AF7070, "add_pc": 0x00AF7074,
                 "load_pc": 0x00AF7078, "call_pc": 0x00AF7080},
    }
    bindings = {}
    for key, site in resource_sites.items():
        slot = site["slot_va"]
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        require(literal == key, f"event-71 StringLiteral changed at {slot:#x}: {literal!r}")
        if key != "info":
            require(key in text_asset, f"event-71 localized resource is missing: {key}")
        require(branch_target(binary, segments, site["call_pc"]) ==
                (0x00DF466C if key == "info" else 0x00CC027C),
                f"event-71 resource/token call changed for {key}")
        for address in (site["adrp_pc"], site["add_pc"], site["load_pc"]):
            require(f"0x{address:08X}" in INFOHISTORY_ISIL.read_text(encoding="utf-8"),
                    f"event-71 Cpp2IL instruction is missing at {address:#x}")
        bindings[key] = {
            "global_string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "localized_text": text_asset.get(key),
            "role": "dynamic-person-name-token-prefix" if key == "info" else "localized-static-resource",
            "call_site_va": hex(site["call_pc"]),
        }

    token_report = json.loads(REA_TOKEN_REPORT.read_text(encoding="utf-8"))
    require(sha256(REA_TOKEN_REPORT) == HISTORY_TOKEN_REPORT_SHA256,
            "native info-token resolution report SHA-256 changed")
    info_token = token_report.get("token_resolvers", {}).get("info", {})
    require(info_token.get("token_format") == "info{personId}"
            and "Reads person.namel at +0x18 and person.namef at +0x20" in " ".join(info_token.get("behavior", [])),
            "native info{personId} resolution evidence changed")
    bindings["info"]["token_format"] = info_token["token_format"]
    bindings["info"]["resolver_behavior"] = info_token["behavior"]

    callback_bundle = json.loads(REA_CALLBACK_EVIDENCE.read_text(encoding="utf-8"))
    callback_record = find_evidence(callback_bundle, REA_ROOT_DOEVENT_EVIDENCE_ID)
    require(callback_record.get("subject", {}).get("name") == "event71-root-doevent.bin",
            "root.doevent REA evidence subject changed")
    callback_assembly = assembly_map(callback_record)
    writer_anchors = {
        0x00BD6948: "ldr w8, [x20, #0x24]",
        0x00BD6928: "bl 0x00b72b70",
        0x00BD698C: "mov w9, #0x47",
        0x00BD69A8: "ldr w10, [x20, #0x24]",
        0x00BD69C0: "ldr w8, [x20, #0x28]",
        0x00BD69D4: "bl 0x00b452a4",
        0x00BD69F4: "ldr w8, [x20, #0x28]",
        0x00BD6A30: "mov w9, #0x57",
        0x00BD6A40: "mov w9, #0x2",
        0x00BD8A94: "ldr w8, [x20, #0x28]",
        0x00BD8AA8: "bl 0x00b452a4",
    }
    for address, fragment in writer_anchors.items():
        require(fragment in callback_assembly.get(address, "").lower(),
                f"event-71 callback history writer changed at {address:#x}")

    for fragment in (
        "function appendNativeBirthPersonalHistories(game, source, child)",
        "const sourcePayload = [71, source.id, child.id]",
        "const childPayload = [87, 2, source.id]",
        "const personalHistories = appendNativeBirthPersonalHistories(game, source, child);",
    ):
        require(fragment in game_source, f"local birth-history writer mapping changed: {fragment}")
    require("if (![71, 87, 88, 117, 118, 119, 121, 122, 123, 125, 138, 103, 104, 107, 108, 109].includes(event?.eventId)) continue;" in archive_source
            and "event.payload[1] === 2" in archive_source,
            "local event-71/event-87 archive projection changed")
    require("87: Object.freeze([" in archive_source
            and "key: 'ieventt870'" in archive_source,
            "local event-87 formatter resource binding changed")
    require("if (record.eventId === 87)" in display_source
            and "personalHistoryResourceText(87, 'ieventt870')" in display_source
            and "const text = `${date.text}${birthText}`;" in display_source,
            "local event-87 one-segment display implementation changed")
    require("event87Formatter: 'confirmed-single-segment'" in game_source,
            "local event-87 formatter status changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT71_AND_EVENT87_PERSONAL_WRITERS_AND_FORMATTERS; EVENT87_SINGLE_SEGMENT_RESOURCE_CONFIRMED",
        "target": {
            "application": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "authority": "shipped UnityFramework ARM64 plus REA/Ghidra focused slices, Cpp2IL, metadata and localized TextAsset",
            "unityframework_sha256": hashes["unity_framework"],
        },
        "source_hashes": hashes,
        "callback_writer": {
            "method": "root.doevent event-71 acceptance branch",
            "rea_evidence_id": REA_ROOT_DOEVENT_EVIDENCE_ID,
            "input_fields": ["event ID 71", "source person ID", "child person ID"],
            "personal_event_71": {
                "owner_person_id": "callback source person ID (param[1])",
                "addhistory_call_site_va": "0x00BD69D4",
                "payload_after_year_prefix": [71, "source person ID", "child person ID"],
                "formatter_input": ["root.ints['year']", 71, "source person ID", "child person ID"],
            },
            "personal_event_87": {
                "owner_person_id": "callback child person ID (param[2])",
                "addhistory_call_site_va": "0x00BD8AA8",
                "payload_after_year_prefix": [87, 2, "source person ID"],
                "formatter_status": "confirmed; event 87 returns one date-prefixed segment using ieventt870",
            },
            "sect_event_71_call_site_va": "0x00BD6928",
            "basis": "REA/Ghidra function evidence plus exact event-71 callback ARM64 field stores and person.addhistory call sites",
        },
        "event_71_formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "dispatch_table_entry_va": hex(event71_table_entry_va),
            "dispatch_halfword": hex(event71_halfword),
            "branch_target_va": hex(event71_target_va),
            "rea_evidence_id": REA_EVENT71_EVIDENCE_ID,
            "rea_slice": {
                "path": ".research-cache/rea-focus/infohistory-event71-formatter.bin",
                "sha256": event71_rea.get("subject", {}).get("digest", {}).get("sha256"),
                "entry_address": "0x00AF6F58",
                "function_body_bytes": 320,
            },
            "input_payload": ["native year", 71, "source person ID", "child person ID"],
            "output_segment_count": 2,
            "output_segments": [
                "event0 + list[0].ToString() + event1 + eventt710",
                "info{list[3]}",
            ],
            "resource_bindings": bindings,
            "raw_instruction_anchors": {hex(pc): hex(struct.unpack_from("<I", binary, file_offset_for_va(segments, pc, 4))[0])
                                         for pc in sorted({event71_entry_va, 0x00AF6F64, 0x00AF6F68,
                                                           0x00AF6FCC, 0x00AF703C, 0x00AF7050,
                                                           0x00AF7080, 0x00AF7090})},
            "basis": "REA/Ghidra focused function evidence, hash-pinned jump-table branch, StringLiteral handles, resource TextAsset, and the independent info-token resolver analysis",
        },
        "event_87_formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "dispatch_table_entry_va": hex(event87_table_entry_va),
            "dispatch_halfword": hex(event87_halfword),
            "branch_target_va": hex(event87_target_va),
            "rea_evidence_id": REA_EVENT87_EVIDENCE_ID,
            "rea_evidence_bundle": ".research-cache/rea-focus/infohistory-event87-corrected-evidence.json",
            "rea_evidence_bundle_sha256": hashes["rea_event87_evidence_bundle"],
            "rea_slice": {
                "path": ".research-cache/rea-focus/event87-formatter-entry-afe200.bin",
                "sha256": event87_rea.get("subject", {}).get("digest", {}).get("sha256"),
                "entry_address": hex(event87_target_va),
                "function_body_bytes": 256,
            },
            "input_payload": ["native year", 87, 2, "source person ID"],
            "input_fields_used": ["list[0] native year"],
            "output_segment_count": 1,
            "output_segments": ["event0 + list[0].ToString() + event1 + ieventt870"],
            "resource_bindings": event87_resource_bindings,
            "raw_instruction_anchors": {
                hex(pc): hex(struct.unpack_from("<I", binary, file_offset_for_va(segments, pc, 4))[0])
                for pc in sorted(expected_event87_instructions)
            },
            "basis": "second jump-table entry for event 87, complete REA/Ghidra branch slice, native StringLiteral handles and matching localized TextAsset values",
        },
        "prototype_implementation": {
            "source": "src/game.mjs resolveNativeBirthChoice accept callback",
            "source_event_71": {
                "owner": "source person",
                "payload": [71, "sourcePersonId", "childPersonId"],
                "formatter_input": ["captured root year or zero when unavailable", 71, "sourcePersonId", "childPersonId"],
            },
            "child_event_87": {
                "owner": "child person",
                "payload": [87, 2, "sourcePersonId"],
                "formatter_input": ["captured root year or zero when unavailable", 87, 2, "sourcePersonId"],
                "formatter_status": "confirmed single segment: event0 + native year + event1 + ieventt870",
            },
            "sequence": "distinct monotonic nativeHistorySequence values follow source event 71 then child event 87",
            "archive_projection": "src/native-archive-view.mjs appends these rows only when year, writer fields, row encoding and unique history sequence are confirmed",
        },
        "event_87_formatter_branch": {
            "dispatch_target_va": hex(event87_target_va),
            "rea_evidence_id": REA_EVENT87_EVIDENCE_ID,
            "corrected_evidence_replaces_prior_neighboring_branch": "The previous 0xAF6F50 target was not event 87; the second dispatch table selects 0xAFE200.",
            "output": "event0 + list[0].ToString() + event1 + ieventt870",
            "localized_text": event87_resource_candidate,
            "status": "confirmed one-segment formatter",
        },
        "limitations": [
            "The native infohistory String[] output is reconstructed statically; original-app visual wrapping and controlled runtime comparison remain unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: event71_segments=2 event87_segments=1 event87_target={event87_target_va:#x} report={OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
