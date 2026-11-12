#!/usr/bin/env python3
"""Scan shipped UnityFramework code for dns field accesses and same-offset collisions."""

from __future__ import annotations

import bisect
import hashlib
import json
import struct
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
OUTPUT = PROJECT / "research/evidence/native-dns-static-typeinfo-scan.json"

EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_FUNCTION_STARTS_SHA256 = "69a79cf0da9f4b1d3b0514908542936e1d05d957dee22b515a41a6363f647494"
EXPECTED_FUNCTION_START_COUNT = 104382
DNS_TYPEINFO_GLOBAL = 0x01E3ACB0
DNS_TYPEINFO_PAGE = DNS_TYPEINFO_GLOBAL & ~0xFFF
DNS_TYPEINFO_LOW12 = DNS_TYPEINFO_GLOBAL & 0xFFF


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_macho(binary: bytes) -> tuple[list[dict], bytes, int]:
    magic = struct.unpack_from("<I", binary, 0)[0]
    if magic != 0xFEEDFACF:
        raise ValueError(f"Expected little-endian Mach-O 64, got {magic:#x}")
    command_count = struct.unpack_from("<I", binary, 16)[0]
    cursor = 32
    executable_sections: list[dict] = []
    function_starts_data: bytes | None = None
    text_image_base: int | None = None

    for _ in range(command_count):
        command, command_size = struct.unpack_from("<II", binary, cursor)
        if command == 0x19:  # LC_SEGMENT_64
            segment_name = binary[cursor + 8 : cursor + 24].split(b"\0", 1)[0].decode()
            segment_vmaddr = struct.unpack_from("<Q", binary, cursor + 24)[0]
            section_count = struct.unpack_from("<I", binary, cursor + 64)[0]
            if segment_name == "__TEXT":
                text_image_base = segment_vmaddr

            section_cursor = cursor + 72
            for _section_index in range(section_count):
                section_name = binary[section_cursor : section_cursor + 16].split(b"\0", 1)[0].decode()
                section_segment = binary[section_cursor + 16 : section_cursor + 32].split(b"\0", 1)[0].decode()
                address, size = struct.unpack_from("<QQ", binary, section_cursor + 32)
                file_offset = struct.unpack_from("<I", binary, section_cursor + 48)[0]
                flags = struct.unpack_from("<I", binary, section_cursor + 64)[0]
                if section_segment == "__TEXT" and flags & 0x80000000:
                    if size % 4:
                        raise ValueError(f"Instruction section {section_name} has non-word size {size:#x}")
                    executable_sections.append(
                        {
                            "name": section_name,
                            "address": address,
                            "size": size,
                            "file_offset": file_offset,
                            "flags": flags,
                        }
                    )
                section_cursor += 80
        elif command == 0x26:  # LC_FUNCTION_STARTS
            data_offset, data_size = struct.unpack_from("<II", binary, cursor + 8)
            function_starts_data = binary[data_offset : data_offset + data_size]
        cursor += command_size

    if text_image_base is None or function_starts_data is None or not executable_sections:
        raise ValueError("Mach-O is missing __TEXT executable sections or LC_FUNCTION_STARTS")
    executable_sections.sort(key=lambda section: section["address"])
    return executable_sections, function_starts_data, text_image_base


def decode_function_starts(data: bytes, image_base: int) -> list[int]:
    starts: list[int] = []
    cumulative = image_base
    cursor = 0
    terminated = False
    while cursor < len(data):
        value = 0
        shift = 0
        while True:
            if cursor >= len(data) or shift > 63:
                raise ValueError("Malformed LC_FUNCTION_STARTS ULEB128 stream")
            byte = data[cursor]
            cursor += 1
            value |= (byte & 0x7F) << shift
            if byte & 0x80 == 0:
                break
            shift += 7
        if value == 0:
            terminated = True
            break
        cumulative += value
        starts.append(cumulative)
    if not terminated or starts != sorted(set(starts)):
        raise ValueError("LC_FUNCTION_STARTS is unterminated, duplicated, or unsorted")
    return starts


