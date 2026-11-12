#!/usr/bin/env python3
"""Pin event 53's root.addhistorya -> history.re sect-history formatter."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from analyze_native_person_history_formatter import decode_string_literal_handle


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSONAL_REPORT = PROJECT / "research/evidence/native-event53-personal-history-analysis.json"
RESOURCE_REPORT = PROJECT / "research/evidence/native-history-text-resources-analysis.json"
REA_SLICE = PROJECT / ".research-cache/rea-focus/history-event53-sect-formatter-ad2114.bin"
REA_BUNDLE = PROJECT / ".research-cache/rea-focus/history-event53-sect-rea-evidence.json"
OUTPUT = PROJECT / "research/evidence/native-event53-sect-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    PERSONAL_REPORT: "9d27c1db50d8f70aa5702c492781064a8f741e557fe1faed2515e16b88b11277",
    RESOURCE_REPORT: "0ce94a5ece43f2ab2bf11265330ff085049a13ae016f705dbda0806d7710ba8e",
    REA_SLICE: "a3676797fbd7df7cdf6d9586e5f65cee1caf56c60f8d838e463d156151f74af1",
    REA_BUNDLE: "063a8c1b5779284e14cbafc1b776ab48a6fae4338ee6c40fa660acbc305fbd49",
}

EVENT_ID = 53
TABLE_OFFSET = 0x1A99F40
TABLE_ENTRY_OFFSET = TABLE_OFFSET + EVENT_ID * 2
DISPATCH_BASE = 0x00AD1D1C
BRANCH_TARGET = 0x00AD2114
REA_ENTRY = 0x00AD2114
REA_SLICE_LENGTH = 0x4000
REA_PARENT_ID = "ev_d9bb2003301dfd0e0025744fba9d51f223c815187785d4af51e428caf9665d19"
REA_VIEW_IDS = {
    "assembly_0": "ev_48a001b1645c7a9adac6737b1702d1a495fa2412d5ba78cfce1edddad619f1d3",
    "assembly_40": "ev_2e16d1225ad7a629e50fefd98641f5a0f42f93e00a0e287e24535b595d5ea09e",
    "assembly_80": "ev_f7b2a06847235ab45cdc8f10c27d31248b6b2bfb9dcb8263c9c1582f0be82259",
}

RESOURCE_SLOTS = {
    "event0": (0x1E6AF30, 9620),
    "event1": (0x1E6AF40, 9622),
    "eventt510": (0x1E6B680, 9854),
    "info": (0x1E6CF80, 10654),
    "eventt511": (0x1E6B688, 9855),
    "name": (0x1E6E478, 11325),
    "eventt530": (0x1E6B6A0, 9858),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    header = f"Method: {signature}"
    starts = [index for index, line in enumerate(lines) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one method {header!r}; found {len(starts)}")
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines))
                if lines[index].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def require_anchors(text: str, anchors: tuple[str, ...], label: str) -> None:
    for anchor in anchors:
        if anchor not in text:
            raise ValueError(f"{label} anchor changed or is missing: {anchor}")


def main() -> None:
    observed_hashes = {path: sha256(path.read_bytes()) for path in EXPECTED_HASHES}
    if observed_hashes != EXPECTED_HASHES:
        raise ValueError(f"source hash mismatch: {observed_hashes}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    history = method_body(HISTORY_ISIL.read_text(encoding="utf-8"), "System.String[] re(System.Int32[] list)")
    root_addhistorya = method_body(ROOT_ISIL.read_text(encoding="utf-8"), "System.Void addhistorya(System.Int32[] list)")
    personal = json.loads(PERSONAL_REPORT.read_text(encoding="utf-8"))
    resources = json.loads(RESOURCE_REPORT.read_text(encoding="utf-8"))
    bundle = json.loads(REA_BUNDLE.read_text(encoding="utf-8"))

    if len(binary) < TABLE_ENTRY_OFFSET + 2:
        raise ValueError("UnityFramework is shorter than the event-53 dispatch entry")
    dispatch_halfword = struct.unpack_from("<H", binary, TABLE_ENTRY_OFFSET)[0]
    target = DISPATCH_BASE + (dispatch_halfword << 2)
    if dispatch_halfword != 0x00FE or target != BRANCH_TARGET:
        raise ValueError(f"event-53 history.re dispatch changed: {dispatch_halfword:#x} -> {target:#x}")
    if binary[REA_ENTRY:REA_ENTRY + REA_SLICE_LENGTH] != REA_SLICE.read_bytes():
        raise ValueError("REA slice does not match the pinned UnityFramework file-offset bytes")

    require_anchors(history, (
        "0x00AD1CCC ADRP X8, 0x13A0000",
        "0x00AD1CD0 ADD X8, X8, 0xD98",
        "0x00AD1CDC BL 0xB2B388",
        "0x00AD1CE0 STR W0, [X31 + 0x20]",
        "0x00AD2114 ADRP X8, 0x1362000",
        "0x00AD2120 MOVZ W1, 0x5",
        "0x00AD2150 ADRP X8, 0x1398000",
        "0x00AD216C BL 0xCC027C",
        "0x00AD21EC BL 0xE00DC8",
        "0x00AD2200 BL 0x9465BC",
        "0x00AD2224 ADRP X8, 0x139A000",
        "0x00AD2234 BL 0xDF466C",
        "0x00AD2244 BL 0x9465BC",
        "0x00AD226C BL 0xCC027C",
        "0x00AD2298 BL 0xF5955C",
        "0x00AD22B4 BL 0xDF466C",
        "0x00AD22C4 BL 0x9465BC",
        "0x00AD22EC BL 0xCC027C",
        "0x00AD2300 BL 0x9465BC",
    ), "history.re event 53")
    require_anchors(root_addhistorya, (
        "0x00B72D14 LDR X0, [X21]",
        "0x00B72D18 MOVZ X1, 0x0",
        "0x00B72D1C BL 0xAD0C04",
        "0x00B72D28 MOV X0, X19",
        "0x00B72D30 BL 0xB77728",
    ), "root.addhistorya")

    writer = personal.get("callback_writer", {})
    if (personal.get("status") != "PASS_HASH_PINNED_EVENT53_CALLER_PERSONAL_WRITER_AND_FIVE_SEGMENT_FORMATTER_AND_CURRENT_YEAR_CACHE_INTEGRATION"
        or writer.get("callback_payload") != [53, "callerPersonId", "createdPersonId"]
        or writer.get("sect_history_call_sites") != ["0x00BD89EC -> root.addhistorya", "0x00BD9E38 -> root.addhistorya"]):
        raise ValueError("the event-53 callback payload or sect writer call sites changed")
    shared = resources.get("shared_history_format_resources", {})
    localized = personal.get("formatter", {}).get("resource_bindings", {})
    for key, text in {
        "event0": "第",
        "event1": "年 ",
        "eventt510": "名叫",
        "eventt511": "的年輕人聲稱自己曾受",
        "eventt530": "的恩惠，希望拜入他的門下，掌門趕走了他",
    }.items():
        observed = localized.get(key, {}).get("localized_text")
        if observed != text:
            raise ValueError(f"event-53 localized text changed for {key}: {observed!r}")

    rea_records = {row.get("evidence_id"): row for row in bundle.get("records", [])}
    parent = rea_records.get(REA_PARENT_ID)
    if (parent is None or parent.get("operation") != "analyze_function"
        or parent.get("subject", {}).get("digest", {}).get("sha256") != EXPECTED_HASHES[REA_SLICE]
        or parent.get("normalized_result", {}).get("procedure", {}).get("address") != hex(REA_ENTRY)
        or parent.get("normalized_result", {}).get("procedure", {}).get("body", {}).get("total_bytes") != 500):
        raise ValueError("REA/Ghidra function evidence is not bound to the expected 500-byte formatter body")
    assembly_rows: dict[int, str] = {}
    for evidence_id in REA_VIEW_IDS.values():
        row = rea_records.get(evidence_id)
        if row is None or row.get("operation") != "inspect_analysis_view":
            raise ValueError(f"REA assembly page is absent: {evidence_id}")
        normalized = row.get("normalized_result", {})
        if normalized.get("parent_evidence_id") != REA_PARENT_ID or normalized.get("view", {}).get("facet") != "assembly":
            raise ValueError(f"REA assembly page parent/facet changed: {evidence_id}")
        offset = normalized.get("view", {}).get("offset")
        for index, instruction in enumerate(normalized.get("item", [])):
            assembly_rows[offset + index] = instruction
    if len(assembly_rows) != 125:
        raise ValueError(f"REA assembly page coverage changed: {len(assembly_rows)} / 125")
    assembly = "\n".join(assembly_rows[index] for index in sorted(assembly_rows))
    require_anchors(assembly, (
        "0xad2150: adrp x8, 0x1e6a000",
        "0xad2154: add x8, x8, #0xf30",
        "0xad2194: adrp x8, 0x1e6a000",
        "0xad2198: add x8, x8, #0xf40",
        "0xad21c0: adrp x8, 0x1e6b000",
        "0xad21c4: add x8, x8, #0x680",
        "0xad2224: adrp x8, 0x1e6c000",
        "0xad2228: add x8, x8, #0xf80",
        "0xad2258: adrp x8, 0x1e6b000",
        "0xad225c: add x8, x8, #0x688",
        "0xad22a4: adrp x8, 0x1e6e000",
        "0xad22a8: add x8, x8, #0x478",
        "0xad22d8: adrp x8, 0x1e6b000",
        "0xad22dc: add x8, x8, #0x6a0",
        "0xad21f8: mov x0, x19",
        "0xad21fc: mov x1, #0x0",
        "0xad2200: bl 0x009465bc",
        "0xad2240: mov w1, #0x1",
        "0xad2278: mov w1, #0x2",
        "0xad22c0: mov w1, #0x3",
        "0xad22fc: mov w1, #0x4",
    ), "REA/Ghidra event 53 assembly")

    bindings = []
    for key, (slot, expected_index) in RESOURCE_SLOTS.items():
        if slot + 8 > len(binary):
            raise ValueError(f"resource StringLiteral slot is outside UnityFramework: {slot:#x}")
        handle = struct.unpack_from("<Q", binary, slot)[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != key or literal_index != expected_index:
            raise ValueError(f"event-53 resource handle changed at {slot:#x}: {literal}[{literal_index}]")
        bindings.append({
            "key": key,
            "slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "role": "dynamic-token-prefix" if key in {"info", "name"} else "localized-resource-key",
            "localized_text": localized.get(key, {}).get("localized_text"),
        })

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT53_SECT_HISTORY_FIVE_SEGMENT_FORMATTER",
        "target": personal["target"],
        "source_hashes": {str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): digest
                           for path, digest in EXPECTED_HASHES.items()},
        "writer": {
            "method": "root.doevent(Int32[]) -> root.addhistorya(Int32[])",
            "event_id": EVENT_ID,
            "payload": [53, "callerPersonId", "createdPersonId"],
            "history_call_sites": writer["sect_history_call_sites"],
            "synchronous_formatter_chain": ["root.addhistorya", "history.re(list)", "root.gethistoty1(...)"],
        },
        "dispatch": {
            "method": "history.re(System.Int32[] list)",
            "primary_table_offset": hex(TABLE_OFFSET),
            "entry_offset": hex(TABLE_ENTRY_OFFSET),
            "halfword": hex(dispatch_halfword),
            "branch_base": hex(DISPATCH_BASE),
            "branch_target": hex(target),
            "rea_slice_entry": hex(REA_ENTRY),
        },
        "formatter": {
            "allocated_string_array_length": 5,
            "year_source": "root.ints['year'] read before the history.re event dispatch; root.addhistorya invokes history.re synchronously",
            "input_payload": [53, "callerPersonId", "createdPersonId"],
            "input_indexes": {"created_person_id": 2, "caller_person_id": 1},
            "output_segments": [
                "event0 + root.ints['year'].ToString() + event1 + eventt510",
                "info{list[2]}",
                "eventt511",
                "name{list[1]}",
                "eventt530",
            ],
            "localized_resources": bindings,
            "localized_text": {key: localized[key]["localized_text"] for key in ("event0", "event1", "eventt510", "eventt511", "eventt530")},
            "assembled_output": "第{year}年 名叫{createdPersonName}的年輕人聲稱自己曾受{callerName}的恩惠，希望拜入他的門下，掌門趕走了他",
            "name_tokens": personal["formatter"]["dynamic_token_semantics"],
        },
        "rea_evidence": {
            "bundle": str(REA_BUNDLE.relative_to(PROJECT)),
            "bundle_sha256": EXPECTED_HASHES[REA_BUNDLE],
            "analysis_evidence_id": REA_PARENT_ID,
            "assembly_view_evidence_ids": {key: value for key, value in REA_VIEW_IDS.items()},
            "slice": str(REA_SLICE.relative_to(PROJECT)),
            "slice_sha256": EXPECTED_HASHES[REA_SLICE],
            "slice_bytes": REA_SLICE_LENGTH,
            "function_body_bytes": 500,
            "assembly_instructions": len(assembly_rows),
        },
        "prototype_implementation": {
            "year_capture": "src/game.mjs appendNativeRelationshipEventHistory(eventId=53)",
            "renderer": "src/native-history-display.mjs nativeSectAutoRecruitmentDeclineDisplay",
            "chronicle_page": "src/main.mjs chroniclePage",
            "unit_and_ui_tests": ["test/native-history-display.test.mjs", "test/native-autorecruitment.test.mjs", "test/ui.test.mjs"],
        },
        "unknowns": [
            "The original App was not controlled to compare a live event-53 callback or rendered result.",
            "Persistence of the sect-history list through root.qsavegame and original screen ordering/layout remains unknown; the prototype sect card stays session-only.",
            "The local UI does not reproduce a clickable native info token or confirm original wrapping and line spacing.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {OUTPUT.relative_to(PROJECT)}")
    print(f"history.re event53 -> {target:#x}; five segments; REA assembly {len(assembly_rows)}/125")


if __name__ == "__main__":
    main()
