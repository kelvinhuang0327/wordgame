#!/usr/bin/env python3
"""Pin direct ARM64 call sites to root.retarspeed in the original Unity binary."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

from extract_static_game_data import EXPECTED_UNITY_SHA256, sign_extend


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
OUTPUT = PROJECT / "research/evidence/native-work-retarspeed-callers.json"
ISIL_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
RETARSPEED = 0x00BAFACC
EXPECTED_CALLERS = [0x00BA089C, 0x00BADEF0, 0x00BAE014, 0x00BB0E78, 0x00BB27B4, 0x00BB3074]
EXPECTED_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
CPP2IL_VERSION = "2022.1.0-pre-release.21"
CPP2IL_SHA256 = "6670ddb93f28d4e7f329251d2597d2abbc6ba23e46382f7ca7b5e437ec93606a"
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")

EXPECTED_MANAGED_CALLERS = {
    "flashworknum": {
        "signature": "System.Void flashworknum(System.Int32 num)",
        "entry": 0x00B9FD10,
        "call_sites": [0x00BA089C],
    },
    "showworktar": {
        "signature": "System.Void showworktar(System.Int32 num, System.Int32 tar)",
        "entry": 0x00BAD054,
        "call_sites": [0x00BADEF0, 0x00BAE014],
    },
    "changeworktar": {
        "signature": "System.Void changeworktar(System.Int32 num, System.Int32 tar)",
        "entry": 0x00BB057C,
        "call_sites": [0x00BB0E78, 0x00BB27B4, 0x00BB3074],
    },
}

UPDATE_RANGES = [
    {"method": "root.cw3speed", "start": 0x00BD31D4, "end_inclusive": 0x00BD3553,
     "evidence_id": "ev_1776bb01dc051025be0afce03e77ae72771aad35d26548952c15b3f1d4ef536a"},
    {"method": "root.cw4speed", "start": 0x00BD3554, "end_inclusive": 0x00BD38D3,
     "evidence_id": "ev_1940db17e9aaf641dea9ff05405024162ffe8921b02b54690a45fa7f0d49c07e"},
    {"method": "root.cw5speed", "start": 0x00BD38D4, "end_inclusive": 0x00BD3DFB,
     "evidence_id": "ev_f184b0b920fb02fb4ce095210d5be81c8d5779673d50d9162098501840523aa0"},
    {"method": "root.cwtime", "start": 0x00BDAE18, "end_inclusive": 0x00BDC9AF,
     "evidence_id": "ev_7236749af0f96704678f83de9817bb0b2f48ec7110fda8b35df2e694aab8c21d"},
]


def parse_instruction_sections(binary: bytes) -> list[dict[str, int | str]]:
    magic, _, _, _, command_count, _, _, _ = struct.unpack_from("<IiiIIIII", binary, 0)
    if magic != 0xFEEDFACF:
        raise ValueError(f"expected little-endian Mach-O 64, got {magic:#x}")
    sections: list[dict[str, int | str]] = []
    cursor = 32
    for _ in range(command_count):
        command, command_size = struct.unpack_from("<II", binary, cursor)
        if command == 0x19:  # LC_SEGMENT_64
            nsects = struct.unpack_from("<I", binary, cursor + 64)[0]
            section_cursor = cursor + 72
            for _ in range(nsects):
                section_name = binary[section_cursor:section_cursor + 16].split(b"\0", 1)[0].decode()
                segment_name = binary[section_cursor + 16:section_cursor + 32].split(b"\0", 1)[0].decode()
                address, size = struct.unpack_from("<QQ", binary, section_cursor + 32)
                file_offset, flags = struct.unpack_from("<II", binary, section_cursor + 48)[0], struct.unpack_from("<I", binary, section_cursor + 64)[0]
                if flags & 0x80000400 and size:
                    if file_offset + size > len(binary):
                        raise ValueError(f"section {segment_name},{section_name} exceeds the source file")
                    sections.append({
                        "segment": segment_name,
                        "section": section_name,
                        "address": address,
                        "size": size,
                        "file_offset": file_offset,
                        "flags": flags,
                    })
                section_cursor += 80
        cursor += command_size
    return sections


def find_direct_bl(binary: bytes, sections: list[dict[str, int | str]], target: int) -> list[int]:
    matches: list[int] = []
    for section in sections:
        address = int(section["address"])
        size = int(section["size"])
        file_offset = int(section["file_offset"])
        start = address + ((-address) & 3)
        for pc in range(start, address + size - 3, 4):
            word = struct.unpack_from("<I", binary, file_offset + pc - address)[0]
            if word & 0xFC000000 != 0x94000000:  # AArch64 BL immediate
                continue
            if pc + (sign_extend(word & 0x03FFFFFF, 26) << 2) == target:
                matches.append(pc)
    return matches


def parse_managed_caller_mapping(isil_text: str) -> dict[str, dict[str, int | list[int] | str]]:
    lines = isil_text.splitlines()
    mapped: dict[str, dict[str, int | list[int] | str]] = {}
    for name, expected in EXPECTED_MANAGED_CALLERS.items():
        header = f"Method: {expected['signature']}"
        starts = [index for index, line in enumerate(lines) if line == header]
        if len(starts) != 1:
            raise ValueError(f"expected one Cpp2IL ISIL header for {header!r}, found {len(starts)}")
        start = starts[0]
        end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith("Method: ")), len(lines))
        body = lines[start:end]
        if "Disassembly:" not in body:
            raise ValueError(f"Cpp2IL ISIL section for {name} has no ARM64 disassembly")

        instruction_addresses = []
        call_sites = []
        for line in body:
            instruction = re.match(r"\s*0x([0-9A-Fa-f]+)\s+([A-Za-z][A-Za-z0-9.]*)\b(?:\s+0x([0-9A-Fa-f]+))?", line)
            if not instruction:
                continue
            address = int(instruction.group(1), 16)
            instruction_addresses.append(address)
            if instruction.group(2).upper() == "BL" and instruction.group(3):
                if int(instruction.group(3), 16) == RETARSPEED:
                    call_sites.append(address)

        if not instruction_addresses or instruction_addresses[0] != int(expected["entry"]):
            actual = hex(instruction_addresses[0]) if instruction_addresses else "none"
            raise ValueError(f"unexpected {name} entry in Cpp2IL ISIL: {actual}")
        expected_sites = list(expected["call_sites"])
        if call_sites != expected_sites:
            raise ValueError(
                f"unexpected {name} root.retarspeed calls: {[hex(site) for site in call_sites]}"
            )
        mapped[name] = {
            "signature": str(expected["signature"]),
            "entry_address": instruction_addresses[0],
            "call_sites": call_sites,
        }

    mapped_sites = sorted(site for method in mapped.values() for site in method["call_sites"])
    if mapped_sites != EXPECTED_CALLERS:
        raise ValueError(f"managed mapping does not account for all direct callers: {mapped_sites!r}")
    return mapped


def main() -> None:
    binary = UNITY.read_bytes()
    digest = hashlib.sha256(binary).hexdigest()
    if digest != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework digest does not match the analyzed 1.368 build")
    sections = parse_instruction_sections(binary)
    callers = find_direct_bl(binary, sections, RETARSPEED)
    if callers != EXPECTED_CALLERS:
        raise ValueError(f"unexpected root.retarspeed BL sites: {[hex(x) for x in callers]}")

    isil_bytes = ISIL_DUMP.read_bytes()
    isil_digest = hashlib.sha256(isil_bytes).hexdigest()
    if isil_digest != EXPECTED_ISIL_SHA256:
        raise ValueError(f"Cpp2IL ISIL digest changed: {isil_digest}")
    managed_mapping = parse_managed_caller_mapping(isil_bytes.decode("utf-8"))
    call_site_methods = {
        site: name
        for name, method in managed_mapping.items()
        for site in method["call_sites"]
    }
    metadata_digest = hashlib.sha256(METADATA.read_bytes()).hexdigest()

    update_results = []
    for method in UPDATE_RANGES:
        start, end = int(method["start"]), int(method["end_inclusive"])
        sites = [address for address in callers if start <= address <= end]
        if sites:
            raise ValueError(f"root.retarspeed has a direct call inside {method['method']}: {sites!r}")
        update_results.append({
            "method": method["method"],
            "body_range": {"start": hex(start), "end_inclusive": hex(end)},
            "rea_function_evidence_id": method["evidence_id"],
            "direct_retarspeed_call_sites": [],
        })

    result = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "path": str(UNITY),
            "unityframework_sha256": digest,
        },
        "analysis": {
            "method": "Static scan of every file-backed Mach-O section marked as containing instructions; decode AArch64 BL immediate targets.",
            "architecture": "arm64",
            "sections_scanned": [
                {"segment": item["segment"], "section": item["section"],
                 "start": hex(int(item["address"])),
                 "end_exclusive": hex(int(item["address"]) + int(item["size"])),
                 "flags": hex(int(item["flags"]))}
                for item in sections
            ],
            "script": "scripts/decode_native_retarspeed_xrefs.py",
            "managed_method_mapping": {
                "source": str(ISIL_DUMP.relative_to(PROJECT)),
                "source_sha256": isil_digest,
                "tool": {
                    "name": "Cpp2IL",
                    "version": CPP2IL_VERSION,
                    "executable_sha256": CPP2IL_SHA256,
                },
                "metadata_sha256": metadata_digest,
                "methods": {
                    name: {
                        "signature": method["signature"],
                        "entry_address": hex(int(method["entry_address"])),
                        "call_sites": [hex(int(site)) for site in method["call_sites"]],
                    }
                    for name, method in managed_mapping.items()
                },
            },
            "limitations": [
                "This scan observes direct BL instructions only; it does not resolve BLR, computed dispatch, or shared-data influence.",
                "Managed names are assigned by a hash-pinned Cpp2IL ISIL listing; this is derived static evidence, not original source code.",
                "Absence of a direct call from the listed work-update functions narrows, but does not prove away, indirect or shared-state effects on settlement.",
                "No original app execution or controlled input/output observation was performed.",
            ],
        },
        "method_entries": {
            "root.retarspeed": {"address": hex(RETARSPEED), "rea_evidence_id": "ev_2b28319787809316de235636f2b4e8315743d023a2db7f4a5ef96d60b3412d65"},
            "work_update_path": ["root.cw3speed", "root.cw4speed", "root.cw5speed", "root.cw6speed", "root.cwtime"],
        },
        "direct_call_sites": [
            {"address": hex(address), "instruction": "BL root.retarspeed", "managed_method": call_site_methods[address]}
            for address in callers
        ],
        "managed_callers": {
            name: {
                "signature": method["signature"],
                "entry_address": hex(int(method["entry_address"])),
                "direct_call_sites": [hex(int(site)) for site in method["call_sites"]],
            }
            for name, method in managed_mapping.items()
        },
        "work_update_body_checks": update_results,
        "conclusion": {
            "direct_callers_found": len(callers),
            "direct_calls_from_confirmed_work_update_bodies": 0,
            "settlement_linkage": "no direct call edge in the covered work-update bodies; indirect/shared-state influence remains unresolved",
        },
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f"Verified {len(callers)} direct root.retarspeed calls; none in {len(update_results)} covered work-update bodies.")
    print(f"Wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
