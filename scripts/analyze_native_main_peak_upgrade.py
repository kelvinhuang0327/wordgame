#!/usr/bin/env python3
"""Pin the funded root.<showcrect1>b__8 main-peak level-up transaction."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    file_offset_for_va,
    macho_segments,
    u32,
)
import decode_native_work_count_controls as work_controls  # noqa: E402
import decode_native_retarspeed_literals as native_literals  # noqa: E402

EVIDENCE = ROOT / "research/evidence"
ISIL_ROOT = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
ROOT_DUMP = ISIL_ROOT / "root.txt"
CALLBACK_DUMP = ISIL_ROOT / "root_NestedType___c__DisplayClass197_0.txt"
ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
CALLBACK_DUMP_SHA256 = "0445b69ebefbf57fd5abfe0452f931310e6dbe1f697989063f0a840ea3679876"
REA_EVIDENCE = ROOT / ".research-cache/rea-focus/root-main-peak-upgrade-rea.json"
SLICE = ROOT / ".research-cache/rea-focus/root-main-peak-upgrade.bin"
REA_CWAIMEN_BUNDLE = ROOT / ".research-cache/rea-focus/root-cwaimen-cap-evidence.json"
REA_CTODAY_BUNDLE = ROOT / ".research-cache/rea-focus/root-ctoday-evidence.json"
CWAIMEN_SLICE = ROOT / ".research-cache/rea-focus/root-cwaimen-cap.bin"
CTODAY_SLICE = ROOT / ".research-cache/rea-focus/root-ctoday.bin"
OUTPUT = EVIDENCE / "native-main-peak-upgrade-analysis.json"
REA_OUTPUT = EVIDENCE / "native-main-peak-upgrade-rea-evidence.json"
CAPACITY_REA_OUTPUT = EVIDENCE / "native-main-peak-capacity-rea-evidence.json"
OVERVIEW_HELP = EVIDENCE / "native-overview-help-analysis.json"
HOME_DYNAMIC_VALUES = EVIDENCE / "native-home-page-dynamic-values-analysis.json"
CALLBACK_START = 0x00BEC9DC
CALLBACK_END = 0x00BECB80
SHOWHOUSELV_START = 0x00BA24A8
HOUSECOST_TEN = 2000
CWAIMEN_START = 0x00BD45A8
CWAIMEN_END = 0x00BD4C18
CTODAY_START = 0x00BCD9CC
CTODAY_END = 0x00BD0954
CWAIMEN_SLICE_SHA256 = "344b84318d0c0df036bcd9d1c8133032b1984b0924ffffadc5f8a990bc0aadc1"
CTODAY_SLICE_SHA256 = "b009e4fe9f7e825a306772a757add8788008e9664504ee45db160d30f32bd8b7"

CALL_TARGETS = {
    "mydicint.get_Item": 0x00B2B388,
    "mydicint.set_Item": 0x00B3C924,
    "root.get_money": 0x00B4D0E0,
    "root.set_money": 0x00B4D138,
    "dns.housecost": 0x00B2C3BC,
    "Selectable.set_interactable": 0x019396FC,
}


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def digest(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_method(path: Path, signature: str) -> tuple[str, list[str]]:
    text = path.read_text(encoding="utf-8", errors="strict")
    start = text.find(signature)
    require(start >= 0, f"method missing: {signature}")
    end = text.find("\nMethod: ", start + len(signature))
    require(end >= 0, f"method end missing: {signature}")
    method = text[start:end]
    disassembly = method.split("\nISIL:\n", 1)[0]
    instructions = [
        line for line in disassembly.splitlines()
        if re.match(r"\s*0x[0-9A-Fa-f]{8}\s+[A-Z][A-Z0-9.]*\s", line)
    ]
    return method, instructions


def parse_address(line: str) -> int:
    return int(re.match(r"\s*(0x[0-9A-Fa-f]+)", line).group(1), 16)


def instruction_map(instructions: list[str]) -> dict[int, str]:
    return {
        parse_address(line): re.sub(r"^\s*0x[0-9A-Fa-f]+\s+", "", line).strip()
        for line in instructions
    }


def read_rea_function(path: Path, expected_digest: str, start: int, end: int,
                      expected_ranges: list[dict] | None = None,
                      expected_total_bytes: int | None = None) -> tuple[dict, dict]:
    bundle = json.loads(path.read_text(encoding="utf-8"))
    records = bundle.get("records", [])
    require(len(records) == 1, f"{path.name} must contain one complete function record")
    record = records[0]
    require(record.get("operation") == "analyze_function", f"{path.name} is not REA analyze_function Evidence")
    require(record.get("subject", {}).get("digest", {}).get("sha256") == expected_digest,
            f"{path.name} subject digest mismatch")
    normalized = record.get("normalized_result", {})
    body = normalized.get("procedure", {}).get("body", {})
    if expected_ranges is None:
        expected_ranges = [{"start": hex(start), "end": hex(end - 1)}]
    if expected_total_bytes is None:
        expected_total_bytes = sum(int(row["end"], 16) - int(row["start"], 16) + 1
                                   for row in expected_ranges)
    require(body.get("available") is True and body.get("total_bytes") == expected_total_bytes,
            f"{path.name} function body extent mismatch")
    require(body.get("ranges") == expected_ranges,
            f"{path.name} function body range mismatch")
    return record, normalized


def block_for_site(blocks: list[dict], site: int) -> int:
    matches = [block for block in blocks
               if int(block["start"], 16) <= site <= int(block["end"], 16)]
    require(len(matches) == 1, f"CFG call site {site:#x} maps to {len(matches)} blocks")
    return int(matches[0]["start"], 16)


def cfg_dominates(blocks: list[dict], entry: int, dominator: int, target: int) -> bool:
    by_start = {int(block["start"], 16): block for block in blocks}
    nodes = set(by_start)
    require(entry in nodes and dominator in nodes and target in nodes, "CFG block address is absent")
    successors = {
        start: {int(address, 16) for address in block.get("successors", [])}
        for start, block in by_start.items()
    }
    require(all(values <= nodes for values in successors.values()), "CFG has a successor outside its block inventory")

    reachable = set()
    pending = [entry]
    while pending:
        current = pending.pop()
        if current in reachable:
            continue
        reachable.add(current)
        pending.extend(successors[current] - reachable)
    require(dominator in reachable and target in reachable, "CFG call site is unreachable from method entry")

    dominators = {node: ({node} if node == entry else set(reachable)) for node in reachable}
    changed = True
    while changed:
        changed = False
        for node in reachable - {entry}:
            predecessors = [source for source in reachable if node in successors[source]]
            value = {node} | (set.intersection(*(dominators[source] for source in predecessors))
                              if predecessors else set())
            if value != dominators[node]:
                dominators[node] = value
                changed = True
    return dominator in dominators[target]


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    require(digest_bytes(binary) == EXPECTED_UNITY_SHA256, "UnityFramework digest mismatch")
    require(digest_bytes(metadata) == EXPECTED_METADATA_SHA256, "global-metadata digest mismatch")
    require(digest(ROOT_DUMP) == ROOT_DUMP_SHA256, "Cpp2IL root.txt digest mismatch")
    require(digest(CALLBACK_DUMP) == CALLBACK_DUMP_SHA256, "Cpp2IL callback dump digest mismatch")

    overview_help = json.loads(OVERVIEW_HELP.read_text())
    waimenmax_template = overview_help["row_tooltips"]["dynamic_builders"]["waimenmax"]
    require(waimenmax_template["format"] == (
        "基礎 10\\n主峰 {work0lv × dns.houselvup}\\n伏魔峰 {work2lv × dns.houselvup}"
        "\\n丹鼎峰 {work5lv × dns.houselvup}\\n百器峰 {work6lv × dns.houselvup}\\n"
    ), "native waimenmax level-contribution formula changed")
    home_values = json.loads(HOME_DYNAMIC_VALUES.read_text())
    house_level_value = next((site for site in home_values["dynamic_sites"]
                              if site.get("candidate_field") == "houselvup" and site.get("page_index") == 0), None)
    require(house_level_value is not None and house_level_value.get("candidate_native_value") == 30,
            "page-0 houselvup value is not pinned to 30")

    root_text = ROOT_DUMP.read_text(encoding="utf-8")
    cwaimen_method, cwaimen_lines = read_method(ROOT_DUMP, "Method: System.Void cwaimen()")
    ctoday_method, ctoday_lines = read_method(ROOT_DUMP, "Method: System.Void ctoday()")
    cwaimen_instructions = instruction_map(cwaimen_lines)
    ctoday_instructions = instruction_map(ctoday_lines)
    require(min(cwaimen_instructions) == CWAIMEN_START and max(cwaimen_instructions) + 4 == CWAIMEN_END,
            "cwaimen method extent changed")
    require(min(ctoday_instructions) == CTODAY_START and max(ctoday_instructions) + 4 == CTODAY_END,
            "ctoday method extent changed")

    cwaimen_pairs = native_literals.parse_isil_method(root_text, "System.Void cwaimen()")
    cwaimen_literals = native_literals.scan_literal_references(binary, metadata, macho_segments(binary), cwaimen_pairs)
    input_sites = {
        "work0lv": (0x00BD46AC, 0x00BD46C8),
        "work2lv": (0x00BD46EC, 0x00BD4708),
        "work5lv": (0x00BD4718, 0x00BD4734),
        "work6lv": (0x00BD4744, 0x00BD4768),
    }
    for key, (literal_site, get_site) in input_sites.items():
        require(any(row["name"] == key and int(row["reference_instructions"][0], 16) == literal_site
                    for row in cwaimen_literals), f"cwaimen {key} literal moved")
        require(cwaimen_instructions.get(get_site) == "BL 0xB2B388",
                f"cwaimen {key} getter moved")
    require(any(row["name"] == "waimenmax"
                and int(row["reference_instructions"][0], 16) == 0x00BD474C
                for row in cwaimen_literals), "cwaimen integer output key moved")
    require(cwaimen_instructions.get(0x00BD479C) == "BL 0xB3C924",
            "cwaimen integer-cap setter moved")
    cap_arithmetic = {
        0x00BD477C: "MUL X9, X21, X28",
        0x00BD4780: "MUL X10, X22, X27",
        0x00BD4784: "ADD X9, X10, X9, 0x1, LSL",
        0x00BD4788: "MADD X9, X23, X25, X9",
        0x00BD478C: "MADD X8, X0, X8, X9",
        0x00BD4790: "ADD X2, X8, 0xA",
    }
    for address, expected in cap_arithmetic.items():
        require(cwaimen_instructions.get(address) == expected,
                f"cwaimen cap arithmetic changed at {address:#x}")
    factor_loads = {
        0x00BD46F8: "LDRSW X28, [X9 + 0x2A0]",
        0x00BD4728: "LDRSW X27, [X8 + 0x2A0]",
        0x00BD475C: "LDRSW X25, [X8 + 0x2A0]",
        0x00BD4774: "LDRSW X8, [X8 + 0x2A0]",
    }
    for address, expected in factor_loads.items():
        require(cwaimen_instructions.get(address) == expected,
                f"cwaimen houselvup load changed at {address:#x}")
    require([u32(binary, file_offset_for_va(macho_segments(binary), address, 4))
             for address in cap_arithmetic]
            == [0x9B1C7EA9, 0x9B1B7ECA, 0x8B090549, 0x9B1926E9, 0x9B082408, 0x91002902],
            "raw cwaimen cap arithmetic instruction words changed")

    segments = macho_segments(binary)
    cwaimen_offset = file_offset_for_va(segments, CWAIMEN_START, CWAIMEN_END - CWAIMEN_START)
    ctoday_offset = file_offset_for_va(segments, CTODAY_START, CTODAY_END - CTODAY_START)
    cwaimen_raw = binary[cwaimen_offset:cwaimen_offset + CWAIMEN_END - CWAIMEN_START]
    ctoday_raw = binary[ctoday_offset:ctoday_offset + CTODAY_END - CTODAY_START]
    require(len(cwaimen_raw) == CWAIMEN_END - CWAIMEN_START
            and digest_bytes(cwaimen_raw) == CWAIMEN_SLICE_SHA256,
            "cwaimen focused slice no longer matches the pinned shipped bytes")
    require(len(ctoday_raw) == CTODAY_END - CTODAY_START
            and digest_bytes(ctoday_raw) == CTODAY_SLICE_SHA256,
            "ctoday focused slice no longer matches the pinned shipped bytes")
    require(CWAIMEN_SLICE.exists() and digest(CWAIMEN_SLICE) == CWAIMEN_SLICE_SHA256,
            "REA cwaimen input slice is missing or changed")
    require(CTODAY_SLICE.exists() and digest(CTODAY_SLICE) == CTODAY_SLICE_SHA256,
            "REA ctoday input slice is missing or changed")
    cwaimen_rea, cwaimen_rea_result = read_rea_function(
        REA_CWAIMEN_BUNDLE, CWAIMEN_SLICE_SHA256, CWAIMEN_START, CWAIMEN_END,
    )
    ctoday_rea, ctoday_rea_result = read_rea_function(
        REA_CTODAY_BUNDLE, CTODAY_SLICE_SHA256, CTODAY_START, CTODAY_END,
        expected_ranges=[
            {"start": "0xbcd9cc", "end": "0xbce563"},
            {"start": "0xbce6f8", "end": "0xbcfd2f"},
            {"start": "0xbcfd74", "end": "0xbd03fb"},
            {"start": "0xbd0420", "end": "0xbd04c7"},
            {"start": "0xbd084c", "end": "0xbd086f"},
            {"start": "0xbd0890", "end": "0xbd0893"},
        ],
        expected_total_bytes=10536,
    )
    require("* 2 +" in cwaimen_rea_result.get("pseudocode", ""),
            "REA/Ghidra did not corroborate the doubled work0lv cap contribution")
    call_sites = {
        "cwaimen": (0x00BCDCE0, 0x00BD45A8),
        "adday_first": (0x00BCEBD0, 0x00B0CDA8),
        "adday_second": (0x00BCEE24, 0x00B0CDA8),
    }
    for name, (site, target) in call_sites.items():
        require(ctoday_instructions.get(site) == f"BL 0x{target:X}",
                f"ctoday {name} direct call changed at {site:#x}")
    ctoday_blocks = ctoday_rea_result.get("basic_blocks", [])
    cwaimen_block = block_for_site(ctoday_blocks, call_sites["cwaimen"][0])
    adday_blocks = {
        name: block_for_site(ctoday_blocks, call_sites[name][0])
        for name in ("adday_first", "adday_second")
    }
    require(all(cfg_dominates(ctoday_blocks, CTODAY_START, cwaimen_block, block)
                for block in adday_blocks.values()),
            "REA ctoday CFG no longer proves cwaimen precedes both adday call sites")

    callback_sig = "Method: System.Void <showcrect1>b__8()"
    callback, instructions = read_method(CALLBACK_DUMP, callback_sig)
    addresses = [parse_address(line) for line in instructions]
    require(addresses and addresses[0] == CALLBACK_START, "upgrade callback entry changed")
    require(addresses[-1] + 4 == CALLBACK_END, "upgrade callback body extent changed")
    direct_calls = [
        {"site": parse_address(line), "target": int(match.group(1), 16)}
        for line in instructions
        if (match := re.search(r"\bBL\s+(0x[0-9A-Fa-f]+)", line))
    ]
    target_counts = {
        name: sum(call["target"] == target for call in direct_calls)
        for name, target in CALL_TARGETS.items()
    }
    require(target_counts["mydicint.get_Item"] == 2, "upgrade callback int-map reads changed")
    require(target_counts["mydicint.set_Item"] == 1, "upgrade callback int-map write changed")
    require(target_counts["root.get_money"] == 2, "upgrade callback money reads changed")
    require(target_counts["root.set_money"] == 1, "normal upgrade path money write changed")
    require(target_counts["dns.housecost"] == 2, "upgrade callback housecost calls changed")
    require(target_counts["Selectable.set_interactable"] == 1, "upgrade button setup changed")

    exact_instructions = {
        0x00BECA98: "MOVZ W0, 0xA",
        0x00BECAAC: "CMP X8, 0x12B",
        0x00BECAB0: "B.LE 0xBECAE0",
        0x00BECAC4: "FCMP D0, D8",
        0x00BECAC8: "B.GE 0xBECB00",
        0x00BECB14: "FSUB D0, D0, D8",
        0x00BECB48: "ADD X2, X0, 0x1",
        0x00BECB78: "B 0xBA24A8",
    }
    by_address = {parse_address(line): line.strip() for line in instructions}
    for address, expected in exact_instructions.items():
        require(expected in by_address.get(address, ""), f"callback instruction changed at {address:#x}")

    segments = macho_segments(binary)
    callback_offset = file_offset_for_va(segments, CALLBACK_START, CALLBACK_END - CALLBACK_START)
    callback_bytes = binary[callback_offset:callback_offset + CALLBACK_END - CALLBACK_START]
    require(len(callback_bytes) == CALLBACK_END - CALLBACK_START, "callback byte slice incomplete")
    require(SLICE.exists() and digest(SLICE) == digest_bytes(callback_bytes), "REA input slice differs from shipped callback bytes")

    housecost_words = {
        hex(address): hex(u32(binary, file_offset_for_va(segments, address, 4)))
        for address in work_controls.HOUSECOST_INSTRUCTION_WORDS
    }
    require(all(
        int(housecost_words[hex(address)], 16) == expected
        for address, expected in work_controls.HOUSECOST_INSTRUCTION_WORDS.items()
    ), "dns.housecost instruction words changed")
    multiplier = struct.unpack("<d", struct.pack("<Q", 0x3FF6666666666666))[0]
    housecost_ten = 50
    for _ in range(11):
        housecost_ten = int(float(housecost_ten) * multiplier)
    require(housecost_ten == HOUSECOST_TEN and housecost_ten > 299,
            "housecost(10) no longer selects this build's normal money path")

    rea = json.loads(REA_EVIDENCE.read_text())
    require(rea["subject"]["digest"]["sha256"] == digest_bytes(callback_bytes),
            "REA evidence does not cover the complete callback byte slice")
    require(rea["provider"]["id"] == "ghidra" and rea["provider"]["version"] == "12.1.4",
            "unexpected REA provider identity")
    REA_OUTPUT.write_bytes(REA_EVIDENCE.read_bytes())

    require(cwaimen_rea.get("provider", {}).get("id") == "ghidra"
            and cwaimen_rea.get("provider", {}).get("version") == "12.1.4",
            "unexpected REA provider identity for cwaimen")
    require(ctoday_rea.get("provider", {}).get("id") == "ghidra"
            and ctoday_rea.get("provider", {}).get("version") == "12.1.4",
            "unexpected REA provider identity for ctoday")
    cwaimen_pseudocode = cwaimen_rea_result["pseudocode"]
    formula_excerpt_start = cwaimen_pseudocode.find("lVar5 * iVar2 + lVar4 * iVar1 * 2")
    require(formula_excerpt_start >= 0, "REA cwaimen pseudocode formula excerpt changed")
    capacity_evidence = {
        "status": "PASS_HASH_PINNED_CWAIMEN_WAIMENMAX_WRITER_AND_CTODAY_CALL_ORDER",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": digest_bytes(binary),
            "metadata_sha256": digest_bytes(metadata),
        },
        "method_evidence": [
            {
                "method": "root.cwaimen()",
                "entry": hex(CWAIMEN_START),
                "end_exclusive": hex(CWAIMEN_END),
                "slice_bytes": len(cwaimen_raw),
                "slice_sha256": digest_bytes(cwaimen_raw),
                "rea_evidence_id": cwaimen_rea["evidence_id"],
                "provider": cwaimen_rea["provider"],
                "rea_body": cwaimen_rea_result["procedure"]["body"],
                "formula_pseudocode_excerpt": cwaimen_pseudocode[formula_excerpt_start:formula_excerpt_start + 210],
                "literal_inputs": {
                    key: {
                        "key_reference_site": hex(literal_site),
                        "get_item_site": hex(get_site),
                        "key": key,
                    }
                    for key, (literal_site, get_site) in input_sites.items()
                },
                "output": {
                    "key": "waimenmax",
                    "key_reference_site": "0xbd474c",
                    "setter_site": "0xbd479c",
                    "setter_target": "0xb3c924",
                },
                "houselvup_factor_load_sites": ["0xbd46f8", "0xbd4728", "0xbd475c", "0xbd4774"],
                "houselvup_value": house_level_value["candidate_native_value"],
                "arithmetic_instructions": {
                    hex(address): {
                        "isil": cap_arithmetic[address],
                        "raw_word": hex(u32(binary, file_offset_for_va(segments, address, 4))),
                    }
                    for address in cap_arithmetic
                },
                "stored_cap_formula": "10 + 2*work0lv*30 + work2lv*30 + work5lv*30 + work6lv*30",
                "help_text_formula": "10 + work0lv*30 + work2lv*30 + work5lv*30 + work6lv*30",
                "observed_discrepancy": "The original tooltip lists the work0lv term once; cwaimen's integer-map calculation doubles that term.",
            },
            {
                "method": "root.ctoday()",
                "entry": hex(CTODAY_START),
                "end_exclusive": hex(CTODAY_END),
                "slice_bytes": len(ctoday_raw),
                "slice_sha256": digest_bytes(ctoday_raw),
                "rea_evidence_id": ctoday_rea["evidence_id"],
                "provider": ctoday_rea["provider"],
                "rea_body": ctoday_rea_result["procedure"]["body"],
                "cfg_block_count": len(ctoday_blocks),
                "callsites": {
                    name: {
                        "site": hex(site),
                        "target": hex(target),
                        "cfg_block": hex(cwaimen_block if name == "cwaimen" else adday_blocks[name]),
                    }
                    for name, (site, target) in call_sites.items()
                },
                "cwaimen_dominates_adday": {
                    name: cfg_dominates(ctoday_blocks, CTODAY_START, cwaimen_block, block)
                    for name, block in adday_blocks.items()
                },
            },
        ],
        "limitations": [
            "This is static shipped-binary and CFG evidence; it does not observe an original-app click replay.",
            "REA/Ghidra recovered a non-contiguous 10,536-byte ctoday body from the 12,168-byte Cpp2IL method span; CFG dominance applies to that recovered body, while the full-span call opcodes are separately hash-pinned.",
            "The prototype stores a JavaScript Number only when the exact native Int64 result is safe to represent; otherwise it preserves the imported cap and reports unknown.",
        ],
    }
    CAPACITY_REA_OUTPUT.write_text(json.dumps(capacity_evidence, ensure_ascii=False, indent=2) + "\n")

    report = {
        "status": "PASS_HASH_PINNED_FUNDED_MAIN_PEAK_UPGRADE_CALLBACK",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": digest_bytes(binary),
            "metadata_sha256": digest_bytes(metadata),
        },
        "source_hashes": {
            "cpp2il_root": digest(ROOT_DUMP),
            "cpp2il_callback_owner": digest(CALLBACK_DUMP),
            "native_callback_bytes": digest_bytes(callback_bytes),
            "native_cwaimen_bytes": digest_bytes(cwaimen_raw),
            "native_ctoday_bytes": digest_bytes(ctoday_raw),
            "rea_result": digest(REA_EVIDENCE),
            "rea_cwaimen_bundle": digest(REA_CWAIMEN_BUNDLE),
            "rea_ctoday_bundle": digest(REA_CTODAY_BUNDLE),
            "native_capacity_derived_evidence": digest(CAPACITY_REA_OUTPUT),
            "native_overview_help_analysis": digest(OVERVIEW_HELP),
            "native_home_page_dynamic_values_analysis": digest(HOME_DYNAMIC_VALUES),
            "dns_housecost_bytes": digest_bytes(binary[file_offset_for_va(segments, work_controls.HOUSECOST_START, work_controls.HOUSECOST_END - work_controls.HOUSECOST_START):file_offset_for_va(segments, work_controls.HOUSECOST_START, work_controls.HOUSECOST_END - work_controls.HOUSECOST_START) + work_controls.HOUSECOST_END - work_controls.HOUSECOST_START]),
        },
        "callback": {
            "signature": callback_sig.removeprefix("Method: "),
            "entry_va": hex(CALLBACK_START),
            "end_exclusive_va": hex(CALLBACK_END),
            "byte_length": len(callback_bytes),
            "direct_call_count": len(direct_calls),
            "direct_call_target_counts": {name: count for name, count in target_counts.items()},
            "tail_branch_counts": {"root.set_money": 1, "root.showhouselv": 1},
            "ui_button_field": "a3 (Button at closure offset +0x30); callback sets its Selectable.interactable false before checking funds",
        },
        "transaction": {
            "level_key": "work0lv",
            "level_key_basis": "The callback increments its captured level key and tail-calls root.showhouselv(0); the page-0 level reader constructs work{num}lv, and page 0 is localized as 主峰.",
            "balance_key": "money",
            "price": "dns.housecost(current work0lv)",
            "price_formula": "negative level returns 50; otherwise start at 50 and repeat double(value × 1.4) then truncate toward zero min(level, 100)+1 times",
            "funding_guard": "root.get_money() >= double(housecost(work0lv))",
            "normal_branch": "dns.housecost(10)=2000 > 299 for build 1.368.4; the normal branch subtracts the current price, writes money, writes work0lv+1, then refreshes showhouselv(0)",
            "insufficient_funds": "The callback returns without writing money or work0lv.",
            "refreshed_page": 0,
        },
        "capacity_projection": {
            "status": "PASS_HASH_PINNED_NATIVE_WAIMENMAX_CAP_FORMULA_AND_CTODAY_ORDER",
            "source_method": waimenmax_template["method"],
            "source_key": waimenmax_template["help_key"],
            "formula": "base 10 + 2 × work0lv × 30 + work2lv × 30 + work5lv × 30 + work6lv × 30",
            "help_text_formula": "base 10 + work0lv × 30 + work2lv × 30 + work5lv × 30 + work6lv × 30",
            "per_level": house_level_value["candidate_native_value"],
            "actual_work0lv_capacity_per_level": 60,
            "work0lv_cap_input_site": "0xbd46ac",
            "work0lv_help_input_site": "0xbd48ac",
            "prototype_display": "Show the actual saved cap contribution from work0lv; one funded upgrade changes that term by 60. Preserve the original tooltip's displayed 30 term and disclose the mismatch.",
            "direct_callback_boundary": "The pinned upgrade callback writes money and work0lv only; it does not write the separate saved ints.waimenmax cap.",
            "refresh_boundary": "root.ctoday contains a direct root.cwaimen call before both direct root.adday call sites; each adday site is dominated by cwaimen's block in REA's recovered CFG body.",
            "runtime_cap_update": "STATICALLY ESTABLISHED; cwaimen writes ints.waimenmax on each ctoday path before adday. Runtime click replay and disk-save timing remain unobserved.",
            "tooltip_vs_cap": "The original tooltip says +30 per work0lv level; the saved cap calculation uses +60 per work0lv level.",
            "rea_evidence": "research/evidence/native-main-peak-capacity-rea-evidence.json",
            "evidence": ["research/evidence/native-overview-help-analysis.json", "research/evidence/native-home-page-dynamic-values-analysis.json", "research/evidence/native-main-peak-capacity-rea-evidence.json"],
        },
        "validation": {
            "rea_evidence_id": rea["evidence_id"],
            "cwaimen_rea_evidence_id": cwaimen_rea["evidence_id"],
            "ctoday_rea_evidence_id": ctoday_rea["evidence_id"],
            "ghidra_provider": rea["provider"],
            "housecost_10": housecost_ten,
        },
        "limitations": [
            "This is static ARM64/Cpp2IL plus focused REA/Ghidra evidence; no original-app click replay was performed.",
            "The callback changes the in-memory native maps; disk-save timing remains governed by the separately analyzed save loop and was not observed in this interaction.",
            "The original waimenmax tooltip lists +30 per work0lv level, while the native cwaimen cap writer computes +60; the source discrepancy is preserved in the prototype UI.",
            "REA/Ghidra's recovered ctoday CFG body is non-contiguous and omits some bytes from the Cpp2IL method span; the call-order dominance claim is scoped to the recovered body.",
            "The low-price housecost(10) <= 299 alternate branch is not selected by this shipped build.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("PASS: the main-peak callback checks money, increments work0lv, and refreshes showhouselv(0)")
    print("PASS: cwaimen writes waimenmax with a doubled main-peak term; ctoday CFG places cwaimen before both adday sites")
    print(f"PASS: wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
