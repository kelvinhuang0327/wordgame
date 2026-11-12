#!/usr/bin/env python3
"""Audit dynamic help-value read sites against the shipped ARM64 image."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    file_offset_for_va,
    macho_segments,
)

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
WORK_LAYOUT = PROJECT / "research/evidence/native-work-field-layout.txt"
WORK_CONSTANTS = PROJECT / "research/evidence/native-work-global-constants-analysis.json"
WORK_COUNT_CONTROLS = PROJECT / "research/evidence/native-work-count-controls-analysis.json"
GUIDES = PROJECT / "research/evidence/native-home-page-guides-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-home-page-dynamic-values-analysis.json"

METHOD_NAME = "Method: System.Void showcrect1title()"
METHOD_START = 0x00B67DFC
METHOD_END = 0x00B68B48  # exclusive
EXPECTED_METHOD_BYTES_SHA256 = "9228a04a0930386817a1359762fb1411db954d27479dd44c68f04e6acbb2cc3b"
EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_METHOD_BODY_SHA256 = "d19dae61eddd48119733914d53ab6efaec9539346ffe631f8e4bdc36466741d5"
EXPECTED_DNS_CS_SHA256 = "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701"
EXPECTED_WORK_LAYOUT_SHA256 = "fcff908c006df0d1db27244d277715e08d26ed26c61597d2cd023d90eb10f695"
EXPECTED_WORK_CONSTANTS_SHA256 = "3ccb66d58d7682a1604f9261c98bcbc0d138be7da6647e21175968996dd86b57"
EXPECTED_WORK_COUNT_CONTROLS_SHA256 = "acf0f9b5d4e2b6af6a5df11ca79a683ae8e4756da4d755bf6c05f83aad9b77cc"

# Each site is a raw ARM64 `add x0, x8, #offset`, followed by a ToString call.
# X24 is an IL2CPP type-info slot; class+0xB8 yields its static-field block.
SITES = [
    {"page_index": 0, "fragment_index": 0, "address": 0x00B6851C, "offset": 0x2AC, "conversion": "single", "candidate_field": "work3_grass"},
    {"page_index": 0, "fragment_index": 1, "address": 0x00B68604, "offset": 0x2B0, "conversion": "single", "candidate_field": "work4_rock"},
    {"page_index": 0, "fragment_index": 2, "address": 0x00B686E4, "offset": 0x2A0, "conversion": "int32", "candidate_field": "houselvup"},
    {"page_index": 2, "fragment_index": 0, "address": 0x00B68184, "offset": 0x2A4, "conversion": "single", "candidate_field": "work2_money"},
    {"page_index": 2, "fragment_index": 1, "address": 0x00B681FC, "offset": 0x2A8, "conversion": "single", "candidate_field": "work2_people"},
    {"page_index": 5, "fragment_index": 0, "address": 0x00B687DC, "offset": 0x2B8, "conversion": "single", "candidate_field": "work5_grass"},
    {"page_index": 5, "fragment_index": 1, "address": 0x00B68898, "offset": 0x2B4, "conversion": "single", "candidate_field": "work5_drug"},
    {"page_index": 6, "fragment_index": 0, "address": 0x00B68304, "offset": 0x2C0, "conversion": "single", "candidate_field": "work6_rock"},
    {"page_index": 6, "fragment_index": 1, "address": 0x00B683C0, "offset": 0x2BC, "conversion": "single", "candidate_field": "work6_money"},
]

EXPECTED_RAW_ANCHORS = {
    0x00B68044: "ldr w8, [x19, #0x1f0]",
    0x00B68100: "cbz w8, 0xb684a4",
    0x00B68104: "cmp w8, #0x2",
    0x00B6827C: "cmp w8, #0x5",
    0x00B68284: "cmp w8, #0x6",
}
PAGE_BLOCK_RANGES = {
    0: (0x00B684A4, 0x00B68764),
    2: (0x00B6810C, 0x00B6827C),
    5: (0x00B68764, 0x00B68958),
    6: (0x00B6828C, 0x00B68440),
}
EXPECTED_CLASS_ACCESS = {
    0x00B67FF4: "adrp x24, 0x1e3a000",
    0x00B67FF8: "add x24, x24, #0xcb0",
    0x00B6800C: "ldr x0, [x24]",
    0x00B68010: "ldr w8, [x0, #0xe0]",
    0x00B68014: "cbnz w8, 0xb6801c",
    0x00B68028: "ldr x8, [x24]",
    0x00B6802C: "ldr x8, [x8, #0xb8]",
}
EXPECTED_DNS_INITIALIZER = {
    0x00B30EC4: "add x9, x8, #0x2a4",
    0x00B30EC8: "mov w10, #0x1e",
    0x00B30ED4: "dup.4s v0, w11",
    0x00B30ED8: "str w10, [x8, #0x2a0]",
    0x00B30EE4: "stp q0, q1, [x9]",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_disassembly(text: str) -> dict[int, dict[str, str]]:
    result = {}
    for line in text.splitlines():
        match = re.match(r"\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+)$", line, re.I)
        if match:
            address = int(match.group(1), 16)
            mnemonic = match.group(3).split(";", 1)[0].split("<", 1)[0].strip().lower()
            mnemonic = re.sub(r"\s+", " ", mnemonic)
            result[address] = {"word": match.group(2).lower(), "mnemonic": mnemonic}
    return result


def field_layout(text: str) -> dict[str, dict[str, str]]:
    result = {}
    for match in re.finditer(r"public static (float|int) (\w+); //Field offset: 0x([0-9A-Fa-f]+)", text):
        field_type, name, offset = match.groups()
        result[f"0x{int(offset, 16):X}"] = {"name": name, "type": field_type}
    return result


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    isil_bytes = ROOT_ISIL.read_bytes()
    dns_cs_bytes = DNS_CS.read_bytes()
    work_layout_bytes = WORK_LAYOUT.read_bytes()
    work_constants_bytes = WORK_CONSTANTS.read_bytes()
    work_count_controls_bytes = WORK_COUNT_CONTROLS.read_bytes()
    guides = json.loads(GUIDES.read_text(encoding="utf-8"))
    work_constants = json.loads(work_constants_bytes)
    work_count_controls = json.loads(work_count_controls_bytes)

    hashes = {
        "unityframework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil": sha256(isil_bytes),
        "dns_cs": sha256(dns_cs_bytes),
        "work_field_layout": sha256(work_layout_bytes),
        "work_constants_report": sha256(work_constants_bytes),
        "work_count_controls_report": sha256(work_count_controls_bytes),
    }
    expected_hashes = {
        "unityframework": EXPECTED_UNITY_SHA256,
        "global_metadata": EXPECTED_METADATA_SHA256,
        "root_isil": EXPECTED_ROOT_ISIL_SHA256,
        "dns_cs": EXPECTED_DNS_CS_SHA256,
        "work_field_layout": EXPECTED_WORK_LAYOUT_SHA256,
        "work_constants_report": EXPECTED_WORK_CONSTANTS_SHA256,
        "work_count_controls_report": EXPECTED_WORK_COUNT_CONTROLS_SHA256,
    }
    for name, expected in expected_hashes.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    isil = isil_bytes.decode("utf-8")
    begin = isil.find(METHOD_NAME)
    if begin < 0:
        raise ValueError("root.showcrect1title method is missing from the pinned Cpp2IL ISIL")
    end = isil.find("\nMethod: ", begin + len(METHOD_NAME))
    method = isil[begin:end if end >= 0 else None]
    method_body_hash = sha256(method.encode())
    if method_body_hash != EXPECTED_METHOD_BODY_SHA256:
        raise ValueError(f"method ISIL SHA-256 changed: {method_body_hash}")

    disassembled = subprocess.run(
        [
            "xcrun", "llvm-objdump", "--arch=arm64", "--disassemble",
            f"--start-address=0x{METHOD_START:x}",
            f"--stop-address=0x{METHOD_END:x}", str(UNITY),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    instructions = parse_disassembly(disassembled.stdout)
    expected_addresses = list(range(METHOD_START, METHOD_END, 4))
    if sorted(instructions) != expected_addresses:
        raise ValueError("llvm-objdump did not return a complete contiguous instruction window")

    segments = macho_segments(binary)
    file_offset = file_offset_for_va(segments, METHOD_START, METHOD_END - METHOD_START)
    method_bytes = binary[file_offset:file_offset + METHOD_END - METHOD_START]
    if len(method_bytes) != METHOD_END - METHOD_START:
        raise ValueError("native function byte range is truncated")
    if sha256(method_bytes) != EXPECTED_METHOD_BYTES_SHA256:
        raise ValueError(f"raw native method bytes changed: {sha256(method_bytes)}")
    decoded_bytes = b"".join(int(instructions[a]["word"], 16).to_bytes(4, "little") for a in expected_addresses)
    if decoded_bytes != method_bytes:
        raise ValueError("llvm-objdump instruction words do not round-trip to the pinned Mach-O bytes")

    for address, expected in EXPECTED_RAW_ANCHORS.items():
        actual = instructions.get(address, {}).get("mnemonic")
        if actual != expected:
            raise ValueError(f"native branch anchor {address:#x}: expected {expected!r}, got {actual!r}")

    for address, expected in EXPECTED_CLASS_ACCESS.items():
        actual = instructions.get(address, {}).get("mnemonic")
        if actual != expected:
            raise ValueError(f"static-field access anchor {address:#x}: expected {expected!r}, got {actual!r}")

    initializer_disassembly = subprocess.run(
        [
            "xcrun", "llvm-objdump", "--arch=arm64", "--disassemble",
            "--start-address=0x00B30EC4", "--stop-address=0x00B30EE8", str(UNITY),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    initializer_instructions = parse_disassembly(initializer_disassembly.stdout)
    for address, expected in EXPECTED_DNS_INITIALIZER.items():
        actual = initializer_instructions.get(address, {}).get("mnemonic")
        if actual != expected:
            raise ValueError(f"dns initializer anchor {address:#x}: expected {expected!r}, got {actual!r}")
    if sorted(initializer_instructions) != list(range(0x00B30EC4, 0x00B30EE8, 4)):
        raise ValueError("dns initializer instruction window is incomplete")

    layout = field_layout(dns_cs_bytes.decode("utf-8"))
    rate_values = {field["name"]: field.get("native_value") for field in work_constants.get("fields", [])}
    for site in SITES:
        address = site["address"]
        block_start, block_end = PAGE_BLOCK_RANGES[site["page_index"]]
        if not block_start <= address < block_end:
            raise ValueError(f"dynamic site {address:#x} falls outside page {site['page_index']} branch block")
        expected_add = f"add x0, x8, #0x{site['offset']:x}"
        expected_to_string = "bl 0xf5955c" if site["conversion"] == "int32" else "bl 0xf72624"
        if instructions[address]["mnemonic"] != expected_add:
            raise ValueError(f"dynamic site {address:#x} add mismatch: {instructions[address]['mnemonic']}")
        if instructions[address - 4]["mnemonic"] != "ldr x8, [x8, #0xb8]":
            raise ValueError(f"dynamic site {address:#x} base field load changed")
        if instructions[address - 8]["mnemonic"] != "ldr x8, [x24]":
            raise ValueError(f"dynamic site {address:#x} singleton load changed")
        if not instructions[address + 8]["mnemonic"].startswith(expected_to_string):
            raise ValueError(f"dynamic site {address:#x} conversion call changed")
        key = f"0x{site['offset']:X}"
        candidate = layout.get(key)
        if candidate is None or candidate["name"] != site["candidate_field"]:
            raise ValueError(f"candidate field offset mismatch at {key}: {candidate}")
        site["address"] = hex(address)
        site["read_offset"] = key
        site["raw_mnemonic"] = instructions[address]["mnemonic"]
        site["base_loads"] = [instructions[address - 8]["mnemonic"], instructions[address - 4]["mnemonic"]]
        site["conversion_call_target"] = instructions[address + 8]["mnemonic"].split()[1]
        site["candidate_field_type"] = candidate["type"]
        site["candidate_native_value"] = (
            work_count_controls["capacity_gate"]["per_category_limit"]["initialized_value"]
            if candidate["name"] == "houselvup"
            else rate_values.get(candidate["name"])
        )
        if site["candidate_native_value"] is None:
            raise ValueError(f"no pinned native initializer value for {candidate['name']}")
        site["field_match_confidence"] = "resolved-dns-static-field"

    result = {
        "status": "PASS_DYNAMIC_HELP_FIELDS_AND_VALUES_RESOLVED",
        "target": guides["target"],
        "method": {
            "name": "root.showcrect1title",
            "entry": hex(METHOD_START),
            "end_exclusive": hex(METHOD_END),
            "isil_body_sha256": method_body_hash,
            "unityframework_file_offset": hex(file_offset),
            "native_body_byte_length": len(method_bytes),
            "native_body_sha256": sha256(method_bytes),
            "raw_disassembler": "xcrun llvm-objdump --arch=arm64",
            "instruction_window_complete": True,
            "control_flow_anchors": {hex(k): v for k, v in EXPECTED_RAW_ANCHORS.items()},
            "page_branch_blocks": {str(index): [hex(start), hex(end)] for index, (start, end) in PAGE_BLOCK_RANGES.items()},
            "static_field_access_anchors": {hex(k): v for k, v in EXPECTED_CLASS_ACCESS.items()},
        },
        "dynamic_sites": SITES,
        "base_resolution": {
            "status": "RESOLVED_DNS_STATIC_FIELDS",
            "native_access_path": "X24 type-info slot -> Il2CppClass -> static_fields at +0xB8 -> field offset -> numeric ToString",
            "type_info_evidence": "The native method reads the class pointer through X24, checks its +0xE0 initialization state, then reloads the same type-info slot and follows +0xB8 before every dynamic field read.",
            "candidate_field_offsets": "All nine read offsets match dns.houselvup and dns.work2/work3/work4/work5/work6 declarations and types. The contiguous static field layout also includes dns.normalizedPosition1 at 0x148/0x14C, read through the same +0xB8 static-field block earlier in this method.",
            "initializer_evidence": "The shipped dns..cctor instruction window initializes houselvup to 30 at 0x2A0 and initializes the adjacent rate fields at 0x2A4–0x2C0. The eight float values are independently recorded in the hash-pinned dns initializer analysis.",
            "replica_action": "Render all nine verified numeric inserts from the pinned dns static-field values.",
        },
        "source_hashes": hashes,
        "limitations": [
            "The native values and field identities are derived from the shipped ARM64 binary and generated dns layout; no controlled original-app runtime capture was available.",
            "The prototype renders the confirmed numeric values with JavaScript decimal formatting; culture-specific differences in the original Single.ToString output were not runtime-compared.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "status": result["status"],
        "native_body_sha256": result["method"]["native_body_sha256"],
        "sites": len(result["dynamic_sites"]),
        "base_resolution": result["base_resolution"]["status"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
