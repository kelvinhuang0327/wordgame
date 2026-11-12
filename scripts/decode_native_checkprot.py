#!/usr/bin/env python3
"""Verify root.checkprot's defense, type-specific breach effects, and metadata links."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from decode_native_retarspeed_literals import read_literal
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA_REGISTRATION_VA,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)


PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYDICFLOAT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicfloat.txt"
MYDICBOOL_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicbool.txt"
TYPE_INVENTORY = PROJECT / "research/evidence/il2cpp-game-types.json"
REPAIR_DISASSEMBLY = PROJECT / "research/evidence/native-defense-repair-disassembly.txt"
OUTPUT = PROJECT / "research/evidence/native-checkprot-analysis.json"
TYPE1_DISASSEMBLY = PROJECT / "research/evidence/native-checkprot-type1-disassembly.txt"
GHIDRA_SLICE_EVIDENCE = PROJECT / "research/evidence/native-checkprot-ghidra-slice-evidence.json"

EXPECTED_HASHES = {
    "root_dump": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root_fields": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "repair_disassembly": "8fc70c879bd64733d0b75eb4d35ad6ba3f21cd63a7762c62ad14c4c38b1926d9",
    "person_dump": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "person_fields": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "dns_fields": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "mydicfloat_dump": "f3a98d77741970620da5bcd547fdafd1a08b1925b5b04494dc9ae9f8203c03cd",
    "mydicbool_dump": "2f4d7a5c78b03307dae5d5a27e06548f6568fada87d44fad42bd4bf31258b55b",
    "ghidra_slice_evidence": "4e01dd214d55d1cddd9bf61cb99c6f7e44c6349fd385ec9325aa94feebcc5b44",
    "type_inventory": "fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb",
}

POINTER_MASK = 0xFFFFFFFFF  # Strip arm64e chained-pointer decoration in this image.
METADATA_TYPE_INFO = 1
METADATA_METHOD_REF = 6
IL2CPP_TYPE_CLASS = 0x12

RAW_WORDS = {
    0x00BD0A70: 0x90009515,  # root.addday loads the native time string key
    0x00BD0A74: 0x913562B5,
    0x00BD0A84: 0x97FD6A41,  # read current time
    0x00BD0A8C: 0x91000402,  # increment time by one
    0x00BD0A98: 0x97FDAFA3,  # write incremented time
    0x00BD0AC8: 0xD291C728,  # reciprocal divisor constant for 36-xun year
    0x00BD0ACC: 0xF2A71C68,
    0x00BD0AD0: 0xF2DC71C8,
    0x00BD0AD4: 0xF2E1C708,
    0x00BD0AD8: 0x9B487C08,  # signed high multiply for time / 36
    0x00BD0ADC: 0xD37FFD09,
    0x00BD0AE0: 0x0B480528,
    0x00BD0AE4: 0x0B080D08,
    0x00BD0AE8: 0x531E7508,  # reconstruct floor(time / 36) * 36
    0x00BD0AEC: 0xEB28C29F,  # compare reconstructed boundary to time
    0x00BD0AF0: 0x540006C1,  # skip type-0 event when time is not divisible by 36
    0x00BD0BCC: 0x942C571F,  # UnityEngine.Random.value
    0x00BD0BD0: 0x52945688,
    0x00BD0BD4: 0x72A73228,  # float32 threshold bits = 0x3991A2B4
    0x00BD0BDC: 0x1E212000,  # compare random sample against threshold
    0x00BD0BE0: 0x54002145,  # skip when sample >= 1/3600
    0x00BD0C14: 0xF00094D7,  # fighttar string prefix
    0x00BD0C18: 0x9138E2F7,
    0x00BD0C64: 0xF9406275,  # root.flags at +0xC0
    0x00BD0C94: 0x97FDAB1A,  # mydicbool.get_Item(fighttar + index)
    0x00BD0D28: 0xB4001C34,  # skip when no enabled fighttar candidates
    0x00BD0D2C: 0xB9401A88,
    0x00BD0D30: 0x7100011F,
    0x00BD0D34: 0x540016AD,
    0x00BD0D3C: 0x529AE148,
    0x00BD0D40: 0x72B78468,
    0x00BD0D44: 0x1E270101,
    0x00BD0D48: 0x1E212801,
    0x00BD0D54: 0x942C5674,  # UnityEngine.Random.Range(float, float)
    0x00BD0D58: 0x1E380008,  # truncate selected candidate index
    0x00BD0FD0: 0xF940F108,  # dns.fightatk
    0x00BD0FD8: 0xB9401909,
    0x00BD0FE8: 0xBD402100,  # load selected fightatk value
    0x00BD0FF0: 0x1E2A1001,  # multiply by 0.25
    0x00BD0FF4: 0x1E210800,
    0x00BD0FFC: 0x52800001,
    0x00BD1000: 0xAA1403E2,
    0x00BD1004: 0x94000F3D,
    0x00B4F590: 0x97FFB274,  # root.varinit constructs mydicbool
    0x00B4F598: 0xF80C0C14,  # and stores it in root.flags at +0xC0
    0x00B3B960: 0x34000200,  # missing key branches to the false return
    0x00B3B9A0: 0x52800008,  # false default
    0x00BD4E18: 0xD00094A0,  # ADRP X0 for root.checkprot's key
    0x00BD4E1C: 0x91158000,  # ADD X0, X0, #0x560
    0x00B106B4: 0x52800021,  # person.addday passes type=1
    0x00B106B8: 0x52800002,  # person.addday passes tar=0
    0x00B106C0: 0x9403118E,  # person.addday -> root.checkprot
    0x00BD4E8C: 0x97FD593F,  # mydicint.get_Item(string)
    0x00BD4E98: 0x1E2A2120,  # FCMP scaled attack with dictionary defense
    0x00BD4E9C: 0x540004AC,  # B.GT to breach path
    0x00BD4EB8: 0x1E380128,  # FCVTZS: truncate absorbed amount
    0x00BD4EE0: 0x97FD9E91,  # mydicint.set_Item(string, int)
    0x00BD4F40: 0x97FD5912,  # read current defense on breach path
    0x00BD4F54: 0xD2800002,  # MOVZ X2, #0: breach writes zero
    0x00BD4F58: 0xD2800003,  # MOVZ X3, #0
    0x00BD4F5C: 0x97FD9E72,  # mydicint.set_Item(string, int)
    0x00BD4F6C: 0x1E203928,  # excess attack = scaled attack - current defense
    0x00BD4F70: 0x900094A8,  # ADRP for root.floats["atk"]
    0x00BD4F74: 0x91390108,  # ADD for root.floats["atk"]
    0x00BD4F80: 0x97FD9C83,  # root.floats.get_Item("atk")
    0x00BD4F88: 0x1E601820,  # excess / native atk scale
    0x00BD4F98: 0x1E20CC2B,  # clamp the damage fraction to at most one
    0x00BD4F9C: 0x34000154,  # branch by checkprot type
    0x00BD4FA0: 0xD0009334,  # type metadata for the type-1 person dictionary
    0x00BD4FA4: 0x9132C294,
    0x00BD4FA8: 0xF9400280,  # load type metadata
    0x00BD4FAC: 0xB940E008,  # check static constructor state
    0x00BD4FB4: 0xF9405C08,  # load static fields
    0x00BD4FB8: 0xF9401900,  # load static field +0x30
    0x00BD4FBC: 0xB5002620,
    0x00BD5154: 0xF00094B7,  # type-0 grass key prefix metadata slot
    0x00BD5158: 0x911442F7,
    0x00BD5170: 0xD00094D9,  # type-0 rock key prefix metadata slot
    0x00BD5174: 0x91180339,
    0x00BD5078: 0x1E780008,  # primary atk loss truncation
    0x00BD5080: 0x1A9FC508,  # clamp primary loss to at least one
    0x00BD51C4: 0x1E602008,  # retain only positive grass values
    0x00BD51C8: 0x5400012D,
    0x00BD5188: 0x71001D1F,  # scan grass0..grass7
    0x00BD51D4: 0x11000908,  # encode grass resource IDs as index + 2
    0x00BD5230: 0x11002908,  # encode rock resource IDs as index + 10
    0x00BD5270: 0x52800079,  # three type-0 resource-loss attempts
    0x00BD5328: 0x942C44FF,  # UnityEngine.Random.Range(float,float)
    0x00BD5364: 0x9404B562,  # List<int>.Contains(event/history entry)
    0x00BD5368: 0x3707FD20,  # duplicate candidate consumes this attempt
    0x00BD529C: 0x1E6C0800,  # resource loss = current float * damage fraction
    0x00BD52A0: 0x9E780008,  # truncate resource loss
    0x00BD52B8: 0x7100051F,
    0x00BD52BC: 0x1A9FC509,  # clamp resource loss to at least one
    0x00BD52E4: 0x1E613800,  # subtract loss from current resource float
    0x00BD53C0: 0x7100251F,  # route history ID to grass or rock prefix
    0x00BD53C4: 0x540000ED,
    0x00BD53C8: 0x9404B159,
    0x00BD53E0: 0x9404B153,
    0x00BD53EC: 0xF00094B6,
    0x00BD53F0: 0x911442D6,
    0x00BD5480: 0xD0009348,  # raw page for Dictionary<int, person>.GetEnumerator MethodRef
    0x00BD5484: 0x9128C108,
    0x00BD5490: 0x9403B0A5,  # Dictionary<TKey,TValue>.GetEnumerator
    0x00BD54B0: 0x90009377,  # raw page for Dictionary<int, person> enumerator MethodRefs
    0x00BD54B4: 0x911362F7,
    0x00BD54BC: 0x90009378,
    0x00BD54C0: 0x91138318,
    0x00BD54C8: 0x9000937A,
    0x00BD54CC: 0x913EC35A,
    0x00BD54D0: 0x9000937B,
    0x00BD54D4: 0x913EA37B,
    0x00BD54E4: 0x94040433,  # Dictionary Enumerator.MoveNext
    0x00B728A4: 0x97FF3207,  # root.checklive marks flying persons non-live
    0x00B728BC: 0x3944DA68,  # reject leaving persons
    0x00B728C0: 0x370000C8,
    0x00B728C4: 0x3944F268,  # reject person.onevent
    0x00B728C8: 0x37000088,
    0x00B728CC: 0x39456268,  # reject guest persons
    0x00B728D0: 0x7100051F,
    0x00B728D4: 0x540000C1,
    0x00BD5660: 0x97FE7454,  # root.checklive(candidate ID)
    0x00BD5670: 0x3100051F,  # _job == -1 gate
    0x00BD5678: 0x7100051F,  # _job == 1 gate
    0x00BD5688: 0x1E200900,  # current atk * remaining fraction
    0x00BD568C: 0x1E380008,  # truncate the injured atk toward zero
    0x00BD56A4: 0x97FDAAE4,  # person.set_atk(new value)
    0x00BD56C0: 0x97FDAADD,  # person.set_atk(0)
    0x00BD56D8: 0x97FDA67A,  # person.set_live(false)
    0x00BD5700: 0x52800048,  # native death record event ID 2
    0x00BD5798: 0x97FE74F6,  # root.addhistorya
    0x00BD57D4: 0x97FDBEB4,  # person.addhistory
    0x00BD57E4: 0x97FDBF28,  # person.dead(-1)
    0x00BEC80C: 0xD00093F5,  # repair callback references the same string slot
    0x00BEC810: 0x911582B5,
}

LITERAL_REFERENCES = {
    "root.checkprot": (0x00BD4E18, 0x00BD4E1C, 0),
    "root.showcrect1": (0x00BA5318, 0x00BA531C, 8),
    "root.flashdef": (0x00BA9344, 0x00BA9348, 27),
    "root.showcrect10": (0x00BA9A4C, 0x00BA9A50, 0),
    "root.repairprot_callback": (0x00BEC80C, 0x00BEC810, 21),
}

RESOURCE_LITERAL_REFERENCES = {
    "type0_grass_prefix": (0x00BD5154, 0x00BD5158, 23, "grass"),
    "type0_rock_prefix": (0x00BD5170, 0x00BD5174, 25, "rock"),
    "type0_atk_scale": (0x00BD4F70, 0x00BD4F74, 8, "atk"),
}

TYPE1_METHOD_REFS = {
    0x1E3FA30: ("GetEnumerator", "System.Collections.Generic.Dictionary`2"),
    0x1E414D8: ("MoveNext", "Enumerator"),
    0x1E414E0: ("get_Current", "Enumerator"),
    0x1E41FA8: ("get_Key", "System.Collections.Generic.KeyValuePair`2"),
    0x1E41FB0: ("get_Value", "System.Collections.Generic.KeyValuePair`2"),
}

TYPE1_METHOD_REF_SITES = {
    0x00BD5480: (8, 0x00BD5484, 0x1E3FA30),  # Dictionary<int, person>.GetEnumerator
    0x00BD54B0: (23, 0x00BD54B4, 0x1E414D8),  # Enumerator.MoveNext
    0x00BD54BC: (24, 0x00BD54C0, 0x1E414E0),  # Enumerator.get_Current
    0x00BD54C8: (26, 0x00BD54CC, 0x1E41FB0),  # KeyValuePair<int, person>.get_Value
    0x00BD54D0: (27, 0x00BD54D4, 0x1E41FA8),  # KeyValuePair<int, person>.get_Key
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def conditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> tuple[int, int]:
    word = read_word(binary, segments, address)
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{address:#x} is not an AArch64 B.cond instruction: {word:#010x}")
    immediate = sign_extend((word >> 5) & 0x7FFFF, 19)
    return address + (immediate << 2), word & 0xF


def read_qword(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<Q", binary, file_offset_for_va(segments, address, 8))[0]


def macho_stub_symbol(binary: bytes, address: int) -> str:
    """Resolve one Mach-O __stubs address through LC_DYSYMTAB's indirect table."""
    magic, _, _, _, command_count, _, _, _ = struct.unpack_from("<IiiIIIII", binary, 0)
    if magic != 0xFEEDFACF:
        raise ValueError(f"expected little-endian Mach-O 64: {magic:#x}")

    symtab = None
    dysymtab = None
    stubs = []
    cursor = 32
    for _ in range(command_count):
        command, size = struct.unpack_from("<II", binary, cursor)
        if command == 0x2:  # LC_SYMTAB
            symtab = struct.unpack_from("<6I", binary, cursor)
        elif command == 0xB:  # LC_DYSYMTAB
            dysymtab = struct.unpack_from("<20I", binary, cursor)
        elif command == 0x19:  # LC_SEGMENT_64
            section_count = struct.unpack_from("<I", binary, cursor + 64)[0]
            for index in range(section_count):
                section = cursor + 72 + index * 80
                section_name = binary[section:section + 16].split(b"\0", 1)[0]
                if section_name != b"__stubs":
                    continue
                section_address, section_size = struct.unpack_from("<QQ", binary, section + 32)
                indirect_start, stub_size = struct.unpack_from("<II", binary, section + 68)
                stubs.append((section_address, section_size, indirect_start, stub_size))
        cursor += size

    if symtab is None or dysymtab is None:
        raise ValueError("Mach-O is missing LC_SYMTAB or LC_DYSYMTAB")
    for section_address, section_size, indirect_start, stub_size in stubs:
        if section_address <= address < section_address + section_size:
            if stub_size == 0 or (address - section_address) % stub_size:
                raise ValueError(f"address {address:#x} is not aligned to a __stubs entry")
            stub_index = indirect_start + (address - section_address) // stub_size
            indirect_offset = dysymtab[14]
            indirect_count = dysymtab[15]
            if stub_index >= indirect_count:
                raise ValueError(f"__stubs indirect-symbol index is out of range: {stub_index}")
            symbol_index = struct.unpack_from("<I", binary, indirect_offset + stub_index * 4)[0]
            if symbol_index & 0xC0000000:
                raise ValueError(f"__stubs entry {address:#x} maps to a local/absolute symbol")
            _, _, symbol_offset, symbol_count, string_offset, string_size = symtab
            if symbol_index >= symbol_count:
                raise ValueError(f"indirect symbol index is out of range: {symbol_index}")
            string_index = struct.unpack_from("<I", binary, symbol_offset + symbol_index * 16)[0]
            if string_index >= string_size:
                raise ValueError(f"symbol string index is out of range: {string_index}")
            start = string_offset + string_index
            end = binary.find(b"\0", start, string_offset + string_size)
            if end < 0:
                raise ValueError(f"unterminated symbol name at {address:#x}")
            return binary[start:end].decode("utf-8", "replace")
    raise ValueError(f"address {address:#x} is not in a Mach-O __stubs section")