def function_start_for(starts: list[int], address: int) -> int | None:
    index = bisect.bisect_right(starts, address) - 1
    return starts[index] if index >= 0 else None


def decode_adrp(word: int, pc: int) -> tuple[int, int] | None:
    if word & 0x9F000000 != 0x90000000:
        return None
    immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
    if immediate & (1 << 20):
        immediate -= 1 << 21
    return word & 31, (pc & ~0xFFF) + (immediate << 12)


def decode_add_x_immediate(word: int) -> tuple[int, int, int] | None:
    if word & 0xFFC00000 != 0x91000000:
        return None
    shift = 12 if (word >> 22) & 1 else 0
    return word & 31, (word >> 5) & 31, ((word >> 10) & 0xFFF) << shift


def decode_memory_immediate(word: int) -> tuple[str, int, int, int] | None:
    opcode = word & 0xFFC00000
    variants = {
        0xF9400000: ("LDRX", 8),
        0xF9000000: ("STRX", 8),
        0xB9400000: ("LDRW", 4),
        0xB9000000: ("STRW", 4),
    }
    variant = variants.get(opcode)
    if variant is None:
        return None
    kind, scale = variant
    return kind, word & 31, (word >> 5) & 31, ((word >> 10) & 0xFFF) * scale


def decode_indirect_branch(word: int) -> tuple[str, int] | None:
    opcode = word & 0xFFFFFC1F
    if opcode == 0xD63F0000:
        return "BLR", (word >> 5) & 31
    if opcode == 0xD61F0000:
        return "BR", (word >> 5) & 31
    return None


def instruction_word(binary: bytes, sections: list[dict], address: int) -> int:
    for section in sections:
        start = section["address"]
        end = start + section["size"]
        if start <= address <= end - 4:
            file_offset = section["file_offset"] + address - start
            return struct.unpack_from("<I", binary, file_offset)[0]
    raise ValueError(f"Address {address:#x} is outside a file-backed executable section")


def collect_typeinfo_pairs(binary: bytes, sections: list[dict]) -> tuple[list[int], dict[int, list[int]], dict[str, list[int]]]:
    pair_addresses: list[int] = []
    pairs_by_section: dict[str, list[int]] = defaultdict(list)
    section_words: dict[str, list[int]] = {}

    for section in sections:
        words = list(
            struct.unpack_from(
                f"<{section['size'] // 4}I",
                binary,
                section["file_offset"],
            )
        )
        section_words[section["name"]] = words
        for index, word in enumerate(words):
            adrp = decode_adrp(word, section["address"] + index * 4)
            if not adrp or adrp[1] != DNS_TYPEINFO_PAGE:
                continue
            register = adrp[0]
            for next_index in range(index + 1, min(index + 4, len(words))):
                if decode_add_x_immediate(words[next_index]) == (register, register, DNS_TYPEINFO_LOW12):
                    address = section["address"] + index * 4
                    pair_addresses.append(address)
                    pairs_by_section[section["name"]].append(address)
                    break

    return pair_addresses, pairs_by_section, section_words


