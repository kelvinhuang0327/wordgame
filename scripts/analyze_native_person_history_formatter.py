#!/usr/bin/env python3
"""Pin the native per-person history formatter call path and dispatch ranges."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_movz_w,
    file_offset_for_va,
    ldr_base,
    macho_segments,
    sign_extend,
)
from decode_native_calendar import metadata_literal


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
INFOHISTORY_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/infohistory.cs"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
HISTORY_YEAR_ANALYSIS = PROJECT / "research/evidence/native-person-history-year-analysis.json"
HISTORY_TOKEN_ANALYSIS = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
COMBAT_SETTLEMENT_ANALYSIS = PROJECT / "research/evidence/native-combat-settlement-analysis.json"
PERSON_DEATH_ANALYSIS = PROJECT / "research/evidence/native-person-death-analysis.json"
GUEST_DEPARTURE_ANALYSIS = PROJECT / "research/evidence/native-guest-departure-analysis.json"
SECT_MASTER_HANDOVER_ANALYSIS = PROJECT / "research/evidence/native-sect-master-handover-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-person-history-formatter-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-history-formatter-disassembly.txt"
PERSONAL_HISTORY_TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"

EXPECTED_HASHES = {
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    STRING_ISIL: "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    INFOHISTORY_CS: "f3395c24b9fcf64f89cca91881e602bb12390a9a84401d4dfef850199889c684",
    ROOT_CS: "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
}
EXPECTED_HISTORY_YEAR_ANALYSIS_SHA256 = "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029"
EXPECTED_HISTORY_TOKEN_ANALYSIS_SHA256 = "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2"
EXPECTED_COMBAT_SETTLEMENT_ANALYSIS_SHA256 = "d2ae5cdd5f3a382b900287f299c4f4f8b3cc05ad2ca2670dae611fe854d2cb54"
EXPECTED_PERSONAL_HISTORY_TEXT_ASSET_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
EXPECTED_PERSON_DEATH_ANALYSIS_SHA256 = "f596006056773893dd847575fe18a88f52943e39ec5a25f37aeee073891527b8"
EXPECTED_GUEST_DEPARTURE_ANALYSIS_SHA256 = "fc0073ccc07cc02fd4bbec6bae7313743692d3ed3940dcd237e9e91394c94bbe"
EXPECTED_SECT_MASTER_HANDOVER_ANALYSIS_SHA256 = "f0a4c47f2e6a461e232f0150ccc6adb7a482e952fab47dfcdf059bd228b9c5f1"

INFOHISTORY_ENTRY = 0x00AF06CC
ROOT_ADDINFOHISTORY_ENTRY = 0x00B77D64
INFOHISTORY_CALL_PC = 0x00B77DF4
INFOHISTORY_CALL_TARGET = INFOHISTORY_ENTRY
GET_HISTORY_TEXT_CALL_PC = 0x00B77E10
GET_HISTORY_TEXT_CALL_TARGET = 0x00B77728
KNOWN_EVENT_IDS = (2, 7, 17, 18, 47, 48, 49, 68, 93, 97, 105, 106, 125, 139)
NATIVE_EVENT_2_ID = 2
NATIVE_EVENT_2_BRANCH_TARGET = 0x00AF1734
NATIVE_EVENT_139_ID = 139
NATIVE_EVENT_139_BRANCH_TARGET = 0x00B003F4
NATIVE_EVENT_139_RESOURCE_SITES = (
    {"key": "event0", "adrp_pc": 0x00B00434, "add_pc": 0x00B00438, "load_pc": 0x00B0043C,
     "call_pc": 0x00B00450, "slot_va": 0x01E6AF30, "literal_index": 9620},
    {"key": "event1", "adrp_pc": 0x00B00480, "add_pc": 0x00B00484, "load_pc": 0x00B00488,
     "call_pc": 0x00B00494, "slot_va": 0x01E6AF40, "literal_index": 9622},
    {"key": "eventt1390", "adrp_pc": 0x00B004AC, "add_pc": 0x00B004B0, "load_pc": 0x00B004B4,
     "call_pc": 0x00B004C0, "slot_va": 0x01E6B210, "literal_index": 9712},
)
NATIVE_EVENT_2_KEY_SITE = {
    "key": "eventt20",
    "adrp_pc": 0x00AF17EC,
    "add_pc": 0x00AF17F0,
    "load_pc": 0x00AF17F4,
    "expected_slot": 0x01E6B510,
    "expected_literal_index": 9808,
    "lookup_call_pc": 0x00AF1800,
}
NATIVE_LEGACY_HISTORY_EVENTS = {
    7: {
        "target": 0x00AF4264,
        "allocation_length": 4,
        "allocation_length_pc": 0x00AF4270,
        "allocation_call_pc": 0x00AF4274,
        "first_concat_call_pc": 0x00AF4348,
        "legacy_concat_call_pc": 0x00AF4404,
        "name_concat_call_pc": 0x00AF438C,
        "resource_sites": (
            {"key": "event0", "adrp_pc": 0x00AF42A4, "add_pc": 0x00AF42A8, "load_pc": 0x00AF42AC, "call_pc": 0x00AF42C0, "slot_va": 0x01E6AF30, "index": 9620},
            {"key": "event1", "adrp_pc": 0x00AF42F0, "add_pc": 0x00AF42F4, "load_pc": 0x00AF42F8, "call_pc": 0x00AF4304, "slot_va": 0x01E6AF40, "index": 9622},
            {"key": "ieventt70", "adrp_pc": 0x00AF431C, "add_pc": 0x00AF4320, "load_pc": 0x00AF4324, "call_pc": 0x00AF4330, "slot_va": 0x01E6CDF8, "index": 10605},
            {"key": "name", "adrp_pc": 0x00AF437C, "add_pc": 0x00AF4380, "load_pc": 0x00AF4384, "call_pc": 0x00AF438C, "slot_va": 0x01E6E478, "index": 11325},
            {"key": "ieventt71", "adrp_pc": 0x00AF43B0, "add_pc": 0x00AF43B4, "load_pc": 0x00AF43B8, "call_pc": 0x00AF43C4, "slot_va": 0x01E6CE00, "index": 10606},
            {"key": "legacy", "adrp_pc": 0x00AF43F4, "add_pc": 0x00AF43F8, "load_pc": 0x00AF43FC, "call_pc": 0x00AF4404, "slot_va": 0x01E6D9E8, "index": 10987},
        ),
        "output_stores": ((0x00AF4358, 0x00AF435C, 0, 0xD2800001), (0x00AF4398, 0x00AF439C, 1, 0x52800021), (0x00AF43D0, 0x00AF43D4, 2, 0x52800041), (0x00AF4410, 0x00AF4414, 3, 0x52800061)),
        "payload_index_reads": ((0x00AF42D0, 0, "first segment year"), (0x00AF436C, 2, "source person ID"), (0x00AF43E4, 3, "legacy ID")),
        "localized_keys": ("event0", "event1", "ieventt70", "ieventt71"),
        "ordered_components": ["event0 + list[0].ToString() + event1 + ieventt70", "name{list[2]}", "ieventt71", "legacy{list[3]}"],
    },
    17: {
        "target": 0x00AF441C,
        "allocation_length": 4,
        "allocation_length_pc": 0x00AF4428,
        "allocation_call_pc": 0x00AF442C,
        "first_concat_call_pc": 0x00AF4500,
        "legacy_concat_call_pc": 0x00AF4544,
        "name_concat_call_pc": 0x00AF45BC,
        "resource_sites": (
            {"key": "event0", "adrp_pc": 0x00AF445C, "add_pc": 0x00AF4460, "load_pc": 0x00AF4464, "call_pc": 0x00AF4478, "slot_va": 0x01E6AF30, "index": 9620},
            {"key": "event1", "adrp_pc": 0x00AF44A8, "add_pc": 0x00AF44AC, "load_pc": 0x00AF44B0, "call_pc": 0x00AF44BC, "slot_va": 0x01E6AF40, "index": 9622},
            {"key": "eventt170", "adrp_pc": 0x00AF44D4, "add_pc": 0x00AF44D8, "load_pc": 0x00AF44DC, "call_pc": 0x00AF44E8, "slot_va": 0x01E6B470, "index": 9788},
            {"key": "legacy", "adrp_pc": 0x00AF4534, "add_pc": 0x00AF4538, "load_pc": 0x00AF453C, "call_pc": 0x00AF4544, "slot_va": 0x01E6D9E8, "index": 10987},
            {"key": "eventt171", "adrp_pc": 0x00AF4568, "add_pc": 0x00AF456C, "load_pc": 0x00AF4570, "call_pc": 0x00AF457C, "slot_va": 0x01E6B488, "index": 9791},
            {"key": "name", "adrp_pc": 0x00AF45AC, "add_pc": 0x00AF45B0, "load_pc": 0x00AF45B4, "call_pc": 0x00AF45BC, "slot_va": 0x01E6E478, "index": 11325},
        ),
        "output_stores": ((0x00AF4510, 0x00AF4514, 0, 0xD2800001), (0x00AF4550, 0x00AF4554, 1, 0x52800021), (0x00AF4588, 0x00AF458C, 2, 0x52800041), (0x00AF45C8, 0x00AF45CC, 3, 0x52800061)),
        "payload_index_reads": ((0x00AF4488, 0, "first segment year"), (0x00AF4524, 3, "legacy ID"), (0x00AF459C, 2, "heir person ID")),
        "localized_keys": ("event0", "event1", "eventt170", "eventt171"),
        "ordered_components": ["event0 + list[0].ToString() + event1 + eventt170", "legacy{list[3]}", "eventt171", "name{list[2]}"],
    },
    18: {
        "target": 0x00AF3A10,
        "allocation_length": 3,
        "allocation_length_pc": 0x00AF3A1C,
        "allocation_call_pc": 0x00AF3A20,
        "first_concat_call_pc": 0x00AF3AF4,
        "legacy_concat_call_pc": 0x00AF3B38,
        "resource_sites": (
            {"key": "event0", "adrp_pc": 0x00AF3A50, "add_pc": 0x00AF3A54, "load_pc": 0x00AF3A58, "call_pc": 0x00AF3A6C, "slot_va": 0x01E6AF30, "index": 9620},
            {"key": "event1", "adrp_pc": 0x00AF3A9C, "add_pc": 0x00AF3AA0, "load_pc": 0x00AF3AA4, "call_pc": 0x00AF3AB0, "slot_va": 0x01E6AF40, "index": 9622},
            {"key": "ieventt180", "adrp_pc": 0x00AF3AC8, "add_pc": 0x00AF3ACC, "load_pc": 0x00AF3AD0, "call_pc": 0x00AF3ADC, "slot_va": 0x01E6CD98, "index": 10593},
            {"key": "legacy", "adrp_pc": 0x00AF3B28, "add_pc": 0x00AF3B2C, "load_pc": 0x00AF3B30, "call_pc": 0x00AF3B38, "slot_va": 0x01E6D9E8, "index": 10987},
            {"key": "ieventt181", "adrp_pc": 0x00AF3B5C, "add_pc": 0x00AF3B60, "load_pc": 0x00AF3B64, "call_pc": 0x00AF3B70, "slot_va": 0x01E6CDA0, "index": 10594},
        ),
        "output_stores": ((0x00AF3B04, 0x00AF3B08, 0, 0xD2800001), (0x00AF3B44, 0x00AF3B48, 1, 0x52800021), (0x00AF3B7C, 0x00AF3B80, 2, 0x52800041)),
        "payload_index_reads": ((0x00AF3A7C, 0, "first segment year"), (0x00AF3B18, 2, "legacy ID")),
        "localized_keys": ("event0", "event1", "ieventt180", "ieventt181"),
        "ordered_components": ["event0 + list[0].ToString() + event1 + ieventt180", "legacy{list[2]}", "ieventt181"],
    },
}
NATIVE_BOOK_WRITTEN_EVENT_ID = 12
NATIVE_BOOK_WRITTEN_BRANCH_TARGET = 0x00AF4B98
NATIVE_BOOK_WRITTEN_BRANCH_BASE = 0x00AF1734
NATIVE_BOOK_WRITTEN_KEYS = (
    {
        "key": "event0",
        "adrp_pc": 0x00AF4BD8,
        "add_pc": 0x00AF4BDC,
        "load_pc": 0x00AF4BE0,
        "expected_slot": 0x01E6AF30,
        "expected_literal_index": 9620,
    },
    {
        "key": "event1",
        "adrp_pc": 0x00AF4C24,
        "add_pc": 0x00AF4C28,
        "load_pc": 0x00AF4C2C,
        "expected_slot": 0x01E6AF40,
        "expected_literal_index": 9622,
    },
    {
        "key": "w1re",
        "adrp_pc": 0x00AF4C50,
        "add_pc": 0x00AF4C54,
        "load_pc": 0x00AF4C58,
        "expected_slot": 0x01E71828,
        "expected_literal_index": 12979,
    },
    {
        "key": "book",
        "adrp_pc": 0x00AF4CB0,
        "add_pc": 0x00AF4CB4,
        "load_pc": 0x00AF4CB8,
        "expected_slot": 0x01E69330,
        "expected_literal_index": 8724,
    },
)
NATIVE_BOOK_WRITTEN_BRANCH_WORDS = {
    0x00AF4B98: 0x90009A08,
    0x00AF4B9C: 0x91094108,
    0x00AF4BA0: 0xF9400100,
    0x00AF4BA4: 0x52800041,
    0x00AF4BA8: 0x97FD7F87,
    0x00AF4BF4: 0x94072DA2,
    0x00AF4BF8: 0xB9400328,
    0x00AF4BFC: 0x340900A8,
    0x00AF4C04: 0x91008260,
    0x00AF4C0C: 0x94119254,
    0x00AF4C24: 0xD0009BA8,
    0x00AF4C28: 0x913D0108,
    0x00AF4C2C: 0xF9400101,
    0x00AF4C38: 0x94072D91,
    0x00AF4C50: 0xB0009BE8,
    0x00AF4C54: 0x9120A108,
    0x00AF4C58: 0xF9400101,
    0x00AF4C64: 0x94072D86,
    0x00AF4C7C: 0x940C3053,
    0x00AF4C90: 0x97F9464B,
    0x00AF4C98: 0x7100091F,
    0x00AF4C9C: 0x540933E9,
    0x00AF4CA0: 0x9100A260,
    0x00AF4CA8: 0x9411922D,
    0x00AF4CB0: 0xB0009BA8,
    0x00AF4CB4: 0x910CC108,
    0x00AF4CB8: 0xF9400100,
    0x00AF4CBC: 0xD2800002,
    0x00AF4CC0: 0x940BFE6B,
    0x00AF4CD0: 0x97F9463B,
}
KNOWN_EVENT_BRANCHES = {
    7: {
        "target": 0x00AF4264,
        "source_pointer_load_pcs": (0x00AF426C,),
        "array_length_calls": ((0x00AF4270, 0x00AF4274, 4),),
        "slot_register": 8,
    },
    47: {
        "target": 0x00AF655C,
        "source_pointer_load_pcs": (0x00AF6564,),
        "array_length_calls": ((0x00AF6568, 0x00AF656C, 3), (0x00AF6578, 0x00AF657C, 5)),
        "slot_register": 21,
    },
    48: {
        "target": 0x00AF7B20,
        "source_pointer_load_pcs": (0x00AF7B28,),
        "array_length_calls": ((0x00AF7B2C, 0x00AF7B30, 3), (0x00AF7B3C, 0x00AF7B40, 5)),
        "slot_register": 21,
    },
    49: {
        "target": 0x00AF24E8,
        "source_pointer_load_pcs": (0x00AF24F0,),
        "array_length_calls": ((0x00AF24F4, 0x00AF24F8, 3), (0x00AF2504, 0x00AF2508, 5)),
        "slot_register": 21,
    },
    68: {
        "target": 0x00AF692C,
        "source_pointer_load_pcs": (0x00AF6934,),
        "array_length_calls": ((0x00AF6938, 0x00AF693C, 3), (0x00AF6948, 0x00AF694C, 5)),
        "slot_register": 21,
    },
    93: {
        "target": 0x00AFD718,
        "source_pointer_load_pcs": (0x00AFD720,),
        "array_length_calls": ((0x00AFD724, 0x00AFD728, 1),),
        "slot_register": 8,
    },
    97: {
        "target": 0x00AFBEA8,
        "source_pointer_load_pcs": (0x00AFBEB0,),
        "array_length_calls": ((0x00AFBEB4, 0x00AFBEB8, 1),),
        "slot_register": 8,
    },
    105: {
        "target": 0x00AFFB0C,
        "source_pointer_load_pcs": (0x00AFFB14,),
        "array_length_calls": ((0x00AFFB18, 0x00AFFB1C, 1),),
        "slot_register": 8,
    },
    106: {
        "target": 0x00AFB90C,
        "source_pointer_load_pcs": (0x00AFB914,),
        "array_length_calls": ((0x00AFB918, 0x00AFB91C, 1),),
        "slot_register": 8,
    },
    125: {
        "target": 0x00AFDC48,
        "source_pointer_load_pcs": (0x00AFDC50, 0x00AFDC60),
        "array_length_calls": ((0x00AFDC54, 0x00AFDC58, 3), (0x00AFDC64, 0x00AFDC68, 5)),
        "slot_register": 21,
    },
}
PERSONAL_EVENT_TEXT_RESOURCE_SITES = {
    47: (
        {
            "key": "eventt470", "key_adrp_pc": 0x00AF664C, "key_add_pc": 0x00AF6650,
            "key_slot_va": 0x01E6B640, "load_pc": 0x00AF6654, "localization_call_pc": 0x00AF6660,
            "condition": "unconditional relation-prefix lookup in event-47 branch",
        },
        {
            "key": "eventt471", "key_adrp_pc": 0x00AF6748, "key_add_pc": 0x00AF674C,
            "key_slot_va": 0x01E6B648, "load_pc": 0x00AF6750, "localization_call_pc": 0x00AF675C,
            "condition": "lookup reached when input Int32[] length is at least 3",
        },
        {
            "key": "eventt472", "key_adrp_pc": 0x00AF6774, "key_add_pc": 0x00AF6778,
            "key_slot_va": 0x01E6B650, "load_pc": 0x00AF677C, "localization_call_pc": 0x00AF6788,
            "condition": "lookup reached when input Int32[] length is at least 3",
        },
    ),
    48: (
        {
            "key": "eventt470", "key_adrp_pc": 0x00AF7C10, "key_add_pc": 0x00AF7C14,
            "key_slot_va": 0x01E6B640, "load_pc": 0x00AF7C18, "localization_call_pc": 0x00AF7C24,
            "condition": "unconditional relation-prefix lookup in event-48 branch",
        },
        {
            "key": "eventt471", "key_adrp_pc": 0x00AF7D0C, "key_add_pc": 0x00AF7D10,
            "key_slot_va": 0x01E6B648, "load_pc": 0x00AF7D14, "localization_call_pc": 0x00AF7D20,
            "condition": "lookup reached when input Int32[] length is at least 3",
        },
        {
            "key": "eventt480", "key_adrp_pc": 0x00AF7D38, "key_add_pc": 0x00AF7D3C,
            "key_slot_va": 0x01E6B658, "load_pc": 0x00AF7D40, "localization_call_pc": 0x00AF7D4C,
            "condition": "lookup reached when input Int32[] length is at least 3",
        },
    ),
    49: (
        {
            "key": "eventt470", "key_adrp_pc": 0x00AF25D8, "key_add_pc": 0x00AF25DC,
            "key_slot_va": 0x01E6B640, "load_pc": 0x00AF25E0, "localization_call_pc": 0x00AF25EC,
            "condition": "unconditional relation-prefix lookup in event-49 branch",
        },
        {
            "key": "eventt471", "key_adrp_pc": 0x00AF26D4, "key_add_pc": 0x00AF26D8,
            "key_slot_va": 0x01E6B648, "load_pc": 0x00AF26DC, "localization_call_pc": 0x00AF26E8,
            "condition": "lookup reached when input Int32[] length is at least 3",
        },
        {
            "key": "eventt490", "key_adrp_pc": 0x00AF2700, "key_add_pc": 0x00AF2704,
            "key_slot_va": 0x01E6B660, "load_pc": 0x00AF2708, "localization_call_pc": 0x00AF2714,
            "condition": "lookup reached when input Int32[] length is at least 3",
        },
    ),
    68: (
        {
            "key": "eventt680", "key_adrp_pc": 0x00AF6A1C, "key_add_pc": 0x00AF6A20,
            "key_slot_va": 0x01E6B7E8, "load_pc": 0x00AF6A24, "localization_call_pc": 0x00AF6A30,
            "condition": "unconditional relation-prefix lookup in event-68 branch",
        },
        {
            "key": "eventt681", "key_adrp_pc": 0x00AF6B18, "key_add_pc": 0x00AF6B1C,
            "key_slot_va": 0x01E6B7F0, "load_pc": 0x00AF6B20, "localization_call_pc": 0x00AF6B2C,
            "condition": "lookup reached when input Int32[] length is at least 3",
        },
    ),
    93: ({
        "key": "eventt930",
        "key_adrp_pc": 0x00AFD7D0,
        "key_add_pc": 0x00AFD7D4,
        "key_slot_va": 0x01E6B968,
        "load_pc": 0x00AFD7D8,
        "localization_call_pc": 0x00AFD7E4,
        "condition": "unconditional in event-93 branch",
    },),
    97: ({
        "key": "eventt970",
        "key_adrp_pc": 0x00AFBF60,
        "key_add_pc": 0x00AFBF64,
        "key_slot_va": 0x01E6B988,
        "load_pc": 0x00AFBF68,
        "localization_call_pc": 0x00AFBF74,
        "condition": "unconditional in event-97 branch",
    },),
    105: ({
        "key": "eventt1050",
        "key_adrp_pc": 0x00AFFBC4,
        "key_add_pc": 0x00AFFBC8,
        "key_slot_va": 0x01E6AFE0,
        "load_pc": 0x00AFFBCC,
        "localization_call_pc": 0x00AFFBD8,
        "condition": "unconditional in event-105 branch",
    },),
    106: ({
        "key": "eventt1060",
        "key_adrp_pc": 0x00AFB9C4,
        "key_add_pc": 0x00AFB9C8,
        "key_slot_va": 0x01E6AFE8,
        "load_pc": 0x00AFB9CC,
        "localization_call_pc": 0x00AFB9D8,
        "condition": "unconditional in event-106 branch",
    },),
    125: (
        {
            "key": "eventt1250",
            "key_adrp_pc": 0x00AFDD38,
            "key_add_pc": 0x00AFDD3C,
            "key_slot_va": 0x01E6B130,
            "load_pc": 0x00AFDD40,
            "localization_call_pc": 0x00AFDD4C,
            "condition": "unconditional prefix lookup in event-125 branch",
        },
        {
            "key": "eventt1251",
            "key_adrp_pc": 0x00AFDE34,
            "key_add_pc": 0x00AFDE38,
            "key_slot_va": 0x01E6B138,
            "load_pc": 0x00AFDE3C,
            "localization_call_pc": 0x00AFDE48,
            "condition": "lookup is reached when input Int32[] length is at least 4",
        },
    ),
}
RELATIONSHIP_EVENT_ASSEMBLY_SITES = {
    47: {
        "relation_token": (0x00AF669C, 0x00AF66A0, 0x00AF66A4, 0x00AF66AC),
        "name_token": (0x00AF6714, 0x00AF6718, 0x00AF671C, 0x00AF6724),
        "relation_value_to_string": 0x00AF6694, "relation_lookup": 0x00AF66C4,
        "name_value_to_string": 0x00AF670C, "first_concat": 0x00AF66E0,
        "output_stores": ((0x00AF66F0, 0x00AF66F4, 0), (0x00AF6730, 0x00AF6734, 1), (0x00AF67A4, 0x00AF67A8, 2)),
        "tail_concat": 0x00AF6798, "length_gate": (0x00AF6674, 0x00AF6678, 0x00AF667C, 0x00B07470),
        "prefix_key": "eventt470", "tail_keys": ["eventt471", "eventt472"],
        "raw_event_parts": ["eventt470", "relation{list[2]}", "name{list[3]}", "eventt471", "eventt472"],
    },
    48: {
        "relation_token": (0x00AF7C60, 0x00AF7C64, 0x00AF7C68, 0x00AF7C70),
        "name_token": (0x00AF7CD8, 0x00AF7CDC, 0x00AF7CE0, 0x00AF7CE8),
        "relation_value_to_string": 0x00AF7C58, "relation_lookup": 0x00AF7C88,
        "name_value_to_string": 0x00AF7CD0, "first_concat": 0x00AF7CA4,
        "output_stores": ((0x00AF7CB4, 0x00AF7CB8, 0), (0x00AF7CF4, 0x00AF7CF8, 1), (0x00AF7D68, 0x00AF7D6C, 2)),
        "tail_concat": 0x00AF7D5C, "length_gate": (0x00AF7C38, 0x00AF7C3C, 0x00AF7C40, 0x00B074A0),
        "prefix_key": "eventt470", "tail_keys": ["eventt471", "eventt480"],
        "raw_event_parts": ["eventt470", "relation{list[2]}", "name{list[3]}", "eventt471", "eventt480"],
    },
    49: {
        "relation_token": (0x00AF2628, 0x00AF262C, 0x00AF2630, 0x00AF2638),
        "name_token": (0x00AF26A0, 0x00AF26A4, 0x00AF26A8, 0x00AF26B0),
        "relation_value_to_string": 0x00AF2620, "relation_lookup": 0x00AF2650,
        "name_value_to_string": 0x00AF2698, "first_concat": 0x00AF266C,
        "output_stores": ((0x00AF267C, 0x00AF2680, 0), (0x00AF26BC, 0x00AF26C0, 1), (0x00AF2730, 0x00AF2734, 2)),
        "tail_concat": 0x00AF2724, "length_gate": (0x00AF2684, 0x00AF2688, 0x00AF268C, 0x00B07710),
        "prefix_key": "eventt470", "tail_keys": ["eventt471", "eventt490"],
        "length_gate_kind": "masked-min-four",
        "raw_event_parts": ["eventt470", "relation{list[2]}", "name{list[3]}", "eventt471", "eventt490"],
    },
    68: {
        "relation_token": (0x00AF6A6C, 0x00AF6A70, 0x00AF6A74, 0x00AF6A7C),
        "name_token": (0x00AF6AE4, 0x00AF6AE8, 0x00AF6AEC, 0x00AF6AF4),
        "relation_value_to_string": 0x00AF6A64, "relation_lookup": 0x00AF6A94,
        "name_value_to_string": 0x00AF6ADC, "first_concat": 0x00AF6AB0,
        "output_stores": ((0x00AF6AC0, 0x00AF6AC4, 0), (0x00AF6B00, 0x00AF6B04, 1), (0x00AF6B38, 0x00AF6B3C, 2)),
        "tail_concat": None, "length_gate": (0x00AF6A44, 0x00AF6A48, 0x00AF6A4C, 0x00B07480),
        "prefix_key": "eventt680", "tail_keys": ["eventt681"],
        "raw_event_parts": ["eventt680", "relation{list[2]}", "name{list[3]}", "eventt681"],
    },
}
EVENT_125_DYNAMIC_TOKEN_SITES = {
    "relation": {
        "key": "relation",
        "adrp_pc": 0x00AFDD88,
        "add_pc": 0x00AFDD8C,
        "slot_va": 0x01E6F418,
        "load_pc": 0x00AFDD90,
        "concat_call_pc": 0x00AFDD98,
    },
    "person_name": {
        "key": "name",
        "adrp_pc": 0x00AFDE00,
        "add_pc": 0x00AFDE04,
        "slot_va": 0x01E6E478,
        "load_pc": 0x00AFDE08,
        "concat_call_pc": 0x00AFDE10,
    },
}
SECOND_TABLE_BRANCH_BASE = 0x00AF89E4
FIRST_TABLE_BRANCH_BASE = 0x00AF1734
ARRAY_LENGTH_THUNK = 0x00A549C4
ARRAY_LENGTH_BODY = 0x00A87D4C
ARRAY_LENGTH_HELPER_WORDS = {
    0x00A549C4: 0x2A0103E1,  # MOV W1, W1 (register-preserving thunk instruction)
    0x00A549C8: 0x1400CCE1,  # B 0xA87D4C
    0x00A87D5C: 0xAA0103F4,  # MOV X20, X1 (helper length parameter)
    0x00A87D60: 0xAA0003F3,  # MOV X19, X0 (source array parameter)
    0x00A87D68: 0xD35FFE88,  # LSR X8, X20, #31 (negative length check)
    0x00A87D74: 0x97FF298F,  # BL 0xA523B0 (element-size query)
    0x00A87D7C: 0x9B147D16,  # MUL X22, X8, X20
    0x00A87D80: 0x910082C0,  # ADD X0, X22, #0x20 (Il2CppArray header)
    0x00A87E44: 0xF9000EB4,  # STR X20, [X21, #0x18] (array length)
}

EXPECTED_WORDS = {
    0x00AF170C: 0xB9402668,  # LDR W8, [X19, #0x24], list[1]
    0x00AF1710: 0x51000909,  # SUB W9, W8, #2
    0x00AF1714: 0x71012D3F,  # CMP W9, #0x4B
    0x00AF1718: 0x54039548,  # B.HI 0xAF89C0
    0x00AF171C: 0xB0007D4A,  # ADRP X10, first dispatch table
    0x00AF1720: 0x910EE94A,  # ADD X10, X10, #0x3BA
    0x00AF1724: 0x1000008B,  # ADR X11, #0x10
    0x00AF1728: 0x7869794C,  # LDRH W12, [X10, X9, LSL #1]
    0x00AF172C: 0x8B0C096B,  # ADD X11, X11, X12, LSL #2
    0x00AF1730: 0xD61F0160,  # BR X11
    0x00AF89C0: 0x51013909,  # SUB W9, W8, #0x4E (78)
    0x00AF89C4: 0x7101013F,  # CMP W9, #0x40 (64)
    0x00AF89C8: 0x54040EA8,  # B.HI 0xB00B9C
    0x00AF89CC: 0xD0007D0A,  # ADRP X10, second dispatch table
    0x00AF89D0: 0x9111494A,  # ADD X10, X10, #0x452
    0x00AF89D4: 0x1000008B,  # ADR X11, #0x10
    0x00AF89D8: 0x7869794C,  # LDRH W12, [X10, X9, LSL #1]
    0x00AF89DC: 0x8B0C096B,  # ADD X11, X11, X12, LSL #2
    0x00AF89E0: 0xD61F0160,  # BR X11
    0x00B77DF4: 0x97FDE236,  # BL infohistory.re
    0x00B77E10: 0x97FFFE46,  # BL root.gethistoty1
    0x00AF16FC: 0xAA1303F9,  # MOV X25, X19; retain input Int32[] base
    0x00AF1700: 0xB8418F28,  # LDR W8, [X25, #0x18]!; read array length and set X25 to the length field
    0x00AFDDE4: 0xB9400328,  # LDR W8, [X25]; reread input Int32[] length
    0x00AFDDE8: 0x721E751F,  # ANDS W31, W8, #0xFFFFFFFC
    0x00AFDDEC: 0x54056DA0,  # B.EQ 0xB08BA0; skip eventt1251 path for lengths 0..3
    0x00AFDDF0: 0x9100B260,  # ADD X0, X19, #0x2C; input array element 3
    0x00B9116C: 0xF9402B40,  # LDR X0, [X26, #0x50]; person.history List<Int32[]>
    0x00B911A0: 0x9405C1E3,  # BL 0xD0192C; get an item from person.history
    0x00B911AC: 0x97FF9AEE,  # BL root.addinfohistory with the retrieved Int32[]
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require_hash(path: Path, expected: str) -> str:
    actual = sha256(path.read_bytes())
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: expected {expected}, got {actual}")
    return actual


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    header = f"Method: {signature}"
    starts = [i for i, line in enumerate(lines) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one method {header!r}; found {len(starts)}")
    start = starts[0]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def conditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not an AArch64 B.cond instruction: {word:#010x}")
    return pc + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)


def unconditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    if word & 0xFC000000 != 0x14000000:
        raise ValueError(f"{pc:#x} is not an AArch64 B instruction: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def decode_halfword(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<H", binary, file_offset_for_va(segments, address, 2))[0]


def decode_string_literal_handle(metadata: bytes, handle: int) -> tuple[int, str]:
    usage_kind = (handle & 0xE0000000) >> 29
    literal_index = (handle & 0x1FFFFFFF) >> 1
    if usage_kind != 5:
        raise ValueError(f"expected IL2CPP StringLiteral handle kind 5, got {usage_kind} ({handle:#x})")
    literal, _byte_length, _data_index = metadata_literal(metadata, literal_index)
    return literal_index, literal


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    infohistory_isil = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    root_isil = ROOT_ISIL.read_text(encoding="utf-8")
    infohistory_cs = INFOHISTORY_CS.read_text(encoding="utf-8")
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    person_isil = PERSON_ISIL.read_text(encoding="utf-8")
    history_year = json.loads(HISTORY_YEAR_ANALYSIS.read_text(encoding="utf-8"))
    history_tokens = json.loads(HISTORY_TOKEN_ANALYSIS.read_text(encoding="utf-8"))
    combat_settlement = json.loads(COMBAT_SETTLEMENT_ANALYSIS.read_text(encoding="utf-8"))
    person_death = json.loads(PERSON_DEATH_ANALYSIS.read_text(encoding="utf-8"))
    guest_departure = json.loads(GUEST_DEPARTURE_ANALYSIS.read_text(encoding="utf-8"))
    sect_master_handover = json.loads(SECT_MASTER_HANDOVER_ANALYSIS.read_text(encoding="utf-8"))
    if (history_year.get("persons_log_binding", {}).get("status") != "confirmed"
            or history_year.get("save_serialization_binding", {}).get("output_file") != "persons_log.sa"):
        raise ValueError("person.addhistory -> persons_log.sa serialization binding is not confirmed")

    hashes = {
        "unity_framework": sha256(binary),
        "global_metadata": sha256(metadata),
        "cpp2il_infohistory_isil": require_hash(INFOHISTORY_ISIL, EXPECTED_HASHES[INFOHISTORY_ISIL]),
        "cpp2il_root_isil": require_hash(ROOT_ISIL, EXPECTED_HASHES[ROOT_ISIL]),
        "cpp2il_string_isil": require_hash(STRING_ISIL, EXPECTED_HASHES[STRING_ISIL]),
        "diffable_infohistory_cs": require_hash(INFOHISTORY_CS, EXPECTED_HASHES[INFOHISTORY_CS]),
        "diffable_root_cs": require_hash(ROOT_CS, EXPECTED_HASHES[ROOT_CS]),
        "cpp2il_person_isil": require_hash(PERSON_ISIL, EXPECTED_HASHES[PERSON_ISIL]),
        "native_person_history_year_analysis": require_hash(
            HISTORY_YEAR_ANALYSIS, EXPECTED_HISTORY_YEAR_ANALYSIS_SHA256
        ),
        "native_history_token_resolution_analysis": require_hash(
            HISTORY_TOKEN_ANALYSIS, EXPECTED_HISTORY_TOKEN_ANALYSIS_SHA256
        ),
        "native_combat_settlement_analysis": require_hash(
            COMBAT_SETTLEMENT_ANALYSIS, EXPECTED_COMBAT_SETTLEMENT_ANALYSIS_SHA256
        ),
        "native_person_death_analysis": require_hash(
            PERSON_DEATH_ANALYSIS, EXPECTED_PERSON_DEATH_ANALYSIS_SHA256
        ),
        "native_guest_departure_analysis": require_hash(
            GUEST_DEPARTURE_ANALYSIS, EXPECTED_GUEST_DEPARTURE_ANALYSIS_SHA256
        ),
        "native_sect_master_handover_analysis": require_hash(
            SECT_MASTER_HANDOVER_ANALYSIS, EXPECTED_SECT_MASTER_HANDOVER_ANALYSIS_SHA256
        ),
        "personal_history_text_resource_asset": require_hash(
            PERSONAL_HISTORY_TEXT_ASSET, EXPECTED_PERSONAL_HISTORY_TEXT_ASSET_SHA256
        ),
    }
    if hashes["unity_framework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 changed")
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat SHA-256 changed")
    personal_history_texts = json.loads(PERSONAL_HISTORY_TEXT_ASSET.read_text(encoding="utf-8"))

    if "Method: System.String[] re(System.Int32[] list)" not in infohistory_isil:
        raise ValueError("infohistory.re(Int32[]) Cpp2IL method signature changed")
    if "public static String[] re(Int32[] list)" not in infohistory_cs:
        raise ValueError("infohistory.re(Int32[]) declaration changed")
    if "public void addinfohistory(Int32[] list, int type = 0)" not in root_cs:
        raise ValueError("root.addinfohistory(Int32[], Int32) declaration changed")
    if "private GameObject gethistoty1(String[] text, int type = 0)" not in root_cs:
        raise ValueError("root.gethistoty1(String[], Int32) declaration changed")
    if "public List<Int32[]> history; //Field offset: 0x50" not in person_cs:
        raise ValueError("person.history List<Int32[]> field offset changed")
    year_method = history_year.get("method", {})
    if year_method.get("lookup_key") != "year" or "payload array element 0" not in year_method.get("writes_lookup_result_to", ""):
        raise ValueError("the pinned person.addhistory analysis no longer proves the year payload prefix")
    if person_death.get("person_reladead", {}).get("branches") != {
        "event_48": "roll < 0.4; feel -= 10",
        "event_49": "roll >= 0.7 or level_s < 1; feel += 30",
        "event_47": "0.4 <= roll < 0.7 and level_s >= 1; level_s = min(level_s, 9) - 1",
    }:
        raise ValueError("the pinned person.reladead event-47/48/49 branch evidence changed")
    if guest_departure.get("relaleave_effects", {}).get("personal_record") != (
        "[native-time, 68, relation-code, source-person-id]"
    ):
        raise ValueError("the pinned relaleave0 event-68 personal-history input shape changed")
    reladead_isil = method_body(person_isil, "System.Void reladead(person p9, System.Int32 rela)")
    for line in (
        "0x00B4BC6C MOVZ W9, 0x30", "0x00B4BC70 STR W9, [X1 + 0x24]",
        "0x00B4BC7C STR W20, [X1 + 0x28]", "0x00B4BC88 LDR W8, [X19 + 0x28]",
        "0x00B4BC8C STR W8, [X1 + 0x2C]", "0x00B4BC94 BL 0xB452A4",
        "0x00B4BD44 MOVZ W9, 0x31", "0x00B4BD48 STR W9, [X1 + 0x24]",
        "0x00B4BD54 STR W20, [X1 + 0x28]", "0x00B4BD60 LDR W8, [X19 + 0x28]",
        "0x00B4BD64 STR W8, [X1 + 0x2C]", "0x00B4BD6C BL 0xB452A4",
        "0x00B4BDF4 MOVZ W9, 0x2F", "0x00B4BDF8 STR W9, [X1 + 0x24]",
        "0x00B4BE04 STR W20, [X1 + 0x28]", "0x00B4BE10 LDR W8, [X19 + 0x28]",
        "0x00B4BE14 STR W8, [X1 + 0x2C]", "0x00B4BE1C BL 0xB452A4",
    ):
        if line not in reladead_isil:
            raise ValueError(f"event-47/48/49 personal payload instruction changed: {line}")
    if history_tokens.get("history_view_router", {}).get("array_handling") != (
        "gethistoty1 selects/instantiates the history-view prefab by type, then passes the original String[] reference directly to showtextwithbt with renderer type 0; it does not reorder or concatenate segments."
    ):
        raise ValueError("the pinned history renderer no longer proves ordered String[] segment forwarding")
    name_token = history_tokens.get("token_resolvers", {}).get("name", {}).get("token_format")
    if name_token != "name{personId}":
        raise ValueError(f"the pinned history renderer name token changed: {name_token!r}")

    addinfohistory = method_body(root_isil, "System.Void addinfohistory(System.Int32[] list, System.Int32 type = 0)")
    if "Call infohistory.re, X0" not in addinfohistory:
        raise ValueError("root.addinfohistory no longer calls infohistory.re")
    if "Call root.gethistoty1, X0, X1, X2" not in addinfohistory:
        raise ValueError("root.addinfohistory no longer passes formatter output to root.gethistoty1")

    ui_callers = []
    for signature in (
        "System.Void show10history(System.Int32 type0)",
        "System.Void showinfohis()",
    ):
        body = method_body(root_isil, signature)
        if "Call root.addinfohistory, X0, X1, X2" not in body:
            raise ValueError(f"{signature} no longer calls root.addinfohistory")
        ui_callers.append(signature.removeprefix("System.Void ").split("(", 1)[0])
    if root_isil.count("Call root.addinfohistory, X0, X1, X2") != len(ui_callers):
        raise ValueError("the root ISIL inventory has unexpected addinfohistory direct callers")
    showinfohis_body = method_body(root_isil, "System.Void showinfohis()")
    item_access_pos = showinfohis_body.find("Call 0xD0192C, X0, X1")
    addinfohistory_pos = showinfohis_body.find("Call root.addinfohistory, X0, X1, X2")
    if item_access_pos < 0 or addinfohistory_pos <= item_access_pos:
        raise ValueError("showinfohis no longer retrieves a person.history item before addinfohistory")
    if "0x00B9116C LDR X0, [X26 + 0x50]" not in showinfohis_body:
        raise ValueError("showinfohis no longer loads the person.history field at offset 0x50")
    if "0x00B911A0 BL 0xD0192C" not in showinfohis_body or "0x00B911AC BL 0xB77D64" not in showinfohis_body:
        raise ValueError("showinfohis raw item-access/addinfohistory call anchors changed")

    expected_anchors = (
        "0x00AF170C LDR W8, [X19 + 0x24]",
        "0x00AF1710 SUB W9, W8, 0x2",
        "0x00AF1714 CMP W9, 0x4B",
        "0x00AF1718 B.HI 0xAF89C0",
        "0x00AF89C0 SUB W9, W8, 0x4E",
        "0x00AF89C4 CMP W9, 0x40",
        "0x00AF89C8 B.HI 0xB00B9C",
    )
    for anchor in expected_anchors:
        if anchor not in infohistory_isil:
            raise ValueError(f"infohistory.re dispatch anchor changed: {anchor}")

    segments = macho_segments(binary)
    raw_words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 instruction changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        raw_words[hex(address)] = hex(actual)
    if branch_target(binary, segments, 0x00B911A0) != 0x00D0192C:
        raise ValueError("showinfohis person.history item-access call target changed")
    if branch_target(binary, segments, 0x00B911AC) != ROOT_ADDINFOHISTORY_ENTRY:
        raise ValueError("showinfohis no longer passes a person.history item to root.addinfohistory")
    for address, expected in ARRAY_LENGTH_HELPER_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"array-length helper instruction changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}"
            )
        raw_words[hex(address)] = hex(actual)
    if unconditional_branch_target(binary, segments, 0x00A549C8) != ARRAY_LENGTH_BODY:
        raise ValueError("array-length thunk no longer branches to the observed helper body")
    if branch_target(binary, segments, 0x00A87D74) != 0x00A523B0:
        raise ValueError("array-length helper no longer calls its observed element-size query")
    if branch_target(binary, segments, INFOHISTORY_CALL_PC) != INFOHISTORY_CALL_TARGET:
        raise ValueError("root.addinfohistory no longer directly calls infohistory.re")
    if branch_target(binary, segments, GET_HISTORY_TEXT_CALL_PC) != GET_HISTORY_TEXT_CALL_TARGET:
        raise ValueError("root.addinfohistory no longer calls root.gethistoty1")
    if conditional_branch_target(binary, segments, 0x00AF1718) != 0x00AF89C0:
        raise ValueError("the first personal-history dispatch no longer falls through to the second range above 77")
    if conditional_branch_target(binary, segments, 0x00AF89C8) != 0x00B00B9C:
        raise ValueError("the second personal-history dispatch fallback target changed")
    first_table = add_target(binary, 0x00AF1720, 10, adrp_target(binary, 0x00AF171C, 10))
    second_table = add_target(binary, 0x00AF89D0, 10, adrp_target(binary, 0x00AF89CC, 10))
    if first_table != 0x01A9A3BA or second_table != 0x01A9A452:
        raise ValueError(f"personal-history jump-table addresses changed: {first_table:#x}, {second_table:#x}")
    if not all(2 <= event_id <= 142 for event_id in KNOWN_EVENT_IDS):
        raise ValueError("one of the named resource-candidate event IDs moved outside the recovered dispatch range")

    event_branch_shapes = {}
    for event_id, expected in KNOWN_EVENT_BRANCHES.items():
        if event_id < 78:
            dispatch_table_va, dispatch_base, dispatch_first_event = first_table, FIRST_TABLE_BRANCH_BASE, 2
        else:
            dispatch_table_va, dispatch_base, dispatch_first_event = second_table, SECOND_TABLE_BRANCH_BASE, 78
        table_entry_va = dispatch_table_va + (event_id - dispatch_first_event) * 2
        table_entry = decode_halfword(binary, segments, table_entry_va)
        branch_entry = dispatch_base + (table_entry << 2)
        if branch_entry != expected["target"]:
            raise ValueError(
                f"event {event_id} jump-table target changed: expected {expected['target']:#x}, got {branch_entry:#x}"
            )
        if f"0x{branch_entry:08X}" not in infohistory_isil:
            raise ValueError(f"event {event_id} jump-table target is absent from the hash-pinned Cpp2IL listing")

        register = expected["slot_register"]
        slot_address = add_target(
            binary,
            branch_entry + 4,
            register,
            adrp_target(binary, branch_entry, register),
        )
        array_length_calls = []
        for movz_pc, call_pc, expected_length in expected["array_length_calls"]:
            array_length = decode_movz_w(binary, segments, movz_pc, 1)
            if array_length != expected_length:
                raise ValueError(f"event {event_id} array length changed at {movz_pc:#x}: {array_length}")
            if branch_target(binary, segments, call_pc) != ARRAY_LENGTH_THUNK:
                raise ValueError(f"event {event_id} array-length helper call changed at {call_pc:#x}")
            if f"0x{movz_pc:08X} MOVZ W1, 0x{array_length:X}" not in infohistory_isil:
                raise ValueError(f"event {event_id} array length is absent from the hash-pinned Cpp2IL listing")
            if f"0x{call_pc:08X} BL 0x{ARRAY_LENGTH_THUNK:X}" not in infohistory_isil:
                raise ValueError(f"event {event_id} array helper call is absent from the hash-pinned Cpp2IL listing")
            array_length_calls.append({
                "length": array_length,
                "length_instruction_va": hex(movz_pc),
                "length_instruction_word": hex(read_word(binary, segments, movz_pc)),
                "call_site_va": hex(call_pc),
                "call_instruction_word": hex(read_word(binary, segments, call_pc)),
                "call_target_va": hex(ARRAY_LENGTH_THUNK),
            })

        if slot_address != 0x01E34250:
            raise ValueError(f"event {event_id} shared source-array slot changed: {slot_address:#x}")
        source_pointer_loads = []
        for load_pc in expected["source_pointer_load_pcs"]:
            base_register = ldr_base(binary, segments, load_pc, 0)
            if base_register != register:
                raise ValueError(f"event {event_id} source-array load at {load_pc:#x} uses X{base_register}, expected X{register}")
            source_pointer_loads.append({
                "instruction_va": hex(load_pc),
                "instruction_word": hex(read_word(binary, segments, load_pc)),
                "base_register": f"X{base_register}",
            })
        event_branch_shapes[str(event_id)] = {
            "dispatch_table_entry_va": hex(table_entry_va),
            "dispatch_halfword": hex(table_entry),
            "dispatch_table_va": hex(dispatch_table_va),
            "branch_target_va": hex(branch_entry),
            "shared_array_source_pointer_slot_va": hex(slot_address),
            "source_array_pointer_loads": source_pointer_loads,
            "pointer_slot_addressing_instruction_words": [
                hex(read_word(binary, segments, branch_entry)),
                hex(read_word(binary, segments, branch_entry + 4)),
            ],
            "array_length_helper_calls": array_length_calls,
        }

    event2_entry_va = first_table + (NATIVE_EVENT_2_ID - 2) * 2
    event2_dispatch_halfword = decode_halfword(binary, segments, event2_entry_va)
    event2_branch_target = FIRST_TABLE_BRANCH_BASE + (event2_dispatch_halfword << 2)
    if event2_branch_target != NATIVE_EVENT_2_BRANCH_TARGET:
        raise ValueError(
            f"event 2 jump-table target changed: expected {NATIVE_EVENT_2_BRANCH_TARGET:#x}, "
            f"got {event2_branch_target:#x}"
        )
    event2_anchors = (
        "0x00AF1740 MOVZ W1, 0x1",
        "0x00AF1744 BL 0xA549C4",
        "0x00AF17A0 ADD X0, X19, 0x20",
        "0x00AF17A8 BL 0xF5955C",
        "0x00AF1818 BL 0xE00DC8",
        "0x00AF1830 STR X1, [X0 + 0x20]!",
    )
    for anchor in event2_anchors:
        if anchor not in infohistory_isil:
            raise ValueError(f"event-2 formatter anchor changed: {anchor}")

    event2_call_targets = {
        0x00AF1744: ARRAY_LENGTH_THUNK,
        0x00AF1790: 0x00CC027C,
        0x00AF17A8: 0x00F5955C,
        0x00AF17D4: 0x00CC027C,
        0x00AF1800: 0x00CC027C,
        0x00AF1818: 0x00E00DC8,
        0x00AF1834: 0x00A548A8,
    }
    for call_pc, expected_target in event2_call_targets.items():
        actual_target = branch_target(binary, segments, call_pc)
        if actual_target != expected_target:
            raise ValueError(
                f"event-2 formatter call changed at {call_pc:#x}: "
                f"expected {expected_target:#x}, got {actual_target:#x}"
            )
    if decode_movz_w(binary, segments, 0x00AF1740, 1) != 1:
        raise ValueError("event 2 no longer allocates a one-element String[]")

    event2_site = NATIVE_EVENT_2_KEY_SITE
    event2_key_slot = add_target(
        binary, event2_site["add_pc"], 8, adrp_target(binary, event2_site["adrp_pc"], 8)
    )
    if event2_key_slot != event2_site["expected_slot"]:
        raise ValueError(f"event-2 resource-key slot changed: {event2_key_slot:#x}")
    if ldr_base(binary, segments, event2_site["load_pc"], 1) != 8:
        raise ValueError("event-2 resource key no longer loads from its X8 StringLiteral slot")
    event2_handle = struct.unpack_from(
        "<Q", binary, file_offset_for_va(segments, event2_key_slot, 8)
    )[0]
    event2_literal_index, event2_key = decode_string_literal_handle(metadata, event2_handle)
    if event2_key != event2_site["key"] or event2_literal_index != event2_site["expected_literal_index"]:
        raise ValueError(f"event-2 resource key changed: {event2_key}[{event2_literal_index}]")
    if event2_key not in personal_history_texts:
        raise ValueError("the pinned history TextAsset no longer contains eventt20")
    if branch_target(binary, segments, event2_site["lookup_call_pc"]) != 0x00CC027C:
        raise ValueError("event-2 localized key no longer uses the pinned dictionary indexer")
    event2_concat = method_body(
        STRING_ISIL.read_text(encoding="utf-8"),
        "System.String Concat(System.String str0, System.String str1, System.String str2, System.String str3)",
    )
    if "0x00E00DC8 CBZ X0" not in event2_concat:
        raise ValueError("0xE00DC8 is no longer the pinned four-string concatenation method")
    event2_resource_binding = {
        "resource_key": event2_key,
        "resource_text": personal_history_texts[event2_key],
        "branch_target_va": hex(event2_branch_target),
        "global_string_literal_slot_va": hex(event2_key_slot),
        "string_literal_handle": hex(event2_handle),
        "metadata_string_literal_index": event2_literal_index,
        "key_load_instruction_va": hex(event2_site["load_pc"]),
        "shared_helper_call_site_va": hex(event2_site["lookup_call_pc"]),
        "shared_helper_target_va": hex(0x00CC027C),
        "selection_condition": "event-2 formatter branch; key is read for the sole output segment",
        "basis": "ARM64 global StringLiteral handle + hash-pinned metadata text + exact branch call site",
    }
    event2_segment_assembly = {
        "event_id": NATIVE_EVENT_2_ID,
        "dispatch_table_entry_va": hex(event2_entry_va),
        "dispatch_halfword": hex(event2_dispatch_halfword),
        "branch_target_va": hex(event2_branch_target),
        "personal_input_shape": ["root.ints['year']", 2],
        "input_fields_read": ["list[0] year", "list[1] event id"],
        "returned_array": {
            "allocation_length": 1,
            "ordered_components": ["event0", "Int32.ToString(list[0])", "event1", "eventt20"],
            "composition": "System.String.Concat(String, String, String, String) at 0xE00DC8; stored at output index 0",
        },
        "resource_bindings": [
            {
                "resource_key": "event0",
                "resource_text": personal_history_texts["event0"],
                "global_string_literal_slot_va": "0x1e6af30",
                "selection_condition": "unconditional date-prefix lookup in the event-2 branch",
            },
            {
                "resource_key": "event1",
                "resource_text": personal_history_texts["event1"],
                "global_string_literal_slot_va": "0x1e6af40",
                "selection_condition": "year-unit lookup in the event-2 branch",
            },
            event2_resource_binding,
        ],
        "fixed_event_text": personal_history_texts[event2_key],
        "raw_arm64_instruction_words": {
            hex(pc): hex(read_word(binary, segments, pc))
            for pc in (
                0x00AF1740, 0x00AF1744, 0x00AF1774, 0x00AF1778, 0x00AF177C,
                0x00AF1790, 0x00AF17A0, 0x00AF17A8, 0x00AF17C0, 0x00AF17C4,
                0x00AF17C8, 0x00AF17D4, 0x00AF17EC, 0x00AF17F0, 0x00AF17F4,
                0x00AF1800, 0x00AF1818, 0x00AF1830, 0x00AF1834,
            )
        },
        "native_year_cache_value": "UNKNOWN",
        "prototype_date_source": "captured local calendar year; displayed separately as prototype provenance",
        "basis": "hash-pinned event-2 jump-table entry, ARM64 resource handles, exact concat/output-store flow, and pinned TextAsset text",
    }
    event_branch_shapes[str(NATIVE_EVENT_2_ID)] = {
        "dispatch_table_entry_va": hex(event2_entry_va),
        "dispatch_halfword": hex(event2_dispatch_halfword),
        "dispatch_table_va": hex(first_table),
        "branch_target_va": hex(event2_branch_target),
        "shared_array_source_pointer_slot_va": "not used; branch allocates the one-element output directly",
        "array_length_helper_calls": [{
            "length": 1,
            "length_instruction_va": "0xaf1740",
            "length_instruction_word": hex(read_word(binary, segments, 0x00AF1740)),
            "call_site_va": "0xaf1744",
            "call_instruction_word": hex(read_word(binary, segments, 0x00AF1744)),
            "call_target_va": hex(ARRAY_LENGTH_THUNK),
        }],
        "event_text_resource_key": event2_key,
    }

    combat_event_id = 102
    combat_event_entry_va = second_table + (combat_event_id - 78) * 2
    combat_event_dispatch_halfword = decode_halfword(binary, segments, combat_event_entry_va)
    combat_event_branch_target = SECOND_TABLE_BRANCH_BASE + (combat_event_dispatch_halfword << 2)
    if combat_event_branch_target != 0x00AFC818:
        raise ValueError(
            f"combat event-102 formatter branch changed: expected 0xAFC818, got {combat_event_branch_target:#x}"
        )
    combat_event_anchors = (
        "0x00AFC824 MOVZ W1, 0x1",
        "0x00AFC828 BL 0xA549C4",
        "0x00AFC884 ADD X0, X19, 0x20",
        "0x00AFC88C BL 0xF5955C",
        "0x00AFC8FC BL 0xE00DC8",
        "0x00AFC910 BL 0x9465BC",
    )
    for anchor in combat_event_anchors:
        if anchor not in infohistory_isil:
            raise ValueError(f"combat event-102 formatter anchor changed: {anchor}")

    combat_event_array_length = decode_movz_w(binary, segments, 0x00AFC824, 1)
    if combat_event_array_length != 1:
        raise ValueError("combat event 102 no longer allocates a one-element String[]")
    combat_event_call_targets = {
        0x00AFC828: ARRAY_LENGTH_THUNK,
        0x00AFC874: 0x00CC027C,
        0x00AFC88C: 0x00F5955C,
        0x00AFC8B8: 0x00CC027C,
        0x00AFC8E4: 0x00CC027C,
        0x00AFC8FC: 0x00E00DC8,
        0x00AFC910: 0x009465BC,
    }
    for call_pc, expected_target in combat_event_call_targets.items():
        actual_target = branch_target(binary, segments, call_pc)
        if actual_target != expected_target:
            raise ValueError(
                f"combat event-102 formatter call changed at {call_pc:#x}: "
                f"expected {expected_target:#x}, got {actual_target:#x}"
            )

    combat_event_resource_sites = (
        {
            "key": "event0", "adrp_pc": 0x00AFC858, "add_pc": 0x00AFC85C,
            "load_pc": 0x00AFC860, "lookup_call_pc": 0x00AFC874,
            "expected_slot": 0x01E6AF30, "expected_literal_index": 9620,
        },
        {
            "key": "event1", "adrp_pc": 0x00AFC8A4, "add_pc": 0x00AFC8A8,
            "load_pc": 0x00AFC8AC, "lookup_call_pc": 0x00AFC8B8,
            "expected_slot": 0x01E6AF40, "expected_literal_index": 9622,
        },
        {
            "key": "ieventt1020", "adrp_pc": 0x00AFC8D0, "add_pc": 0x00AFC8D4,
            "load_pc": 0x00AFC8D8, "lookup_call_pc": 0x00AFC8E4,
            "expected_slot": 0x01E6CD58, "expected_literal_index": 10585,
        },
    )
    combat_event_resource_bindings = []
    for site in combat_event_resource_sites:
        key_slot = add_target(
            binary, site["add_pc"], 8, adrp_target(binary, site["adrp_pc"], 8)
        )
        if key_slot != site["expected_slot"]:
            raise ValueError(f"event-102 resource slot for {site['key']} changed: {key_slot:#x}")
        if ldr_base(binary, segments, site["load_pc"], 1) != 8:
            raise ValueError(f"event-102 resource key {site['key']} no longer loads from X8")
        handle = struct.unpack_from(
            "<Q", binary, file_offset_for_va(segments, key_slot, 8)
        )[0]
        literal_index, resource_key = decode_string_literal_handle(metadata, handle)
        if resource_key != site["key"] or literal_index != site["expected_literal_index"]:
            raise ValueError(
                f"event-102 resource key changed at {key_slot:#x}: "
                f"{resource_key}[{literal_index}]"
            )
        if resource_key not in personal_history_texts:
            raise ValueError(f"the pinned history TextAsset no longer contains {resource_key}")
        if branch_target(binary, segments, site["lookup_call_pc"]) != 0x00CC027C:
            raise ValueError(f"event-102 resource {resource_key} no longer uses the pinned dictionary indexer")
        combat_event_resource_bindings.append({
            "resource_key": resource_key,
            "resource_text": personal_history_texts[resource_key],
            "global_string_literal_slot_va": hex(key_slot),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "key_load_instruction_va": hex(site["load_pc"]),
            "shared_helper_call_site_va": hex(site["lookup_call_pc"]),
            "shared_helper_target_va": hex(0x00CC027C),
            "selection_condition": "unconditional lookup in the event-102 formatter branch",
        })

    if history_year["method"].get("writes_lookup_result_to") != (
        "the caller-supplied history payload array element 0 (data offset +0x20)"
    ):
        raise ValueError("person.addhistory no longer prepends the cached year to the history payload")
    combat_settlement_tag12 = combat_settlement.get("method", {}).get("defeat", {}).get("tag_12")
    if combat_settlement_tag12 != "restore attack to 1 and write personal history event 102":
        raise ValueError("ccrect0 no longer binds tag-12 defeat survival to personal-history event 102")
    combat_settlement_isil = method_body(root_isil, "System.Void ccrect0()")
    for anchor in (
        "Move W1, 2",
        "Move W8, 102",
        "Move [X1+36], W8",
        "Call person.addhistory, X0, X1",
    ):
        if anchor not in combat_settlement_isil:
            raise ValueError(f"ccrect0 event-102 writer anchor changed: {anchor}")

    combat_event_segment = {
        "event_id": combat_event_id,
        "writer": {
            "method": "root.ccrect0()",
            "branch": "tag-12 defeat survival",
            "pre_addhistory_array": [0, combat_event_id],
            "input_shape_after_person_addhistory": ["root.ints['year']", combat_event_id],
            "basis": (
                "hash-pinned combat-settlement report and Cpp2IL ccrect0 anchors; "
                "person.addhistory writes the cached year to payload element 0"
            ),
        },
        "dispatch_table_entry_va": hex(combat_event_entry_va),
        "dispatch_halfword": hex(combat_event_dispatch_halfword),
        "branch_target_va": hex(combat_event_branch_target),
        "input_fields_read": ["list[0] year", "list[1] event id"],
        "returned_array": {
            "allocation_length": combat_event_array_length,
            "ordered_components": ["event0", "Int32.ToString(list[0])", "event1", "ieventt1020"],
            "composition": "System.String.Concat(String, String, String, String) at 0xE00DC8; stored at output index 0",
            "output_store_index": 0,
        },
        "resource_bindings": combat_event_resource_bindings,
        "fixed_event_text": personal_history_texts["ieventt1020"],
        "raw_arm64_instruction_words": {
            hex(pc): hex(read_word(binary, segments, pc))
            for pc in (
                0x00AFC824, 0x00AFC828, 0x00AFC858, 0x00AFC85C, 0x00AFC860,
                0x00AFC874, 0x00AFC884, 0x00AFC88C, 0x00AFC8A4, 0x00AFC8A8,
                0x00AFC8AC, 0x00AFC8B8, 0x00AFC8D0, 0x00AFC8D4, 0x00AFC8D8,
                0x00AFC8E4, 0x00AFC8EC, 0x00AFC8F0, 0x00AFC8F4, 0x00AFC8FC,
                0x00AFC904, 0x00AFC908, 0x00AFC90C, 0x00AFC910,
            )
        },
        "native_year_cache_value": "UNKNOWN at the original combat event time",
        "prototype_date_source": "captured local calendar year when the native cache is unavailable",
        "basis": (
            "hash-pinned infohistory.re dispatch, ARM64 StringLiteral handles, exact one-element output and "
            "four-string concatenation flow, person.addhistory year-prefix evidence, and localized TextAsset text"
        ),
        "limitations": [
            "The exact root.ints['year'] value at the combat event is not controlled-runtime observed.",
            "Native visual wrapping and controlled original-app output parity remain unverified.",
        ],
    }
    event_branch_shapes[str(combat_event_id)] = {
        "dispatch_table_entry_va": hex(combat_event_entry_va),
        "dispatch_halfword": hex(combat_event_dispatch_halfword),
        "dispatch_table_va": hex(second_table),
        "branch_target_va": hex(combat_event_branch_target),
        "shared_array_source_pointer_slot_va": "not used; branch allocates the one-element output directly",
        "array_length_helper_calls": [{
            "length": combat_event_array_length,
            "length_instruction_va": "0xafc824",
            "length_instruction_word": hex(read_word(binary, segments, 0x00AFC824)),
            "call_site_va": "0xafc828",
            "call_instruction_word": hex(read_word(binary, segments, 0x00AFC828)),
            "call_target_va": hex(ARRAY_LENGTH_THUNK),
        }],
        "event_text_resource_key": "ieventt1020",
    }

    book_written_event_entry_va = first_table + (NATIVE_BOOK_WRITTEN_EVENT_ID - 2) * 2
    book_written_event_halfword = decode_halfword(binary, segments, book_written_event_entry_va)
    book_written_event_branch = NATIVE_BOOK_WRITTEN_BRANCH_BASE + (book_written_event_halfword << 2)
    if book_written_event_branch != NATIVE_BOOK_WRITTEN_BRANCH_TARGET:
        raise ValueError(
            f"event {NATIVE_BOOK_WRITTEN_EVENT_ID} branch changed: "
            f"expected {NATIVE_BOOK_WRITTEN_BRANCH_TARGET:#x}, got {book_written_event_branch:#x}"
        )
    if f"0x{book_written_event_branch:08X}" not in infohistory_isil:
        raise ValueError("the event-12 native personal-history branch is absent from the hash-pinned Cpp2IL listing")

    book_written_raw_words = {}
    for address, expected in NATIVE_BOOK_WRITTEN_BRANCH_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"event-12 instruction changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}"
            )
        book_written_raw_words[hex(address)] = hex(actual)

    book_written_call_targets = {
        0x00AF4BA8: ARRAY_LENGTH_THUNK,
        0x00AF4BF4: 0x00CC027C,
        0x00AF4C0C: 0x00F5955C,
        0x00AF4C38: 0x00CC027C,
        0x00AF4C64: 0x00CC027C,
        0x00AF4C7C: 0x00E00DC8,
        0x00AF4C90: 0x009465BC,
        0x00AF4CA8: 0x00F5955C,
        0x00AF4CC0: 0x00DF466C,
        0x00AF4CD0: 0x009465BC,
    }
    for call_pc, expected_target in book_written_call_targets.items():
        actual_target = branch_target(binary, segments, call_pc)
        if actual_target != expected_target:
            raise ValueError(
                f"event-12 call target changed at {call_pc:#x}: "
                f"expected {expected_target:#x}, got {actual_target:#x}"
            )
    concat_method = method_body(
        STRING_ISIL.read_text(encoding="utf-8"),
        "System.String Concat(System.String str0, System.String str1)",
    )
    if "0x00DF466C STP" not in concat_method:
        raise ValueError("0xDF466C is no longer the pinned System.String.Concat(String, String) method")
    if conditional_branch_target(binary, segments, 0x00AF4C9C) != 0x00B07318:
        raise ValueError("event-12 optional book-title length gate changed")

    book_written_key_bindings = []
    for site in NATIVE_BOOK_WRITTEN_KEYS:
        slot_address = add_target(
            binary,
            site["add_pc"],
            8,
            adrp_target(binary, site["adrp_pc"], 8),
        )
        if slot_address != site["expected_slot"]:
            raise ValueError(
                f"event-12 {site['key']} StringLiteral slot changed: "
                f"expected {site['expected_slot']:#x}, got {slot_address:#x}"
            )
        if ldr_base(binary, segments, site["load_pc"], 1 if site["key"] != "book" else 0) != 8:
            raise ValueError(f"event-12 {site['key']} StringLiteral load no longer uses X8")
        string_handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot_address, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, string_handle)
        if literal != site["key"] or literal_index != site["expected_literal_index"]:
            raise ValueError(
                f"event-12 StringLiteral changed at {slot_address:#x}: "
                f"expected {site['key']}[{site['expected_literal_index']}], "
                f"got {literal}[{literal_index}]"
            )
        if literal != "book" and literal not in personal_history_texts:
            raise ValueError(f"event-12 localized resource no longer contains {literal}")
        book_written_key_bindings.append({
            "resource_key": literal,
            "resource_text": personal_history_texts.get(literal),
            "literal_index": literal_index,
            "string_literal_slot_va": hex(slot_address),
            "string_literal_handle": hex(string_handle),
            "load_instruction_va": hex(site["load_pc"]),
        })

    book_written_event_anchors = (
        "0x00AF4B98 ADRP X8,",
        "0x00AF4B9C ADD X8, X8,",
        "0x00AF4BE0 LDR X1, [X8]",
        "0x00AF4BF4 BL 0xCC027C",
        "0x00AF4C04 ADD X0, X19, 0x20",
        "0x00AF4C38 BL 0xCC027C",
        "0x00AF4C64 BL 0xCC027C",
        "0x00AF4C7C BL 0xE00DC8",
        "0x00AF4C9C B.LS 0xB07318",
        "0x00AF4CA0 ADD X0, X19, 0x28",
        "0x00AF4CA8 BL 0xF5955C",
        "0x00AF4CC0 BL 0xDF466C",
    )
    for anchor in book_written_event_anchors:
        if anchor not in infohistory_isil:
            raise ValueError(f"event-12 Cpp2IL anchor changed: {anchor}")
    book_written_event = {
        "event_id": NATIVE_BOOK_WRITTEN_EVENT_ID,
        "dispatch_value_source": "person.history Int32[] element 1",
        "dispatch_table_entry_va": hex(book_written_event_entry_va),
        "dispatch_halfword": hex(book_written_event_halfword),
        "branch_target_va": hex(book_written_event_branch),
        "input_fields": {
            "year": "Int32[] element 0, converted to text",
            "event_id": "Int32[] element 1",
            "book_id": "Int32[] element 2 when array Length >= 3",
        },
        "return_shape": {
            "allocated_string_array_length": 2,
            "first_segment": "event0 + year.ToString() + event1 + w1re",
            "first_segment_localized_text": "第{year}年 撰寫了",
            "second_segment": "'book' + Int32[] element 2.ToString() when array Length >= 3",
            "dynamic_reference_token": {
                "prefix": "book",
                "value_source": "Int32[] element 2",
                "format": "book{book_id}",
                "direct_name_or_title_lookup_in_formatter": False,
            },
        },
        "resource_bindings": book_written_key_bindings,
        "native_call_targets": {hex(pc): hex(target) for pc, target in book_written_call_targets.items()},
        "optional_book_title_length_gate": {
            "compare_instruction_va": hex(0x00AF4C98),
            "branch_instruction_va": hex(0x00AF4C9C),
            "branch_target_va": hex(0x00B07318),
            "condition": "skip the book segment when array Length <= 2",
        },
        "raw_arm64_instruction_words": book_written_raw_words,
        "basis": "ARM64 first-dispatch table entry, instruction words, branch targets, IL2CPP StringLiteral handles, and hash-pinned resources.assets TextAsset",
        "limitations": [
            "The event-path refresh timing of root.ints['year'] is unresolved, so this does not establish which displayed year a completion receives.",
            "0xDF466C is System.String.Concat(String, String), so this formatter emits a book{ID} token; hash-pinned root.showtextwithbt then resolves book IDs through book.get_name and resolves name IDs through person fields. See native-history-token-resolution-analysis.json.",
            "The sect formatter segment order and gethistoty1 pass-through are verified by analyze_native_history_text_resources.py and analyze_native_history_token_resolution.py; missing person/book key fallbacks are separately pinned. Exact visual wrapping, spacing, and UI layout in showtextwithbt remain unresolved.",
        ],
    }

    verified_resource_bindings = {str(NATIVE_EVENT_2_ID): [event2_resource_binding]}
    verified_resource_bindings[str(combat_event_id)] = combat_event_resource_bindings
    for event_id, sites in PERSONAL_EVENT_TEXT_RESOURCE_SITES.items():
        event_bindings = []
        for site in sites:
            key_adrp_pc = site["key_adrp_pc"]
            key_add_pc = site["key_add_pc"]
            key_slot_va = add_target(
                binary,
                key_add_pc,
                8,
                adrp_target(binary, key_adrp_pc, 8),
            )
            if key_slot_va != site["key_slot_va"]:
                raise ValueError(
                    f"event {event_id} {site['key']} string-literal slot changed: "
                    f"expected {site['key_slot_va']:#x}, got {key_slot_va:#x}"
                )
            load_base = ldr_base(binary, segments, site["load_pc"], 1)
            if load_base != 8:
                raise ValueError(f"event {event_id} key load at {site['load_pc']:#x} no longer uses X8")
            string_handle = struct.unpack_from(
                "<Q", binary, file_offset_for_va(segments, key_slot_va, 8)
            )[0]
            literal_index, literal = decode_string_literal_handle(metadata, string_handle)
            if literal != site["key"]:
                raise ValueError(
                    f"event {event_id} metadata literal changed at {key_slot_va:#x}: "
                    f"expected {site['key']!r}, got {literal!r}"
                )
            if site["key"] not in personal_history_texts:
                raise ValueError(f"resource TextAsset no longer contains {site['key']}")
            call_target = branch_target(binary, segments, site["localization_call_pc"])
            if call_target != 0x00CC027C:
                raise ValueError(
                    f"event {event_id} {site['key']} helper target changed: {call_target:#x}"
                )
            cpp2il_anchors = (
                f"0x{key_adrp_pc:08X} ADRP X8,",
                f"0x{key_add_pc:08X} ADD X8, X8,",
                f"0x{site['load_pc']:08X} LDR X1, [X8]",
                f"0x{site['localization_call_pc']:08X} BL 0xCC027C",
            )
            for anchor in cpp2il_anchors:
                if anchor not in infohistory_isil:
                    raise ValueError(f"event {event_id} {site['key']} Cpp2IL anchor changed: {anchor}")
            event_bindings.append({
                "resource_key": literal,
                "resource_text": personal_history_texts[literal],
                "branch_target_va": hex(KNOWN_EVENT_BRANCHES[event_id]["target"]),
                "global_string_literal_slot_va": hex(key_slot_va),
                "string_literal_handle": hex(string_handle),
                "metadata_string_literal_index": literal_index,
                "key_load_instruction_va": hex(site["load_pc"]),
                "shared_helper_call_site_va": hex(site["localization_call_pc"]),
                "shared_helper_target_va": hex(call_target),
                "selection_condition": site["condition"],
                "basis": "ARM64 global StringLiteral handle + hash-pinned metadata text + exact branch call site",
            })
        verified_resource_bindings[str(event_id)] = event_bindings

    handover_history = sect_master_handover.get("history", {})
    if (handover_history.get("event_id") != NATIVE_EVENT_139_ID
        or handover_history.get("personal_history_call") != "0x00BA2028"
        or sect_master_handover.get("handover", {}).get("call_targets", {}).get("personal_history", {}).get("target")
            != "0x00B452A4"):
        raise ValueError("the hash-pinned sect-master event-139 personal-history writer changed")
    dischoosejob1 = method_body(root_isil, "System.Void dischoosejob1(System.Int32 n)")
    for anchor in (
        "0x00BA1FF8 MOVZ W1, 0x2",
        "0x00BA1FFC BL 0xA549C4",
        "0x00BA2014 MOVZ W8, 0x8B",
        "0x00BA2018 STR W8, [X1 + 0x24]",
        "0x00BA2028 BL 0xB452A4",
    ):
        if anchor not in dischoosejob1:
            raise ValueError(f"event-139 personal writer anchor changed: {anchor}")
    if decode_movz_w(binary, segments, 0x00BA1FF8, 1) != 2:
        raise ValueError("event-139 personal writer no longer allocates a two-element payload")
    if branch_target(binary, segments, 0x00BA1FFC) != ARRAY_LENGTH_THUNK:
        raise ValueError("event-139 personal writer payload allocation call changed")
    if decode_movz_w(binary, segments, 0x00BA2014, 8) != NATIVE_EVENT_139_ID:
        raise ValueError("event-139 personal writer event-code store changed")
    if read_word(binary, segments, 0x00BA2018) != 0xB9002428:
        raise ValueError("event-139 personal writer no longer stores the event code at payload[1]")
    if branch_target(binary, segments, 0x00BA2028) != 0x00B452A4:
        raise ValueError("event-139 personal writer no longer calls person.addhistory")
    writer_payload_shape = ["root.ints['year']", NATIVE_EVENT_139_ID]
    if "payload array element 0" not in year_method.get("writes_lookup_result_to", ""):
        raise ValueError("person.addhistory no longer proves the year write to event-139 payload[0]")

    event139_entry_va = second_table + (NATIVE_EVENT_139_ID - 78) * 2
    event139_dispatch_halfword = decode_halfword(binary, segments, event139_entry_va)
    event139_branch_target = SECOND_TABLE_BRANCH_BASE + (event139_dispatch_halfword << 2)
    if event139_branch_target != NATIVE_EVENT_139_BRANCH_TARGET:
        raise ValueError(
            f"event 139 jump-table target changed: expected {NATIVE_EVENT_139_BRANCH_TARGET:#x}, "
            f"got {event139_branch_target:#x}"
        )
    event139_allocation_length = decode_movz_w(binary, segments, 0x00B00400, 1)
    if event139_allocation_length != 1:
        raise ValueError("event-139 personal formatter output String[] length changed")
    if branch_target(binary, segments, 0x00B00404) != ARRAY_LENGTH_THUNK:
        raise ValueError("event-139 personal formatter output allocation call changed")
    if branch_target(binary, segments, 0x00B00468) != 0x00F5955C:
        raise ValueError("event-139 personal formatter year-to-string call changed")
    if branch_target(binary, segments, 0x00B004D8) != 0x00E00DC8:
        raise ValueError("event-139 personal formatter four-part concat call changed")
    if read_word(binary, segments, 0x00B004E8) != 0xD2800001:
        raise ValueError("event-139 personal formatter output store index changed")
    if branch_target(binary, segments, 0x00B004EC) != 0x009465BC:
        raise ValueError("event-139 personal formatter output array store call changed")
    if unconditional_branch_target(binary, segments, 0x00B004F0) != 0x00AF9B94:
        raise ValueError("event-139 personal formatter return path changed")

    event139_resource_bindings = []
    for site in NATIVE_EVENT_139_RESOURCE_SITES:
        slot_va = add_target(binary, site["add_pc"], 8, adrp_target(binary, site["adrp_pc"], 8))
        if slot_va != site["slot_va"]:
            raise ValueError(
                f"event 139 {site['key']} raw StringLiteral slot changed: "
                f"expected {site['slot_va']:#x}, got {slot_va:#x}"
            )
        if ldr_base(binary, segments, site["load_pc"], 1) != 8:
            raise ValueError(f"event 139 {site['key']} no longer loads its key handle through X8")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot_va, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != site["key"] or literal_index != site["literal_index"]:
            raise ValueError(
                f"event 139 metadata StringLiteral changed at {slot_va:#x}: "
                f"{literal!r}[{literal_index}]"
            )
        resource_text = personal_history_texts.get(literal)
        if not isinstance(resource_text, str):
            raise ValueError(f"event 139 localized key {literal} is absent from TextAsset af")
        helper_target = branch_target(binary, segments, site["call_pc"])
        if helper_target != 0x00CC027C:
            raise ValueError(f"event 139 {literal} localization helper changed: {helper_target:#x}")
        event139_resource_bindings.append({
            "resource_key": literal,
            "resource_text": resource_text,
            "global_string_literal_slot_va": hex(slot_va),
            "string_literal_handle": hex(handle),
            "metadata_string_literal_index": literal_index,
            "key_load_instruction_va": hex(site["load_pc"]),
            "shared_helper_call_site_va": hex(site["call_pc"]),
            "shared_helper_target_va": hex(helper_target),
            "selection_condition": "read unconditionally by the event-139 branch",
            "basis": "raw ARM64 ADRP/ADD/LDR + kind-5 metadata StringLiteral handle + hash-pinned TextAsset",
        })
    if tuple(binding["resource_key"] for binding in event139_resource_bindings) != (
        "event0", "event1", "eventt1390"
    ):
        raise ValueError("event-139 native segment key order changed")
    if [binding["resource_text"] for binding in event139_resource_bindings] != [
        personal_history_texts["event0"], personal_history_texts["event1"], "成為新的掌門"
    ]:
        raise ValueError("event-139 native resource text changed")
    verified_resource_bindings[str(NATIVE_EVENT_139_ID)] = event139_resource_bindings

    event139_segment_assembly = {
        "event_id": NATIVE_EVENT_139_ID,
        "dispatch_table_entry_va": hex(event139_entry_va),
        "dispatch_halfword": hex(event139_dispatch_halfword),
        "branch_target_va": hex(event139_branch_target),
        "writer_evidence": {
            "report": str(SECT_MASTER_HANDOVER_ANALYSIS.relative_to(PROJECT)),
            "analysis_sha256": hashes["native_sect_master_handover_analysis"],
            "personal_history_call_site_va": "0xba2028",
            "person_addhistory_target_va": "0xb452a4",
            "writer_payload_before_year_mutation": [0, NATIVE_EVENT_139_ID],
            "formatter_input_shape": writer_payload_shape,
            "year_mutation_evidence": str(HISTORY_YEAR_ANALYSIS.relative_to(PROJECT)),
            "year_mutation_analysis_sha256": hashes["native_person_history_year_analysis"],
        },
        "verified_resource_texts": {
            binding["resource_key"]: binding["resource_text"]
            for binding in event139_resource_bindings
        },
        "returned_array": {
            "allocation_length": event139_allocation_length,
            "ordered_components": ["event0 + Int32.ToString(list[0]) + event1 + eventt1390"],
            "input_year_read": {"payload_index": 0, "instruction_va": "0xb00460"},
            "output_store_indexes": [{"index": 0, "set_item_call_site_va": "0xb004ec"}],
            "concat_call_site_va": "0xb004d8",
            "concat_target_va": "0xe00dc8",
            "renderer": "root.gethistoty1 forwards the single String[] segment to showtextwithbt",
        },
        "raw_arm64_instruction_words": {
            hex(pc): hex(read_word(binary, segments, pc))
            for pc in (
                0x00BA1FF8, 0x00BA1FFC, 0x00BA2014, 0x00BA2018, 0x00BA2028,
                0x00B00400, 0x00B00404, 0x00B00434, 0x00B00438, 0x00B0043C,
                0x00B00450, 0x00B00454, 0x00B00458, 0x00B00460, 0x00B00468,
                0x00B00480, 0x00B00484, 0x00B00488, 0x00B00494, 0x00B004AC,
                0x00B004B0, 0x00B004B4, 0x00B004C0, 0x00B004D8, 0x00B004E8,
                0x00B004EC, 0x00B004F0,
            )
        },
        "basis": "hash-pinned writer payload, raw ARM64 dispatch/body instructions, metadata StringLiteral handles, TextAsset values and renderer pass-through",
    }

    legacy_history_event_assemblies = {}
    legacy_history_assembly_words = {}
    legacy_token_resolvers = history_tokens.get("token_resolvers", {})
    if legacy_token_resolvers.get("legacy", {}).get("token_format") != "legacy{legacyId}":
        raise ValueError("the pinned history renderer no longer verifies legacy{legacyId}")
    if legacy_token_resolvers.get("name", {}).get("token_format") != "name{personId}":
        raise ValueError("the pinned history renderer no longer verifies name{personId}")
    if history_tokens.get("missing_dictionary_key_behavior", {}).get("legacy_name", {}).get("fallback", {}).get("localized_value") != "不詳":
        raise ValueError("the pinned legacy resolver no longer proves the native 不詳 fallback")

    deadfly = person_death.get("person_deadfly", {})
    legacy_writer = deadfly.get("legacy_inheritance", {})
    writer_sites = legacy_writer.get("instruction_sites", {})
    writer_targets = legacy_writer.get("call_targets", {})
    if (writer_sites.get("deceased_event17_id") != "0xb464a4"
        or writer_sites.get("deceased_event17_heir_id_store") != "0xb464d4"
        or writer_sites.get("deceased_event17_legacy_id_store") != "0xb464e4"
        or writer_sites.get("deceased_event17_addhistory_call") != "0xb464f0"
        or writer_sites.get("deceased_event18_id") != "0xb46650"
        or writer_sites.get("deceased_event18_legacy_id_load") != "0xb46660"
        or writer_sites.get("deceased_event18_addhistory_call") != "0xb4666c"
        or writer_targets.get("deceased_event17_addhistory_call") != "0xb452a4"
        or writer_targets.get("deceased_event18_addhistory_call") != "0xb452a4"):
        raise ValueError("the hash-pinned person.deadfly personal event-17/18 writer evidence changed")
    if (writer_sites.get("heir_event7_id") != "0xb4655c"
        or writer_sites.get("heir_event7_deceased_id_load") != "0xb4656c"
        or writer_sites.get("heir_event7_legacy_id_load") != "0xb4657c"
        or writer_sites.get("heir_event7_addhistory_call") != "0xb4658c"
        or writer_targets.get("heir_event7_addhistory_call") != "0xb452a4"
        or legacy_writer.get("events", {}).get("event_7_heir_person_payload")
            != "personal fields: sourcePersonId, legacyId"):
        raise ValueError("the hash-pinned person.deadfly personal event-7 writer evidence changed")

    for event_id, sites in NATIVE_LEGACY_HISTORY_EVENTS.items():
        dispatch_table_va = first_table if event_id < 78 else second_table
        dispatch_base = FIRST_TABLE_BRANCH_BASE if event_id < 78 else SECOND_TABLE_BRANCH_BASE
        dispatch_first_event = 2 if event_id < 78 else 78
        table_entry_va = dispatch_table_va + (event_id - dispatch_first_event) * 2
        table_entry = decode_halfword(binary, segments, table_entry_va)
        branch_entry = dispatch_base + (table_entry << 2)
        if branch_entry != sites["target"]:
            raise ValueError(
                f"event {event_id} jump-table target changed: expected {sites['target']:#x}, got {branch_entry:#x}"
            )
        length = decode_movz_w(binary, segments, sites["allocation_length_pc"], 1)
        if length != sites["allocation_length"]:
            raise ValueError(f"event {event_id} output String[] allocation length changed: {length}")
        if branch_target(binary, segments, sites["allocation_call_pc"]) != ARRAY_LENGTH_THUNK:
            raise ValueError(f"event {event_id} output String[] allocation helper target changed")
        if branch_target(binary, segments, sites["first_concat_call_pc"]) != 0x00E00DC8:
            raise ValueError(f"event {event_id} first localized segment concat target changed")

        event_bindings = []
        dynamic_tokens = {}
        instruction_pcs = {
            sites["allocation_length_pc"], sites["allocation_call_pc"], sites["first_concat_call_pc"],
            sites["legacy_concat_call_pc"], *[store_pc for _index_pc, store_pc, _index, _word in sites["output_stores"]],
            *[read_pc for read_pc, _index, _purpose in sites["payload_index_reads"]],
        }
        if "name_concat_call_pc" in sites:
            instruction_pcs.add(sites["name_concat_call_pc"])
        for site in sites["resource_sites"]:
            slot = add_target(binary, site["add_pc"], 8, adrp_target(binary, site["adrp_pc"], 8))
            if slot != site["slot_va"]:
                raise ValueError(
                    f"event {event_id} {site['key']} StringLiteral slot changed: "
                    f"expected {site['slot_va']:#x}, got {slot:#x}"
                )
            is_dynamic_token = site["key"] in ("legacy", "name")
            destination_register = 0 if is_dynamic_token else 1
            if ldr_base(binary, segments, site["load_pc"], destination_register) != 8:
                raise ValueError(f"event {event_id} {site['key']} no longer loads its StringLiteral through X8")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal != site["key"] or literal_index != site["index"]:
                raise ValueError(
                    f"event {event_id} StringLiteral changed at {slot:#x}: {literal!r}[{literal_index}]"
                )
            call_target = branch_target(binary, segments, site["call_pc"])
            expected_target = 0x00DF466C if is_dynamic_token else 0x00CC027C
            if call_target != expected_target:
                raise ValueError(f"event {event_id} {site['key']} helper target changed: {call_target:#x}")
            load_register = "X0" if is_dynamic_token else "X1"
            for anchor in (
                f"0x{site['adrp_pc']:08X} ADRP X8,",
                f"0x{site['add_pc']:08X} ADD X8, X8,",
                f"0x{site['load_pc']:08X} LDR {load_register}, [X8]",
                f"0x{site['call_pc']:08X} BL 0x{expected_target:X}",
            ):
                if anchor not in infohistory_isil:
                    raise ValueError(f"event {event_id} {site['key']} Cpp2IL anchor changed: {anchor}")
            if is_dynamic_token:
                resolver = "legacy" if site["key"] == "legacy" else "name"
                dynamic_tokens[site["key"]] = {
                    "token_format": legacy_token_resolvers[resolver]["token_format"],
                    "marker": literal,
                    "global_string_literal_slot_va": hex(slot),
                    "string_literal_handle": hex(handle),
                    "metadata_string_literal_index": literal_index,
                    "concat_call_site_va": hex(site["call_pc"]),
                    "concat_target_va": hex(call_target),
                }
            else:
                resource_text = personal_history_texts.get(literal)
                if not isinstance(resource_text, str):
                    raise ValueError(f"event {event_id} localized key {literal} is absent from TextAsset af")
                event_bindings.append({
                    "resource_key": literal,
                    "resource_text": resource_text,
                    "branch_target_va": hex(branch_entry),
                    "global_string_literal_slot_va": hex(slot),
                    "string_literal_handle": hex(handle),
                    "metadata_string_literal_index": literal_index,
                    "key_load_instruction_va": hex(site["load_pc"]),
                    "shared_helper_call_site_va": hex(site["call_pc"]),
                    "shared_helper_target_va": hex(call_target),
                    "selection_condition": "read unconditionally by the native event branch",
                    "basis": "ARM64 global StringLiteral handle + hash-pinned metadata text + branch-specific localization call",
                })
            instruction_pcs.update((site["adrp_pc"], site["add_pc"], site["load_pc"], site["call_pc"]))

        if tuple(binding["resource_key"] for binding in event_bindings) != sites["localized_keys"]:
            raise ValueError(f"event {event_id} localized segment order changed")
        if branch_target(binary, segments, sites["legacy_concat_call_pc"]) != 0x00DF466C:
            raise ValueError(f"event {event_id} legacy{{ID}} concat helper target changed")
        if event_id in (7, 17) and branch_target(binary, segments, sites["name_concat_call_pc"]) != 0x00DF466C:
            raise ValueError(f"event {event_id} name{{ID}} concat helper target changed")

        store_indexes = []
        for index_pc, store_pc, expected_index, expected_word in sites["output_stores"]:
            if read_word(binary, segments, index_pc) != expected_word:
                raise ValueError(f"event {event_id} output array index instruction changed at {index_pc:#x}")
            if branch_target(binary, segments, store_pc) != 0x009465BC:
                raise ValueError(f"event {event_id} output array store helper changed at {store_pc:#x}")
            instruction_pcs.update((index_pc, store_pc))
            store_indexes.append({"index": expected_index, "set_item_call_site_va": hex(store_pc)})

        payload_reads = []
        for read_pc, index, purpose in sites["payload_index_reads"]:
            expected_offset = 0x20 + index * 4
            anchor = f"0x{read_pc:08X} ADD X0, X19, 0x{expected_offset:X}"
            if anchor not in infohistory_isil:
                raise ValueError(f"event {event_id} {purpose} payload index access changed: {anchor}")
            instruction_pcs.add(read_pc)
            payload_reads.append({"payload_index": index, "purpose": purpose, "instruction_va": hex(read_pc)})

        required_anchors = [
            f"0x{sites['allocation_length_pc']:08X} MOVZ W1, 0x{length:X}",
            f"0x{sites['allocation_call_pc']:08X} BL 0x{ARRAY_LENGTH_THUNK:X}",
            f"0x{sites['first_concat_call_pc']:08X} BL 0xE00DC8",
            f"0x{sites['legacy_concat_call_pc']:08X} BL 0xDF466C",
        ]
        if event_id in (7, 17):
            required_anchors.append(f"0x{sites['name_concat_call_pc']:08X} BL 0xDF466C")
        for anchor in required_anchors:
            if anchor not in infohistory_isil:
                raise ValueError(f"event {event_id} segment assembly Cpp2IL anchor changed: {anchor}")

        verified_resource_bindings[str(event_id)] = event_bindings
        writer_is_heir = event_id == 7
        writer_event_id_site = writer_sites[
            "heir_event7_id" if writer_is_heir else
            "deceased_event17_id" if event_id == 17 else "deceased_event18_id"
        ]
        writer_call_site = writer_sites[
            "heir_event7_addhistory_call" if writer_is_heir else
            "deceased_event17_addhistory_call" if event_id == 17 else "deceased_event18_addhistory_call"
        ]
        writer_call_target = writer_targets[
            "heir_event7_addhistory_call" if writer_is_heir else
            "deceased_event17_addhistory_call" if event_id == 17 else "deceased_event18_addhistory_call"
        ]
        legacy_history_event_assemblies[str(event_id)] = {
            "event_id": event_id,
            "dispatch_table_entry_va": hex(table_entry_va),
            "dispatch_halfword": hex(table_entry),
            "branch_target_va": hex(branch_entry),
            "personal_input_shape": (
                ["root.ints['year']", 7, "sourcePersonId", "legacyId"] if event_id == 7 else
                ["root.ints['year']", 17, "heirPersonId", "legacyId"] if event_id == 17
                else ["root.ints['year']", 18, "legacyId"]
            ),
            "writer_evidence": {
                "report": str(PERSON_DEATH_ANALYSIS.relative_to(PROJECT)),
                "analysis_sha256": hashes["native_person_death_analysis"],
                "writer_person_role": "heir" if writer_is_heir else "deceased",
                "person_event_id_store_va": writer_event_id_site,
                "person_addhistory_call_site_va": writer_call_site,
                "person_addhistory_target_va": writer_call_target,
                "deceased_person_event_id_store_va": None if writer_is_heir else writer_event_id_site,
                "deceased_person_addhistory_target_va": None if writer_is_heir else writer_call_target,
                "payload_field_basis": (
                    "person.deadfly writes sourcePersonId and legacyId before person.addhistory on the inherited heir; the formatter reads payload indexes 2 and 3"
                    if event_id == 7 else
                    "person.deadfly writes heirPersonId and legacyId before person.addhistory; the formatter reads payload indexes 2 and 3"
                    if event_id == 17 else
                    "person.deadfly writes event 18 and passes the deceased record to person.addhistory; the formatter reads legacyId at payload index 2"
                ),
            },
            "verified_resource_texts": {
                binding["resource_key"]: binding["resource_text"] for binding in event_bindings
            },
            "dynamic_tokens": dynamic_tokens,
            "returned_array": {
                "allocation_length": length,
                "ordered_components": sites["ordered_components"],
                "payload_reads": payload_reads,
                "output_store_indexes": store_indexes,
                "legacy_missing_key_fallback": "不詳",
                "renderer": "root.gethistoty1 forwards String[] order; legacy{ID} resolves through the native legacy table and name{ID} resolves through the native person table",
            },
            "raw_arm64_instruction_words": {
                hex(pc): hex(read_word(binary, segments, pc)) for pc in sorted(instruction_pcs)
            },
            "basis": "hash-pinned dispatch entry, output allocation, metadata StringLiteral handles, TextAsset resources, payload index reads, array stores, deadfly writer report, and legacy/name token resolver report",
        }
        legacy_history_assembly_words[str(event_id)] = legacy_history_event_assemblies[str(event_id)]["raw_arm64_instruction_words"]

    event125_dynamic_token_bindings = {}
    for token_name, site in EVENT_125_DYNAMIC_TOKEN_SITES.items():
        slot_address = add_target(
            binary,
            site["add_pc"],
            8,
            adrp_target(binary, site["adrp_pc"], 8),
        )
        if slot_address != site["slot_va"]:
            raise ValueError(
                f"event 125 {site['key']} StringLiteral slot changed: "
                f"expected {site['slot_va']:#x}, got {slot_address:#x}"
            )
        if ldr_base(binary, segments, site["load_pc"], 0) != 8:
            raise ValueError(f"event 125 {site['key']} load no longer reads the X8 StringLiteral slot")
        string_handle = struct.unpack_from(
            "<Q", binary, file_offset_for_va(segments, slot_address, 8)
        )[0]
        literal_index, literal = decode_string_literal_handle(metadata, string_handle)
        if literal != site["key"]:
            raise ValueError(
                f"event 125 metadata literal changed at {slot_address:#x}: "
                f"expected {site['key']!r}, got {literal!r}"
            )
        if f"0x{site['adrp_pc']:08X} ADRP X8," not in infohistory_isil:
            raise ValueError(f"event 125 {site['key']} ADRP instruction is absent from Cpp2IL")
        if f"0x{site['add_pc']:08X} ADD X8, X8," not in infohistory_isil:
            raise ValueError(f"event 125 {site['key']} ADD instruction is absent from Cpp2IL")
        if f"0x{site['load_pc']:08X} LDR X0, [X8]" not in infohistory_isil:
            raise ValueError(f"event 125 {site['key']} literal load is absent from Cpp2IL")
        if branch_target(binary, segments, site["concat_call_pc"]) != 0x00DF466C:
            raise ValueError(f"event 125 {site['key']} numeric token concat call changed")
        event125_dynamic_token_bindings[token_name] = {
            "literal": literal,
            "global_string_literal_slot_va": hex(slot_address),
            "string_literal_handle": hex(string_handle),
            "metadata_string_literal_index": literal_index,
            "load_instruction_va": hex(site["load_pc"]),
            "token_concat_call_site_va": hex(site["concat_call_pc"]),
            "token_concat_call_target_va": hex(0x00DF466C),
        }

    relation_texts = {
        str(relation_code): personal_history_texts.get(f"relation{relation_code}")
        for relation_code in (-1, 0, 1, 2, 3, 4, 5)
    }
    if any(not isinstance(value, str) for value in relation_texts.values()):
        raise ValueError("the pinned TextAsset no longer contains every event-125 relation label")

    event125_string_concat = method_body(
        STRING_ISIL.read_text(encoding="utf-8"),
        "System.String Concat(System.String[] values)",
    )
    if "0x00E00EB4 STP" not in event125_string_concat:
        raise ValueError("0xE00EB4 is no longer the pinned String.Concat(String[]) method")
    event125_call_targets = {
        0x00AFDD98: 0x00DF466C,
        0x00AFDDB0: 0x00CC027C,
        0x00AFDDCC: 0x00E00EB4,
        0x00AFDE10: 0x00DF466C,
        0x00AFDE20: 0x009465BC,
        0x00AFDE48: 0x00CC027C,
        0x00AFDE58: 0x009465BC,
    }
    for call_pc, expected_target in event125_call_targets.items():
        actual_target = branch_target(binary, segments, call_pc)
        if actual_target != expected_target:
            raise ValueError(
                f"event-125 assembly call changed at {call_pc:#x}: "
                f"expected {expected_target:#x}, got {actual_target:#x}"
            )

    event125_array_store_sites = {
        0x00AFDCC4: 0,
        0x00AFDCE8: 1,
        0x00AFDD20: 2,
        0x00AFDD58: 3,
        0x00AFDDBC: 4,
        0x00AFDDDC: 0,
        0x00AFDE1C: 1,
        0x00AFDE54: 2,
    }
    for instruction_pc, expected_index in event125_array_store_sites.items():
        actual_index = decode_movz_w(binary, segments, instruction_pc, 1)
        if actual_index != expected_index:
            raise ValueError(
                f"event-125 String[] segment index changed at {instruction_pc:#x}: "
                f"expected {expected_index}, got {actual_index}"
            )
    for instruction_pc in (0x00AFDCC8, 0x00AFDCEC, 0x00AFDD24, 0x00AFDD5C, 0x00AFDDC0, 0x00AFDDE0):
        if branch_target(binary, segments, instruction_pc) != 0x009465BC:
            raise ValueError(f"event-125 String[] store call changed at {instruction_pc:#x}")

    for relation_code, text in relation_texts.items():
        if f"relation{relation_code}" not in personal_history_texts:
            raise ValueError(f"event-125 relation resource relation{relation_code} is missing")

    if conditional_branch_target(binary, segments, 0x00AFDDEC) != 0x00B08BA0:
        raise ValueError("eventt1251 length gate branch target changed")
    if "0x00AFDDE4 LDR W8, [X25]" not in infohistory_isil or "0x00AFDDE8 ANDS W31, W8, 0xFFFFFFFC" not in infohistory_isil:
        raise ValueError("event-125 input-array length condition changed in the hash-pinned listing")

    event125_instruction_sites = (
        0x00AFDC98, 0x00AFDCA0, 0x00AFDCB4, 0x00AFDCC4, 0x00AFDCE8,
        0x00AFDD00, 0x00AFDD08, 0x00AFDD14, 0x00AFDD20, 0x00AFDD38,
        0x00AFDD40, 0x00AFDD4C, 0x00AFDD58, 0x00AFDD64, 0x00AFDD68,
        0x00AFDD88, 0x00AFDD90, 0x00AFDD98, 0x00AFDDB0, 0x00AFDDBC,
        0x00AFDDCC, 0x00AFDDE0, 0x00AFDDE4, 0x00AFDDE8, 0x00AFDDEC,
        0x00AFDE00, 0x00AFDE08, 0x00AFDE10, 0x00AFDE1C, 0x00AFDE20,
        0x00AFDE34, 0x00AFDE3C, 0x00AFDE48, 0x00AFDE54, 0x00AFDE58,
    )
    event125_segment_assembly = {
        "event_id": 125,
        "personal_input_shape": ["root.ints['year']", 125, "relation-code", "source-person-id"],
        "relation_resource_prefix_token": event125_dynamic_token_bindings["relation"],
        "name_token": {
            **event125_dynamic_token_bindings["person_name"],
            "token_format": name_token,
            "resolution_basis": str(HISTORY_TOKEN_ANALYSIS.relative_to(PROJECT)),
        },
        "verified_relation_texts": relation_texts,
        "verified_fixed_resource_texts": {
            "event0": personal_history_texts["event0"],
            "event1": personal_history_texts["event1"],
            "eventt1250": personal_history_texts["eventt1250"],
            "eventt1251": personal_history_texts["eventt1251"],
        },
        "intermediate_array": {
            "allocation_length": 5,
            "ordered_components": [
                "event0",
                "Int32.ToString(list[0])",
                "event1",
                "eventt1250",
                "helps.re['relation' + list[2].ToString()]",
            ],
            "composition": "System.String.Concat(System.String[]) at 0xE00EB4; no separator is inserted",
        },
        "returned_array": {
            "allocation_length": 3,
            "ordered_components": [
                "String.Concat(intermediate_array[0..4])",
                "'name' + list[3].ToString()",
                "eventt1251",
            ],
            "name_and_tail_condition": "input Int32[] length >= 4; the ARM64 (length & ~3) gate skips both output components for lengths 0–3",
            "renderer": "root.gethistoty1 forwards the original String[] to root.showtextwithbt without reordering segments; name{ID} resolves through the native person table",
        },
        "raw_arm64_instruction_words": {
            hex(address): hex(read_word(binary, segments, address))
            for address in event125_instruction_sites
        },
        "basis": "hash-pinned event-125 dispatch body, StringLiteral handles, relation TextAsset entries, String.Concat(String[]) body, output array store indices, and independent name-token renderer analysis",
        "limitations": [
            "The original root.ints['year'] cache value and refresh order at event time are unknown; the prototype displays its captured local date separately.",
            "The analyzed template confirms ordered text segments, not original screen wrapping, typography, or a controlled original-app comparison.",
        ],
    }

    relationship_event_assemblies = {}
    relationship_assembly_instruction_words = {}
    for event_id, sites in RELATIONSHIP_EVENT_ASSEMBLY_SITES.items():
        token_details = {}
        for token_kind in ("relation_token", "name_token"):
            adrp_pc, add_pc, load_pc, concat_pc = sites[token_kind]
            slot_address = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
            expected_slot = event125_dynamic_token_bindings[
                "relation" if token_kind == "relation_token" else "person_name"
            ]["global_string_literal_slot_va"]
            if slot_address != int(expected_slot, 16):
                raise ValueError(
                    f"event {event_id} {token_kind} global StringLiteral slot changed: {slot_address:#x}"
                )
            if ldr_base(binary, segments, load_pc, 0) != 8:
                raise ValueError(f"event {event_id} {token_kind} no longer loads its X8 StringLiteral")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot_address, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            expected_literal = "relation" if token_kind == "relation_token" else "name"
            if literal != expected_literal:
                raise ValueError(f"event {event_id} {token_kind} literal changed to {literal!r}")
            if branch_target(binary, segments, concat_pc) != 0x00DF466C:
                raise ValueError(f"event {event_id} {token_kind} numeric concat target changed")
            for address, expected_fragment in (
                (adrp_pc, f"0x{adrp_pc:08X} ADRP X8,"),
                (add_pc, f"0x{add_pc:08X} ADD X8, X8,"),
                (load_pc, f"0x{load_pc:08X} LDR X0, [X8]"),
                (concat_pc, f"0x{concat_pc:08X} BL 0xDF466C"),
            ):
                if expected_fragment not in infohistory_isil:
                    raise ValueError(f"event {event_id} {token_kind} Cpp2IL anchor changed: {expected_fragment}")
            token_details[token_kind] = {
                "token_format": "relation{relationCode}" if token_kind == "relation_token" else name_token,
                "literal": literal,
                "global_string_literal_slot_va": hex(slot_address),
                "string_literal_handle": hex(handle),
                "metadata_string_literal_index": literal_index,
                "numeric_concat_call_site_va": hex(concat_pc),
            }

        required_targets = {
            sites["relation_value_to_string"]: 0x00F5955C,
            sites["name_value_to_string"]: 0x00F5955C,
            sites["relation_token"][3]: 0x00DF466C,
            sites["name_token"][3]: 0x00DF466C,
            sites["relation_lookup"]: 0x00CC027C,
            sites["first_concat"]: 0x00E00EB4,
        }
        if sites["tail_concat"] is not None:
            required_targets[sites["tail_concat"]] = 0x00DF466C
        for _index_pc, store_pc, _index in sites["output_stores"]:
            required_targets[store_pc] = 0x009465BC
        for call_pc, expected_target in required_targets.items():
            actual_target = branch_target(binary, segments, call_pc)
            if actual_target != expected_target:
                raise ValueError(
                    f"event {event_id} output assembly target changed at {call_pc:#x}: "
                    f"expected {expected_target:#x}, got {actual_target:#x}"
                )

        store_indexes = []
        for index_pc, store_pc, expected_index in sites["output_stores"]:
            actual_index = decode_movz_w(binary, segments, index_pc, 1)
            if actual_index != expected_index:
                raise ValueError(
                    f"event {event_id} String[] output index changed at {index_pc:#x}: "
                    f"expected {expected_index}, got {actual_index}"
                )
            store_indexes.append({"index": actual_index, "call_site_va": hex(store_pc)})

        gate_load_pc, gate_cmp_pc, gate_branch_pc, expected_target = sites["length_gate"]
        if conditional_branch_target(binary, segments, gate_branch_pc) != expected_target:
            raise ValueError(f"event {event_id} optional-segment length gate target changed")
        if f"0x{gate_load_pc:08X} LDR W8, [X25]" not in infohistory_isil:
            raise ValueError(f"event {event_id} optional-segment array length load changed")
        if sites.get("length_gate_kind") == "masked-min-four":
            if f"0x{gate_cmp_pc:08X} ANDS W31, W8, 0xFFFFFFFC" not in infohistory_isil:
                raise ValueError(f"event {event_id} optional-segment length mask changed")
            if f"0x{gate_branch_pc:08X} B.EQ 0x{expected_target:X}" not in infohistory_isil:
                raise ValueError(f"event {event_id} optional-segment branch is absent from the Cpp2IL listing")
        else:
            if f"0x{gate_cmp_pc:08X} CMP W8, 0x2" not in infohistory_isil:
                raise ValueError(f"event {event_id} optional-segment length comparison changed")
            if f"0x{gate_branch_pc:08X} B.LS 0x{expected_target:X}" not in infohistory_isil:
                raise ValueError(f"event {event_id} optional-segment branch is absent from the Cpp2IL listing")

        instruction_pcs = {
            *[pc for pair in (sites["relation_token"], sites["name_token"]) for pc in pair],
            sites["relation_value_to_string"], sites["name_value_to_string"], sites["relation_lookup"],
            sites["first_concat"], gate_load_pc, gate_cmp_pc, gate_branch_pc,
            *[pc for index_pc, store_pc, _index in sites["output_stores"] for pc in (index_pc, store_pc)],
        }
        if sites["tail_concat"] is not None:
            instruction_pcs.add(sites["tail_concat"])
        raw_words_for_event = {hex(pc): hex(read_word(binary, segments, pc)) for pc in sorted(instruction_pcs)}
        relationship_assembly_instruction_words[str(event_id)] = raw_words_for_event
        resource_texts = {
            binding["resource_key"]: binding["resource_text"]
            for binding in verified_resource_bindings[str(event_id)]
        }
        relation_prefix_key = sites["prefix_key"]
        tail_keys = sites["tail_keys"]
        if relation_prefix_key not in resource_texts or any(key not in resource_texts for key in tail_keys):
            raise ValueError(f"event {event_id} segment resource assignment changed")
        output_components = [
            f"event0 + year + event1 + {relation_prefix_key} + relation{{code}}",
            "name{source-person-id}",
        ]
        output_components.append(" + ".join(tail_keys))
        relationship_event_assemblies[str(event_id)] = {
            "event_id": event_id,
            "personal_input_shape": ["root.ints['year']", event_id, "relation-code", "source-person-id"],
            "input_shape_evidence": (
                "hash-pinned person.reladead writes event IDs 47/48/49 at payload[1], relation code at payload[2], "
                "and deceased source ID at payload[3]"
                if event_id in (47, 48, 49)
                else "hash-pinned relaleave0 evidence gives [year, 68, relation-code, source-person-id]"
            ),
            "verified_resource_texts": resource_texts,
            "relation_labels": relation_texts,
            "dynamic_tokens": token_details,
            "returned_array": {
                "allocation_length": 3,
                "ordered_components": output_components,
                "output_store_indexes": store_indexes,
                "optional_components_gate": (
                    "(list.Length & ~3) != 0" if sites.get("length_gate_kind") == "masked-min-four"
                    else "list.Length > 2"
                ) + "; the verified callers supply a four-element personal-history payload",
                "renderer": "root.gethistoty1 forwards String[] order; name{ID} resolves through the native person table",
            },
            "raw_event_parts": sites["raw_event_parts"],
            "raw_arm64_instruction_words": raw_words_for_event,
            "basis": "hash-pinned dispatch entry, StringLiteral handles, TextAsset, token resolvers, Int32/string helper calls, array stores, and optional-length branch",
        }

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_PERSONAL_HISTORY_FORMATTER_AND_EVENT_TEXT_KEYS",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": hashes["unity_framework"],
            "global_metadata_sha256": hashes["global_metadata"],
        },
        "formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "return_type": "System.String[]",
            "entry_va": hex(INFOHISTORY_ENTRY),
            "dispatch_value_source": "list[1] (ARM64 data offset +0x24 from the Il2CppArray object)",
            "consumer": "root.addinfohistory(System.Int32[] list, System.Int32 type)",
            "consumer_entry_va": hex(ROOT_ADDINFOHISTORY_ENTRY),
            "direct_call_site_va": hex(INFOHISTORY_CALL_PC),
            "direct_call_target_va": hex(INFOHISTORY_CALL_TARGET),
            "consumer_flow": "infohistory.re(list) -> root.gethistoty1(String[] text, type=1)",
            "ui_callers": ui_callers,
            "evidence": [
                str(INFOHISTORY_ISIL.relative_to(PROJECT)),
                str(ROOT_ISIL.relative_to(PROJECT)),
                str(INFOHISTORY_CS.relative_to(PROJECT)),
                str(ROOT_CS.relative_to(PROJECT)),
                str(PERSON_CS.relative_to(PROJECT)),
                str(PERSON_ISIL.relative_to(PROJECT)),
            ],
        },
        "showinfohis_person_history_input": {
            "method": "root.showinfohis()",
            "field": "person.history",
            "field_type": "System.Collections.Generic.List<System.Int32[]>",
            "field_offset": "0x50",
            "field_load_instruction_va": hex(0x00B9116C),
            "list_item_access_call_site_va": hex(0x00B911A0),
            "addinfohistory_call_site_va": hex(0x00B911AC),
            "data_flow": "person.history[index] Int32[] -> root.addinfohistory(list) -> infohistory.re(list)",
            "basis": "hash-pinned person.cs field declaration + showinfohis Cpp2IL call order + matching raw ARM64 instruction words and branch targets",
            "scope_note": "The selected-person history UI formats person.history entries. person.addhistory appends that same year-prefixed event payload to person.history and serializes an ID-prefixed copy into persons_log.sa; removing person.id recovers the formatter input shape.",
        },
        "native_book_writing_event12": book_written_event,
        "native_event_2_segment_assembly": event2_segment_assembly,
        "native_combat_tag12_survival_event_102": combat_event_segment,
        "native_sect_master_change_event_139": event139_segment_assembly,
        "native_legacy_history_events_7_17_18": legacy_history_event_assemblies,
        "native_legacy_history_events_17_18": {
            event_id: legacy_history_event_assemblies[event_id] for event_id in ("17", "18")
        },
        "native_relationship_event_segment_assemblies": relationship_event_assemblies,
        "native_event125_segment_assembly": event125_segment_assembly,
        "relationship_event_input_evidence": {
            "death_events_47_48_49": {
                "evidence": str(PERSON_DEATH_ANALYSIS.relative_to(PROJECT)),
                "analysis_sha256": hashes["native_person_death_analysis"],
                "personal_payload_shape": ["root.ints['year']", "event-id-47-or-48-or-49", "relation-code", "deceased-source-person-id"],
                "instruction_method": "person.reladead(person p9, int rela)",
                "verified_input_stores": [
                    "event ID to payload[1] at 0xB4BC70/0xB4BD48/0xB4BDF8",
                    "relation code to payload[2] at 0xB4BC7C/0xB4BD54/0xB4BE04",
                    "deceased source ID to payload[3] at 0xB4BC8C/0xB4BD64/0xB4BE14",
                    "person.addhistory called on the related living person's object",
                ],
            },
            "departure_event_68": {
                "evidence": str(GUEST_DEPARTURE_ANALYSIS.relative_to(PROJECT)),
                "analysis_sha256": hashes["native_guest_departure_analysis"],
                "personal_payload_shape": ["root.ints['year']", 68, "relation-code", "source-person-id"],
                "independent_report_shape": guest_departure["relaleave_effects"]["personal_record"],
            },
        },
        "dispatch_ranges": [
            {
                "event_ids_inclusive": [2, 77],
                "arm64": ["SUB event_id, 2", "CMP 0x4B", "B.HI second_range"],
                "jump_table_va": hex(first_table),
            },
            {
                "event_ids_inclusive": [78, 142],
                "arm64": ["SUB event_id, 78", "CMP 0x40", "B.HI fallback"],
                "jump_table_va": hex(second_table),
                "known_resource_candidate_event_ids_covered": [event_id for event_id in KNOWN_EVENT_IDS if event_id >= 78],
            },
        ],
        "known_event_branch_shapes": {
            "events": event_branch_shapes,
            "interpretation": "The raw dispatch table selects these exact branch bodies. Relationship branches share a global source-array pointer slot; each branch's listed 0xA549C4 call arguments are checked against ARM64 instructions.",
            "resource_key_binding": "Exact eventt StringLiteral keys are decoded separately below from the branch-specific ARM64 global slots and metadata.",
        },
        "verified_personal_formatter_resource_bindings": {
            "resource_text_asset": str(PERSONAL_HISTORY_TEXT_ASSET.relative_to(PROJECT)),
            "resource_text_asset_sha256": hashes["personal_history_text_resource_asset"],
            "events": verified_resource_bindings,
            "event_125_length_gate": {
                "array_length_field_base_register": "X25, set to list + 0x18 by LDR W8, [X25 + 0x18]!",
                "gate_instruction_vas": ["0xafdde4", "0xafdde8", "0xafddec"],
                "gate_words": ["0xb9400328", "0x721e751f", "0x54056da0"],
                "condition": "(list.Length & ~3) != 0, equivalent to list.Length >= 4 for a valid nonnegative Int32[] length",
                "effect": "The eventt1251 key retrieval is skipped when list.Length is 0–3; eventt1250 is fetched earlier in the event-125 branch.",
            },
            "scope_note": "These keys are passed by infohistory.re to the shared helper. person.addhistory passes the same year-prefixed payload to person.history and serializes an ID-prefixed copy into persons_log.sa; removing person.id recovers the formatter input shape. Exact visual wrapping and unsupported event prose remain separate limits.",
        },
        "array_length_helper": {
            "thunk_va": hex(ARRAY_LENGTH_THUNK),
            "body_va": hex(ARRAY_LENGTH_BODY),
            "thunk_direct_branch_target_va": hex(ARRAY_LENGTH_BODY),
            "helper_inputs": {"X0": "source array (copied to X19)", "X1": "requested array length (copied to X20)"},
            "observed_length_flow": [
                "the second argument is checked for a negative value",
                "the source array element size is queried",
                "element_size * length is added to the 0x20 Il2CppArray header size",
                "the requested length is stored in the returned array header at +0x18",
            ],
            "instruction_words": {hex(address): hex(word) for address, word in ARRAY_LENGTH_HELPER_WORDS.items()},
            "limitations": ["The helper body establishes array-length use, but not the higher-level source-array purpose; branch-to-key mappings are verified separately."],
        },
        "year_field_relation": {
            "observation": "The hash-pinned person.addhistory analysis confirms root.ints['year'] is written to the caller payload element 0 and separately constructs [person.id, year, event-code, tail...], passes it through helper 0xA54A68 and JsonUtility.ToJson for JSON serialization.",
            "interpretation": "infohistory.re dispatches person.history payload element 1 as the event code. person.addhistory also serializes [person.id, year, event-code, tail...] to dns.saveinfolog, and root.qsavegame writes it to persons_log.sa; removing person.id recovers the formatter payload.",
            "confidence": "payload element read, append to person.history, ID-prefixed JSON row construction, dns.saveinfolog append, persons_log.sa write, and formatter call path are statically confirmed",
            "evidence": str(HISTORY_YEAR_ANALYSIS.relative_to(PROJECT)),
        },
        "raw_arm64_instruction_words": raw_words,
        "source_hashes": hashes,
        "limitations": [
            "The showinfohis path reads person.history as List<Int32[]> and passes each indexed array to root.addinfohistory; the parallel show10history input source and other event branches remain unresolved.",
            "The direct persons_log serialization binding is confirmed; the parallel show10history input and exact native UI layout remain unresolved.",
            "Other event prose semantics, unknown history tails, dead-person gameplay conversion, native root.ints['year'] refresh timing, exact root.gethistoty1 visual rendering, and controlled original-app parity remain unresolved.",
            "Event 139's writer and formatter segment order are confirmed, but the prototype uses its captured local event year because the exact root.ints['year'] refresh point for a handover remains unresolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    event_branch_excerpt_rows = []
    for event_id, branch in event_branch_shapes.items():
        array_lengths = ", ".join(
            f"length {call['length']} at {call['call_site_va']} -> {call['call_target_va']}"
            for call in branch["array_length_helper_calls"]
        )
        event_branch_excerpt_rows.append(
            f"  event {event_id}: entry {branch['dispatch_halfword']} -> {branch['branch_target_va']}; "
            f"source-array pointer slot {branch.get('shared_array_source_pointer_slot_va', 'unknown')}; {array_lengths}"
        )
    event_branch_excerpt = "\n".join(event_branch_excerpt_rows)
    event_resource_excerpt_rows = []
    for event_id, bindings in verified_resource_bindings.items():
        rendered = ", ".join(
            f"{binding['resource_key']} ({binding['selection_condition']})"
            for binding in bindings
        )
        event_resource_excerpt_rows.append(f"  event {event_id}: {rendered}")
    event_resource_excerpt = "\n".join(event_resource_excerpt_rows)
    event139_resource_excerpt = ", ".join(
        f"{binding['resource_key']}={binding['resource_text']}"
        for binding in event139_resource_bindings
    )
    event125_relation_excerpt = ", ".join(
        f"{code}={text}" for code, text in event125_segment_assembly["verified_relation_texts"].items()
    )
    combat_event102_excerpt = " + ".join(
        combat_event_segment["returned_array"]["ordered_components"]
    )

    excerpt = f"""Native personal-history formatter call path
