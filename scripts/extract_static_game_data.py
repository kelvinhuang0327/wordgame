#!/usr/bin/env python3
"""Trace dns native array initializers through ARM64 code into IL2CPP metadata."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from datetime import date
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"
METADATA_REGISTRATION_VA = 0x1D57C58

# The native constructor creates an array, initializes it from the metadata
# usage handle, then stores that array in the named dns static field.
INITIALIZERS = {
    "lvup": {"call": 0xB30B40, "load": 0xB30B38, "adrp": 0xB30AD0, "add": 0xB30AD4, "reg": 22, "store": 0xB30BA8, "length": 4, "field_offset": 0x210, "declared_type": "Int32[][]"},
    "exp": {"call": 0xB30BD0, "load": 0xB30BC8, "adrp": 0xB30B50, "add": 0xB30B54, "reg": 21, "store": 0xB30BDC, "length": 10, "field_offset": 0x218, "declared_type": "Int32[]"},
    "danger": {"call": 0xB30C04, "load": 0xB30BFC, "adrp": 0xB30B58, "add": 0xB30B5C, "reg": 25, "store": 0xB30C10, "length": 10, "field_offset": 0x220, "declared_type": "Int32[]"},
    "lg_atkmax": {"call": 0xB30C3C, "load": 0xB30C30, "adrp": 0xB30B60, "add": 0xB30B64, "reg": 28, "store": 0xB30C48, "length": 8, "field_offset": 0x228, "declared_type": "Int32[]"},
    "lg_exp": {"call": 0xB30C70, "load": 0xB30C68, "adrp": 0xB30B68, "add": 0xB30B6C, "reg": 23, "store": 0xB30C7C, "length": 8, "field_offset": 0x230, "declared_type": "Int32[]"},
    "soul": {"call": 0xB30CC0, "load": 0xB30CB8, "adrp": 0xB30B70, "add": 0xB30B74, "reg": 27, "store": 0xB30CCC, "length": 9, "field_offset": 0x250, "declared_type": "Int32[]"},
    "lv_soul": {"call": 0xB30CF4, "load": 0xB30CEC, "adrp": 0xB30B78, "add": 0xB30B7C, "reg": 22, "store": 0xB30D00, "length": 11, "field_offset": 0x258, "declared_type": "Int32[]"},
}

LVUP_ROW_CALLS = [
    0xB308E4, 0xB30928, 0xB3096C, 0xB309B0, 0xB309F4,
    0xB30A38, 0xB30A7C, 0xB30AC0, 0xB30B04, 0xB30B40,
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sign_extend(value: int, width: int) -> int:
    return value - (1 << width) if value & (1 << (width - 1)) else value


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def u64(data: bytes, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def macho_segments(binary: bytes) -> list[tuple[int, int, int, str]]:
    magic, _, _, _, command_count, _, _, _ = struct.unpack_from("<IiiIIIII", binary, 0)
    if magic != 0xFEEDFACF:
        raise ValueError(f"UnityFramework is not little-endian Mach-O 64: {magic:#x}")
    segments = []
    cursor = 32
    for _ in range(command_count):
        command, size = struct.unpack_from("<II", binary, cursor)
        if command == 0x19:  # LC_SEGMENT_64
            name = binary[cursor + 8:cursor + 24].split(b"\0", 1)[0].decode()
            vmaddr, vmsize, fileoff, filesize = struct.unpack_from("<QQQQ", binary, cursor + 24)
            segments.append((vmaddr, filesize, fileoff, name))
        cursor += size
    return segments


def file_offset_for_va(segments: list[tuple[int, int, int, str]], address: int, size: int = 1) -> int:
    for vmaddr, filesize, fileoff, _name in segments:
        if vmaddr <= address and address + size <= vmaddr + filesize:
            return fileoff + address - vmaddr
    raise ValueError(f"Virtual address {address:#x} is not file-backed")


def adrp_target(binary: bytes, pc: int, expected_reg: int) -> int:
    word = u32(binary, file_offset_for_va(macho_segments(binary), pc, 4))
    if word & 0x9F000000 != 0x90000000 or word & 31 != expected_reg:
        raise ValueError(f"{pc:#x} is not ADRP X{expected_reg}: {word:#010x}")
    immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
    return (pc & ~0xFFF) + (sign_extend(immediate, 21) << 12)


def add_target(binary: bytes, pc: int, expected_reg: int, base: int) -> int:
    word = u32(binary, file_offset_for_va(macho_segments(binary), pc, 4))
    if word & 0xFFC00000 != 0x91000000 or word & 31 != expected_reg or (word >> 5) & 31 != expected_reg:
        raise ValueError(f"{pc:#x} is not ADD X{expected_reg}, X{expected_reg}, imm: {word:#010x}")
    immediate = (word >> 10) & 0xFFF
    shift = (word >> 22) & 1
    return base + (immediate << (12 if shift else 0))


def branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"{pc:#x} is not BL: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def ldr_base(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int, expected_rt: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFC00000 != 0xF9400000 or word & 31 != expected_rt:
        raise ValueError(f"{pc:#x} is not LDR X{expected_rt}, [Xn]: {word:#010x}")
    if (word >> 10) & 0xFFF:
        raise ValueError(f"{pc:#x} loads from a nonzero offset")
    return (word >> 5) & 31


def store_offset(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int, expected_rt: int, expected_rn: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFC00000 != 0xF9000000 or word & 31 != expected_rt or (word >> 5) & 31 != expected_rn:
        raise ValueError(f"{pc:#x} is not STR X{expected_rt}, [X{expected_rn}+imm]: {word:#010x}")
    return ((word >> 10) & 0xFFF) * 8


def preindexed_store_offset(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int,
                            expected_rt: int, expected_rn: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFE00C00 != 0xF8000C00 or (word >> 10) & 3 != 3:
        raise ValueError(f"{pc:#x} is not a pre-indexed STR X immediate: {word:#010x}")
    if word & 31 != expected_rt or (word >> 5) & 31 != expected_rn:
        raise ValueError(f"{pc:#x} has unexpected STR registers: {word:#010x}")
    return sign_extend((word >> 12) & 0x1FF, 9)


def decode_movz_w(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int, expected_rd: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0x7F800000 != 0x52800000 or word & 31 != expected_rd or (word >> 21) & 3:
        raise ValueError(f"{pc:#x} is not an unshifted MOVZ W{expected_rd}: {word:#010x}")
    return (word >> 5) & 0xFFFF


def decode_mov_wide(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> tuple[str, int, int, int]:
    """Decode one MOVZ/MOVK immediate, including its register and halfword shift."""
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    register = word & 31
    immediate = (word >> 5) & 0xFFFF
    shift = ((word >> 21) & 3) * 16
    if word & 0x7F800000 == 0x52800000:
        return "MOVZ", register, 32, immediate << shift
    if word & 0x7F800000 == 0x12800000:
        return "MOVN", register, 32, (~(immediate << shift)) & 0xFFFFFFFF
    if word & 0x7F800000 == 0x72800000:
        return "MOVK", register, 32, immediate << shift
    if word & 0xFF800000 == 0xD2800000:
        return "MOVZ", register, 64, immediate << shift
    if word & 0xFF800000 == 0x92800000:
        return "MOVN", register, 64, (~(immediate << shift)) & 0xFFFFFFFFFFFFFFFF
    if word & 0xFF800000 == 0xF2800000:
        return "MOVK", register, 64, immediate << shift
    raise ValueError(f"{pc:#x} is not MOVZ/MOVK: {word:#010x}")


def decode_mov_wide_chain(binary: bytes, segments: list[tuple[int, int, int, str]],
                          instructions: list[tuple[int, str]], end_index: int, register: int,
                          start_index: int = 0) -> tuple[int, list[int]] | None:
    """Recover the last MOVZ/MOVN/MOVK constant assigned before a store."""
    move_parts: list[int] = []
    cursor = end_index - 1
    base_operation = None
    while cursor >= start_index:
        pc, instruction = instructions[cursor]
        move_match = re.fullmatch(rf"(MOVZ|MOVN|MOVK) [WX]{register}, 0x[0-9a-fA-F]+(?:, LSL #[0-9]+)?", instruction)
        if move_match:
            operation = move_match.group(1)
            if operation == "MOVK":
                move_parts.append(pc)
                cursor -= 1
                continue
            base_operation = operation
            break

        # Branches, comparisons and stores leave the destination register
        # unchanged. Stop at any other instruction that writes this register.
        if re.match(r"^(?:STR|STUR|CMP|CMN|TST|FCMP|B(?:\.|\s)|CBZ|CBNZ|TBZ|TBNZ|BL|BR|RET)\b", instruction):
            cursor -= 1
            continue
        destination = re.match(r"^[A-Z.]+\s+[WX](\d+)(?:,|$)", instruction)
        if destination and int(destination.group(1)) == register:
            return None
        cursor -= 1
    if cursor < start_index or base_operation is None:
        return None
    base_pc, _ = instructions[cursor]
    move_parts.reverse()
    base = decode_mov_wide(binary, segments, base_pc)
    if base[0] != base_operation or base[1] != register:
        raise ValueError(f"Raw ARM64 {base_operation} register mismatch at {base_pc:#x}")
    value = base[3]
    for move_pc in move_parts:
        move = decode_mov_wide(binary, segments, move_pc)
        if move[0] != "MOVK" or move[1] != register or move[2] != base[2]:
            raise ValueError(f"Raw ARM64 MOVK register/width mismatch at {move_pc:#x}")
        raw_move = u32(binary, file_offset_for_va(segments, move_pc, 4))
        mask = 0xFFFF << (((raw_move >> 21) & 3) * 16)
        value = (value & ~mask) | move[3]
    return value, [base_pc, *move_parts]


def decode_str_w_offset(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int,
                        expected_rt: int, expected_rn: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFC00000 != 0xB9000000 or word & 31 != expected_rt or (word >> 5) & 31 != expected_rn:
        raise ValueError(f"{pc:#x} is not STR W{expected_rt}, [X{expected_rn}, #imm]: {word:#010x}")
    return ((word >> 10) & 0xFFF) * 4


def decode_typed_array_values(declared_type: str, blob_hex: str, array_length: int) -> list | None:
    match = re.fullmatch(r"(Int32|Single|Int64|Double)\[\]", declared_type)
    if not match:
        return None
    return decode_typed_array_blob(match.group(1), blob_hex, array_length)


def decode_typed_array_blob(element_type: str, blob_hex: str, array_length: int) -> list | None:
    formats = {"Int32": ("i", 4), "Single": ("f", 4), "Int64": ("q", 8), "Double": ("d", 8)}
    if element_type not in formats:
        return None
    fmt, width = formats[element_type]
    blob = bytes.fromhex(blob_hex)
    if len(blob) != array_length * width:
        return None
    return list(struct.unpack(f"<{array_length}{fmt}", blob))


def recover_scalar_field_constants(binary: bytes, segments: list[tuple[int, int, int, str]]) -> dict[str, dict]:
    """Recover scalar dns constants when a MOVZ/MOVK chain feeds a direct field store."""
    source = (PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs").read_text(errors="replace")
    fields = {int(offset, 16): {"name": name, "type": type_name}
              for type_name, name, offset in re.findall(r"public static (.+?)\s+(\w+);\s*//Field offset: (0x[0-9A-Fa-f]+)", source)}
    scalar_types = {"int", "long", "float"}
    targets = {offset: field for offset, field in fields.items() if field["type"] in scalar_types}
    required_fields = {"danbuff", "parbuff"}
    if not required_fields <= {field["name"] for field in targets.values()}:
        raise ValueError("Expected native int fields dns.danbuff and dns.parbuff")

    instructions = constructor_instructions(PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt")
    recovered: dict[str, dict] = {}
    for index, (pc, instruction) in enumerate(instructions):
        store = re.fullmatch(r"STR ([WX])(\d+), \[X8 \+ (0x[0-9a-fA-F]+)\]", instruction)
        if not store:
            continue
        register_kind, register = store.group(1), int(store.group(2))
        textual_offset = int(store.group(3), 16)
        field = targets.get(textual_offset)
        if field is None:
            continue
        if index == 0 or (field["type"] in {"int", "float"} and register_kind != "W"):
            raise ValueError(f"Unexpected scalar field store type for dns.{field['name']}")

        # Accept only a contiguous same-register MOVZ followed by optional MOVK
        # instructions. Decode each immediate from the original ARM64 bytes.
        move_parts: list[int] = []
        cursor = index - 1
        while cursor >= 0:
            prior_pc, prior_instruction = instructions[cursor]
            if not re.fullmatch(rf"MOVK [WX]{register}, 0x[0-9a-fA-F]+(?:, LSL #[0-9]+)?", prior_instruction):
                break
            move_parts.append(prior_pc)
            cursor -= 1
        if cursor < 0:
            continue
        movz_pc, movz_instruction = instructions[cursor]
        if not re.fullmatch(rf"MOVZ [WX]{register}, 0x[0-9a-fA-F]+(?:, LSL #[0-9]+)?", movz_instruction):
            continue
        move_parts.reverse()
        movz = decode_mov_wide(binary, segments, movz_pc)
        if movz[0] != "MOVZ" or movz[1] != register:
            raise ValueError(f"Raw ARM64 MOVZ register mismatch for dns.{field['name']}")
        value = movz[3]
        for move_pc in move_parts:
            move = decode_mov_wide(binary, segments, move_pc)
            if move[0] != "MOVK" or move[1] != register or move[2] != movz[2]:
                raise ValueError(f"Raw ARM64 MOVK register/width mismatch for dns.{field['name']}")
            raw_move = u32(binary, file_offset_for_va(segments, move_pc, 4))
            mask = 0xFFFF << (((raw_move >> 21) & 3) * 16)
            value = (value & ~mask) | move[3]

        if register_kind == "W":
            decoded_offset = decode_str_w_offset(binary, segments, pc, register, expected_rn=8)
        else:
            decoded_offset = store_offset(binary, segments, pc, register, expected_rn=8)
        if decoded_offset != textual_offset:
            raise ValueError(f"Raw ARM64 field offset mismatch for dns.{field['name']}")
        if field["type"] == "int":
            typed_value = sign_extend(value & 0xFFFFFFFF, 32)
        elif field["type"] == "long":
            typed_value = sign_extend(value & 0xFFFFFFFFFFFFFFFF, 64)
        else:
            typed_value = struct.unpack("<f", struct.pack("<I", value & 0xFFFFFFFF))[0]
        if field["name"] in recovered:
            raise ValueError(f"Multiple literal scalar initializers for dns.{field['name']}")
        recovered[field["name"]] = {
            "value": typed_value,
            "raw_value": value,
            "native_field_offset": hex(textual_offset),
            "native": {
                "initializer_va": hex(movz_pc),
                "movk_vas": [hex(move_pc) for move_pc in move_parts],
                "store_va": hex(pc),
                "initializer_raw_instruction": hex(u32(binary, file_offset_for_va(segments, movz_pc, 4))),
                "movk_raw_instructions": [hex(u32(binary, file_offset_for_va(segments, move_pc, 4))) for move_pc in move_parts],
                "store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, pc, 4))),
            },
            "method": "dns..cctor",
            "verification": "MOVZ/MOVK immediates and the STR field offset agree with raw ARM64 encodings; values use the declared IL2CPP scalar type.",
        }
    if not required_fields <= set(recovered):
        raise ValueError(f"Did not recover required scalar fields: {sorted(required_fields - set(recovered))}")
    return recovered


def metadata_tables(metadata: bytes) -> dict[int, tuple[int, int]]:
    if u32(metadata, 0) != 0xFAB11BAF or u32(metadata, 4) != 31:
        raise ValueError("Target metadata magic/version changed; expected IL2CPP v31")
    return {index: struct.unpack_from("<II", metadata, 8 + index * 8) for index in range(31)}


def metadata_string(metadata: bytes, table: tuple[int, int], index: int) -> str:
    start, size = table
    if index < 0 or index >= size:
        raise ValueError(f"String index outside metadata string table: {index}")
    end = metadata.find(b"\0", start + index, start + size)
    if end < 0:
        raise ValueError(f"Unterminated metadata string at index {index}")
    return metadata[start + index:end].decode("utf-8", "replace")


def type_definition_index(binary: bytes, segments: list[tuple[int, int, int, str]], type_list_va: int, type_index: int) -> tuple[int, int, int]:
    pointer_offset = file_offset_for_va(segments, type_list_va + type_index * 8, 8)
    type_va = u64(binary, pointer_offset) & 0xFFFFFFFFF  # dyld chained rebase target
    type_offset = file_offset_for_va(segments, type_va, 12)
    datapoint = u64(binary, type_offset)
    bits = u32(binary, type_offset + 8)
    return datapoint & 0xFFFFFFFF, (bits >> 16) & 0xFF, type_va


def constructor_instructions(path: Path) -> list[tuple[int, str]]:
    lines = path.read_text(errors="replace").splitlines()
    starts = [index for index, line in enumerate(lines) if line == "Method: System.Void .cctor()"]
    if len(starts) != 1:
        raise ValueError(f"Expected one dns .cctor in {path}, found {len(starts)}")
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith("Method: ")), len(lines))
    instructions = []
    for line in lines[start:end]:
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line)
        if match:
            instructions.append((int(match.group(1), 16), match.group(2)))
    return instructions


def decode_field_rva(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                     tables: dict[int, tuple[int, int]], type_list_va: int, defaults: dict[int, list[tuple[int, int]]],
                     handle_va: int) -> dict:
    """Resolve one metadata usage handle and preserve unknowns instead of guessing."""
    field_refs_offset, field_refs_size = tables[22]
    fields_offset, fields_size = tables[11]
    type_defs_offset, type_defs_size = tables[19]
    default_data_offset, default_data_size = tables[8]
    strings = tables[2]
    encoded = u64(binary, file_offset_for_va(segments, handle_va, 8))
    kind = (encoded & 0xE0000000) >> 29
    value = encoded & 0x1FFFFFFF
    if kind != 4:
        return {"encoded_usage": hex(encoded), "usage_kind": kind, "status": "not-field-info"}
    field_ref_index = value >> 1
    if field_ref_index >= field_refs_size // 8:
        return {"encoded_usage": hex(encoded), "usage_kind": kind, "field_ref_index": field_ref_index, "status": "field-ref-out-of-range"}

    declaring_type_index, local_field_index = struct.unpack_from("<ii", metadata, field_refs_offset + field_ref_index * 8)
    declaring_typedef_index, type_kind, type_va = type_definition_index(binary, segments, type_list_va, declaring_type_index)
    if type_kind not in (0x11, 0x12) or not 0 <= declaring_typedef_index < type_defs_size // 88:
        return {"encoded_usage": hex(encoded), "usage_kind": kind, "field_ref_index": field_ref_index,
                "declaring_type_index": declaring_type_index, "status": "declaring-type-unresolved"}
    type_def = type_defs_offset + declaring_typedef_index * 88
    declaring_name = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, type_def)[0])
    declaring_namespace = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, type_def + 4)[0])
    first_field_index = struct.unpack_from("<i", metadata, type_def + 32)[0]
    field_count = struct.unpack_from("<H", metadata, type_def + 68)[0]
    if not 0 <= local_field_index < field_count:
        return {"encoded_usage": hex(encoded), "usage_kind": kind, "field_ref_index": field_ref_index,
                "declaring_type_index": declaring_type_index, "declaring_type_definition_index": declaring_typedef_index,
                "local_field_index": local_field_index, "status": "local-field-out-of-range"}
    field_index = first_field_index + local_field_index
    if not 0 <= field_index < fields_size // 12:
        return {"encoded_usage": hex(encoded), "usage_kind": kind, "field_ref_index": field_ref_index,
                "global_field_index": field_index, "status": "field-out-of-range"}
    field_row = fields_offset + field_index * 12
    field_name_index, _field_type_index, field_token = struct.unpack_from("<iiI", metadata, field_row)
    blob_name = metadata_string(metadata, strings, field_name_index)
    result = {
        "encoded_usage": hex(encoded), "usage_kind": "FieldInfo", "field_ref_index": field_ref_index,
        "declaring_type_index": declaring_type_index, "declaring_type_va": hex(type_va),
        "declaring_type_definition_index": declaring_typedef_index,
        "declaring_type": f"{declaring_namespace}.{declaring_name}" if declaring_namespace else declaring_name,
        "local_field_index": local_field_index, "global_field_index": field_index,
        "field_token": hex(field_token), "static_blob_field_name": blob_name,
    }
    rows = defaults.get(field_index, [])
    if len(rows) != 1:
        result.update({"field_rva_status": "missing-or-ambiguous", "matching_rows": len(rows), "status": "field-ref-resolved"})
        return result
    value_type_index, data_index = rows[0]
    value_typedef_index, value_type_kind, value_type_va = type_definition_index(binary, segments, type_list_va, value_type_index)
    if not 0 <= value_typedef_index < type_defs_size // 88:
        result.update({"field_rva_status": "value-type-out-of-range", "status": "field-ref-resolved"})
        return result
    value_type_def = type_defs_offset + value_typedef_index * 88
    value_type_name = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, value_type_def)[0])
    value_namespace = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, value_type_def + 4)[0])
    size_match = re.fullmatch(r"__StaticArrayInitTypeSize=(\d+)", value_type_name)
    if value_type_kind not in (0x11, 0x12) or not size_match:
        result.update({"field_rva_status": "value-type-not-static-array", "value_type": value_type_name, "status": "field-ref-resolved"})
        return result
    blob_length = int(size_match.group(1))
    if data_index < 0 or data_index + blob_length > default_data_size:
        result.update({"field_rva_status": "blob-out-of-range", "metadata_data_index": data_index, "status": "field-ref-resolved"})
        return result
    blob_offset = default_data_offset + data_index
    blob = metadata[blob_offset:blob_offset + blob_length]
    blob_hash = sha256(blob)
    int32_values = list(struct.unpack(f"<{blob_length // 4}i", blob)) if blob_length % 4 == 0 else None
    result.update({
        "field_rva_status": "resolved", "value_type_index": value_type_index,
        "value_type_va": hex(value_type_va), "value_type_definition_index": value_typedef_index,
        "value_type": f"{value_namespace}.{value_type_name}" if value_namespace else value_type_name,
        "metadata_offset": hex(blob_offset), "length_bytes": blob_length, "sha256": blob_hash,
        "field_name_matches_blob_sha256": blob_name.lower() == blob_hash,
        "blob_hex": blob.hex(), "values_int32": int32_values,
        "status": "resolved" if blob_name.lower() == blob_hash else "blob-name-hash-mismatch",
    })
    return result


def collect_all_array_initializers(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                                   tables: dict[int, tuple[int, int]], type_list_va: int,
                                   defaults: dict[int, list[tuple[int, int]]]) -> list[dict]:
    """Enumerate every RuntimeHelpers.InitializeArray call in dns..cctor."""
    instructions = constructor_instructions(PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt")
    dns_source = (PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs").read_text(errors="replace")
    fields = {int(offset, 16): {"name": name, "type": type_name}
              for type_name, name, offset in re.findall(r"public static (.+?)\s+(\w+);\s*//Field offset: (0x[0-9A-Fa-f]+)", dns_source)}
    register_targets: dict[int, int] = {}
    loaded_handle_va: int | None = None
    calls = []

    for index, (pc, instruction) in enumerate(instructions):
        adrp = re.fullmatch(r"ADRP X(\d+), .*", instruction)
        if adrp:
            register = int(adrp.group(1))
            register_targets[register] = adrp_target(binary, pc, register)
            loaded_handle_va = None
            continue
        add = re.fullmatch(r"ADD X(\d+), X(\d+), 0x[0-9a-fA-F]+", instruction)
        if add:
            dest, base = int(add.group(1)), int(add.group(2))
            if base in register_targets:
                register_targets[dest] = add_target(binary, pc, dest, register_targets[base])
            else:
                register_targets.pop(dest, None)
            if dest == 1:
                loaded_handle_va = None
            continue
        move = re.fullmatch(r"MOV X(\d+), X(\d+)", instruction)
        if move:
            dest, source = int(move.group(1)), int(move.group(2))
            if source in register_targets:
                register_targets[dest] = register_targets[source]
            else:
                register_targets.pop(dest, None)
            if dest == 1:
                loaded_handle_va = None
            continue
        load = re.fullmatch(r"LDR X(\d+), \[X(\d+)(?: \+ (0x[0-9a-fA-F]+))?\]", instruction)
        if load:
            dest, base = int(load.group(1)), int(load.group(2))
            displacement = int(load.group(3), 16) if load.group(3) else 0
            source_va = register_targets.get(base)
            loaded_handle_va = source_va + displacement if dest == 1 and source_va is not None else None
            register_targets.pop(dest, None)
            continue
        if instruction == "BL 0xE86EB0":
            if branch_target(binary, segments, pc) != 0xE86EB0:
                raise ValueError(f"Unexpected InitializeArray branch target at {pc:#x}")
            prior_calls = [position for position in range(max(0, index - 10), index)
                           if instructions[position][1] == "BL 0xA549C4"]
            array_length = None
            if prior_calls:
                new_array = prior_calls[-1]
                for _, prior_instruction in reversed(instructions[max(0, new_array - 3):new_array]):
                    match = re.fullmatch(r"MOVZ W1, (0x[0-9a-fA-F]+)", prior_instruction)
                    if match:
                        array_length = int(match.group(1), 16)
                        break
            direct_field = None
            next_call = next((position for position in range(index + 1, len(instructions))
                              if instructions[position][1] == "BL 0xE86EB0"), len(instructions))
            for store_pc, store_instruction in instructions[index + 1:min(next_call, index + 40)]:
                store = re.fullmatch(r"STR X(\d+), \[X8 \+ (0x[0-9a-fA-F]+)\]", store_instruction)
                if store:
                    offset = int(store.group(2), 16)
                    if offset in fields:
                        register = int(store.group(1))
                        decoded_offset = store_offset(binary, segments, store_pc, expected_rt=register, expected_rn=8)
                        if decoded_offset != offset:
                            raise ValueError(f"dns field store disassembly/raw offset mismatch at {store_pc:#x}")
                        direct_field = {"name": fields[offset]["name"], "type": fields[offset]["type"],
                                        "offset": hex(offset), "store_va": hex(store_pc),
                                        "store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, store_pc, 4)))}
                        break
            resolution = decode_field_rva(binary, metadata, segments, tables, type_list_va, defaults, loaded_handle_va) if loaded_handle_va is not None else {"status": "metadata-handle-not-tracked"}
            calls.append({"call_va": hex(pc), "field_handle_va": hex(loaded_handle_va) if loaded_handle_va is not None else None,
                          "native_array_length": array_length, "direct_dns_field": direct_field,
                          "static_array_data": resolution})
            loaded_handle_va = None
            continue

        # Unknown register writes invalidate any pointer fact held in that register.
        if not instruction.startswith(("STR", "STP", "STUR", "CB", "B.", "TB", "CMP", "FCMP", "NOP", "RET", "BL", "B ")):
            destination = re.match(r"\w+\s+([XW]\d+|XZR|WZR|X31|W31)", instruction)
            if destination:
                register_name = destination.group(1)
                if register_name.startswith("X") and register_name[1:].isdigit():
                    register_targets.pop(int(register_name[1:]), None)
                if register_name in ("X1", "W1"):
                    loaded_handle_va = None

    if len(calls) != 147:
        raise ValueError(f"Expected 147 RuntimeHelpers.InitializeArray sites; found {len(calls)}")
    return calls


def reconstruct_lvup_rows(binary: bytes, segments: list[tuple[int, int, int, str]],
                          all_initializers: list[dict]) -> list[dict]:
    """Prove the ten jagged dns.lvup row blobs are stored in their native slots."""
    instructions = constructor_instructions(PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt")
    positions = {pc: index for index, (pc, _) in enumerate(instructions)}
    by_call = {int(row["call_va"], 16): row for row in all_initializers}
    rows = []

    # The outer Int32[][] is allocated with ten slots and assigned to dns.lvup.
    if instructions[positions[0xB308C0]][1] != "MOVZ W1, 0xA" or instructions[positions[0xB308C4]][1] != "BL 0xA549C4":
        raise ValueError("dns.lvup outer array allocation changed")
    field_store = store_offset(binary, segments, 0xB30BA8, expected_rt=19, expected_rn=8)
    if field_store != 0x210:
        raise ValueError(f"dns.lvup outer array is stored at unexpected offset {field_store:#x}")

    for expected_index, call_pc in enumerate(LVUP_ROW_CALLS):
        row = by_call.get(call_pc)
        if row is None or row["static_array_data"].get("field_rva_status") != "resolved":
            raise ValueError(f"dns.lvup row initializer did not resolve at {call_pc:#x}")
        position = positions[call_pc]
        next_initializer = next((index for index in range(position + 1, len(instructions))
                                 if instructions[index][1] == "BL 0xE86EB0"), len(instructions))
        element_store = None
        for store_pc, instruction in instructions[position + 1:next_initializer]:
            match = re.fullmatch(r"STR X20, \[X(0|21) \+ (0x[0-9a-fA-F]+)\]!", instruction)
            if match:
                base_register = int(match.group(1))
                decoded_offset = preindexed_store_offset(binary, segments, store_pc, expected_rt=20, expected_rn=base_register)
                textual_offset = int(match.group(2), 16)
                if decoded_offset != textual_offset:
                    raise ValueError(f"dns.lvup row {expected_index} disassembly/raw offset mismatch at {store_pc:#x}")
                element_store = {"va": hex(store_pc), "base_register": f"X{base_register}", "offset": decoded_offset}
                break
        if element_store is None:
            raise ValueError(f"dns.lvup row {expected_index} has no native outer-array store")
        offset = element_store["offset"]
        if offset < 0x20 or (offset - 0x20) % 8 or (offset - 0x20) // 8 != expected_index:
            raise ValueError(f"dns.lvup row {expected_index} stored at unexpected offset {offset:#x}")
        rows.append({
            "row": expected_index,
            "initializer_call_va": hex(call_pc),
            "native_row_store_va": element_store["va"],
            "native_row_store_base_register": element_store["base_register"],
            "outer_element_offset": hex(offset),
            "native_array_length": row["native_array_length"],
            "field_rva": {key: row["static_array_data"][key] for key in (
                "field_ref_index", "field_token", "static_blob_field_name", "metadata_offset",
                "length_bytes", "sha256", "values_int32",
            )},
        })

    if len(rows) != 10 or [row["row"] for row in rows] != list(range(10)):
        raise ValueError("dns.lvup row count does not match the native ten-slot array")
    return rows


def allocation_length(instructions: list[tuple[int, str]], call_index: int) -> int:
    """Read the array length argument immediately preceding the native new-array helper."""
    if instructions[call_index][1] != "BL 0xA549C4":
        raise ValueError(f"Expected array allocation at {instructions[call_index][0]:#x}")
    for _, instruction in reversed(instructions[max(0, call_index - 4):call_index]):
        match = re.fullmatch(r"MOVZ W1, (0x[0-9a-fA-F]+)", instruction)
        if match:
            return int(match.group(1), 16)
    raise ValueError(f"Could not resolve array length before {instructions[call_index][0]:#x}")


def reconstruct_jagged_2d_tables(binary: bytes, segments: list[tuple[int, int, int, str]],
                                 all_initializers: list[dict], candidates: list[dict]) -> dict[str, dict]:
    """Rebuild named T[][] tables from row allocations, row stores, FieldRVA data, and field stores."""
    source = (PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs").read_text(errors="replace")
    fields = {int(offset, 16): {"name": name, "type": type_name}
              for type_name, name, offset in re.findall(r"public static (.+?)\s+(\w+);\s*//Field offset: (0x[0-9A-Fa-f]+)", source)}
    candidates_by_name = {row["name"]: row for row in candidates}
    initializers = {int(row["call_va"], 16): row for row in all_initializers}
    instructions = constructor_instructions(PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt")
    instruction_index = {pc: index for index, (pc, _) in enumerate(instructions)}
    table_evidence: dict[str, dict] = {}

    for field_offset, field in fields.items():
        declared_type = field["type"]
        if declared_type not in {"Int32[][]", "Single[][]"} or field["name"] == "lvup":
            continue
        candidate = candidates_by_name.get(field["name"])
        field_store_va = int(candidate["native_field_store_va"], 16) if candidate else None
        field_store_index = instruction_index[field_store_va] if field_store_va is not None else None
        field_store = instructions[field_store_index][1] if field_store_index is not None else None

        # FieldRVA candidates cover tables with bulk-initialized rows. Some
        # native T[][] fields are assembled only from scalar stores, so locate
        # their final static-reference write by the declared field offset.
        if candidate is None:
            matches = []
            for index, (pc, instruction) in enumerate(instructions):
                direct_match = re.fullmatch(r"STR X(\d+), \[X8 \+ (0x[0-9a-fA-F]+)\]", instruction)
                if direct_match and int(direct_match.group(2), 16) == field_offset:
                    register = int(direct_match.group(1))
                    if store_offset(binary, segments, pc, register, expected_rn=8) == field_offset:
                        matches.append((index, pc, register, "direct"))
                    continue

                preindexed_match = re.fullmatch(r"STR X(\d+), \[X0 \+ (0x[0-9a-fA-F]+)\]!", instruction)
                if not preindexed_match or int(preindexed_match.group(2), 16) != field_offset:
                    continue
                register = int(preindexed_match.group(1))
                if index == 0 or instructions[index - 1][1] != "LDR X0, [X8 + 0xB8]":
                    continue
                if preindexed_store_offset(binary, segments, pc, register, expected_rn=0) == field_offset:
                    matches.append((index, pc, register, "preindexed"))
            if len(matches) > 1:
                raise ValueError(f"dns.{field['name']} has multiple candidate static field stores at {field_offset:#x}")
            if not matches:
                continue
            field_store_index, field_store_va, outer_register, store_kind = matches[0]
            textual_field_offset = field_offset
            decoded_field_offset = field_offset
        else:
            store_match = re.fullmatch(r"STR X(\d+), \[X8 \+ (0x[0-9a-fA-F]+)\]", field_store)
            if not store_match:
                raise ValueError(f"dns.{field['name']} does not end in a direct static reference store")
            outer_register = int(store_match.group(1))
            textual_field_offset = int(store_match.group(2), 16)
            decoded_field_offset = store_offset(binary, segments, field_store_va, outer_register, expected_rn=8)
        if textual_field_offset != field_offset or decoded_field_offset != field_offset:
            raise ValueError(f"dns.{field['name']} static field offset does not match its metadata declaration")

        # The field store retains the outer array pointer. Its most recent
        # MOV Xn, X0 is paired with the new-array helper that created the table.
        outer_call_index = None
        outer_length = None
        for index in range(field_store_index - 1, 0, -1):
            if instructions[index][1] != f"MOV X{outer_register}, X0":
                continue
            if instructions[index - 1][1] != "BL 0xA549C4":
                continue
            outer_call_index = index - 1
            outer_length = allocation_length(instructions, outer_call_index)
            break
        if outer_call_index is None or outer_length is None:
            raise ValueError(f"Could not identify dns.{field['name']} outer array allocation")
        if branch_target(binary, segments, instructions[outer_call_index][0]) != 0xA549C4:
            raise ValueError(f"dns.{field['name']} outer allocation branch target changed")

        # A table element store uses the outer-array register directly or via
        # a one-instruction MOV alias. Raw STR pre-index encodings verify slots.
        element_stores = []
        for index in range(outer_call_index + 1, field_store_index):
            pc, instruction = instructions[index]
            match = re.fullmatch(r"STR X(\d+), \[X(\d+) \+ (0x[0-9a-fA-F]+)\]!", instruction)
            if not match:
                continue
            value_register, base_register = int(match.group(1)), int(match.group(2))
            is_outer_base = base_register == outer_register
            if not is_outer_base and index > 0:
                is_outer_base = instructions[index - 1][1] == f"MOV X{base_register}, X{outer_register}"
            if not is_outer_base:
                continue
            element_offset = preindexed_store_offset(binary, segments, pc, value_register, base_register)
            if element_offset < 0x20 or (element_offset - 0x20) % 8:
                raise ValueError(f"dns.{field['name']} has an invalid outer element offset {element_offset:#x}")
            element_stores.append({"index": index, "pc": pc, "value_register": value_register,
                                   "base_register": base_register, "offset": element_offset})

        if not element_stores:
            raise ValueError(f"dns.{field['name']} has no native outer-array element stores")
        slots: list[dict | None] = [None] * outer_length
        previous_store_index = outer_call_index
        row_records = []
        mapped_calls = []
        element_type = declared_type.removesuffix("[][]")

        for store in element_stores:
            index, pc = store["index"], store["pc"]
            slot_index = (store["offset"] - 0x20) // 8
            if slot_index >= outer_length or slots[slot_index] is not None:
                raise ValueError(f"dns.{field['name']} outer slot {slot_index} is duplicate or outside length {outer_length}")

            allocations = [position for position in range(previous_store_index + 1, index)
                           if instructions[position][1] == "BL 0xA549C4"]
            if not allocations:
                raise ValueError(f"dns.{field['name']} slot {slot_index} has no inner array allocation")
            array_call_index = allocations[-1]
            array_length = allocation_length(instructions, array_call_index)
            if branch_target(binary, segments, instructions[array_call_index][0]) != 0xA549C4:
                raise ValueError(f"dns.{field['name']} inner allocation branch target changed")

            stored_register = store["value_register"]
            if stored_register == 0:
                if any(re.fullmatch(r"MOV X0, X\d+", instructions[position][1])
                       for position in range(array_call_index + 1, index)):
                    raise ValueError(f"dns.{field['name']} slot {slot_index} overwrites X0 before storing its array")
            elif not any(instructions[position][1] == f"MOV X{stored_register}, X0"
                         for position in range(array_call_index + 1, index)):
                raise ValueError(f"dns.{field['name']} slot {slot_index} stores a register not derived from the allocated array")

            row_initializer_indexes = [position for position in range(array_call_index + 1, index)
                                       if instructions[position][1] == "BL 0xE86EB0"]
            if len(row_initializer_indexes) > 1:
                raise ValueError(f"dns.{field['name']} slot {slot_index} has multiple FieldRVA initializers")
            row_initializer = None
            values = None
            raw_values = None
            initialization = "runtime-zero-initialized"
            if row_initializer_indexes:
                initialize_call = instructions[row_initializer_indexes[0]][0]
                row_initializer = initializers.get(initialize_call)
                if row_initializer is None or row_initializer["static_array_data"].get("field_rva_status") != "resolved":
                    raise ValueError(f"dns.{field['name']} slot {slot_index} has unresolved FieldRVA data")
                if row_initializer["native_array_length"] != array_length:
                    raise ValueError(f"dns.{field['name']} slot {slot_index} length does not match its FieldRVA call")
                blob = row_initializer["static_array_data"]["blob_hex"]
                values = decode_typed_array_blob(element_type, blob, array_length)
                if values is None:
                    raise ValueError(f"dns.{field['name']} slot {slot_index} values do not match declared element type {element_type}")
                raw_values = row_initializer["static_array_data"].get("values_int32")
                initialization = "RuntimeHelpers.InitializeArray-FieldRVA"
                mapped_calls.append(hex(initialize_call))
            else:
                values = [0] * array_length
                raw_values = [0] * array_length
                scalar_stores = []
                for write_index in range(array_call_index + 1, index):
                    write_pc, write_instruction = instructions[write_index]
                    write_match = re.fullmatch(r"STR W(\d+), \[X(\d+) \+ (0x[0-9a-fA-F]+)\]", write_instruction)
                    if not write_match or int(write_match.group(2)) != stored_register:
                        continue
                    value_register = int(write_match.group(1))
                    native_offset = decode_str_w_offset(binary, segments, write_pc, value_register, stored_register)
                    if native_offset < 0x20 or (native_offset - 0x20) % 4:
                        continue
                    value_index = (native_offset - 0x20) // 4
                    if value_index >= array_length:
                        raise ValueError(f"dns.{field['name']} slot {slot_index} writes outside its inner array")
                    constant = decode_mov_wide_chain(binary, segments, instructions, write_index,
                                                     value_register, start_index=array_call_index + 1)
                    if constant is None:
                        raise ValueError(f"dns.{field['name']} slot {slot_index} has a row value without a literal initializer")
                    raw_value, literal_pcs = constant
                    raw_values[value_index] = raw_value & 0xFFFFFFFF
                    if element_type == "Int32":
                        values[value_index] = sign_extend(raw_value & 0xFFFFFFFF, 32)
                    elif element_type == "Single":
                        values[value_index] = struct.unpack("<f", struct.pack("<I", raw_value & 0xFFFFFFFF))[0]
                    else:
                        raise ValueError(f"Unsupported inner element type {element_type}")
                    scalar_stores.append({"element": value_index, "store_va": hex(write_pc),
                                          "store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, write_pc, 4))),
                                          "literal_vas": [hex(literal_pc) for literal_pc in literal_pcs],
                                          "raw_value": raw_values[value_index]})
                if scalar_stores:
                    initialization = "native-scalar-element-stores"

            row = {"slot": slot_index, "values": values, "native_array_length": array_length,
                   "initialization": initialization, "array_allocation_va": hex(instructions[array_call_index][0]),
                   "native_element_store_va": hex(pc), "native_element_store_offset": hex(store["offset"]),
                   "native_element_store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, pc, 4)))}
            if row_initializer is not None:
                row["initializer_call_va"] = row_initializer["call_va"]
                row["field_rva"] = {key: row_initializer["static_array_data"].get(key)
                                     for key in ("field_ref_index", "field_token", "static_blob_field_name", "sha256")}
                row["raw_values_int32"] = raw_values
            elif raw_values is not None:
                row["raw_values_int32"] = raw_values
                if scalar_stores:
                    row["scalar_element_stores"] = scalar_stores
            slots[slot_index] = row
            row_records.append(row)
            previous_store_index = index

        table_evidence[field["name"]] = {
            "declared_dns_field": field["name"], "declared_type": declared_type,
            "native_field_offset": hex(field_offset), "native_field_store_va": hex(field_store_va),
            "native_field_store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, field_store_va, 4))),
            "native_outer_array_allocation_va": hex(instructions[outer_call_index][0]),
            "native_outer_array_length": outer_length,
            "rows": slots,
            "initialized_slots": [row["slot"] for row in row_records],
            "null_slots": [index for index, row in enumerate(slots) if row is None],
            "field_rva_initializer_calls": mapped_calls,
            "verification": "Outer array allocation, typed row initializers, native row-store offsets, and static field store were checked against raw ARM64 instructions and IL2CPP metadata.",
        }
    return table_evidence


def reconstruct_jagged_3d_tables(binary: bytes, segments: list[tuple[int, int, int, str]],
                                 all_initializers: list[dict], candidates: list[dict]) -> dict[str, dict]:
    """Rebuild named T[][][] tables from all three native allocation/store levels."""
    source = (PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs").read_text(errors="replace")
    fields = {int(offset, 16): {"name": name, "type": type_name}
              for type_name, name, offset in re.findall(r"public static (.+?)\s+(\w+);\s*//Field offset: (0x[0-9A-Fa-f]+)", source)}
    candidates_by_name = {row["name"]: row for row in candidates}
    initializers = {int(row["call_va"], 16): row for row in all_initializers}
    instructions = constructor_instructions(PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt")
    instruction_index = {pc: index for index, (pc, _) in enumerate(instructions)}
    tables: dict[str, dict] = {}

    for field_offset, field in fields.items():
        declared_type = field["type"]
        if not declared_type.endswith("[][][]"):
            continue
        candidate = candidates_by_name.get(field["name"])
        if candidate is None:
            continue

        field_store_va = int(candidate["native_field_store_va"], 16)
        field_store_index = instruction_index[field_store_va]
        field_store = instructions[field_store_index][1]
        store_match = re.fullmatch(r"STR X(\d+), \[X8 \+ (0x[0-9a-fA-F]+)\]", field_store)
        if not store_match:
            raise ValueError(f"dns.{field['name']} does not end in a direct static reference store")
        outer_register = int(store_match.group(1))
        textual_field_offset = int(store_match.group(2), 16)
        decoded_field_offset = store_offset(binary, segments, field_store_va, outer_register, expected_rn=8)
        if textual_field_offset != field_offset or decoded_field_offset != field_offset:
            raise ValueError(f"dns.{field['name']} static field offset does not match its metadata declaration")

        # Find the top-level array whose pointer survives until the static field
        # store. Its nested groups are assigned by pre-indexed STR X stores.
        outer_call_index = None
        outer_length = None
        for index in range(field_store_index - 1, 0, -1):
            if instructions[index][1] != f"MOV X{outer_register}, X0" or instructions[index - 1][1] != "BL 0xA549C4":
                continue
            outer_call_index = index - 1
            outer_length = allocation_length(instructions, outer_call_index)
            break
        if outer_call_index is None or outer_length is None:
            raise ValueError(f"Could not identify dns.{field['name']} outer array allocation")

        outer_stores = []
        for index in range(outer_call_index + 1, field_store_index):
            pc, instruction = instructions[index]
            match = re.fullmatch(r"STR X(\d+), \[X(\d+) \+ (0x[0-9a-fA-F]+)\]!", instruction)
            if not match:
                continue
            value_register, base_register = int(match.group(1)), int(match.group(2))
            is_outer_base = base_register == outer_register
            if not is_outer_base and index > 0:
                is_outer_base = instructions[index - 1][1] == f"MOV X{base_register}, X{outer_register}"
            if not is_outer_base:
                continue
            offset = preindexed_store_offset(binary, segments, pc, value_register, base_register)
            if offset < 0x20 or (offset - 0x20) % 8:
                raise ValueError(f"dns.{field['name']} has an invalid outer element offset {offset:#x}")
            outer_stores.append({"index": index, "pc": pc, "value_register": value_register,
                                 "base_register": base_register, "offset": offset})
        if not outer_stores:
            raise ValueError(f"dns.{field['name']} has no native outer-array element stores")

        groups: list[dict | None] = [None] * outer_length
        previous_group_store_index = outer_call_index
        mapped_calls = []
        element_type = declared_type.removesuffix("[][][]")
        for group_store in outer_stores:
            store_index, store_pc = group_store["index"], group_store["pc"]
            group_index = (group_store["offset"] - 0x20) // 8
            if group_index >= outer_length or groups[group_index] is not None:
                raise ValueError(f"dns.{field['name']} outer slot {group_index} is duplicate or outside length {outer_length}")

            # The group array is the last allocation before the outer-slot
            # store whose returned register matches the stored pointer.
            group_call_index = None
            for allocation_index in range(previous_group_store_index + 1, store_index):
                if instructions[allocation_index][1] != "BL 0xA549C4":
                    continue
                next_allocation = next((position for position in range(allocation_index + 1, store_index)
                                        if instructions[position][1] == "BL 0xA549C4"), store_index)
                returned = any(instructions[position][1] == f"MOV X{group_store['value_register']}, X0"
                               for position in range(allocation_index + 1, next_allocation))
                if returned:
                    group_call_index = allocation_index
            if group_call_index is None:
                raise ValueError(f"dns.{field['name']} group {group_index} has no identifiable array allocation")
            group_length = allocation_length(instructions, group_call_index)
            group_register = group_store["value_register"]

            # Leaf rows are the pre-indexed stores based on this group array.
            leaf_stores = []
            for index in range(group_call_index + 1, store_index):
                pc, instruction = instructions[index]
                match = re.fullmatch(r"STR X(\d+), \[X(\d+) \+ (0x[0-9a-fA-F]+)\]!", instruction)
                if not match:
                    continue
                value_register, base_register = int(match.group(1)), int(match.group(2))
                is_group_base = base_register == group_register
                if not is_group_base and index > 0:
                    is_group_base = instructions[index - 1][1] == f"MOV X{base_register}, X{group_register}"
                if not is_group_base:
                    continue
                offset = preindexed_store_offset(binary, segments, pc, value_register, base_register)
                if offset < 0x20 or (offset - 0x20) % 8:
                    raise ValueError(f"dns.{field['name']} group {group_index} has an invalid leaf offset {offset:#x}")
                leaf_stores.append({"index": index, "pc": pc, "value_register": value_register,
                                    "base_register": base_register, "offset": offset})

            leaf_allocations = [index for index in range(group_call_index + 1, store_index)
                                if instructions[index][1] == "BL 0xA549C4"]
            if len(leaf_allocations) != len(leaf_stores):
                raise ValueError(f"dns.{field['name']} group {group_index} allocation/store counts differ")
            leaf_rows: list[dict | None] = [None] * group_length
            for allocation_index, leaf_store in zip(leaf_allocations, leaf_stores):
                leaf_index = (leaf_store["offset"] - 0x20) // 8
                if leaf_index >= group_length or leaf_rows[leaf_index] is not None:
                    raise ValueError(f"dns.{field['name']} group {group_index} leaf {leaf_index} is duplicate or outside length")
                leaf_store_index = leaf_store["index"]
                next_allocation = next((position for position in range(allocation_index + 1, leaf_store_index)
                                        if instructions[position][1] == "BL 0xA549C4"), leaf_store_index)
                if next_allocation != leaf_store_index:
                    raise ValueError(f"dns.{field['name']} leaf {group_index}/{leaf_index} has an intervening allocation")
                leaf_register = None
                for position in range(allocation_index + 1, leaf_store_index):
                    match = re.fullmatch(r"MOV X(\d+), X0", instructions[position][1])
                    if match:
                        leaf_register = int(match.group(1))
                if leaf_register != leaf_store["value_register"]:
                    raise ValueError(f"dns.{field['name']} leaf {group_index}/{leaf_index} stores a different allocation")
                leaf_length = allocation_length(instructions, allocation_index)
                initializer_indexes = [position for position in range(allocation_index + 1, leaf_store_index)
                                       if instructions[position][1] == "BL 0xE86EB0"]
                if len(initializer_indexes) > 1:
                    raise ValueError(f"dns.{field['name']} leaf {group_index}/{leaf_index} has multiple FieldRVA calls")
                row_initializer = None
                if initializer_indexes:
                    initializer_pc = instructions[initializer_indexes[0]][0]
                    row_initializer = initializers.get(initializer_pc)
                    if (row_initializer is None
                            or row_initializer["static_array_data"].get("field_rva_status") != "resolved"):
                        raise ValueError(f"dns.{field['name']} leaf {group_index}/{leaf_index} has unresolved FieldRVA data")
                    if row_initializer["native_array_length"] != leaf_length:
                        raise ValueError(f"dns.{field['name']} leaf {group_index}/{leaf_index} length differs from FieldRVA")
                    values = decode_typed_array_blob(element_type, row_initializer["static_array_data"]["blob_hex"], leaf_length)
                    if values is None:
                        raise ValueError(f"dns.{field['name']} leaf {group_index}/{leaf_index} does not match {element_type}")
                    mapped_calls.append(hex(initializer_pc))
                else:
                    values = [0] * leaf_length

                row = {"slot": leaf_index, "values": values, "native_array_length": leaf_length,
                       "initialization": "RuntimeHelpers.InitializeArray-FieldRVA" if row_initializer else "runtime-zero-initialized",
                       "array_allocation_va": hex(instructions[allocation_index][0]),
                       "native_element_store_va": hex(leaf_store["pc"]),
                       "native_element_store_offset": hex(leaf_store["offset"]),
                       "native_element_store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, leaf_store["pc"], 4)))}
                if row_initializer:
                    row["initializer_call_va"] = row_initializer["call_va"]
                    row["field_rva"] = {key: row_initializer["static_array_data"].get(key)
                                         for key in ("field_ref_index", "field_token", "static_blob_field_name", "sha256")}
                    row["raw_values_int32"] = row_initializer["static_array_data"].get("values_int32")
                leaf_rows[leaf_index] = row

            if any(row is None for row in leaf_rows):
                raise ValueError(f"dns.{field['name']} group {group_index} has unfilled leaf slots")
            groups[group_index] = {
                "slot": group_index, "native_array_length": group_length,
                "array_allocation_va": hex(instructions[group_call_index][0]),
                "native_element_store_va": hex(group_store["pc"]),
                "native_element_store_offset": hex(group_store["offset"]),
                "native_element_store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, group_store["pc"], 4))),
                "rows": leaf_rows,
            }
            previous_group_store_index = store_index

        if any(group is None for group in groups):
            raise ValueError(f"dns.{field['name']} has unfilled outer slots")
        tables[field["name"]] = {
            "declared_dns_field": field["name"], "declared_type": declared_type,
            "native_field_offset": hex(field_offset), "native_field_store_va": hex(field_store_va),
            "native_field_store_raw_instruction": hex(u32(binary, file_offset_for_va(segments, field_store_va, 4))),
            "native_outer_array_allocation_va": hex(instructions[outer_call_index][0]),
            "native_outer_array_length": outer_length, "groups": groups,
            "field_rva_initializer_calls": mapped_calls,
            "verification": "Outer, middle, and leaf array allocation lengths, all native element-store offsets, typed FieldRVA values, and the static field store were checked against raw ARM64 instructions and IL2CPP metadata.",
        }
    return tables


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    binary_hash = sha256(binary)
    metadata_hash = sha256(metadata)
    if binary_hash != EXPECTED_UNITY_SHA256 or metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError("Installed app binary/metadata does not match the analyzed 1.368 baseline")

    segments = macho_segments(binary)
    tables = metadata_tables(metadata)
    field_refs_offset, field_refs_size = tables[22]
    fields_offset, fields_size = tables[11]
    type_defs_offset, type_defs_size = tables[19]
    field_defaults_offset, field_defaults_size = tables[7]
    default_data_offset, default_data_size = tables[8]
    strings = tables[2]
    if field_refs_size % 8 or fields_size % 12 or type_defs_size % 88 or field_defaults_size % 12:
        raise ValueError("Unexpected IL2CPP v31 metadata table stride")

    metadata_reg_offset = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    raw_type_count = u64(binary, metadata_reg_offset + 6 * 8)
    type_list_raw = u64(binary, metadata_reg_offset + 7 * 8)
    type_list_va = type_list_raw & 0xFFFFFFFFF
    if not raw_type_count or not type_list_va:
        raise ValueError("MetadataRegistration type-address list is missing")

    defaults: dict[int, list[tuple[int, int]]] = {}
    for row in range(field_defaults_size // 12):
        field_index, type_index, data_index = struct.unpack_from("<iii", metadata, field_defaults_offset + row * 12)
        if data_index >= 0:
            defaults.setdefault(field_index, []).append((type_index, data_index))

    recovered = {}
    for field_name, init in INITIALIZERS.items():
        page = adrp_target(binary, init["adrp"], init["reg"])
        handle_va = add_target(binary, init["add"], init["reg"], page)
        call_target = branch_target(binary, segments, init["call"])
        if call_target != 0xE86EB0:
            raise ValueError(f"{field_name}: unexpected InitializeArray target {call_target:#x}")
        load_pc = init["load"]
        source_reg = ldr_base(binary, segments, load_pc, expected_rt=1)
        if source_reg != init["reg"]:
            raise ValueError(f"{field_name}: metadata handle loaded from X{source_reg}, expected X{init['reg']}")
        observed_store = store_offset(binary, segments, init["store"], expected_rt=19, expected_rn=8)
        if observed_store != init["field_offset"]:
            raise ValueError(f"{field_name}: static field store changed to {observed_store:#x}")

        handle_offset = file_offset_for_va(segments, handle_va, 8)
        encoded_usage = u64(binary, handle_offset)
        usage_kind = (encoded_usage & 0xE0000000) >> 29
        usage_value = encoded_usage & 0x1FFFFFFF
        field_ref_index = usage_value >> 1
        if usage_kind != 4 or field_ref_index >= field_refs_size // 8:
            raise ValueError(f"{field_name}: metadata usage is not a valid field reference: {encoded_usage:#x}")

        declaring_type_index, local_field_index = struct.unpack_from("<ii", metadata, field_refs_offset + field_ref_index * 8)
        declaring_typedef_index, type_kind, type_va = type_definition_index(binary, segments, type_list_va, declaring_type_index)
        if type_kind not in (0x11, 0x12) or not 0 <= declaring_typedef_index < type_defs_size // 88:
            raise ValueError(f"{field_name}: declaring Il2CppType does not resolve to a class/struct")
        type_def = type_defs_offset + declaring_typedef_index * 88
        declaring_name = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, type_def)[0])
        declaring_namespace = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, type_def + 4)[0])
        first_field_index = struct.unpack_from("<i", metadata, type_def + 32)[0]
        field_count = struct.unpack_from("<H", metadata, type_def + 68)[0]
        if not 0 <= local_field_index < field_count:
            raise ValueError(f"{field_name}: local FieldRef index is outside declaring type")
        field_index = first_field_index + local_field_index
        if not 0 <= field_index < fields_size // 12:
            raise ValueError(f"{field_name}: resolved global field index is out of range")
        field_row = fields_offset + field_index * 12
        field_name_index, _field_type_index, field_token = struct.unpack_from("<iiI", metadata, field_row)
        static_blob_name = metadata_string(metadata, strings, field_name_index)

        rows = defaults.get(field_index, [])
        if len(rows) != 1:
            raise ValueError(f"{field_name}: expected one static FieldRVA/default data row, found {len(rows)}")
        value_type_index, data_index = rows[0]
        value_typedef_index, value_type_kind, value_type_va = type_definition_index(binary, segments, type_list_va, value_type_index)
        value_type_def = type_defs_offset + value_typedef_index * 88
        value_type_name = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, value_type_def)[0])
        value_namespace = metadata_string(metadata, strings, struct.unpack_from("<i", metadata, value_type_def + 4)[0])
        length_match = re.fullmatch(r"__StaticArrayInitTypeSize=(\d+)", value_type_name)
        if value_type_kind not in (0x11, 0x12) or not length_match:
            raise ValueError(f"{field_name}: FieldRVA value type is not a static array-size struct")
        blob_length = int(length_match.group(1))
        blob_offset = default_data_offset + data_index
        if data_index + blob_length > default_data_size:
            raise ValueError(f"{field_name}: static FieldRVA extends beyond metadata data section")
        blob = metadata[blob_offset:blob_offset + blob_length]
        blob_hash = sha256(blob)
        if static_blob_name.lower() != blob_hash:
            raise ValueError(f"{field_name}: FieldRVA name/hash mismatch ({static_blob_name} vs {blob_hash})")

        int32_values = list(struct.unpack(f"<{blob_length // 4}i", blob)) if blob_length % 4 == 0 else None
        recovered[field_name] = {
            "declared_dns_field": field_name,
            "declared_dns_type": init["declared_type"],
            "dns_field_offset": hex(init["field_offset"]),
            "native": {
                "adrp_va": hex(init["adrp"]), "add_va": hex(init["add"]), "field_handle_va": hex(handle_va),
                "metadata_usage_va": hex(load_pc), "initialize_array_call_va": hex(init["call"]),
                "initialize_array_target_va": hex(call_target), "static_store_va": hex(init["store"]),
                "native_array_length": init["length"], "raw_instructions": {
                    "adrp": hex(u32(binary, file_offset_for_va(segments, init["adrp"], 4))),
                    "add": hex(u32(binary, file_offset_for_va(segments, init["add"], 4))),
                    "bl": hex(u32(binary, file_offset_for_va(segments, init["call"], 4))),
                    "store": hex(u32(binary, file_offset_for_va(segments, init["store"], 4))),
                },
            },
            "metadata_usage": {"encoded": hex(encoded_usage), "kind": "FieldInfo", "field_ref_index": field_ref_index},
            "field_ref": {
                "declaring_type_index": declaring_type_index, "declaring_type_va": hex(type_va),
                "declaring_type_definition_index": declaring_typedef_index,
                "declaring_type": f"{declaring_namespace}.{declaring_name}" if declaring_namespace else declaring_name,
                "local_field_index": local_field_index, "global_field_index": field_index,
                "field_token": hex(field_token), "static_blob_field_name": static_blob_name,
            },
            "field_rva": {
                "value_type_index": value_type_index, "value_type_va": hex(value_type_va),
                "value_type_definition_index": value_typedef_index,
                "value_type": f"{value_namespace}.{value_type_name}" if value_namespace else value_type_name,
                "metadata_offset": hex(blob_offset), "length_bytes": blob_length,
                "sha256": blob_hash, "values_int32": int32_values,
                "native_array_length_matches_static_blob": init["length"] * 4 == blob_length,
            },
            "interpretation": "confirmed native initializer-to-FieldRVA mapping; semantic use beyond the declared dns field remains subject to native consumer analysis",
        }

    all_initializers = collect_all_array_initializers(binary, metadata, segments, tables, type_list_va, defaults)
    lvup_rows = reconstruct_lvup_rows(binary, segments, all_initializers)
    scalar_fields = recover_scalar_field_constants(binary, segments)
    resolved_initializer_blobs = [row for row in all_initializers if row["static_array_data"].get("field_rva_status") == "resolved"]
    direct_initializer_fields = [row for row in all_initializers if row["direct_dns_field"] is not None]
    unique_initializer_hashes = {row["static_array_data"].get("sha256") for row in resolved_initializer_blobs}
    named_direct_fields = []
    for row in direct_initializer_fields:
        field = row["direct_dns_field"]
        blob = row["static_array_data"]
        named_direct_fields.append({
            "name": field["name"],
            "declared_type": field["type"],
            "association_scope": ("nested-leaf-row-candidate" if field["type"].endswith("[][][]")
                                  else "final-nested-row-candidate" if field["type"].endswith("[][]")
                                  else "whole-array-candidate"),
            "native_field_offset": field["offset"],
            "initialize_array_call_va": row["call_va"],
            "native_array_length": row["native_array_length"],
            "native_field_store_va": field["store_va"],
            "native_field_store_raw_instruction": field["store_raw_instruction"],
            "field_rva_status": blob.get("field_rva_status"),
            "field_rva_sha256": blob.get("sha256"),
            "static_blob_type": blob.get("value_type"),
            "typed_values": decode_typed_array_values(field["type"], blob.get("blob_hex", ""), row["native_array_length"]),
            "raw_values_int32": blob.get("values_int32"),
        })
    jagged_tables = reconstruct_jagged_2d_tables(binary, segments, all_initializers, named_direct_fields)
    jagged_tables.update(reconstruct_jagged_3d_tables(binary, segments, all_initializers, named_direct_fields))
    mapped_initializer_calls = {
        row["initialize_array_call_va"] for row in named_direct_fields
        if row["declared_type"].endswith("[]") and not row["declared_type"].endswith("[][]")
    }
    mapped_initializer_calls.update(row["initializer_call_va"] for row in lvup_rows)
    for table in jagged_tables.values():
        mapped_initializer_calls.update(table.get("field_rva_initializer_calls", []))
        mapped_initializer_calls.update(row["initializer_call_va"] for row in table.get("rows", []) if row and "initializer_call_va" in row)

    result = {
        "target": {
            "bundle_id": "com.hydrozoa.bac", "app_version": "1.368", "unity_version": "2022.3.62f3",
            "unityframework_sha256": binary_hash, "metadata_sha256": metadata_hash,
            "metadata_version": 31, "metadata_registration_va": hex(METADATA_REGISTRATION_VA),
        },
        "method": "Parse ARM64 ADRP/ADD/B-LDR-STR references; decode IL2CPP FieldInfo usage; resolve v31 FieldRef, TypeDef, FieldDef, FieldRVA row and exact metadata bytes.",
        "static_arrays": recovered,
        "static_scalars": scalar_fields,
        "named_direct_dns_fields": named_direct_fields,
        "nested_tables": {
            "lvup": {
                "declared_dns_field": "lvup",
                "dns_field_offset": "0x210",
                "native_outer_array_length": 10,
                "native_outer_array_store_va": "0xb30ba8",
                "rows": lvup_rows,
            },
            **jagged_tables,
        },
        "initializer_coverage": {
            "native_runtimehelpers_initializearray_calls": len(all_initializers),
            "field_rva_blobs_resolved": len(resolved_initializer_blobs),
            "unique_field_rva_blob_hashes": len(unique_initializer_hashes),
            "calls_associated_with_direct_dns_field_stores": len(direct_initializer_fields),
            "calls_with_unresolved_metadata_handle": sum(row["static_array_data"].get("status") == "metadata-handle-not-tracked" for row in all_initializers),
            "direct_field_stores_verified_against_raw_arm64": len(named_direct_fields),
            "initializer_calls_mapped_to_typed_named_table_slots": len(mapped_initializer_calls),
            "initializer_calls_still_without_typed_table_slot_mapping": len(all_initializers) - len(mapped_initializer_calls),
        },
        "all_initializer_calls": all_initializers,
        "exp_thresholds": recovered["exp"]["field_rva"]["values_int32"],
        "breakthrough_rates": [row["field_rva"]["values_int32"] for row in lvup_rows],
        "limitations": [
            "Jagged-field direct candidates identify the last nearby row initializer; use nested_tables for complete outer-slot reconstruction.",
            "All 147 primitive initializer calls are mapped to typed named table slots; native gameplay consumers and the meanings of some raw resource IDs remain under analysis.",
            "The recovered dns tables establish exact static values and shapes, but their gameplay consumers and side effects still require method-level analysis.",
            "Original-app controlled gameplay comparison was not performed.",
        ],
    }
    output = PROJECT / "research/evidence/recovered-static-game-data.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    compact = {
        "date": date.today().isoformat(),
        "target": result["target"],
        "method": "scripts/extract_static_game_data.py maps native ARM64 instructions, IL2CPP v31 metadata usage, FieldRef/FieldDef, FieldRVA blobs, and literal dns scalar stores.",
        "coverage": result["initializer_coverage"],
        "recovered": {
            "dns.exp": {
                "values": result["exp_thresholds"],
                "native_field_offset": recovered["exp"]["dns_field_offset"],
                "field_token": recovered["exp"]["field_ref"]["field_token"],
                "blob_sha256": recovered["exp"]["field_rva"]["sha256"],
            },
            "dns.lvup": {
                "values": result["breakthrough_rates"],
                "row_lengths": [row["native_array_length"] for row in lvup_rows],
                "outer_array_length": 10,
                "native_field_offset": "0x210",
            },
            "dns.named_jagged_tables": {
                "names": sorted(jagged_tables),
                "native_outer_lengths": {name: table["native_outer_array_length"] for name, table in jagged_tables.items()},
                "null_slots": {name: table.get("null_slots", []) for name, table in jagged_tables.items()},
                "middle_lengths": {name: [group["native_array_length"] for group in table["groups"]]
                                   for name, table in jagged_tables.items() if "groups" in table},
                "leaf_row_lengths": {name: [[row["native_array_length"] for row in group["rows"]]
                                             for group in table["groups"]]
                                     for name, table in jagged_tables.items() if "groups" in table},
            },
            **{
                f"dns.{name}": {
                    "value": row["value"],
                    "native_field_offset": row["native_field_offset"],
                    "initializer_va": row["native"]["initializer_va"],
                    "store_va": row["native"]["store_va"],
                    "initializer_raw_instruction": row["native"]["initializer_raw_instruction"],
                    "store_raw_instruction": row["native"]["store_raw_instruction"],
                }
                for name, row in scalar_fields.items()
            },
        },
        "unresolved": [
            f"Semantics for {len(all_initializers) - len(mapped_initializer_calls)} decoded initializer calls not yet mapped to a typed named table slot.",
            "Complete breakthrough success/failure side effects, battle, event, production, and economy behavior.",
            "Repeatable original-app gameplay input/output comparison.",
        ],
        "direct_field_candidates": named_direct_fields,
        "interpretation": "Flat primitive arrays are mapped as whole-array candidates; jagged-field candidates name a row near the static field store, while nested_tables records complete native outer-slot structure and typed row values.",
    }
    (PROJECT / "research/evidence/native-static-data-candidates.json").write_text(
        json.dumps(compact, ensure_ascii=False, indent=2) + "\n"
    )
    print(json.dumps({"output": str(output), "exp_thresholds": result["exp_thresholds"],
        "initializer_coverage": result["initializer_coverage"], "lvup_row_lengths": [row["native_array_length"] for row in lvup_rows], "tables": {
        name: {"field_ref_index": row["metadata_usage"]["field_ref_index"], "field_token": row["field_ref"]["field_token"],
              "blob_name": row["field_ref"]["static_blob_field_name"], "blob_size": row["field_rva"]["length_bytes"],
              "native_array_length": row["native"]["native_array_length"],
              "native_array_length_matches_static_blob": row["field_rva"]["native_array_length_matches_static_blob"]}
        for name, row in recovered.items()
    }, "scalar_fields": {name: row["value"] for name, row in scalar_fields.items()}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