def target_pointer(value: int) -> int:
    return value & POINTER_MASK


def metadata_table(metadata: bytes, index: int) -> tuple[int, int]:
    if struct.unpack_from("<II", metadata, 0) != (0xFAB11BAF, 31):
        raise ValueError("expected IL2CPP metadata version 31")
    if not 0 <= index < 31:
        raise ValueError(f"invalid metadata table index {index}")
    return struct.unpack_from("<II", metadata, 8 + index * 8)


def metadata_string(metadata: bytes, table: tuple[int, int], index: int) -> str:
    start, size = table
    if index < 0 or index >= size:
        raise ValueError(f"metadata string index out of range: {index}")
    end = metadata.find(b"\0", start + index, start + size)
    if end < 0:
        raise ValueError(f"unterminated metadata string at {index}")
    return metadata[start + index:end].decode("utf-8", "replace")


def decode_usage_handle(value: int) -> tuple[int, int]:
    kind = (value & 0xE0000000) >> 29
    index = (value & 0x1FFFFFFF) >> 1
    return kind, index


def resolve_type_info(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                      inventory: dict, storage_address: int) -> dict:
    handle = read_qword(binary, segments, storage_address)
    kind, type_index = decode_usage_handle(handle)
    if kind != METADATA_TYPE_INFO:
        raise ValueError(f"type-info usage kind changed at {storage_address:#x}: {kind}")

    registration_offset = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    type_count = struct.unpack_from("<Q", binary, registration_offset + 6 * 8)[0]
    type_list = target_pointer(struct.unpack_from("<Q", binary, registration_offset + 7 * 8)[0])
    if type_index >= type_count:
        raise ValueError(f"type-info index {type_index} exceeds MetadataRegistration count {type_count}")

    type_pointer = target_pointer(read_qword(binary, segments, type_list + type_index * 8))
    type_offset = file_offset_for_va(segments, type_pointer, 12)
    datapoint = struct.unpack_from("<Q", binary, type_offset)[0]
    bits = struct.unpack_from("<I", binary, type_offset + 8)[0]
    il2cpp_type = (bits >> 16) & 0xFF
    class_index = datapoint & 0xFFFFFFFF
    if il2cpp_type != IL2CPP_TYPE_CLASS:
        raise ValueError(f"type-info entry {type_index} is not IL2CPP_TYPE_CLASS: {il2cpp_type:#x}")

    type_entry = next((row for row in inventory.get("game_types", [])
                       if row.get("metadata_index") == class_index), None)
    if type_entry is None:
        raise ValueError(f"resolved class metadata index {class_index} is absent from pinned game type inventory")
    return {
        "usage_global": hex(storage_address),
        "encoded_usage": hex(handle),
        "usage_kind": "TypeInfo",
        "metadata_usage_index": type_index,
        "type_pointer": hex(type_pointer),
        "il2cpp_type": il2cpp_type,
        "class_metadata_index": class_index,
        "class_name": type_entry["name"],
    }


