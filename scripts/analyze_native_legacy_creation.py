#!/usr/bin/env python3
"""Verify legacy construction and person-ID creation paths for the pinned build."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    METADATA,
    METADATA_REGISTRATION_VA,
    EXPECTED_UNITY_SHA256,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_field_rva,
    file_offset_for_va,
    macho_segments,
    metadata_tables,
    sign_extend,
    u64,
)
from decode_native_calendar import metadata_literal


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-legacy-creation-analysis.json"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_DUMP_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
DNS_DUMP_SHA256 = "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28"
PERSON_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
PERSON_LAYOUT_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
DNS_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
DNS_LAYOUT_SHA256 = "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701"
DICTIONARY_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
DICTIONARY_DUMP_SHA256 = "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb"
LIST_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
LIST_DUMP_SHA256 = "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d"
LOADGAME_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt"
LOADGAME_DUMP_SHA256 = "be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292"
COND_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/cond.txt"
COND_DUMP_SHA256 = "94d58250adf1510dbf28ee381f44bdd6323d6060e6348cba9f8606849fa6e260"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
STATIC_DATA_SHA256 = "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246"
STATIC_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
STATIC_CANDIDATES_CONTENT_SHA256 = "9edba2765cfd6aaba4a2ec621cdd9db14ca195ff2bfb2098d8d1ea3b7cb84f98"
LEGACY_EFFECT_BASE = [100.0, 0.0, 100.0, 0.0, 100.0, 100.0, 100.0, 100.0, 30.0, -10.0, 100.0]
TARGET = {
    "app": "/Applications/建立门派.app",
    "bundle_id": "com.hydrozoa.bac",
    "version": "1.368 build 4",
    "architecture": "arm64",
    "unityframework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
}
EVENT34_TEXT_RESOURCE = PROJECT / "research/private/samples/resources.assets-40-af.json"
EVENT34_TEXT_RESOURCE_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
EVENT34_HISTORY_KEY = {
    "adrp_pc": 0x00B1B338,
    "add_pc": 0x00B1B33C,
    "load_pc": 0x00B1B340,
    "expected_slot_va": 0x001E6AF60,
    "expected_handle": 0xA0004B35,
    "expected_literal_index": 9626,
    "expected_key": "event34",
}
EVENT34_HISTORY_KEY_INSTRUCTIONS = {
    0x00B1B338: 0xF0009A68,
    0x00B1B33C: 0x913D8108,
    0x00B1B340: 0xF9400102,
}
EVENT34_LOCALIZATION_KEYS = (
    "de", "eventt340", "eventt342", "eventt350", "ieventt350", "eventt360",
    "fami0", "fami1", "fami2", "fami3", "fami4", "fami5", "fami6", "fami7",
    "fami10", "fami12", "fami16", "fami17",
)
EVENT34_DAYEVENT_LITERAL_SITES = {
    "event34": {
        "adrp_pc": 0x00B9362C, "add_pc": 0x00B93630, "load_pc": 0x00B93634,
        "expected_slot_va": 0x001E6AF60, "expected_handle": 0xA0004B35,
        "expected_literal_index": 9626, "expected_key": "event34",
    },
    "eventt340": {
        "adrp_pc": 0x00B94254, "add_pc": 0x00B94258, "load_pc": 0x00B9425C,
        "expected_slot_va": 0x001E6B5A8, "expected_handle": 0xA0004CC7,
        "expected_literal_index": 9827, "expected_key": "eventt340",
    },
    "eventt342": {
        "adrp_pc": 0x00B94380, "add_pc": 0x00B94384, "load_pc": 0x00B94388,
        "expected_slot_va": 0x001E6B5B0, "expected_handle": 0xA0004CC9,
        "expected_literal_index": 9828, "expected_key": "eventt342",
    },
    "name": {
        "adrp_pc": 0x00B9420C, "add_pc": 0x00B94210, "load_pc": 0x00B94214,
        "expected_slot_va": 0x001E6E478, "expected_handle": 0xA000587B,
        "expected_literal_index": 11325, "expected_key": "name",
    },
    "fami": {
        "adrp_pc": 0x00B942C0, "add_pc": 0x00B942C4, "load_pc": 0x00B942C8,
        "expected_slot_va": 0x001E6BD40, "expected_handle": 0xA0004EAD,
        "expected_literal_index": 10070, "expected_key": "fami",
    },
    "de": {
        "adrp_pc": 0x00B94300, "add_pc": 0x00B94304, "load_pc": 0x00B94308,
        "expected_slot_va": 0x001E6A4F0, "expected_handle": 0xA0004899,
        "expected_literal_index": 9292, "expected_key": "de",
    },
    "info": {
        "adrp_pc": 0x00B9434C, "add_pc": 0x00B94350, "load_pc": 0x00B94354,
        "expected_slot_va": 0x001E6CF80, "expected_handle": 0xA000533D,
        "expected_literal_index": 10654, "expected_key": "info",
    },
    "doevent": {
        "adrp_pc": 0x00B93D30, "add_pc": 0x00B93D34, "load_pc": 0x00B93D38,
        "expected_slot_va": 0x001E6A7E0, "expected_handle": 0xA0004955,
        "expected_literal_index": 9386, "expected_key": "doevent",
    },
}
EVENT34_DAYEVENT_ANCHORS = {
    "event_key_compare_call": (0x00B9363C, "BL 0xE004E4"),
    "candidate_id_parse": (0x00B9367C, "BL 0xF59908"),
    "source_id_parse": (0x00B936B8, "BL 0xF59908"),
    "prompt_text_array_length": (0x00B941F0, "MOVZ W1, 0x4"),
    "prompt_text_array_allocate": (0x00B941F4, "BL 0xA549C4"),
    "eventt340_lookup": (0x00B94270, "BL 0xCC027C"),
    "eventt342_lookup": (0x00B94394, "BL 0xCC027C"),
    "candidate_name_token_concat": (0x00B9421C, "BL 0xDF466C"),
    "candidate_name_token_array_index": (0x00B9422C, "MOVZ X1, 0x0"),
    "candidate_name_token_array_store": (0x00B94230, "BL 0x9465BC"),
    "source_id_person_lookup": (0x00B9429C, "BL 0xCC027C"),
    "source_family_field_load": (0x00B942A8, "LDR W8, [X8 + 0x94]"),
    "source_fami_key_concat": (0x00B942D0, "BL 0xDF466C"),
    "source_fami_lookup": (0x00B942E8, "BL 0xCC027C"),
    "family_de_lookup": (0x00B94314, "BL 0xCC027C"),
    "eventt340_family_de_concat": (0x00B94328, "BL 0xE00B40"),
    "eventt340_family_de_array_index": (0x00B94334, "MOVZ W1, 0x1"),
    "eventt340_family_de_array_store": (0x00B94338, "BL 0x9465BC"),
    "source_info_token_concat": (0x00B9435C, "BL 0xDF466C"),
    "source_info_token_array_index": (0x00B94368, "MOVZ W1, 0x2"),
    "source_info_token_array_store": (0x00B9436C, "BL 0x9465BC"),
    "eventt342_array_index": (0x00B943A0, "MOVZ W1, 0x3"),
    "eventt342_array_store": (0x00B943A4, "BL 0x9465BC"),
    "accept_array_length": (0x00B943B4, "MOVZ W1, 0x3"),
    "accept_array_allocate": (0x00B943B8, "BL 0xA549C4"),
    "accept_event35": (0x00B943CC, "MOVZ W9, 0x23"),
    "accept_candidate_id": (0x00B943DC, "LDR W9, [X31 + 0x50]"),
    "accept_source_id": (0x00B943EC, "LDR W8, [X31 + 0x4C]"),
    "decline_array_length": (0x00B943F8, "MOVZ W1, 0x3"),
    "decline_array_allocate": (0x00B943FC, "BL 0xA549C4"),
    "decline_event36": (0x00B94410, "MOVZ W9, 0x24"),
    "decline_candidate_id": (0x00B94420, "LDR W9, [X31 + 0x50]"),
    "decline_source_id": (0x00B94430, "LDR W8, [X31 + 0x4C]"),
    "showaskwhitname_call": (0x00B93D4C, "BL 0xBD5DDC"),
    "remove_event_zero_index": (0x00B93D5C, "MOVZ W1, 0x0"),
    "remove_event_from_queue": (0x00B93D60, "BL 0xD04938"),
}
EVENT34_DAYEVENT_INSTRUCTIONS = {
    0x00B9362C: 0xF00096A8, 0x00B93630: 0x913D8108, 0x00B93634: 0xF9400101,
    0x00B9363C: 0x9409B3AA, 0x00B93674: 0xF9401500, 0x00B9367C: 0x940F18A3,
    0x00B936B0: 0xF9401900, 0x00B936B8: 0x940F1894,
    0x00B941F0: 0x52800081, 0x00B941F4: 0x97FB01F4,
    0x00B94254: 0xF00096A8, 0x00B94258: 0x9116A108, 0x00B9425C: 0xF9400101,
    0x00B94270: 0x9404B003, 0x00B94380: 0xF00096A8, 0x00B94384: 0x9116C108,
    0x00B94388: 0xF9400101, 0x00B94394: 0x9404AFBA,
    0x00B943B4: 0x52800061, 0x00B943B8: 0x97FB0183, 0x00B943CC: 0x52800469,
    0x00B943DC: 0xB94053E9, 0x00B943E0: 0xB90026A9, 0x00B943EC: 0xB9404FE8,
    0x00B943F0: 0xB9002AA8, 0x00B943F8: 0x52800061, 0x00B943FC: 0x97FB0172,
    0x00B94410: 0x52800489, 0x00B94420: 0xB94053E9, 0x00B94424: 0xB90024A9,
    0x00B94430: 0xB9404FE8, 0x00B94434: 0x17FFFE3E,
    0x00B93D30: 0xF00096A8, 0x00B93D34: 0x911F8108, 0x00B93D38: 0xF9400102,
    0x00B93D3C: 0xAA1303E0, 0x00B93D40: 0xAA1403E1, 0x00B93D44: 0xAA1503E3,
    0x00B93D48: 0xAA0203E4, 0x00B93D4C: 0x94010824, 0x00B93D5C: 0x52800001,
    0x00B93D60: 0x9405C2F6,
    0x00B9420C: 0xD00096C8, 0x00B94210: 0x9111E108, 0x00B94214: 0xF9400100,
    0x00B9421C: 0x94098114, 0x00B94224: 0xAA0003E2, 0x00B94228: 0xAA1403E0,
    0x00B9422C: 0xD2800001, 0x00B94230: 0x97F6C8E3,
    0x00B942C0: 0xF00096A8, 0x00B942C4: 0x91350108, 0x00B942C8: 0xF9400100,
    0x00B942CC: 0xD2800002, 0x00B942D0: 0x940980E7,
    0x00B9429C: 0x9404AFF8, 0x00B942A8: 0xB9409508,
    0x00B942E4: 0xAA1703E0, 0x00B942E8: 0x9404AFE5,
    0x00B94300: 0xD00096A8, 0x00B94304: 0x9113C108, 0x00B94308: 0xF9400101,
    0x00B94314: 0x9404AFDA, 0x00B94318: 0xF9402FE2, 0x00B9431C: 0xAA1603E0,
    0x00B94320: 0xAA1503E1, 0x00B94324: 0xD2800003, 0x00B94328: 0x9409B206,
    0x00B94330: 0xAA1403E0, 0x00B94334: 0x52800021, 0x00B94338: 0x97F6C8A1,
    0x00B9433C: 0x910133E0, 0x00B94344: 0x940F1486,
    0x00B9434C: 0x900096C8, 0x00B94350: 0x913E0108, 0x00B94354: 0xF9400100,
    0x00B9435C: 0x940980C4, 0x00B94360: 0xAA0003E2, 0x00B94364: 0xAA1403E0,
    0x00B94368: 0x52800041, 0x00B9436C: 0x97F6C894,
    0x00B94398: 0xF9402FE2, 0x00B9439C: 0xAA1403E0, 0x00B943A0: 0x52800061,
    0x00B943A4: 0x97F6C886,
}

CONDITION_INITIALIZERS = {
    "c1": {"length": 8, "reg": 24, "adrp": 0x00B33C94, "add": 0x00B33C98,
           "load": 0x00B33CCC, "call": 0x00B33CD4, "handle": 0x001E57040},
    "c2": {"length": 8, "reg": 24, "adrp": 0x00B33C94, "add": 0x00B33C98,
           "load": 0x00B33CF8, "call": 0x00B33D00, "handle": 0x001E57040},
    "c3": {"length": 9, "reg": 23, "adrp": 0x00B33C9C, "add": 0x00B33CA0,
           "load": 0x00B33D24, "call": 0x00B33D2C, "handle": 0x001E57360},
    "c4": {"length": 6, "reg": 22, "adrp": 0x00B33CA4, "add": 0x00B33CA8,
           "load": 0x00B33D50, "call": 0x00B33D58, "handle": 0x001E57258},
}

CONDITION_INSTRUCTIONS = {
    0x00B33C6C: 0x52800041, 0x00B33C84: 0x52800028,
    0x00B33C88: 0xB9002028, 0x00B33CAC: 0xB9002428,
    0x00B33CC0: 0x52800101, 0x00B33CEC: 0x52800101,
    0x00B33D18: 0x52800121, 0x00B33D44: 0x528000C1,
    0x00B33C94: 0x90009938, 0x00B33C98: 0x91010318,
    0x00B33C9C: 0x90009937, 0x00B33CA0: 0x910D82F7,
    0x00B33CA4: 0x90009936, 0x00B33CA8: 0x910962D6,
    0x00B33CCC: 0xF9400301, 0x00B33CF8: 0xF9400301,
    0x00B33D24: 0xF94002E1, 0x00B33D50: 0xF94002C1,
    0x00B33CD4: 0x940D4C77, 0x00B33D00: 0x940D4C6C,
    0x00B33D2C: 0x940D4C61, 0x00B33D58: 0x940D4C56,
}

# Selected words anchor the pseudocode listing to the actual shipped ARM64.
INSTRUCTIONS = {
    0x00BB8440: 0xD101C3FF,
    0x00BB8598: 0x39408129,
    0x00BB85AC: 0x942CB8A7,
    0x00BB85B4: 0x54FFFE2D,
    0x00BB85DC: 0xB9002138,
    0x00BB8624: 0xB9403108,
    0x00BB8634: 0x942CB885,
    0x00BB8644: 0x1E212000,
    0x00BB8648: 0x54000525,
    0x00BB8694: 0xB9403128,
    0x00BB86E8: 0xB9002109,
    0x00BB8704: 0xF941B908,
    0x00BB871C: 0x529AE149,
    0x00BB8748: 0x942CB7F7,
    0x00BB874C: 0x1E380008,
    0x00BB8790: 0x54000121,
    0x00BB87F0: 0x529999A8,
    0x00BB87FC: 0x52933348,
    0x00BB880C: 0x942CB7C6,
    0x00BB8820: 0x1E200900,
    0x00BB8824: 0x5EA1B801,
    0x00BB8844: 0xBD002100,
    0x00BB886C: 0xB9001274,
    0x00BB888C: 0x942E18FD,
    0x00BB88A0: 0x97FDC59D,
}

ADDDAY_INSTRUCTIONS = {
    0x00B0DB4C: 0xB9409275,
    0x00B0DB60: 0xAA1503E0,
    0x00B0DB64: 0xD2800001,
    0x00B0DB68: 0x94007B98,
    0x00B0DB6C: 0xB81283A0,
    0x00B10D2C: 0x942F56C7,
    0x00B10D38: 0x5400014D,
    0x00B10D40: 0x7100091F,
    0x00B10D44: 0x54000080,
    0x00B10D48: 0xB9409268,
    0x00B10D50: 0x54000081,
    0x00B10D54: 0xB940D268,
    0x00B10D58: 0x3100051F,
    0x00B10D5C: 0x54003600,
    0x00B1143C: 0xB8428261,
    0x00B11444: 0x94029BFF,
    0x00B11458: 0x9400BB32,
    0x00B0DDDC: 0xB0007C68,
    0x00B0DDE0: 0xFD42910A,
    0x00B0DDE4: 0xB0007C68,
    0x00B0DDE8: 0xFD42950B,
    0x00B0DDEC: 0x1E6A1D61,
    0x00B0E170: 0xF9406260,
    0x00B0E188: 0x9407D1D9,
    0x00B0E19C: 0x710002BF,
    0x00B0E1A0: 0x1E6A1D68,
    0x00B0E1A4: 0x1E602100,
}

REJOBT_INSTRUCTIONS = {
    0x00B2C9C8: 0x71018C1F,
    0x00B2C9CC: 0x5290A3E8,
    0x00B2C9D0: 0x72AA3D68,
    0x00B2C9D4: 0x9BA87C08,
    0x00B2C9D8: 0xD365FD08,
    0x00B2C9DC: 0x12001C09,
    0x00B2C9E0: 0x528019AA,
    0x00B2C9E4: 0x1B0A7D29,
    0x00B2C9E8: 0x530B7D29,
    0x00B2C9EC: 0x1A898108,
    0x00B2C9F0: 0x7100281F,
    0x00B2C9F4: 0x1A88B000,
    0x00B2C9F8: 0xD65F03C0,
}

# Selected post-creation instructions for the 0xB14344 refriend recruitment
# branch. They pin all five optional category rolls, createquip arguments,
# equipment ownership writes, relationship/history calls, and guestevent tail.
REFRIEND_RECRUITMENT_TAIL_INSTRUCTIONS = {
    0x00B14458: 0xD2800000, 0x00B14460: 0x1E2C1001, 0x00B14464: 0x1E212000, 0x00B14468: 0x54000325,
    0x00B1448C: 0xB940DA81, 0x00B14490: 0x12800002, 0x00B14494: 0x52800003,
    0x00B1449C: 0x940189D5, 0x00B144AC: 0x12800021, 0x00B144B4: 0x94007F8A,
    0x00B144B8: 0xB94012A2, 0x00B144C0: 0x52800001, 0x00B144C8: 0x9400ABFA,
    0x00B144CC: 0xD2800000, 0x00B144D4: 0x1E2C1001, 0x00B144D8: 0x1E212000, 0x00B144DC: 0x54000325,
    0x00B14500: 0xB940DA81, 0x00B14504: 0x12800002, 0x00B14508: 0x52800023,
    0x00B14510: 0x940189B8, 0x00B14520: 0x12800021, 0x00B14528: 0x94007F6D,
    0x00B1452C: 0xB94012A2, 0x00B14534: 0x52800021, 0x00B1453C: 0x9400ABDD,
    0x00B14540: 0xD2800000, 0x00B14548: 0x1E2C1001, 0x00B1454C: 0x1E212000, 0x00B14550: 0x54000325,
    0x00B14574: 0xB940DA81, 0x00B14578: 0x12800002, 0x00B1457C: 0x52800043,
    0x00B14584: 0x9401899B, 0x00B14594: 0x12800021, 0x00B1459C: 0x94007F50,
    0x00B145A0: 0xB94012A2, 0x00B145A8: 0x52800041, 0x00B145B0: 0x9400ABC0,
    0x00B145B4: 0xD2800000, 0x00B145BC: 0x1E2C1001, 0x00B145C0: 0x1E212000, 0x00B145C4: 0x54000325,
    0x00B145E8: 0xB940DA81, 0x00B145EC: 0x12800002, 0x00B145F0: 0x52800063,
    0x00B145F8: 0x9401897E, 0x00B14608: 0x12800021, 0x00B14610: 0x94007F33,
    0x00B14614: 0xB94012A2, 0x00B1461C: 0x52800061, 0x00B14624: 0x9400ABA3,
    0x00B14628: 0xD2800000, 0x00B14630: 0x1E2C1001, 0x00B14634: 0x1E212000, 0x00B14638: 0x54000325,
    0x00B1465C: 0xB940DA81, 0x00B14660: 0x12800002, 0x00B14664: 0x52800083,
    0x00B1466C: 0x94018961, 0x00B1467C: 0x12800021, 0x00B14684: 0x94007F16,
    0x00B14688: 0xB94012A2, 0x00B14690: 0x52800081, 0x00B14698: 0x9400AB86,
    0x00B1469C: 0xB9402A81, 0x00B146A0: 0xAA1303E0, 0x00B146A8: 0x9400AFF1,
    0x00B146B4: 0xF94002C0, 0x00B146B8: 0x52800081, 0x00B146BC: 0x97FD00C2,
    0x00B146D4: 0x528006C9, 0x00B146D8: 0xB9002429, 0x00B146E4: 0xB9409689,
    0x00B146E8: 0xB9002829, 0x00B146F4: 0xB9402A88, 0x00B146F8: 0xB9002C28,
    0x00B14704: 0x9400C2E8, 0x00B14724: 0xF94002C0, 0x00B14728: 0x52800081,
    0x00B1472C: 0x97FD00A6, 0x00B14740: 0x528006C9, 0x00B14744: 0xB9002029,
    0x00B14750: 0xB8428269, 0x00B14754: 0xB9002429, 0x00B14760: 0xB9409689,
    0x00B14764: 0xB9002829, 0x00B14770: 0xB9402A88, 0x00B14774: 0xB9002C28,
    0x00B14784: 0x940178FB, 0x00B14798: 0xAA1403E1, 0x00B147A0: 0x9401C4E2,
}

PERSON_ID_ALLOCATION_INSTRUCTIONS = {
    0x00B55B5C: 0xF9401900,
    0x00B55B84: 0xF9400101,
    0x00B55B88: 0x9405A8E1,
    0x00B55BB4: 0xB90003F4,
    0x00B55BBC: 0x9405AC8A,
    0x00B55BC0: 0x360000C0,
    0x00B55BC4: 0x11000694,
    0x00B55BD8: 0xB9002A74,
    0x00CBFF0C: 0xB9402008,
    0x00CBFF10: 0xB9402809,
    0x00CBFF14: 0x4B090100,
    0x00CBFF18: 0xD65F03C0,
    0x00CC0DE4: 0xA9BB67FA,
}

CREATPERSON_DIRECT_CALLS = {
    0x00B13844: (0x9401087B, "person.addday()"),
    0x00B14344: (0x940105BB, "person.addday()"),
    0x00B14C4C: (0x94010379, "person.addday()"),
    0x00B159E8: (0x94010012, "person.addday()"),
    0x00B15F08: (0x9400FECA, "person.addday()"),
    0x00B160D0: (0x9400FE58, "person.addday()"),
    0x00B17D1C: (0x9400F745, "person.addday()"),
    0x00B18938: (0x9400F43E, "person.addday()"),
    0x00B20144: (0x9400D63B, "person.addday()"),
    0x00B47248: (0x940039FA, "person.leaveevent()"),
    0x00B82528: (0x97FF4D42, "root.showchampion1()"),
    0x00C070D4: (0x97FD3A57, "root.<loadgame>d__46.MoveNext()"),
}

# These argument-producing instructions are checked against the shipped Mach-O.
# The complete caller bodies are separately pinned by PERSON_DUMP_SHA256.
ADDDAY_CREATOR_ARGUMENT_INSTRUCTIONS = {
    0x00B137E4: 0x1A884134,
    0x00B137FC: 0x942F4BCA,
    0x00B13800: 0x1E380008,
    0x00B13838: 0xAA1403E1,
    0x00B1383C: 0xAA1503E2,
    0x00B14314: 0x1A884134,
    0x00B1433C: 0xAA1403E1,
    0x00B14338: 0xB9408262,
    0x00B14C1C: 0x1A884134,
    0x00B14C40: 0xB9408262,
    0x00B14C44: 0xAA1403E1,
    0x00B159B8: 0x1A884134,
    0x00B159DC: 0xB940DA62,
    0x00B159E0: 0xAA1403E1,
    0x00B15E84: 0x1A884138,
    0x00B15E8C: 0xB9408276,
    0x00B15E90: 0x3941E2A8,
    0x00B15E98: 0xB94082A8,
    0x00B15EA0: 0x1A96B116,
    0x00B15EF4: 0x510006C8,
    0x00B15EF8: 0x0AA87D02,
    0x00B15F00: 0xAA1803E1,
    0x00B16094: 0x9400A3A5,
    0x00B16098: 0x71000C1F,
    0x00B160A0: 0x1A881515,
    0x00B160C4: 0xB9408262,
    0x00B160C8: 0xAA1503E1,
    0x00B17CEC: 0x1A884134,
    0x00B17D10: 0xB940DA62,
    0x00B17D14: 0xAA1403E1,
    0x00B188FC: 0x9400998B,
    0x00B18900: 0x71000C1F,
    0x00B18908: 0x1A881514,
    0x00B1892C: 0xB9408262,
    0x00B18930: 0xAA1403E1,
    0x00B20114: 0x1A884134,
    0x00B20138: 0xAA1403E1,
    0x00B2013C: 0x52800002,
    0x00B3EF78: 0xB9406660,
    0x00B55A54: 0xAA0103F7,
    0x00B55B40: 0xB9006677,
}

# The low-probability new-guest route is one of the nine addday creator calls.
# These words pin its age/RNG gates, root.creatperson arguments, initial state,
# type1 dispatch, and common delayed-guest fields to the shipped Mach-O.
ADDDAY_GUEST_CREATION_INSTRUCTIONS = {
    0x00B200D4: 0xB9406E68,
    0x00B200D8: 0x7100491F,
    0x00B200DC: 0x54F6950B,
    0x00B200E4: 0x942F19D9,
    0x00B200E8: 0x528A7388,
    0x00B200EC: 0x72A6C928,
    0x00B200F0: 0x1E270101,
    0x00B200F4: 0x1E212000,
    0x00B200F8: 0x54F69425,
    0x00B20100: 0x942F19D2,
    0x00B20104: 0x1E2C1001,
    0x00B20108: 0x1E212000,
    0x00B20114: 0x1A884134,
    0x00B2013C: 0x52800002,
    0x00B20144: 0x9400D63B,
    0x00B2014C: 0xB4026D60,
    0x00B20154: 0x52800021,
    0x00B2015C: 0x94008054,
    0x00B20164: 0x52800221,
    0x00B2016C: 0x94007CAE,
    0x00B20170: 0x529AE148,
    0x00B20174: 0x72A821E8,
    0x00B20184: 0x942F1968,
    0x00B20188: 0x1E380008,
    0x00B201A0: 0xB9005A88,
    0x00B201AC: 0xD2800002,
    0x00B201B0: 0x94008033,
    0x00B201C0: 0x94007FE4,
    0x00B201D0: 0x94008010,
    0x00B20208: 0xB9405A88,
    0x00B2020C: 0x37F87E08,
    0x00B20210: 0x7100091F,
    0x00B20214: 0x54001249,
    0x00B20218: 0x7100151F,
    0x00B2021C: 0x54003229,
    0x00B20220: 0x7100211F,
    0x00B20224: 0x54007C80,
    0x00B20228: 0x71001D1F,
    0x00B2022C: 0x54007B80,
    0x00B20230: 0x7100191F,
    0x00B20234: 0x54007CC1,
    0x00B20248: 0x528000C8,
    0x00B2024C: 0x140003DF,
    0x00B2046C: 0x52800088,
    0x00B20470: 0x14000356,
    0x00B20870: 0x528000A8,
    0x00B20874: 0x14000255,
    0x00B211AC: 0x528000E8,
    0x00B211B0: 0x14000006,
    0x00B211C4: 0x52800108,
    0x00B211C8: 0xB9002EA8,
    0x00B211F4: 0x940102C0,
    0x00B211F8: 0xB8428268,
    0x00B211FC: 0xB9005E88,
    0x00B21214: 0x528003C8,
    0x00B21218: 0xB90013E8,
    0x00B21220: 0x9400233D,
    0x00B21224: 0x52802D00,
    0x00B21228: 0x5281C201,
    0x00B21230: 0x942F1554,
    0x00B21240: 0x94007C21,
    0x00B21244: 0xB9815E88,
    0x00B21250: 0x9B297D08,
    0x00B21260: 0x11000901,
    0x00B2126C: 0x94007846,
    0x00B21270: 0x528046E8,
    0x00B21274: 0xB9016288,
}

ADDDAY_GUEST_EVENT567_INSTRUCTIONS = {
    0x00B0D908: 0x39456268,
    0x00B0D914: 0xB9415E68,
    0x00B0D918: 0x71000501,
    0x00B0D91C: 0x54FFD30B,
    0x00B0D938: 0x9400CA63,
    0x00B0D944: 0x54FFD1CA,
    0x00B0D948: 0xB9416268,
    0x00B0D94C: 0x51008909,
    0x00B0D950: 0x7102453F,
    0x00B0D954: 0x540061E8,
    0x00B0D960: 0x10FFD0EA,
    0x00B0E590: 0x7108DD1F,
    0x00B0E594: 0x540147C0,
    0x00B10EAC: 0xB9405E68,
    0x00B10EC4: 0x9406BFC8,
    0x00B10EC8: 0x3600EE60,
    0x00B10ED8: 0x9400BCE9,
    0x00B10F24: 0x39418288,
    0x00B10F28: 0x360084A8,
    0x00B10F2C: 0x3944DA88,
    0x00B10F34: 0x5400E081,
    0x00B10F38: 0xB9413A68,
    0x00B10F3C: 0x51002901,
    0x00B10F40: 0xAA1303E0,
    0x00B10F48: 0x9400BCD3,
    0x00B10F74: 0x52804789,
    0x00B10F84: 0xB9405A69,
    0x00B10F94: 0xB8428269,
    0x00B10FA4: 0xB9402A88,
    0x00B10FB4: 0x9400D0BC,
    0x00B10FF0: 0x52804789,
    0x00B11010: 0xB8428269,
    0x00B11020: 0xB9402A88,
    0x00B11034: 0x940186CF,
    0x00B11FBC: 0xB9413A68,
    0x00B11FC0: 0x51002901,
    0x00B11FC4: 0xAA1303E0,
    0x00B11FCC: 0x9400B8B2,
    0x00B11FF8: 0x52804769,
    0x00B12008: 0xB9405A69,
    0x00B12018: 0xB8428269,
    0x00B12028: 0xB9402A88,
    0x00B12038: 0x9400CC9B,
    0x00B12074: 0x52804769,
    0x00B12094: 0xB8428269,
    0x00B120A4: 0xB9402A88,
    0x00B120B8: 0x940182AE,
    0x00B12B6C: 0x528046E9,
    0x00B12B7C: 0xB9405A69,
    0x00B12B8C: 0xB8428269,
    0x00B12B9C: 0xB9402A88,
    0x00B12BA4: 0xAA1403E0,
    0x00B12BAC: 0x9400C9BE,
    0x00B12BD0: 0x528046E9,
    0x00B12BE0: 0xB9405A69,
    0x00B12BF0: 0xB8428269,
    0x00B12C00: 0xB9402A88,
    0x00B12C10: 0x9400C9A5,
    0x00B12C08: 0xAA1303E0,
    0x00B12C90: 0x94017FB8,
    0x00B12CE8: 0x9401CB90,
    0x00B12CEC: 0x17FFE9A4,
    0x00B11038: 0x14000717,
    0x00B120BC: 0x140002F6,
    0x00B0D37C: 0x910703FF,
    0x00B0D958: 0xB0007C68,
    0x00B0D95C: 0x9115C108,
    0x00B0D964: 0x7869790B,
    0x00B0D968: 0x8B0B094A,
    0x00B0D96C: 0xD61F0140,
    0x00B0F120: 0xB9405E61,
    0x00B0F128: 0x94018DA2,
    0x00B0F12C: 0x36015D40,
    0x00B0F150: 0xB9405E68,
    0x00B0F184: 0x9400D7EC,
    0x00B0F194: 0x9400D7E8,
    0x00B0D3A4: 0xD65F03C0,
}

# person.addday only updates a guest's pending event timer when eventnum is
# positive. The zero sentinel returned by root.guestevent is rejected before
# the decrement/setter path, which makes its random delay inert.
ADDDAY_GUEST_EVENT_TIMER_GATE_INSTRUCTIONS = {
    0x00B0D908: 0x39456268,
    0x00B0D90C: 0x7100051F,
    0x00B0D910: 0x54001101,
    0x00B0D914: 0xB9415E68,
    0x00B0D918: 0x71000501,
    0x00B0D91C: 0x54FFD30B,
    0x00B0D920: 0xB9416269,
    0x00B0D924: 0x7100053F,
    0x00B0D928: 0x54FFD2AB,
    0x00B0D92C: 0xB812C3A8,
    0x00B0D930: 0xAA1303E0,
    0x00B0D934: 0xD2800002,
    0x00B0D938: 0x9400CA63,
    0x00B0D93C: 0xB9415E68,
    0x00B0D940: 0x7100051F,
    0x00B0D944: 0x54FFD1CA,
    0x00B0D948: 0xB9416268,
    0x00B0D94C: 0x51008909,
    0x00B0D950: 0x7102453F,
    0x00B0D954: 0x540061E8,
    0x00B402C4: 0xB9015C01,
}

ADDDAY_GUEST_EVENT_TIMER_GATE_ANCHORS = {
    "guest_flag_load": (0x00B0D908, "LDRB W8, [X19 + 0x158]"),
    "eventtime_load": (0x00B0D914, "LDR W8, [X19 + 0x15C]"),
    "eventtime_decrement": (0x00B0D918, "SUBS W1, W8, 0x1"),
    "negative_eventtime_exit": (0x00B0D91C, "B.LT 0xB0D37C"),
    "eventnum_load": (0x00B0D920, "LDR W9, [X19 + 0x160]"),
    "eventnum_zero_exit_compare": (0x00B0D924, "CMP W9, 0x1"),
    "eventnum_zero_exit": (0x00B0D928, "B.LT 0xB0D37C"),
    "set_decremented_eventtime": (0x00B0D938, "BL 0xB402C4"),
    "eventtime_after_update": (0x00B0D93C, "LDR W8, [X19 + 0x15C]"),
    "positive_eventtime_returns": (0x00B0D944, "B.GE 0xB0D37C"),
    "expired_eventnum_dispatch": (0x00B0D948, "LDR W8, [X19 + 0x160]"),
    "out_of_range_router": (0x00B0D954, "B.HI 0xB0E590"),
}

ADDDAY_EVENT34_PRELUDE_INSTRUCTIONS = {
    0x00B0D970: 0xB940DA68,
    0x00B0D974: 0x7100091F,
    0x00B0D978: 0x54FFD02B,
    0x00B0D97C: 0xF9406260,
    0x00B0D990: 0x528001C8,
    0x00B0D99C: 0x9407D3D4,
    0x00B0D9A0: 0x3707CEE0,
    0x00B0D9B4: 0x9400E46E,
}

ADDDAY_EVENT34_PRELUDE_ANCHORS = {
    "level_l_load": (0x00B0D970, "LDR W8, [X19 + 0xD8]"),
    "minimum_level_compare": (0x00B0D974, "CMP W8, 0x2"),
    "low_level_early_return": (0x00B0D978, "B.LT 0xB0D37C"),
    "tags_list_load": (0x00B0D97C, "LDR X0, [X19 + 0xC0]"),
    "tag14_argument": (0x00B0D990, "MOVZ W8, 0xE"),
    "contains_tag14_call": (0x00B0D99C, "BL 0xD028EC"),
    "tag14_early_return": (0x00B0D9A0, "TBNZ X0, 0x0, 0xB0D37C"),
    "clearfriends_after_gates": (0x00B0D9B4, "BL 0xB46B6C"),
}

ADDDAY_EVENT34_POST_CLEARFRIENDS_ANCHORS = {
    "clearrefriends_call": (0x00B1ACD8, "BL 0xB46DA0"),
    "refriends_list_load": (0x00B1ACDC, "LDR X8, [X19 + 0x148]"),
    "empty_refriends_route": (0x00B1ACEC, "B.LT 0xB1AE8C"),
    "random_refriend_selection": (0x00B1AD0C, "BL 0x16E6724"),
    "candidate_sex_mismatch_branch": (0x00B1AE80, "B.NE 0xB1B668"),
    "fallback_candidate_scan_entry": (0x00B1AE8C, "LDR X0, [X25]"),
    "fallback_chance_threshold": (0x00B1B12C, "B.PL 0xB1AF00"),
    "relationship_flag_write_first": (0x00B1B2C0, "STRB W9, [X8 + 0x13C]"),
    "relationship_flag_write_source": (0x00B1B2C4, "STRB W9, [X19 + 0x13C]"),
    "setfriends0_first_call": (0x00B1B2D4, "BL 0xB404C8"),
    "setfriends0_second_call": (0x00B1B30C, "BL 0xB404C8"),
    "setenemy_call": (0x00B1B660, "BL 0xB4066C"),
    "candidate_scan_retry": (0x00B1B670, "B 0xB1AE8C"),
}

ADDDAY_EVENT34_POST_CLEARFRIENDS_INSTRUCTIONS = {
    0x00B1ACD0: 0xAA1303E0,
    0x00B1ACD8: 0x9400B032,
    0x00B1ACDC: 0xF940A668,
    0x00B1ACEC: 0x54000D0B,
    0x00B1AD0C: 0x942F2E86,
    0x00B1AE80: 0x54003F41,
    0x00B1AE8C: 0xF9400320,
    0x00B1B12C: 0x54FFEEA5,
    0x00B1B2C0: 0x3904F109,
    0x00B1B2C4: 0x3904F269,
    0x00B1B2D4: 0x9400947D,
    0x00B1B30C: 0x9400946F,
    0x00B1B660: 0x94009403,
    0x00B1B670: 0x17FFFE07,
}

ADDDAY_EVENT34_NONEMPTY_REFRIENDS_ANCHORS = {
    "refriends_count_load": (0x00B1ACE4, "LDR W8, [X8 + 0x18]"),
    "refriends_count_empty_compare": (0x00B1ACE8, "CMP W8, 0x1"),
    "empty_list_fallback_branch": (0x00B1ACEC, "B.LT 0xB1AE8C"),
    "count_to_float": (0x00B1ACF0, "UCVTF S0, W8"),
    "float_range_max_minus_point_zero_one_low": (0x00B1ACF4, "MOVZ W8, 0xD70A"),
    "float_range_max_minus_point_zero_one_high": (0x00B1ACF8, "MOVK W8, 0xBC230000"),
    "float_range_max_adjust": (0x00B1AD00, "FADD S1, S0, S1"),
    "unity_random_range_call": (0x00B1AD0C, "BL 0x16E6724"),
    "selected_index_truncate": (0x00B1AD10, "FCVTZS W8, S0"),
    "person_dictionary_lookup": (0x00B1AD64, "BL 0xCC027C"),
    "candidate_friends_load": (0x00B1AD70, "LDR X0, [X21 + 0x140]"),
    "candidate_friends_contains_source": (0x00B1AD90, "BL 0xD028EC"),
    "candidate_friend_contains_skips_removal": (0x00B1AD94, "TBNZ X0, 0x0, 0xB1ADC0"),
    "remove_candidate_from_source_refriends": (0x00B1ADB4, "BL 0xD04348"),
    "invalid_selection_value": (0x00B1ADB8, "MOVN W20, 0x0"),
    "root_checklive_call": (0x00B1AE18, "BL 0xB727B0"),
    "not_live_falls_back": (0x00B1AE1C, "TBZ X0, 0x0, 0xB1AE84"),
    "candidate_partner_load": (0x00B1AE20, "LDR W8, [X21 + 0xA4]"),
    "candidate_age_load": (0x00B1AE2C, "LDR W8, [X21 + 0x6C]"),
    "minimum_age_compare": (0x00B1AE30, "CMP W8, 0xF"),
    "candidate_tag14_contains": (0x00B1AE58, "BL 0xD028EC"),
    "candidate_tag14_falls_back": (0x00B1AE5C, "TBNZ X0, 0x0, 0xB1AE84"),
    "candidate_getsex": (0x00B1AE68, "BL 0xB3EF28"),
    "source_getsex": (0x00B1AE78, "BL 0xB3EF28"),
    "family_comparison": (0x00B1AE7C, "CMP W21, W0"),
    "different_sex_uses_shared_parent_gates": (0x00B1AE80, "B.NE 0xB1B668"),
    "failed_candidate_sets_invalid_id": (0x00B1AE84, "MOVN W8, 0x0"),
    "failed_candidate_falls_back_to_persons0": (0x00B1B670, "B 0xB1AE8C"),
}

ADDDAY_EVENT34_NONEMPTY_REFRIENDS_INSTRUCTIONS = {
    0x00B1ACE4: 0xB9401908,
    0x00B1ACE8: 0x7100051F,
    0x00B1ACEC: 0x54000D0B,
    0x00B1ACF0: 0x1E230100,
    0x00B1ACF4: 0x529AE148,
    0x00B1ACF8: 0x72B78468,
    0x00B1AD00: 0x1E212801,
    0x00B1AD0C: 0x942F2E86,
    0x00B1AD10: 0x1E380008,
    0x00B1AD64: 0x94069546,
    0x00B1AD70: 0xF940A2A0,
    0x00B1AD90: 0x94079ED7,
    0x00B1AD94: 0x37000160,
    0x00B1ADB4: 0x9407A565,
    0x00B1ADB8: 0x12800014,
    0x00B1AE18: 0x94015E66,
    0x00B1AE1C: 0x36000340,
    0x00B1AE20: 0xB940A6A8,
    0x00B1AE2C: 0xB9406EA8,
    0x00B1AE30: 0x71003D1F,
    0x00B1AE58: 0x94079EA5,
    0x00B1AE5C: 0x37000140,
    0x00B1AE68: 0x94009030,
    0x00B1AE78: 0x9400902C,
    0x00B1AE7C: 0x6B0002BF,
    0x00B1AE80: 0x54003F41,
    0x00B1AE84: 0x12800008,
    0x00B1B670: 0x17FFFE07,
}

ADDDAY_EVENT34_FALLBACK_SCAN_ANCHORS = {
    "fallback_class_metadata_load": (0x00B1AE8C, "LDR X0, [X25]"),
    "fallback_class_static_fields": (0x00B1AEA0, "LDR X8, [X0 + 0xB8]"),
    "fallback_dictionary_load": (0x00B1AEA4, "LDR X0, [X8 + 0x38]"),
    "dictionary_get_enumerator": (0x00B1AEBC, "BL 0xCC1724"),
    "dictionary_move_next": (0x00B1AF08, "BL 0xCD65B0"),
    "enumeration_complete_exit": (0x00B1AF0C, "TBZ X0, 0x0, 0xB1B140"),
    "current_person_job_load": (0x00B1AF30, "LDR W20, [X0 + 0x90]"),
    "job_normalization_call": (0x00B1AF4C, "BL 0xB2C9C8"),
    "persons_class_static_fields": (0x00B1AF58, "LDR X8, [X8 + 0xB8]"),
    "persons_dictionary_load": (0x00B1AF5C, "LDR X20, [X8 + 0x30]"),
    "canonical_person_lookup": (0x00B1AF84, "BL 0xCC027C"),
    "root_checklive_gate": (0x00B1AFB4, "BL 0xB727B0"),
    "higher_level_candidate_skip": (0x00B1AFD8, "B.GT 0xB1AF00"),
    "source_enemy_contains": (0x00B1B008, "BL 0xD028EC"),
    "source_enemy_match_skip": (0x00B1B00C, "TBNZ X0, 0x0, 0xB1AF00"),
    "normalized_job_plus_one": (0x00B1B010, "ADD W8, W21, 0x1"),
    "normalized_job_upper_bound": (0x00B1B018, "B.HI 0xB1AF00"),
    "normalized_job_value_two_compare": (0x00B1B01C, "CMP W8, 0x2"),
    "normalized_job_exclusion": (0x00B1B020, "B.EQ 0xB1AF00"),
    "candidate_partner_gate": (0x00B1B03C, "B.NE 0xB1AF00"),
    "candidate_friends_empty_gate": (0x00B1B05C, "CBNZ W8, 0xB1AF00"),
    "opposite_sex_gate": (0x00B1B084, "B.EQ 0xB1AF00"),
    "minimum_age_gate": (0x00B1B0A0, "B.LT 0xB1AF00"),
    "tag14_exclusion": (0x00B1B0D8, "TBNZ X0, 0x0, 0xB1AF00"),
    "tag9_contains": (0x00B1B10C, "BL 0xD028EC"),
    "tag9_exclusion": (0x00B1B110, "TBNZ X0, 0x0, 0xB1AF00"),
    "chance_draw": (0x00B1B118, "BL 0x16E6848"),
    "chance_float_low_word": (0x00B1B11C, "MOVZ W8, 0xCCCD"),
    "chance_float_high_word": (0x00B1B120, "MOVK W8, 0x3DCC0000"),
    "chance_float_compare": (0x00B1B128, "FCMP S0, S1"),
    "chance_rejection": (0x00B1B12C, "B.PL 0xB1AF00"),
    "source_father_load": (0x00B1B164, "LDR W8, [X19 + 0x9C]"),
    "shared_father_exit": (0x00B1B1C0, "B.EQ 0xB0D37C"),
    "source_mother_load": (0x00B1B1C4, "LDR W8, [X19 + 0xA0]"),
    "shared_mother_exit": (0x00B1B220, "B.EQ 0xB0D37C"),
    "source_partner_exit": (0x00B1B22C, "B.NE 0xB0D37C"),
    "candidate_partner_exit": (0x00B1B27C, "B.NE 0xB0D37C"),
    "candidate_onevent_write": (0x00B1B2C0, "STRB W9, [X8 + 0x13C]"),
    "source_onevent_write": (0x00B1B2C4, "STRB W9, [X19 + 0x13C]"),
    "setfriends0_source_to_candidate": (0x00B1B2D4, "BL 0xB404C8"),
    "setfriends0_candidate_to_source": (0x00B1B30C, "BL 0xB404C8"),
    "three_slot_event_record": (0x00B1B328, "MOVZ W1, 0x3"),
    "event_key_slot_page": (0x00B1B338, "ADRP X8, 0x134F000"),
    "event_key_slot_offset": (0x00B1B33C, "ADD X8, X8, 0xF60"),
    "event_key_load": (0x00B1B340, "LDR X2, [X8]"),
    "root_addevent_call": (0x00B1B398, "BL 0xBD5900"),
}

ADDDAY_EVENT34_FALLBACK_SCAN_INSTRUCTIONS = {
    0x00B1AE8C: 0xF9400320,
    0x00B1AEA0: 0xF9405C08,
    0x00B1AEA4: 0xF9401D00,
    0x00B1AEBC: 0x94069A1A,
    0x00B1AF08: 0x9406EDAA,
    0x00B1AF0C: 0x360011A0,
    0x00B1AF30: 0xB9409014,
    0x00B1AF4C: 0x9400469F,
    0x00B1AF54: 0xF9400328,
    0x00B1AF58: 0xF9405D08,
    0x00B1AF5C: 0xF9401914,
    0x00B1AF80: 0xAA1403E0,
    0x00B1AF84: 0x940694BE,
    0x00B1AFB4: 0x94015DFF,
    0x00B1AFCC: 0xB940D808,
    0x00B1AFD8: 0x54FFF94C,
    0x00B1B008: 0x94079E39,
    0x00B1B00C: 0x3707F7A0,
    0x00B1B010: 0x110006A8,
    0x00B1B018: 0x54FFF748,
    0x00B1B01C: 0x7100091F,
    0x00B1B020: 0x54FFF700,
    0x00B1B034: 0xB940A408,
    0x00B1B03C: 0x54FFF621,
    0x00B1B050: 0xF940A008,
    0x00B1B05C: 0x35FFF528,
    0x00B1B084: 0x54FFF3E0,
    0x00B1B098: 0xB9406C08,
    0x00B1B0A0: 0x54FFF30B,
    0x00B1B0B4: 0xF9406000,
    0x00B1B0D8: 0x3707F140,
    0x00B1B0EC: 0xF9406000,
    0x00B1B10C: 0x94079DF8,
    0x00B1B110: 0x3707EF80,
    0x00B1B118: 0x942F2DCC,
    0x00B1B11C: 0x529999A8,
    0x00B1B120: 0x72A7B988,
    0x00B1B128: 0x1E212000,
    0x00B1B12C: 0x54FFEEA5,
    0x00B1B164: 0xB9409E68,
    0x00B1B1C0: 0x54F90DE0,
    0x00B1B1C4: 0xB940A268,
    0x00B1B220: 0x54F90AE0,
    0x00B1B224: 0xB940A668,
    0x00B1B22C: 0x54F90A81,
    0x00B1B274: 0xB940A508,
    0x00B1B27C: 0x54F90801,
    0x00B1B2C0: 0x3904F109,
    0x00B1B2C4: 0x3904F269,
    0x00B1B2D4: 0x9400947D,
    0x00B1B30C: 0x9400946F,
    0x00B1B328: 0x52800061,
    0x00B1B338: 0xF0009A68,
    0x00B1B33C: 0x913D8108,
    0x00B1B340: 0xF9400102,
    0x00B1B398: 0x9402E95A,
}

PERSON_CLEARFRIENDS_INSTRUCTIONS = {
    0x00B46CA8: 0xB94166A8,
    0x00B46CB0: 0x54FFFC01,
    0x00B46CB4: 0x394182A8,
    0x00B46CB8: 0x7100051F,
    0x00B46CBC: 0x54000181,
    0x00B46CC0: 0xB9402AA8,
    0x00B46CC4: 0xB9402A69,
    0x00B46CC8: 0x6B09011F,
    0x00B46CCC: 0x54000100,
    0x00B46CD4: 0x97FFE095,
    0x00B46CE0: 0x97FFE092,
    0x00B46CE4: 0x6B0002DF,
    0x00B46CE8: 0x54000181,
    0x00B46D18: 0xB9404268,
    0x00B46D20: 0x54000080,
    0x00B46D24: 0xB94096A8,
    0x00B46D28: 0x71001D1F,
    0x00B46D2C: 0x540001E0,
    0x00B46D30: 0xB9402AA1,
    0x00B46D34: 0xB940A268,
    0x00B46D3C: 0x54000180,
    0x00B46D40: 0xB9409E68,
    0x00B46D44: 0x6B08003F,
    0x00B46D48: 0x54000120,
    0x00B46D4C: 0xF9405660,
    0x00B46D60: 0x9406EEE3,
    0x00B46D64: 0x34FFF660,
    0x00B46CFC: 0x9406F70F,
    0x00B46D70: 0x97FFE5FF,
}

PERSON_CLEARFRIENDS_ANCHORS = {
    "partner0_load": (0x00B46CA8, "LDR W8, [X21 + 0x164]"),
    "partner0_minus_one_branch": (0x00B46CB0, "B.NE 0xB46C30"),
    "live_flag_load": (0x00B46CB4, "LDRB W8, [X21 + 0x60]"),
    "live_flag_compare": (0x00B46CB8, "CMP W8, 0x1"),
    "nonlive_remove_branch": (0x00B46CBC, "B.NE 0xB46CEC"),
    "candidate_source_id_compare": (0x00B46CC8, "CMP W8, W9"),
    "self_remove_branch": (0x00B46CCC, "B.EQ 0xB46CEC"),
    "candidate_get_sex": (0x00B46CD4, "BL 0xB3EF28"),
    "source_get_sex": (0x00B46CE0, "BL 0xB3EF28"),
    "same_sex_compare": (0x00B46CE4, "CMP W22, W0"),
    "same_sex_remove_branch": (0x00B46CE8, "B.NE 0xB46D18"),
    "source_enemy0_load": (0x00B46D18, "LDR W8, [X19 + 0x40]"),
    "no_enemy0_family_gate": (0x00B46D20, "B.EQ 0xB46D30"),
    "candidate_fami_load": (0x00B46D24, "LDR W8, [X21 + 0x94]"),
    "fami_seven_compare": (0x00B46D28, "CMP W8, 0x7"),
    "fami_seven_defriends_branch": (0x00B46D2C, "B.EQ 0xB46D68"),
    "candidate_id_load": (0x00B46D30, "LDR W1, [X21 + 0x28]"),
    "source_mother_compare_load": (0x00B46D34, "LDR W8, [X19 + 0xA0]"),
    "mother_defriends_branch": (0x00B46D3C, "B.EQ 0xB46D6C"),
    "source_father_compare_load": (0x00B46D40, "LDR W8, [X19 + 0x9C]"),
    "father_compare": (0x00B46D44, "CMP W1, W8"),
    "father_defriends_branch": (0x00B46D48, "B.EQ 0xB46D6C"),
    "source_children_load": (0x00B46D4C, "LDR X0, [X19 + 0xA8]"),
    "children_contains_call": (0x00B46D60, "BL 0xD028EC"),
    "children_miss_continue": (0x00B46D64, "CBZ W0, 0xB46C30"),
    "friends_remove_at_call": (0x00B46CFC, "BL 0xD04938"),
    "kin_or_enemy_defriends_call": (0x00B46D70, "BL 0xB4056C"),
}

PERSON_CLEARREFRIENDS_INSTRUCTIONS = {
    0x00B46E10: 0xF940A660,
    0x00B46E14: 0xB4000860,
    0x00B46E18: 0xB9401808,
    0x00B46E1C: 0x7100051F,
    0x00B46E20: 0x5400072B,
    0x00B46E24: 0x52800014,
    0x00B46E58: 0xB9401808,
    0x00B46E5C: 0x6B08029F,
    0x00B46E60: 0x5400052A,
    0x00B46E94: 0xAA1403E1,
    0x00B46E98: 0x9406EAA5,
    0x00B46EC4: 0x39418109,
    0x00B46EC8: 0x7100053F,
    0x00B46ECC: 0x540000A1,
    0x00B46ED0: 0xB9402908,
    0x00B46ED4: 0xB9402A69,
    0x00B46ED8: 0x6B09011F,
    0x00B46EDC: 0x54FFFB81,
    0x00B46EF0: 0x9406F692,
}

PERSON_CLEARREFRIENDS_ANCHORS = {
    "refriends_list_load": (0x00B46E10, "LDR X0, [X19 + 0x148]"),
    "empty_list_return": (0x00B46E20, "B.LT 0xB46F04"),
    "loop_index_start": (0x00B46E24, "MOVZ W20, 0x0"),
    "loop_count_load": (0x00B46E58, "LDR W8, [X0 + 0x18]"),
    "loop_bound": (0x00B46E60, "B.GE 0xB46F04"),
    "candidate_index_argument": (0x00B46E94, "MOV X1, X20"),
    "candidate_list_get": (0x00B46E98, "BL 0xD0192C"),
    "candidate_live_load": (0x00B46EC4, "LDRB W9, [X8 + 0x60]"),
    "candidate_live_test": (0x00B46ECC, "B.NE 0xB46EE0"),
    "candidate_id_load": (0x00B46ED0, "LDR W8, [X8 + 0x28]"),
    "source_id_load": (0x00B46ED4, "LDR W9, [X19 + 0x28]"),
    "candidate_self_compare": (0x00B46ED8, "CMP W8, W9"),
    "live_nonself_retained": (0x00B46EDC, "B.NE 0xB46E4C"),
    "remove_at_call": (0x00B46EF0, "BL 0xD04938"),
}

PERSON_SETFRIENDS_INSTRUCTIONS = {
    0x00B4034C: 0xB9409E68,
    0x00B40354: 0x54000AE0,
    0x00B40358: 0xB940A268,
    0x00B40360: 0x54000A80,
    0x00B403B0: 0xB9409EA9,
    0x00B403BC: 0x540007A0,
    0x00B403C0: 0xB940A2A9,
    0x00B403C4: 0x6B08013F,
    0x00B403C8: 0x54000740,
    0x00B403CC: 0xB9404268,
    0x00B403D4: 0x54000080,
    0x00B403DC: 0x71001D1F,
    0x00B403E0: 0x54000680,
    0x00B403E4: 0xF940A260,
    0x00B40400: 0x9407093B,
    0x00B40408: 0xF940AA60,
    0x00B4041C: 0x94070934,
    0x00B40424: 0xF940A260,
    0x00B40440: 0x97FFA6B5,
    0x00B40444: 0xF940A6A0,
    0x00B40460: 0x37000220,
    0x00B40468: 0xB40002E0,
    0x00B40478: 0x9407091D,
    0x00B40480: 0xF940A6A0,
    0x00B404A0: 0x97FFA69D,
    0x00B404A4: 0x52800028,
}

PERSON_SETFRIENDS_ANCHORS = {
    "source_father_check": (0x00B4034C, "LDR W8, [X19 + 0x9C]"),
    "source_father_reject": (0x00B40354, "B.EQ 0xB404B0"),
    "source_mother_check": (0x00B40358, "LDR W8, [X19 + 0xA0]"),
    "source_mother_reject": (0x00B40360, "B.EQ 0xB404B0"),
    "candidate_father_check": (0x00B403B0, "LDR W9, [X21 + 0x9C]"),
    "candidate_father_reject": (0x00B403BC, "B.EQ 0xB404B0"),
    "candidate_mother_check": (0x00B403C0, "LDR W9, [X21 + 0xA0]"),
    "candidate_mother_compare": (0x00B403C4, "CMP W9, W8"),
    "candidate_mother_reject": (0x00B403C8, "B.EQ 0xB404B0"),
    "source_enemy0_check": (0x00B403CC, "LDR W8, [X19 + 0x40]"),
    "candidate_fami_seven_check": (0x00B403DC, "CMP W8, 0x7"),
    "source_friends_contains": (0x00B40400, "BL 0xD028EC"),
    "source_enemies_load": (0x00B40408, "LDR X0, [X19 + 0x150]"),
    "source_enemies_contains": (0x00B4041C, "BL 0xD028EC"),
    "source_friend_add": (0x00B40440, "BL 0xB29F14"),
    "candidate_refriends_load": (0x00B40444, "LDR X0, [X21 + 0x148]"),
    "candidate_refriends_contains": (0x00B40460, "TBNZ X0, 0x0, 0xB404A4"),
    "candidate_enemies_load": (0x00B40468, "CBZ X0, 0xB404C4"),
    "candidate_enemies_contains": (0x00B40478, "BL 0xD028EC"),
    "candidate_refriend_add": (0x00B404A0, "BL 0xB29F14"),
    "mark_both_changed": (0x00B404A4, "MOVZ W8, 0x1"),
}

PERSON_SETFRIENDS0_INSTRUCTIONS = {
    0x00B40510: 0xF940A280,
    0x00B40518: 0xB9401808,
    0x00B40520: 0x5400014B,
    0x00B40524: 0xF0009808,
    0x00B40538: 0x940704FD,
    0x00B40540: 0xAA1403E0,
    0x00B40544: 0x9400000A,
    0x00B40548: 0xAA1403E0,
    0x00B4054C: 0xAA1303E1,
    0x00B40550: 0x97FFFF67,
}

PERSON_SETFRIENDS0_ANCHORS = {
    "source_friends_list": (0x00B40510, "LDR X0, [X20 + 0x140]"),
    "friends_count_load": (0x00B40518, "LDR W8, [X0 + 0x18]"),
    "no_friend_skip_to_setfriends": (0x00B40520, "B.LT 0xB40548"),
    "first_friend_lookup_table": (0x00B40524, "ADRP X8, 0x1303000"),
    "get_first_friend": (0x00B40538, "BL 0xD0192C"),
    "defriends_source_first_friend": (0x00B40544, "BL 0xB4056C"),
    "setfriends_source_new_id": (0x00B40548, "MOV X0, X20"),
    "setfriends_call": (0x00B40550, "BL 0xB402EC"),
}

PERSON_DEFRIENDS_INSTRUCTIONS = {
    0x00B405C0: 0xF940A260,
    0x00B405E4: 0x94070F59,
    0x00B4062C: 0xF940A680,
    0x00B40634: 0xB9402A68,
    0x00B40644: 0x94070F41,
}

PERSON_DEFRIENDS_ANCHORS = {
    "source_friends_list": (0x00B405C0, "LDR X0, [X19 + 0x140]"),
    "remove_source_friend": (0x00B405E4, "BL 0xD04348"),
    "target_refriends_list": (0x00B4062C, "LDR X0, [X20 + 0x148]"),
    "source_id_for_reciprocal_remove": (0x00B40634, "LDR W8, [X19 + 0x28]"),
    "remove_reciprocal_refriend": (0x00B40644, "BL 0xD04348"),
}

PERSON_LIST_RELATION_INSTRUCTIONS = {
    0x00D04348: 0xA9BB67FA,
    0x00D04938: 0xA9BB67FA,
}

ROOT_GUESTEVENT_179_INSTRUCTIONS = {
    0x00B85B6C: 0xB9409668,
    0x00B85B70: 0x71001D1F,
    0x00B85B74: 0x540002C1,
    0x00B85BCC: 0xF9407260,
    0x00B85BD0: 0xB4002720,
    0x00B85BE0: 0x528003C8,
    0x00B85BE8: 0x910033E1,
    0x00B85BEC: 0x9405F340,
    0x00B85BF0: 0x340002E0,
    0x00B85BF4: 0xB9405E61,
    0x00B85BF8: 0x97FFB2EE,
    0x00B85BFC: 0x34000280,
    0x00B85C04: 0x942D8311,
    0x00B85C08: 0x1E2C1001,
    0x00B85C0C: 0x1E212000,
    0x00B85C10: 0x540001E5,
    0x00B85C14: 0x52802D00,
    0x00B85C18: 0x5281C201,
    0x00B85C20: 0x942D82D8,
    0x00B85C30: 0x97FEE9A5,
    0x00B85C34: 0x52801668,
    0x00B85C38: 0xB9016268,
}

ROOT_GUESTEVENT_SELECTOR_INSTRUCTIONS = {
    0x00B85B70: 0x71001D1F,
    0x00B85B74: 0x540002C1,
    0x00B85B88: 0xFD44E502,
    0x00B85B90: 0x54000885,
    0x00B85BB4: 0x528007A8,
    0x00B85BB8: 0xB9016268,
    0x00B85BCC: 0xF9407260,
    0x00B85BD0: 0xB4002720,
    0x00B85BEC: 0x9405F340,
    0x00B85BF8: 0x97FFB2EE,
    0x00B85C04: 0x942D8311,
    0x00B85C10: 0x540001E5,
    0x00B85C20: 0x942D82D8,
    0x00B85C34: 0x52801668,
    0x00B85C38: 0xB9016268,
    0x00B85C50: 0x942D82FE,
    0x00B85C5C: 0xFD44E501,
    0x00B85C64: 0x54000425,
    0x00B85C88: 0x528006C8,
    0x00B85C8C: 0xB9016268,
    0x00B85CA4: 0xFD45B902,
    0x00B85CAC: 0x54000425,
    0x00B85CD0: 0x528007C8,
    0x00B85CD4: 0xB9016268,
    0x00B85D34: 0xFD461102,
    0x00B85D3C: 0x54000404,
    0x00B85D40: 0xB200E7E8,
    0x00B85D44: 0xF2E7FC68,
    0x00B85D48: 0x9E670102,
    0x00B85D4C: 0x1E622020,
    0x00B85D50: 0x54000664,
    0x00B85D54: 0xB203E7E8,
    0x00B85D58: 0xF2E7FCC8,
    0x00B85D5C: 0x9E670102,
    0x00B85D60: 0x1E622020,
    0x00B85D64: 0x54FFFCA4,
    0x00B85D68: 0x1E2D1002,
    0x00B85D6C: 0x1E222000,
    0x00B85D70: 0x54000C65,
    0x00B85D98: 0xB9016268,
    0x00B85DBC: 0xF940AA68,
    0x00B85DC0: 0xB40017A8,
    0x00B85DC4: 0xB9401908,
    0x00B85DCC: 0x5400158B,
    0x00B85DF0: 0x52800708,
    0x00B85DF4: 0xB9016268,
    0x00B85E1C: 0xF940AA68,
    0x00B85E2C: 0x5400128B,
    0x00B85E50: 0x52800728,
    0x00B85E54: 0xB9016268,
    0x00B85E6C: 0xFD437101,
    0x00B85E74: 0x540001E5,
    0x00B85E98: 0x52800748,
    0x00B85E9C: 0xB9016268,
    0x00B85EBC: 0x1E612000,
    0x00B85EC0: 0x54000425,
    0x00B85EE4: 0x52800448,
    0x00B85EE8: 0xB9016268,
    0x00B85F00: 0xFD42A100,
    0x00B85F08: 0x54000425,
    0x00B85F2C: 0x52800828,
    0x00B85F30: 0xB9016268,
    0x00B85F48: 0xFD437501,
    0x00B85F50: 0x54000445,
    0x00B85F74: 0x52800768,
    0x00B85F78: 0xB9016268,
    0x00B85F98: 0x1E602020,
    0x00B85F9C: 0x54000705,
    0x00B85F90: 0xF2E7FD68,
    0x00B85F94: 0x9E670100,
    0x00B85FC0: 0x52800868,
    0x00B85FC4: 0xB9016268,
    0x00B85FDC: 0xFD42A101,
    0x00B85FE4: 0x540001E5,
    0x00B86024: 0xF2E7FD68,
    0x00B8602C: 0x1E612000,
    0x00B86030: 0x540001E5,
    0x00B86054: 0x52800848,
    0x00B86058: 0xB9016268,
    0x00B86070: 0xFD435D01,
    0x00B86078: 0x54FFF4A4,
    0x00B86088: 0x942D81BE,
    0x00B86098: 0x97FEE88B,
    0x00B8609C: 0x52800008,
    0x00B860A0: 0xB9016268,
}

ROOT_CREATPERSON_CONSTRUCTOR_INSTRUCTIONS = {
    0x00B55B30: 0x97FFDBC6,
}

PERSON_ENEMY_LIST_CONSTRUCTOR_INSTRUCTIONS = {
    0x00B4CDE8: 0xF94002C0,
    0x00B4CDEC: 0x97FC1F66,
    0x00B4CDF4: 0xF94002A1,
    0x00B4CDF8: 0x9406D117,
    0x00B4CDFC: 0xF900AA74,
    0x00B4CE00: 0x91054260,
    0x00B4CE04: 0xAA1403E1,
    0x00B4CE08: 0x97FC1EA8,
}

PERSON_ENEMY_LIST_CONSTRUCTOR_ANCHORS = {
    "allocate_list": (0x00B4CDEC, "BL 0xA54B84"),
    "call_list_constructor": (0x00B4CDF8, "BL 0xD01254"),
    "store_enemy_list_field": (0x00B4CDFC, "STR X20, [X19 + 0x150]"),
    "write_barrier": (0x00B4CE08, "BL 0xA548A8"),
}

ADDDAY_CREATOR_ARGUMENT_ANCHORS = {
    0x00B137D0: "BL 0x16E6848",
    0x00B137D4: "FMOV S1, 0.5",
    0x00B137D8: "FCMP S0, S1",
    0x00B137DC: "MOVZ W8, 0x3",
    0x00B137E0: "MOVZ W9, 0x4",
    0x00B137E4: "CSEL W20, W9, W8, MI",
    0x00B137E8: "MOVZ W8, 0xAE14",
    0x00B137EC: "MOVK W8, 0x409F0000",
    0x00B137F0: "FMOV S1, W8",
    0x00B137F4: "FMOV S0, W31",
    0x00B137FC: "BL 0x16E6724",
    0x00B13800: "FCVTZS W8, S0",
    0x00B13838: "MOV X1, X20",
    0x00B1383C: "MOV X2, X21",
    0x00B14300: "BL 0x16E6848",
    0x00B14304: "FMOV S1, 0.5",
    0x00B14308: "FCMP S0, S1",
    0x00B1430C: "MOVZ W8, 0x3",
    0x00B14310: "MOVZ W9, 0x4",
    0x00B14314: "CSEL W20, W9, W8, MI",
    0x00B14338: "LDR W2, [X19 + 0x80]",
    0x00B1433C: "MOV X1, X20",
    0x00B14C08: "BL 0x16E6848",
    0x00B14C0C: "FMOV S1, 0.5",
    0x00B14C10: "FCMP S0, S1",
    0x00B14C14: "MOVZ W8, 0x3",
    0x00B14C18: "MOVZ W9, 0x4",
    0x00B14C1C: "CSEL W20, W9, W8, MI",
    0x00B14C40: "LDR W2, [X19 + 0x80]",
    0x00B14C44: "MOV X1, X20",
    0x00B159A4: "BL 0x16E6848",
    0x00B159A8: "FMOV S1, 0.5",
    0x00B159AC: "FCMP S0, S1",
    0x00B159B0: "MOVZ W8, 0x3",
    0x00B159B4: "MOVZ W9, 0x4",
    0x00B159B8: "CSEL W20, W9, W8, MI",
    0x00B159DC: "LDR W2, [X19 + 0xD8]",
    0x00B159E0: "MOV X1, X20",
    0x00B15E6C: "MOVZ X0, 0x0",
    0x00B15E70: "BL 0x16E6848",
    0x00B15E74: "FMOV S1, 0.5",
    0x00B15E78: "FCMP S0, S1",
    0x00B15E7C: "MOVZ W8, 0x3",
    0x00B15E80: "MOVZ W9, 0x4",
    0x00B15E84: "CSEL W24, W9, W8, MI",
    0x00B15E8C: "LDR W22, [X19 + 0x80]",
    0x00B15E90: "LDRB W8, [X21 + 0x78]",
    0x00B15E98: "LDR W8, [X21 + 0x80]",
    0x00B15EA0: "CSEL W22, W8, W22, LT",
    0x00B15EF4: "SUB W8, W22, 0x1",
    0x00B15EF8: "BIC W2, W8, W8, 0x1F",
    0x00B15F00: "MOV X1, X24",
    0x00B16094: "BL 0xB3EF28",
    0x00B16098: "CMP W0, 0x3",
    0x00B1609C: "MOVZ W8, 0x3",
    0x00B160A0: "CINC W21, W8, EQ",
    0x00B160C4: "LDR W2, [X19 + 0x80]",
    0x00B160C8: "MOV X1, X21",
    0x00B17CD4: "MOVZ X0, 0x0",
    0x00B17CD8: "BL 0x16E6848",
    0x00B17CDC: "FMOV S1, 0.5",
    0x00B17CE0: "FCMP S0, S1",
    0x00B17CE4: "MOVZ W8, 0x3",
    0x00B17CE8: "MOVZ W9, 0x4",
    0x00B17CEC: "CSEL W20, W9, W8, MI",
    0x00B17D10: "LDR W2, [X19 + 0xD8]",
    0x00B17D14: "MOV X1, X20",
    0x00B188FC: "BL 0xB3EF28",
    0x00B18900: "CMP W0, 0x3",
    0x00B18904: "MOVZ W8, 0x3",
    0x00B18908: "CINC W20, W8, EQ",
    0x00B1892C: "LDR W2, [X19 + 0x80]",
    0x00B18930: "MOV X1, X20",
    0x00B20100: "BL 0x16E6848",
    0x00B20104: "FMOV S1, 0.5",
    0x00B20108: "FCMP S0, S1",
    0x00B2010C: "MOVZ W8, 0x3",
    0x00B20110: "MOVZ W9, 0x4",
    0x00B20114: "CSEL W20, W9, W8, MI",
    0x00B20138: "MOV X1, X20",
    0x00B2013C: "MOVZ W2, 0x0",
}

ADDDAY_GUEST_CREATION_ANCHORS = {
    "age_gate_load": (0x00B200D4, "LDR W8, [X19 + 0x6C]"),
    "age_gate_compare": (0x00B200D8, "CMP W8, 0x12"),
    "age_gate_reject_below_18": (0x00B200DC, "B.LT 0xB0D37C"),
    "spawn_random_value": (0x00B200E4, "BL 0x16E6848"),
    "spawn_threshold_bits_low": (0x00B200E8, "MOVZ W8, 0x539C"),
    "spawn_threshold_bits_high": (0x00B200EC, "MOVK W8, 0x36490000"),
    "spawn_threshold_float_compare": (0x00B200F4, "FCMP S0, S1"),
    "spawn_threshold_reject_at_or_above": (0x00B200F8, "B.PL 0xB0D37C"),
    "creator_type_random_value": (0x00B20100, "BL 0x16E6848"),
    "creator_type_compare": (0x00B20108, "FCMP S0, S1"),
    "creator_type_select_3_or_4": (0x00B20114, "CSEL W20, W9, W8, MI"),
    "creator_level_zero": (0x00B2013C, "MOVZ W2, 0x0"),
    "creator_call": (0x00B20144, "BL 0xB55A30"),
    "null_creator_result_reject": (0x00B2014C, "CBZ X0, 0xB24EF8"),
    "set_guest_true": (0x00B2015C, "BL 0xB402AC"),
    "set_fami_17": (0x00B2016C, "BL 0xB3F424"),
    "type1_range_float_bits_low": (0x00B20170, "MOVZ W8, 0xD70A"),
    "type1_range_float_bits_high": (0x00B20174, "MOVK W8, 0x410F0000"),
    "type1_range_draw": (0x00B20184, "BL 0x16E6724"),
    "type1_float_to_int": (0x00B20188, "FCVTZS W8, S0"),
    "type1_store": (0x00B201A0, "STR W8, [X20 + 0x58]"),
    "set_leave_true": (0x00B201B0, "BL 0xB4027C"),
    "set_level_l_zero": (0x00B201C0, "BL 0xB40150"),
    "set_level_s_zero": (0x00B201D0, "BL 0xB40210"),
    "type1_dispatch_load": (0x00B20208, "LDR W8, [X20 + 0x58]"),
    "type1_dispatch_0_to_2": (0x00B20214, "B.LS 0xB2045C"),
    "type1_dispatch_3_to_5": (0x00B2021C, "B.LS 0xB20860"),
    "type1_dispatch_8": (0x00B20224, "B.EQ 0xB211B4"),
    "type1_dispatch_7": (0x00B2022C, "B.EQ 0xB2119C"),
    "type1_dispatch_6": (0x00B20234, "B.NE 0xB211CC"),
    "type1_0_to_2_payload_value": (0x00B2046C, "MOVZ W8, 0x4"),
    "type1_0_to_2_common_payload": (0x00B20470, "B 0xB211C8"),
    "type1_3_to_5_payload_value": (0x00B20870, "MOVZ W8, 0x5"),
    "type1_3_to_5_common_payload": (0x00B20874, "B 0xB211C8"),
    "type1_6_payload_value": (0x00B20248, "MOVZ W8, 0x6"),
    "type1_6_common_payload": (0x00B2024C, "B 0xB211C8"),
    "type1_7_payload_value": (0x00B211AC, "MOVZ W8, 0x7"),
    "type1_7_common_payload": (0x00B211B0, "B 0xB211C8"),
    "type1_8_payload_value": (0x00B211C4, "MOVZ W8, 0x8"),
    "shared_face_payload_slot_write": (0x00B211C8, "STR W8, [X21 + 0x2C]"),
    "save_updated_face_payload": (0x00B211F4, "BL 0xB61CF4"),
    "source_person_id_load": (0x00B211F8, "LDUR W8, [X19 + 0x28]"),
    "new_person_par0_store": (0x00B211FC, "STR W8, [X20 + 0x5C]"),
    "new_person_flags_list": (0x00B21200, "LDR X0, [X20 + 0xE0]"),
    "flag_30_value": (0x00B21214, "MOVZ W8, 0x1E"),
    "append_flag_30": (0x00B21220, "BL 0xB29F14"),
    "eventtime_range_min_360": (0x00B21224, "MOVZ W0, 0x168"),
    "eventtime_range_max_3600": (0x00B21228, "MOVZ W1, 0xE10"),
    "eventtime_integer_range": (0x00B21230, "BL 0x16E6780"),
    "set_eventtime": (0x00B21240, "BL 0xB402C4"),
    "eventtime_for_age": (0x00B21244, "LDRSW X8, [X20 + 0x15C]"),
    "age_base_two": (0x00B21260, "ADD W1, W8, 0x2"),
    "set_age": (0x00B2126C, "BL 0xB3F384"),
    "eventnum_567": (0x00B21270, "MOVZ W8, 0x237"),
    "eventnum_store": (0x00B21274, "STR W8, [X20 + 0x160]"),
}

ADDDAY_GUEST_EVENT567_ANCHORS = {
    "guest_timer_guard": (0x00B0D908, "LDRB W8, [X19 + 0x158]"),
    "eventtime_load": (0x00B0D914, "LDR W8, [X19 + 0x15C]"),
    "eventtime_decrement": (0x00B0D918, "SUBS W1, W8, 0x1"),
    "negative_timer_reject": (0x00B0D91C, "B.LT 0xB0D37C"),
    "store_eventtime": (0x00B0D938, "BL 0xB402C4"),
    "timer_not_expired_branch": (0x00B0D944, "B.GE 0xB0D37C"),
    "eventnum_load": (0x00B0D948, "LDR W8, [X19 + 0x160]"),
    "eventnum_dispatch_default": (0x00B0D954, "B.HI 0xB0E590"),
    "eventnum_567_compare": (0x00B0E590, "CMP W8, 0x237"),
    "eventnum_567_branch": (0x00B0E594, "B.EQ 0xB10E8C"),
    "par0_lookup_key": (0x00B10EAC, "LDR W8, [X19 + 0x5C]"),
    "persons_contains_key": (0x00B10EC4, "BL 0xCC0DE4"),
    "missing_source_reject": (0x00B10EC8, "TBZ X0, 0x0, 0xB12C94"),
    "set_leave_false_after_source_found": (0x00B10ED8, "BL 0xB4027C"),
    "source_live_check_after_leave_clear": (0x00B10F24, "LDRB W8, [X20 + 0x60]"),
    "source_dead_branch": (0x00B10F28, "TBZ X8, 0x0, 0xB11FBC"),
    "source_leave_check_after_leave_clear": (0x00B10F2C, "LDRB W8, [X20 + 0x136]"),
    "source_left_branch": (0x00B10F34, "B.NE 0xB12B44"),
    "source_left_feel_load": (0x00B10F38, "LDR W8, [X19 + 0x138]"),
    "source_left_feel_minus_10": (0x00B10F3C, "SUB W1, W8, 0xA"),
    "source_left_set_feel": (0x00B10F48, "BL 0xB40294"),
    "source_left_event_572": (0x00B10FF0, "MOVZ W9, 0x23C"),
    "source_dead_feel_load": (0x00B11FBC, "LDR W8, [X19 + 0x138]"),
    "source_dead_feel_minus_10": (0x00B11FC0, "SUB W1, W8, 0xA"),
    "source_dead_set_feel": (0x00B11FCC, "BL 0xB40294"),
    "source_dead_event_571": (0x00B11FF8, "MOVZ W9, 0x23B"),
    "source_present_event_567": (0x00B12B6C, "MOVZ W9, 0x237"),
    "source_present_guest_type1_payload": (0x00B12B7C, "LDR W9, [X19 + 0x58]"),
    "source_present_guest_id_payload": (0x00B12B8C, "LDUR W9, [X19 + 0x28]"),
    "source_present_creator_id_payload": (0x00B12B9C, "LDR W8, [X20 + 0x28]"),
    "source_present_creator_history_receiver": (0x00B12BA4, "MOV X0, X20"),
    "source_present_creator_person_history": (0x00B12BAC, "BL 0xB452A4"),
    "source_present_sect_event_567": (0x00B12BD0, "MOVZ W9, 0x237"),
    "source_present_guest_history_receiver": (0x00B12C08, "MOV X0, X19"),
    "source_present_guest_person_history": (0x00B12C10, "BL 0xB452A4"),
    "source_present_sect_history": (0x00B12C90, "BL 0xB72B70"),
    "source_present_root_guestevent": (0x00B12CE8, "BL 0xB85B28"),
    "event_567_terminal_branch": (0x00B12CEC, "B 0xB0D37C"),
    "adday_epilogue": (0x00B0D3A4, "RET"),
    "source_left_person_history": (0x00B10FB4, "BL 0xB452A4"),
    "source_left_sect_history": (0x00B11034, "BL 0xB72B70"),
    "source_dead_person_history": (0x00B12038, "BL 0xB452A4"),
    "source_dead_sect_history": (0x00B120B8, "BL 0xB72B70"),
    "source_dead_root_guestevent_join": (0x00B120BC, "B 0xB12C94"),
    "source_left_root_guestevent_join": (0x00B11038, "B 0xB12C94"),
}

ROOT_GUESTEVENT_179_ANCHORS = {
    "fami_seven_gate": (0x00B85B74, "B.NE 0xB85BCC"),
    "flags_list_load": (0x00B85BCC, "LDR X0, [X19 + 0xE0]"),
    "null_flags_return": (0x00B85BD0, "CBZ X0, 0xB860B4"),
    "flag_30_value": (0x00B85BE0, "MOVZ W8, 0x1E"),
    "flag_30_contains": (0x00B85BEC, "BL 0xD028EC"),
    "flag_missing_fallback": (0x00B85BF0, "CBZ W0, 0xB85C4C"),
    "creator_id_load": (0x00B85BF4, "LDR W1, [X19 + 0x5C]"),
    "creator_checklive": (0x00B85BF8, "BL 0xB727B0"),
    "creator_not_live_fallback": (0x00B85BFC, "CBZ W0, 0xB85C4C"),
    "event_179_random_gate": (0x00B85C04, "BL 0x16E6848"),
    "event_179_strict_half_gate": (0x00B85C10, "B.PL 0xB85C4C"),
    "event_179_delay_min": (0x00B85C14, "MOVZ W0, 0x168"),
    "event_179_delay_max_exclusive": (0x00B85C18, "MOVZ W1, 0xE10"),
    "event_179_delay_range": (0x00B85C20, "BL 0x16E6780"),
    "set_eventtime": (0x00B85C30, "BL 0xB402C4"),
    "event_179_value": (0x00B85C34, "MOVZ W8, 0xB3"),
    "event_179_store": (0x00B85C38, "STR W8, [X19 + 0x160]"),
}

ROOT_GUESTEVENT_SELECTOR_ANCHORS = {
    "fami_selector": (0x00B85B70, "CMP W8, 0x7"),
    "fami_seven_first_cutoff": (0x00B85B88, "LDR D2, [X8 + 0x9C8]"),
    "fami_seven_event_61": (0x00B85BB4, "MOVZ W8, 0x3D"),
    "nonfamily_selector_draw": (0x00B85C50, "BL 0x16E6848"),
    "nonfamily_first_cutoff": (0x00B85C5C, "LDR D1, [X8 + 0x9C8]"),
    "nonfamily_event_54": (0x00B85C88, "MOVZ W8, 0x36"),
    "shared_cutoff_02": (0x00B85CA4, "LDR D2, [X8 + 0xB70]"),
    "family_event_62": (0x00B85CD0, "MOVZ W8, 0x3E"),
    "shared_cutoff_04": (0x00B85D34, "LDR D2, [X8 + 0xC20]"),
    "family_event_56_list": (0x00B85DBC, "LDR X8, [X19 + 0x150]"),
    "family_event_56_empty_check": (0x00B85DCC, "B.LT 0xB8607C"),
    "family_event_56": (0x00B85DF0, "MOVZ W8, 0x38"),
    "family_event_57_list": (0x00B85E1C, "LDR X8, [X19 + 0x150]"),
    "family_event_57_empty_check": (0x00B85E2C, "B.LT 0xB8607C"),
    "family_event_57": (0x00B85E50, "MOVZ W8, 0x39"),
    "other_cutoff_065": (0x00B85E6C, "LDR D1, [X8 + 0x6E0]"),
    "other_event_58": (0x00B85E98, "MOVZ W8, 0x3A"),
    "other_event_34": (0x00B85EE4, "MOVZ W8, 0x22"),
    "other_cutoff_072": (0x00B85F48, "LDR D1, [X8 + 0x6E8]"),
    "other_event_59": (0x00B85F74, "MOVZ W8, 0x3B"),
    "other_cutoff_085": (0x00B85F94, "FMOV D0, X8"),
    "other_event_66": (0x00B86054, "MOVZ W8, 0x42"),
    "other_cutoff_09": (0x00B86070, "LDR D1, [X8 + 0x6B8]"),
    "empty_event_after_selector": (0x00B8609C, "MOVZ W8, 0x0"),
}

ADDDAY_EVENT179_DISPATCH_ANCHORS = {
    "eventnum_load": (0x00B0D948, "LDR W8, [X19 + 0x160]"),
    "eventnum_index_from_34": (0x00B0D94C, "SUB W9, W8, 0x22"),
    "eventnum_upper_bound_179": (0x00B0D950, "CMP W9, 0x91"),
    "out_of_range_event_router": (0x00B0D954, "B.HI 0xB0E590"),
    "jump_table_page": (0x00B0D958, "ADRP X8, 0xF8D000"),
    "jump_table_base": (0x00B0D95C, "ADD X8, X8, 0x570"),
    "relative_target_base": (0x00B0D960, "ADR X10, 0xFFFFFFFFFFFFFA1C"),
    "jump_table_entry_load": (0x00B0D964, "LDRH W11, [X8, X9, LSL #1]"),
    "relative_target_add": (0x00B0D968, "ADD X10, X10, X11, 0x2, LSL"),
    "dispatch_branch": (0x00B0D96C, "BR X10"),
    "event_179_handler_par0": (0x00B0F120, "LDR W1, [X19 + 0x5C]"),
    "event_179_handler_checklive": (0x00B0F128, "BL 0xB727B0"),
    "event_179_nonlive_branch": (0x00B0F12C, "TBZ X0, 0x0, 0xB11CD4"),
    "event_179_lookup_par0": (0x00B0F150, "LDR W8, [X19 + 0x5C]"),
    "event_179_first_fallin": (0x00B0F184, "BL 0xB45134"),
    "event_179_second_fallin": (0x00B0F194, "BL 0xB45134"),
}

ADDDAY_EVENT179_REWARD_INSTRUCTIONS = {
    0x00B0F1A0: 0x942F5DAA,
    0x00B0F1AC: 0x54014C25,
    0x00B11B30: 0x71001ABF,
    0x00B11B38: 0x1E21B400,
    0x00B11B3C: 0x1A9F57F6,
    0x00B11B60: 0x0B1502C1,
    0x00B11B70: 0x94019420,
    0x00B11B88: 0x940089D5,
    0x00B11B94: 0xB9402EA9,
    0x00B11BB0: 0x3100051F,
    0x00B11BB4: 0x540000A1,
    0x00B11BC4: 0x9400B63B,
    0x00B11C08: 0x52801669,
    0x00B11C1C: 0xB9002429,
    0x00B11C38: 0xB9402EA9,
    0x00B11C5C: 0x940183C5,
    0x00B11C80: 0x52801669,
    0x00B11C90: 0xB8428269,
    0x00B11CB0: 0xB9402EA9,
    0x00B11CD0: 0x9400CD75,
    0x00B11D28: 0x9401CF80,
}

ADDDAY_EVENT179_REWARD_ANCHORS = {
    "level_random_value": (0x00B0F1A0, "BL 0x16E6848"),
    "level_increment_path": (0x00B0F1AC, "B.PL 0xB11B30"),
    "increment_only_below_level_6": (0x00B11B30, "CMP W21, 0x6"),
    "reuse_level_random_value_for_half_gate": (0x00B11B38, "FCCMP S0, S1, 0x0, LT"),
    "derive_adjusted_equipment_level": (0x00B11B60, "ADD W1, W22, W21"),
    "createquip_reward_call": (0x00B11B70, "BL 0xB76BF0"),
    "set_equipment_owner_to_creator": (0x00B11B88, "BL 0xB342DC"),
    "read_equipment_category": (0x00B11B94, "LDR W9, [X21 + 0x2C]"),
    "empty_slot_gate": (0x00B11BB0, "ADDS W31, W8, 0x1"),
    "skip_autoequip_when_slot_occupied": (0x00B11BB4, "B.NE 0xB11BC8"),
    "set_equipment_for_empty_slot": (0x00B11BC4, "BL 0xB3F4B0"),
    "history_category_5_event179": (0x00B11C08, "MOVZ W9, 0xB3"),
    "history_category_5_add": (0x00B11C5C, "BL 0xB72B70"),
    "history_category_6_event179": (0x00B11C80, "MOVZ W9, 0xB3"),
    "source_personal_history_add": (0x00B11CD0, "BL 0xB452A4"),
    "repeat_guestevent_after_reward": (0x00B11D28, "BL 0xB85B28"),
}

ROOT_CREATEQUIP_REWARD_INSTRUCTIONS = {
    0x00B76D0C: 0x942DBE86,
    0x00B76D2C: 0x1A96011C,
    0x00B76D48: 0x1B087EB6,
    0x00B76D94: 0x94052814,
    0x00B76D9C: 0x110006D6,
    0x00B770CC: 0x2905A27C,
    0x00B770D0: 0xB9005275,
    0x00B770D4: 0xB9003E69,
}

ROOT_CREATEQUIP_REWARD_ANCHORS = {
    "default_category_random_range": (0x00B76D0C, "BL 0x16E6724"),
    "use_random_category_for_default_minus_one": (0x00B76D2C, "CSEL W28, W8, W22, EQ"),
    "equipment_id_level_times_10000": (0x00B76D48, "MUL W22, W21, W8"),
    "collision_probe": (0x00B76D94, "BL 0xCC0DE4"),
    "increment_id_on_collision": (0x00B76D9C, "ADD W22, W22, 0x1"),
    "store_type_and_subtype": (0x00B770CC, "STP W28, W8, [X19 + 0x2C]"),
    "store_equipment_level": (0x00B770D0, "STR W21, [X19 + 0x50]"),
    "store_maker": (0x00B770D4, "STR W9, [X19 + 0x3C]"),
}

ADDDAY_CREATOR_ARGUMENT_FLOWS = {
    0x00B13844: {
        "type_argument": "Random.value < 0.5 selects 4; otherwise 3",
        "second_argument": "truncate(Random.Range(0.0f, 4.99f)); values 0 through 4",
        "anchors": [0x00B137D0, 0x00B137D4, 0x00B137D8, 0x00B137E4, 0x00B137FC, 0x00B13800, 0x00B13838, 0x00B1383C],
    },
    0x00B14344: {
        "type_argument": "Random.value < 0.5 selects 4; otherwise 3",
        "second_argument": "caller person._linggen at +0x80",
        "anchors": [0x00B14300, 0x00B14304, 0x00B14308, 0x00B14314, 0x00B14338, 0x00B1433C],
    },
    0x00B14C4C: {
        "type_argument": "Random.value < 0.5 selects 4; otherwise 3",
        "second_argument": "caller person._linggen at +0x80",
        "anchors": [0x00B14C08, 0x00B14C0C, 0x00B14C10, 0x00B14C1C, 0x00B14C40, 0x00B14C44],
    },
    0x00B159E8: {
        "type_argument": "Random.value < 0.5 selects 4; otherwise 3",
        "second_argument": "caller person._level_l at +0xD8",
        "anchors": [0x00B159A4, 0x00B159A8, 0x00B159AC, 0x00B159B8, 0x00B159DC, 0x00B159E0],
    },
    0x00B15F08: {
        "type_argument": "Random.value < 0.5 selects 4; otherwise 3",
        "second_argument": "max(0, selected linggen - 1), where selected linggen starts as caller._linggen and is lowered to the other person's _linggen when that person is not a pet and has a smaller value",
        "anchors": [0x00B15E70, 0x00B15E74, 0x00B15E78, 0x00B15E84, 0x00B15E8C, 0x00B15E90, 0x00B15E98, 0x00B15EA0, 0x00B15EF4, 0x00B15EF8, 0x00B15F00],
    },
    0x00B160D0: {
        "type_argument": "person.get_sex() == 3 selects 4; otherwise 3",
        "second_argument": "caller person._linggen at +0x80",
        "anchors": [0x00B16094, 0x00B16098, 0x00B160A0, 0x00B160C4, 0x00B160C8],
    },
    0x00B17D1C: {
        "type_argument": "Random.value < 0.5 selects 4; otherwise 3",
        "second_argument": "caller person._level_l at +0xD8",
        "anchors": [0x00B17CD8, 0x00B17CDC, 0x00B17CE0, 0x00B17CEC, 0x00B17D10, 0x00B17D14],
    },
    0x00B18938: {
        "type_argument": "person.get_sex() == 3 selects 4; otherwise 3",
        "second_argument": "caller person._linggen at +0x80",
        "anchors": [0x00B188FC, 0x00B18900, 0x00B18908, 0x00B1892C, 0x00B18930],
    },
    0x00B20144: {
        "type_argument": "Random.value < 0.5 selects 4; otherwise 3",
        "second_argument": "constant 0",
        "anchors": [0x00B20100, 0x00B20104, 0x00B20108, 0x00B20114, 0x00B20138, 0x00B2013C],
    },
}

# Cpp2IL's hash-pinned ISIL listing preserves numbered operations for the
# complete addday body. These anchors provide contextual snapshots for the
# eight creator callsites beyond the separately reconstructed guest route.
# The snapshots intentionally distinguish observed nearby operations from a
# complete trigger/outcome reconstruction.
ADDDAY_CREATION_CALL_CONTEXTS = {
    0x00B13844: {
        "isil_call_index": 7034,
        "pre_creation": {
            6957: "Call Random.get_value",
            6984: "Call person.apprenticescount",
            7014: "Call Random.Range, V0, V1",
            7034: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            7064: "Call person.set_age, X0, X1",
            7073: "Call person.set_fami, X0, X1",
            7093: "Call person.addtag, X0, X1",
            7144: "Call person.set_fami, X0, X1",
        },
        "observed": "The native path requires Random.value < float32(0x3911A2B4) (about 1/7200), then a second strict Random.value < 10.0f / Dictionary.get_Count(). It calls person.apprenticescount and requires that count to be below the limit-table entry indexed by caller._level_l. It then chooses type 3/4 and passes truncate(Random.Range(0.0f, 4.99f)) as level; the non-null path sets age from Random.Range(15, 30) and calls family/tag setters. If either random gate misses or the live-apprentice limit is reached, this path falls through to 0xB139DC, which can reach the separate 0xB14344 creator branch.",
        "raw_gate_anchors": {
            0x00B13718: "MOVZ W8, 0xA2B4",
            0x00B1371C: "MOVK W8, 0x39110000",
            0x00B13724: "FCMP S0, S1",
            0x00B13728: "B.PL 0xB139DC",
            0x00B13768: "SCVTF S0, W0",
            0x00B1376C: "FMOV S1, 10",
            0x00B13770: "FDIV S0, S1, S0",
            0x00B13774: "FCMP S8, S0",
            0x00B13778: "B.PL 0xB139DC",
            0x00B137B4: "CMP W9, W10",
            0x00B137B8: "B.CS 0xB22EB0",
            0x00B137C0: "LDR W8, [X8 + 0x20]",
            0x00B137C4: "CMP W21, W8",
            0x00B137C8: "B.GE 0xB139DC",
        },
    },
    0x00B14344: {
        "isil_call_index": 7804,
        "pre_creation": {
            7742: "Call root.checklive, X0, X1",
            7759: "Call root.checkguestlive, X0, X1",
            7765: "Call Random.get_value",
            7777: "Call Random.Range, V0, V1",
            7785: "Call Random.get_value",
            7804: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            7830: "Call person.set_fami, X0, X1",
            7834: "Call person.set_level_l, X0, X1",
            7838: "Call person.set_live, X0, X1",
            7842: "Call person.set_guest, X0, X1",
            7846: "Call person.set_level_s, X0, X1",
            7874: "Call person.set_age, X0, X1",
        },
        "observed": "The native path first requires Random.value < float32(0x363A69DC) (approximately 1/360000) and normalized job discriminator 0 or 2. It selects an index from caller.refriends using Random.Range(0.0f, float32(count + 1.0f - 0.01f)), truncates toward zero, and diverts when index >= count. After resolving the candidate, it checks candidate.friends.Contains(caller.id); a miss removes that candidate ID from caller.refriends and replaces the local ID with -1. Either a successful root.checklive or root.checkguestlive diverts to another path. This creator call is reached only when both checks return false and a further strict Random.value < Float64(0.8) gate passes. It chooses type 3/4 and caller._linggen as the creator level; the new person receives a random family 4-6, caller level, live/guest flags, sublevel 2, tag 15, and an age based on agemax.",
        "raw_gate_anchors": {
            0x00B14114: "BL 0x16E6848",
            0x00B14118: "MOVZ W8, 0x69DC",
            0x00B1411C: "MOVK W8, 0x363A0000",
            0x00B14124: "FCMP S0, S1",
            0x00B14128: "B.PL 0xB16244",
            0x00B1412C: "LDUR W8, [X29 - 0xD8]",
            0x00B14130: "ORR W8, W8, 0x2",
            0x00B14134: "CMP W8, 0x2",
            0x00B14138: "B.NE 0xB16244",
            0x00B1413C: "LDR X8, [X19 + 0x148]",
            0x00B14144: "LDR S0, [X8 + 0x18]",
            0x00B14148: "SCVTF S0, S0",
            0x00B1414C: "FMOV S1, 1",
            0x00B14150: "FADD S0, S0, S1",
            0x00B14154: "MOVZ W8, 0xD70A",
            0x00B14158: "MOVK W8, 0xBC230000",
            0x00B14160: "FADD S1, S0, S1",
            0x00B1416C: "BL 0x16E6724",
            0x00B14170: "FCVTZS W8, S0",
            0x00B14188: "LDR X0, [X19 + 0x148]",
            0x00B14190: "LDR W8, [X0 + 0x18]",
            0x00B14194: "CMP W1, W8",
            0x00B14198: "B.GE 0xB1509C",
            0x00B141AC: "BL 0xD0192C",
            0x00B141B0: "LDR W20, [X31 + 0x10]",
            0x00B141EC: "BL 0xCC027C",
            0x00B141F8: "LDR X0, [X8 + 0x140]",
            0x00B14200: "LDUR W8, [X19 + 0x28]",
            0x00B14210: "BL 0xD028EC",
            0x00B14214: "TBNZ X0, 0x0, 0xB1423C",
            0x00B14234: "BL 0xD04348",
            0x00B14238: "MOVN W20, 0x0",
            0x00B14264: "BL 0xB727B0",
            0x00B14268: "TBNZ X0, 0x0, 0xB16190",
            0x00B14294: "BL 0xBDA4B0",
            0x00B14298: "TBNZ X0, 0x0, 0xB16190",
            0x00B142AC: "ADRP X8, 0xF86000",
            0x00B142B0: "LDR D1, [X8 + 0x540]",
            0x00B142B4: "FCMP D0, D1",
            0x00B142B8: "B.PL 0xB147A8",
            0x00B142BC: "LDUR W8, [X29 - 0xD8]",
            0x00B142C0: "ORR W8, W8, 0x2",
            0x00B142C4: "CMP W8, 0x2",
            0x00B142C8: "B.NE 0xB147A8",
        },
    },
    0x00B14C4C: {
        "isil_call_index": 8438,
        "pre_creation": {
            8413: "Call Random.get_value",
            8419: "Call Random.get_value",
            8438: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            8464: "Call person.set_fami, X0, X1",
            8468: "Call person.set_level_l, X0, X1",
            8472: "Call person.set_live, X0, X1",
            8476: "Call person.set_guest, X0, X1",
            8480: "Call person.set_level_s, X0, X1",
            8484: "Call person.addtag, X0, X1",
            8512: "Call person.set_age, X0, X1",
        },
        "observed": "Before creation the native path checks a List<Int32>.Contains result, requires the selected person's guest byte at +0x158 to equal 1, and passes a strict Random.value < 0.25 gate. It then chooses type 3/4 with caller._linggen as level; a non-null result receives family=7, level, live, guest, sublevel, tag=15, and age setter calls.",
        "raw_gate_anchors": {
            0x00B14BCC: "BL 0xD028EC",
            0x00B14BD0: "TBZ X0, 0x0, 0xB16000",
            0x00B14BD4: "LDRB W8, [X22 + 0x158]",
            0x00B14BD8: "CMP W8, 0x1",
            0x00B14BDC: "B.NE 0xB16F94",
            0x00B14BE8: "BL 0x16E6848",
            0x00B14BEC: "FMOV S1, 0.25",
            0x00B14BF0: "FCMP S0, S1",
            0x00B14BF4: "B.PL 0xB17154",
        },
    },
    0x00B159E8: {
        "isil_call_index": 9401,
        "pre_creation": {
            9361: "Call Random.get_value",
            9382: "Call Random.get_value",
            9401: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            9438: "Call person.set_fami, X0, X1",
            9444: "Call person.addtag, X0, X1",
            9448: "Call person.set_level_l, X0, X1",
            9452: "Call person.set_live, X0, X1",
            9456: "Call person.set_guest, X0, X1",
            9460: "Call person.set_level_s, X0, X1",
            9488: "Call person.set_age, X0, X1",
        },
        "observed": "The candidate path checks family at +0x94 against 7, a byte at +0x60 against zero, a strict Random.value < float32(0x3DCCCCCD) (0.1) gate, and level-dependent predicates before creation. It passes caller._level_l as level; the non-null result receives family, tag=15, level, live, guest, sublevel, and age setter calls.",
        "raw_gate_anchors": {
            0x00B158D0: "MOVZ W26, 0xCCCD",
            0x00B158D4: "MOVK W26, 0x3DCC0000",
            0x00B15924: "CMP W8, 0x7",
            0x00B1592C: "CBNZ W28, 0xB158E8",
            0x00B15940: "LDRB W8, [X0 + 0x60]",
            0x00B1594C: "CBNZ W28, 0xB158E8",
            0x00B15954: "BL 0x16E6848",
            0x00B1595C: "FCMP S0, S1",
            0x00B15964: "CBNZ W28, 0xB158E8",
            0x00B1597C: "CMP W8, 0x2",
            0x00B15988: "B.EQ 0xB158F0",
        },
    },
    0x00B15F08: {
        "isil_call_index": 9777,
        "pre_creation": {
            9733: "Call Random.get_value",
            9740: "JumpIfEqual {23740}",
            9750: "Move X0, [X25]",
            9766: "Call 0xCC027C, X0, X1",
            9777: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            9788: "Call root.beanface, X0, X1, X2, X3",
            9843: "Call person.addtag, X0, X1",
        },
        "observed": "The native path selects a second person, chooses type 3/4, and computes level as max(0, min(caller._linggen, other._linggen) - 1), except a pet does not lower the caller value. After root.creatperson it calls root.beanface with the pair; later tag processing is visible. The complete candidate/creation trigger remains unresolved.",
        "raw_gate_anchors": {
            0x00B15E8C: "LDR W22, [X19 + 0x80]",
            0x00B15E90: "LDRB W8, [X21 + 0x78]",
            0x00B15E94: "TBNZ X8, 0x0, 0xB15EA4",
            0x00B15E98: "LDR W8, [X21 + 0x80]",
            0x00B15E9C: "CMP W8, W22",
            0x00B15EA0: "CSEL W22, W8, W22, LT",
            0x00B15EF4: "SUB W8, W22, 0x1",
            0x00B15F08: "BL 0xB55A30",
        },
    },
    0x00B160D0: {
        "isil_call_index": 9901,
        "pre_creation": {
            9884: "Call person.get_sex, X0",
            9901: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            9927: "Call person.set_fami, X0, X1",
            9938: "Call person.set_level_l, X0, X1",
            10604: "Call person.addtag, X0, X1",
            10678: "Call person.set_live, X0, X1",
            10682: "Call person.set_guest, X0, X1",
            10686: "Call person.set_level_s, X0, X1",
            10714: "Call person.set_age, X0, X1",
        },
        "observed": "The native path filters on local[-0xD8] + 1 using bounds 3 and 2, then chooses the opposite type from person.get_sex() and passes caller._linggen as level. Later control flow includes family/level setters and tag/live/guest/sublevel/age setters.",
        "raw_gate_anchors": {
            0x00B16044: "LDUR W8, [X29 - 0xD8]",
            0x00B1604C: "CMP W8, 0x3",
            0x00B16050: "B.HI 0xB1700C",
            0x00B16054: "CMP W8, 0x2",
            0x00B16058: "B.EQ 0xB1700C",
            0x00B16094: "BL 0xB3EF28",
            0x00B16098: "CMP W0, 0x3",
            0x00B160A0: "CINC W21, W8, EQ",
        },
    },
    0x00B17D1C: {
        "isil_call_index": 11859,
        "pre_creation": {
            11723: "Call root.checkguestlive, X0, X1",
            11729: "Call Random.get_value",
            11801: "Call root.checklive, X0, X1",
            11840: "Call Random.get_value",
            11859: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            11896: "Call person.set_fami, X0, X1",
            11900: "Call person.set_level_l, X0, X1",
            11904: "Call person.set_live, X0, X1",
            11908: "Call person.set_guest, X0, X1",
            11912: "Call person.set_level_s, X0, X1",
            11940: "Call person.set_age, X0, X1",
        },
        "observed": "The native path skips when the selected person's _level_l exceeds caller._level_l, requires a nearby List<Int32>.Contains result to be false and (local[-0xD8] | 2) == 2, then passes a strict Random.value < D12 gate; D12 is loaded from [X8+0x9C8] and its value is unresolved. The non-null result receives family, caller level, live, guest, sublevel, and age setter calls.",
        "raw_gate_anchors": {
            0x00B17BCC: "LDR D12, [X8 + 0x9C8]",
            0x00B17C68: "LDR W9, [X19 + 0xD8]",
            0x00B17C6C: "CMP W8, W9",
            0x00B17C70: "B.GT 0xB17BD0",
            0x00B17C98: "BL 0xD028EC",
            0x00B17C9C: "TBNZ X0, 0x0, 0xB17BD0",
            0x00B17CA0: "ORR W8, W20, 0x2",
            0x00B17CA4: "CMP W8, 0x2",
            0x00B17CA8: "B.NE 0xB17BD0",
            0x00B17CAC: "MOVZ X0, 0x0",
            0x00B17CB8: "FCMP D0, D12",
            0x00B17CBC: "B.PL 0xB17BD0",
        },
    },
    0x00B18938: {
        "isil_call_index": 12711,
        "pre_creation": {
            12657: "Call person.get_sex, X0",
            12661: "Call person.get_sex, X0",
            12681: "Call 0x946724",
            12711: "Call root.creatperson, X0, X1, X2",
        },
        "post_creation": {
            12748: "Call person.set_fami, X0, X1",
            12752: "Call person.set_level_l, X0, X1",
            12765: "Call person.set_level_l, X0, X1",
            12771: "Call person.set_level_l, X0, X1",
        },
        "observed": "The native path rejects a candidate whose tags contain 14, requires candidate sex to differ from caller sex, candidate._job == -1 and candidate.age >= 15, and checks (local[-0xD8] | 2) == 2. It then chooses the opposite type and passes caller._linggen as level; the long later update path remains only partially attributed.",
        "raw_gate_anchors": {
            0x00B18844: "BL 0xD028EC",
            0x00B18848: "TBNZ X0, 0x0, 0xB1863C",
            0x00B18858: "BL 0xB3EF28",
            0x00B18868: "BL 0xB3EF28",
            0x00B1886C: "CMP W20, W0",
            0x00B18870: "B.EQ 0xB1863C",
            0x00B1888C: "LDR W8, [X0 + 0xA4]",
            0x00B18890: "ADDS W31, W8, 0x1",
            0x00B18894: "B.NE 0xB1863C",
            0x00B188B0: "LDR W8, [X0 + 0x6C]",
            0x00B188B4: "CMP W8, 0xF",
            0x00B188B8: "B.LT 0xB1863C",
            0x00B188E4: "LDUR W8, [X29 - 0xD8]",
            0x00B188E8: "ORR W8, W8, 0x2",
            0x00B188EC: "CMP W8, 0x2",
            0x00B188F0: "B.NE 0xB1BA9C",
            0x00B188FC: "BL 0xB3EF28",
            0x00B18900: "CMP W0, 0x3",
            0x00B18908: "CINC W20, W8, EQ",
        },
    },
}

ADDDAY_GUEST_ISIL_CONTEXT = {
    "isil_call_index": 20753,
    "pre_creation": {
        20728: "Call Random.get_value",
        20734: "Call Random.get_value",
        20753: "Call root.creatperson, X0, X1, X2",
    },
    "post_creation": {
        20760: "Call person.set_guest, X0, X1",
        20764: "Call person.set_fami, X0, X1",
        20781: "Call person.set_leave, X0, X1",
        20785: "Call person.set_level_l, X0, X1",
        20789: "Call person.set_level_s, X0, X1",
        21815: "Call person.set_eventtime, X0, X1",
        21828: "Call person.set_age, X0, X1",
    },
}

def require_isil_instruction(body: str, index: int, token: str) -> str:
    match = re.search(rf"^\s*{index}\s+(.+)$", body, re.MULTILINE)
    if not match or token not in match.group(1):
        raise ValueError(f"hash-pinned person.addday ISIL listing is missing {index} {token}")
    return match.group(1).strip()

LOADGAME_INSTRUCTIONS = {
    0x00C07064: 0x52800013,
    0x00C07084: 0x11000673,
    0x00C070A8: 0xF9401900,
    0x00C070B4: 0xB81883B3,
    0x00C070BC: 0x9402E74A,
    0x00C070C0: 0x3707FE20,
    0x00C070C8: 0x52800061,
    0x00C070CC: 0x52800022,
    0x00C070D4: 0x97FD3A57,
    0x00C07114: 0x9402E4CC,
    0x00C07118: 0xB9002A93,
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def recover_event34_history_key(binary: bytes, segments: list[tuple[int, int, int, str]]) -> dict:
    metadata = METADATA.read_bytes()
    metadata_hash = sha256(metadata)
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat differs from the pinned 1.368 build 4 target")

    words = {}
    for address, expected in EVENT34_HISTORY_KEY_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(
                f"event-34 history-key ARM64 word changed at {address:#x}: "
                f"expected {expected:#010x}, got {actual:#010x}"
            )
        words[f"0x{address:08X}"] = f"0x{actual:08X}"

    page = adrp_target(binary, EVENT34_HISTORY_KEY["adrp_pc"], 8)
    slot_va = add_target(binary, EVENT34_HISTORY_KEY["add_pc"], 8, page)
    if slot_va != EVENT34_HISTORY_KEY["expected_slot_va"]:
        raise ValueError(
            f"event-34 history-key slot changed: expected "
            f"{EVENT34_HISTORY_KEY['expected_slot_va']:#x}, got {slot_va:#x}"
        )
    handle = u64(binary, file_offset_for_va(segments, slot_va, 8))
    if handle != EVENT34_HISTORY_KEY["expected_handle"]:
        raise ValueError(
            f"event-34 history-key handle changed: expected "
            f"{EVENT34_HISTORY_KEY['expected_handle']:#x}, got {handle:#x}"
        )
    usage_kind = (handle & 0xE0000000) >> 29
    literal_index = (handle & 0x1FFFFFFF) >> 1
    if usage_kind != 5 or literal_index != EVENT34_HISTORY_KEY["expected_literal_index"]:
        raise ValueError(f"event-34 history-key handle decoded unexpectedly: {handle:#x}")
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    if literal != EVENT34_HISTORY_KEY["expected_key"]:
        raise ValueError(f"event-34 history-key literal changed: expected 'event34', got {literal!r}")

    dayevent_literals = {}
    for name, site in EVENT34_DAYEVENT_LITERAL_SITES.items():
        site_page = adrp_target(binary, site["adrp_pc"], 8)
        site_slot_va = add_target(binary, site["add_pc"], 8, site_page)
        if site_slot_va != site["expected_slot_va"]:
            raise ValueError(f"root.dayevent {name} global slot changed: {site_slot_va:#x}")
        site_handle = u64(binary, file_offset_for_va(segments, site_slot_va, 8))
        site_usage_kind = (site_handle & 0xE0000000) >> 29
        site_literal_index = (site_handle & 0x1FFFFFFF) >> 1
        if (site_handle != site["expected_handle"] or site_usage_kind != 5
                or site_literal_index != site["expected_literal_index"]):
            raise ValueError(f"root.dayevent {name} metadata handle changed: {site_handle:#x}")
        site_literal, site_byte_length, site_data_index = metadata_literal(metadata, site_literal_index)
        if site_literal != site["expected_key"]:
            raise ValueError(f"root.dayevent {name} literal changed: expected {site['expected_key']!r}, got {site_literal!r}")
        dayevent_literals[name] = {
            "raw_adrp_page_va": f"0x{site_page:08X}",
            "global_slot_va": f"0x{site_slot_va:08X}",
            "handle": f"0x{site_handle:08X}",
            "metadata_literal_index": site_literal_index,
            "byte_length": site_byte_length,
            "data_index": site_data_index,
            "value": site_literal,
        }

    resource_raw = EVENT34_TEXT_RESOURCE.read_bytes()
    resource_hash = sha256(resource_raw)
    if resource_hash != EVENT34_TEXT_RESOURCE_SHA256:
        raise ValueError("resources.assets-40-af.json differs from the pinned localization sample")
    localized = json.loads(resource_raw)
    resource_candidates = {key: localized.get(key) for key in EVENT34_LOCALIZATION_KEYS}
    if any(not isinstance(value, str) for value in resource_candidates.values()):
        raise ValueError("one or more pinned event-34 related localization keys are missing")

    return {
        "raw_arm64_words": words,
        "raw_adrp_page_va": f"0x{page:08X}",
        "raw_decoded_slot_va": f"0x{slot_va:08X}",
        "cpp2il_displayed_target": {
            "adrp_page_va": "0x0134F000",
            "add_immediate": "0xF60",
            "combined_slot_va": "0x0134FF60",
            "note": "Cpp2IL's rendered ADRP target does not match the shipped raw ARM64 decode; the literal slot is derived from the raw instruction words.",
        },
        "metadata_sha256": metadata_hash,
        "slot_handle": f"0x{handle:08X}",
        "string_literal": {
            "usage_kind": usage_kind,
            "index": literal_index,
            "byte_length": byte_length,
            "data_index": data_index,
            "value": literal,
        },
        "root_dayevent_literals": dayevent_literals,
        "localized_resource_candidates": {
            "resource_text_asset": str(EVENT34_TEXT_RESOURCE.relative_to(PROJECT)),
            "resource_text_asset_sha256": resource_hash,
            "keys": resource_candidates,
            "scope": "Related localized strings in the pinned resource asset; their use as the complete UI/history wording is not established by this key-slot mapping.",
        },
    }


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line.startswith("Method: ")]
    for position, start in enumerate(starts):
        if lines[start] == f"Method: {signature}":
            end = starts[position + 1] if position + 1 < len(starts) else len(lines)
            return "\n".join(lines[start:end])
    raise ValueError(f"Cpp2IL listing has no method {signature}")


def named_records(value):
    if isinstance(value, dict):
        if value.get("name") == "legacyeffectbase":
            yield value
        for child in value.values():
            yield from named_records(child)
    elif isinstance(value, list):
        for child in value:
            yield from named_records(child)


def require_instruction(body: str, address: str, token: str) -> str:
    match = re.search(rf"^\s*{re.escape(address)}\s+(.+)$", body, re.MULTILINE)
    if not match or token not in match.group(1):
        raise ValueError(f"hash-pinned listing is missing {address} {token}")
    return match.group(1).strip()


def direct_bl_callers(binary: bytes, segments: list[tuple[int, int, int, str]], target: int) -> list[int]:
    callers = []
    for vmaddr, filesize, fileoff, segment_name in segments:
        if segment_name != "__TEXT":
            continue
        for offset in range(fileoff, fileoff + filesize - 3, 4):
            word = struct.unpack_from("<I", binary, offset)[0]
            if word & 0xFC000000 != 0x94000000:
                continue
            address = vmaddr + offset - fileoff
            if address + (sign_extend(word & 0x03FFFFFF, 26) << 2) == target:
                callers.append(address)
    return callers


def recover_condition_arrays(binary: bytes) -> dict:
    metadata = METADATA.read_bytes()
    metadata_hash = sha256(metadata)
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat differs from the pinned 1.368 build 4 target")
    segments = macho_segments(binary)
    tables = metadata_tables(metadata)
    field_defaults_offset, field_defaults_size = tables[7]
    defaults = {}
    for row in range(field_defaults_size // 12):
        field_index, type_index, data_index = struct.unpack_from("<iii", metadata, field_defaults_offset + row * 12)
        if data_index >= 0:
            defaults.setdefault(field_index, []).append((type_index, data_index))

    registration_offset = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    type_list_va = u64(binary, registration_offset + 7 * 8) & 0xFFFFFFFFF
    if not type_list_va:
        raise ValueError("MetadataRegistration type-address list is missing")

    arrays = {
        "c0": {"length": 2, "values": [1, 1], "source": "direct native constructor stores"},
    }
    for name, item in CONDITION_INITIALIZERS.items():
        page = adrp_target(binary, item["adrp"], item["reg"])
        handle_va = add_target(binary, item["add"], item["reg"], page)
        if handle_va != item["handle"]:
            raise ValueError(f"cond.{name} metadata handle changed: expected {item['handle']:#x}, got {handle_va:#x}")
        if branch_target(binary, segments, item["call"]) != 0xE86EB0:
            raise ValueError(f"cond.{name} no longer calls RuntimeHelpers.InitializeArray")
        field_rva = decode_field_rva(binary, metadata, segments, tables, type_list_va, defaults, handle_va)
        values = field_rva.get("values_int32")
        if (field_rva.get("status") != "resolved" or not field_rva.get("field_name_matches_blob_sha256")
                or field_rva.get("length_bytes") != item["length"] * 4
                or not isinstance(values, list) or len(values) != item["length"]):
            raise ValueError(f"cond.{name} FieldRVA could not be proven against its constructor length and blob name")
        arrays[name] = {
            "length": item["length"],
            "values": values,
            "metadata_handle_va": hex(handle_va),
            "load_va": hex(item["load"]),
            "initialize_array_va": hex(item["call"]),
            "field_rva": field_rva,
        }
    return {"metadata_sha256": metadata_hash, "arrays": arrays}


def recover_addday_thresholds(binary: bytes) -> dict:
    segments = macho_segments(binary)
    thresholds = {}
    for register, load_pc, displacement, expected_va, expected in (
        ("D10", 0x00B0DDDC, 0x520, 0x001A9A520, 1 / 3600),
        ("D11", 0x00B0DDE4, 0x528, 0x001A9A528, 1 / 360),
    ):
        page = adrp_target(binary, load_pc, 8)
        literal_va = page + displacement
        if literal_va != expected_va:
            raise ValueError(f"person.addday {register} threshold address changed to {literal_va:#x}")
        offset = file_offset_for_va(segments, literal_va, 8)
        raw = binary[offset:offset + 8]
        value = struct.unpack("<d", raw)[0]
        if value != expected:
            raise ValueError(f"person.addday {register} threshold changed: expected {expected!r}, got {value!r}")
        thresholds[register] = {
            "literal_va": hex(literal_va),
            "bytes_hex": raw.hex(),
            "value": value,
            "rational": "1/3600" if register == "D10" else "1/360",
        }
    return {
        "values": thresholds,
        "selection": {
            "condition_source": "The call at 0x00B0E188 tests whether person.tags (List<Int32> at +0xC0) contains literal 4.",
            "nonzero_selects": "D11 (1/360)",
            "zero_selects": "D10 (1/3600)",
            "select_va": "0x00B0E1A0",
        },
        "application": {
            "random_value_call_va": "0x00B10D2C",
            "compare_va": "0x00B10D34",
            "skip_branch_va": "0x00B10D38",
            "predicate": "The creator path continues only when Random.value < the selected threshold; equality branches away.",
        },
    }


def main() -> None:
    binary = UNITY.read_bytes()
    unity_hash = sha256(binary)
    if unity_hash != EXPECTED_UNITY_SHA256 or unity_hash != TARGET["unityframework_sha256"]:
        raise ValueError("UnityFramework differs from the pinned 1.368 build 4 target")
    segments = macho_segments(binary)
    checked_words = {}
    for address, expected in INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        checked_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    addday_words = {}
    for address, expected in ADDDAY_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        addday_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    creator_argument_words = {}
    for address, expected in ADDDAY_CREATOR_ARGUMENT_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday creator-argument ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        creator_argument_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    refriend_recruitment_tail_words = {}
    for address, expected in REFRIEND_RECRUITMENT_TAIL_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday refriend-recruitment tail ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        refriend_recruitment_tail_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_creation_words = {}
    for address, expected in ADDDAY_GUEST_CREATION_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday guest-creation ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_creation_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event567_words = {}
    for address, expected in ADDDAY_GUEST_EVENT567_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday event-567 ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_event567_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event_timer_gate_words = {}
    for address, expected in ADDDAY_GUEST_EVENT_TIMER_GATE_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday guest event timer-gate ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_event_timer_gate_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event34_prelude_words = {}
    for address, expected in ADDDAY_EVENT34_PRELUDE_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday event-34 prelude ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_event34_prelude_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event34_post_clearfriends_words = {}
    for address, expected in ADDDAY_EVENT34_POST_CLEARFRIENDS_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday event-34 post-clearfriends ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_event34_post_clearfriends_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event34_nonempty_refriends_words = {}
    for address, expected in ADDDAY_EVENT34_NONEMPTY_REFRIENDS_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday event-34 nonempty-refriends ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_event34_nonempty_refriends_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event34_fallback_scan_words = {}
    for address, expected in ADDDAY_EVENT34_FALLBACK_SCAN_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday event-34 fallback-scan ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:08X}")
        guest_event34_fallback_scan_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event34_dayevent_words = {}
    for address, expected in EVENT34_DAYEVENT_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"root.dayevent event-34 ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_event34_dayevent_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    event34_history_key_evidence = recover_event34_history_key(binary, segments)
    person_clearfriends_words = {}
    for address, expected in PERSON_CLEARFRIENDS_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.clearfriends ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        person_clearfriends_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    person_clearrefriends_words = {}
    for address, expected in PERSON_CLEARREFRIENDS_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.clearrefriends ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        person_clearrefriends_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    person_setfriends_words = {}
    for address, expected in PERSON_SETFRIENDS_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.setfriends ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        person_setfriends_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    person_setfriends0_words = {}
    for address, expected in PERSON_SETFRIENDS0_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.setfriends0 ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        person_setfriends0_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    person_defriends_words = {}
    for address, expected in PERSON_DEFRIENDS_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.defriends ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        person_defriends_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    person_list_relation_words = {}
    for address, expected in PERSON_LIST_RELATION_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"generic List relationship method ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        person_list_relation_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guest_event179_reward_words = {}
    for address, expected in ADDDAY_EVENT179_REWARD_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person.addday event-179 reward ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guest_event179_reward_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    guestevent179_words = {}
    for address, expected in ROOT_GUESTEVENT_179_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"root.guestevent event-179 ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guestevent179_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    guestevent_selector_words = {}
    for address, expected in ROOT_GUESTEVENT_SELECTOR_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"root.guestevent selector ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        guestevent_selector_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    root_creatperson_constructor_words = {}
    for address, expected in ROOT_CREATPERSON_CONSTRUCTOR_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"root.creatperson constructor ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        root_creatperson_constructor_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    person_enemy_list_constructor_words = {}
    for address, expected in PERSON_ENEMY_LIST_CONSTRUCTOR_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"person constructor enemy-list ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        person_enemy_list_constructor_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    root_createquip_reward_words = {}
    for address, expected in ROOT_CREATEQUIP_REWARD_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"root.createquip reward ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        root_createquip_reward_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    event179_table_page = adrp_target(binary, 0x00B0D958, 8)
    event179_table_base = add_target(binary, 0x00B0D95C, 8, event179_table_page)
    event179_table_index = 179 - 0x22
    event179_table_entry = event179_table_base + event179_table_index * 2
    event179_table_word = struct.unpack_from("<H", binary, file_offset_for_va(segments, event179_table_entry, 2))[0]
    event179_handler = 0x00B0D37C + (event179_table_word << 2)
    if event179_table_word != 0x0761 or event179_handler != 0x00B0F100:
        raise ValueError(
            f"person.addday event-179 dispatch changed: table word {event179_table_word:#06x}, handler {event179_handler:#x}"
        )
    scheduled_guest_event_ids = [0, 34, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 65, 66, 67, 179]
    scheduled_guest_event_dispatch = {}
    for event_id in scheduled_guest_event_ids:
        if event_id == 0:
            scheduled_guest_event_dispatch[str(event_id)] = {
                "eventnum": event_id,
                "route": "person.addday rejects eventnum 0 at the earlier eventnum < 1 gate (0x00B0D924-0x00B0D928); the apparent zero case in the out-of-range router at 0x00B0E590 is not reached through normal guest event processing",
                "handler_semantics": "not dispatched for the root.guestevent zero sentinel",
            }
            continue
        switch_index = event_id - 0x22
        if switch_index < 0 or switch_index > 0x91:
            raise ValueError(f"scheduled root.guestevent event {event_id} falls outside the native adday switch range")
        entry_address = event179_table_base + switch_index * 2
        raw_halfword = struct.unpack_from("<H", binary, file_offset_for_va(segments, entry_address, 2))[0]
        handler = 0x00B0D37C + (raw_halfword << 2)
        handler_address = f"0x{handler:08X}"
        scheduled_guest_event_dispatch[str(event_id)] = {
            "eventnum": event_id,
            "switch_index": switch_index,
            "entry_address": f"0x{entry_address:08X}",
            "raw_halfword": f"0x{raw_halfword:04X}",
            "relative_base": "0x00B0D37C",
            "handler": handler_address,
            "handler_semantics": (
                "mapped elsewhere" if event_id in (63, 179) else
                "event-60 expiry transition mapped by native-guest-event60-expiry-analysis.json; text rendering and Unity RNG parity remain unresolved"
                if event_id == 60 else "unresolved"
            ),
        }
    scheduled_guest_event_dispatch_evidence = {
        "method": "person.addday()",
        "target_sha256": unity_hash,
        "listing_sha256": PERSON_DUMP_SHA256,
        "scheduled_event_ids": scheduled_guest_event_ids,
        "switch_bounds_inclusive": [34, 179],
        "table_base": f"0x{event179_table_base:08X}",
        "relative_base": "0x00B0D37C",
        "events": scheduled_guest_event_dispatch,
        "limitations": "This inventories native expiry dispatch destinations, event-34 early-return gates, relationship cleanup, candidate selection, and the queued prompt/callback path. Eventnum 0 is rejected by the earlier timer gate and does not dispatch; events 34 and 60 are modeled for complete inputs, while Unity RNG/dictionary-order parity and exact prompt/history rendering remain unresolved. IDs 63 and 179 are analyzed separately, and other unmapped scheduled guest-event outcomes remain unknown.",
    }
    condition_words = {}
    for address, expected in CONDITION_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"Condition-constructor ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        condition_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    root_raw = ROOT_DUMP.read_bytes()
    root_hash = sha256(root_raw)
    if root_hash != ROOT_DUMP_SHA256:
        raise ValueError("Cpp2IL root.txt listing SHA-256 changed")
    body = method_body(root_raw.decode("utf-8"), "System.Int32 creatlegacy(System.Int32 p0n)")
    root_dayevent_body = method_body(root_raw.decode("utf-8"), "System.Void dayevent()")
    root_guestevent_body = method_body(root_raw.decode("utf-8"), "System.Void guestevent(person p0)")
    root_guestevent179_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(root_guestevent_body, f"0x{address:08X}", token),
            "raw_arm64_word": guestevent179_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ROOT_GUESTEVENT_179_ANCHORS.items()
    }
    root_guestevent_selector_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(root_guestevent_body, f"0x{address:08X}", token),
            "raw_arm64_word": guestevent_selector_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ROOT_GUESTEVENT_SELECTOR_ANCHORS.items()
    }
    root_createquip_body = method_body(
        root_raw.decode("utf-8"), "equip createquip(System.Int32 lv, System.Int32 maker, System.Int32 type0 = -1)"
    )
    root_createquip_reward_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(root_createquip_body, f"0x{address:08X}", token),
            "raw_arm64_word": root_createquip_reward_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ROOT_CREATEQUIP_REWARD_ANCHORS.items()
    }
    anchors = {
        "lgs_flag_load": ("0x00BB8598", "LDRB W9"),
        "first_slot_random_branch": ("0x00BB85A4", "TBNZ X8"),
        "strict_linggen_threshold": ("0x00BB85B4", "B.LE"),
        "c1_condition_write": ("0x00BB85DC", "STR W24"),
        "weapon_slot_four": ("0x00BB8624", "LDR W8"),
        "strict_weapon_threshold": ("0x00BB8648", "B.PL"),
        "equip_type1_scalar": ("0x00BB8694", "LDR W8"),
        "c4_condition_write": ("0x00BB86E8", "STR W9"),
        "legacy_effect_base": ("0x00BB8704", "LDR X8"),
        "effect_index_float_range": ("0x00BB8748", "BL 0x16E6724"),
        "zero_base_retry": ("0x00BB8790", "B.NE"),
        "effect_multiplier_range": ("0x00BB880C", "BL 0x16E6724"),
        "effect_float_multiply": ("0x00BB8820", "FMUL"),
        "effect_truncate": ("0x00BB8824", "FCVTZS"),
        "effect_slot_write": ("0x00BB8844", "STR S0"),
        "dictionary_add": ("0x00BB8868", "BL 0xCC0444"),
        "record_id_write": ("0x00BB886C", "STR W20"),
        "json_append": ("0x00BB88A0", "BL 0xB29F14"),
    }
    disassembly_anchors = {
        name: {"address": address, "instruction": require_instruction(body, address, token)}
        for name, (address, token) in anchors.items()
    }

    person_raw = PERSON_DUMP.read_bytes()
    person_hash = sha256(person_raw)
    if person_hash != PERSON_DUMP_SHA256:
        raise ValueError("Cpp2IL person.txt listing SHA-256 changed")
    person_body = method_body(person_raw.decode("utf-8"), "System.Void addday()")
    eventtime_setter_body = method_body(person_raw.decode("utf-8"), "System.Void set_eventtime(System.Int32 value)")
    person_clearfriends_body = method_body(person_raw.decode("utf-8"), "System.Void clearfriends()")
    person_clearrefriends_body = method_body(person_raw.decode("utf-8"), "System.Void clearrefriends()")
    person_setfriends_body = method_body(person_raw.decode("utf-8"), "System.Void setfriends(System.Int32 id0)")
    person_setfriends0_body = method_body(person_raw.decode("utf-8"), "System.Void setfriends0(System.Int32 id0)")
    person_defriends_body = method_body(person_raw.decode("utf-8"), "System.Void defriends(System.Int32 id0)")
    relationship_write_helpers = {
        "setfriends": person_setfriends_body,
        "setfriends0": person_setfriends0_body,
        "defriends": person_defriends_body,
    }
    partner0_reads = {
        name: [line.strip() for line in body.splitlines() if re.search(r"\+\s*0x164\b", line)]
        for name, body in relationship_write_helpers.items()
    }
    if any(partner0_reads.values()):
        raise ValueError(f"relationship write helper unexpectedly reads _partner0 (+0x164): {partner0_reads}")
    list_raw = LIST_DUMP.read_bytes()
    list_hash = sha256(list_raw)
    if list_hash != LIST_DUMP_SHA256:
        raise ValueError("Cpp2IL List<T>.txt listing SHA-256 changed")
    list_text = list_raw.decode("utf-8")
    list_remove_body = method_body(list_text, "System.Boolean Remove(T item)")
    list_removeat_body = method_body(list_text, "System.Void RemoveAt(System.Int32 index)")
    adday_guest_event_timer_gate_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event_timer_gate_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_GUEST_EVENT_TIMER_GATE_ANCHORS.items()
    }
    adday_guest_event_timer_gate_anchors["set_eventtime_field_store"] = {
        "address": "0x00B402C4",
        "instruction": require_instruction(eventtime_setter_body, "0x00B402C4", "STR W1, [X0 + 0x15C]"),
        "raw_arm64_word": guest_event_timer_gate_words["0x00B402C4"],
    }
    scheduled_guest_event_dispatch_evidence["eventnum_zero_gate"] = {
        "eventtime_field_offset": "0x15C",
        "eventnum_field_offset": "0x160",
        "native_behavior": "For guest records, eventnum is compared with 1 before person.set_eventtime is called. eventnum 0 branches to the common adday return, so the computed eventtime-1 is not stored and no expiry handler runs. For positive eventnum, the timer is stored; a still-positive timer returns, while an expired timer reaches event dispatch.",
        "anchors": adday_guest_event_timer_gate_anchors,
        "raw_arm64_words": guest_event_timer_gate_words,
    }
    event34_prelude_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event34_prelude_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_EVENT34_PRELUDE_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["events"]["34"]["handler_semantics"] = "mapped candidate selection and queued relationship proposal for complete inputs; RNG/order parity and exact text rendering remain unresolved"
    scheduled_guest_event_dispatch_evidence["events"]["34"]["known_early_return_gates"] = {
        "native_behavior": "On event-34 expiry, person.addday returns before relationship cleanup when _level_l < 2, or when tags contains 14. When both gates pass, it calls clearfriends and then clearrefriends before the mapped nonempty-refriends or persons0 candidate route and shared relationship-proposal tail.",
        "person_fields": {"_level_l": "0xD8", "tags": "0xC0"},
        "anchors": event34_prelude_anchors,
        "raw_arm64_words": guest_event34_prelude_words,
    }
    clearfriends_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_clearfriends_body, f"0x{address:08X}", token),
            "raw_arm64_word": person_clearfriends_words[f"0x{address:08X}"],
        }
        for name, (address, token) in PERSON_CLEARFRIENDS_ANCHORS.items()
    }
    defriends_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_defriends_body, f"0x{address:08X}", token),
            "raw_arm64_word": person_defriends_words[f"0x{address:08X}"],
        }
        for name, (address, token) in PERSON_DEFRIENDS_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["person_clearfriends"] = {
        "method": "person.clearfriends()",
        "address": "0x00B46B6C",
        "target_sha256": unity_hash,
        "person_dump_sha256": PERSON_DUMP_SHA256,
        "list_dump_sha256": list_hash,
        "native_behavior": "The loop preserves a friend when candidate.partner0 != -1. Otherwise, candidate._live != true, candidate.id == source.id, and equal get_sex() values take the source friends-list RemoveAt path only. For a live, non-self, different-sex candidate, enemy0 != -1 together with candidate.fami == 7, a candidate ID matching source father or mother, or source.children.Contains(candidate.id) calls source.defriends(candidate.id).",
        "direct_removal": {
            "method": "System.Void RemoveAt(System.Int32 index)",
            "address": "0x00D04938",
            "listing_instruction": require_instruction(list_removeat_body, "0x00D04938", "STP X26, X25"),
            "raw_arm64_word": person_list_relation_words["0x00D04938"],
            "effect": "removes the indexed entry from source.friends without removing candidate.refriends",
        },
        "defriends_removal": {
            "method": "System.Boolean Remove(T item)",
            "address": "0x00D04348",
            "listing_instruction": require_instruction(list_remove_body, "0x00D04348", "STP X26, X25"),
            "raw_arm64_word": person_list_relation_words["0x00D04348"],
            "anchors": defriends_anchors,
            "effect": "person.defriends removes the candidate ID from source.friends and the source ID from candidate.refriends",
        },
        "anchors": clearfriends_anchors,
        "raw_arm64_words": person_clearfriends_words,
        "limitations": "The prototype applies this helper only when source relationship inputs are complete. A friend ID missing from the persons dictionary is left untouched because the native exception path is not modeled.",
    }
    clearrefriends_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_clearrefriends_body, f"0x{address:08X}", token),
            "raw_arm64_word": person_clearrefriends_words[f"0x{address:08X}"],
        }
        for name, (address, token) in PERSON_CLEARREFRIENDS_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["person_clearrefriends"] = {
        "method": "person.clearrefriends()",
        "address": "0x00B46DA0",
        "target_sha256": unity_hash,
        "person_dump_sha256": PERSON_DUMP_SHA256,
        "list_dump_sha256": list_hash,
        "native_behavior": "The loop reads each source.refriends ID and resolves its person record. It preserves the entry only when candidate._live is true and candidate.id differs from source.id; otherwise it removes the current source.refriends index with List<T>.RemoveAt. It does not call defriends or mutate candidate.friends.",
        "direct_removal": {
            "method": "System.Void RemoveAt(System.Int32 index)",
            "address": "0x00D04938",
            "listing_instruction": require_instruction(list_removeat_body, "0x00D04938", "STP X26, X25"),
            "raw_arm64_word": person_list_relation_words["0x00D04938"],
            "effect": "removes one current indexed entry from source.refriends only",
        },
        "anchors": clearrefriends_anchors,
        "raw_arm64_words": person_clearrefriends_words,
        "limitations": "The prototype applies this helper only when source relationship inputs and referenced candidate records are complete. A missing person record is left untouched because the native exception path is not modeled.",
    }
    setfriends_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_setfriends_body, f"0x{address:08X}", token),
            "raw_arm64_word": person_setfriends_words[f"0x{address:08X}"],
        }
        for name, (address, token) in PERSON_SETFRIENDS_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["person_setfriends"] = {
        "method": "person.setfriends(System.Int32 id0)",
        "address": "0x00B402EC",
        "target_sha256": unity_hash,
        "person_dump_sha256": PERSON_DUMP_SHA256,
        "native_behavior": "The helper rejects parent/child relations and source enemy-family pairing (source.enemy0 != -1 and candidate.fami == 7). It adds candidate.id to source.friends only when absent from source.friends and source.enemy, then adds source.id to candidate.refriends only when absent from candidate.refriends and candidate.enemy. Both records are marked changed after a valid candidate record reaches the relation update tail.",
        "anchors": setfriends_anchors,
        "raw_arm64_words": person_setfriends_words,
        "limitations": "This describes the helper's observed list guards and writes; it does not establish that any one caller reaches it or that a broader event handler is fully mapped.",
    }
    setfriends0_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_setfriends0_body, f"0x{address:08X}", token),
            "raw_arm64_word": person_setfriends0_words[f"0x{address:08X}"],
        }
        for name, (address, token) in PERSON_SETFRIENDS0_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["person_setfriends0"] = {
        "method": "person.setfriends0(System.Int32 id0)",
        "address": "0x00B404C8",
        "target_sha256": unity_hash,
        "person_dump_sha256": PERSON_DUMP_SHA256,
        "native_behavior": "If source.friends is nonempty, the helper reads index 0 and calls person.defriends on that ID before calling person.setfriends(id0). Thus replacement is limited to the first existing source friendship; the delegated defriends helper also removes the reciprocal source ID from that old candidate.refriends list.",
        "delegates_to": ["person.defriends(System.Int32 id0)", "person.setfriends(System.Int32 id0)"],
        "partner0_reads": partner0_reads,
        "partner0_read_scope": "Complete hash-pinned Cpp2IL method bodies for setfriends0, delegated defriends, and delegated setfriends contain no +0x164 field load; event 34 does not need this separate field merely to apply the reciprocal setfriends0 writes.",
        "anchors": setfriends0_anchors,
        "raw_arm64_words": person_setfriends0_words,
        "limitations": "This helper mapping explains the callsites used by event 34. Candidate gates, branch selection, and callback effects are mapped separately; exact history rendering and controlled native runtime comparison remain unresolved.",
    }
    scheduled_guest_event_dispatch_evidence["events"]["34"]["known_early_return_gates"]["post_gate_helpers"] = [
        "person_clearfriends", "person_clearrefriends",
    ]
    event34_post_clearfriends_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event34_post_clearfriends_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_EVENT34_POST_CLEARFRIENDS_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["events"]["34"]["post_clearfriends_partial_mapping"] = {
        "native_behavior": "After person.clearfriends and person.clearrefriends, person.addday branches on the resulting refriends count. The nonempty route samples one refriend and either advances a qualifying opposite-sex candidate to the shared parent/partner gates or falls through to the persons0 scan; the empty route enters that scan directly. Successful branches write byte 0x13C on both participants, call person.setfriends0 in both directions, and queue the event34 payload. A later setenemy branch belongs to a separate path in adday.",
        "person_fields": {"refriends": "0x148", "relationship_flag": "0x13C"},
        "method_calls": {
            "clearrefriends": {"address": "0x00B46DA0", "method": "person.clearrefriends()"},
            "setfriends0": {"address": "0x00B404C8", "method": "person.setfriends0(System.Int32 id0)"},
            "setenemy": {"address": "0x00B4066C", "method": "person.setenemy(System.Int32 id0)"},
        },
        "setfriends0_effect": "When either callsite executes, it removes the first existing friends entry (if any) through defriends, then delegates the new ID to setfriends; setfriends applies its kin, enemy-family, friends/enemies, and refriends/enemies list guards. The two mapped success-tail calls update source and candidate reciprocally.",
        "anchors": event34_post_clearfriends_anchors,
        "raw_arm64_words": guest_event34_post_clearfriends_words,
        "limitations": "This pins selected candidate-routing and mutation instructions from UnityFramework and the hash-pinned person.addday Cpp2IL listing. The exact Unity RNG state, dictionary order, exceptional collection paths, UI timing, and native runtime comparison remain unresolved.",
    }
    event34_nonempty_refriends_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event34_nonempty_refriends_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_EVENT34_NONEMPTY_REFRIENDS_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["events"]["34"]["nonempty_refriends_partial_mapping"] = {
        "native_behavior": "After clearfriends and clearrefriends, person.addday checks source.refriends.Count. When nonempty, it draws UnityEngine.Random.Range(0.0f, float32(Count - 0.01f)), truncates the float to an index, and resolves the selected key through dns.persons. The selected person's friends list must contain source.id; otherwise the selected ID is removed from source.refriends and the flow falls through to the persons0 fallback scan. A selected candidate must pass root.checklive, have partner == -1, age >= 15, omit tag 14, and have get_sex() different from the source. Any failed candidate gate falls through to persons0; a passing candidate skips the fallback probability scan and enters the shared father/mother/partner gates before the event-34 success tail.",
        "source_collections": {
            "source.refriends": {"field_offset": "0x148", "selection": "one Unity float-range index; int conversion truncates toward zero"},
            "candidate.friends": {"field_offset": "0x140", "required_entry": "source.id"},
            "dns.persons": {"static_field_offset": "0x30", "role": "selected key-to-person lookup"},
        },
        "method_calls": {
            "unity_random_range": {"address": "0x016E6724", "method": "UnityEngine.Random.Range(System.Single min, System.Single max)"},
            "dictionary_get_item": {"address": "0x00CC027C", "method": "Dictionary<Int32, person>.get_Item(Int32 key)"},
            "list_contains": {"address": "0x00D028EC", "method": "List<Int32>.Contains(Int32 item)"},
            "list_remove": {"address": "0x00D04348", "method": "List<Int32>.Remove(Int32 item)"},
            "root_checklive": {"address": "0x00B727B0", "method": "root.checklive(System.Int32 p0n)"},
            "person_get_sex": {"address": "0x00B3EF28", "method": "person.get_sex()", "body_address": "0x00B3EF28", "field_offset": "0x64", "direct_return": "0x00B3EF78"},
        },
        "candidate_filters": [
            "candidate.friends contains source.id; otherwise candidate.id is removed from source.refriends and the candidate ID is invalidated.",
            "root.checklive(candidateId) returns true.",
            "candidate.partner == -1.",
            "candidate._age >= 15.",
            "candidate.tags does not contain 14.",
            "candidate.get_sex() != source.get_sex(); equal sex codes invalidate the selection and fall through to persons0.",
        ],
        "shared_success_gates": [
            "The opposite-sex candidate enters the shared source/candidate father and mother equality exclusions.",
            "source.partner and candidate.partner must both equal -1.",
            "Passing the shared gates reaches the mapped onevent, setfriends0 and event34 queue-write tail.",
        ],
        "fallback_behavior": "An empty list or any rejected/missing selection reaches the dns.persons0 scan. The fallback route has its own strict Random.value < float32(0.1) draw; the nonempty-refriends route itself has no 0.1 acceptance draw.",
        "anchors": event34_nonempty_refriends_anchors,
        "raw_arm64_words": guest_event34_nonempty_refriends_words,
        "limitations": "The branch and field semantics are pinned to the installed ARM64 build. Unity RNG state and dictionary enumeration parity, original collection exceptions, prompt timing, and controlled native runtime outcomes are unresolved.",
    }
    event34_fallback_scan_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event34_fallback_scan_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_EVENT34_FALLBACK_SCAN_ANCHORS.items()
    }
    event34_dayevent_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(root_dayevent_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event34_dayevent_words[f"0x{address:08X}"],
        }
        for name, (address, token) in EVENT34_DAYEVENT_ANCHORS.items()
    }
    scheduled_guest_event_dispatch_evidence["events"]["34"]["ui_dispatch_partial_mapping"] = {
        "method": "root.dayevent()",
        "entry": "0x00B93298",
        "native_behavior": "When the queue-head String[] begins with event34, root.dayevent parses elements 1 and 2 as candidateId and sourceId. It obtains the eventt340 and eventt342 localization keys and constructs a four-element prompt String[]; it also constructs two three-element Int32[] callback payloads, [35,candidateId,sourceId] and [36,candidateId,sourceId]. The same doevent callback name is supplied for both choices through root.showaskwhitname, after which the queued event is removed with List<T>.RemoveAt(0).",
        "queue_head_key": event34_history_key_evidence["root_dayevent_literals"]["event34"],
        "prompt": {
            "string_array_length": 4,
            "resource_keys": ["eventt340", "eventt342"],
            "localized_candidates": {key: event34_history_key_evidence["localized_resource_candidates"]["keys"][key] for key in ("eventt340", "eventt342")},
            "segments": [
                {
                    "index": 0,
                    "builder": "name + decimal(candidateId)",
                    "display_token": "name{candidateId}",
                    "resolution": "root.showtextwithbt name token; resolves and censors candidate name, then appends the native star when get_onstar() is true",
                    "id_source": "candidateId parsed from queue element 1",
                },
                {
                    "index": 1,
                    "builder": "eventt340 + fami{source.fami} + de",
                    "resolution": "eventt340, dynamically keyed fami resource and de are looked up in the localized help dictionary and concatenated in this order",
                    "id_source": "source person resolved from queue element 2; family ID read at person+0x94",
                },
                {
                    "index": 2,
                    "builder": "info + decimal(sourceId)",
                    "display_token": "info{sourceId}",
                    "resolution": "root.showtextwithbt info token; resolves source namel + namef without censor or star handling",
                    "id_source": "sourceId parsed from queue element 2",
                },
                {
                    "index": 3,
                    "builder": "eventt342",
                    "resolution": "localized help dictionary lookup",
                },
            ],
            "text_template": "name{candidateId} + eventt340 + fami{source.fami} + de + info{sourceId} + eventt342",
            "family_localization_candidates": {
                key: event34_history_key_evidence["localized_resource_candidates"]["keys"][key]
                for key in EVENT34_LOCALIZATION_KEYS if key == "de" or key.startswith("fami")
            },
            "token_resolution_evidence": "research/evidence/native-history-token-resolution-analysis.json#/token_resolvers",
            "text_assembly_status": "All four String[] indices, source/candidate IDs, dynamic family lookup, and display-token resolvers are mapped. Native line wrapping and controlled runtime output comparison are not established.",
        },
        "decision_callbacks": {
            "method": "root.showaskwhitname(System.String[] text, System.String yesfunc, System.Object yeselm, System.String nofunc, System.Object noelm, System.Int32 type)",
            "yes_callback": {"method_name": "doevent", "payload": [35, "candidateId", "sourceId"]},
            "no_callback": {"method_name": "doevent", "payload": [36, "candidateId", "sourceId"]},
            "queue_removal": {"method": "System.Collections.Generic.List<T>.RemoveAt(System.Int32 index)", "index": 0, "address": "0x00D04938"},
            "outcome_mapping_reference": "research/evidence/native-itemtohome-callers-analysis.json#/relationship_outcome_rules/events",
            "outcome_interpretation": "The separate hash-pinned doevent analysis maps event 35 to reciprocal partner/+10 feel effects and event 36 to a -5 feel effect plus root.guestevent. Calling these accept/refuse outcomes is inferred from the prompt and localized candidate text.",
        },
        "anchors": event34_dayevent_anchors,
        "raw_arm64_words": guest_event34_dayevent_words,
        "limitations": "This pins the event34 prompt dispatch and callback payloads. The browser prototype saves and resumes the decision modal and applies the mapped event-35/36 effects for complete inputs; exact prompt rendering, Unity RNG state, Dictionary iteration parity, and controlled native runtime comparison remain unresolved.",
    }
    scheduled_guest_event_dispatch_evidence["events"]["34"]["fallback_scan_partial_mapping"] = {
        "native_behavior": "When the post-cleanup refriends list is empty, person.addday enumerates dns.persons0 as Dictionary<Int32, person>. For each key it resolves the person through dns.persons and calls root.checklive(key). The surviving candidate path checks relative level, source enemy membership, normalized job, partner/friends state, sex, age, tags 14 and 9, then a strict Random.value < float32(0.1) draw. After that draw, same-parent and partnered cases branch to the adday epilogue; the success tail writes onevent=true to both people, calls setfriends0 in both directions, and passes [\"event34\", candidateId, sourceId] to root.addevent.",
        "source_collections": {
            "dns.persons0": {"declared_type": "Dictionary<Int32, person>", "static_field_offset": "0x38", "role": "enumerated candidate keys"},
            "dns.persons": {"declared_type": "Dictionary<Int32, person>", "static_field_offset": "0x30", "role": "candidate key-to-person lookup"},
        },
        "method_calls": {
            "dictionary_get_enumerator": {"address": "0x00CC1724", "method": "Dictionary<Int32, person>.GetEnumerator()"},
            "dictionary_move_next": {"address": "0x00CD65B0", "method": "Dictionary<Int32, person>.Enumerator.MoveNext()"},
            "dns_rejobt": {"address": "0x00B2C9C8", "method": "dns.rejobt(System.Int32 n)"},
            "root_checklive": {"address": "0x00B727B0", "method": "root.checklive(System.Int32 p0n)"},
            "dictionary_get_item": {"address": "0x00CC027C", "method": "Dictionary<Int32, person>.get_Item(Int32 key)"},
            "unity_random_value": {"address": "0x016E6848", "method": "UnityEngine.Random.get_value()"},
            "setfriends0": {"address": "0x00B404C8", "method": "person.setfriends0(System.Int32 id0)"},
            "root_addevent": {"address": "0x00BD5900", "method": "root.addevent(System.String[] temp)"},
        },
        "candidate_filters": [
            "The candidate key resolves through dns.persons and passes root.checklive.",
            "candidate._level_l <= source._level_l; a higher-level candidate returns to the dictionary enumerator.",
            "source.enemy does not contain the candidate key.",
            "dns.rejobt(candidate._job) + 1 <= 3 and is not 2; the accepted normalized values are -1, 0, and 2.",
            "candidate.partner == -1 and candidate.friends.Count == 0.",
            "candidate sex differs from source sex.",
            "candidate._age >= 15.",
            "candidate.tags contains neither 14 nor 9.",
            "UnityEngine.Random.value < float32(0.1); the equality boundary rejects the candidate.",
        ],
        "post_draw_gates": [
            "When source.father is present, an equal candidate.father branches to the adday epilogue.",
            "When source.mother is present, an equal candidate.mother branches to the adday epilogue.",
            "source.partner and candidate.partner must both equal -1; otherwise the path branches to the adday epilogue.",
        ],
        "success_tail": {
            "writes": ["candidate.onevent=true", "source.onevent=true"],
            "calls": ["person.setfriends0(source, candidateId)", "person.setfriends0(candidate, sourceId)"],
            "history": {
                "method": "root.addevent(System.String[] temp)",
                "array_length": 3,
                "payload_order": ["event34", "candidate ID", "source ID"],
                "event_key_resolution": event34_history_key_evidence,
                "limitations": "The history event key is decoded from its raw ARM64 global slot and metadata. Related localized strings are pinned separately, but exact UI/history assembly and later event-35/event-36 callback effects remain outside this mapping.",
            },
        },
        "anchors": event34_fallback_scan_anchors,
        "raw_arm64_words": guest_event34_fallback_scan_words,
        "limitations": "This maps the persons0 fallback scan, event34 payload key, and selected success tail. Together with nonempty_refriends_partial_mapping it covers both candidate-selection routes, which the browser prototype runs for complete inputs. Unity RNG stream, stable dictionary enumeration, and exact UI/history text rendering remain unresolved.",
    }
    for event in scheduled_guest_event_dispatch.values():
        if "handler" in event:
            event["handler_instruction"] = require_instruction(person_body, event["handler"], "")
    adday_event179_reward_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event179_reward_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_EVENT179_REWARD_ANCHORS.items()
    }
    person_anchors = {
        "job_field_load_for_remap": ("0x00B0DB4C", "LDR W21, [X19 + 0x90]"),
        "job_remap_argument": ("0x00B0DB60", "MOV X0, X21"),
        "job_remap_call": ("0x00B0DB68", "BL 0xB2C9C8"),
        "job_remap_result_local": ("0x00B0DB6C", "STUR W0, [X29 - 0xD8]"),
        "threshold_literal_3600": ("0x00B0DDE0", "LDR D10, [X8 + 0x520]"),
        "threshold_literal_360": ("0x00B0DDE8", "LDR D11, [X8 + 0x528]"),
        "threshold_event_probe_receiver": ("0x00B0E170", "LDR X0, [X19 + 0xC0]"),
        "threshold_event_probe": ("0x00B0E188", "BL 0xD028EC"),
        "threshold_branch_select": ("0x00B0E1A0", "FCSEL D8, D11, D10, NE"),
        "random_value": ("0x00B10D2C", "BL 0x16E6848"),
        "random_value_threshold_compare": ("0x00B10D34", "FCMP D8, D0"),
        "random_threshold_compare": ("0x00B10D38", "B.LE"),
        "local_discriminator_compare": ("0x00B10D40", "CMP W8, 0x2"),
        "alternate_person_field_compare": ("0x00B10D48", "LDR W8, [X19 + 0x90]"),
        "alternate_field_branch": ("0x00B10D50", "B.NE"),
        "legacy_sentinel_load": ("0x00B10D54", "LDR W8, [X19 + 0xD0]"),
        "legacy_sentinel_branch": ("0x00B10D5C", "B.EQ 0xB1141C"),
        "legacy_person_id_load": ("0x00B1143C", "LDUR W1, [X19 + 0x28]"),
        "creator_call": ("0x00B11444", "BL 0xBB8440"),
        "person_set_legacy": ("0x00B11458", "BL 0xB40120"),
    }
    addday_anchors = {
        name: {"address": address, "instruction": require_instruction(person_body, address, token)}
        for name, (address, token) in person_anchors.items()
    }
    guest_creation_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            **({"raw_arm64_word": guest_creation_words[f"0x{address:08X}"]}
               if f"0x{address:08X}" in guest_creation_words else {}),
        }
        for name, (address, token) in ADDDAY_GUEST_CREATION_ANCHORS.items()
    }
    guest_event567_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event567_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_GUEST_EVENT567_ANCHORS.items()
    }
    adday_event179_dispatch_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_body, f"0x{address:08X}", token),
            "raw_arm64_word": guest_event567_words[f"0x{address:08X}"],
        }
        for name, (address, token) in ADDDAY_EVENT179_DISPATCH_ANCHORS.items()
    }
    person_history_body = method_body(person_raw.decode("utf-8"), "System.Void addhistory(System.Int32[] list)")
    person_history_anchors = {
        "method_self_and_payload": require_instruction(person_history_body, "0x00B452B8", "MOV X19, X1"),
        "append_person_history": require_instruction(person_history_body, "0x00B453D4", "BL 0xF85760"),
    }
    root_history_body = method_body(root_raw.decode("utf-8"), "System.Void addhistorya(System.Int32[] list)")
    root_history_anchors = {
        "method_self_and_payload": require_instruction(root_history_body, "0x00B72B94", "MOV X20, X1"),
        "append_sect_history": require_instruction(root_history_body, "0x00B72CFC", "BL 0xA548A8"),
    }
    creator_argument_anchors = {
        f"0x{address:08X}": require_instruction(person_body, f"0x{address:08X}", token)
        for address, token in ADDDAY_CREATOR_ARGUMENT_ANCHORS.items()
    }
    person_get_sex_body = method_body(person_raw.decode("utf-8"), "System.Int32 get_sex()")
    get_sex_field_anchor = require_instruction(person_get_sex_body, "0x00B3EF78", "LDR W0, [X19 + 0x64]")
    person_constructor_body = method_body(person_raw.decode("utf-8"), "System.Void .ctor()")
    person_enemy_list_constructor_anchors = {
        name: {
            "address": f"0x{address:08X}",
            "instruction": require_instruction(person_constructor_body, f"0x{address:08X}", token),
            "raw_arm64_word": person_enemy_list_constructor_words[f"0x{address:08X}"],
        }
        for name, (address, token) in PERSON_ENEMY_LIST_CONSTRUCTOR_ANCHORS.items()
    }

    dns_raw = DNS_DUMP.read_bytes()
    dns_hash = sha256(dns_raw)
    if dns_hash != DNS_DUMP_SHA256:
        raise ValueError("Cpp2IL dns.txt listing SHA-256 changed")
    rejobt_body = method_body(dns_raw.decode("utf-8"), "System.Int32 rejobt(System.Int32 n)")
    rejobt_anchor_tokens = {
        "compare_100": ("0x00B2C9C8", "CMP W0, 0x63"),
        "hundred_division_magic": ("0x00B2C9CC", "MOVZ W8, 0x851F"),
        "hundred_division_high_half": ("0x00B2C9D4", "UMADDL X8, X0, X8, X31"),
        "hundred_division_shift": ("0x00B2C9D8", "UBFM X8, X8, 0x25, 0x3F"),
        "ten_division_low_byte": ("0x00B2C9DC", "AND W9, W0, 0xFF"),
        "ten_division_multiply": ("0x00B2C9E4", "MUL W9, W9, W10"),
        "ten_division_shift": ("0x00B2C9E8", "UBFM W9, W9, 0xB, 0x1F"),
        "select_divisor_branch": ("0x00B2C9EC", "CSEL W8, W8, W9, HI"),
        "preserve_small_signed_values": ("0x00B2C9F4", "CSEL W0, W0, W8, LT"),
        "return": ("0x00B2C9F8", "RET"),
    }
    rejobt_anchors = {
        name: {"address": address, "instruction": require_instruction(rejobt_body, address, token)}
        for name, (address, token) in rejobt_anchor_tokens.items()
    }
    person_layout_raw = PERSON_LAYOUT.read_bytes()
    person_layout_hash = sha256(person_layout_raw)
    if person_layout_hash != PERSON_LAYOUT_SHA256:
        raise ValueError("Cpp2IL person.cs field layout SHA-256 changed")
    person_layout_text = person_layout_raw.decode("utf-8")
    for declaration in (
        "public int id; //Field offset: 0x28",
        "public int type1; //Field offset: 0x58",
        "public int par0; //Field offset: 0x5C",
        "public int _sex; //Field offset: 0x64",
        "public int _age; //Field offset: 0x6C",
        "public int _fami; //Field offset: 0x94",
        "public int _linggen; //Field offset: 0x80",
        "public int _job; //Field offset: 0x90",
        "public int _level_l; //Field offset: 0xD8",
        "public List<Int32> flags; //Field offset: 0xE0",
        "public int _level_s; //Field offset: 0xE8",
        "public bool _leave; //Field offset: 0x136",
        "public List<Int32> enemy; //Field offset: 0x150",
        "public bool _guest; //Field offset: 0x158",
        "public int _eventtime; //Field offset: 0x15C",
        "public int eventnum; //Field offset: 0x160",
        "public List<Int32> tags; //Field offset: 0xC0",
        "public bool ispet; //Field offset: 0x78",
    ):
        if declaration not in person_layout_text:
            raise ValueError(f"Cpp2IL person field layout is missing {declaration!r}")

    dns_layout_raw = DNS_LAYOUT.read_bytes()
    dns_layout_hash = sha256(dns_layout_raw)
    if dns_layout_hash != DNS_LAYOUT_SHA256:
        raise ValueError("Cpp2IL dns.cs field layout SHA-256 changed")
    dns_layout_text = dns_layout_raw.decode("utf-8")
    persons_declaration = "public static Dictionary<Int32, person> persons; //Field offset: 0x30"
    if persons_declaration not in dns_layout_text:
        raise ValueError("Cpp2IL dns field layout no longer places persons at +0x30")

    creator_body = method_body(root_raw.decode("utf-8"), "person creatperson(System.Int32 type, System.Int32 level)")
    creator_anchor_tokens = {
        "person_constructor_call": ("0x00B55B30", "BL 0xB4CA48"),
        "type_argument_saved": ("0x00B55A54", "MOV X23, X1"),
        "type_argument_stored_as_person_sex": ("0x00B55B40", "STR W23, [X19 + 0x64]"),
        "persons_static_field_load": ("0x00B55B5C", "LDR X0, [X8 + 0x30]"),
        "dictionary_count_receiver": ("0x00B55B84", "LDR X1, [X8]"),
        "dictionary_count_call": ("0x00B55B88", "BL 0xCBFF0C"),
        "candidate_key_argument": ("0x00B55BB4", "STR W20, [X31]"),
        "contains_key_call": ("0x00B55BBC", "BL 0xCC0DE4"),
        "available_id_branch": ("0x00B55BC0", "TBZ X0, 0x0, 0xB55BD8"),
        "increment_occupied_candidate": ("0x00B55BC4", "ADD W20, W20, 0x1"),
        "person_id_store": ("0x00B55BD8", "STR W20, [X19 + 0x28]"),
    }
    creator_anchors = {
        name: {"address": address, "instruction": require_instruction(creator_body, address, token)}
        for name, (address, token) in creator_anchor_tokens.items()
    }
    creator_anchors["person_constructor_call"]["raw_arm64_word"] = root_creatperson_constructor_words["0x00B55B30"]
    guest_setter_specs = {
        "guest": ("System.Void set_guest(System.Boolean value)", "0x00B402AC", "STRB W1, [X0 + 0x158]"),
        "fami": ("System.Void set_fami(System.Int32 value)", "0x00B3F424", "STR W1, [X0 + 0x94]"),
        "leave": ("System.Void set_leave(System.Boolean value)", "0x00B4027C", "STRB W1, [X0 + 0x136]"),
        "level_l": ("System.Void set_level_l(System.Int32 value)", "0x00B40150", "STR W1, [X0 + 0xD8]"),
        "level_s": ("System.Void set_level_s(System.Int32 value)", "0x00B4021C", "STR W8, [X0 + 0xE8]"),
        "eventtime": ("System.Void set_eventtime(System.Int32 value)", "0x00B402C4", "STR W1, [X0 + 0x15C]"),
        "age": ("System.Void set_age(System.Int32 value)", "0x00B3F384", "STR W1, [X0 + 0x6C]"),
    }
    guest_setter_anchors = {}
    for name, (signature, address, token) in guest_setter_specs.items():
        setter_body = method_body(person_raw.decode("utf-8"), signature)
        guest_setter_anchors[name] = {
            "method": signature,
            "address": address,
            "instruction": require_instruction(setter_body, address, token),
        }

    dictionary_raw = DICTIONARY_DUMP.read_bytes()
    dictionary_hash = sha256(dictionary_raw)
    if dictionary_hash != DICTIONARY_DUMP_SHA256:
        raise ValueError("Cpp2IL Dictionary`2.txt listing SHA-256 changed")
    dictionary_text = dictionary_raw.decode("utf-8")
    count_body = method_body(dictionary_text, "System.Int32 get_Count()")
    count_anchor_tokens = {
        "count": ("0x00CBFF0C", "LDR W8, [X0 + 0x20]"),
        "free_count": ("0x00CBFF10", "LDR W9, [X0 + 0x28]"),
        "live_count": ("0x00CBFF14", "SUB W0, W8, W9"),
        "return": ("0x00CBFF18", "RET"),
    }
    count_anchors = {
        name: {"address": address, "instruction": require_instruction(count_body, address, token)}
        for name, (address, token) in count_anchor_tokens.items()
    }
    contains_body = method_body(dictionary_text, "System.Boolean ContainsKey(TKey key)")
    contains_key_anchor = require_instruction(contains_body, "0x00CC0DE4", "STP X26, X25")
    allocation_words = {}
    for address, expected in PERSON_ID_ALLOCATION_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"Native person-ID allocation ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        allocation_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    loadgame_raw = LOADGAME_DUMP.read_bytes()
    loadgame_hash = sha256(loadgame_raw)
    if loadgame_hash != LOADGAME_DUMP_SHA256:
        raise ValueError("Cpp2IL loadgame state-machine listing SHA-256 changed")
    loadgame_body = method_body(loadgame_raw.decode("utf-8"), "System.Boolean MoveNext()")
    loadgame_anchor_tokens = {
        "loop_key_initial_value": ("0x00C07064", "MOVZ W19, 0x0"),
        "loop_key_increment": ("0x00C07084", "ADD W19, W19, 0x1"),
        "persons_dictionary_load": ("0x00C070A8", "LDR X0, [X8 + 0x30]"),
        "key_probe_argument": ("0x00C070B4", "STUR W19, [X29 - 0x78]"),
        "contains_key_call": ("0x00C070BC", "BL 0xCC0DE4"),
        "existing_key_skips_fallback": ("0x00C070C0", "TBNZ X0, 0x0, 0xC07084"),
        "fallback_person_type": ("0x00C070C8", "MOVZ W1, 0x3"),
        "fallback_person_level": ("0x00C070CC", "MOVZ W2, 0x1"),
        "fallback_creator_call": ("0x00C070D4", "BL 0xB55A30"),
        "fallback_dictionary_add": ("0x00C07114", "BL 0xCC0444"),
        "loop_key_written_to_person_id": ("0x00C07118", "STR W19, [X20 + 0x28]"),
    }
    loadgame_anchors = {
        name: {"address": address, "instruction": require_instruction(loadgame_body, address, token)}
        for name, (address, token) in loadgame_anchor_tokens.items()
    }
    loadgame_words = {}
    for address, expected in LOADGAME_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"root.loadgame ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        loadgame_words[f"0x{address:08X}"] = f"0x{actual:08X}"

    caller_bodies = {
        "person.addday()": person_body,
        "person.leaveevent()": method_body(person_raw.decode("utf-8"), "System.Void leaveevent()"),
        "root.showchampion1()": method_body(root_raw.decode("utf-8"), "System.Void showchampion1()"),
        "root.<loadgame>d__46.MoveNext()": loadgame_body,
    }
    scanned_creator_callers = direct_bl_callers(binary, segments, 0x00B55A30)
    if scanned_creator_callers != sorted(CREATPERSON_DIRECT_CALLS):
        raise ValueError(f"Direct root.creatperson caller set changed: {scanned_creator_callers!r}")
    addday_creator_sites = sorted(
        address for address, (_, caller_name) in CREATPERSON_DIRECT_CALLS.items()
        if caller_name == "person.addday()"
    )
    if sorted(ADDDAY_CREATOR_ARGUMENT_FLOWS) != addday_creator_sites:
        raise ValueError("person.addday creator argument-flow coverage does not match its direct-call set")
    addday_isil_call_indices = [
        int(match.group(1))
        for match in re.finditer(r"^\s*(\d+)\s+Call root\.creatperson, X0, X1, X2$", person_body, re.MULTILINE)
    ]
    if len(addday_isil_call_indices) != len(addday_creator_sites):
        raise ValueError("person.addday ISIL root.creatperson call count changed")
    expected_call_indices = {
        address: context["isil_call_index"]
        for address, context in ADDDAY_CREATION_CALL_CONTEXTS.items()
    }
    expected_call_indices[0x00B20144] = ADDDAY_GUEST_ISIL_CONTEXT["isil_call_index"]
    if [expected_call_indices[address] for address in addday_creator_sites] != addday_isil_call_indices:
        raise ValueError("person.addday ISIL creator call order no longer matches the hash-pinned native caller inventory")
    person_addday_creation_contexts = {}
    for address, context in sorted(ADDDAY_CREATION_CALL_CONTEXTS.items()):
        call_index = context["isil_call_index"]
        raw_gate_anchors = {}
        for raw_address, token in context["raw_gate_anchors"].items():
            address_text = f"0x{raw_address:08X}"
            instruction = require_instruction(person_body, address_text, token)
            offset = file_offset_for_va(segments, raw_address, 4)
            raw_word = struct.unpack_from("<I", binary, offset)[0]
            raw_gate_anchors[address_text] = {
                "instruction": instruction,
                "raw_arm64_word": f"0x{raw_word:08X}",
            }
        site_record = {
            "status": "PARTIAL_HASH_PINNED_ISIL_CONTEXT",
            "isil_creator_call": {
                "index": call_index,
                "instruction": require_isil_instruction(person_body, call_index, "Call root.creatperson"),
            },
            "pre_creation_anchors": {
                str(index): require_isil_instruction(person_body, index, token)
                for index, token in context["pre_creation"].items()
            },
            "post_creation_anchors": {
                str(index): require_isil_instruction(person_body, index, token)
                for index, token in context["post_creation"].items()
            },
            "observed_context": context["observed"],
            "raw_arm64_gate_anchors": raw_gate_anchors,
            "limitations": [
                "This is a local context slice from the hash-pinned Cpp2IL ISIL listing and matching raw ARM64 words, not a complete reconstruction of the site's eligibility predicate or downstream state machine.",
                "Some nearby ISIL operations are marked NotImplemented by Cpp2IL; values behind indirect/static operands, exact caller intent, Unity RNG state, and later event resolution remain open.",
            ],
        }
        if address == 0x00B14344:
            refriend_constant_words = {
                0x00B14118: 0x528D3B88,
                0x00B1411C: 0x72A6C748,
                0x00B14154: 0x529AE148,
                0x00B14158: 0x72B78468,
            }
            for constant_pc, expected_word in refriend_constant_words.items():
                actual_word = struct.unpack_from("<I", binary, file_offset_for_va(segments, constant_pc, 4))[0]
                if actual_word != expected_word:
                    raise ValueError(f"person.addday neighboring refriends constant changed at {constant_pc:#x}")
            refriend_spawn_bits = (
                ((refriend_constant_words[0x00B1411C] >> 5) & 0xFFFF) << 16
                | ((refriend_constant_words[0x00B14118] >> 5) & 0xFFFF)
            )
            refriend_range_adjustment_bits = (
                ((refriend_constant_words[0x00B14158] >> 5) & 0xFFFF) << 16
                | ((refriend_constant_words[0x00B14154] >> 5) & 0xFFFF)
            )
            if refriend_spawn_bits != 0x363A69DC or refriend_range_adjustment_bits != 0xBC23D70A:
                raise ValueError("person.addday neighboring refriends threshold or range adjustment changed")
            if struct.pack("<f", 1 / 360000) != struct.pack("<I", refriend_spawn_bits):
                raise ValueError("person.addday neighboring refriends chance no longer matches float32(1/360000)")
            adrp_pc = 0x00B142AC
            load_pc = 0x00B142B0
            adrp_word = struct.unpack_from("<I", binary, file_offset_for_va(segments, adrp_pc, 4))[0]
            load_word = struct.unpack_from("<I", binary, file_offset_for_va(segments, load_pc, 4))[0]
            if adrp_word != 0xD0007C28 or load_word != 0xFD42A101:
                raise ValueError("person.addday 0xB14344 threshold load instructions changed")
            literal_page = adrp_target(binary, adrp_pc, 8)
            literal_va = literal_page + 0x540
            if literal_page != 0x001A9A000 or literal_va != 0x001A9A540:
                raise ValueError(f"person.addday threshold target changed: page={literal_page:#x}, literal={literal_va:#x}")
            literal_offset = file_offset_for_va(segments, literal_va, 8)
            literal_bytes = binary[literal_offset:literal_offset + 8]
            threshold = struct.unpack("<d", literal_bytes)[0]
            if threshold != 0.8:
                raise ValueError(f"person.addday threshold literal changed: {threshold!r}")
            gate_literal_specs = {
                "tag_10_threshold_d8": {
                    "adrp_pc": 0x00B13A0C, "adrp_word": 0xF0007C28,
                    "load_pc": 0x00B13A10, "load_word": 0xFD429D08,
                    "page_offset": 0x538, "expected_value": 1 / 1800,
                },
                "default_threshold_d10": {
                    "adrp_pc": 0x00B0DDDC, "adrp_word": 0xB0007C68,
                    "load_pc": 0x00B0DDE0, "load_word": 0xFD42910A,
                    "page_offset": 0x520, "expected_value": 1 / 3600,
                },
            }
            gate_literal_evidence = {}
            for name, spec in gate_literal_specs.items():
                actual_adrp = struct.unpack_from(
                    "<I", binary, file_offset_for_va(segments, spec["adrp_pc"], 4)
                )[0]
                actual_load = struct.unpack_from(
                    "<I", binary, file_offset_for_va(segments, spec["load_pc"], 4)
                )[0]
                if actual_adrp != spec["adrp_word"] or actual_load != spec["load_word"]:
                    raise ValueError(f"person.addday {name} literal load instructions changed")
                gate_page_va = adrp_target(binary, spec["adrp_pc"], 8)
                gate_literal_va = gate_page_va + spec["page_offset"]
                gate_literal_offset = file_offset_for_va(segments, gate_literal_va, 8)
                gate_literal_data = binary[gate_literal_offset:gate_literal_offset + 8]
                gate_literal_value = struct.unpack("<d", gate_literal_data)[0]
                if gate_literal_value != spec["expected_value"]:
                    raise ValueError(f"person.addday {name} literal changed: {gate_literal_value!r}")
                gate_literal_evidence[name] = {
                    "value": gate_literal_value,
                    "rational": "1/1800" if name == "tag_10_threshold_d8" else "1/3600",
                    "adrp_va": f"0x{spec['adrp_pc']:08X}",
                    "adrp_raw_arm64_word": f"0x{actual_adrp:08X}",
                    "load_va": f"0x{spec['load_pc']:08X}",
                    "load_raw_arm64_word": f"0x{actual_load:08X}",
                    "decoded_page_va": f"0x{gate_page_va:08X}",
                    "literal_va": f"0x{gate_literal_va:08X}",
                    "literal_bytes_hex": gate_literal_data.hex(),
                }

            d10_definition_sites = []
            destination_write = re.compile(
                r"^(?:LDR|FMOV|FCVT\w*|SCVTF|UCVTF|FCSEL|FADD|FSUB|FMUL|FDIV|FABS|FNEG)\s+(?:[DSQV]10),"
            )
            paired_load_write = re.compile(r"^LDP\s+[DSQV]\d+,\s*[DSQV]10(?:,|\s|$)")
            for line in person_body.splitlines():
                match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.+)$", line)
                if not match:
                    continue
                instruction_pc = int(match.group(1), 16)
                if not 0x00B0DDE0 <= instruction_pc < 0x00B13A14:
                    continue
                instruction = match.group(2).strip()
                if destination_write.match(instruction) or paired_load_write.match(instruction):
                    d10_definition_sites.append(instruction_pc)
            if d10_definition_sites != [0x00B0DDE0]:
                raise ValueError(f"person.addday D10 provenance changed before 0xB13A14: {d10_definition_sites!r}")
            recruitment_flow_words = {
                0x00B10DC4: (0x540013C5, 0x00B1103C),
                0x00B10DCC: (0x35001388, 0x00B1103C),
                0x00B10DD4: (0x5400134B, 0x00B1103C),
                0x00B11060: (0x5401358D, 0x00B13710),
                0x00B11080: (0x37013480, 0x00B13710),
                0x00B110A0: (0x37013380, 0x00B13710),
                0x00B110AC: (0x54013320, 0x00B13710),
                0x00B110C4: (0x54013262, 0x00B13710),
                0x00B13528: (0x54000F4B, 0x00B13710),
                0x00B13728: (0x540015A5, 0x00B139DC),
                0x00B13778: (0x54001325, 0x00B139DC),
                0x00B137B8: (0x5407B7C2, 0x00B22EB0),
                0x00B137C8: (0x540010AA, 0x00B139DC),
                0x00B13A1C: (0x5400012D, 0x00B13A40),
                0x00B13A3C: (0x36004320, 0x00B142A0),
                0x00B1429C: (0x140007EA, 0x00B16244),
                0x00B142B8: (0x54002785, 0x00B147A8),
                0x00B142C8: (0x54002701, 0x00B147A8),
            }

            def decoded_branch_target(pc, word):
                if word & 0xFC000000 == 0x14000000:
                    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)
                if word & 0xFF000010 == 0x54000000:
                    return pc + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)
                if word & 0x7E000000 == 0x34000000:
                    return pc + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)
                if word & 0x7E000000 == 0x36000000:
                    return pc + (sign_extend((word >> 5) & 0x3FFF, 14) << 2)
                raise ValueError(f"person.addday recruitment branch has unsupported opcode at {pc:#x}: {word:#010x}")

            raw_recruitment_flow = {}
            for branch_pc, (expected_word, expected_target) in recruitment_flow_words.items():
                actual_word = struct.unpack_from("<I", binary, file_offset_for_va(segments, branch_pc, 4))[0]
                actual_target = decoded_branch_target(branch_pc, actual_word)
                if actual_word != expected_word or actual_target != expected_target:
                    raise ValueError(
                        f"person.addday recruitment flow changed at {branch_pc:#x}: "
                        f"word={actual_word:#010x}, target={actual_target:#x}"
                    )
                raw_recruitment_flow[f"0x{branch_pc:08X}"] = {
                    "raw_arm64_word": f"0x{actual_word:08X}",
                    "decoded_target_va": f"0x{actual_target:08X}",
                }
            creator_call_pc = 0x00B14344
            creator_call_word = struct.unpack_from(
                "<I", binary, file_offset_for_va(segments, creator_call_pc, 4)
            )[0]
            creator_call_target = branch_target(binary, segments, creator_call_pc)
            if creator_call_word != 0x940105BB or creator_call_target != 0x00B55A30:
                raise ValueError("person.addday 0xB14344 no longer calls root.creatperson at 0xB55A30")
            raw_recruitment_flow[f"0x{creator_call_pc:08X}"] = {
                "raw_arm64_word": f"0x{creator_call_word:08X}",
                "decoded_target_va": f"0x{creator_call_target:08X}",
            }
            site_record["resolved_literal_operands"] = {
                "random_value_threshold": {
                    "type": "Float64",
                    "value": threshold,
                    "strict_predicate": "UnityEngine.Random.value < 0.8; equality skips creation",
                    "comparison_va": "0x00B142B4",
                    "skip_branch_va": "0x00B142B8",
                    "load": {
                        "adrp_va": f"0x{adrp_pc:08X}",
                        "adrp_raw_arm64_word": f"0x{adrp_word:08X}",
                        "decoded_page_va": f"0x{literal_page:08X}",
                        "ldr_va": f"0x{load_pc:08X}",
                        "ldr_raw_arm64_word": f"0x{load_word:08X}",
                        "page_offset": "0x540",
                    },
                    "literal_va": f"0x{literal_va:08X}",
                    "literal_bytes_hex": literal_bytes.hex(),
                    "cpp2il_operand_disagreement": {
                        "listed_page_va": "0x00F86000",
                        "resolution": "The hash-pinned raw ADRP word decodes to page 0x01A9A000; 0x01A9A540 contains the verified 0.8 Float64 literal.",
                    },
                }
            }
            route_instruction_anchors = {
                0x00B10DAC: "BL 0x16E6848",
                0x00B10DB0: "LDR W21, [X19 + 0xD8]",
                0x00B10DB4: "MOVZ W8, 0xA2B4",
                0x00B10DB8: "MOVK W8, 0x39910000",
                0x00B10DBC: "FMOV S1, W8",
                0x00B10DC0: "FCMP S0, S1",
                0x00B10DC4: "B.PL 0xB1103C",
                0x00B10DC8: "LDUR W8, [X29 - 0xD8]",
                0x00B10DCC: "CBNZ W8, 0xB1103C",
                0x00B10DD0: "CMP W21, 0x2",
                0x00B10DD4: "B.LT 0xB1103C",
                0x00B11040: "BL 0x16E6848",
                0x00B11044: "MOVZ W8, 0x1C20",
                0x00B11048: "MADD W8, W21, W8, W8",
                0x00B1104C: "SCVTF D1, W8, 0x1",
                0x00B11050: "FCVT S0, S0",
                0x00B11054: "FMOV D2, 1",
                0x00B11058: "FDIV D1, D2, D1",
                0x00B1105C: "FCMP D1, D0",
                0x00B11060: "B.LE 0xB13710",
                0x00B11064: "LDR X0, [X19 + 0xC0]",
                0x00B11070: "MOVZ W8, 0x4",
                0x00B1107C: "BL 0xD028EC",
                0x00B11080: "TBNZ X0, 0x0, 0xB13710",
                0x00B11084: "LDR X0, [X19 + 0xC0]",
                0x00B11090: "MOVZ W8, 0xC",
                0x00B1109C: "BL 0xD028EC",
                0x00B110A0: "TBNZ X0, 0x0, 0xB13710",
                0x00B110A4: "LDR W8, [X19 + 0x90]",
                0x00B110A8: "CMP W8, 0x1",
                0x00B110AC: "B.EQ 0xB13710",
                0x00B110B0: "MOVZ X0, 0x0",
                0x00B110B4: "BL 0x16E6848",
                0x00B110B8: "LDUR W8, [X29 - 0xD8]",
                0x00B110BC: "ADD W8, W8, 0x1",
                0x00B110C0: "CMP W8, 0x2",
                0x00B110C4: "B.CS 0xB13710",
                0x00B13518: "LDR X8, [X19 + 0x170]",
                0x00B13520: "LDR W8, [X8 + 0x18]",
                0x00B13524: "CMP W8, 0x1",
                0x00B13528: "B.LT 0xB13710",
                0x00B13714: "BL 0x16E6848",
                0x00B13718: "MOVZ W8, 0xA2B4",
                0x00B1371C: "MOVK W8, 0x39110000",
                0x00B13724: "FCMP S0, S1",
                0x00B13728: "B.PL 0xB139DC",
                0x00B13730: "BL 0x16E6848",
                0x00B13734: "FMOV S8, S0",
                0x00B13764: "BL 0xCBFF0C",
                0x00B13768: "SCVTF S0, W0",
                0x00B1376C: "FMOV S1, 10",
                0x00B13770: "FDIV S0, S1, S0",
                0x00B13774: "FCMP S8, S0",
                0x00B13778: "B.PL 0xB139DC",
                0x00B13784: "BL 0xB409B0",
                0x00B137A4: "LDR X8, [X8 + 0x278]",
                0x00B137AC: "LDRSW X9, [X19 + 0xD8]",
                0x00B137B0: "LDR W10, [X8 + 0x18]",
                0x00B137B4: "CMP W9, W10",
                0x00B137B8: "B.CS 0xB22EB0",
                0x00B137C0: "LDR W8, [X8 + 0x20]",
                0x00B137C4: "CMP W21, W8",
                0x00B137C8: "B.GE 0xB139DC",
                0x00B139F4: "BL 0xD028EC",
                0x00B13A00: "BL 0x16E6848",
                0x00B13A08: "CMP W21, 0x0",
                0x00B13A10: "LDR D8, [X8 + 0x538]",
                0x00B13A14: "FCSEL D1, D8, D10, NE",
                0x00B13A18: "FCMP D1, D0",
                0x00B13A1C: "B.LE 0xB13A40",
                0x00B13A2C: "MOVZ W8, 0x13",
                0x00B13A38: "BL 0xD028EC",
                0x00B13A3C: "TBZ X0, 0x0, 0xB142A0",
                0x00B142A4: "BL 0x16E6848",
                0x00B142B4: "FCMP D0, D1",
                0x00B142B8: "B.PL 0xB147A8",
                0x00B142C0: "ORR W8, W8, 0x2",
                0x00B142C8: "B.NE 0xB147A8",
                0x00B142E0: "BL 0x16E6724",
                0x00B14300: "BL 0x16E6848",
                0x00B14344: "BL 0xB55A30",
            }
            route_instruction_evidence = {
                f"0x{pc:08X}": require_instruction(person_body, f"0x{pc:08X}", expected)
                for pc, expected in route_instruction_anchors.items()
            }
            upstream_arm64_word_specs = {
                0x00B10DAC: 0x942F56A7,
                0x00B10DB0: 0xB940DA75,
                0x00B10DB4: 0x52945688,
                0x00B10DB8: 0x72A73228,
                0x00B10DBC: 0x1E270101,
                0x00B10DC0: 0x1E212000,
                0x00B10DC8: 0xB85283A8,
                0x00B10DD0: 0x71000ABF,
                0x00B11040: 0x942F5602,
                0x00B11044: 0x52838408,
                0x00B11048: 0x1B0822A8,
                0x00B1104C: 0x1E42FD01,
                0x00B11050: 0x1E22C000,
                0x00B11054: 0x1E6E1002,
                0x00B11058: 0x1E611841,
                0x00B1105C: 0x1E602020,
                0x00B11064: 0xF9406260,
                0x00B11070: 0x52800088,
                0x00B1107C: 0x9407C61C,
                0x00B11084: 0xF9406260,
                0x00B11090: 0x52800188,
                0x00B1109C: 0x9407C614,
                0x00B110A4: 0xB9409268,
                0x00B110A8: 0x7100051F,
                0x00B110B0: 0xD2800000,
                0x00B110B4: 0x942F55E5,
                0x00B110B8: 0xB85283A8,
                0x00B110BC: 0x11000508,
                0x00B110C0: 0x7100091F,
                0x00B13518: 0xF940BA68,
                0x00B13520: 0xB9401908,
                0x00B13524: 0x7100051F,
                0x00B13714: 0x942F4C4D,
                0x00B13718: 0x52945688,
                0x00B1371C: 0x72A72228,
                0x00B13724: 0x1E212000,
                0x00B13730: 0x942F4C46,
                0x00B13734: 0x1E204008,
                0x00B13764: 0x9406B1EA,
                0x00B13768: 0x1E220000,
                0x00B1376C: 0x1E249001,
                0x00B13770: 0x1E201820,
                0x00B13774: 0x1E202100,
                0x00B13784: 0x9400B48B,
                0x00B137A0: 0xF9405C08,
                0x00B137A4: 0xF9413D08,
                0x00B137AC: 0xB980DA69,
                0x00B137B0: 0xB940190A,
                0x00B137B4: 0x6B0A013F,
                0x00B137C0: 0xB9402108,
                0x00B137C4: 0x6B0802BF,
                0x00B40A04: 0xF9405A60,
                0x00B40A24: 0xB9401808,
                0x00B40A2C: 0x5400032A,
                0x00B40A58: 0xF9400303,
                0x00B40A64: 0x940703B2,
                0x00B40A6C: 0xB9400FE1,
                0x00B40A70: 0xAA1603E0,
                0x00B40A78: 0x9400C74E,
                0x00B40A7C: 0x0B000294,
                0x00B40A80: 0x110006B5,
                0x00B40A84: 0xF9405A60,
                0x00B40A88: 0xB5FFFCE0,
            }
            upstream_arm64_word_evidence = {}
            for instruction_pc, expected_word in upstream_arm64_word_specs.items():
                actual_word = struct.unpack_from(
                    "<I", binary, file_offset_for_va(segments, instruction_pc, 4)
                )[0]
                if actual_word != expected_word:
                    raise ValueError(
                        f"person.addday recruitment upstream ARM64 word changed at {instruction_pc:#x}: "
                        f"{actual_word:#010x}"
                    )
                upstream_arm64_word_evidence[f"0x{instruction_pc:08X}"] = f"0x{actual_word:08X}"
            recruitment_probability_bits = (
                ((upstream_arm64_word_specs[0x00B1371C] >> 5) & 0xFFFF) << 16
                | ((upstream_arm64_word_specs[0x00B13718] >> 5) & 0xFFFF)
            )
            if recruitment_probability_bits != 0x3911A2B4 or struct.pack("<f", 1 / 7200) != struct.pack("<I", recruitment_probability_bits):
                raise ValueError("person.addday 0xB13710 strict 1/7200 gate changed")
            level_scaled_spawn_bits = (
                ((upstream_arm64_word_specs[0x00B10DB8] >> 5) & 0xFFFF) << 16
                | ((upstream_arm64_word_specs[0x00B10DB4] >> 5) & 0xFFFF)
            )
            if level_scaled_spawn_bits != 0x3991A2B4 or struct.pack("<f", 1 / 3600) != struct.pack("<I", level_scaled_spawn_bits):
                raise ValueError("person.addday level-scaled upstream 1/3600 gate changed")
            apprentices_body = method_body(person_raw.decode("utf-8"), "System.Int32 apprenticescount()")
            apprentices_count_anchors = {
                "apprentices_list_load": (0x00B40A04, "LDR X0, [X19 + 0xB0]"),
                "list_count_load": (0x00B40A24, "LDR W8, [X0 + 0x18]"),
                "loop_done": (0x00B40A2C, "B.GE 0xB40A90"),
                "checklive_call": (0x00B40A78, "BL 0xB727B0"),
                "accumulate_live_result": (0x00B40A7C, "ADD W20, W20, W0"),
                "increment_list_index": (0x00B40A80, "ADD W21, W21, 0x1"),
                "repeat_loop": (0x00B40A88, "CBNZ X0, 0xB40A24"),
            }
            apprentices_count_anchor_evidence = {
                name: {
                    "address": f"0x{pc:08X}",
                    "instruction": require_instruction(apprentices_body, f"0x{pc:08X}", token),
                    "raw_arm64_word": upstream_arm64_word_evidence[f"0x{pc:08X}"],
                }
                for name, (pc, token) in apprentices_count_anchors.items()
            }
            site_record["upstream_entry_and_fallback_route"] = {
                "status": "HASH_PINNED_PARTIAL_UPSTREAM_ROUTE",
                "b1103c_entry_gates": {
                    "level_l_load_va": "0x00B10DB0",
                    "level_l_source": "caller._level_l at +0xD8",
                    "random_gate": {
                        "random_value_call_va": "0x00B10DAC",
                        "threshold_float32": struct.unpack("<f", struct.pack("<I", level_scaled_spawn_bits))[0],
                        "threshold_bits": f"0x{level_scaled_spawn_bits:08X}",
                        "predicate": "Random.value >= float32(1/3600) branches to 0x00B1103C",
                        "branch_va": "0x00B10DC4",
                    },
                    "other_entry_edges": [
                        {"address": "0x00B10DCC", "predicate": "dns.rejobt(person._job) saved at local -0xD8 is nonzero"},
                        {"address": "0x00B10DD4", "predicate": "caller._level_l < 2"},
                    ],
                },
                "b13710_known_predecessors": [
                    {"address": "0x00B11060", "predicate": "MADD and SCVTF #1 form the denominator 3600*(caller._level_l+1), then Random.value is compared with its reciprocal; the level source is caller._level_l loaded at 0x00B10DB0"},
                    {"address": "0x00B11080", "predicate": "person.tags.Contains(4) is true"},
                    {"address": "0x00B110A0", "predicate": "person.tags.Contains(12) is true"},
                    {"address": "0x00B110AC", "predicate": "person._job at +0x90 equals 1"},
                    {"address": "0x00B110C4", "predicate": "unsigned (local[-0xD8] + 1) >= 2; an earlier Random.value draw has already been consumed"},
                    {"address": "0x00B13528", "predicate": "person.l1 at +0x170 has Count < 1"},
                ],
                "b13710_to_b139dc_fallback": {
                    "first_gate": {
                        "random_value_call_va": "0x00B13714",
                        "threshold_float32": struct.unpack("<f", struct.pack("<I", recruitment_probability_bits))[0],
                        "threshold_bits": f"0x{recruitment_probability_bits:08X}",
                        "predicate_to_continue": "Random.value < float32(1/7200); equality or greater branches to fallback",
                        "fallback_branch_va": "0x00B13728",
                        "fallback_target": "0x00B139DC",
                    },
                    "second_gate": {
                        "random_value_call_va": "0x00B13730",
                        "saved_sample_register": "S8",
                        "count_call_va": "0x00B13764",
                        "count_method": "System.Collections.Generic.Dictionary`2.get_Count()",
                        "threshold": "float32(10.0f / Dictionary.get_Count())",
                        "predicate_to_continue": "saved Random.value < threshold; equality or greater branches to fallback",
                        "fallback_branch_va": "0x00B13778",
                        "fallback_target": "0x00B139DC",
                    },
                    "live_apprentice_capacity": {
                        "count_call_va": "0x00B13784",
                        "count_method": "person.apprenticescount()",
                        "count_semantics": "iterates person.apprentices and increments only when root.checklive(apprenticeId) returns true",
                        "count_semantics_anchors": apprentices_count_anchor_evidence,
                        "limit_table_access": {
                            "base_load_va": "0x00B137A4",
                            "caller_level_l_load_va": "0x00B137AC",
                            "table_length_load_va": "0x00B137B0",
                            "bounds_branch_va": "0x00B137B8",
                            "entry_load_va": "0x00B137C0",
                            "count_compare_va": "0x00B137C4",
                            "fallback_when_count_at_or_above_limit_branch_va": "0x00B137C8",
                            "fallback_target": "0x00B139DC",
                            "continue_to_creator_when_count_below_limit": "0x00B13844",
                        },
                    },
                },
                "raw_arm64_words": upstream_arm64_word_evidence,
                "branch_targets": raw_recruitment_flow,
                "control_flow_anchor_instructions": route_instruction_evidence,
                "remaining_unknowns": [
                    "The precise product-level role of the level-scaled 1/(3600*(caller._level_l+1)) chance is not established.",
                    "A complete semantic explanation of every earlier adday state transition that can reach the six known 0xB13710 predecessors remains open.",
                    "The B13710 fallback gates are mapped, but Unity RNG stream parity and threshold-table product meaning remain unverified.",
                ],
            }
            site_record["neighboring_refriend_branch_not_creator"] = {
                "status": "SEPARATE_HASH_PINNED_BRANCH",
                "first_gate": {
                    "random_value_call_va": "0x00B14114",
                    "threshold_float32": struct.unpack("<f", struct.pack("<I", refriend_spawn_bits))[0],
                    "rational_source": "float32(1/360000)",
                    "predicate": "UnityEngine.Random.value < threshold; equality skips",
                    "compare_va": "0x00B14124",
                    "skip_branch_va": "0x00B14128",
                },
                "normalized_job_gate": {
                    "source": "dns.rejobt(person._job), saved in local -0xD8",
                    "predicate": "(local[-0xD8] | 2) == 2",
                    "accepted_values": [0, 2],
                    "or_va": "0x00B14130",
                    "compare_va": "0x00B14134",
                    "skip_branch_va": "0x00B14138",
                },
                "candidate_selection": {
                    "source_field": {"name": "person.refriends", "type": "List<Int32>", "offset": "0x148"},
                    "index_range": "Random.Range(0.0f, float32(float32(count) + 1.0f + float32(-0.009999999776482582)))",
                    "range_adjustment_float32": struct.unpack("<f", struct.pack("<I", 0xBC23D70A))[0],
                    "range_result_conversion": "FCVTZS toward zero",
                    "selected_value": "person.refriends[index]",
                    "reciprocal_friend_list": {"name": "candidate.friends", "type": "List<Int32>", "offset": "0x140"},
                    "reciprocal_contains_va": "0x00B14210",
                },
                "candidate_state_gates": {
                    "checklive_call_va": "0x00B14264",
                    "checkguestlive_call_va": "0x00B14294",
                    "terminal_branch": {"address": "0x00B1429C", "target": "0x00B16244"},
                    "creator_entry": "This path does not branch to 0x00B142A0 or the 0x00B14344 creator call.",
                },
                "raw_arm64_words": {
                    **{f"0x{pc:08X}": f"0x{word:08X}" for pc, word in refriend_constant_words.items()},
                    "0x00B14124": "0x1E212000", "0x00B14128": "0x540108E5",
                    "0x00B14130": "0x321F0108", "0x00B14134": "0x7100091F", "0x00B14138": "0x54010861",
                    "0x00B14194": "0x6B08003F", "0x00B14198": "0x5400782A",
                    "0x00B14210": "0x9407B9B7", "0x00B14214": "0x37000140",
                    "0x00B14234": "0x9407C045", "0x00B14238": "0x12800014",
                    "0x00B14264": "0x94017953", "0x00B14268": "0x3700F940",
                    "0x00B14294": "0x94031887", "0x00B14298": "0x3700F7C0",
                },
            }
            site_record["partially_reconstructed_trigger"] = {
                "status": "HASH_PINNED_PARTIAL_ROUTE",
                "call_site": "0x00B14344",
                "entry_branch": {
                    "address": "0x00B13A3C",
                    "instruction": "TBZ X0, 0x0, 0xB142A0",
                    "predicate": "person.tags.Contains(19) returns false",
                    "target": "0x00B142A0",
                },
                "preceding_gate": {
                    "entry": "0x00B139DC",
                    "tag_gate": {
                        "list": "person.tags at +0xC0",
                        "contains_argument": 10,
                        "contains_call_va": "0x00B139F4",
                    },
                    "random_value_call_va": "0x00B13A00",
                "threshold_selection": {
                        "contains_tag_10": "Float64 1/1800 loaded into D8 at 0x00B13A10 from literal 0x001A9A538",
                        "does_not_contain_tag_10": "Float64 1/3600 loaded into D10 at 0x00B0DDE0 from literal 0x001A9A520; this is the only D10 definition found before the 0x00B13A14 use",
                        "select_va": "0x00B13A14",
                        "literal_evidence": gate_literal_evidence,
                        "d10_definition_sites_before_use": [f"0x{pc:08X}" for pc in d10_definition_sites],
                    },
                    "strict_predicate": "Random.value < selected_threshold; equality skips the 0xB142A0 branch",
                    "compare_va": "0x00B13A18",
                    "skip_branch_va": "0x00B13A1C",
                    "remaining_upstream_control_flow_unknown": True,
                },
                "normalized_job_gate": {
                    "source": "dns.rejobt(person._job), saved in local -0xD8",
                    "predicate": "(local[-0xD8] | 2) == 2",
                    "accepted_values": [0, 2],
                    "or_va": "0x00B142C0",
                    "compare_va": "0x00B142C4",
                    "skip_branch_va": "0x00B142C8",
                },
                "second_spawn_gate": {
                    "reference": "resolved_literal_operands.random_value_threshold",
                    "predicate": "UnityEngine.Random.value < 0.8; equality skips",
                    "random_value_call_va": "0x00B142A4",
                    "compare_va": "0x00B142B4",
                    "skip_branch_va": "0x00B142B8",
                },
                "creator_arguments_and_known_initialization": {
                    "family": "truncate(Random.Range(4.0f, 6.99f)); values 4 through 6",
                    "family_range_call_va": "0x00B142E0",
                    "type": "Random.value < 0.5 ? 4 : 3",
                    "type_random_value_call_va": "0x00B14300",
                    "level_argument": "caller._linggen at +0x80",
                    "level_l": "caller._level_l at +0xD8",
                    "live": True,
                    "guest": True,
                    "level_s": 2,
                    "age": "truncate(person.agemax() * 0.6 * Random.Range(0.8f, 1.2f))",
                    "age_max_call_va": "0x00B143F0",
                    "age_random_range_call_va": "0x00B14414",
                },
                "prototype_integration": {
                    "status": "PARTIAL_GAMEPLAY_INTEGRATION",
                    "advanceSeason_entry": "A known B13710 miss at 0xB13728/0xB13778 or a reached apprentice cap at 0xB137C8 continues through createNativeAddayFallbackGuest at 0xB139DC.",
                    "modeled": [
                        "float32 Random.value against Float64 1/1800 when tag 10 is present, otherwise 1/3600; tag 19 excludes the B142A0 entry",
                        "strict Random.value < 0.8 followed by (rejobt(_job) | 2) == 2",
                        "new live guest fields, family 4–6, creator type 3/4, tag 15, level_s 2 and agemax-scaled age",
                        "five optional category-specific createquip attempts with owner -2 and equipped slots",
                        "source enemy relation when source lists are known, event-54 personal/sect payloads, and root.guestevent selector",
                        "guest creation summary in the season-completion UI",
                    ],
                    "remaining": [
                        "the complete earlier adday state machine that decides entry into B13710",
                        "all root.creatperson fields and Unity global RNG parity",
                        "guest-event expiry effects other than the mapped event 63/179 paths",
                        "original installed-app gameplay parity",
                    ],
                },
                "limitations": [
                    "The known 0x00B13710 entry and fallback gates and the D8/D10 chance gates at 0x00B139DC are mapped; semantic explanations for all earlier adday state transitions and the product-level role of the level-scaled chance remain unresolved.",
                    "This creator branch is separate from the 0x00B14114 1/360000 refriends branch recorded as neighboring_refriend_branch_not_creator.",
                    "Complete root.creatperson fields, Unity RNG stream parity, and the full guest-event expiry effects remain open.",
                ],
                "hash_pinned_control_flow_instructions": route_instruction_evidence,
                "raw_arm64_control_flow": raw_recruitment_flow,
            }
            site_record["control_flow_correction"] = {
                "status": "HASH_PINNED_CPP2IL_AND_RAW_ARM64_VERIFIED",
                "unityframework_sha256": sha256(binary),
                "person_dump_sha256": PERSON_DUMP_SHA256,
                "finding": "The 0xB14344 creator path enters at 0xB142A0 through the tag-19 false branch. The neighboring 0xB14114 refriends block's 0xB1429C branch targets 0xB16244 and skips that creator entry.",
                "raw_arm64_control_flow": raw_recruitment_flow,
            }
            site_record["post_creation_continuation"] = {
                "status": "HASH_PINNED_PARTIAL_OUTCOME",
                "optional_equipment": {
                    "attempts": [
                        {
                            "category": category,
                            "random_value_call_va": f"0x{roll_va:08X}",
                            "predicate": "UnityEngine.Random.value < 0.5; equality skips this category",
                            "skip_branch_va": f"0x{skip_va:08X}",
                            "createquip_call_va": f"0x{createquip_va:08X}",
                            "creator_arguments": {
                                "level": "new person._level_l at +0xD8",
                                "maker": -1,
                                "type0": category,
                            },
                            "set_owner_call_va": f"0x{owner_va:08X}",
                            "set_owner_argument": -2,
                            "person_setequip_call_va": f"0x{setequip_va:08X}",
                            "person_setequip_arguments": {
                                "type": category,
                                "id0": "created equip.id at +0x10",
                            },
                        }
                        for category, roll_va, skip_va, createquip_va, owner_va, setequip_va in [
                            (0, 0x00B1445C, 0x00B14468, 0x00B1449C, 0x00B144B4, 0x00B144C8),
                            (1, 0x00B144D0, 0x00B144DC, 0x00B14510, 0x00B14528, 0x00B1453C),
                            (2, 0x00B14544, 0x00B14550, 0x00B14584, 0x00B1459C, 0x00B145B0),
                            (3, 0x00B145B8, 0x00B145C4, 0x00B145F8, 0x00B14610, 0x00B14624),
                            (4, 0x00B1462C, 0x00B14638, 0x00B1466C, 0x00B14684, 0x00B14698),
                        ]
                    ],
                    "creation_method": "root.createquip(System.Int32 lv, System.Int32 maker, System.Int32 type0 = -1)",
                    "ownership_method": "equip.set_owner(System.Int32 value)",
                    "slot_method": "person.setequip(System.Int32 type, System.Int32 id0)",
                },
                "enemy_relation": {
                    "method": "person.setenemy(System.Int32 id0)",
                    "call_va": "0x00B146A8",
                    "receiver": "source person",
                    "argument": "new person.id at +0x28",
                },
                "personal_history": {
                    "method": "person.addhistory(System.Int32[] list)",
                    "call_va": "0x00B14704",
                    "receiver": "source person",
                    "template_selector": 4,
                    "writes": [
                        {"event_id": 54, "array_index": 1, "address": "0x00B146D8"},
                        {"new_person_fami": True, "array_index": 2, "address": "0x00B146E8"},
                        {"new_person_id": True, "array_index": 3, "address": "0x00B146F8"},
                    ],
                },
                "sect_history": {
                    "method": "root.addhistorya(System.Int32[] list)",
                    "call_va": "0x00B14784",
                    "receiver": "root.sect",
                    "template_selector": 4,
                    "writes": [
                        {"event_id": 54, "array_index": 0, "address": "0x00B14744"},
                        {"source_person_id": True, "array_index": 1, "address": "0x00B14754"},
                        {"new_person_fami": True, "array_index": 2, "address": "0x00B14764"},
                        {"new_person_id": True, "array_index": 3, "address": "0x00B14774"},
                    ],
                },
                "guest_event_followup": {
                    "method": "root.guestevent(person p0)",
                    "call_va": "0x00B147A0",
                    "argument": "new person",
                },
                "shared_person_addday_continuation_va": "0x00B0D37C",
                "raw_arm64_words": refriend_recruitment_tail_words,
                "limitations": [
                    "The call/write tail is recovered through root.guestevent, but its eventual event-specific behavior and Unity global random state are not fully reconstructed.",
                    "The new person is generated by root.creatperson; this route-specific report does not claim every creator field or save-side effect is known.",
                ],
            }
        person_addday_creation_contexts[f"0x{address:08X}"] = site_record
    guest_isil_context = {
        "creator_call": {
            "index": ADDDAY_GUEST_ISIL_CONTEXT["isil_call_index"],
            "instruction": require_isil_instruction(
                person_body, ADDDAY_GUEST_ISIL_CONTEXT["isil_call_index"], "Call root.creatperson"
            ),
        },
        "pre_creation_anchors": {
            str(index): require_isil_instruction(person_body, index, token)
            for index, token in ADDDAY_GUEST_ISIL_CONTEXT["pre_creation"].items()
        },
        "post_creation_anchors": {
            str(index): require_isil_instruction(person_body, index, token)
            for index, token in ADDDAY_GUEST_ISIL_CONTEXT["post_creation"].items()
        },
        "source_sha256": person_hash,
    }
    caller_sites = []
    caller_method_sites = {}
    for address, (expected_word, caller_name) in sorted(CREATPERSON_DIRECT_CALLS.items()):
        offset = file_offset_for_va(segments, address, 4)
        actual_word = struct.unpack_from("<I", binary, offset)[0]
        if actual_word != expected_word:
            raise ValueError(f"root.creatperson caller ARM64 word changed at {address:#x}: expected {expected_word:#010x}, got {actual_word:#010x}")
        address_text = f"0x{address:08X}"
        instruction = require_instruction(caller_bodies[caller_name], address_text, "BL 0xB55A30")
        caller_sites.append({"address": address_text, "caller": caller_name, "instruction": instruction,
                             "raw_arm64_word": f"0x{actual_word:08X}"})
        caller_method_sites.setdefault(caller_name, []).append(address_text)
    creator_callers = {
        "coverage": "All direct ARM64 BL instructions to root.creatperson in the file-backed __TEXT segment; indirect/callback references are outside this scan.",
        "total_direct_call_sites": len(caller_sites),
        "call_sites": caller_sites,
        "sites_by_caller": caller_method_sites,
        "person_addday_argument_flows": {
            "coverage": "All nine direct person.addday BL callsites; type and second-argument provenance is checked against the pinned Cpp2IL listing and selected source instructions against raw ARM64.",
            "creator_type_parameter_effect": "root.creatperson saves its X1 type parameter and stores it as person._sex at +0x64. person.get_sex reads that field on its direct-return path.",
            "creator_type_parameter_anchors": {
                "saved_from_x1": creator_anchors["type_argument_saved"],
                "stored_to_person_sex": creator_anchors["type_argument_stored_as_person_sex"],
                "get_sex_direct_read": {
                    "address": "0x00B3EF78",
                    "instruction": get_sex_field_anchor,
                    "raw_arm64_word": creator_argument_words["0x00B3EF78"],
                },
            },
            "person_field_layout_sha256": person_layout_hash,
            "call_sites": {
                f"0x{address:08X}": {
                    "type_argument_register": "X1",
                    "type_argument_source": flow["type_argument"],
                    "second_argument_register": "X2",
                    "second_argument_source": flow["second_argument"],
                    "source_listing_anchors": {
                        f"0x{anchor:08X}": creator_argument_anchors[f"0x{anchor:08X}"]
                        for anchor in flow["anchors"]
                    },
                    "raw_arm64_words": {
                        f"0x{anchor:08X}": creator_argument_words[f"0x{anchor:08X}"]
                        for anchor in flow["anchors"]
                        if f"0x{anchor:08X}" in creator_argument_words
                    },
                }
                for address, flow in sorted(ADDDAY_CREATOR_ARGUMENT_FLOWS.items())
            },
            "site_contexts": {
                "coverage": "All eight non-guest sites now have hash-pinned Cpp2IL ISIL contexts plus matching raw ARM64 words for selected nearby gates and post-creation setters. This does not claim complete trigger or outcome reconstruction.",
                "cpp2il_person_dump_sha256": person_hash,
                "sites": person_addday_creation_contexts,
            },
            "raw_arm64_words": creator_argument_words,
        },
        "person_addday_guest_creation_path": {
            "status": "PARTIALLY_MAPPED_HASH_PINNED_STATIC_PATH",
            "call_site": "0x00B20144",
            "coverage": "One of nine direct person.addday calls. Trigger, creator arguments, post-creation guest fields, type1 payload dispatch, delayed-event marker, eventtime countdown, and the par0-present leave=false setter are checked against the pinned Cpp2IL listing and selected raw ARM64 words.",
            "trigger": {
                "age_field": {"name": "person._age", "offset": "0x6C"},
                "minimum_age_inclusive": 18,
                "random_value_comparison": "UnityEngine.Random.value < float32(0x3649539C)",
                "threshold_float32": struct.unpack("<f", struct.pack("<I", 0x3649539C))[0],
                "comparison_is_strict": True,
            },
            "root_creatperson_arguments": {
                "type": "UnityEngine.Random.value < 0.5 selects 4; otherwise 3",
                "level": 0,
            },
            "non_null_result_initialization": {
                "guest": True,
                "fami": 17,
                "type1": {
                    "expression": "truncate(UnityEngine.Random.Range(0.0f, 8.99f))",
                    "possible_values": list(range(9)),
                },
                "leave": True,
                "level_l": 0,
                "level_s": 0,
            },
            "type1_payload_dispatch": {
                "0-2": 4,
                "3-5": 5,
                "6": 6,
                "7": 7,
                "8": 8,
                "shared_operation": "The selected value is written to Int32[] payload element 1 at +0x2C; the same array is then passed to root.savenewface(System.Int32[]). Each grouped branch retains its observed non-null/length guard.",
            },
            "common_delayed_guest_path": {
                "par0": "creator.id, loaded from +0x28 and stored to newPerson.par0 at +0x5C",
                "flags": "append 30 to newPerson.flags (List<Int32> at +0xE0)",
                "eventtime": "UnityEngine.Random.Range(360, 3600), integer upper bound exclusive",
                "age": "2 + floor(eventtime / 3600), therefore 2 over the observed eventtime range",
                "eventnum": 567,
            },
            "event_567_resolution": {
                "timer": {
                    "guard": "person._guest at +0x158 must be true",
                    "update": "person._eventtime at +0x15C is decremented by 1 and stored",
                    "dispatch_gate": "The event handler runs when the decremented timer is below 1; an initial eventtime of 1 reaches 0 and dispatches.",
                    "eventnum_field": "eventnum at +0x160",
                },
                "source_gate": {
                    "eventnum": 567,
                    "lookup": "dns.persons.ContainsKey(person.par0)",
                    "missing_key": "Branches away before person.set_leave(false)",
                    "present_key": "Calls person.set_leave(false) before checking the source person's live and leave fields.",
                },
                "resolution_branches": {
                    "source_missing": "No leave reset or resolution history; execution branches to the common adday continuation.",
                    "source_dead": "Subtracts 10 from the guest feel and writes event 571 to guest-person and sect histories.",
                    "source_alive_and_left": "Subtracts 10 from the guest feel and writes event 572 to guest-person and sect histories.",
                    "source_alive_and_present": "Writes event 567 with payload [567, guest.type1, guest.id, creator.id] to both creator and guest personal histories and the sect history.",
                    "history_helpers": {
                        "person": {"signature": "person.addhistory(System.Int32[])", "anchors": person_history_anchors},
                        "sect": {"signature": "root.addhistorya(System.Int32[])", "anchors": root_history_anchors},
                    },
                },
                "prototype_coverage": "Guest event timers now follow the native guest gate: positive event IDs decrement once per xun, eventnum 0 remains an inert sentinel and returns before guest adday progress, and other pending events suppress normal guest adday progress. Event-567 histories/rescheduling, event-179 reward/rescheduling, event-63 handling, and all root.guestevent selector choices are modeled when required inputs are known. A hash-pinned person.addday jump-table inventory maps expiry destinations for every emitted event ID; other expiry effects, Unity RNG parity, and unrelated adday effects remain unknown.",
                "anchors": guest_event567_anchors,
                "raw_arm64_words": guest_event567_words,
                "guest_event_followup": {
                    "call_convergence": "The missing-source branch, source-dead branch, and source-left branch converge at 0x00B12C94; the source-present branch also reaches it after event-567 histories. person.addday then resolves the current person and calls root.guestevent at 0x00B12CE8 before returning through 0x00B12CEC.",
                    "call_anchors": {
                        "missing_source_join": {"address": "0x00B10EC8", "instruction": require_instruction(person_body, "0x00B10EC8", "TBZ X0, 0x0, 0xB12C94"), "raw_arm64_word": guest_event567_words["0x00B10EC8"]},
                        "source_dead_join": guest_event567_anchors["source_dead_root_guestevent_join"],
                        "source_left_join": guest_event567_anchors["source_left_root_guestevent_join"],
                        "source_present_call": guest_event567_anchors["source_present_root_guestevent"],
                    },
                    "scheduled_guest_event_dispatch": scheduled_guest_event_dispatch_evidence,
                    "root_guestevent_event_179": {
                        "method": "root.guestevent(person p0)",
                        "entry": "0x00B85B28",
                        "fami_gate": "fami == 7 takes the separate event-63 path; all other families continue to the flag-30/par0 path.",
                        "eligibility": "flags.Contains(30) and root.checklive(person.par0) must both succeed.",
                        "strict_random_gate": "UnityEngine.Random.value < 0.5",
                        "eventtime_range": {"min_inclusive": 360, "max_exclusive": 3600},
                        "eventnum": 179,
                        "anchors": root_guestevent179_anchors,
                        "raw_arm64_words": guestevent179_words,
                        "fallback_limit": "When the flag/live gate or strict 0.5 gate fails, root.guestevent applies the selector below. Event IDs other than 63 and 179 are scheduled exactly but their expiry effects are not yet modeled.",
                        "selector": {
                            "method": "root.guestevent(person p0)",
                            "fami_seven": [
                                {"exclusive_upper": 0.1, "eventnum": 61},
                                {"exclusive_upper": 0.2, "eventnum": 62},
                                {"exclusive_upper": 0.4, "eventnum": 56, "requires_enemy_count_at_least": 1},
                                {"exclusive_upper": 0.6, "eventnum": 57, "requires_enemy_count_at_least": 1},
                                {"exclusive_upper": 0.7, "eventnum": 55},
                                {"exclusive_upper": 0.75, "eventnum": 63},
                                {"exclusive_upper": 0.8, "eventnum": 65},
                                {"exclusive_upper": 0.85, "eventnum": 67},
                                {"lower_inclusive": 0.85, "eventnum": 0},
                            ],
                            "other_families": [
                                {"exclusive_upper": 0.1, "eventnum": 54},
                                {"exclusive_upper": 0.2, "eventnum": 55},
                                {"exclusive_upper": 0.4, "eventnum": 56, "requires_enemy_count_at_least": 1},
                                {"exclusive_upper": 0.6, "eventnum": 57, "requires_enemy_count_at_least": 1},
                                {"exclusive_upper": 0.65, "eventnum": 58},
                                {"exclusive_upper": 0.7, "eventnum": 34},
                                {"exclusive_upper": 0.72, "eventnum": 59},
                                {"exclusive_upper": 0.8, "eventnum": 60},
                                {"exclusive_upper": 0.85, "eventnum": 66},
                                {"exclusive_upper": 0.9, "eventnum": 65},
                                {"lower_inclusive": 0.9, "eventnum": 0},
                            ],
                            "enemy_list": "person field +0x150; a known non-empty list enables event 56/57, a known empty list writes eventNum 0 and still sets the delay, and a null list returns before setting the timer.",
                            "enemy_list_initialization": {
                                "field": {"name": "person.enemy", "type": "List<Int32>", "offset": "0x150"},
                                "root_creatperson_call": creator_anchors["person_constructor_call"],
                                "constructor": {
                                    "method": "person..ctor()",
                                    "entry": "0x00B4CA48",
                                    "initializes_nonnull_list_before_return": True,
                                    "anchors": person_enemy_list_constructor_anchors,
                                    "raw_arm64_words": person_enemy_list_constructor_words,
                                },
                            },
                            "delay": {"min_inclusive": 360, "max_exclusive": 7200, "api": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)"},
                            "random_order": "For fami 7, draw one selector value then the delay unless the enemy-list pointer is null. For other families, draw the flag/live gate value only when flag 30 and a live par0 pass; strict values below 0.5 schedule event 179 and its shorter delay, while all other paths draw a selector value and then the standard delay unless the enemy-list pointer is null.",
                            "anchors": root_guestevent_selector_anchors,
                            "raw_arm64_words": guestevent_selector_words,
                        },
                    },
                    "event_179_dispatch": {
                        "dispatch_table": {
                            "eventnum": 179,
                            "switch_index": event179_table_index,
                            "base_address": f"0x{event179_table_base:08X}",
                            "entry_address": f"0x{event179_table_entry:08X}",
                            "raw_halfword": f"0x{event179_table_word:04X}",
                            "relative_base": "0x00B0D37C",
                            "handler": f"0x{event179_handler:08X}",
                        },
                        "anchors": adday_event179_dispatch_anchors,
                        "raw_arm64_words": {
                            f"0x{address:08X}": guest_event567_words[f"0x{address:08X}"]
                            for address, _token in ADDDAY_EVENT179_DISPATCH_ANCHORS.values()
                        },
                        "expiry_behavior": "On expiry person.addday checks root.checklive(par0); if true, it looks up the source and calls fallin in both directions, then draws one Random.value for equipment level. A value below 0.25 lowers level_l by one, clamped at zero; otherwise the same draw adds one only when it is below 0.5 and level_l is below 6. The adjusted level and -1 maker/type arguments go to root.createquip. The returned equipment owner is set to par0; an empty matching category slot is auto-equipped. Histories are added using sect history templates 5 and 6 and person.addhistory on par0, followed by another root.guestevent call.",
                        "reward_tail": {
                            "level_adjustment": {
                                "random_draws": 1,
                                "decrement_gate": "Random.value < 0.25; level_l decreases by one only when level_l > 0, otherwise stays zero.",
                                "increment_gate": "The same Random.value sample is reused; add one when Random.value < 0.5 and level_l < 6.",
                                "createquip_arguments": "createquip(adjusted level_l, -1, -1).",
                                "anchors": adday_event179_reward_anchors,
                                "raw_arm64_words": guest_event179_reward_words,
                            },
                            "createquip": {
                                "default_category": "type0=-1 selects trunc(Random.Range(0.0f, 4.99f)); createquip samples subtype and native equipment effects/condition data.",
                                "id": "Starts at equipment level × 10000 and increments while equiplist already contains the candidate key.",
                                "field_layout": "Stores category/type1 at equip +0x2C/+0x30, level at +0x50, and maker at +0x3C.",
                                "anchors": root_createquip_reward_anchors,
                                "raw_arm64_words": root_createquip_reward_words,
                            },
                            "ownership_and_slot": "equip.set_owner(par0) assigns the item owner. If person.equip[category] is -1, person.setequip(category, item.id) stores it and invokes the native equipment/legacy effect refresh; an occupied slot keeps the free item owned by par0 without replacing gear.",
                            "histories": {
                                "category_5": "Writes [179, guest.id, guest.par0, equipment.type, equipment.id] to sect history template 5.",
                                "category_6": "Writes the same five values beginning at template payload index 1, adds it to sect history template 6 and calls person.addhistory on par0.",
                            },
                            "tail_call": "After the reward history, resolves the guest person and calls root.guestevent(person) again.",
                            "anchors": adday_event179_reward_anchors,
                            "raw_arm64_words": guest_event179_reward_words,
                        },
                    },
                    "prototype_coverage": "Schedules event 179 only for the verified flags.Contains(30), live par0, and Random.value < 0.5 branch; counts down its native integer delay; applies both fallin calls for explicit known relationship inputs; creates the free equipment gift, sets its owner, auto-equips only into an empty matching slot, records history categories 5 and 6 plus par0 personal history, and re-enters root.guestevent. Unity RNG parity and non-equipment side effects remain unresolved.",
                },
            },
            "person_field_layout_sha256": person_layout_hash,
            "isil_context": guest_isil_context,
            "guest_setter_anchors": guest_setter_anchors,
            "anchors": guest_creation_anchors,
            "raw_arm64_words": guest_creation_words,
            "limitations": [
                "The other eight direct person.addday creator paths have partial hash-pinned Cpp2IL ISIL context snapshots, but their full trigger predicates and downstream outcomes remain unresolved.",
                "This call path does not reproduce all root.creatperson-generated fields or exact Unity RNG state.",
                "The prototype models event-567 timer expiry and the source-present set_leave(false) write; later live/leave, relation, feel, history, and event effects remain unresolved.",
            ],
        },
        "loadgame_missing_person_path": {
            "anchors": loadgame_anchors,
            "raw_arm64_words": loadgame_words,
            "summary": "root.loadgame iterates a W19 integer key, tests dns.persons.ContainsKey, and for a missing key creates person(type=3, level=1), adds it under W19, then writes W19 to person.id. This identifies a missing-entry fallback; it does not identify the source of the loop bound or the initial seeded roster.",
        },
    }

    remap_words = {}
    for address, expected in REJOBT_INSTRUCTIONS.items():
        offset = file_offset_for_va(segments, address, 4)
        actual = struct.unpack_from("<I", binary, offset)[0]
        if actual != expected:
            raise ValueError(f"dns.rejobt ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        remap_words[f"0x{address:08X}"] = f"0x{actual:08X}"
    job_discriminator = {
        "field": {"name": "person._job", "offset": "0x90"},
        "normalizer": {
            "method": "dns.rejobt(System.Int32 n)",
            "entry": "0x00B2C9C8",
            "anchors": rejobt_anchors,
            "raw_arm64_words": remap_words,
            "mapping": "For signed n < 10, return n unchanged; for 10 <= n <= 99, return floor(n/10); for n > 99, return floor(n/100).",
        },
        "local": {
            "stack_offset": "-0xD8",
            "value": "The return value of dns.rejobt(person._job), stored at 0x00B0DB6C and compared later in person.addday.",
        },
        "person_field_layout": {
            "path": str(PERSON_LAYOUT.relative_to(PROJECT)),
            "sha256": person_layout_hash,
            "tags_field": {"name": "person.tags", "type": "List<Int32>", "offset": "0xC0"},
        },
    }
    addday_thresholds = recover_addday_thresholds(binary)

    cond_raw = COND_DUMP.read_bytes()
    cond_hash = sha256(cond_raw)
    if cond_hash != COND_DUMP_SHA256:
        raise ValueError("Cpp2IL cond.txt listing SHA-256 changed")
    cond_ctor = method_body(cond_raw.decode("utf-8"), "System.Void .ctor()")
    cond_ctor_anchors = {
        "c0_array_size": ("0x00B33C6C", "MOVZ W1, 0x2"),
        "c0_default_one": ("0x00B33C84", "MOVZ W8, 0x1"),
        "c0_first_default_store": ("0x00B33C88", "STR W8, [X1 + 0x20]"),
        "c0_array_default_store": ("0x00B33CAC", "STR W8, [X1 + 0x24]"),
        "c1_array_size": ("0x00B33CC0", "MOVZ W1, 0x8"),
        "c1_metadata_handle_load": ("0x00B33CCC", "LDR X1, [X24]"),
        "c1_initialize_array": ("0x00B33CD4", "BL 0xE86EB0"),
        "c2_array_size": ("0x00B33CEC", "MOVZ W1, 0x8"),
        "c2_metadata_handle_load": ("0x00B33CF8", "LDR X1, [X24]"),
        "c2_initialize_array": ("0x00B33D00", "BL 0xE86EB0"),
        "c3_array_size": ("0x00B33D18", "MOVZ W1, 0x9"),
        "c3_metadata_handle_load": ("0x00B33D24", "LDR X1, [X23]"),
        "c3_initialize_array": ("0x00B33D2C", "BL 0xE86EB0"),
        "c4_array_size": ("0x00B33D44", "MOVZ W1, 0x6"),
        "c4_metadata_handle_load": ("0x00B33D50", "LDR X1, [X22]"),
        "c4_initialize_array": ("0x00B33D58", "BL 0xE86EB0"),
    }
    constructor_anchors = {
        name: {"address": address, "instruction": require_instruction(cond_ctor, address, token)}
        for name, (address, token) in cond_ctor_anchors.items()
    }
    condition_data = recover_condition_arrays(binary)

    static_raw = STATIC_DATA.read_bytes()
    static_hash = sha256(static_raw)
    if static_hash != STATIC_DATA_SHA256:
        raise ValueError("recovered-static-game-data.json SHA-256 changed")
    static = json.loads(static_raw)
    records = [record for record in named_records(static) if "typed_values" in record]
    if len(records) != 1:
        raise ValueError(f"Expected one resolved legacyeffectbase record, found {len(records)}")
    base = records[0]
    if base.get("field_rva_sha256") != "097df366efdbafcd66f70152c12fad33f0f48ac87a270956df1a011f57aacc24":
        raise ValueError("legacyeffectbase FieldRVA hash changed")
    if base.get("native_field_offset") != "0x370" or base.get("native_array_length") != len(LEGACY_EFFECT_BASE):
        raise ValueError("legacyeffectbase field offset or length changed")
    if base.get("typed_values") != LEGACY_EFFECT_BASE:
        raise ValueError("legacyeffectbase values differ from the recovered typed values")

    candidates_raw = STATIC_CANDIDATES.read_bytes()
    candidates_hash = sha256(candidates_raw)
    candidates_data = json.loads(candidates_raw)
    candidates_data.pop("date", None)
    stable_candidates_hash = sha256(json.dumps(
        candidates_data, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8"))
    if stable_candidates_hash != STATIC_CANDIDATES_CONTENT_SHA256:
        raise ValueError("native-static-data-candidates.json stable content SHA-256 changed")

    OUTPUT.write_text(json.dumps({
        "target": TARGET,
        "procedure": {
            "name": "root.creatlegacy(System.Int32)",
            "entry": "0x00BB8440",
            "anchors": disassembly_anchors,
            "raw_arm64_words": checked_words,
        },
        "creation_call_path": {
            "caller": "person.addday()",
            "entry": "0x00B0CDA8",
            "anchors": addday_anchors,
            "raw_arm64_words": addday_words,
            "summary": "person.tags (List<Int32> at +0xC0) Contains(4) selects an exact threshold of 1/360 or 1/3600. person.addday first maps person._job through dns.rejobt and stores the result at local -0xD8; the creation branch then draws Random.value and continues only when the sample is strictly below the selected threshold, the normalized job discriminator is 2 or raw person._job is 1, and person._legacy at +0xD0 is -1. At 0xB1143C it loads person.id from +0x28 into the creatlegacy argument register; the creator uses that supplied value as both dictionary key and legacy.id. The result is assigned through person.set_legacy.",
            "legacy_id_input": {
                "field": "person.id",
                "field_offset": "0x28",
                "argument_register": "W1",
                "load_address": "0x00B1143C",
                "creator_address": "0x00B11444",
                "creator_target": "root.creatlegacy(System.Int32)",
                "creator_stores_supplied_argument_as": ["legacy dictionary key", "legacy.id"],
                "field_layout_sha256": person_layout_hash,
            },
            "threshold_selection": addday_thresholds,
            "job_discriminator": job_discriminator,
            "unknowns": [
                "why person.tags.Contains(4) selects the higher probability",
                "full trigger predicates and downstream outcome semantics for the other eight direct person.addday creatperson callsites; hash-pinned ISIL contexts now capture nearby checks and setter calls",
                "the 0x00B14344 route's complete upstream control-flow conditions; its D8/D10 thresholds are verified and its 0x00B142A0 entry is separate from the neighboring 0x00B14114 refriends branch",
                "all generated fields and later event-567 behavior for the partially mapped 0x00B20144 guest path",
                "indirect person-creation references",
            ],
        },
        "person_id_allocation": {
            "method": "root.creatperson(System.Int32 type, System.Int32 level)",
            "entry": "0x00B55A30",
            "anchors": creator_anchors,
            "raw_arm64_words": allocation_words,
            "persons_dictionary": {
                "field": "dns.persons",
                "type": "Dictionary<Int32, person>",
                "dns_static_field_offset": "0x30",
                "dns_layout_sha256": dns_layout_hash,
                "count_method": {
                    "signature": "Dictionary<Int32, person>.get_Count()",
                    "entry": "0x00CBFF0C",
                    "anchors": count_anchors,
                    "count_definition": "live entries = internal count - freeCount",
                },
                "contains_key_method": {
                    "signature": "Dictionary<Int32, person>.ContainsKey(Int32)",
                    "entry": "0x00CC0DE4",
                    "first_instruction": contains_key_anchor,
                },
            },
            "algorithm": "Set candidate to dns.persons.Count; while dns.persons.ContainsKey(candidate), increment candidate by one; store the first unused candidate as person.id at +0x28. This is the first free ID at or above the dictionary count, not max(existing IDs)+1.",
            "scope": "This proves the allocation rule for root.creatperson-created people. It does not identify how seeded people or native save imports obtain their IDs.",
            "direct_callers": creator_callers,
        },
        "condition_constructor": {
            "method": "cond..ctor()",
            "entry": "0x00B33C04",
            "anchors": constructor_anchors,
            "raw_arm64_words": condition_words,
            "metadata_sha256": condition_data["metadata_sha256"],
            "arrays": condition_data["arrays"],
            "defaults": "All c0-c4 constructor values are proven to be 1: c0 is written directly; c1-c4 resolve from the exact FieldInfo handles used by RuntimeHelpers.InitializeArray to FieldRVA blobs whose names match their SHA-256 hashes.",
        },
        "effect_base": {
            "field": "dns.legacyeffectbase",
            "offset": "0x370",
            "length": len(LEGACY_EFFECT_BASE),
            "values": LEGACY_EFFECT_BASE,
            "field_rva_sha256": base["field_rva_sha256"],
        },
        "reconstructed_behavior": {
            "id": "root.creatperson initializes a new person's id from dns.persons.Count and increments until the key is unused; the verified person.addday call site later passes that existing person.id at +0x28 to root.creatlegacy, which uses it for both dictionary key and legacy.id. Seeded-person IDs and native save-import IDs remain unresolved.",
            "condition_arrays": {
                "lengths": [condition_data["arrays"][name]["length"] for name in ("c0", "c1", "c2", "c3", "c4")],
                "values": {name: condition_data["arrays"][name]["values"] for name in ("c0", "c1", "c2", "c3", "c4")},
                "default_values": "Exact constructor values; c1/c2/c3/c4 are proven by hash-matched FieldRVA blobs and c0 by direct stores.",
            },
            "c1": "For each active lgs index, index zero is set to 2 without a draw only when lgs[0] is active; every later active index draws Random.value and is set to 2 only when value > 0.5.",
            "c4": "If equipment slot 4 is occupied, draw Random.value; if value < 0.2, copy the equipped item's type1 scalar into c4[type1] = 2. The product-level meaning of type1 remains unresolved.",
            "effect_index": "Random.Range(0, length - 0.01f), converted to Int32 toward zero; repeat only when the selected base value is zero.",
            "effect_value": "Multiply the selected base value by Random.Range(0.8f, 1.2f), then convert toward zero to Int32 and write only that effect slot.",
            "persistence": "Add the record to the native dictionary, write legacy.id, serialize with JsonUtility.ToJson, and append the JSON to the native list.",
        },
        "inputs": {
            "unityframework_sha256": unity_hash,
            "cpp2il_root": {"path": str(ROOT_DUMP.relative_to(PROJECT)), "sha256": root_hash, "bytes": len(root_raw)},
            "cpp2il_person": {"path": str(PERSON_DUMP.relative_to(PROJECT)), "sha256": person_hash, "bytes": len(person_raw)},
            "cpp2il_dns": {"path": str(DNS_DUMP.relative_to(PROJECT)), "sha256": dns_hash, "bytes": len(dns_raw)},
            "cpp2il_person_layout": {"path": str(PERSON_LAYOUT.relative_to(PROJECT)), "sha256": person_layout_hash, "bytes": len(person_layout_raw)},
            "cpp2il_dns_layout": {"path": str(DNS_LAYOUT.relative_to(PROJECT)), "sha256": dns_layout_hash, "bytes": len(dns_layout_raw)},
            "cpp2il_generic_dictionary": {"path": str(DICTIONARY_DUMP.relative_to(PROJECT)), "sha256": dictionary_hash, "bytes": len(dictionary_raw)},
            "cpp2il_loadgame_state_machine": {"path": str(LOADGAME_DUMP.relative_to(PROJECT)), "sha256": loadgame_hash, "bytes": len(loadgame_raw)},
            "cpp2il_cond": {"path": str(COND_DUMP.relative_to(PROJECT)), "sha256": cond_hash, "bytes": len(cond_raw)},
            "global_metadata": {"path": str(METADATA.relative_to(Path("/Applications/建立门派.app"))), "sha256": condition_data["metadata_sha256"]},
            "recovered_static_data": {"path": str(STATIC_DATA.relative_to(PROJECT)), "sha256": static_hash},
            "static_data_candidates": {
                "path": str(STATIC_CANDIDATES.relative_to(PROJECT)),
                "sha256": candidates_hash,
                "stable_content_sha256": stable_candidates_hash,
                "ignored_volatile_fields": ["date"],
            },
        },
        "unresolved": [
            "native RNG stream/state and generated-name output",
            "seeded-person IDs and the source of root.loadgame's loop bound; full trigger/outcome semantics for eight person.addday creatperson callsites (partial ISIL contexts are recorded); remaining generated fields and later event behavior for the partially mapped 0x00B20144 guest route; whether other legacy-creation call paths exist; and indirect person-creation references",
            "why person.tags.Contains(4) selects the higher probability, other addday trigger branches and record source set",
            "deadfly's eligible-record selection, events 17/18, and heir integration",
            "controlled original-app comparison",
        ],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Verified root.creatlegacy, root.creatperson person-ID allocation and {len(caller_sites)} direct callers, nine person.addday creator argument flows, eight partial ISIL/raw-ARM64 contexts, the 0xB14344 control-flow slice and partial 0xB20144 guest route, legacy caller/conditions, cond.c0-c4 defaults, and dns.legacyeffectbase; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
