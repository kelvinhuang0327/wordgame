#!/usr/bin/env python3
"""Pin event 52's root.addhistorya -> history.re sect-history formatter."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

from analyze_native_person_history_formatter import decode_string_literal_handle


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
RESOURCE_SAMPLE = PROJECT / "research/private/samples/resources.assets-40-af.json"
CALLBACK_REPORT = PROJECT / "research/evidence/native-event51-callback-analysis.json"
TOKEN_REPORT = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
RESOURCE_REPORT = PROJECT / "research/evidence/native-history-text-resources-analysis.json"
REA_SLICE = PROJECT / ".research-cache/rea-focus/history-event52-sect-formatter-ad2970.bin"
REA_BUNDLE = PROJECT / ".research-cache/rea-focus/history-event52-sect-rea-evidence.json"
OUTPUT = PROJECT / "research/evidence/native-event52-sect-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    RESOURCE_SAMPLE: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    CALLBACK_REPORT: "5f16b73bf1dd10f863534e91206f0b3402920ff615c929b12e78d7606593448f",
    TOKEN_REPORT: "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2",
    RESOURCE_REPORT: "0ce94a5ece43f2ab2bf11265330ff085049a13ae016f705dbda0806d7710ba8e",
    REA_SLICE: "f9ab560e5a9e4e8e151cbc232e973d0e4dc30dedea5f625e8d7f175c69574d34",
    REA_BUNDLE: "04fa6b3a1cdc3ebecd29fa38b8b4963867446557b02abc9950211f8c5aac94af",
}

EVENT_ID = 52
TABLE_OFFSET = 0x1A99F40
TABLE_ENTRY_OFFSET = TABLE_OFFSET + EVENT_ID * 2
DISPATCH_BASE = 0x00AD1D1C
BRANCH_TARGET = 0x00AD2970
REA_ENTRY = 0x00AD2970
REA_SLICE_LENGTH = 0x4000
REA_PARENT_ID = "ev_d388640c0ca618d9e305d4ace0b1303ccd1cee5c06c6b61dfe625ed6745a0eb2"
REA_VIEW_IDS = {
    "assembly_0": "ev_c58049d471cdf36f1f703abb9cc227d41e7a5712d73d317bb4048bc20d249243",
    "assembly_40": "ev_745ff111e71e01afd42ffb61b8aa39d0a6ff0826b48f09a6bb9c576d75e10792",
    "assembly_80": "ev_1d66912cfff6d8c34100fa53d16f88a36d7621b0d77d7e5b4ab7ac6d8fbdebcd",
    "pseudocode": "ev_c89a3d52e3a3429ee43698d6630c84e9ec0540366bb9ad1f13865f974afce870",
}
RESOURCE_SLOTS = {
    "event0": (0x1E6AF30, 9620),
    "event1": (0x1E6AF40, 9622),
    "eventt510": (0x1E6B680, 9854),
    "info": (0x1E6CF80, 10654),
    "eventt511": (0x1E6B688, 9855),
    "name": (0x1E6E478, 11325),
    "eventt520": (0x1E6B698, 9857),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line == f"Method: {signature}"]
    if len(starts) != 1:
        raise ValueError(f"expected one Method: {signature}; found {len(starts)}")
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
    root = method_body(ROOT_ISIL.read_text(encoding="utf-8"), "System.Void addhistorya(System.Int32[] list)")
    callback = json.loads(CALLBACK_REPORT.read_text(encoding="utf-8"))
    token_report = json.loads(TOKEN_REPORT.read_text(encoding="utf-8"))
    resources = json.loads(RESOURCE_REPORT.read_text(encoding="utf-8"))
    resource_sample = json.loads(RESOURCE_SAMPLE.read_text(encoding="utf-8"))
    bundle = json.loads(REA_BUNDLE.read_text(encoding="utf-8"))

    dispatch_halfword = struct.unpack_from("<H", binary, TABLE_ENTRY_OFFSET)[0]
    target = DISPATCH_BASE + dispatch_halfword * 4
    if dispatch_halfword != 0x0315 or target != BRANCH_TARGET:
        raise ValueError(f"event-52 history.re dispatch changed: {dispatch_halfword:#x} -> {target:#x}")
    if binary[REA_ENTRY:REA_ENTRY + REA_SLICE_LENGTH] != REA_SLICE.read_bytes():
        raise ValueError("REA slice does not match the pinned UnityFramework file-offset bytes")

    require_anchors(history, (
        "0x00AD1CCC ADRP X8, 0x13A0000",
        "0x00AD1CD0 ADD X8, X8, 0xD98",
        "0x00AD1CDC BL 0xB2B388",
        "0x00AD1CE0 STR W0, [X31 + 0x20]",
        "0x00AD2970 ADRP X8, 0x1362000",
        "0x00AD297C MOVZ W1, 0x5",
        "0x00AD29AC ADRP X8, 0x1398000",
        "0x00AD2A1C ADRP X8, 0x1399000",
        "0x00AD2A80 ADRP X8, 0x139A000",
        "0x00AD2AB4 ADRP X8, 0x1399000",
        "0x00AD2B00 ADRP X8, 0x139C000",
        "0x00AD2B34 ADRP X8, 0x1399000",
    ), "history.re event 52")
    require_anchors(root, (
        "0x00B72D14 LDR X0, [X21]",
        "0x00B72D18 MOVZ X1, 0x0",
        "0x00B72D1C BL 0xAD0C04",
        "0x00B72D28 MOV X0, X19",
        "0x00B72D30 BL 0xB77728",
    ), "root.addhistorya")
    if (callback.get("status") != "PASS_HASH_PINNED_EVENT51_TO_52_53_FLOW"
        or callback.get("event52_accept", {}).get("call_sites", {}).get("addhistorya")
        != "0x00BD7C1C -> 0x00B72B70"
        or "original event52 payload" not in callback.get("event52_accept", {}).get("known_effects", [])[-1]):
        raise ValueError("event-52 acceptance writer is not linked to the original addhistorya payload")
    if token_report.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION":
        raise ValueError("native info/name token behavior report changed")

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
            raise ValueError(f"REA formatter view is absent: {evidence_id}")
        normalized = row.get("normalized_result", {})
        if normalized.get("parent_evidence_id") != REA_PARENT_ID:
            raise ValueError(f"REA view parent changed: {evidence_id}")
        view = normalized.get("view", {})
        if view.get("facet") == "assembly":
            if view.get("kind") != "native":
                raise ValueError("REA assembly facet kind changed")
            offset = view.get("offset")
            for index, instruction in enumerate(normalized.get("item", [])):
                assembly_rows[offset + index] = instruction
        elif view.get("facet") == "pseudocode":
            pseudocode = normalized.get("item", {}).get("text", "")
    if len(assembly_rows) != 125 or set(assembly_rows) != set(range(125)):
        raise ValueError(f"REA assembly page coverage changed: {len(assembly_rows)} / 125")
    assembly = "\n".join(assembly_rows[index] for index in range(125))
    require_anchors(assembly, (
        "0xad2970: adrp x8, 0x1e34000",
        "0xad297c: mov w1, #0x5",
        "0xad29ac: adrp x8, 0x1e6a000",
        "0xad29b0: add x8, x8, #0xf30",
        "0xad29f0: adrp x8, 0x1e6a000",
        "0xad29f4: add x8, x8, #0xf40",
        "0xad2a1c: adrp x8, 0x1e6b000",
        "0xad2a20: add x8, x8, #0x680",
        "0xad2a80: adrp x8, 0x1e6c000",
        "0xad2a84: add x8, x8, #0xf80",
        "0xad2ab4: adrp x8, 0x1e6b000",
        "0xad2ab8: add x8, x8, #0x688",
        "0xad2b00: adrp x8, 0x1e6e000",
        "0xad2b04: add x8, x8, #0x478",
        "0xad2b34: adrp x8, 0x1e6b000",
        "0xad2b38: add x8, x8, #0x698",
        "0xad2a58: mov x1, #0x0",
        "0xad2a9c: mov w1, #0x1",
        "0xad2ad4: mov w1, #0x2",
        "0xad2b1c: mov w1, #0x3",
        "0xad2b58: mov w1, #0x4",
    ), "REA/Ghidra event 52 assembly")
    require_anchors(pseudocode, (
        "_DAT_01e6af30", "_DAT_01e6af40", "_DAT_01e6b680",
        "_DAT_01e6cf80", "_DAT_01e6b688", "_DAT_01e6e478", "_DAT_01e6b698",
        "unaff_x24 + 0x28", "unaff_x24 + 0x24",
    ), "REA/Ghidra event 52 pseudocode")

    sample_text = {key: resource_sample.get(key) for key in (
        "event0", "event1", "eventt510", "eventt511", "eventt520", "name",
    )}
    expected_text = {
        "event0": "第", "event1": "年 ", "eventt510": "名叫",
        "eventt511": "的年輕人聲稱自己曾受", "eventt520": "的恩惠，拜入了他的門下",
        "name": "姓名 ",
    }
    if sample_text != expected_text:
        raise ValueError(f"event-52 localized text changed: {sample_text}")
    candidates = resources.get("resource_asset", {}).get("candidates", [])
    if not any(row.get("event_id") == 52 and row.get("key") == "eventt520"
               and row.get("text_sha256") == "7b5bb568c34c12b32c008480106ecfdc1a3b627c011c285934b23e06395b94d1"
               for row in candidates):
        raise ValueError("eventt520 resource candidate hash changed")

    bindings = []
    for key, (slot, expected_index) in RESOURCE_SLOTS.items():
        handle = struct.unpack_from("<Q", binary, slot)[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != key or literal_index != expected_index:
            raise ValueError(f"event-52 resource handle changed at {slot:#x}: {literal}[{literal_index}]")
        bindings.append({
            "key": key,
            "slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "role": "dynamic-token-prefix" if key in {"info", "name"} else "localized-resource-key",
            "localized_text": sample_text.get(key),
        })

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT52_SECT_HISTORY_FIVE_SEGMENT_FORMATTER",
        "target": {
            "application": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_HASHES[UNITY],
        },
        "source_hashes": {str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): digest
                           for path, digest in EXPECTED_HASHES.items()},
        "writer": {
            "method": "root.doevent(Int32[]) -> root.addhistorya(Int32[])",
            "event_id": EVENT_ID,
            "payload": [52, "callerPersonId", "createdPersonId"],
            "callback_site": "0x00BD7C1C -> root.addhistorya",
            "payload_provenance": "The accepted callback passes the original event-52 Int32[] to root.addhistorya.",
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
            "input_payload": [52, "callerPersonId", "createdPersonId"],
            "input_indexes": {"caller_person_id": 1, "created_person_id": 2},
            "output_segments": [
                "event0 + root.ints['year'].ToString() + event1 + eventt510",
                "info{list[2]}",
                "eventt511",
                "name{list[1]}",
                "eventt520",
            ],
            "localized_resources": bindings,
            "localized_text": sample_text,
            "assembled_output": "第{year}年 名叫{createdPersonName}的年輕人聲稱自己曾受{callerName}的恩惠，拜入了他的門下",
            "name_tokens": {
                "info": "created-person ID; native namel + namef without censor/star, missing ID resolves to String.Empty",
                "name": "caller ID; native namel + namef with censor and native star suffix when present",
            },
        },
        "rea_evidence": {
            "bundle": str(REA_BUNDLE.relative_to(PROJECT)),
            "bundle_sha256": EXPECTED_HASHES[REA_BUNDLE],
            "analysis_evidence_id": REA_PARENT_ID,
            "assembly_view_evidence_ids": {key: value for key, value in REA_VIEW_IDS.items() if key.startswith("assembly")},
            "pseudocode_view_evidence_id": REA_VIEW_IDS["pseudocode"],
            "slice": str(REA_SLICE.relative_to(PROJECT)),
            "slice_sha256": EXPECTED_HASHES[REA_SLICE],
            "slice_bytes": REA_SLICE_LENGTH,
            "function_body_bytes": 500,
            "assembly_instructions": len(assembly_rows),
        },
        "prototype_implementation": {
            "year_capture": "src/game.mjs appendNativeRelationshipEventHistory(eventId=52)",
            "renderer": "src/native-history-display.mjs nativeSectAutoRecruitmentAcceptanceDisplay",
            "chronicle_page": "src/main.mjs chroniclePage",
            "unit_and_ui_tests": ["test/native-history-display.test.mjs", "test/native-autorecruitment.test.mjs", "test/ui.test.mjs"],
        },
        "unknowns": [
            "The original App was not controlled to compare a live event-52 callback or rendered result.",
            "Persistence of the sect-history list through root.qsavegame and original screen ordering/layout remains unknown; the prototype sect card stays session-only.",
            "The local UI does not reproduce a clickable native info token or confirm original wrapping and line spacing.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {OUTPUT.relative_to(PROJECT)}")
    print(f"history.re event52 -> {target:#x}; five segments; REA assembly {len(assembly_rows)}/125")


if __name__ == "__main__":
    main()