=============================================

Target
------
  /Applications/建立门派.app, version 1.368, build 4, ARM64
  UnityFramework SHA-256: {hashes['unity_framework']}
  global-metadata.dat SHA-256: {hashes['global_metadata']}

Formatter path
--------------
  root.show10history / root.showinfohis
    -> root.addinfohistory(Int32[] list, Int32 type)
    -> infohistory.re(Int32[]) at {INFOHISTORY_ENTRY:#x}
    -> root.gethistoty1(String[], type=1)

In the showinfohis path, person.history is declared as List<Int32[]> at field
offset +0x50. The method retrieves a list element and passes that Int32[] to
root.addinfohistory before infohistory.re formats it. person.addhistory adds
that same year-prefixed payload to person.history, then serializes an
ID-prefixed copy through dns.saveinfolog; root.qsavegame writes the collection
as persons_log.sa. Removing person.id from a saved row recovers the formatter
input shape, so the serialization binding is statically confirmed.

The formatter reads the array element at data offset +0x24 (list[1]). Its first
dispatch table is at {first_table:#x} and covers event IDs 2–77; the second
table is at {second_table:#x} and covers 78–142. The verified candidate branches
include 2, 7, 17, 18, 47, 48, 49, 68, 93, 97, 105, 106, 125 and 139. Raw instruction words at the
array read, both range checks and both direct calls are verified against the
target UnityFramework hash.

The hash-pinned person.addhistory analysis confirms that root.ints["year"] is
written to caller-payload element 0. That payload is passed with person.history
as the receiver, matching this formatter's element-1 event dispatch. The method
also builds a separate [person.id, year, event-code, tail...] array, passes it
through helper 0xA54A68 and JsonUtility.ToJson, then appends the JSON string to
dns.saveinfolog.re. root.qsavegame strips the list envelope and writes the
comma-separated records to persons_log.sa.

Selected candidate event branches
---------------------------------
{event_branch_excerpt}

Verified personal sect-master handover event 139
------------------------------------------------
  dispatch entry {event139_entry_va:#x} ({event139_dispatch_halfword:#x}) -> {event139_branch_target:#x}
  writer input before year mutation: [0, 139]; person.addhistory writes root.ints['year'] to payload[0]
  return: String[1] = event0 + Int32.ToString(list[0]) + event1 + eventt1390
  resource text: {event139_resource_excerpt}

The 0xA549C4 thunk branches to 0xA87D4C. In that helper, the second argument
drives element_size * length, the 0x20-byte Il2CppArray allocation header, and
the returned array's +0x18 length field. Thus these integers are array lengths,
not eventt-key indexes.

Verified personal-formatter resource keys
-----------------------------------------
{event_resource_excerpt}

The keys above are read from branch-specific global StringLiteral handles,
decoded through the hash-pinned IL2CPP metadata, and found in the pinned
resources.assets TextAsset. In event 125, eventt1251 is retrieved only when
the input Int32[] has length at least 4; eventt1250 is retrieved earlier.
Event 97 unconditionally retrieves eventt970, whose pinned TextAsset phrase is
"渡劫失敗，險些身死，幸好提前做足了準備，重傷保命". This proves that the
selected-person formatter can render the phrase. The persons_log serialization
link is confirmed; other event assemblies remain unresolved.

Relationship event segments
----------------------------
  events 47/48/49/68 use a three-element String[] when the input payload has
  at least four fields: (1) event0 + year + event1 + eventt47x/eventt68x +
  relation{{code}}, (2) name{{source-person-id}}, and (3) event-specific tail.
  Events 47/48/49 append eventt471 to eventt472/eventt480/eventt490; event 68
  emits eventt681. The relation and name tokens use independently verified
  shared StringLiteral handles and root.showtextwithbt resolvers. For 47/48/49,
  person.reladead writes event ID, relation code and deceased source ID into
  the personal payload; event 68's payload shape is independently pinned by
  the guest-departure analysis. Native year-cache values and visual wrapping
  remain unobserved.

Event 125 segment assembly
--------------------------
  input: [root.ints['year'], 125, relation-code, source-person-id]
  first output: event0 + year + event1 + eventt1250 + relation{{code}}
  second output: name{{source-person-id}}
  third output: eventt1251
  relation labels: {event125_relation_excerpt}
  The name token and eventt1251 are emitted when input Int32[] Length >= 4.
  The five-piece first segment uses System.String.Concat(String[]) at 0xE00EB4.
  gethistoty1 forwards the three-element array in order to showtextwithbt;
  the name token is resolved using the independently pinned native name table.
  The native root.ints['year'] refresh value/timing at expulsion remains unknown.

Native legacy-inheritance personal-history events 7, 17 and 18
--------------------------------------------------------------
  event 7 input: [root.ints['year'], 7, sourcePersonId, legacyId]
  event 7 ordered outputs: event0 + year + event1 + ieventt70; name{{sourcePersonId}};
    ieventt71; legacy{{legacyId}}
  event 17 input: [root.ints['year'], 17, heirPersonId, legacyId]
  event 17 ordered outputs: event0 + year + event1 + eventt170; legacy{{ID}};
    eventt171; name{{heirPersonId}}
  event 18 input: [root.ints['year'], 18, legacyId]
  event 18 ordered outputs: event0 + year + event1 + ieventt180;
    legacy{{ID}}; ieventt181
  All three branches allocate the native String[] size and store each component at
  its verified index. The legacy marker resolves through the native legacy
  table and legacy.get_name(); an absent ID follows the native pblank0 fallback
  to 不詳. Event 17's heir name uses the separately pinned name{{ID}} resolver.
  Event 7 is the inherited heir's record; its event code, source-person ID,
  legacy ID and person.addhistory call are tied to the hash-pinned person.deadfly
  writer. The prototype year is captured from the local calendar; native year-cache
  refresh timing and exact prefab rendering remain unknown.

Native death event 2 assembly
-----------------------------
  input: [root.ints['year'], 2]
  output array: one element, event0 + list[0].ToString() + event1 + eventt20
  fixed event text: {event2_segment_assembly['fixed_event_text']!r}
  the prototype displays its captured calendar year and labels that date as
  local provenance; the native root.ints['year'] cache value remains unknown.

Native combat tag-12 survival personal event 102
-------------------------------------------------
  root.ccrect0 supplies [0, 102] to person.addhistory; person.addhistory
  prefixes root.ints['year'], producing [year, 102] for infohistory.re.
  dispatch target: {combat_event_segment['branch_target_va']}
  output array: one segment assembled as {combat_event102_excerpt}
  localized text: {combat_event_segment['fixed_event_text']!r}
  the local prototype captures its calendar year; exact native cache timing
  and controlled original-app display remain unverified.

Native book-writing event 12
----------------------------
  dispatch entry {book_written_event_entry_va:#x} -> {book_written_event_branch:#x}
  first segment: event0 + list[0].ToString() + event1 + w1re
  localized values: {personal_history_texts['event0']!r}, {personal_history_texts['event1']!r}, {personal_history_texts['w1re']!r}
  optional second segment for Length >= 3: "book" + list[2].ToString(), resolved downstream by root.showtextwithbt (see native-history-token-resolution-analysis.json)
  source wording: "第{{year}}年 撰寫了"; the root.ints["year"] refresh point is still unknown.

Reproduce with: npm run analyze:native-person-history-formatter
"""
    DISASSEMBLY_OUTPUT.write_text(excerpt, encoding="utf-8")
    print("PASS: showinfohis passes person.history entries to infohistory.re; list[1] dispatches events 2–142")
    print("PASS: event 2 dispatch, one-element output and four-string death phrase assembly match ARM64 bytes and pinned Cpp2IL")
    print("PASS: candidate branch targets and array-length arguments match ARM64 bytes for events 2, 7, 17, 18, 47, 48, 49, 68, 93, 97, 105, 106, 125 and 139")
    print("PASS: exact event text keys match metadata handles and the pinned TextAsset for events 2, 7, 17, 18, 47, 48, 49, 68, 93, 97, 105, 106, 125 and 139")
    print("PASS: relationship events 47/48/49/68 assemble native relation/name/tail segments with pinned array stores and length gates")
    print("PASS: heir event 7 and deceased events 17/18 assemble native legacy-inheritance segments with verified name/legacy token resolvers")
    print("PASS: event-125 relation/name tokens and three ordered output segments match hash-pinned ARM64 and resolver evidence")
    print("PASS: event 12 native personal formatter resolves event0/event1/w1re and emits the optional book{ID} token")
    print("PASS: combat event 102 binds ccrect0 tag-12 survival to [year, 102] and the one-segment ieventt1020 formatter")
    print("PASS: event 139 writer payload, dispatch target, one-segment output and eventt1390 text match hash-pinned ARM64 and metadata")
    print("PASS: showtextwithbt resolves name{ID}, book{ID}, and legacy{ID}; events 7, 17, 18 and 125 ordered segments are recovered; persons_log serialization is confirmed; other event assemblies remain unresolved")


if __name__ == "__main__":
    main()
