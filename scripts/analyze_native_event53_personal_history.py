#!/usr/bin/env python3
"""Pin the event-53 personal-history writer, formatter, and localized resources."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from analyze_native_event51_callbacks import decode_slot  # noqa: E402
from analyze_native_person_history_formatter import decode_halfword  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
CALLBACK_REPORT = PROJECT / "research/evidence/native-event51-callback-analysis.json"
EVENT51_PERSONAL_REPORT = PROJECT / "research/evidence/native-event51-personal-history-analysis.json"
TOKEN_REPORT = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
REA_SLICE = PROJECT / ".research-cache/rea-focus/event53-formatter-entry-af36a8.bin"
REA_BUNDLE = PROJECT / ".research-cache/rea-focus/infohistory-event53-corrected-evidence.json"
OUTPUT = PROJECT / "research/evidence/native-event53-personal-history-analysis.json"
GAME_SOURCE = PROJECT / "src/game.mjs"
ARCHIVE_SOURCE = PROJECT / "src/native-archive-view.mjs"
DISPLAY_SOURCE = PROJECT / "src/native-history-display.mjs"
RESOURCE_CANDIDATE_SOURCE = PROJECT / "src/native-history-resource-candidates.mjs"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    RESOURCES: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    CALLBACK_REPORT: "5f16b73bf1dd10f863534e91206f0b3402920ff615c929b12e78d7606593448f",
    EVENT51_PERSONAL_REPORT: "832fb5aa8da5ccf0fc2cbe65271e710fd009ad56ce304c8e2644f3667df42ff1",
    TOKEN_REPORT: "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2",
    REA_SLICE: "9968dafd6bdc18e1607af3bd697bb9e4b3d9b8409d51aa10d307401adbec2d27",
    REA_BUNDLE: "4897921958ad9aa55fde77724be5eb0351be9c79a3ba6f71d82def806d8b02a9",
}

REA_EVIDENCE_ID = "ev_1e5db3873bda7ecd029468bbbb53659fb4e5f949efc176ea708ce930e38f5868"
EVENT53_ENTRY = 0x00AF36A8
EVENT53_BODY_BYTES = 496
EVENT53_TABLE_VA = 0x01A9A3BA
FIRST_TABLE_BRANCH_BASE = 0x00AF1734

RESOURCE_SITES = {
    "event0": (0x00AF36E8, 0x00AF36EC),
    "event1": (0x00AF3734, 0x00AF3738),
    "eventt510": (0x00AF3760, 0x00AF3764),
    "info": (0x00AF37C0, 0x00AF37C4),
    "eventt511": (0x00AF37F4, 0x00AF37F8),
    "name": (0x00AF3838, 0x00AF383C),
    "eventt530": (0x00AF386C, 0x00AF3870),
}
RESOURCE_CALL_SITES = {
    "event0": 0x00AF3704,
    "event1": 0x00AF3748,
    "eventt510": 0x00AF3774,
    "info": 0x00AF37D0,
    "eventt511": 0x00AF3808,
    "name": 0x00AF3848,
    "eventt530": 0x00AF3880,
}
EXPECTED_TEXT = {
    "event0": "第",
    "event1": "年 ",
    "eventt510": "名叫",
    "eventt511": "的年輕人聲稱自己曾受",
    "eventt530": "的恩惠，希望拜入他的門下，掌門趕走了他",
}
REA_ASSEMBLY_ANCHORS = {
    "0xaf36b4": "mov w1, #0x5",
    "0xaf3714": "add x0, x19, #0x20",
    "0xaf3760": "adrp x8, 0x1e6b000",
    "0xaf37b0": "add x0, x19, #0x2c",
    "0xaf37c0": "adrp x8, 0x1e6c000",
    "0xaf37f4": "adrp x8, 0x1e6b000",
    "0xaf3828": "add x0, x19, #0x28",
    "0xaf3838": "adrp x8, 0x1e6e000",
    "0xaf386c": "adrp x8, 0x1e6b000",
    "0xaf3890": "bl 0x009465bc",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def path_label(path: Path) -> str:
    return str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    observed_hashes = {path_label(path): sha(path) for path in EXPECTED_HASHES}
    expected_hashes = {path_label(path): expected for path, expected in EXPECTED_HASHES.items()}
    require(observed_hashes == expected_hashes, f"source hashes changed: {observed_hashes}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    root_isil = ROOT_ISIL.read_text(encoding="utf-8")
    infohistory_isil = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    callback = json.loads(CALLBACK_REPORT.read_text(encoding="utf-8"))
    event51_personal = json.loads(EVENT51_PERSONAL_REPORT.read_text(encoding="utf-8"))
    token_report = json.loads(TOKEN_REPORT.read_text(encoding="utf-8"))
    game_source = GAME_SOURCE.read_text(encoding="utf-8")
    archive_source = ARCHIVE_SOURCE.read_text(encoding="utf-8")
    display_source = DISPLAY_SOURCE.read_text(encoding="utf-8")
    candidate_source = RESOURCE_CANDIDATE_SOURCE.read_text(encoding="utf-8")

    require(callback.get("status") == "PASS_HASH_PINNED_EVENT51_TO_52_53_FLOW",
            "event-51/53 callback evidence is not passing")
    callback_year_cache = event51_personal.get("callback_writers", {}).get("callback_year_cache_order", {})
    require(event51_personal.get("status") == "PASS_HASH_PINNED_EVENT51_52_PERSONAL_HISTORY_AND_CALLBACK_YEAR_CACHE"
            and callback_year_cache.get("writer_key") == "root.ints['year']"
            and callback_year_cache.get("prototype_payload_prefix")
            == "captured nativeYear when known, otherwise native zero sentinel",
            "event51/52 callback year-cache integration is missing")
    callback53 = callback.get("consumer", {}).get("callbacks", {}).get("no", {})
    require(callback53.get("payload") == [53, "callerPersonId", "createdPersonId"],
            f"event-53 callback payload changed: {callback53}")
    decline_sites = callback.get("event53_decline", {}).get("call_sites", {})
    require(decline_sites.get("addhistorya_guest_paths") == "0x00BD89EC -> root.addhistorya"
            and decline_sites.get("addhistorya_live_false_path") == "0x00BD9E38 -> root.addhistorya",
            "event-53 sect-history callback sites changed")

    method_start = "Method: System.Void doevent(System.Int32[] temp)"
    method_parts = root_isil.split(method_start, 1)
    require(len(method_parts) == 2, "root.doevent(Int32[]) method anchor is missing")
    doevent = method_parts[1].split("\nMethod: ", 1)[0]
    writer_anchors = (
        "0x00BD8A1C LDR W8, [X20 + 0x24]",
        "0x00BD8A30 BL 0xCC027C",
        "0x00BD8A34 LDR X21, [X31]",
        "0x00BD8A60 MOVZ W9, 0x35",
        "0x00BD8A7C LDR W10, [X20 + 0x24]",
        "0x00BD8A94 LDR W8, [X20 + 0x28]",
        "0x00BD8AA8 BL 0xB452A4",
    )
    require(all(anchor in doevent for anchor in writer_anchors),
            "event-53 caller-owned personal-history writer or payload order changed")
    formatter_method = infohistory_isil.split("Method: System.String[] re(System.Int32[] list)", 1)
    require(len(formatter_method) == 2, "infohistory.re(Int32[]) method anchor is missing")
    formatter_method = formatter_method[1].split("\nMethod: ", 1)[0]
    formatter_anchors = (
        "0x00AF36B4 MOVZ W1, 0x5",
        "0x00AF3714 ADD X0, X19, 0x20",  # list[0], native year
        "0x00AF37B0 ADD X0, X19, 0x2C",  # list[3], created person
        "0x00AF3828 ADD X0, X19, 0x28",  # list[2], caller
        "0x00AF3890 BL 0x9465BC",       # output segment 4
    )
    require(all(anchor in formatter_method for anchor in formatter_anchors),
            "event-53 formatter array size, input indexes, or output slots changed")

    table = add_target(binary, 0x00AF1720, 10, adrp_target(binary, 0x00AF171C, 10))
    require(table == EVENT53_TABLE_VA, f"first personal-history dispatch table moved: {table:#x}")
    dispatch_entry = table + (53 - 2) * 2
    dispatch_halfword = decode_halfword(binary, segments, dispatch_entry)
    branch_target = FIRST_TABLE_BRANCH_BASE + (dispatch_halfword << 2)
    require(branch_target == EVENT53_ENTRY, f"event-53 formatter target changed: {branch_target:#x}")

    slice_offset = file_offset_for_va(segments, EVENT53_ENTRY, EVENT53_BODY_BYTES)
    expected_slice = binary[slice_offset:slice_offset + EVENT53_BODY_BYTES]
    rea_bundle = json.loads(REA_BUNDLE.read_text(encoding="utf-8"))
    rea_record = next((record for record in rea_bundle.get("records", [])
                       if record.get("evidence_id") == REA_EVIDENCE_ID), None)
    require(expected_slice == REA_SLICE.read_bytes()[:EVENT53_BODY_BYTES],
            "event-53 REA function-body prefix differs from shipped UnityFramework bytes")
    require(rea_record is not None and rea_record.get("operation") == "analyze_function"
            and rea_record.get("provider", {}).get("id") == "ghidra"
            and rea_record.get("subject", {}).get("digest", {}).get("sha256") == EXPECTED_HASHES[REA_SLICE],
            "event-53 REA function evidence is absent or bound to another slice")
    procedure = rea_record.get("normalized_result", {}).get("procedure", {})
    require(procedure.get("address") == "0xaf36a8"
            and procedure.get("body", {}).get("total_bytes") == EVENT53_BODY_BYTES
            and procedure.get("body", {}).get("ranges") == [{"start": "0xaf36a8", "end": "0xaf3897"}],
            f"REA event-53 formatter body is incomplete or changed: {procedure.get('body')}")
    assembly = rea_record.get("normalized_result", {}).get("assembly", [])
    assembly_by_pc = {line.split(":", 1)[0]: line.split(":", 1)[1].strip() for line in assembly if ":" in line}
    require(all(assembly_by_pc.get(pc) == instruction for pc, instruction in REA_ASSEMBLY_ANCHORS.items()),
            "REA event-53 formatter instruction anchors changed")

    bindings = {}
    for key, (adrp_pc, add_pc) in RESOURCE_SITES.items():
        decoded = decode_slot(binary, metadata, segments, adrp_pc, add_pc)
        require(decoded["text"] == key, f"event-53 key load at {adrp_pc:#x} changed: {decoded['text']!r}")
        localized = resources.get(key)
        if key in EXPECTED_TEXT:
            require(localized == EXPECTED_TEXT[key], f"event-53 localized resource {key} changed: {localized!r}")
        bindings[key] = {
            "global_string_literal_slot_va": hex(decoded["slot"]),
            "string_literal_handle": hex(decoded["encoded"]),
            "metadata_string_literal_index": decoded["index"],
            "localized_text": localized,
            "key_load_instruction_va": hex(adrp_pc),
            "shared_helper_call_site_va": hex(RESOURCE_CALL_SITES[key]),
        }

    require(token_report.get("status") == "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION",
            "native info/name token resolver evidence is not passing")
    token_resolvers = token_report.get("token_resolvers", {})
    info_behavior = token_resolvers.get("info", {}).get("behavior", [])
    name_behavior = token_resolvers.get("name", {}).get("behavior", [])
    require(all(any(fragment in item for item in info_behavior)
                for fragment in ("Reads person.namel", "String.Empty fallback"))
            and all(any(fragment in item for item in name_behavior)
                    for fragment in ("Reads person.namel", "root.censor")),
            "event-53 dynamic info/name token behavior changed")

    require("appendNativeRelationshipPersonalHistory(game, caller, callbackEventId, person.id, [caller.id]);"
            in game_source,
            "the event-53 personal-history writer is not integrated into the decline callback")
    require("53: 2," in archive_source and "if (eventCode === 53)" in archive_source
            and "callerPersonId !== personId" in archive_source
            and "createdPersonId" in archive_source,
            "the event-53 persons_log tail is not bound to its caller-owned archive row")
    require("53: Object.freeze([" in archive_source and "key: 'eventt530'" in archive_source
            and "key: 'info'" in archive_source and "key: 'name'" in archive_source,
            "event-53 archive resource bindings are incomplete")
    require("if (record.eventId === 53)" in display_source
            and "personalHistoryResourceText(53, 'eventt530')" in display_source
            and "nativeInfoPersonName(createdPerson)" in display_source
            and "nativePersonName(caller)" in display_source,
            "the event-53 native formatter is not integrated into archive display")
    require('"53": freezeRows([' in candidate_source and '"key": "eventt530"' in candidate_source,
            "generated event-53 localized resource candidates are missing")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT53_CALLER_PERSONAL_WRITER_AND_FIVE_SEGMENT_FORMATTER_AND_CURRENT_YEAR_CACHE_INTEGRATION",
        "target": {
            "application": "/Applications/建立門派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_HASHES[UNITY],
        },
        "source_hashes": observed_hashes,
        "callback_writer": {
            "callback_event_id": 53,
            "callback_payload": [53, "callerPersonId", "createdPersonId"],
            "sect_history_call_sites": ["0x00BD89EC -> root.addhistorya", "0x00BD9E38 -> root.addhistorya"],
            "personal_writer_call_site_va": "0x00BD8AA8",
            "personal_writer_target_va": "0x00B452A4",
            "owner": "callerPersonId (person resolved from callback payload index 1)",
            "input_payload_before_year_write": [0, 53, "callerPersonId", "createdPersonId"],
            "payload_after_year_write": ["root.ints[year]", 53, "callerPersonId", "createdPersonId"],
            "evidence_instruction_anchors": list(writer_anchors),
        },
        "formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "dispatch_table": "first jump table",
            "dispatch_table_va": hex(table),
            "dispatch_entry_va": hex(dispatch_entry),
            "dispatch_halfword": hex(dispatch_halfword),
            "branch_target_va": hex(branch_target),
            "rea_evidence_id": REA_EVIDENCE_ID,
            "rea_evidence_bundle": str(REA_BUNDLE.relative_to(PROJECT)),
            "rea_evidence_bundle_sha256": EXPECTED_HASHES[REA_BUNDLE],
            "rea_slice": {
                "path": str(REA_SLICE.relative_to(PROJECT)),
                "sha256": EXPECTED_HASHES[REA_SLICE],
                "entry_address": hex(EVENT53_ENTRY),
                "function_body_bytes": EVENT53_BODY_BYTES,
            },
            "input_payload": ["native year", 53, "callerPersonId", "createdPersonId"],
            "input_fields_used": ["list[0] year", "list[2] caller ID", "list[3] created-person ID"],
            "output_segment_count": 5,
            "output_segments": [
                "event0 + list[0].ToString() + event1 + eventt510",
                "info{list[3]}",
                "eventt511",
                "name{list[2]}",
                "eventt530",
            ],
            "assembled_output": "第{year}年 名叫{createdPersonName}的年輕人聲稱自己曾受{callerName}的恩惠，希望拜入他的門下，掌門趕走了他",
            "resource_bindings": bindings,
            "dynamic_token_semantics": {
                "info": "created-person ID; native namel + namef without censor/star, missing ID resolves to String.Empty",
                "name": "caller ID; native namel + namef with censor and native star suffix when present",
            },
        },
        "callback_year_cache": {
            "writer_source": "person.addhistory reads root.ints['year'] at callback time and overwrites input index 0",
            "prototype_source": "captureNativeHistoryYear(game), which prefers nativeSaveMaps.ints.year over the display calendar",
            "verified_order_evidence": event51_personal["callback_writers"]["callback_year_cache_order"],
            "prototype_input_payload": "[captured nativeYear, 53, callerPersonId, createdPersonId] when known; zero sentinel otherwise",
        },
        "prototype_implementation": {
            "writer": "src/game.mjs resolveNativeEvent51Proposal decline path",
            "archive_adapter": "src/native-archive-view.mjs maps persons_log tail [callerPersonId, createdPersonId] and requires row owner == caller",
            "display": "src/native-history-display.mjs",
            "resource_generator": "scripts/analyze_native_history_text_resources.py",
            "integration_verified": True,
            "native_year_cache_refresh_at_callback": "event51/52/53 personal records now capture the current native year cache instead of deriving the callback year from the display calendar",
        },
        "limitations": [
            "The original app was not controlled to observe the live root.ints['year'] value or compare the rendered event-53 row; source lookup and mainloop ordering are hash-pinned.",
            "Unity RNG parity remains unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: event53_writer=caller payload=[53,caller,newPerson] segments=5 target=0x{branch_target:x} report={OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
