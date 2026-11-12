#!/usr/bin/env python3
"""Verify person.addday's equipment soul-face generation and save queue."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

from analyze_native_person_name_generation import disassembly_instructions, method_body
from extract_static_game_data import (
    EXPECTED_UNITY_SHA256,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
)

PROJECT = Path(__file__).resolve().parents[1]
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYLIST_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mylist`1.cs"
EQUIP_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
MYOBJ_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/myobj.cs"
ROOT_EQUIPMENT_UI_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass179_0.txt"
FACE_CAMERA_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/faceCamera.txt"
FACE_CREATFACE_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/faceCamera_NestedType__creatface_d__46.txt"
FACE_CAMERA_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/faceCamera.cs"
FACE_RENDERING_EVIDENCE = PROJECT / "research/evidence/native-person-face-rendering-analysis.json"
DICTIONARY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
FACE_EVIDENCE = PROJECT / "research/evidence/native-person-face-generation-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-equipment-soul-face-analysis.json"

EXPECTED_INPUTS = {
    "unityframework": EXPECTED_UNITY_SHA256,
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "mylist_cs": "384e1e48a2f9a05b1b085a9c5d6f58c21685bc0839331dffa088c4db05baabb5",
    "equip_cs": "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530",
    "myobj_cs": "d1b11d9e19aab7bbf03ba6cafbd7e8f497d34ba99425480ab85aaac02b8a2be7",
    "root_equipment_ui_isil": "fb9501bb62a62d993970fce6eb381b2d606d69cc011c1347ca7fd95b6baf6b61",
    "face_camera_isil": "123f0f380af6c19009e800bab601b8cbb326600043c19da51cee2bc2e5416b2c",
    "face_creatface_isil": "041c7b38b213f924e75afe7128a16667443407b5d0ce267691a545599014e47a",
    "face_camera_cs": "9182873d388f79a954b9ef2094ed4bfa983db4493a22cf8a554e7a7aaf759867",
    "face_rendering_evidence": "55677beb7a924307943b59edba968617ea37d8523207a4a282690c3300e0fd2c",
    "dictionary_isil": "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb",
    "face_evidence": "3322a4da62cfaa6aec118aec79ddf6f8d621fa6f09231b524f709b2052d64999",
}

SOUL_FACE_TABLES = [
    {"name": "c_bodyn", "field_offset": 0x178, "load": 0xB2BFAC, "call": 0xB2BFDC,
     "store": 0xB2BFEC, "output_index": 2},
    {"name": "c_bhairn", "field_offset": 0x180, "load": 0xB2C014, "call": 0xB2C03C,
     "store": 0xB2C04C, "output_index": 7},
    {"name": "c_fhairn", "field_offset": 0x188, "load": 0xB2C058, "call": 0xB2C080,
     "store": 0xB2C090, "output_index": 8},
    {"name": "c_brown", "field_offset": 0x190, "load": 0xB2C0C0, "call": 0xB2C0E8,
     "store": 0xB2C0F8, "output_index": 4},
    {"name": "c_eyen", "field_offset": 0x1A0, "load": 0xB2C104, "call": 0xB2C12C,
     "store": 0xB2C13C, "output_index": 5},
    {"name": "c_moun", "field_offset": 0x1A8, "load": 0xB2C164, "call": 0xB2C18C,
     "store": 0xB2C19C, "output_index": 6},
]

RAW_SLICES = {
    "dns.randomsoulface": (0xB2BF20, 0xB2C1BC, "f0b90b88b35834827b503b78bde88a09f4ffe6c56b56d521f192b794f14337ed"),
    "person.addday.soul_face_branch": (0xB0D538, 0xB0D5F4, "4284c009e7e81006463cfee7738d29f7a8578b50e804ba4d05692d7be729fa30"),
    "root.savenewequipface": (0xBDAA40, 0xBDAB5C, "a39177e24027a3327b40369a24de0a893d7f329eb2e9058c6a5b69a08c2bcaec"),
    "Dictionary`2.set_Item": (0xCC0444, 0xCC05A4, "dfa4f95d93c5fa760b5dde62230ddb8125115a2927f41bdc6cdefd2064fca006"),
    "faceCamera.creatface.slot9_cloth_guard": (0xB39AEC, 0xB39BAC, "fdca04c0af3d8a52c86acdde6af35cf7d853bf4c9ce93e253110ef1c5ae283d0"),
    "faceCamera.creatface.base_cloth_assignment": (0xB3A57C, 0xB3A628, "db28e59feb29ec33eb1b9a87ca7310942b292098c80a13a21327085a3b369ec8"),
    "faceCamera.creatface.slot9_sprite_guard": (0xB3AEDC, 0xB3B028, "d1fa7634e9607184a56ffa715073e9fad4339294738e8cc0728c7055291ffa4a"),
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require_instruction(instructions: dict[int, str], address: int, expected: str, label: str) -> None:
    actual = instructions.get(address)
    if actual is None or actual.casefold() != expected.casefold():
        raise ValueError(f"{label} at {address:#x} changed: expected {expected!r}, got {actual!r}")


def conditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = struct.unpack_from("<I", binary, file_offset_for_va(segments, pc, 4))[0]
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not an AArch64 conditional branch: {word:#010x}")
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return pc + (immediate << 2)


def raw_slice(binary: bytes, segments: list[tuple[int, int, int, str]], start: int, end: int) -> bytes:
    offset = file_offset_for_va(segments, start, end - start)
    return binary[offset:offset + end - start]


def main() -> None:
    sources = {
        "unityframework": UNITY.read_bytes(),
        "dns_isil": DNS_ISIL.read_bytes(),
        "person_isil": PERSON_ISIL.read_bytes(),
        "root_isil": ROOT_ISIL.read_bytes(),
        "dns_cs": DNS_CS.read_bytes(),
        "mylist_cs": MYLIST_CS.read_bytes(),
        "equip_cs": EQUIP_CS.read_bytes(),
        "myobj_cs": MYOBJ_CS.read_bytes(),
        "root_equipment_ui_isil": ROOT_EQUIPMENT_UI_ISIL.read_bytes(),
        "face_camera_isil": FACE_CAMERA_ISIL.read_bytes(),
        "face_creatface_isil": FACE_CREATFACE_ISIL.read_bytes(),
        "face_camera_cs": FACE_CAMERA_CS.read_bytes(),
        "face_rendering_evidence": FACE_RENDERING_EVIDENCE.read_bytes(),
        "dictionary_isil": DICTIONARY_ISIL.read_bytes(),
        "face_evidence": FACE_EVIDENCE.read_bytes(),
    }
    hashes = {name: digest(value) for name, value in sources.items()}
    for name, expected in EXPECTED_INPUTS.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    binary = sources["unityframework"]
    segments = macho_segments(binary)
    dns_text = sources["dns_isil"].decode("utf-8")
    person_text = sources["person_isil"].decode("utf-8")
    root_text = sources["root_isil"].decode("utf-8")
    dns_cs = sources["dns_cs"].decode("utf-8")
    mylist_cs = sources["mylist_cs"].decode("utf-8")
    equip_cs = sources["equip_cs"].decode("utf-8")
    myobj_cs = sources["myobj_cs"].decode("utf-8")
    root_equipment_ui_text = sources["root_equipment_ui_isil"].decode("utf-8")
    face_camera_text = sources["face_camera_isil"].decode("utf-8")
    face_creatface_text = sources["face_creatface_isil"].decode("utf-8")
    face_camera_cs = sources["face_camera_cs"].decode("utf-8")
    face_rendering_evidence = json.loads(sources["face_rendering_evidence"])
    dictionary_text = sources["dictionary_isil"].decode("utf-8")
    face_evidence = json.loads(sources["face_evidence"])

    soul_face = method_body(dns_text, "System.Int32[] randomsoulface(System.Int32 type)")
    addday = method_body(person_text, "System.Void addday()")
    save_face = method_body(root_text, "System.Void savenewequipface(System.Int32[] face, System.Int32 type)")
    set_item = method_body(dictionary_text, "System.Void set_Item(TKey key, TValue value)")
    soul_ins = disassembly_instructions(soul_face)
    addday_ins = disassembly_instructions(addday)
    save_ins = disassembly_instructions(save_face)
    set_item_ins = disassembly_instructions(set_item)
    equipment_face_callback = method_body(root_equipment_ui_text, "System.Void <showequipbt>b__4()")
    equipment_face_callback_ins = disassembly_instructions(equipment_face_callback)
    addface = method_body(face_camera_text,
                          "System.Void addface(System.Int32[] elm, System.Int32 age, UnityEngine.UI.Image img, System.Int32 fami = 1)")
    addface_ins = disassembly_instructions(addface)
    face_creatface_move = method_body(face_creatface_text, "System.Boolean MoveNext()")
    face_creatface_ins = disassembly_instructions(face_creatface_move)
    normal_tables = face_evidence["analysis"]["tables"]

    require_instruction(soul_ins, 0xB2BF6C, "MOVZ W1, 0x16", "soul face Int32[22] allocation length")
    require_instruction(soul_ins, 0xB2BF70, "BL 0xA549C4", "soul face array allocation")
    if branch_target(binary, segments, 0xB2BF70) != 0xA549C4:
        raise ValueError("randomsoulface array allocation target changed in the shipped binary")
    require_instruction(soul_ins, 0xB2BF90, "STR W20, [X19 + 0x24]", "soul face type slot")
    require_instruction(soul_ins, 0xB2BFB4, "SUB W20, W20, 0x3", "soul-face type-to-table index")

    table_draws = []
    for table in SOUL_FACE_TABLES:
        name = table["name"]
        offset = table["field_offset"]
        require_instruction(soul_ins, table["load"], f"LDR X8, [X8 + 0x{offset:x}]", f"dns.{name} table load")
        require_instruction(soul_ins, table["call"], "BL 0x16E6780", f"dns.{name} Random.Range call")
        require_instruction(soul_ins, table["call"] - 12, "ADD W1, W8, 0x1", f"dns.{name} inclusive table maximum")
        require_instruction(soul_ins, table["call"] - 8, "MOVZ W0, 0x0", f"dns.{name} Random.Range minimum")
        require_instruction(soul_ins, table["call"] - 4, "MOVZ X2, 0x0", f"dns.{name} Random.Range method info")
        require_instruction(soul_ins, table["store"], f"STR W0, [X19 + 0x{0x20 + 4 * table['output_index']:x}]",
                            f"dns.{name} output slot")
        if branch_target(binary, segments, table["call"]) != 0x16E6780:
            raise ValueError(f"dns.{name} Random.Range target changed in the shipped binary")
        source_table = normal_tables[name]
        table_draws.append({
            "table": name,
            "field_offset": hex(offset),
            "values_by_type_3_then_4": source_table["values_by_type_3_then_4"],
            "range_by_type_3_then_4": [[0, value + 1] for value in source_table["values_by_type_3_then_4"]],
            "output_index": table["output_index"],
            "call_va": hex(table["call"]),
        })

    fixed_writes = {
        0xB2C008: "STR D0, [X19 + 0x48]",
        0xB2BFFC: "STR W8, [X19 + 0x50]",
        0xB2C0A0: "STR W8, [X19 + 0x68]",
        0xB2C0A4: "STR X31, [X19 + 0x60]",
        0xB2C0AC: "STR W8, [X19 + 0x2C]",
        0xB2C0B4: "STR W8, [X19 + 0x44]",
    }
    for address, expected in fixed_writes.items():
        require_instruction(soul_ins, address, expected, "soul-face fixed vector write")
    require_instruction(soul_ins, 0xB2BFF8, "MOVZ W8, 0x8C", "soul-face slot 12 value")
    require_instruction(soul_ins, 0xB2C09C, "MOVZ W8, 0xBE", "soul-face slot 18 value")
    require_instruction(soul_ins, 0xB2C0A8, "MOVZ W8, 0x1", "soul-face slot 3 value")
    require_instruction(soul_ins, 0xB2C0B0, "MOVN W8, 0x0", "soul-face slot 9 value")

    constant = raw_slice(binary, segments, 0xF6E698, 0xF6E6A0)
    pair = list(struct.unpack("<II", constant))
    if pair != [0x52800028, 0x3937A6C8]:
        raise ValueError(f"soul-face vector literal changed: {pair!r}")

    require_instruction(addday_ins, 0xB0D53C, "BL 0x16E6848", "person.addday Unity Random.value")
    require_instruction(addday_ins, 0xB0D550, "CSEL W22, W9, W8, GT", "person.addday selector 3/4")
    require_instruction(addday_ins, 0xB0D56C, "BL 0xB2BF20", "person.addday soul-face generator call")
    require_instruction(addday_ins, 0xB0D580, "LDR W8, [X21 + 0x10]", "person.addday native equipment ID load")
    require_instruction(addday_ins, 0xB0D584, "STR W8, [X22 + 0x20]", "person.addday equipment ID payload slot")
    require_instruction(addday_ins, 0xB0D598, "LDRSW X9, [X21 + 0x2C]", "person.addday equipment category for runtime face dictionary")
    require_instruction(addday_ins, 0xB0D5A8, "ADD X8, X8, X9, 0x3, LSL", "person.addday category-indexed runtime face dictionary")
    require_instruction(addday_ins, 0xB0D5AC, "LDR X0, [X8 + 0x20]", "person.addday selected equipment face dictionary")
    require_instruction(addday_ins, 0xB0D5D0, "BL 0xCC0444", "person.addday equipment-face dictionary setter")
    require_instruction(addday_ins, 0xB0D5E4, "LDR W2, [X21 + 0x2C]", "person.addday equipment category for face save queue")
    require_instruction(addday_ins, 0xB0D5F0, "BL 0xBDAA40", "person.addday save-equipment-face call")
    require_instruction(set_item_ins, 0xCC0444, "STP X28, X27, [X31 - 0x60]!", "Dictionary<TKey,TValue>.set_Item entry")
    if "public static Dictionary<Int32, Int32[]>[] equipsface; //Field offset: 0x58" not in dns_cs:
        raise ValueError("dns.equipsface field declaration changed")
    if "public static mylist<String>[] saveequipsface; //Field offset: 0xA0" not in dns_cs:
        raise ValueError("dns.saveequipsface field declaration changed")
    if "public List<T> re; //Field offset: 0x0" not in mylist_cs:
        raise ValueError("mylist<T>.re field declaration changed")
    if "public int id; //Field offset: 0x10" not in myobj_cs or "public int type; //Field offset: 0x2C" not in equip_cs:
        raise ValueError("equip native ID/type field layout changed")
    if "Call JsonUtility.ToJson, X0" not in save_face or "Call 0xB29F14" not in save_face:
        raise ValueError("savenewequipface no longer serializes and appends the face string")
    require_instruction(save_ins, 0xBDAAB4, "BL 0xA548A8", "savenewequipface JSON serialization path")
    require_instruction(save_ins, 0xBDAB28, "BL 0xB29F14", "savenewequipface selected list append")

    require_instruction(equipment_face_callback_ins, 0xBEB768, "MOVZ W2, 0x64", "equipment face callback adult age")
    require_instruction(equipment_face_callback_ins, 0xBEB76C, "MOVZ W4, 0x1", "equipment face callback fami selector")
    require_instruction(equipment_face_callback_ins, 0xBEB774, "BL 0xB38374", "equipment face callback addface target")
    require_instruction(addface_ins, 0xB38374, "SUB X31, X31, 0xC0", "faceCamera.addface native entry")
    if "public void addface(Int32[] elm, int age, Image img, int fami = 1)" not in face_camera_cs:
        raise ValueError("faceCamera.addface managed signature changed")
    for address, instruction, label in [
        (0xB39728, "LDR X20, [X19 + 0x20]", "creatface state-machine faceCamera instance"),
        (0xB39AEC, "LDR X8, [X19 + 0x28]", "creatface state-machine appearance vector"),
        (0xB39AF4, "LDR W9, [X8 + 0x18]", "appearance-vector length"),
        (0xB39AF8, "CMP W9, 0x9", "slot-9 bounds check"),
        (0xB39AFC, "B.LS 0xB3B028", "short-vector guard"),
        (0xB39B00, "LDR W10, [X8 + 0x44]", "appearance vector slot 9"),
        (0xB39B04, "ADDS W31, W10, 0x1", "minus-one sentinel check"),
        (0xB39B08, "B.EQ 0xB39BA8", "missing-cloth material-update bypass"),
        (0xB39B14, "LDR X0, [X20 + 0x38]", "faceCamera cloth material load"),
        (0xB39BA8, "LDR W9, [X19 + 0x30]", "branch resume after cloth material update"),
    ]:
        require_instruction(face_creatface_ins, address, instruction, label)
    if conditional_branch_target(binary, segments, 0xB39B08) != 0xB39BA8:
        raise ValueError("slot-9 minus-one branch no longer skips the cloth-material parameter block")
    for address, instruction, label in [
        (0xB3A57C, "LDR X23, [X20 + 0x98]", "base cloth renderer load"),
        (0xB3A5B8, "BL 0x16F952C", "base cloth sprite assignment"),
        (0xB3A5D8, "LDR X1, [X20 + 0x38]", "base cloth material assignment"),
        (0xB3AEDC, "LDR X0, [X20 + 0x98]", "slot-9 cloth renderer load"),
        (0xB3AEE0, "ADDS W31, W8, 0x1", "slot-9 sprite sentinel check"),
        (0xB3AEE4, "B.EQ 0xB3B020", "missing-cloth sprite override bypass"),
        (0xB3B020, "CBNZ X0, 0xB3A610", "missing-cloth cleanup branch"),
        (0xB3A610, "MOVZ X1, 0x0", "tail cleanup does not clear cloth renderer"),
        (0xB3A624, "BL 0x16ECC84", "tail cleanup renderer flag update"),
        (0xB3A628, "B 0xB3AFE8", "slot-9 sentinel path rejoins coroutine return"),
    ]:
        require_instruction(face_creatface_ins, address, instruction, label)
    if conditional_branch_target(binary, segments, 0xB3AEE4) != 0xB3B020:
        raise ValueError("slot-9 minus-one branch no longer skips the clothing sprite override")
    if "public Int32[] elm; //Field offset: 0x28" not in face_camera_cs:
        raise ValueError("faceCamera creatface state-machine vector field offset changed")
    if "private Material clothm; //Field offset: 0x38" not in face_camera_cs:
        raise ValueError("faceCamera cloth material field offset changed")
    if face_rendering_evidence["sprite_assets"]["exported_count"] != 257:
        raise ValueError("native face sprite export inventory changed")

    raw_slices = {}
    for name, (start, end, expected) in RAW_SLICES.items():
        body = raw_slice(binary, segments, start, end)
        actual = digest(body)
        if actual != expected:
            raise ValueError(f"{name} raw ARM64 slice changed: expected {expected}, got {actual}")
        raw_slices[name] = {"start": hex(start), "end_exclusive": hex(end), "length": len(body), "sha256": actual}

    evidence = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_SOUL_FACE_GENERATION_AND_QUEUE",
        "target": {
            "app": "/Applications/建立门派.app",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
        },
        "dns_randomsoulface": {
            "method": "dns.randomsoulface(System.Int32 type)",
            "entry": "0x00B2BF20",
            "raw_slice": raw_slices["dns.randomsoulface"],
            "result_vector": {"type": "Int32[22]", "type_index": 1, "equipment_id_index": 0},
            "type_to_table_index": "type - 3",
            "valid_types": [3, 4],
            "table_draws": table_draws,
            "draw_count": len(table_draws),
            "fixed_vector_values": {
                "index_3": 1,
                "index_9": -1,
                "indices_10_11_raw_int32": pair,
                "indices_10_11_literal_va": "0x00F6E698",
                "index_12": 140,
                "indices_16_17": [0, 0],
                "index_18": 190,
                "other_unwritten_slots_default_to_zero": [13, 14, 15, 19, 20, 21],
            },
            "verified_instruction_addresses": [hex(address) for address in sorted(soul_ins)
                                                   if address in fixed_writes or address in {0xB2BF6C, 0xB2BF70, 0xB2BF90, 0xB2BFB4}],
        },
        "person_addday_completion": {
            "selector": "Unity Random.value > 0.5 selects type 4; otherwise type 3.",
            "call_order": ["selector draw (face type 3/4)", "six dns.randomsoulface Random.Range draws", "write equip.id to vector[0]", "Dictionary.set_Item in dns.equipsface using the equipment category and ID", "append JSON face under equip.type in dns.saveequipsface", "triple equipment effect vector"],
            "soul_face_call_va": "0x00B0D56C",
            "equipment_id_source": "equip.id at +0x10 (prototype nativeId when present)",
            "equipment_id_write_va": "0x00B0D584",
            "runtime_face_dictionary_set_va": "0x00B0D5D0",
            "runtime_face_dictionary_method": "System.Collections.Generic.Dictionary`2.set_Item(TKey key, TValue value)",
            "save_queue_category_source": "equip.type at +0x2C",
            "equipment_type_dictionary_selection": ["0x00B0D598", "0x00B0D5A8", "0x00B0D5AC"],
            "save_face_call_va": "0x00B0D5F0",
            "raw_slice": raw_slices["person.addday.soul_face_branch"],
        },
        "native_save_queue": {
            "method": "root.savenewequipface(System.Int32[] face, System.Int32 type)",
            "entry": "0x00BDAA40",
            "raw_slice": raw_slices["root.savenewequipface"],
            "target_collection": "dns.saveequipsface[equip.type]",
            "dns_field_offset": "0xA0",
            "mylist_storage_field": "mylist<T>.re at +0x0",
            "behavior": "JsonUtility.ToJson(face) is appended to the selected type's List<String>.",
            "limits": ["The later transport/flush and backend persistence semantics for this queue are not established."],
        },
        "runtime_face_dictionary": {
            "method": "System.Collections.Generic.Dictionary`2.set_Item(TKey key, TValue value)",
            "raw_slice": raw_slices["Dictionary`2.set_Item"],
            "target_collection": "dns.equipsface[equip.type][equip.id]",
            "key_source": "equip.id at +0x10",
            "value": "generated Int32[22] soul-face payload; vector[1] carries the selector code 3/4",
            "field_offset": "dns.equipsface at +0x58",
            "source_type_layout": "myobj.id at +0x10; equip.type at +0x2C",
        },
        "equipment_detail_renderer_bridge": {
            "callback": "root+<>c__DisplayClass179_0.<showequipbt>b__4()",
            "callback_entry_va": "0x00BEB5E8",
            "callback_source": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass179_0.txt",
            "addface_call_va": "0x00BEB774",
            "addface_target_va": "0x00B38374",
            "addface_signature": "faceCamera.addface(Int32[22] elm, int age, Image img, int fami = 1)",
            "call_arguments": {"age": 100, "fami": 1},
            "face_lookup": "The callback retrieves the equipment vector from the category/ID-indexed dns.equipsface runtime map before passing it with the Image to faceCamera.addface.",
            "native_face_assets": {
                "evidence": "research/evidence/native-person-face-rendering-analysis.json",
                "exported_sprite_count": face_rendering_evidence["sprite_assets"]["exported_count"],
                "selector_maxima": face_rendering_evidence["selector_index_limits_by_family"],
                "prefab_default_cloth": face_rendering_evidence["face_camera_prefab_cloth_default"],
            },
            "native_renderer_slot9_guard": {
                "method": "faceCamera+<creatface>d__46.MoveNext()",
                "raw_slice": raw_slices["faceCamera.creatface.slot9_cloth_guard"],
                "vector_state_field_offset": "0x28",
                "vector_slot": 9,
                "array_data_offset": "0x20",
                "slot_load_offset": "0x44",
                "minus_one_check": "ADDS W31, W10, 0x1; B.EQ",
                "branch": {"address": "0x00B39B08", "target": "0x00B39BA8"},
                "cloth_material_field": "faceCamera.clothm at +0x38",
                "behavior": "When vector slot 9 is -1, the branch skips the block that loads clothm and applies cloth material parameters.",
                "not_proven": "The runtime instance's final material color and original rendered output are still unverified.",
            },
            "native_renderer_slot9_sprite_guard": {
                "method": "faceCamera+<creatface>d__46.MoveNext()",
                "separate_base_cloth_assignment_path": raw_slices["faceCamera.creatface.base_cloth_assignment"],
                "slot9_guard": raw_slices["faceCamera.creatface.slot9_sprite_guard"],
                "cloth_renderer_field_offset": "0x98",
                "sprite_setter_va": "0x016F952C",
                "minus_one_check": "ADDS W31, W8, 0x1; B.EQ",
                "branch": {"address": "0x00B3AEE4", "target": "0x00B3B020"},
                "sentinel_tail": "The target reaches a tail that only updates the tattooBack renderer flag before coroutine return; it does not call SpriteRenderer.set_sprite or disable clothRenderer. The shipped faceCamera prefab has an enabled cloth renderer with c4_cloth8 and neutral RGBMA parameters. The separately pinned base-cloth assignment block is not proven to dominate this branch.",
                "behavior": "slot 9 equal to -1 bypasses the clothing sprite override and its material-parameter update. The branch does not itself hide or clear clothRenderer; c4_cloth8 is the evidence-backed prefab-default preview, while runtime instance state and final pixels remain unverified.",
            },
            "slot_9_minus_one_handling": "Hash-pinned native control flow shows that slot 9 equal to -1 skips both the cloth-material parameter update and the slot-9 sprite override. The sentinel tail does not hide or clear clothRenderer. The shipped prefab starts with enabled c4_cloth8 and neutral RGBMA parameters; the local preview uses that evidence-backed default while runtime instance state and original-app pixels remain unverified.",
        },
        "prototype": {
            "status": "PARTIALLY_MODELED",
            "generator": "generateNativeEquipmentSoulFace",
            "runtime_face_dictionary": "game.nativeEquipmentFacesByCategory[category][nativeEquipmentId] stores the current generated 22-Int32 payload.",
            "save_queue": "game.nativeEquipmentSoulFacesByCategory[category] stores JSON strings, matching JsonUtility.ToJson followed by List<String>.Add.",
            "selector": "Face vector slot 1 is 3/4; the save queue is indexed by equip.type (category 0–4), and slot 0 uses nativeId when available.",
            "rng": "Consumes one injected selector draw followed by six injected integer-range draws; Unity's global RNG state and bounded-integer algorithm are not replayed.",
            "visuals": "Equipment rows now expose a preview when a valid category/ID face vector exists; the modal uses recovered adult c3/c4 sprite layers and palette renderer. For native slot 9 equal to -1, the local preview uses the shipped prefab default c4_cloth8 with neutral RGBMA parameters because the sentinel branch skips override and does not clear the renderer; original-app pixels remain unverified.",
        },
        "known_limits": [
            "The category/ID lookup, faceCamera.addface arguments, slot-9 -1 sprite/material override bypass, and serialized prefab default c4_cloth8 are statically mapped. Whether the runtime instance retains that prefab sprite/material through all preceding control flow, and original-app pixel/layout parity, remain unverified.",
            "Importing pre-existing equipsface vectors from native save files into the preview map remains unresolved.",
            "Unity shared RNG stream parity and controlled original-app runtime comparison remain unverified.",
            "The native save queue's later backend transport is not simulated.",
        ],
        "raw_slices": raw_slices,
        "sources": [
            {"path": "Frameworks/UnityFramework.framework/UnityFramework", "sha256": EXPECTED_UNITY_SHA256},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt", "sha256": EXPECTED_INPUTS["dns_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt", "sha256": EXPECTED_INPUTS["person_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt", "sha256": EXPECTED_INPUTS["root_isil"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs", "sha256": EXPECTED_INPUTS["dns_cs"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mylist`1.cs", "sha256": EXPECTED_INPUTS["mylist_cs"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs", "sha256": EXPECTED_INPUTS["equip_cs"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/myobj.cs", "sha256": EXPECTED_INPUTS["myobj_cs"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass179_0.txt", "sha256": EXPECTED_INPUTS["root_equipment_ui_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/faceCamera.txt", "sha256": EXPECTED_INPUTS["face_camera_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/faceCamera_NestedType__creatface_d__46.txt", "sha256": EXPECTED_INPUTS["face_creatface_isil"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/faceCamera.cs", "sha256": EXPECTED_INPUTS["face_camera_cs"]},
            {"path": "research/evidence/native-person-face-rendering-analysis.json", "sha256": EXPECTED_INPUTS["face_rendering_evidence"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt", "sha256": EXPECTED_INPUTS["dictionary_isil"]},
            {"path": "research/evidence/native-person-face-generation-analysis.json", "sha256": EXPECTED_INPUTS["face_evidence"]},
            {"path": "src/native-person-appearance.mjs", "sha256": digest((PROJECT / "src/native-person-appearance.mjs").read_bytes())},
            {"path": "src/game.mjs", "sha256": digest((PROJECT / "src/game.mjs").read_bytes())},
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"verified randomsoulface six-table draw vector and selected save queue; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
