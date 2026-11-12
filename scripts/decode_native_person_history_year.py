#!/usr/bin/env python3
"""Resolve per-person history payload and serialized-row construction."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from decode_native_calendar import metadata_literal
from decode_native_checkprot import (
    METADATA_TYPE_INFO,
    decode_usage_handle,
    metadata_string,
    metadata_table,
    read_qword,
    resolve_generic_inst,
    resolve_method_ref,
    resolve_type_info,
    target_pointer,
)
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA_REGISTRATION_VA,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYLIST_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mylist`1.cs"
MYARRAY_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/myarray`1.cs"
TYPE_INVENTORY = PROJECT / "research/evidence/il2cpp-game-types.json"
NATIVE_SAVE_FORMAT = PROJECT / "scripts/native_save_format.mjs"
CALENDAR_ANALYSIS = PROJECT / "research/evidence/native-calendar-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-person-history-year-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-history-year-disassembly.txt"

EXPECTED_PERSON_ISIL_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_ROOT_CS_SHA256 = "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15"
EXPECTED_PERSON_CS_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
EXPECTED_DNS_CS_SHA256 = "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701"
EXPECTED_MYLIST_CS_SHA256 = "384e1e48a2f9a05b1b085a9c5d6f58c21685bc0839331dffa088c4db05baabb5"
EXPECTED_MYARRAY_CS_SHA256 = "6bc724250d7ec61d10c08ae53a56aeddf6988e8b82eadcf2f31b4c96dfe04769"
EXPECTED_TYPE_INVENTORY_SHA256 = "fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb"
EXPECTED_NATIVE_SAVE_FORMAT_SHA256 = "684af66d34770ef75879eae09124c40fdec3dde84e6b02d0a3953b010a6a2ac2"
EXPECTED_CALENDAR_ANALYSIS_SHA256 = "46cfddd888deb81b988b88d60dd4b58a633c94faad9e1e926b8c3e436654d0e5"

ADRP_PC = 0x00B45378
ADD_PC = 0x00B4537C
STRING_GLOBAL_VA = 0x01E71D98
GET_ITEM_CALL_PC = 0x00B45384
GET_ITEM_ENTRY = 0x00B2B388
YEAR_STORE_PC = 0x00B4539C
PERSON_ADDHISTORY_ENTRY = 0x00B452A4
ARRAY_LENGTH_PLUS_ONE_PC = 0x00B453A4
ALLOCATE_ARRAY_PC = 0x00B453A8
PERSON_ID_LOAD_PC = 0x00B453BC
ROW_ID_STORE_PC = 0x00B453C0
COPY_SOURCE_PC = 0x00B453C4
COPY_DESTINATION_PC = 0x00B453C8
COPY_DESTINATION_OFFSET_PC = 0x00B453CC
ARRAY_COPY_PC = 0x00B453D4
PERSON_HISTORY_LOAD_PC = 0x00B453D8
PERSON_HISTORY_HELPER_PC = 0x00B453F0
JSON_PREP_PC = 0x00B45430
JSON_TOJSON_PC = 0x00B45438
JSON_ROW_COLLECTION_HELPER_PC = 0x00B45454
DNS_TYPEINFO_ADRP_PC = 0x00B452C8
DNS_TYPEINFO_ADD_PC = 0x00B452CC
JSON_ROW_TYPEINFO_ADRP_PC = 0x00B45414
JSON_ROW_TYPEINFO_ADD_PC = 0x00B45418
JSON_ROW_TYPEINFO_LOAD_PC = 0x00B45428
JSON_ROW_METHODREF_ADRP_PC = 0x00B45444
JSON_ROW_METHODREF_ADD_PC = 0x00B45448
JSON_SINK_DNS_CLASS_LOAD_PC = 0x00B45404
JSON_SINK_STATIC_FIELDS_LOAD_PC = 0x00B45408
JSON_SINK_SAVEINFOLOG_LOAD_PC = 0x00B4540C
JSON_SINK_RE_LIST_LOAD_PC = 0x00B4541C
JSON_SINK_ITEM_TRANSFER_PC = 0x00B45440
JSON_SINK_RECEIVER_TRANSFER_PC = 0x00B45450
JSON_COLLECTION_HELPER_ENTRY = 0x00B29F14
COLLECTION_VERSION_LOAD_PC = 0x00B29F74
COLLECTION_VERSION_INCREMENT_PC = 0x00B29F78
COLLECTION_VERSION_STORE_PC = 0x00B29F7C
COLLECTION_ITEMS_LOAD_PC = 0x00B29F80
COLLECTION_SIZE_LOAD_PC = 0x00B29F88
COLLECTION_CAPACITY_LOAD_PC = 0x00B29F8C
QSAVEGAME_DNS_TYPEINFO_ADRP_PC = 0x00B528D4
QSAVEGAME_DNS_TYPEINFO_ADD_PC = 0x00B528D8
QSAVEGAME_SAVEINFOLOG_STATIC_FIELDS_PC = 0x00B547D8
QSAVEGAME_SAVEINFOLOG_LOAD_PC = 0x00B547DC
QSAVEGAME_TOJSON_PC = 0x00B547E4
QSAVEGAME_SUBSTRING_PC = 0x00B547FC
QSAVEGAME_COMMA_ADRP_PC = 0x00B54810
QSAVEGAME_COMMA_ADD_PC = 0x00B54814
QSAVEGAME_CONCAT_COMMA_PC = 0x00B54820
QSAVEGAME_TABLE_PATH_ADRP_PC = 0x00B54840
QSAVEGAME_TABLE_PATH_ADD_PC = 0x00B54844
QSAVEGAME_CONCAT_TABLE_PATH_PC = 0x00B54850
QSAVEGAME_STREAM_WRITER_CTOR_PC = 0x00B54878
DNS_TYPEINFO_GLOBAL_VA = 0x01E3ACB0
JSON_ROW_TYPEINFO_GLOBAL_VA = 0x01E33BC8
JSON_ROW_METHODREF_GLOBAL_VA = 0x01E43C80
PERSONS_LOG_FILENAME = "/persons_log.sa"

EXPECTED_WORDS = {
    0x00B45370: 0xF9405500,  # LDR X0, [X8, #0xA8] (root.ints field)
    ADRP_PC: 0x90009968,     # ADRP X8, page containing the IL2CPP literal handle
    ADD_PC: 0x91366108,      # ADD X8, X8, #0xD98
    0x00B45380: 0xF9400101,  # LDR X1, [X8]
    GET_ITEM_CALL_PC: 0x97FF9801,
    YEAR_STORE_PC: 0xB9002260,  # STR W0, [X19, #0x20], payload array element 0
    ARRAY_LENGTH_PLUS_ONE_PC: 0x11000501,  # ADD W1, W8, #1
    ALLOCATE_ARRAY_PC: 0x97FC3D87,  # BL 0xA549C4, allocate Int32[length + 1]
    PERSON_ID_LOAD_PC: 0xB9402A88,  # LDR W8, [X20, #0x28], person.id
    ROW_ID_STORE_PC: 0xB90022A8,  # STR W8, [X21, #0x20], output array element 0
    COPY_SOURCE_PC: 0xAA1303E0,  # MOV X0, X19, caller payload
    COPY_DESTINATION_PC: 0xAA1503E1,  # MOV X1, X21, new row array
    COPY_DESTINATION_OFFSET_PC: 0x52800022,  # MOVZ W2, #1
    0x00B453D0: 0xD2800003,  # MOVZ X3, #0
    ARRAY_COPY_PC: 0x941100E3,  # BL 0xF85760, Array.CopyTo
    PERSON_HISTORY_LOAD_PC: 0xF9402A80,  # LDR X0, [X20, #0x50], person.history
    JSON_PREP_PC: 0x97FC3D8E,  # BL 0xA54A68, prepare row object for serialization
    0x00B45434: 0xD2800001,  # MOVZ X1, #0, JsonUtility.ToJson second argument
    DNS_TYPEINFO_ADRP_PC: 0xB00097B6,  # ADRP X22, dns TypeInfo global page
    DNS_TYPEINFO_ADD_PC: 0x9132C2D6,  # ADD X22, X22, #0xCB0
    JSON_ROW_TYPEINFO_ADRP_PC: 0xD0009769,  # ADRP X9, row-wrapper TypeInfo global page
    JSON_ROW_TYPEINFO_ADD_PC: 0x912F2129,  # ADD X9, X9, #0xBC8
    JSON_ROW_TYPEINFO_LOAD_PC: 0xF9400120,  # LDR X0, [X9]
    JSON_ROW_METHODREF_ADRP_PC: 0xD00097E8,  # ADRP X8, List<String>.Add MethodRef page
    JSON_ROW_METHODREF_ADD_PC: 0x91320108,  # ADD X8, X8, #0xC80
    JSON_SINK_DNS_CLASS_LOAD_PC: 0xF94002C8,  # LDR X8, [X22], dns Il2CppClass*
    JSON_SINK_STATIC_FIELDS_LOAD_PC: 0xF9405D08,  # LDR X8, [X8, #0xB8], Il2CppClass.static_fields
    JSON_SINK_SAVEINFOLOG_LOAD_PC: 0xF9405908,  # LDR X8, [X8, #0xB0], dns.saveinfolog
    JSON_SINK_RE_LIST_LOAD_PC: 0xF9400913,  # LDR X19, [X8, #0x10], mylist<String>.re
    JSON_TOJSON_PC: 0x942FE612,  # BL 0x173EC80, JsonUtility.ToJson
    JSON_SINK_ITEM_TRANSFER_PC: 0xAA0003E1,  # MOV X1, X0, JSON string -> collection item
    JSON_SINK_RECEIVER_TRANSFER_PC: 0xAA1303E0,  # MOV X0, X19, collection -> receiver
    JSON_ROW_COLLECTION_HELPER_PC: 0x97FF92B0,  # BL 0xB29F14
    COLLECTION_VERSION_LOAD_PC: 0xB9401C08,  # LDR W8, [X0, #0x1C]
    COLLECTION_VERSION_INCREMENT_PC: 0x11000508,  # ADD W8, W8, #1
    COLLECTION_VERSION_STORE_PC: 0xB9001C08,  # STR W8, [X0, #0x1C]
    COLLECTION_ITEMS_LOAD_PC: 0xF9400817,  # LDR X23, [X0, #0x10]
    COLLECTION_SIZE_LOAD_PC: 0xB9801819,  # LDRSW X25, [X0, #0x18]
    COLLECTION_CAPACITY_LOAD_PC: 0xB9401AE8,  # LDR W8, [X23, #0x18]
    QSAVEGAME_DNS_TYPEINFO_ADRP_PC: 0x90009758,  # ADRP X24, dns TypeInfo global page
    QSAVEGAME_DNS_TYPEINFO_ADD_PC: 0x9132C318,  # ADD X24, X24, #0xCB0
    QSAVEGAME_SAVEINFOLOG_STATIC_FIELDS_PC: 0xF9405C08,  # LDR X8, [X0, #0xB8]
    QSAVEGAME_SAVEINFOLOG_LOAD_PC: 0xF9405900,  # LDR X0, [X8, #0xB0]
    QSAVEGAME_TOJSON_PC: 0x942FA927,  # BL 0x173EC80, JsonUtility.ToJson
    QSAVEGAME_SUBSTRING_PC: 0x940AB7C2,  # BL 0xE02704, String.Substring
    QSAVEGAME_COMMA_ADRP_PC: 0xB0009828,  # ADRP X8, comma literal global page
    QSAVEGAME_COMMA_ADD_PC: 0x9117C108,  # ADD X8, X8, #0x5F0
    QSAVEGAME_CONCAT_COMMA_PC: 0x940A7F93,  # BL 0xDF466C, String.Concat
    QSAVEGAME_TABLE_PATH_ADRP_PC: 0xB0009828,  # ADRP X8, persons_log path literal page
    QSAVEGAME_TABLE_PATH_ADD_PC: 0x91396108,  # ADD X8, X8, #0xE58
    QSAVEGAME_CONCAT_TABLE_PATH_PC: 0x940A7F87,  # BL 0xDF466C, String.Concat
    QSAVEGAME_STREAM_WRITER_CTOR_PC: 0x940D403F,  # BL 0xEA4974, StreamWriter constructor
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def require_hash(name: str, data: bytes, expected: str) -> str:
    actual = digest(data)
    if actual != expected:
        raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {actual}")
    return actual


def method_body(text: str, signature: str) -> str:
    header = f"Method: {signature}"
    starts = [index for index, line in enumerate(text.splitlines()) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one Cpp2IL method {header!r}, found {len(starts)}")
    lines = text.splitlines()
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def resolve_typeinfo_generic_inst(binary: bytes, metadata: bytes,
                                  segments: list[tuple[int, int, int, str]],
                                  storage_address: int) -> dict:
    """Resolve a TypeInfo usage whose Il2CppType is GENERICINST."""
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, storage_address, 8))[0]
    usage_kind, type_index = decode_usage_handle(handle)
    if usage_kind != METADATA_TYPE_INFO:
        raise ValueError(f"expected TypeInfo usage at {storage_address:#x}, got kind {usage_kind}")

    registration_offset = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    type_count = struct.unpack_from("<Q", binary, registration_offset + 6 * 8)[0]
    type_list = target_pointer(struct.unpack_from("<Q", binary, registration_offset + 7 * 8)[0])
    if type_index >= type_count:
        raise ValueError(f"TypeInfo index {type_index} exceeds MetadataRegistration count {type_count}")
    type_pointer = target_pointer(read_qword(binary, segments, type_list + type_index * 8))
    type_offset = file_offset_for_va(segments, type_pointer, 12)
    generic_class_pointer = target_pointer(struct.unpack_from("<Q", binary, type_offset)[0])
    type_bits = struct.unpack_from("<I", binary, type_offset + 8)[0]
    il2cpp_type = (type_bits >> 16) & 0xFF
    if il2cpp_type != 0x15:  # IL2CPP_TYPE_GENERICINST
        raise ValueError(f"expected GENERICINST TypeInfo, got IL2CPP type {il2cpp_type:#x}")

    # Unity 2021+ Il2CppGenericClass layout: base Il2CppType, class inst,
    # method inst, cached class. The generic-inst record is pointer-count + type pointers.
    generic_offset = file_offset_for_va(segments, generic_class_pointer, 32)
    base_type_pointer, class_inst_pointer, method_inst_pointer, _cached_class = struct.unpack_from(
        "<QQQQ", binary, generic_offset
    )
    base_type_pointer = target_pointer(base_type_pointer)
    base_type_offset = file_offset_for_va(segments, base_type_pointer, 12)
    base_data = struct.unpack_from("<Q", binary, base_type_offset)[0]
    base_bits = struct.unpack_from("<I", binary, base_type_offset + 8)[0]
    base_kind = (base_bits >> 16) & 0xFF
    if base_kind not in (0x11, 0x12):  # VALUETYPE or CLASS
        raise ValueError(f"generic base type is not a class/value type: {base_kind:#x}")
    class_index = base_data & 0xFFFFFFFF
    types_start, types_size = metadata_table(metadata, 19)
    if types_size % 88 or class_index >= types_size // 88:
        raise ValueError(f"generic base class index {class_index} is out of metadata bounds")
    type_row = types_start + class_index * 88
    type_name_index, namespace_index = struct.unpack_from("<ii", metadata, type_row)
    string_table = metadata_table(metadata, 2)
    base_name = metadata_string(metadata, string_table, type_name_index)
    namespace = metadata_string(metadata, string_table, namespace_index)
    base_name = f"{namespace}.{base_name}" if namespace else base_name

    class_inst_pointer = target_pointer(class_inst_pointer)
    class_inst_offset = file_offset_for_va(segments, class_inst_pointer, 16)
    argument_count, argument_table = struct.unpack_from("<QQ", binary, class_inst_offset)
    if argument_count > 16:
        raise ValueError(f"unexpected generic instantiation arity {argument_count}")
    argument_table = target_pointer(argument_table)
    arguments = []
    for index in range(argument_count):
        argument_pointer = target_pointer(read_qword(binary, segments, argument_table + index * 8))
        argument_offset = file_offset_for_va(segments, argument_pointer, 12)
        argument_data = struct.unpack_from("<Q", binary, argument_offset)[0]
        argument_bits = struct.unpack_from("<I", binary, argument_offset + 8)[0]
        argument_kind = (argument_bits >> 16) & 0xFF
        if argument_kind == 0x08:
            arguments.append("System.Int32")
        elif argument_kind == 0x0E:
            arguments.append("System.String")
        else:
            arguments.append(f"IL2CPP_TYPE_{argument_kind:02X}:{argument_data:#x}")

    return {
        "usage_global": hex(storage_address),
        "encoded_usage": hex(handle),
        "usage_kind": "TypeInfo",
        "metadata_usage_index": type_index,
        "type_pointer": hex(type_pointer),
        "il2cpp_type": il2cpp_type,
        "generic_class_pointer": hex(generic_class_pointer),
        "base_class_metadata_index": class_index,
        "base_class": base_name,
        "class_inst_pointer": hex(class_inst_pointer),
        "method_inst_pointer": hex(target_pointer(method_inst_pointer)),
        "arguments": arguments,
        "constructed_type": f"{base_name}<{', '.join(arguments)}>",
    }


def decode_string_literal_global(binary: bytes, metadata: bytes,
                                 segments: list[tuple[int, int, int, str]],
                                 storage_address: int) -> dict:
    handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, storage_address, 8))[0]
    usage_kind, literal_index = decode_usage_handle(handle)
    if usage_kind != 5:
        raise ValueError(f"expected StringLiteral usage at {storage_address:#x}, got kind {usage_kind}")
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    return {
        "global_va": hex(storage_address),
        "encoded_usage": hex(handle),
        "usage_kind": "StringLiteral",
        "literal_index": literal_index,
        "literal": literal,
        "utf8_byte_length": byte_length,
        "metadata_data_index": data_index,
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    person_isil = PERSON_ISIL.read_bytes()
    root_isil = ROOT_ISIL.read_bytes()
    root_cs = ROOT_CS.read_bytes()
    person_cs = PERSON_CS.read_bytes()
    dns_cs = DNS_CS.read_bytes()
    mylist_cs = MYLIST_CS.read_bytes()
    myarray_cs = MYARRAY_CS.read_bytes()
    type_inventory_bytes = TYPE_INVENTORY.read_bytes()
    native_save_format = NATIVE_SAVE_FORMAT.read_bytes()
    calendar_bytes = CALENDAR_ANALYSIS.read_bytes()

    source_hashes = {
        "unity_framework": require_hash("UnityFramework", binary, EXPECTED_UNITY_SHA256),
        "global_metadata": require_hash("global-metadata.dat", metadata, EXPECTED_METADATA_SHA256),
        "cpp2il_person_isil": require_hash("Cpp2IL person ISIL", person_isil, EXPECTED_PERSON_ISIL_SHA256),
        "cpp2il_root_isil": require_hash("Cpp2IL root ISIL", root_isil, EXPECTED_ROOT_ISIL_SHA256),
        "diffable_root_cs": require_hash("DiffableCs root.cs", root_cs, EXPECTED_ROOT_CS_SHA256),
        "diffable_person_cs": require_hash("DiffableCs person.cs", person_cs, EXPECTED_PERSON_CS_SHA256),
        "diffable_dns_cs": require_hash("DiffableCs dns.cs", dns_cs, EXPECTED_DNS_CS_SHA256),
        "diffable_mylist_cs": require_hash("DiffableCs mylist`1.cs", mylist_cs, EXPECTED_MYLIST_CS_SHA256),
        "diffable_myarray_cs": require_hash("DiffableCs myarray`1.cs", myarray_cs, EXPECTED_MYARRAY_CS_SHA256),
        "il2cpp_game_type_inventory": require_hash(
            "IL2CPP game type inventory", type_inventory_bytes, EXPECTED_TYPE_INVENTORY_SHA256
        ),
        "native_save_format_parser": require_hash(
            "native save format parser", native_save_format, EXPECTED_NATIVE_SAVE_FORMAT_SHA256
        ),
        "native_calendar_analysis": require_hash(
            "native calendar analysis", calendar_bytes, EXPECTED_CALENDAR_ANALYSIS_SHA256
        ),
    }

    root_text = root_cs.decode("utf-8")
    person_text = person_cs.decode("utf-8")
    dns_text = dns_cs.decode("utf-8")
    mylist_text = mylist_cs.decode("utf-8")
    myarray_text = myarray_cs.decode("utf-8")
    native_save_format_text = native_save_format.decode("utf-8")
    type_inventory = json.loads(type_inventory_bytes)
    if "public mydicint ints; //Field offset: 0xA8" not in root_text:
        raise ValueError("root.ints field offset changed")
    if "public List<Int32[]> history; //Field offset: 0x50" not in person_text:
        raise ValueError("person.history field offset changed")
    if "public static mylist<String> saveinfolog; //Field offset: 0xB0" not in dns_text:
        raise ValueError("dns.saveinfolog field type/offset changed")
    if "public List<T> re;" not in mylist_text:
        raise ValueError("mylist<T>.re no longer wraps List<T>")
    if "public T[] re;" not in myarray_text:
        raise ValueError("myarray<T>.re no longer wraps T[]")
    for required in (
        "function decodeSerializedRecord(record)",
        "JSON.parse(trimmed)",
        "function decodeNativeSaveTable(jsonText",
        "records: parsed.records.map(decodeSerializedRecord)",
        "the surrounding object and array brackets stripped",
    ):
        if required not in native_save_format_text:
            raise ValueError(f"native save parser record-unwrapping behavior changed: {required}")

    person_isil_text = person_isil.decode("utf-8")
    isil_method = method_body(person_isil_text, "System.Void addhistory(System.Int32[] list)")
    for required in (
        "Method: System.Void addhistory(System.Int32[] list)",
        "0x00B452A4 SUB X31",
        "0x00B45370 LDR X0, [X8 + 0xA8]",
        "0x00B45384 BL 0xB2B388",
        "0x00B4539C STR W0, [X19 + 0x20]",
        "0x00B453A4 ADD W1, W8, 0x1",
        "0x00B453A8 BL 0xA549C4",
        "0x00B453BC LDR W8, [X20 + 0x28]",
        "0x00B453C0 STR W8, [X21 + 0x20]",
        "0x00B453D4 BL 0xF85760",
        "0x00B453D8 LDR X0, [X20 + 0x50]",
        "0x00B453EC MOV X1, X19",
        "0x00B453F0 BL 0xB29F14",
        "0x00B45404 LDR X8, [X22]",
        "0x00B45408 LDR X8, [X8 + 0xB8]",
        "0x00B4540C LDR X8, [X8 + 0xB0]",
        "0x00B4541C LDR X19, [X8 + 0x10]",
        "0x00B45430 BL 0xA54A68",
        "0x00B45434 MOVZ X1, 0x0",
        "0x00B45438 BL 0x173EC80",
        "0x00B45440 MOV X1, X0",
        "0x00B45450 MOV X0, X19",
        "0x00B45454 BL 0xB29F14",
        "Call Array.CopyTo, X0, X1, X2",
        "Call JsonUtility.ToJson, X0",
    ):
        if required not in isil_method:
            raise ValueError(f"person.addhistory Cpp2IL method is missing expected anchor: {required}")

    root_isil_text = root_isil.decode("utf-8")
    qsavegame_method = method_body(root_isil_text, "System.Boolean qsavegame()")
    for required in (
        "Method: System.Boolean qsavegame()",
        "0x00B528D4 ADRP X24",
        "0x00B528D8 ADD X24, X24, 0xCB0",
        "0x00B547D8 LDR X8, [X0 + 0xB8]",
        "0x00B547DC LDR X0, [X8 + 0xB0]",
        "0x00B547E4 BL 0x173EC80",
        "0x00B547FC BL 0xE02704",
        "0x00B54810 ADRP X8",
        "0x00B54814 ADD X8, X8, 0x5F0",
        "0x00B54820 BL 0xDF466C",
        "0x00B54840 ADRP X8",
        "0x00B54844 ADD X8, X8, 0xE58",
        "0x00B54850 BL 0xDF466C",
        "0x00B54878 BL 0xEA4974",
        "0x00B548A0 BLR X9",
    ):
        if required not in qsavegame_method:
            raise ValueError(f"root.qsavegame Cpp2IL method is missing expected anchor: {required}")

    append_helper_method = method_body(person_isil_text, "System.Void addday()")
    for required in (
        "0x00B29F74 LDR W8, [X0 + 0x1C]",
        "0x00B29F78 ADD W8, W8, 0x1",
        "0x00B29F7C STR W8, [X0 + 0x1C]",
        "0x00B29F80 LDR X23, [X0 + 0x10]",
        "0x00B29F88 LDRSW X25, [X0 + 0x18]",
        "0x00B29F8C LDR W8, [X23 + 0x18]",
    ):
        if required not in append_helper_method:
            raise ValueError(f"native collection-append helper changed: {required}")

    segments = macho_segments(binary)
    raw_words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        raw_words[hex(address)] = hex(actual)

    string_global_va = add_target(binary, ADD_PC, 8, adrp_target(binary, ADRP_PC, 8))
    if string_global_va != STRING_GLOBAL_VA:
        raise ValueError(f"person.addhistory string global changed: expected {STRING_GLOBAL_VA:#x}, got {string_global_va:#x}")
    dns_typeinfo_global_va = add_target(
        binary, DNS_TYPEINFO_ADD_PC, 22, adrp_target(binary, DNS_TYPEINFO_ADRP_PC, 22)
    )
    qsavegame_dns_typeinfo_global_va = add_target(
        binary, QSAVEGAME_DNS_TYPEINFO_ADD_PC, 24,
        adrp_target(binary, QSAVEGAME_DNS_TYPEINFO_ADRP_PC, 24),
    )
    row_typeinfo_global_va = add_target(
        binary, JSON_ROW_TYPEINFO_ADD_PC, 9, adrp_target(binary, JSON_ROW_TYPEINFO_ADRP_PC, 9)
    )
    row_methodref_global_va = add_target(
        binary, JSON_ROW_METHODREF_ADD_PC, 8,
        adrp_target(binary, JSON_ROW_METHODREF_ADRP_PC, 8),
    )
    comma_global_va = add_target(
        binary, QSAVEGAME_COMMA_ADD_PC, 8,
        adrp_target(binary, QSAVEGAME_COMMA_ADRP_PC, 8),
    )
    table_path_global_va = add_target(
        binary, QSAVEGAME_TABLE_PATH_ADD_PC, 8,
        adrp_target(binary, QSAVEGAME_TABLE_PATH_ADRP_PC, 8),
    )
    resolved_globals = {
        "dns_typeinfo": dns_typeinfo_global_va,
        "qsavegame_dns_typeinfo": qsavegame_dns_typeinfo_global_va,
        "json_row_typeinfo": row_typeinfo_global_va,
        "list_add_methodref": row_methodref_global_va,
        "qsavegame_comma_literal": comma_global_va,
        "qsavegame_persons_log_path_literal": table_path_global_va,
    }
    expected_globals = {
        "dns_typeinfo": DNS_TYPEINFO_GLOBAL_VA,
        "qsavegame_dns_typeinfo": DNS_TYPEINFO_GLOBAL_VA,
        "json_row_typeinfo": JSON_ROW_TYPEINFO_GLOBAL_VA,
        "list_add_methodref": JSON_ROW_METHODREF_GLOBAL_VA,
        "qsavegame_comma_literal": 0x001E595F0,
        "qsavegame_persons_log_path_literal": 0x001E59E58,
    }
    for name, expected in expected_globals.items():
        if resolved_globals[name] != expected:
            raise ValueError(
                f"raw ARM64 address for {name} changed: expected {expected:#x}, got {resolved_globals[name]:#x}"
            )

    type_inventory = json.loads(type_inventory_bytes)
    dns_type_info = resolve_type_info(binary, metadata, segments, type_inventory, dns_typeinfo_global_va)
    if dns_type_info.get("class_name") != "dns":
        raise ValueError(f"history/saver static TypeInfo no longer resolves to dns: {dns_type_info}")
    row_wrapper_type = resolve_typeinfo_generic_inst(
        binary, metadata, segments, row_typeinfo_global_va
    )
    if (row_wrapper_type.get("base_class") != "myarray`1"
            or row_wrapper_type.get("arguments") != ["System.Int32"]):
        raise ValueError(f"person.addhistory JSON wrapper type changed: {row_wrapper_type}")
    saveinfolog_add = resolve_method_ref(binary, metadata, segments, row_methodref_global_va)
    if (saveinfolog_add.get("declaring_type") != "System.Collections.Generic.List`1"
            or saveinfolog_add.get("method_name") != "Add"):
        raise ValueError(f"serialized-history sink is no longer List<T>.Add: {saveinfolog_add}")
    saveinfolog_add_inst = resolve_generic_inst(
        binary, segments, type_inventory, saveinfolog_add["generic_class_inst_index"]
    )
    if saveinfolog_add_inst.get("arguments") != ["IL2CPP_TYPE_0E:0x63"]:
        raise ValueError(f"serialized-history sink List<T> element type changed: {saveinfolog_add_inst}")
    saveinfolog_element_type = "System.String"

    comma_literal = decode_string_literal_global(binary, metadata, segments, comma_global_va)
    persons_log_path_literal = decode_string_literal_global(
        binary, metadata, segments, table_path_global_va
    )
    if comma_literal.get("literal") != ",":
        raise ValueError(f"qsavegame no longer appends a comma between history rows: {comma_literal}")
    if persons_log_path_literal.get("literal") != PERSONS_LOG_FILENAME:
        raise ValueError(f"qsavegame table path changed: {persons_log_path_literal}")

    if branch_target(binary, segments, GET_ITEM_CALL_PC) != GET_ITEM_ENTRY:
        raise ValueError("person.addhistory no longer calls mydicint.get_Item at the expected site")
    expected_calls = {
        ALLOCATE_ARRAY_PC: 0x00A549C4,
        ARRAY_COPY_PC: 0x00F85760,
        PERSON_HISTORY_HELPER_PC: 0x00B29F14,
        JSON_PREP_PC: 0x00A54A68,
        JSON_TOJSON_PC: 0x0173EC80,
        JSON_ROW_COLLECTION_HELPER_PC: JSON_COLLECTION_HELPER_ENTRY,
        QSAVEGAME_TOJSON_PC: 0x0173EC80,
        QSAVEGAME_SUBSTRING_PC: 0x00E02704,
        QSAVEGAME_CONCAT_COMMA_PC: 0x00DF466C,
        QSAVEGAME_CONCAT_TABLE_PATH_PC: 0x00DF466C,
        QSAVEGAME_STREAM_WRITER_CTOR_PC: 0x00EA4974,
    }
    for call_pc, expected_target in expected_calls.items():
        if branch_target(binary, segments, call_pc) != expected_target:
            raise ValueError(
                f"person.addhistory call target changed at {call_pc:#x}: "
                f"expected {expected_target:#x}"
            )

    string_file_offset = file_offset_for_va(segments, string_global_va, 8)
    encoded_usage = struct.unpack_from("<Q", binary, string_file_offset)[0]
    usage_kind = (encoded_usage & 0xE0000000) >> 29
    literal_index = (encoded_usage & 0x1FFFFFFF) >> 1
    if usage_kind != 5:
        raise ValueError(f"expected IL2CPP StringLiteral usage kind 5, got {usage_kind}")
    literal, literal_byte_length, literal_data_index = metadata_literal(metadata, literal_index)
    if literal != "year":
        raise ValueError(f"expected the person.addhistory dictionary key 'year', got {literal!r}")

    calendar = json.loads(calendar_bytes)
    date_mapping = calendar["native_date_mapping"]
    year_rule = date_mapping["year"]
    first_event_cache = date_mapping.get("first_processed_event12_year_cache", {})
    if year_rule.get("native_key") != "year" or year_rule.get("formula") != "floor(time / 36) + 1":
        raise ValueError("hash-pinned calendar evidence no longer derives year = floor(time / 36) + 1")
    if (first_event_cache.get("status") != "DERIVED_FOR_FRESH_AND_LOAD_INITIALIZATION_PATHS"
            or first_event_cache.get("fresh_game_value") != 1):
        raise ValueError("first processed event year cache is no longer derived from startup paths")
    if date_mapping["counter"].get("key") != "time":
        raise ValueError("calendar time counter key changed")

    analysis = {
        "status": "PERSON_HISTORY_AND_PERSONS_LOG_SERIALIZATION_BINDING_CONFIRMED",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unity_framework_sha256": source_hashes["unity_framework"],
        },
        "method": {
            "name": "person.addhistory(System.Int32[] list)",
            "entry_va": hex(PERSON_ADDHISTORY_ENTRY),
            "dictionary_field": "root.ints",
            "dictionary_field_offset": "0xA8",
            "root_instance_resolution": {
                "global_typeinfo_va": hex(dns_typeinfo_global_va),
                "typeinfo": dns_type_info,
                "path": "dns TypeInfo -> Il2CppClass.static_fields (+0xB8) -> dns.root0 (+0x28) -> root.ints (+0xA8)",
            },
            "lookup_helper": "mydicint.get_Item(System.String)",
            "lookup_helper_entry_va": hex(GET_ITEM_ENTRY),
            "lookup_key": "year",
            "key_string_global_va": hex(string_global_va),
            "key_string_file_offset": hex(string_file_offset),
            "key_usage_handle": hex(encoded_usage),
            "key_usage_kind": "StringLiteral",
            "key_metadata_literal_index": literal_index,
            "key_metadata_data_index": literal_data_index,
            "key_utf8_byte_length": literal_byte_length,
            "writes_lookup_result_to": "the caller-supplied history payload array element 0 (data offset +0x20)",
            "personal_history_field": "person.history",
            "personal_history_field_offset": "0x50",
            "personal_history_payload": "The mutated caller array is passed to helper 0xB29F14 with person.history as its receiver; the selected-person formatter independently enumerates this field and dispatches on payload element 1.",
            "constructed_json_row": {
                "input_condition": "nonempty caller-supplied Int32[] payload",
                "allocation": "new Int32[payload.Length + 1]",
                "element_0": "person.id from field offset 0x28",
                "payload_copy": "Array.CopyTo copies the complete mutated payload to output element 1",
                "derived_shape": "[person.id, root.ints['year'], payload[1], payload[2], ...]",
                "json_wrapper_type": row_wrapper_type,
                "json_wrapper_field": "myarray<T>.re is T[]; the Int32[] is wrapped as myarray<System.Int32>",
                "serialized_record_shape": "{\"re\":[person.id, year, event-code, tail...]} (derived from the resolved myarray<Int32> type and JsonUtility.ToJson call)",
                "serialization": "The constructed Int32[] is passed through helper 0xA54A68 with TypeInfo myarray<System.Int32>; its JSON string is passed to List<String>.Add on dns.saveinfolog.",
                "collection_table_identity": "confirmed: root.qsavegame serializes dns.saveinfolog into persons_log.sa as a comma-separated JSON record sequence",
            },
            "serialized_json_sink": {
                "json_tojson_call_va": hex(JSON_TOJSON_PC),
                "collection_append_call_va": hex(JSON_ROW_COLLECTION_HELPER_PC),
                "collection_helper_entry_va": hex(JSON_COLLECTION_HELPER_ENTRY),
                "json_item_register_flow": "JsonUtility.ToJson returns in X0; 0xB45440 moves that value to X1 for the collection helper",
                "collection_receiver_register_flow": "dns TypeInfo -> Il2CppClass.static_fields (+0xB8) -> dns.saveinfolog (+0xB0) -> mylist<String>.re List<String> (+0x10); receiver is X19, moved to X0",
                "collection_type": {
                    "owner_field": "dns.saveinfolog",
                    "owner_field_type": "mylist<String>",
                    "list_add_method": saveinfolog_add,
                    "list_generic_instantiation": saveinfolog_add_inst,
                    "element_type": saveinfolog_element_type,
                },
                "helper_layout_observed": {
                    "version_offset": "0x1C (load, increment, store)",
                    "items_offset": "0x10",
                    "size_offset": "0x18",
                    "capacity_read_from_items_array_offset": "0x18",
                    "interpretation": "List<String>.Add; the JSON string is appended to dns.saveinfolog.re",
                },
                "persons_log_table_identity": "confirmed by the matching root.qsavegame writer path",
            },
            "confidence": "derived from hash-pinned raw ARM64, IL2CPP metadata, and Cpp2IL method identity",
        },
        "save_serialization_binding": {
            "status": "CONFIRMED",
            "writer_method": "root.qsavegame()",
            "writer_entry_va": "0xB528A8",
            "dns_typeinfo_global_va": hex(qsavegame_dns_typeinfo_global_va),
            "static_field_source": "dns.saveinfolog at static field offset +0xB0",
            "json_call_va": hex(QSAVEGAME_TOJSON_PC),
            "envelope_removal": {
                "call_va": hex(QSAVEGAME_SUBSTRING_PC),
                "start_index": 7,
                "length": "JsonUtility.ToJson result length - 9",
                "effect": "removes the surrounding {\"re\":[ and ]} wrapper from mylist<String>",
            },
            "row_separator": comma_literal,
            "output_path_suffix": persons_log_path_literal,
            "output_file": "persons_log.sa",
            "writer": "StreamWriter constructed for Application.persistentDataPath + /persons_log.sa; the comma-separated record sequence is written through StreamWriter.Write",
            "native_parser_match": {
                "source_hash": source_hashes["native_save_format_parser"],
                "table_reader": "decodeNativeSaveTable accepts a bare JSON sequence, including the trailing comma",
                "record_reader": "decodeSerializedRecord parses each JSON string into its object form",
                "decoded_row_shape": "object with re: number[]",
                "observed_installed_table_shape": "persons_log records have field re with numeric arrays",
                "binding": "The addhistory JSON record is appended to dns.saveinfolog, qsavegame writes that list as persons_log.sa, and the local parser decodes each string into the observed persons_log.re record shape.",
            },
            "authority": "Hash-pinned shipped ARM64, IL2CPP TypeInfo/MethodRef tables, Cpp2IL method identity, and the hash-pinned native save parser",
        },
        "calendar_semantics": {
            "time_counter_key": "time",
            "year_key": "year",
            "year_formula": "floor(time / 36) + 1",
            "history_header_precision": "year value only; the decoded header does not encode month or xun",
            "evidence": "research/evidence/native-calendar-analysis.json",
            "event12_call_order": "mainloop0 -> ctoday -> ccrect1 -> person.addhistory, then mainloop0 -> showlrect0 -> root.redate, then root.addday; see native-time-loop-analysis.json",
            "event12_cache_interpretation": "The ccrect1 event-12 path reads the year cache left by the preceding redate call. Verified startup handlers refresh it before the first processed xun: fresh games read 1; loaded games read floor(loaded_time / 36) + 1.",
            "confidence": "derived from shipped ARM64 and hash-pinned calendar evidence",
        },
        "persons_log_binding": {
            "status": "confirmed",
            "note": "person.addhistory serializes myarray<System.Int32> records into dns.saveinfolog.re (List<String>); root.qsavegame strips the list envelope, appends comma-separated rows, and writes /persons_log.sa. The native parser unwraps each JSON string into the observed persons_log.re numeric-array row.",
        },
        "source_hashes": source_hashes,
        "raw_arm64_instruction_words": raw_words,
        "resolved_global_addresses": {name: hex(value) for name, value in resolved_globals.items()},
        "decoder": {
            "method": "Verify exact target hashes; decode raw ARM64 ADRP/ADD globals and BL targets; resolve TypeInfo and MethodRef usages through v31 registration tables; then verify the JSON list writer, separator, filename literal, and parser behavior.",
            "Cpp2IL_caveat": "Cpp2IL's rendered ADRP page annotations for these sites are not used for address resolution; several do not match the raw ARM64 page target. The script derives addresses from instruction words.",
        },
        "limitations": [
            "The ccrect1 event-12 path reads root.ints['year'] before the next redate refresh; the first value is derived for the observed startgame1 and preloopgame paths, while other event paths remain unverified.",
            "The person.history input payload is [year, event-code, ...] at the formatter boundary; the separate JSON row constructed by person.addhistory is [person.id, year, event-code, ...]. Month/xun and trailing-field meanings remain unresolved.",
            "The persons_log persistence binding is statically confirmed, but controlled original-app output comparison and exact UI parity have not been performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + "\n")

    excerpt = f"""person.addhistory payload and JSON-row construction