def resolve_method_ref(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                       storage_address: int) -> dict:
    handle = read_qword(binary, segments, storage_address)
    kind, spec_index = decode_usage_handle(handle)
    if kind != METADATA_METHOD_REF:
        raise ValueError(f"method-ref usage kind changed at {storage_address:#x}: {kind}")

    registration_offset = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    spec_count = struct.unpack_from("<Q", binary, registration_offset + 8 * 8)[0]
    spec_table = target_pointer(struct.unpack_from("<Q", binary, registration_offset + 9 * 8)[0])
    if spec_index >= spec_count:
        raise ValueError(f"MethodSpec index {spec_index} exceeds count {spec_count}")
    spec_offset = file_offset_for_va(segments, spec_table + spec_index * 12, 12)
    method_index, class_inst_index, method_inst_index = struct.unpack_from("<iii", binary, spec_offset)

    methods_offset, methods_size = metadata_table(metadata, 5)
    types_offset, types_size = metadata_table(metadata, 19)
    if methods_size % 36 or types_size % 88:
        raise ValueError("unexpected v31 method/type definition stride")
    if not 0 <= method_index < methods_size // 36:
        raise ValueError(f"MethodSpec method index is out of range: {method_index}")
    method_row = methods_offset + method_index * 36
    name_index, declaring_type = struct.unpack_from("<ii", metadata, method_row)
    token = struct.unpack_from("<I", metadata, method_row + 24)[0]
    if not 0 <= declaring_type < types_size // 88:
        raise ValueError(f"MethodDef declaring type is out of range: {declaring_type}")
    type_row = types_offset + declaring_type * 88
    type_name_index, namespace_index = struct.unpack_from("<ii", metadata, type_row)
    string_table = metadata_table(metadata, 2)
    type_name = metadata_string(metadata, string_table, type_name_index)
    namespace = metadata_string(metadata, string_table, namespace_index)
    return {
        "usage_global": hex(storage_address),
        "encoded_usage": hex(handle),
        "usage_kind": "MethodRef",
        "method_spec_index": spec_index,
        "method_definition_index": method_index,
        "method_token": hex(token),
        "declaring_type": f"{namespace}.{type_name}" if namespace else type_name,
        "method_name": metadata_string(metadata, string_table, name_index),
        "generic_class_inst_index": class_inst_index,
        "generic_method_inst_index": method_inst_index,
    }


def resolve_generic_inst(binary: bytes, segments: list[tuple[int, int, int, str]],
                         inventory: dict, inst_index: int) -> dict:
    registration_offset = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    inst_table = target_pointer(struct.unpack_from("<Q", binary, registration_offset + 3 * 8)[0])
    inst_pointer = target_pointer(read_qword(binary, segments, inst_table + inst_index * 8))
    inst_offset = file_offset_for_va(segments, inst_pointer, 16)
    count = struct.unpack_from("<Q", binary, inst_offset)[0]
    type_pointers = target_pointer(struct.unpack_from("<Q", binary, inst_offset + 8)[0])
    if count > 16:
        raise ValueError(f"unexpected generic-inst arity {count} at index {inst_index}")

    class_by_index = {row.get("metadata_index"): row.get("name") for row in inventory.get("game_types", [])}
    arguments = []
    for position in range(count):
        type_pointer = target_pointer(read_qword(binary, segments, type_pointers + position * 8))
        type_offset = file_offset_for_va(segments, type_pointer, 12)
        datapoint = struct.unpack_from("<Q", binary, type_offset)[0]
        bits = struct.unpack_from("<I", binary, type_offset + 8)[0]
        il2cpp_type = (bits >> 16) & 0xFF
        if il2cpp_type == 8:  # IL2CPP_TYPE_I4
            arguments.append("System.Int32")
        elif il2cpp_type in (0x11, IL2CPP_TYPE_CLASS):
            class_index = datapoint & 0xFFFFFFFF
            class_name = class_by_index.get(class_index)
            if class_name is None:
                raise ValueError(f"generic-inst class index {class_index} is not in the pinned type inventory")
            arguments.append(class_name)
        else:
            arguments.append(f"IL2CPP_TYPE_{il2cpp_type:02X}:{datapoint:#x}")
    return {"generic_inst_index": inst_index, "arguments": arguments}


def method_body(text: str, signature: str) -> str:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"method not found: {signature}")
    end = text.find("\nMethod: ", start + 1)
    return text[start:end if end >= 0 else None]


def require_lines(body: str, lines: list[str], name: str) -> None:
    for line in lines:
        if line not in body:
            raise ValueError(f"expected instruction missing in {name}: {line}")


def selected_instructions(body: str, start: int, end: int) -> str:
    selected = []
    for line in body.splitlines():
        parts = line.strip().split()
        if parts and parts[0].startswith("0x") and start <= int(parts[0], 16) <= end:
            selected.append(line.rstrip())
    return "\n".join(selected)


def selected_instructions_with_raw_pc_relative_operands(
    body: str,
    start: int,
    end: int,
    binary: bytes,
    segments: list[tuple[int, int, int, str]],
) -> tuple[str, int]:
    """Use Cpp2IL mnemonics but recalculate adjacent ADRP/ADD operands from raw bytes."""
    lines = body.splitlines()
    line_by_address = {}
    for index, line in enumerate(lines):
        parts = line.strip().split()
        if parts and parts[0].startswith("0x"):
            try:
                line_by_address[int(parts[0], 16)] = index
            except ValueError:
                continue

    corrected = 0
    for address in sorted(line_by_address):
        if not start <= address <= end:
            continue
        adrp_word = read_word(binary, segments, address)
        if adrp_word & 0x9F000000 != 0x90000000:
            continue
        register = adrp_word & 31
        add_address = address + 4
        add_index = line_by_address.get(add_address)
        if add_index is None or not start <= add_address <= end:
            continue
        add_word = read_word(binary, segments, add_address)
        try:
            page = adrp_target(binary, address, register)
            add_target(binary, add_address, register, page)
        except ValueError:
            continue
        immediate = (add_word >> 10) & 0xFFF
        shift = (add_word >> 22) & 1
        if shift:
            immediate_text = f"0x{immediate:X}, LSL #12"
        else:
            immediate_text = f"0x{immediate:X}"
        adrp_index = line_by_address[address]
        adrp_indent = lines[adrp_index][:len(lines[adrp_index]) - len(lines[adrp_index].lstrip())]
        add_indent = lines[add_index][:len(lines[add_index]) - len(lines[add_index].lstrip())]
        lines[adrp_index] = f"{adrp_indent}0x{address:08X} ADRP X{register}, 0x{page:X}"
        lines[add_index] = f"{add_indent}0x{add_address:08X} ADD X{register}, X{register}, {immediate_text}"
        corrected += 1

    selected = []
    for address in sorted(line_by_address):
        if start <= address <= end:
            selected.append(lines[line_by_address[address]].rstrip())
    return "\n".join(selected), corrected