def main() -> None:
    binary = UNITY.read_bytes()
    binary_digest = sha256(binary)
    if binary_digest != EXPECTED_UNITY_SHA256:
        raise ValueError(f"Installed UnityFramework identity changed: {binary_digest}")

    sections, function_starts_data, image_base = parse_macho(binary)
    function_starts = decode_function_starts(function_starts_data, image_base)
    function_starts_digest = sha256(function_starts_data)
    if len(function_starts) != EXPECTED_FUNCTION_START_COUNT:
        raise ValueError(f"Function start count changed: {len(function_starts)}")
    if function_starts_digest != EXPECTED_FUNCTION_STARTS_SHA256:
        raise ValueError(f"LC_FUNCTION_STARTS digest changed: {function_starts_digest}")

    pairs, pairs_by_section, section_words = collect_typeinfo_pairs(binary, sections)
    pair_functions: dict[int, list[int]] = defaultdict(list)
    for address in pairs:
        function_start = function_start_for(function_starts, address)
        if function_start is None:
            raise ValueError(f"No LC_FUNCTION_STARTS entry covers TypeInfo reference {address:#x}")
        pair_functions[function_start].append(address)

    ops_by_function: dict[int, list[dict]] = defaultdict(list)
    all_offset_counts: dict[int, Counter] = defaultdict(Counter)
    section_by_name = {section["name"]: section for section in sections}
    for section in sections:
        words = section_words[section["name"]]
        for index, word in enumerate(words):
            decoded = decode_memory_immediate(word)
            if not decoded:
                continue
            kind, destination, base_register, offset = decoded
            if offset not in (0x328, 0xBC, 0xB8, 0x2E0):
                continue
            address = section["address"] + index * 4
            function_start = function_start_for(function_starts, address)
            record = {
                "address": address,
                "section": section["name"],
                "instruction_index": index,
                "function_start": function_start,
                "kind": kind,
                "destination_register": destination,
                "base_register": base_register,
                "offset": offset,
                "raw_word": word,
            }
            all_offset_counts[offset][kind] += 1
            if function_start in pair_functions:
                ops_by_function[function_start].append(record)

    il2cpp_section = next((section for section in sections if section["name"] == "il2cpp"), None)
    if il2cpp_section is None:
        raise ValueError("The expected __TEXT,il2cpp section is missing")

    il2cpp_words = section_words[il2cpp_section["name"]]
    il2cpp_offset_328_loads = []
    for index, word in enumerate(il2cpp_words):
        decoded = decode_memory_immediate(word)
        if decoded is None or decoded[0] != "LDRX" or decoded[3] != 0x328:
            continue
        kind, destination, base_register, offset = decoded
        address = il2cpp_section["address"] + index * 4
        function_start = function_start_for(function_starts, address)
        if function_start is None:
            raise ValueError(f"No LC_FUNCTION_STARTS entry covers +0x328 load {address:#x}")

        metadata_load = decode_memory_immediate(il2cpp_words[index + 1]) if index + 1 < len(il2cpp_words) else None
        branch = decode_indirect_branch(il2cpp_words[index + 2]) if index + 2 < len(il2cpp_words) else None
        is_virtual_dispatch = (
            metadata_load is not None
            and metadata_load[0] == "LDRX"
            and metadata_load[2] == base_register
            and metadata_load[3] == 0x330
            and branch is not None
            and branch[1] == destination
        )
        il2cpp_offset_328_loads.append(
            {
                "address": f"0x{address:08x}",
                "function_start": f"0x{function_start:08x}",
                "instruction": f"LDR X{destination}, [X{base_register} + 0x{offset:x}]",
                "base_register": f"X{base_register}",
                "destination_register": f"X{destination}",
                "raw_instruction_word": f"0x{word:08x}",
                "exact_virtual_dispatch_pattern": is_virtual_dispatch,
                "metadata_load": (
                    {
                        "address": f"0x{address + 4:08x}",
                        "instruction": f"LDR X{metadata_load[1]}, [X{metadata_load[2]} + 0x{metadata_load[3]:x}]",
                        "raw_instruction_word": f"0x{il2cpp_words[index + 1]:08x}",
                    }
                    if is_virtual_dispatch
                    else None
                ),
                "indirect_branch": (
                    {
                        "address": f"0x{address + 8:08x}",
                        "kind": branch[0],
                        "target_register": f"X{branch[1]}",
                        "raw_instruction_word": f"0x{il2cpp_words[index + 2]:08x}",
                    }
                    if is_virtual_dispatch
                    else None
                ),
            }
        )

    il2cpp_offset_328_function_starts = sorted(
        {row["function_start"] for row in il2cpp_offset_328_loads}
    )
    il2cpp_offset_328_dns_functions = sorted(
        {row["function_start"] for row in il2cpp_offset_328_loads}
        & {f"0x{address:08x}" for address in pair_functions}
    )
    virtual_dispatch_count = sum(row["exact_virtual_dispatch_pattern"] for row in il2cpp_offset_328_loads)
    if (
        len(il2cpp_offset_328_loads) != 272
        or len(il2cpp_offset_328_function_starts) != 193
        or il2cpp_offset_328_dns_functions
        or virtual_dispatch_count != 95
    ):
        raise ValueError(
            "The pinned __TEXT,il2cpp +0x328 census changed: "
            f"{len(il2cpp_offset_328_loads)} loads, {len(il2cpp_offset_328_function_starts)} functions, "
            f"{len(il2cpp_offset_328_dns_functions)} dns-TypeInfo functions, "
            f"{virtual_dispatch_count} exact virtual-dispatch patterns"
        )

    def prior_static_fields_loads(op: dict) -> list[int]:
        section = section_by_name[op["section"]]
        words = section_words[op["section"]]
        index = op["instruction_index"]
        start_index = max(0, index - 32)
        hits: list[int] = []
        for previous_index in range(start_index, index):
            previous_address = section["address"] + previous_index * 4
            if function_start_for(function_starts, previous_address) != op["function_start"]:
                continue
            previous = decode_memory_immediate(words[previous_index])
            if previous and previous[0] == "LDRX" and previous[1] == op["base_register"] and previous[3] == 0xB8:
                hits.append(previous_address)
        return hits

    relevant_accesses = []
    for function_start in sorted(ops_by_function):
        for op in sorted(ops_by_function[function_start], key=lambda row: row["address"]):
            if op["offset"] not in (0x328, 0xBC):
                continue
            destination_prefix = "W" if op["kind"].endswith("W") else "X"
            base_register = "SP" if op["base_register"] == 31 else f"X{op['base_register']}"
            relevant_accesses.append(
                {
                    "function_start": f"0x{function_start:08x}",
                    "address": f"0x{op['address']:08x}",
                    "section": op["section"],
                    "access_kind": op["kind"],
                    "field_offset": f"0x{op['offset']:x}",
                    "instruction": f"{op['kind'][:3]} {destination_prefix}{op['destination_register']}, [{base_register} + 0x{op['offset']:x}]",
                    "base_register_is_stack_pointer": op["base_register"] == 31,
                    "raw_instruction_word": f"0x{op['raw_word']:08x}",
                    "preceding_static_fields_loads": [
                        f"0x{address:08x}" for address in prior_static_fields_loads(op)
                    ],
                    "dns_typeinfo_pair_addresses_in_function": [
                        f"0x{address:08x}" for address in pair_functions[function_start]
                    ],
                }
            )

    equiptime_reads = [
        row for row in relevant_accesses
        if row["access_kind"] == "LDRX"
        and row["field_offset"] == "0x328"
        and not row["base_register_is_stack_pointer"]
    ]
    infopn_reads = [
        row for row in relevant_accesses
        if row["access_kind"] == "LDRW"
        and row["field_offset"] == "0xbc"
        and not row["base_register_is_stack_pointer"]
    ]
    if equiptime_reads or infopn_reads:
        raise ValueError(
            "A non-stack direct load exists at a candidate dns field offset; inspect it before updating the report."
        )

    # Calibrate the type-info and function-start decoding against a previously mapped dns.shop read.
    known_shop_pair = 0x00B62B20
    known_shop_function = function_start_for(function_starts, known_shop_pair)
    known_shop_load = decode_memory_immediate(instruction_word(binary, sections, 0x00B62C58))
    known_shop_static_fields = decode_memory_immediate(instruction_word(binary, sections, 0x00B62C54))
    if (
        known_shop_function != 0x00B628B0
        or known_shop_pair not in pairs
        or decode_add_x_immediate(instruction_word(binary, sections, 0x00B62B24)) != (24, 24, DNS_TYPEINFO_LOW12)
        or known_shop_static_fields != ("LDRX", 8, 0, 0xB8)
        or known_shop_load != ("LDRX", 8, 8, 0x2E0)
    ):
        raise ValueError("Known dns.shop direct-consumer calibration no longer matches the shipped binary")

    # The previously reported same-offset UI collision must remain a vtable call outside dns-TypeInfo methods.
    resizew_function = function_start_for(function_starts, 0x00BE6D84)
    resizew_load = decode_memory_immediate(instruction_word(binary, sections, 0x00BE6D84))
    if resizew_function in pair_functions or resizew_load != ("LDRX", 9, 8, 0x328):
        raise ValueError("The known +0x328 virtual-dispatch collision changed or now lies in a dns-TypeInfo function")

    equiptime_initializer = next(
        (row for row in relevant_accesses if row["address"].lower() == "0x00b31c8c"), None
    )
    infopn_initializer = next(
        (row for row in relevant_accesses if row["address"].lower() == "0x00b2ea7c"), None
    )
    if (
        equiptime_initializer is None
        or infopn_initializer is None
        or equiptime_initializer["instruction"] != "STR X19, [X8 + 0x328]"
        or infopn_initializer["instruction"] != "STR W9, [X8 + 0xbc]"
    ):
        raise ValueError("The dns static-field initializer anchors changed")

    code_section_summaries = []
    for section in sections:
        code_section_summaries.append(
            {
                "segment": "__TEXT",
                "section": section["name"],
                "virtual_address": f"0x{section['address']:08x}",
                "size_bytes": section["size"],
                "instruction_count": section["size"] // 4,
                "flags": f"0x{section['flags']:08x}",
                "dns_typeinfo_reference_pairs": len(pairs_by_section.get(section["name"], [])),
            }
        )

    report = {
        "status": "PASS_HASH_PINNED_DNS_STATIC_FIELD_DIRECT_ACCESS_SCAN",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_path": str(UNITY),
            "unityframework_sha256": binary_digest,
        },
        "method": {
            "scope": "All ARM64 instruction sections in the shipped UnityFramework Mach-O (__TEXT,__text; __TEXT,il2cpp; __TEXT,__stubs; __TEXT,__objc_stubs).",
            "typeinfo_reference": "ADRP page 0x1e3a000 plus same-register ADD #0xcb0, resolving the dns TypeInfo global 0x1e3acb0.",
            "function_boundaries": "Mach-O LC_FUNCTION_STARTS ULEB128 table; its complete bytes are hash-pinned and the known root.showshop0 function start matches LLDB's unnamed symbol address.",
            "field_access": "Direct unsigned-immediate LDR/STR X/W operands at dns field offsets +0x328 and +0xbc, grouped by the containing LC_FUNCTION_STARTS function. Stack-base X31 operands are kept separate.",
            "static_fields_anchor": "A direct candidate is tied to Il2CppClass.static_fields by a preceding LDR X at +0xb8 into the same base register; up to 32 instructions are reported.",
            "same_offset_census": "Separately enumerate every LDR X [base + 0x328] in __TEXT,il2cpp, regardless of dns TypeInfo references; only the exact adjacent +0x330 metadata-load plus BLR/BR pattern is classified as a virtual-dispatch candidate.",
        },
        "coverage": {
            "executable_text_sections": code_section_summaries,
            "lc_function_starts_count": len(function_starts),
            "lc_function_starts_sha256": function_starts_digest,
            "dns_typeinfo_global_va": f"0x{DNS_TYPEINFO_GLOBAL:08x}",
            "dns_typeinfo_adrp_add_pairs": len(pairs),
            "functions_referencing_dns_typeinfo": len(pair_functions),
            "raw_memory_ops_by_candidate_offset": {
                f"0x{offset:x}": dict(sorted(counts.items()))
                for offset, counts in sorted(all_offset_counts.items())
                if offset in (0x328, 0xBC)
            },
            "il2cpp_equiptime_offset_328_load_count": len(il2cpp_offset_328_loads),
            "il2cpp_equiptime_offset_328_function_count": len(il2cpp_offset_328_function_starts),
            "il2cpp_offset_328_loads_in_dns_typeinfo_functions": len(il2cpp_offset_328_dns_functions),
            "il2cpp_exact_virtual_dispatch_pattern_count": virtual_dispatch_count,
        },
        "il2cpp_offset_328_load_census": {
            "segment": "__TEXT",
            "section": il2cpp_section["name"],
            "field_like_offset": "0x328",
            "load_instruction_count": len(il2cpp_offset_328_loads),
            "unique_function_count": len(il2cpp_offset_328_function_starts),
            "functions_referencing_dns_typeinfo": il2cpp_offset_328_dns_functions,
            "exact_virtual_dispatch_pattern_count": virtual_dispatch_count,
            "loads_not_matching_exact_virtual_dispatch_pattern": len(il2cpp_offset_328_loads) - virtual_dispatch_count,
            "function_starts": il2cpp_offset_328_function_starts,
            "loads": il2cpp_offset_328_loads,
            "interpretation": (
                "This is a same-offset instruction census, not a field-identity census. The exact adjacent "
                "LDR [same base + 0x330] plus BLR/BR through the +0x328-loaded register identifies a "
                "virtual-dispatch pattern; other loads remain semantically unresolved."
            ),
        },
        "calibration": {
            "known_dns_shop_consumer": {
                "function_start": f"0x{known_shop_function:08x}",
                "typeinfo_pair_adrp": "0x00b62b20",
                "typeinfo_pair_add": "0x00b62b24",
                "static_fields_load": "0x00b62c54",
                "field_read": "0x00b62c58",
                "field_offset": "0x2e0",
                "raw_load_word": f"0x{instruction_word(binary, sections, 0x00B62C58):08x}",
            },
            "same_offset_non_dns_vtable_collision": {
                "function_start": f"0x{resizew_function:08x}",
                "field_like_load": "0x00be6d84",
                "instruction": "LDR X9, [X8 + 0x328]",
                "raw_load_word": f"0x{instruction_word(binary, sections, 0x00BE6D84):08x}",
                "interpretation": "The function is outside the dns-TypeInfo reference set; the adjacent +0x330 metadata load and following BLR X9 make this a vtable call, not dns.equiptime.",
            },
        },
        "dns_candidate_field_accesses": relevant_accesses,
        "conclusion": {
            "equiptime": {
                "field_offset": "0x328",
                "observed_dns_typeinfo_function_accesses": sum(
                    row["field_offset"] == "0x328" for row in relevant_accesses
                ),
                "direct_loads": 0,
                "initializer_store": equiptime_initializer,
                "result": "No direct LDR X read of dns.equiptime was found in a function that references dns TypeInfo; the sole +0x328 operand in that set is the known .cctor initializer STR.",
            },
            "infopn": {
                "field_offset": "0xbc",
                "observed_dns_typeinfo_function_accesses": sum(
                    row["field_offset"] == "0xbc" for row in relevant_accesses
                ),
                "non_stack_direct_loads": 0,
                "initializer_store": infopn_initializer,
                "stack_base_matches": [
                    row for row in relevant_accesses
                    if row["field_offset"] == "0xbc" and row["base_register_is_stack_pointer"]
                ],
                "result": "No direct non-stack LDR W read of dns.infopn was found in a function that references dns TypeInfo; other +0xbc operands in that set are stack-relative ctoday locals.",
            },
        },
        "limitations": [
            "This scan covers direct ARM64 unsigned-immediate LDR/STR accesses in the installed UnityFramework executable sections and functions that contain a verified dns TypeInfo reference.",
            "The separate __TEXT,il2cpp +0x328 census is instruction-offset evidence only; loads that do not match the exact virtual-dispatch pattern are not proven dns.equiptime reads or other specific field accesses.",
            "Computed or aliased field addresses, register-offset memory operands, reflection, runtime-generated access, and code in other images or assemblies are not excluded.",
            "The scan does not prove either field is globally unused; no prototype behavior is inferred from the unresolved consumers.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        "PASS_HASH_PINNED_DNS_STATIC_FIELD_DIRECT_ACCESS_SCAN: "
        f"{len(sections)} executable sections, {len(pairs)} TypeInfo pairs across "
        f"{len(pair_functions)} functions; no direct equiptime or infopn reads; "
        f"wrote {OUTPUT.relative_to(PROJECT)}"
    )


if __name__ == "__main__":
    main()