==================================================

Target
------
  /Applications/建立门派.app/Wrapper/ProductName.app
  bundle com.hydrozoa.bac, version 1.368, build 4, ARM64
  UnityFramework SHA-256: {source_hashes['unity_framework']}
  global-metadata.dat SHA-256: {source_hashes['global_metadata']}

Raw ARM64 path
--------------
  0x00B452C8–0x00B452CC               raw ADRP/ADD -> dns TypeInfo global
  0x00B45360  LDR X0, [X22]             dns Il2CppClass*
  0x00B45364  LDR X8, [X0, #0xB8]       Il2CppClass.static_fields
  0x00B45368  LDR X8, [X8, #0x28]       dns.root0
  0x00B45370  LDR X0, [X8, #0xA8]       root.ints
  0x00B45378  ADRP X8, page(year handle)
  0x00B4537C  ADD X8, X8, #0xD98
  0x00B45380  LDR X1, [X8]
  0x00B45384  BL 0x00B2B388             mydicint.get_Item
  0x00B4539C  STR W0, [X19, #0x20]      history payload element 0
  0x00B453A4  ADD W1, W8, #1            new row length = payload length + 1
  0x00B453A8  BL 0x00A549C4             allocate new Int32[]
  0x00B453BC  LDR W8, [X20, #0x28]      person.id
  0x00B453C0  STR W8, [X21, #0x20]      new row element 0 = person.id
  0x00B453C4  MOV X0, X19               source = mutated payload
  0x00B453C8  MOV X1, X21               destination = new row
  0x00B453CC  MOVZ W2, #1               copy starts at destination element 1
  0x00B453D4  BL 0x00F85760             Array.CopyTo
  0x00B453D8  LDR X0, [X20, #0x50]      person.history receiver
  0x00B453EC  MOV X1, X19               mutated payload argument
  0x00B453F0  BL 0x00B29F14             history collection helper
  0x00B45414–0x00B45418               raw ADRP/ADD -> myarray<Int32> TypeInfo
  0x00B45420  LDR X8, [X31, #0x8]       constructed row array
  0x00B45424  STR X8, [X31]             prepare row argument
  0x00B45428  LDR X0, [X9]              myarray<Int32> TypeInfo
  0x00B4542C  ADD X1, X31, #0           row argument address
  0x00B45430  BL 0x00A54A68             wrap row in myarray<Int32>{{re: Int32[]}}
  0x00B45434  MOVZ X1, #0               JsonUtility.ToJson second argument
  0x00B45438  BL 0x0173EC80             JsonUtility.ToJson helper return
  0x00B45404–0x00B4541C               dns TypeInfo -> static_fields +0xB8 -> saveinfolog +0xB0 -> List<String> +0x10
  0x00B45440  MOV X1, X0               serialized JSON becomes collection item
  0x00B45444–0x00B45448               raw ADRP/ADD -> List<String>.Add MethodRef
  0x00B45450  MOV X0, X19               dns.saveinfolog.re receiver
  0x00B45454  BL 0x00B29F14             List<String>.Add
  0x00B29F74–0x00B29F8C               version +0x1C; items +0x10; size +0x18; capacity check

qsavegame persistence path
--------------------------
  0x00B547D4–0x00B547DC               dns TypeInfo -> static_fields -> dns.saveinfolog
  0x00B547E4  BL 0x0173EC80             JsonUtility.ToJson(dns.saveinfolog)
  0x00B547FC  BL 0x00E02704             String.Substring(7, length - 9)
  0x00B54810–0x00B54814               literal "," appended between records
  0x00B54840–0x00B54844               literal "/persons_log.sa"
  0x00B54878  BL 0x00EA4974             StreamWriter(path, append: true)
  0x00B548A0  BLR X9                    StreamWriter.Write(record sequence)

The raw ADRP/ADD pair resolves to global VA {string_global_va:#x}, file offset
{string_file_offset:#x}. Its 64-bit usage handle {encoded_usage:#x} is an
IL2CPP StringLiteral (index {literal_index}), decoded from global-metadata.dat
as {literal!r}. Raw ADRP/ADD decoding resolves the singleton to the dns TypeInfo
global, rather than using Cpp2IL's rendered ADRP page annotation. The method
loads dns.root0, reads root.ints["year"], and stores that value in element 0 of
the caller-supplied personal-history payload. It then creates a second array
with person.id at element 0 and copies the full payload starting at element 1,
yielding [person.id, year, event-code, tail...]. The selected-person
person.history List<Int32[]> receives the payload.

For the separate save row, the hash-pinned TypeInfo at 0x{row_typeinfo_global_va:x}
resolves to myarray<System.Int32>; its re field is Int32[]. JsonUtility.ToJson
serializes that wrapper, and the hash-pinned MethodRef at
0x{row_methodref_global_va:x} resolves to List<System.String>.Add. Its receiver
is dns.saveinfolog.re. In root.qsavegame, the same dns TypeInfo path loads
dns.saveinfolog, serializes the wrapper, strips the surrounding {{"re":[ and ]}}
using Substring(7, length - 9), appends a comma, and writes the row sequence to
Application.persistentDataPath + {persons_log_path_literal['literal']!r}.
The native table parser accepts this bare comma-separated JSON sequence and
parses each serialized string into an object with a numeric re array. This
confirms the direct persons_log binding and matches the installed archive
table's observed record shape.

The separately hash-pinned root.redate analysis derives year =
floor(time / 36) + 1. The startup call-path analysis establishes that the first
processed event 12 reads year 1 for a fresh game, or floor(loaded_time / 36) +
1 after loading. Later event-12 calls read the year left by the preceding
redate. This confirms year-level precision and the serialized persons_log
binding; it does not establish refresh order for other event paths, month/xun,
trailing field meanings, or controlled on-screen output parity.

Reproduce with: python3 scripts/decode_native_person_history_year.py
"""
    DISASSEMBLY_OUTPUT.write_text(excerpt)
    print("PASS: person.addhistory row is appended to dns.saveinfolog and root.qsavegame writes it to persons_log.sa")
    print(f"year literal {literal!r}; persons_log path {persons_log_path_literal['literal']!r}; output: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