def main() -> None:
    contents = {
        "unityframework": UNITY.read_bytes(),
        "global_metadata": METADATA.read_bytes(),
        "root_dump": ROOT_DUMP.read_bytes(),
        "root_fields": ROOT_FIELDS.read_bytes(),
        "person_dump": PERSON_DUMP.read_bytes(),
        "person_fields": PERSON_FIELDS.read_bytes(),
        "dns_fields": DNS_FIELDS.read_bytes(),
        "mydicfloat_dump": MYDICFLOAT_DUMP.read_bytes(),
        "mydicbool_dump": MYDICBOOL_DUMP.read_bytes(),
        "ghidra_slice_evidence": GHIDRA_SLICE_EVIDENCE.read_bytes(),
        "type_inventory": TYPE_INVENTORY.read_bytes(),
        "repair_disassembly": REPAIR_DISASSEMBLY.read_bytes(),
    }
    hashes = {name: sha256(data) for name, data in contents.items()}
    if hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned target build")
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat SHA-256 differs from the pinned target build")
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    root_text = contents["root_dump"].decode("utf-8")
    root_fields = contents["root_fields"].decode("utf-8")
    person_text = contents["person_dump"].decode("utf-8")
    person_fields = contents["person_fields"].decode("utf-8")
    dns_fields = contents["dns_fields"].decode("utf-8")
    mydicfloat_text = contents["mydicfloat_dump"].decode("utf-8")
    mydicbool_text = contents["mydicbool_dump"].decode("utf-8")
    inventory = json.loads(contents["type_inventory"])
    ghidra_bundle = json.loads(contents["ghidra_slice_evidence"])
    checkprot = method_body(root_text, "System.Boolean checkprot(System.Single taratk, System.Int32 type, System.Int32 tar = 0)")
    checklive = method_body(root_text, "System.Boolean checklive(System.Int32 p0n)")
    mydicfloat_get = method_body(mydicfloat_text, "System.Double get_Item(System.String i)")
    mydicbool_get = method_body(mydicbool_text, "System.Boolean get_Item(System.String i)")
    mydicbool_ctor = method_body(mydicbool_text, "System.Void .ctor()")
    root_addday = method_body(root_text, "System.Void addday()")
    root_varinit = method_body(root_text, "System.Void varinit()")
    person_addday = method_body(person_text, "System.Void addday()")
    showcrect1 = method_body(root_text, "System.Void showcrect1()")
    flashdef = method_body(root_text, "System.Void flashdef()")
    showcrect10 = method_body(root_text, "System.Void showcrect10()")
    require_lines(checkprot, [
        "0x00BD4E60 LDR X0, [X19 + 0xA8]",
        "0x00BD4E8C BL 0xB2B388",
        "0x00BD4E98 FCMP S9, S10",
        "0x00BD4E9C B.GT 0xBD4F30",
        "0x00BD4EB8 FCVTZS W8, S9",
        "0x00BD4EE0 BL 0xB3C924",
        "0x00BD4F50 LDR X1, [X23]",
        "0x00BD4F54 MOVZ X2, 0x0",
        "0x00BD4F5C BL 0xB3C924",
        "0x00BD4F68 SCVTF S0, X22",
        "0x00BD4F6C FSUB S8, S9, S0",
        "0x00BD4F70 ADRP X8, 0x1294000",
        "0x00BD4F74 ADD X8, X8, 0xE40",
        "0x00BD4F78 LDR X1, [X8]",
        "0x00BD4F80 BL 0xB3C18C",
        "0x00BD4F84 FCVT S1, S8",
        "0x00BD4F88 FDIV D0, D1, D0",
        "0x00BD4F98 FCSEL S11, S1, S0, GT",
        "0x00BD4F9C CBZ W20, 0xBD4FC4",
        "0x00BD4FA0 ADRP X20, 0x1266000",
        "0x00BD4FA4 ADD X20, X20, 0xCB0",
        "0x00BD4FA8 LDR X0, [X20]",
        "0x00BD4FAC LDR W8, [X0 + 0xE0]",
        "0x00BD4FB4 LDR X8, [X0 + 0xB8]",
        "0x00BD4FB8 LDR X0, [X8 + 0x30]",
        "0x00BD54B8 FSUB S8, S0, S11",
        "0x00BD5490 BL 0xCC1724",
        "0x00BD54E4 BL 0xCD65B0",
        "0x00BD5660 BL 0xB727B0",
        "0x00BD566C LDR W8, [X20 + 0x90]",
        "0x00BD5670 ADDS W31, W8, 0x1",
        "0x00BD5674 B.EQ 0xBD5680",
        "0x00BD5678 CMP W8, 0x1",
        "0x00BD567C B.NE 0xBD54DC",
        "0x00BD5680 LDR S0, [X20 + 0xEC]",
        "0x00BD5688 FMUL S0, S8, S0",
        "0x00BD568C FCVTZS W8, S0",
        "0x00BD56A4 BL 0xB40234",
        "0x00BD56AC CMP W8, 0x0",
        "0x00BD56B0 B.GT 0xBD54DC",
        "0x00BD56C0 BL 0xB40234",
        "0x00BD56D8 BL 0xB3F0C0",
        "0x00BD5700 MOVZ W8, 0x2",
        "0x00BD5798 BL 0xB72B70",
        "0x00BD57D4 BL 0xB452A4",
        "0x00BD57DC MOVN W1, 0x0",
        "0x00BD57E4 BL 0xB45484",
    ], "root.checkprot")
    require_lines(mydicfloat_get, [
        "0x00B3C1D4 LDR X0, [X20 + 0x10]",
        "0x00B3C1D8 CBZ X0, 0xB3C230",
        "0x00B3C1EC BL 0xCC0DE4",
        "0x00B3C1F0 FMOV D0, X31",
        "0x00B3C1F4 CBZ W0, 0xB3C21C",
        "0x00B3C214 BL 0xCC027C",
        "0x00B3C218 LDR D0, [X31 + 0x8]",
    ], "mydicfloat.get_Item")
    require_lines(root_addday, [
        "0x00BD0A84 BL 0xB2B388",
        "0x00BD0A8C ADD X2, X0, 0x1",
        "0x00BD0A98 BL 0xB3C924",
        "0x00BD0AEC CMP X20, W8, SXTW",
        "0x00BD0AF0 B.NE 0xBD0BC8",
        "0x00BD0BCC BL 0x16E6848",
        "0x00BD0BDC FCMP S0, S1",
        "0x00BD0BE0 B.PL 0xBD1008",
        "0x00BD0C64 LDR X21, [X19 + 0xC0]",
        "0x00BD0C94 BL 0xB3B8FC",
        "0x00BD0D34 B.LE 0xBD1008",
        "0x00BD0D54 BL 0x16E6724",
        "0x00BD0FE8 LDR S0, [X8 + 0x20]",
        "0x00BD0FF4 FMUL S0, S0, S1",
        "0x00BD0FF8 MOV X0, X19",
        "0x00BD0FFC MOVZ W1, 0x0",
        "0x00BD1000 MOV X2, X20",
        "0x00BD1004 BL 0xBD4CF8",
    ], "root.addday type-0 schedule and caller")
    require_lines(person_addday, [
        "0x00B106B0 SCVTF S0, W8",
        "0x00B106B4 MOVZ W1, 0x1",
        "0x00B106B8 MOVZ W2, 0x0",
        "0x00B106C0 BL 0xBD4CF8",
    ], "person.addday type-1 caller")
    require_lines(showcrect1, [
        "0x00BA5374 LDR X0, [X21 + 0xA8]",
        "0x00BA538C BL 0xB2B388",
    ], "root.showcrect1")
    require_lines(flashdef, [
        "0x00BA93A8 LDR X0, [X19 + 0xA8]",
        "0x00BA93B8 BL 0xB2B388",
    ], "root.flashdef")
    require_lines(showcrect10, [
        "0x00BAA304 ADRP X9, 0x12C0000",
        "0x00BAA30C LDR X1, [X9]",
        "0x00BAA318 BL 0xB2B388",
    ], "root.showcrect10")
    if "public mydicint ints; //Field offset: 0xA8" not in root_fields:
        raise ValueError("root.ints field moved from offset +0xA8")
    if "public mydicfloat floats; //Field offset: 0xC8" not in root_fields:
        raise ValueError("root.floats field moved from offset +0xC8")
    if "public mydicbool flags; //Field offset: 0xC0" not in root_fields:
        raise ValueError("root.flags field moved from offset +0xC0")
    for declaration in (
        "public bool _live; //Field offset: 0x60",
        "public int _job; //Field offset: 0x90",
        "public int _atk; //Field offset: 0xEC",
        "public bool dojob1; //Field offset: 0x135",
        "public bool _leave; //Field offset: 0x136",
        "public bool onevent; //Field offset: 0x13C",
    ):
        if declaration not in person_fields:
            raise ValueError(f"person field layout changed: {declaration}")
    if "public static Dictionary<Int32, person> persons; //Field offset: 0x30" not in dns_fields:
        raise ValueError("dns.persons static field layout changed")
    if "public static Int32[] fightatk; //Field offset: 0x1E0" not in dns_fields:
        raise ValueError("dns.fightatk static field layout changed")
    if inventory.get("version") != 31 or inventory.get("sha256") != EXPECTED_METADATA_SHA256:
        raise ValueError("IL2CPP game-type inventory no longer matches pinned metadata v31")
    person_dead = method_body(person_text, "System.Void dead(System.Int32 num = -1)")
    person_addhistory = method_body(person_text, "System.Void addhistory(System.Int32[] list)")
    require_lines(person_dead, ["0x00B45484 SUB X31, X31, 0x80"], "person.dead")
    require_lines(person_addhistory, ["0x00B452A4"], "person.addhistory")
    require_lines(checklive, [
        "0x00B7288C LDRB W8, [X19 + 0x68]",
        "0x00B728A4 BL 0xB3F0C0",
        "0x00B728A8 LDRB W8, [X19 + 0x78]",
        "0x00B728AC TBNZ X8, 0x0, 0xB728D8",
        "0x00B728B0 LDRB W8, [X19 + 0x60]",
        "0x00B728B8 B.NE 0xB728D8",
        "0x00B728BC LDRB W8, [X19 + 0x136]",
        "0x00B728C0 TBNZ X8, 0x0, 0xB728D8",
        "0x00B728C4 LDRB W8, [X19 + 0x13C]",
        "0x00B728C8 TBNZ X8, 0x0, 0xB728D8",
        "0x00B728CC LDRB W8, [X19 + 0x158]",
        "0x00B728D0 CMP W8, 0x1",
        "0x00B728D4 B.NE 0xB728EC",
    ], "root.checklive recipient eligibility")
    require_lines(mydicfloat_get, [
        "0x00B3C1EC BL 0xCC0DE4",
        "0x00B3C1F0 FMOV D0, X31",
        "0x00B3C1F4 CBZ W0, 0xB3C21C",
        "0x00B3C218 LDR D0, [X31 + 0x8]",
    ], "mydicfloat.get_Item missing-key zero default")
    require_lines(root_varinit, [
        "0x00B4F590 BL 0xB3BF60",
        "0x00B4F598 STR X20, [X0 + 0xC0]!",
    ], "root.varinit creates root.flags")
    require_lines(mydicbool_ctor, [
        "0x00B3BFC0 BL 0xCBF3DC",
        "0x00B3BFC8 STR X20, [X0 + 0x10]!",
    ], "mydicbool constructor initializes its backing dictionary")
    require_lines(mydicbool_get, [
        "0x00B3B95C BL 0xCC0DE4",
        "0x00B3B960 CBZ W0, 0xB3B9A0",
        "0x00B3B9A0 MOVZ W8, 0x0",
    ], "mydicbool.get_Item missing-key false default")

    ghidra_records = [
        record for record in ghidra_bundle.get("records", [])
        if record.get("normalized_result", {}).get("procedure", {}).get("address") == "0xbd4cf8"
    ]
    if not ghidra_records:
        raise ValueError("REA evidence bundle has no Ghidra checkprot analysis at 0xbd4cf8")
    ghidra_pseudocode = ghidra_records[0]["normalized_result"].get("pseudocode", "")
    compact_ghidra_pseudocode = "".join(ghidra_pseudocode.split())
    generic_roster_flow_tokens = (
        "func_0x00cd65b0(&local_d0,_DAT_01e414d8)",
        "_DAT_01e414e0",
        "func_0x0197f928(&local_110,uVar13,uVar1)",
        "_DAT_01e41fb0",
        "func_0x0197f928(&local_110,uVar13,uVar1)",
        "_DAT_01e41fa8",
        "func_0x00b727b0(uVar13,local_110)",
        "if((*(int*)(lVar6+0x90)!=-1)&&(*(int*)(lVar6+0x90)!=1))",
    )
    flow_cursor = 0
    for token in generic_roster_flow_tokens:
        token_offset = compact_ghidra_pseudocode.find(token, flow_cursor)
        if token_offset < 0:
            raise ValueError(f"Ghidra checkprot pseudocode no longer confirms generic roster flow token: {token}")
        flow_cursor = token_offset + len(token)

    binary = contents["unityframework"]
    metadata = contents["global_metadata"]
    segments = macho_segments(binary)
    words = {}
    for address, expected in RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        words[hex(address)] = hex(actual)

    annual_skip, annual_condition = conditional_branch_target(binary, segments, 0x00BD0AF0)
    chance_skip, chance_condition = conditional_branch_target(binary, segments, 0x00BD0BE0)
    empty_targets_skip, empty_targets_condition = conditional_branch_target(binary, segments, 0x00BD0D34)
    if (annual_skip, annual_condition) != (0x00BD0BC8, 1):
        raise ValueError(f"root.addday annual boundary branch changed: {annual_skip:#x}, condition {annual_condition}")
    if (chance_skip, chance_condition) != (0x00BD1008, 5):
        raise ValueError(f"root.addday rare-gate branch changed: {chance_skip:#x}, condition {chance_condition}")
    if (empty_targets_skip, empty_targets_condition) != (0x00BD1008, 13):
        raise ValueError(f"root.addday empty-target branch changed: {empty_targets_skip:#x}, condition {empty_targets_condition}")

    time_storage = add_target(binary, 0x00BD0A74, 21, adrp_target(binary, 0x00BD0A70, 21))
    time_literal = read_literal(binary, metadata, time_storage, segments)
    if time_literal["value"] != "time":
        raise ValueError(f"root.addday counter key changed: {time_literal['value']!r}")
    fighttar_storage = add_target(binary, 0x00BD0C18, 23, adrp_target(binary, 0x00BD0C14, 23))
    fighttar_literal = read_literal(binary, metadata, fighttar_storage, segments)
    if fighttar_literal["value"] != "fighttar":
        raise ValueError(f"root.addday target-key prefix changed: {fighttar_literal['value']!r}")
    type0_rate_bits = 0x3991A2B4
    type0_rate = struct.unpack("<f", struct.pack("<I", type0_rate_bits))[0]

    literals = {}
    for name, (adrp_pc, add_pc, register) in LITERAL_REFERENCES.items():
        storage = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        literal = read_literal(binary, metadata, storage, segments)
        if literal["value"] != "def":
            raise ValueError(f"{name} key changed: expected 'def', got {literal['value']!r}")
        literals[name] = {"storage_address": hex(storage), **literal}
    storage_addresses = {entry["storage_address"] for entry in literals.values()}
    if storage_addresses != {"0x1e6a560"}:
        raise ValueError(f"expected all paths to share the same 'def' literal slot, got {sorted(storage_addresses)}")

    calls = {
        "root.checkprot_get_item": (0x00BD4E8C, 0x00B2B388),
        "root.checkprot_protected_set_item": (0x00BD4EE0, 0x00B3C924),
        "root.checkprot_breach_get_item": (0x00BD4F40, 0x00B2B388),
        "root.checkprot_breach_set_item": (0x00BD4F5C, 0x00B3C924),
        "root.checkprot_get_atk_scale": (0x00BD4F80, 0x00B3C18C),
        "root.addday_type0_checkprot": (0x00BD1004, 0x00BD4CF8),
        "person.addday_type1_checkprot": (0x00B106C0, 0x00BD4CF8),
        "root.checkprot_type0_get_atk_resource": (0x00BD506C, 0x00B3C18C),
        "root.checkprot_type0_record_atk_loss": (0x00BD50A4, 0x00B29F14),
        "root.checkprot_type0_set_atk_resource": (0x00BD5124, 0x00B3C234),
        "root.checkprot_type0_get_resource": (0x00BD52DC, 0x00B3C18C),
        "root.checkprot_type0_set_resource": (0x00BD52F4, 0x00B3C234),
        "root.checkprot_type0_random_resource_index": (0x00BD5328, 0x016E6724),
        "root.checkprot_type0_candidate_get_item": (0x00BD534C, 0x00D0192C),
        "root.checkprot_type0_event_list_contains": (0x00BD5364, 0x00D028EC),
        "root.checkprot_type0_record_resource_loss": (0x00BD5308, 0x00B29F14),
        "root.checkprot_type0_record_resource_id": (0x00BD5394, 0x00B29F14),
        "root.checkprot_type0_get_selected_resource": (0x00BD5428, 0x00B3C18C),
        "root.checkprot_type1_get_enumerator": (0x00BD5490, 0x00CC1724),
        "root.checkprot_type1_move_next": (0x00BD54E4, 0x00CD65B0),
        "root.checkprot_type1_get_current": (0x00BD5550, 0x00A54930),
        "root.checkprot_type1_copy_current_pair": (0x00BD5560, 0x0197F928),
        "root.checkprot_type1_get_value": (0x00BD55D0, 0x00A54930),
        "root.checkprot_type1_copy_person_value": (0x00BD55E0, 0x0197F928),
        "root.checkprot_type1_get_key": (0x00BD5648, 0x00A54930),
        "root.checkprot_type1_copy_person_key": (0x00BD5658, 0x0197F928),
        "root.checkprot_type1_checklive": (0x00BD5660, 0x00B727B0),
        "root.checkprot_type1_set_atk": (0x00BD56A4, 0x00B40234),
        "root.checkprot_type1_zero_atk": (0x00BD56C0, 0x00B40234),
        "root.checkprot_type1_set_live": (0x00BD56D8, 0x00B3F0C0),
        "root.checkprot_type1_root_history": (0x00BD5798, 0x00B72B70),
        "root.checkprot_type1_person_history": (0x00BD57D4, 0x00B452A4),
        "root.checkprot_type1_dead": (0x00BD57E4, 0x00B45484),
        "root.checkprot_type1_copy_death_history_payload": (0x00BD5778, 0x0197F928),
    }
    for label, (site, expected_target) in calls.items():
        actual = branch_target(binary, segments, site)
        if actual != expected_target:
            raise ValueError(f"{label} target changed: expected {expected_target:#x}, got {actual:#x}")

    memcpy_sites = {
        label: site for label, (site, target) in calls.items() if target == 0x0197F928
    }
    memcpy_stub_symbol = macho_stub_symbol(binary, 0x0197F928)
    if memcpy_stub_symbol != "_memcpy":
        raise ValueError(f"expected __stubs entry 0x197f928 to resolve to _memcpy, got {memcpy_stub_symbol}")

    atk_storage = add_target(binary, 0x00BD4F74, 8, adrp_target(binary, 0x00BD4F70, 8))
    atk_literal = read_literal(binary, metadata, atk_storage, segments)
    if atk_literal["value"] != "atk":
        raise ValueError(f"type-1 injury scale key changed: expected 'atk', got {atk_literal['value']!r}")

    type0_literals = {}
    for name, (adrp_pc, add_pc, register, expected_value) in RESOURCE_LITERAL_REFERENCES.items():
        storage = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        literal = read_literal(binary, metadata, storage, segments)
        if literal["value"] != expected_value:
            raise ValueError(f"{name} changed: expected {expected_value!r}, got {literal['value']!r}")
        type0_literals[name] = {"storage_address": hex(storage), **literal}
    if type0_literals["type0_atk_scale"]["storage_address"] != atk_literal.get("storage_address", hex(atk_storage)):
        raise ValueError("type-0 and type-1 injury scale no longer share root.floats['atk']")

    typeinfo_storage = add_target(binary, 0x00BD4FA4, 20, adrp_target(binary, 0x00BD4FA0, 20))
    if typeinfo_storage != 0x1E3ACB0:
        raise ValueError(f"raw type-1 class TypeInfo global moved: {typeinfo_storage:#x}")
    type1_class = resolve_type_info(binary, metadata, segments, inventory, typeinfo_storage)
    if type1_class["class_name"] != "dns" or type1_class["class_metadata_index"] != 4126:
        raise ValueError(f"type-1 collection class changed: {type1_class}")

    method_refs = {}
    for address, (expected_name, expected_declaring_type) in TYPE1_METHOD_REFS.items():
        resolved = resolve_method_ref(binary, metadata, segments, address)
        if resolved["method_name"] != expected_name or resolved["declaring_type"] != expected_declaring_type:
            raise ValueError(f"type-1 MethodRef changed at {address:#x}: {resolved}")
        if resolved["generic_class_inst_index"] != 448 or resolved["generic_method_inst_index"] != -1:
            raise ValueError(f"type-1 MethodRef generic instantiation changed at {address:#x}: {resolved}")
        method_refs[hex(address)] = resolved

    type1_method_ref_sites = {}
    for adrp_pc, (register, add_pc, expected_global) in TYPE1_METHOD_REF_SITES.items():
        actual_global = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        if actual_global != expected_global:
            raise ValueError(
                f"raw type-1 MethodRef address changed at {adrp_pc:#x}: "
                f"expected {expected_global:#x}, got {actual_global:#x}"
            )
        resolved = method_refs.get(hex(actual_global))
        if resolved is None:
            raise ValueError(f"raw type-1 reference {actual_global:#x} has no resolved MethodSpec")
        type1_method_ref_sites[hex(adrp_pc)] = {
            "adrp_instruction": hex(adrp_pc),
            "add_instruction": hex(add_pc),
            "register": f"X{register}",
            "resolved_global": hex(actual_global),
            "method_name": resolved["method_name"],
            "method_spec_index": resolved["method_spec_index"],
        }

    person_dictionary_inst = resolve_generic_inst(binary, segments, inventory, 448)
    if person_dictionary_inst["arguments"] != ["System.Int32", "person"]:
        raise ValueError(f"type-1 collection generic arguments changed: {person_dictionary_inst}")

    ghidra_type1_record = next((record for record in ghidra_bundle["records"]
                                if record.get("operation") == "analyze_function"
                                and record.get("parameters", {}).get("procedure") == "0xbd4cf8"), None)
    if ghidra_type1_record is None:
        raise ValueError("pinned REA evidence bundle has no Ghidra analysis for root.checkprot at 0xbd4cf8")
    ghidra_type1_pseudocode = ghidra_type1_record.get("normalized_result", {}).get("pseudocode", "")
    compact_ghidra = "".join(ghidra_type1_pseudocode.split())
    ghidra_roster_tokens = [
        "func_0x00cd65b0(&local_d0,_DAT_01e414d8);",
        "lVar6=_DAT_01e414e0;",
        "func_0x0197f928(&local_110,uVar13,uVar1);",
        "lVar9=_DAT_01e41fb0;",
        "func_0x0197f928(&local_110,uVar13,uVar1);",
        "lVar7=_DAT_01e41fa8;",
        "func_0x0197f928(&local_110,uVar13,uVar1);",
        "uVar8=func_0x00b727b0(uVar13,local_110);",
        "(*(int*)(lVar6+0x90)!=-1)&&(*(int*)(lVar6+0x90)!=1)",
    ]
    ghidra_token_position = 0
    for token in ghidra_roster_tokens:
        compact_token = "".join(token.split())
        position = compact_ghidra.find(compact_token, ghidra_token_position)
        if position < 0:
            raise ValueError(f"pinned Ghidra roster data-flow token missing or out of order: {token}")
        ghidra_token_position = position + len(compact_token)

    type0_instructions, type0_raw_pc_relative_pairs = selected_instructions_with_raw_pc_relative_operands(
        checkprot, 0x00BD50C4, 0x00BD5430, binary, segments
    )
    type1_common_instructions, type1_common_raw_pc_relative_pairs = selected_instructions_with_raw_pc_relative_operands(
        checkprot, 0x00BD4F30, 0x00BD4FBC, binary, segments
    )
    type1_instructions, type1_roster_raw_pc_relative_pairs = selected_instructions_with_raw_pc_relative_operands(
        checkprot, 0x00BD5480, 0x00BD5810, binary, segments
    )
    type1_raw_pc_relative_pairs = type1_common_raw_pc_relative_pairs + type1_roster_raw_pc_relative_pairs

    type0_disassembly = "\n".join((
        "root.checkprot type-0 resource-loss branch",
        f"UnityFramework SHA-256: {hashes['unityframework']}",
        f"Cpp2IL root.txt SHA-256: {hashes['root_dump']}",
        f"Grass prefix literal: {type0_literals['type0_grass_prefix']['value']} at {type0_literals['type0_grass_prefix']['storage_address']}",
        f"Rock prefix literal: {type0_literals['type0_rock_prefix']['value']} at {type0_literals['type0_rock_prefix']['storage_address']}",
        f"Raw ARM64 ADRP/ADD PC-relative pairs reconstructed: {type0_raw_pc_relative_pairs}",
        "\n[resource key generation, positive-resource filter, and three-attempt selection]",
        type0_instructions,
        "",
    ))
    (PROJECT / "research/evidence/native-checkprot-type0-disassembly.txt").write_text(type0_disassembly, encoding="utf-8")

    type1_disassembly = "\n".join((
        "root.checkprot type-1 breach injury branch",
        f"UnityFramework SHA-256: {hashes['unityframework']}",
        f"Cpp2IL root.txt SHA-256: {hashes['root_dump']}",
        f"Cpp2IL person.txt SHA-256: {hashes['person_dump']}",
        f"TypeInfo global: {type1_class['usage_global']} -> {type1_class['class_name']} (metadata type {type1_class['class_metadata_index']})",
        "Static roster field: dns.persons Dictionary<Int32, person> at +0x30",
        "MethodRefs: " + ", ".join(f"{entry['method_name']}#{entry['method_spec_index']}" for entry in method_refs.values()),
        "Raw MethodRef sites: " + ", ".join(
            f"{entry['method_name']} at {entry['adrp_instruction']}+4 -> {entry['resolved_global']}"
            for entry in type1_method_ref_sites.values()
        ),
        f"Roster generic arguments: {', '.join(person_dictionary_inst['arguments'])}",
        f"Raw ARM64 ADRP/ADD PC-relative pairs reconstructed: {type1_raw_pc_relative_pairs}",
        f"Mach-O __stubs entry 0x197f928 resolves through LC_DYSYMTAB to {memcpy_stub_symbol}",
        "Pinned Ghidra pseudocode and MethodSpecs identify the three pre-checklive _memcpy return copies as Dictionary Enumerator.Current, KeyValuePair.Value, and Key; the copied int is the dictionary key passed directly to root.checklive.",
        "\n[common defense overflow and type split]",
        type1_common_instructions,
        "\n[type-1 roster enumeration, injury and zero-attack path]",
        type1_instructions,
        "",
    ))
    TYPE1_DISASSEMBLY.write_text(type1_disassembly, encoding="utf-8")

    result = {
        "evidence_version": 1,
        "target": {
            "application": "/Applications/建立门派.app/Wrapper/ProductName.app",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["unityframework"],
        },
        "authority": "Hash-pinned UnityFramework ARM64 instructions and IL2CPP v31 metadata/type inventory, plus Cpp2IL root/person/dns field listings",
        "native_key": {
            "method": "root.checkprot(System.Single taratk, System.Int32 type, System.Int32 tar)",
            "root_ints_field": "root.ints at +0xA8",
            "literal": literals["root.checkprot"],
            "shared_consumers": {
                name: literals[name] for name in ("root.showcrect1", "root.flashdef", "root.showcrect10", "root.repairprot_callback")
            },
            "interpretation": "The check, formation display, display refresh, and repair callback all use the same root.ints[\"def\"] entry. Repair measures missing defense as native capacity minus this value, tying the key to the guard-formation defense pool.",
        },
        "checkprot_behavior": {
            "random_scale": "Unity integer Random.Range(80, 120) / 100f, multiplied by the incoming scalar",
            "protected": "When scaled attack <= root.ints[\"def\"], truncate the scaled attack toward zero and subtract it from the stored defense.",
            "breach": "When scaled attack > root.ints[\"def\"], read the current defense, write zero to root.ints[\"def\"], then continue into additional breach effects.",
            "breach_reset_raw_sites": ["0x00BD4F50", "0x00BD4F54", "0x00BD4F58", "0x00BD4F5C"],
        },
        "type1_breach_injuries": {
            "entry": "After common defense reset, checkprot branches by type. type=1 enters the roster injury path; type=0 takes a separate resource-loss path.",
            "scale_key": {"field": "root.floats at +0xC8", **atk_literal},
            "formula": "scaledAttack = incomingAttack * Random.Range(80,120) / 100f; excess = scaledAttack - currentDefense; damageFraction = min(1, excess / root.floats[\"atk\"]); remainingFraction = 1 - damageFraction; injuredPerson._atk = truncate(injuredPerson._atk * remainingFraction).",
            "candidate_collection": {
                **type1_class,
                "address_expression": {
                    "adrp_instruction": "0x00BD4FA0",
                    "add_instruction": "0x00BD4FA4",
                    "resolved_raw_global": hex(typeinfo_storage),
                    "note": "Use the raw ARM64 ADRP+ADD calculation; the ISIL textual ADRP operand at this site is normalized to a different address.",
                },
                "static_field_offset": "0x30",
                "field": "dns.persons",
                "field_type": "Dictionary<Int32, person>",
                "enumerated_generic_arguments": person_dictionary_inst["arguments"],
                "method_refs": method_refs,
                "confidence": "directly resolved from the raw TypeInfo metadata handle, v31 type pointer table, Cpp2IL field layout, and IL2CPP MethodSpec entries",
                "source": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs",
            },
            "recipient_path": "The type-1 branch enumerates dns.persons as Dictionary<int, person>. Its three _memcpy calls materialize the enumerator Current KeyValuePair, then its Value (person) and Key (person ID); the key is passed to root.checklive. No dojob1/tag/flag membership filter is present in this path. Injury applies to each checklive-eligible value whose _job is -1 or 1.",
            "roster_data_flow": {
                "collection": "dns.persons: Dictionary<System.Int32, person>, static field +0x30",
                "enumerator": {"call_site": "0x00BD5490", "method_spec_index": method_refs["0x1e3fa30"]["method_spec_index"], "meaning": "GetEnumerator"},
                "iteration": {"loop_head": "0x00BD54DC", "call_site": "0x00BD54E4", "method_spec_index": method_refs["0x1e414d8"]["method_spec_index"], "meaning": "MoveNext"},
                "current_pair": {"accessor_call_site": "0x00BD5550", "method_spec_index": next(ref["method_spec_index"] for ref in method_refs.values() if ref["method_name"] == "get_Current"), "memcpy_return_site": "0x00BD5560", "value": "KeyValuePair<System.Int32, person>"},
                "person_value": {"accessor_call_site": "0x00BD55D0", "method_spec_index": next(ref["method_spec_index"] for ref in method_refs.values() if ref["method_name"] == "get_Value"), "memcpy_return_site": "0x00BD55E0", "value": "person"},
                "person_id_key": {"accessor_call_site": "0x00BD5648", "method_spec_index": next(ref["method_spec_index"] for ref in method_refs.values() if ref["method_name"] == "get_Key"), "memcpy_return_site": "0x00BD5658", "checklive_call_site": "0x00BD5660", "value": "System.Int32 dictionary key"},
                "injury_gate": {"method": "person._job", "field_offset": "0x90", "accepted_values": [-1, 1]},
                "attack_field": {"method": "person._atk", "field_offset": "0xEC"},
                "evidence": "Hash-pinned Cpp2IL MethodSpecs and raw ARM64 call sites, corroborated by research/evidence/native-checkprot-ghidra-slice-evidence.json; static evidence, not original-app runtime observation.",
            },
            "recipient_eligibility": {
                "method": "root.checklive(System.Int32 p0n)",
                "address": "0x00B727B0",
                "call_site": "0x00BD5660",
                "behavior": "Rejects the -1 sentinel, missing person IDs, pets, non-live persons, persons marked leave, persons with onevent set, and guests. If person.fly is true, calls person.set_live(false) before evaluating the remaining checks.",
                "field_offsets": {
                    "person.fly": "0x68",
                    "person.ispet": "0x78",
                    "person._live": "0x60",
                    "person._leave": "0x136",
                    "person.onevent": "0x13C",
                    "person._guest": "0x158"
                },
                "prototype_mapping": "nativeCheckLive and isFightTeamEligible mirror the onevent exclusion; onevent defaults false and remains optional when loading older saves.",
                "evidence_file": "research/evidence/native-combat-eligibility-analysis.json"
            },
            "zero_attack": "When the updated attack reaches zero, the method writes zero, sets live=false, builds root/person history records with event ID 2, and calls person.dead(-1).",
            "attack_scale_state": {"field": "root.floats['atk']", "missing_key": "mydicfloat.get_Item returns 0 when the backing dictionary exists but lacks the key", "null_snapshot": "prototype preserves this as unknown; it never treats an unimported dictionary as empty"},
            "prototype_status": "The exact dns.persons key/value recipient path, checklive gates, and _job {-1, 1} gate are mirrored. When a nativeFloats snapshot is available, injury and zero-attack event-2 history are applied; a missing atk key uses the native zero default. When the snapshot is absent, injury remains explicitly unknown and no guessed mutation is applied. Other person.dead(-1) side effects remain partial.",
            "disassembly_file": TYPE1_DISASSEMBLY.relative_to(PROJECT).as_posix(),
        },
        "root_addday_type0_schedule": {
            "method": "root.addday()",
            "method_va": "0x00BD0954",
            "counter": {
                "key": time_literal["value"],
                "increment": "time = time + 1 before the schedule check",
                "literal": {"storage_address": hex(time_storage), **time_literal},
                "instruction_addresses": ["0x00BD0A84", "0x00BD0A8C", "0x00BD0A98"],
            },
            "annual_gate": {
                "formula": "incremented time == floor(incremented time / 36) * 36",
                "equivalent": "incremented time % 36 == 0",
                "xuns_per_year": 36,
                "instruction_addresses": ["0x00BD0AC8", "0x00BD0AD8", "0x00BD0AE0", "0x00BD0AE4", "0x00BD0AE8", "0x00BD0AEC", "0x00BD0AF0"],
                "branch_target_when_not_scheduled": hex(annual_skip),
                "branch_condition": "B.NE",
            },
            "random_gate": {
                "source": "UnityEngine.Random.value",
                "threshold_float32_bits": hex(type0_rate_bits),
                "threshold_float32": type0_rate,
                "condition": "sample < threshold",
                "skip_target_when_sample_is_greater_or_equal": hex(chance_skip),
                "instruction_addresses": ["0x00BD0BCC", "0x00BD0BD0", "0x00BD0BD4", "0x00BD0BDC", "0x00BD0BE0"],
            },
            "target_flags": {
                "dictionary": "root.flags",
                "root_field_offset": "0xC0",
                "dictionary_type": "mydicbool",
                "fresh_initialization": "root.varinit calls mydicbool..ctor and stores it at root+0xC0; the constructor creates an empty backing dictionary",
                "missing_key_value": False,
                "key_prefix": fighttar_literal["value"],
                "literal": {"storage_address": hex(fighttar_storage), **fighttar_literal},
                "lookup_call_site": "0x00BD0C94",
                "miss_default_evidence": ["mydicbool.get_Item 0x00B3B960 branches to 0x00B3B9A0", "0x00B3B9A0 returns false"],
            },
            "target_selection": {
                "array": "dns.fightatk",
                "static_field_offset": "0x1E0",
                "candidate_rule": "Collect indices whose root.flags['fighttar' + index] is true, for indices below fightatk.Length; skip when the list is empty.",
                "selection": "truncate(UnityEngine.Random.Range(0f, candidateCount - 0.01f))",
                "instruction_addresses": ["0x00BD0C58", "0x00BD0C64", "0x00BD0C94", "0x00BD0D2C", "0x00BD0D34", "0x00BD0D54", "0x00BD0D58"],
                "empty_list_branch_target": hex(empty_targets_skip),
            },
            "checkprot_call": {
                "incoming_attack": "dns.fightatk[selectedIndex] * 0.25f",
                "type_argument": 0,
                "target_argument": "selectedIndex",
                "instruction_addresses": ["0x00BD0FD0", "0x00BD0FD8", "0x00BD0FE8", "0x00BD0FF0", "0x00BD0FF4", "0x00BD0FFC", "0x00BD1000", "0x00BD1004"],
            },
            "prototype_mapping": "advanceNativeType0CheckprotEvent is called after the prototype increments its xun counter. It skips RNG draws unless the current counter is a multiple of 36, then mirrors the strict float32 1/3600 gate, enabled-target scan/selection, fightatk scaling and type-0 checkprot call.",
            "limitations": ["The prototype has not imported the original app's native time value from native saves.", "Unity's global random stream and the original app's visual-to-fighttar toggle interaction have not been compared in a controlled runtime session."],
        },
        "type0_resource_losses": {
            "resource_keys": {
                "grass": {"pattern": "grass{0..7}", "prefix_literal": type0_literals["type0_grass_prefix"], "suffixes": [0, 1, 2, 3, 4, 5, 6, 7], "history_ids": [2, 3, 4, 5, 6, 7, 8, 9]},
                "rock": {"pattern": "rock{0..7}", "prefix_literal": type0_literals["type0_rock_prefix"], "suffixes": [0, 1, 2, 3, 4, 5, 6, 7], "history_ids": [10, 11, 12, 13, 14, 15, 16, 17]},
            },
            "positive_filter": "Only root.floats entries with value > 0 are added to the candidate list.",
            "attempts": "When the positive-resource candidate list is non-empty, make three random candidate-index attempts; an ID already selected during this checkprot call consumes the attempt without rerolling.",
            "random_index": "UnityEngine.Random.Range(0f, candidateCount - 0.01f), truncated to an integer candidate index.",
            "atk_resource_loss": "root.floats['atk'] is also reduced by max(1, truncate(currentAtk * damageFraction)).",
            "amount_formula": "For each unique selected resource key, loss = max(1, truncate(currentValue * damageFraction)); the key is updated to currentValue - loss.",
            "shared_fraction": "damageFraction = min(1, (scaledAttack - currentDefense) / root.floats['atk'])",
            "prototype_status": "advanceNativeType0CheckprotEvent mirrors the verified root.addday 36-xun schedule, strict float32 1/3600 gate, fighttar candidate filter, float selection and fightatk × 0.25 caller scale. applyNativeType0CheckprotBreachLoss updates root.floats['atk'] and selected positive grass0–7/rock0–7 keys when the snapshot is known, and mirrors grassN to native item ID 2+N and rockN to ID 10+N in the prototype inventory. Native save import fills item IDs 1–17 from verified reward-ledger keys; an absent people float keeps the integer-backed protectedPeople fallback without fabricating item ID 1. Unity RNG parity remains open.",
            "disassembly_file": "research/evidence/native-checkprot-type0-disassembly.txt",
        },
        "prototype_update": {
            "modeled": "guardFormation.defense is now the exact state corresponding to native root.ints[\"def\"]. Protected hits subtract the truncated scaled attack; breaches clear defense to zero before capture fallout. The type-0 caller is scheduled only at the 36-xun year boundary, then applies the strict 1/3600 gate and fighttar/fightatk selection. Breach fallout updates raw native float keys and the mapped prototype item inventory when the snapshot is known.",
            "unresolved": [
                "Exact person.dead(-1) side effects beyond the mirrored live=false, attack zero, and event-2 histories; exact native history timestamps and surrounding runtime ordering also remain unverified.",
                "Original-app visible inventory rendering for grass0–7/rock0–7, native time import, UnityEngine.Random global-state parity, and controlled original-app runtime comparison remain unverified.",
                "UnityEngine.Random global-state parity and original-app runtime comparison.",
            ],
        },
        "instruction_words": words,
        "call_targets": {label: hex(target) for label, (_site, target) in calls.items()},
        "type1_buffer_copies": {
            "stub_address": hex(0x0197F928),
            "resolved_symbol": memcpy_stub_symbol,
            "resolution": "Mach-O __stubs section, LC_DYSYMTAB indirect-symbol table, and LC_SYMTAB string table",
            "calls": {label: hex(site) for label, site in memcpy_sites.items()},
            "return_value_copy_sites": [
                {"accessor": "Dictionary.Enumerator.get_Current", "site": hex(calls["root.checkprot_type1_copy_current_pair"][0]), "materialized": "KeyValuePair<System.Int32, person>"},
                {"accessor": "KeyValuePair.get_Value", "site": hex(calls["root.checkprot_type1_copy_person_value"][0]), "materialized": "person"},
                {"accessor": "KeyValuePair.get_Key", "site": hex(calls["root.checkprot_type1_copy_person_key"][0]), "materialized": "System.Int32 dictionary key"},
            ],
            "interpretation": "The three stack copies are IL2CPP by-value generic accessor return materialization. The final copied dictionary key is passed to root.checklive; the copies are not membership filters.",
        },
        "type1_atk_scale_literal": atk_literal,
        "type1_collection": {**type1_class, "generic_inst": person_dictionary_inst},
        "type1_method_refs": method_refs,
        "type1_method_ref_sites": type1_method_ref_sites,
        "disassembly_raw_pc_relative_pairs": {
            "type0": type0_raw_pc_relative_pairs,
            "type1_common": type1_common_raw_pc_relative_pairs,
            "type1_roster": type1_roster_raw_pc_relative_pairs,
            "type1_total": type1_raw_pc_relative_pairs,
            "authority": "UnityFramework raw ARM64 ADRP/ADD instruction words; Cpp2IL displayed ADRP targets are not trusted",
        },
        "checkprot_call_contexts": {
            "type0": {"caller": "root.addday", "site": "0x00BD1004", "type_argument": 0, "target_argument": "root.addday loop index"},
            "type1": {"caller": "person.addday", "site": "0x00B106C0", "type_argument": 1, "target_argument": 0},
        },
        "type0_resource_literals": type0_literals,
        "source_hashes": hashes,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "def_key": literals["root.checkprot"]["value"],
        "shared_literal_consumers": len(literals),
        "breach_defense_reset": "verified",
        "type1_formula": "verified; recipient roster and job gates resolved; injury applies when nativeFloats is known",
        "type1_collection": "dns.persons: Dictionary<int, person>",
        "type0_formula": "grass0-7/rock0-7; positive-only; three sampled attempts; amount=max(1,trunc(value*fraction))",
        "callers": "root.addday passes type=0; person.addday passes type=1",
        "checked_instruction_words": len(words),
        "checked_call_targets": len(calls),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
