#!/usr/bin/env python3
"""Inventory event-text resource candidates for statically known history IDs."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
)
from analyze_native_person_history_formatter import (
    decode_halfword,
    decode_string_literal_handle,
    read_word,
)


PROJECT = Path(__file__).resolve().parents[1]
RESOURCE_ASSET = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/resources.assets")
UNITY_FRAMEWORK = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework"
)
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
PRIVATE_TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
ASSET_INVENTORY = PROJECT / "research/evidence/unity-assets.json"
HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
INFO_HISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
STRING_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt"
HISTORY_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/history.cs"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
MYDICSTRING_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicstring.cs"
OUTPUT_MODULE = PROJECT / "src/native-history-resource-candidates.mjs"
OUTPUT_ANALYSIS = PROJECT / "research/evidence/native-history-text-resources-analysis.json"
TOKEN_RESOLUTION_ANALYSIS = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
PERSON_DEATH_ANALYSIS = PROJECT / "research/evidence/native-person-death-analysis.json"
GUEST_DEPARTURE_ANALYSIS = PROJECT / "research/evidence/native-guest-departure-analysis.json"
PERSON_HISTORY_FORMATTER_ANALYSIS = PROJECT / "research/evidence/native-person-history-formatter-analysis.json"
PARTNER_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-partner-history-analysis.json"
EVENT36_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event36-personal-history-analysis.json"
PERSON_HISTORY_YEAR_ANALYSIS = PROJECT / "research/evidence/native-person-history-year-analysis.json"
NATIVE_TIME_LOOP_ANALYSIS = PROJECT / "research/evidence/native-time-loop-analysis.json"
JOB_ROLE_ANALYSIS = PROJECT / "research/evidence/native-job-role-analysis.json"
LIFESPAN_PILL_ANALYSIS = PROJECT / "research/evidence/native-lifespan-pill-analysis.json"
EXILE_OUTCOME_ANALYSIS = PROJECT / "research/evidence/native-exile-outcome-analysis.json"
SECT_MASTER_HANDOVER_ANALYSIS = PROJECT / "research/evidence/native-sect-master-handover-analysis.json"
ITEMTOHOME_CALLERS_ANALYSIS = PROJECT / "research/evidence/native-itemtohome-callers-analysis.json"
GUEST_EVENT59_ANALYSIS = PROJECT / "research/evidence/native-guest-event59-compensation-analysis.json"
GUEST_EVENT60_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-guest-event60-history-analysis.json"
GUEST_EVENT56_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-guest-event56-history-analysis.json"
NATIVE_LEGACY_CREATION_ANALYSIS = PROJECT / "research/evidence/native-legacy-creation-analysis.json"
PERSON_WEDDING_FAMILY_TAIL_ANALYSIS = PROJECT / "research/evidence/native-person-wedding-family-tail-20261030.md"
EVENT83_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event83-personal-history-analysis.json"
ADDAY_PET_GENERATION_ANALYSIS = PROJECT / "research/evidence/native-adday-pet-generation-analysis.json"
EVENT69_LEAVE_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event69-leave-history-analysis.json"
SECT_EVENTS143_144_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-sect-history-events143-144-analysis.json"
SECT_EVENTS145_146_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-sect-history-events145-146-analysis.json"
SECT_EVENT148_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-sect-history-event148-analysis.json"
CHAMPIONSHIP_CANDIDATE_ANALYSIS = PROJECT / "research/evidence/native-championship-candidate-flow-analysis.json"
EVENT70_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event70-history-analysis.json"
EVENT51_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event51-personal-history-analysis.json"
EVENT53_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event53-personal-history-analysis.json"
EVENT54_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event54-personal-history-analysis.json"
EVENT55_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event55-personal-history-analysis.json"
EVENT56_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event56-personal-history-analysis.json"
EVENT58_PERSONAL_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-event58-personal-history-analysis.json"
ADDAY_PARTNER_FORMATTER_ANALYSIS = PROJECT / "research/evidence/native-adday-partner-history-formatter-analysis.json"
ADDAY_PARTNER_WRITER_ANALYSIS = PROJECT / "research/evidence/native-person-adday-second-lvup-analysis.json"
ADDAY_COMPANION_HISTORY_ANALYSIS = PROJECT / "research/evidence/native-adday-companion-history-analysis.json"
COMBAT_SETTLEMENT_ANALYSIS = PROJECT / "research/evidence/native-combat-settlement-analysis.json"

EXPECTED_HASHES = {
    UNITY_FRAMEWORK: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    RESOURCE_ASSET: "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
    PRIVATE_TEXT_ASSET: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    HISTORY_ISIL: "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc",
    INFO_HISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    STRING_ISIL: "d508ebe55074666171c35f235e903c3247eef44862e97bbfec3dba50bb7cd9a7",
    HISTORY_CS: "a05981ce1e1a8762235f6144ad9186b7d7af2bcdd606f89f74f586e338882721",
    ROOT_CS: "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    MYDICSTRING_CS: "7c3968ff8af6dd874cdd60b6dcecfb83f8b60da344f68deb81e1948e6a2d912e",
    PERSON_DEATH_ANALYSIS: "b35e3084105892a821d74e870f7c6f3fd9ef323673adf133a449ba31a53d36d1",
    GUEST_DEPARTURE_ANALYSIS: "fc0073ccc07cc02fd4bbec6bae7313743692d3ed3940dcd237e9e91394c94bbe",
    PERSON_HISTORY_FORMATTER_ANALYSIS: "d024f287fc328a3211b7ba6a339e2493bee6757e2a8ca66881067c8191f5fd49",
    PARTNER_HISTORY_ANALYSIS: "dcceff2255168de51271b45c11b6d78151b65523691b57ab0db0a3bcc2ce5a26",
    EVENT36_PERSONAL_HISTORY_ANALYSIS: "cbf66609a5807e1871afa46913b68327dcb359843ad7a7ee5303efa1b2ed7629",
    PERSON_HISTORY_YEAR_ANALYSIS: "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029",
    NATIVE_TIME_LOOP_ANALYSIS: "6892b9aa77d3f2ae0465c2e1415ff1ab7c93cc5b6d7fb6d4fd0940b7b64b1925",
    LIFESPAN_PILL_ANALYSIS: "c66eb026b5c6f4c1ca3895604f8bce2bd189b6881791fb80dfa0ea3841c8aa96",
    TOKEN_RESOLUTION_ANALYSIS: "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2",
    EXILE_OUTCOME_ANALYSIS: "bda7e3bbff4855bc77aeb6427a1a48191d150121765cfcc44e6aede69adfbe31",
    SECT_MASTER_HANDOVER_ANALYSIS: "f0a4c47f2e6a461e232f0150ccc6adb7a482e952fab47dfcdf059bd228b9c5f1",
    ITEMTOHOME_CALLERS_ANALYSIS: "c0611d5ea52098468a5c15a669b4ddfe4b32576b264a5f8ad2cc05cef2741e0c",
    CHAMPIONSHIP_CANDIDATE_ANALYSIS: "1d57b15f7b954f8078b4e94f1f3b6bcf180378a7bc510c43d8c650f138fb73e4",
    ADDAY_PARTNER_FORMATTER_ANALYSIS: "232b3ae52bfbf268caae5f83efae4da69941453bec2cb6de6c5155676eb14b6e",
    ADDAY_PARTNER_WRITER_ANALYSIS: "aa97067bf71e75ad152057babae775efdf71ebc8a160ae8e6adef4e740c16186",
    GUEST_EVENT60_HISTORY_ANALYSIS: "88b961e317b5bf5e88ca2954ed04324523adb0900cb08a704679b85d4363dccd",
    GUEST_EVENT56_HISTORY_ANALYSIS: "21946aad34c7394f53a5e3b7789d59593a636e9c507c7e415bf95dd2ff6f5f22",
    EVENT54_PERSONAL_HISTORY_ANALYSIS: "c3f4bef4961ba2b2f53c6c5e324a50edaf172337c2cd7affb41835f6a004cd0f",
    EVENT55_PERSONAL_HISTORY_ANALYSIS: "c10fe8f4f12293774273fb0110cb9a7aec07a7432179a39dff69a5412079d57b",
    EVENT56_PERSONAL_HISTORY_ANALYSIS: "802208406f8a0d1b26ca1c264b8fb036ecc031e0aa3722394fd85c3d23b8287a",
    EVENT58_PERSONAL_HISTORY_ANALYSIS: "f12e70cdfa362f5e2c19103715f110c351f9ab5995a421ceb9bc41280a5a1c1c",
    NATIVE_LEGACY_CREATION_ANALYSIS: "89212ac8848a8234f502f4917474b058579c0e2698cac7c75064038c3de86922",
    PERSON_WEDDING_FAMILY_TAIL_ANALYSIS: "6a2f169eb1995179ac0cd5bbbffa1a81cc1c0d9d0a7a4c1a72cd621dda76edaf",
    EVENT83_PERSONAL_HISTORY_ANALYSIS: "7ee557a5feabb48c5c993ac2886f990270dc76f4315d0d624d6b31f6f1c8ecac",
    ADDAY_COMPANION_HISTORY_ANALYSIS: "02d829fe54a11ffbff1b0baeff97bd65dbc1dc004ca533a9f5119c453417ebb9",
    SECT_EVENTS143_144_HISTORY_ANALYSIS: "8ad602f06b973101f766215b4b7fe6c9eddcceab58cedc26c87b48f1e65b8fa6",
    SECT_EVENTS145_146_HISTORY_ANALYSIS: "c21637e06335b35ca53f8e6e660401830925db3fbf20c8c20b3e41bb9f513149",
    SECT_EVENT148_HISTORY_ANALYSIS: "fd9559c12adfe90103bb8cf1264253adda7abb3ae707a33f7ca0702ced5f35ca",
    EVENT69_LEAVE_HISTORY_ANALYSIS: "b17ca0ea17b6aec6ab42d1d9826291d19005329a877f47d794dede64b84e4f3c",
}
EXPECTED_EVENT69_LEAVE_HISTORY_ANALYSIS_SHA256 = "b17ca0ea17b6aec6ab42d1d9826291d19005329a877f47d794dede64b84e4f3c"
EXPECTED_EVENT70_HISTORY_ANALYSIS_SHA256 = "c0754a4a7c163704158fbca29cfb86e48bef423a330fdf7438d03d1341863f93"
EXPECTED_EVENT51_PERSONAL_HISTORY_ANALYSIS_SHA256 = "0d7d3f8a43276319eb8ef5dbdc0c7a4e6a1fbd584c558eca38c3560840b44d48"
EXPECTED_EVENT53_PERSONAL_HISTORY_ANALYSIS_SHA256 = "8f15136f5531dcc4e2a0759e3ce3e8e35b43c95cccefc9d0e3c2e5d2c546b54e"
EXPECTED_EVENT54_PERSONAL_HISTORY_ANALYSIS_SHA256 = "c3f4bef4961ba2b2f53c6c5e324a50edaf172337c2cd7affb41835f6a004cd0f"
EXPECTED_EVENT55_PERSONAL_HISTORY_ANALYSIS_SHA256 = "c10fe8f4f12293774273fb0110cb9a7aec07a7432179a39dff69a5412079d57b"
EXPECTED_EVENT56_PERSONAL_HISTORY_ANALYSIS_SHA256 = "802208406f8a0d1b26ca1c264b8fb036ecc031e0aa3722394fd85c3d23b8287a"
EXPECTED_EVENT58_PERSONAL_HISTORY_ANALYSIS_SHA256 = "f12e70cdfa362f5e2c19103715f110c351f9ab5995a421ceb9bc41280a5a1c1c"

EVENT_IDS = [1, 2, 7, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 29, 30, 31, 34, 35, 36, 37, 47, 48, 49, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 63, 64, 65, 67, 68, 69, 71, 74, 78, 79, 80, 83, 87, 88, 91, 92, 93, 97, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 117, 118, 119, 121, 122, 123, 125, 138, 139, 142, 143, 144, 145, 146, 147, 148, 179, 563, 565]
EVENT_ID_SOURCES = {
    "1": ["native-combat-settlement-analysis.json"],
    "2": ["native-person-death-analysis.json"],
    "7": ["native-person-death-analysis.json"],
    "14": ["native-championship-candidate-flow-analysis.json"],
    "15": ["native-championship-candidate-flow-analysis.json"],
    "16": ["native-championship-candidate-flow-analysis.json"],
    "17": ["native-person-death-analysis.json"],
    "18": ["native-person-death-analysis.json"],
    "19": ["native-person-death-analysis.json"],
    "20": ["native-person-death-analysis.json"],
    "21": ["native-event21-history-schema-analysis.json", "native-cday-high-realm-lvup-analysis.json"],
    "22": ["native-event21-history-schema-analysis.json", "native-cday-high-realm-lvup-analysis.json"],
    "23": ["native-event21-history-schema-analysis.json", "native-cday-high-realm-lvup-analysis.json"],
    "29": ["native-person-history-formatter-analysis.json", "native-person-history-formatter-disassembly.txt"],
    "30": ["native-person-history-formatter-analysis.json", "native-person-history-formatter-disassembly.txt"],
    "31": ["native-person-history-formatter-analysis.json", "native-person-history-formatter-disassembly.txt"],
    "34": ["native-legacy-creation-analysis.json"],
    "35": ["native-itemtohome-callers-analysis.json", "native-partner-history-analysis.json"],
    "36": ["native-itemtohome-callers-analysis.json", "native-event36-personal-history-analysis.json"],
    "37": [
        "native-itemtohome-callers-analysis.json",
        "native-partner-history-analysis.json",
    ],
    "78": ["native-itemtohome-callers-analysis.json", "native-partner-history-analysis.json"],
    "79": ["native-itemtohome-callers-analysis.json", "native-partner-history-analysis.json"],
    "80": ["native-itemtohome-callers-analysis.json", "native-partner-history-analysis.json"],
    "83": ["native-event83-personal-history-analysis.json"],
    "87": ["native-event71-personal-history-analysis.json"],
    "88": ["native-adday-partner-child-analysis.json"],
    "91": ["native-person-adday-second-lvup-analysis.json"],
    "92": ["native-person-adday-second-lvup-analysis.json"],
    "47": ["native-person-death-analysis.json"],
    "48": ["native-person-death-analysis.json"],
    "49": ["native-person-death-analysis.json"],
    "51": ["native-event51-personal-history-analysis.json"],
    "52": ["native-event51-personal-history-analysis.json"],
    "53": ["native-event53-personal-history-analysis.json"],
    "54": ["native-event54-personal-history-analysis.json"],
    "55": ["native-event55-personal-history-analysis.json"],
    "56": ["native-guest-event56-history-analysis.json", "native-event56-personal-history-analysis.json"],
    "57": ["native-event57-personal-history-analysis.json"],
    "58": ["native-event58-personal-history-analysis.json"],
    "59": ["native-guest-event59-compensation-analysis.json"],
    "60": ["native-guest-event60-expiry-analysis.json", "native-guest-event60-history-analysis.json"],
    "63": ["native-exile-history-analysis.json", "native-guest-departure-analysis.json"],
    "64": ["native-exile-history-analysis.json", "native-guest-departure-analysis.json"],
    "65": ["native-guest-event65-expiry-analysis.json"],
    "68": ["native-exile-history-analysis.json"],
    "69": ["native-event69-leave-history-analysis.json"],
    "70": ["native-event70-history-analysis.json"],
    "71": ["native-event71-personal-history-analysis.json"],
    "74": ["native-person-death-analysis.json"],
    "93": ["native-lifespan-pill-analysis.json"],
    "97": ["native-person-death-analysis.json"],
    "102": ["native-person-history-formatter-analysis.json"],
    "103": ["native-adday-companion-history-analysis.json"],
    "104": ["native-adday-companion-history-analysis.json"],
    "105": ["native-exile-outcome-analysis.json"],
    "106": ["native-exile-outcome-analysis.json"],
    "107": ["native-adday-companion-history-analysis.json"],
    "108": ["native-adday-companion-history-analysis.json"],
    "109": ["native-adday-companion-history-analysis.json"],
    "110": ["native-event110-111-history-analysis.json"],
    "111": ["native-event110-111-history-analysis.json"],
    "112": ["native-event112-pet-transformation-analysis.json"],
    "113": ["native-event81-113-prompt-analysis.json"],
    "114": ["native-event81-113-prompt-analysis.json"],
    "121": ["native-adday-pet-generation-analysis.json"],
    "122": ["native-adday-pet-generation-analysis.json"],
    "123": ["native-adday-pet-generation-analysis.json"],
    "125": ["native-exile-history-analysis.json"],
    "139": ["native-sect-master-handover-analysis.json"],
    "142": ["native-person-wedding-family-tail-20261030.md"],
    "143": ["native-person-wedding-family-tail-20261030.md", "native-sect-history-events143-144-analysis.json"],
    "144": ["native-person-wedding-family-tail-20261030.md", "native-sect-history-events143-144-analysis.json"],
    "145": ["native-sect-history-events145-146-analysis.json"],
    "146": ["native-sect-history-events145-146-analysis.json"],
    "148": ["native-sect-history-event148-analysis.json"],
    "179": ["native-defense-incident-callpaths.txt", "native-social-gift-disassembly.txt"],
    "563": ["native-event119-branch-analysis.json"],
    "565": ["native-event119-branch-analysis.json"],
}
NATIVE_BOOK_WRITTEN_EVENT_ID = 12
NATIVE_BOOK_WRITTEN_BRANCH_BASE = 0x00AD1D1C
NATIVE_BOOK_WRITTEN_BRANCH_TARGET = 0x00AD419C
NATIVE_COMBAT_VICTORY_EVENT_ID = 1
NATIVE_COMBAT_VICTORY_BRANCH_TARGET = 0x00AD512C
NATIVE_COMBAT_VICTORY_TABLE_ENTRY_VA = 0x001A99F42
NATIVE_CHAMPIONSHIP_EVENT15_ID = 15
NATIVE_CHAMPIONSHIP_EVENT15_BRANCH_TARGET = 0x00AD5ABC
NATIVE_CHAMPIONSHIP_GIFT_EVENT_ID = 16
NATIVE_CHAMPIONSHIP_GIFT_BRANCH_TARGET = 0x00AD710C
NATIVE_CHAMPIONSHIP_HISTORY_LITERAL_PINS = {
    "event0": (0x001E6AF30, 9620),
    "event1": (0x001E6AF40, 9622),
    "name": (0x001E6E478, 11325),
    "eventt160": (0x001E6B370, 9756),
    "eventt161": (0x001E6B3A8, 9763),
}
NATIVE_CHAMPIONSHIP_HISTORY_SITES = (
    ("event0", 0x00AD7144, 0x00AD7148, 0x00AD714C, 0x00AD7160),
    ("event1", 0x00AD7188, 0x00AD718C, 0x00AD7190, 0x00AD719C),
    ("name", 0x00AD71E4, 0x00AD71E8, 0x00AD71EC, 0x00AD71F4),
    ("eventt160", 0x00AD7218, 0x00AD721C, 0x00AD7220, 0x00AD722C),
    ("eventt161", 0x00AD728C, 0x00AD7290, 0x00AD7294, 0x00AD72A0),
)
NATIVE_RELATION_DEATH_BRANCHES = {
    47: {
        "target": 0x00AD5728,
        "store_calls": {0: 0x00AD58CC, 1: 0x00AD9B38, 2: 0x00AD9B88, 3: 0x00AD9BC4, 4: 0x00AD9BFC},
        "relation_lookup": {"root_load": 0x00AD5858, "int_to_string": 0x00AD586C, "key_concat": 0x00AD5884,
                             "dictionary_get": 0x00AD589C, "output_store": 0x00AD58AC},
        "source_name_input_index": 3,
        "source_name_anchor": "0x00AD9B08 ADD X0, X24, 0x2C",
        "related_name_input_index": 1,
        "related_name_anchor": "0x00AD9B98 ADD X0, X24, 0x24",
    },
    48: {
        "target": 0x00AD6160,
        "store_calls": {0: 0x00AD9CD4, 1: 0x00AD9D14, 2: 0x00AD9D64, 3: 0x00AD9DA0, 4: 0x00AD9DD8},
        "relation_lookup": {"root_load": 0x00AD6290, "int_to_string": 0x00AD62A4, "key_concat": 0x00AD62BC,
                             "dictionary_get": 0x00AD62D4, "output_store": 0x00AD62E4},
        "source_name_input_index": 3,
        "source_name_anchor": "0x00AD9CE4 ADD X0, X24, 0x2C",
        "related_name_input_index": 1,
        "related_name_anchor": "0x00AD9D74 ADD X0, X24, 0x24",
    },
    49: {
        "target": 0x00AD89D8,
        "store_calls": {0: 0x00ADA0C4, 1: 0x00ADA104, 2: 0x00ADA154, 3: 0x00ADA190, 4: 0x00ADA1C8},
        "relation_lookup": {"root_load": 0x00AD8B08, "int_to_string": 0x00AD8B1C, "key_concat": 0x00AD8B34,
                             "dictionary_get": 0x00AD8B4C, "output_store": 0x00AD8B5C},
        "source_name_input_index": 3,
        "source_name_anchor": "0x00ADA0D4 ADD X0, X24, 0x2C",
        "related_name_input_index": 1,
        "related_name_anchor": "0x00ADA164 ADD X0, X24, 0x24",
    },
}
NATIVE_RELATION_HISTORY_EVENTS_FOR_SECT = {
    47: ("eventt470", "eventt471", "eventt472"),
    48: ("eventt470", "eventt471", "eventt480"),
    49: ("eventt470", "eventt471", "eventt490"),
}
NATIVE_RELATION_DEATH_LITERAL_PINS = {
    "event0": (0x001E6AF30, 9620),
    "event1": (0x001E6AF40, 9622),
    "eventt470": (0x001E6B640, 9846),
    "eventt471": (0x001E6B648, 9847),
    "eventt472": (0x001E6B650, 9848),
    "eventt480": (0x001E6B658, 9849),
    "eventt490": (0x001E6B660, 9850),
    "relation": (0x001E6F418, 11825),
    "name": (0x001E6E478, 11325),
}


def relation_death_key_site(key: str, adrp_pc: int, add_pc: int, load_pc: int,
                            call_pc: int, base_register: int, destination_register: int) -> dict[str, object]:
    slot, literal_index = NATIVE_RELATION_DEATH_LITERAL_PINS[key]
    role = "dynamic-token-prefix" if key in ("relation", "name") else "localized-resource-key"
    return {
        "key": key,
        "role": role,
        "adrp_pc": adrp_pc,
        "add_pc": add_pc,
        "load_pc": load_pc,
        "call_pc": call_pc,
        "base_register": base_register,
        "destination_register": destination_register,
        "slot_va": slot,
        "literal_index": literal_index,
        "expected_call_target": 0x00DF466C if role == "dynamic-token-prefix" else 0x00CC027C,
    }


NATIVE_RELATION_DEATH_LITERAL_SITES = {
    47: (
        relation_death_key_site("event0", 0x00AD578C, 0x00AD5790, 0x00AD5794, 0x00AD57A8, 8, 1),
        relation_death_key_site("event1", 0x00AD57EC, 0x00AD57F0, 0x00AD57F4, 0x00AD5800, 8, 1),
        relation_death_key_site("eventt470", 0x00AD5824, 0x00AD5828, 0x00AD582C, 0x00AD5838, 8, 1),
        relation_death_key_site("relation", 0x00AD5874, 0x00AD5878, 0x00AD587C, 0x00AD5884, 8, 0),
        relation_death_key_site("name", 0x00AD9B18, 0x00AD9B1C, 0x00AD9B20, 0x00AD9B28, 19, 0),
        relation_death_key_site("eventt471", 0x00AD9B5C, 0x00AD9B60, 0x00AD9B64, 0x00AD9B78, 8, 1),
        relation_death_key_site("eventt472", 0x00AD9BD8, 0x00AD9BDC, 0x00AD9BE0, 0x00AD9BEC, 8, 1),
    ),
    48: (
        relation_death_key_site("event0", 0x00AD61C4, 0x00AD61C8, 0x00AD61CC, 0x00AD61E0, 8, 1),
        relation_death_key_site("event1", 0x00AD6224, 0x00AD6228, 0x00AD622C, 0x00AD6238, 8, 1),
        relation_death_key_site("eventt470", 0x00AD625C, 0x00AD6260, 0x00AD6264, 0x00AD6270, 8, 1),
        relation_death_key_site("relation", 0x00AD62AC, 0x00AD62B0, 0x00AD62B4, 0x00AD62BC, 8, 0),
        relation_death_key_site("name", 0x00AD9CF4, 0x00AD9CF8, 0x00AD9CFC, 0x00AD9D04, 19, 0),
        relation_death_key_site("eventt471", 0x00AD9D38, 0x00AD9D3C, 0x00AD9D40, 0x00AD9D54, 8, 1),
        relation_death_key_site("eventt480", 0x00AD9DB4, 0x00AD9DB8, 0x00AD9DBC, 0x00AD9DC8, 8, 1),
    ),
    49: (
        relation_death_key_site("event0", 0x00AD8A3C, 0x00AD8A40, 0x00AD8A44, 0x00AD8A58, 8, 1),
        relation_death_key_site("event1", 0x00AD8A9C, 0x00AD8AA0, 0x00AD8AA4, 0x00AD8AB0, 8, 1),
        relation_death_key_site("eventt470", 0x00AD8AD4, 0x00AD8AD8, 0x00AD8ADC, 0x00AD8AE8, 8, 1),
        relation_death_key_site("relation", 0x00AD8B24, 0x00AD8B28, 0x00AD8B2C, 0x00AD8B34, 8, 0),
        relation_death_key_site("name", 0x00ADA0E4, 0x00ADA0E8, 0x00ADA0EC, 0x00ADA0F4, 19, 0),
        relation_death_key_site("eventt471", 0x00ADA128, 0x00ADA12C, 0x00ADA130, 0x00ADA144, 8, 1),
        relation_death_key_site("eventt490", 0x00ADA1A4, 0x00ADA1A8, 0x00ADA1AC, 0x00ADA1B8, 8, 1),
    ),
}

NATIVE_GUEST_HISTORY_LITERAL_PINS = {
    "event0": (0x001E6AF30, 9620),
    "event1": (0x001E6AF40, 9622),
    "eventt630": (0x001E6B7A0, 9890),
    "info": (0x001E6CF80, 10654),
    "eventt631": (0x001E6B7A8, 9891),
    "name": (0x001E6E478, 11325),
    "eventt632": (0x001E6B7B0, 9892),
    "eventt640": (0x001E6B7B8, 9893),
    "eventt641": (0x001E6B7C0, 9894),
}


def guest_history_key_site(key: str, adrp_pc: int, add_pc: int, load_pc: int,
                           call_pc: int, base_register: int = 8) -> dict[str, object]:
    slot, literal_index = NATIVE_GUEST_HISTORY_LITERAL_PINS[key]
    role = "dynamic-token-prefix" if key in ("info", "name") else "localized-resource-key"
    return {
        "key": key,
        "role": role,
        "adrp_pc": adrp_pc,
        "add_pc": add_pc,
        "load_pc": load_pc,
        "call_pc": call_pc,
        "base_register": base_register,
        "destination_register": 0 if role == "dynamic-token-prefix" else 1,
        "slot_va": slot,
        "literal_index": literal_index,
        "expected_call_target": 0x00DF466C if role == "dynamic-token-prefix" else 0x00CC027C,
    }


NATIVE_GUEST_HISTORY_BRANCHES = {
    63: {
        "target": 0x00AD8B84,
        "allocation_call": 0x00AD8B98,
        "array_length": 5,
        "store_calls": {0: 0x00AD8C70, 1: 0x00AD8CB4, 2: 0x00AD8CEC, 3: 0x00AD8D34, 4: 0x00AD8D70},
        "concat_call": 0x00AD8C5C,
        "concat_anchors": (
            "0x00AD8C48 LDR X3, [X31 + 0x28]",
            "0x00AD8C4C MOV X0, X21",
            "0x00AD8C50 MOV X1, X22",
            "0x00AD8C54 MOV X2, X23",
            "0x00AD8C58 MOVZ X4, 0x0",
        ),
        "info_input_index": 1,
        "info_index_anchor": "0x00AD8C84 ADD X0, X8, 0x24",
        "name_input_index": 2,
        "name_index_anchor": "0x00AD8D00 ADD X0, X8, 0x28",
        "keys": (
            guest_history_key_site("event0", 0x00AD8BC0, 0x00AD8BC4, 0x00AD8BC8, 0x00AD8BDC),
            guest_history_key_site("event1", 0x00AD8C04, 0x00AD8C08, 0x00AD8C0C, 0x00AD8C18),
            guest_history_key_site("eventt630", 0x00AD8C30, 0x00AD8C34, 0x00AD8C38, 0x00AD8C44),
            guest_history_key_site("info", 0x00AD8C94, 0x00AD8C98, 0x00AD8C9C, 0x00AD8CA4),
            guest_history_key_site("eventt631", 0x00AD8CC8, 0x00AD8CCC, 0x00AD8CD0, 0x00AD8CDC),
            guest_history_key_site("name", 0x00AD8D14, 0x00AD8D18, 0x00AD8D1C, 0x00AD8D24),
            guest_history_key_site("eventt632", 0x00AD8D48, 0x00AD8D4C, 0x00AD8D50, 0x00AD8D5C),
        ),
    },
    64: {
        "target": 0x00AD8FC4,
        "allocation_call": 0x00AD8FD8,
        "array_length": 7,
        "store_calls": {0: 0x00AD90B0, 1: 0x00AD90F4, 2: 0x00AD912C, 3: 0x00AD9170, 4: 0x00AD91A8, 5: 0x00AD91E8, 6: 0x00AD9220},
        "concat_call": 0x00AD909C,
        "concat_anchors": (
            "0x00AD9088 LDR X3, [X31 + 0x28]",
            "0x00AD908C MOV X0, X21",
            "0x00AD9090 MOV X1, X22",
            "0x00AD9094 MOV X2, X23",
            "0x00AD9098 MOVZ X4, 0x0",
        ),
        "info_input_index": 1,
        "info_index_anchor": "0x00AD90C4 ADD X0, X8, 0x24",
        "name_input_index": 2,
        "name_index_anchor": "0x00AD9140 ADD X0, X8, 0x28",
        "keys": (
            guest_history_key_site("event0", 0x00AD9000, 0x00AD9004, 0x00AD9008, 0x00AD901C),
            guest_history_key_site("event1", 0x00AD9044, 0x00AD9048, 0x00AD904C, 0x00AD9058),
            guest_history_key_site("eventt630", 0x00AD9070, 0x00AD9074, 0x00AD9078, 0x00AD9084),
            guest_history_key_site("info", 0x00AD90D4, 0x00AD90D8, 0x00AD90DC, 0x00AD90E4),
            guest_history_key_site("eventt631", 0x00AD9108, 0x00AD910C, 0x00AD9110, 0x00AD911C),
            guest_history_key_site("name", 0x00AD9150, 0x00AD9154, 0x00AD9158, 0x00AD9160, 19),
            guest_history_key_site("eventt640", 0x00AD9184, 0x00AD9188, 0x00AD918C, 0x00AD9198),
            guest_history_key_site("eventt641", 0x00AD91FC, 0x00AD9200, 0x00AD9204, 0x00AD9210),
        ),
    },
}

NATIVE_BOOK_WRITTEN_KEYS = (
    {"key": "event0", "adrp_pc": 0x00AD41D4, "add_pc": 0x00AD41D8, "load_pc": 0x00AD41DC, "slot": 0x01E6AF30, "literal_index": 9620, "role": "localized-text"},
    {"key": "event1", "adrp_pc": 0x00AD4218, "add_pc": 0x00AD421C, "load_pc": 0x00AD4220, "slot": 0x01E6AF40, "literal_index": 9622, "role": "localized-text"},
    {"key": "name", "adrp_pc": 0x00AD4274, "add_pc": 0x00AD4278, "load_pc": 0x00AD427C, "slot": 0x01E6E478, "literal_index": 11325, "role": "dynamic-reference-token-prefix"},
    {"key": "w1re", "adrp_pc": 0x00AD42A8, "add_pc": 0x00AD42AC, "load_pc": 0x00AD42B0, "slot": 0x01E71828, "literal_index": 12979, "role": "localized-text"},
    {"key": "book", "adrp_pc": 0x00AD42EC, "add_pc": 0x00AD42F0, "load_pc": 0x00AD42F4, "slot": 0x01E69330, "literal_index": 8724, "role": "dynamic-reference-token-prefix"},
)
NATIVE_BOOK_WRITTEN_WORDS = {
    0x00AD1D04: 0x90007E49,
    0x00AD1D08: 0x913D0129,
    0x00AD419C: 0x90009B08,
    0x00AD41A0: 0x91094108,
    0x00AD41A4: 0xF9400100,
    0x00AD41A8: 0x52800081,
    0x00AD41AC: 0x97FE0206,
    0x00AD41D4: 0xD0009CA8,
    0x00AD41D8: 0x913CC108,
    0x00AD41DC: 0xF9400101,
    0x00AD41F0: 0x9407B023,
    0x00AD4218: 0xD0009CA8,
    0x00AD421C: 0x913D0108,
    0x00AD4220: 0xF9400101,
    0x00AD422C: 0x9407B014,
    0x00AD4240: 0x940CB240,
    0x00AD4274: 0xD0009CC8,
    0x00AD4278: 0x9111E108,
    0x00AD427C: 0xF9400100,
    0x00AD4280: 0xD2800002,
    0x00AD4284: 0x940C80FA,
    0x00AD4294: 0x97F9C8CA,
    0x00AD42A8: 0xB0009CE8,
    0x00AD42AC: 0x9120A108,
    0x00AD42B0: 0xF9400101,
    0x00AD42BC: 0x9407AFF0,
    0x00AD42CC: 0x97F9C8BC,
    0x00AD42D0: 0xB9400348,
    0x00AD42D4: 0x7100091F,
    0x00AD42D8: 0x540A7B29,
    0x00AD42DC: 0x9100A300,
    0x00AD42E4: 0x9412149E,
    0x00AD42EC: 0xB0009CA8,
    0x00AD42F0: 0x910CC108,
    0x00AD42F4: 0xF9400100,
    0x00AD42FC: 0x940C80DC,
    0x00AD430C: 0x97F9C8AC,
}

NATIVE_JOB_VACANCY_EVENT_ID = 74
NATIVE_JOB_VACANCY_SECONDARY_TABLE_BASE = 0x001A99FC6
NATIVE_JOB_VACANCY_BRANCH_BASE = 0x00AD9404
NATIVE_JOB_VACANCY_BRANCH_TARGET = 0x00ADDE64
NATIVE_JOB_VACANCY_KEY_SITES = (
    {"key": "event0", "lookup_site": 0x00ADDEAC, "slot": 0x001E6AF30, "handle": 0xA0004B29, "literal_index": 9620, "role": "calendar-prefix"},
    {"key": "event1", "lookup_site": 0x00ADDF0C, "slot": 0x001E6AF40, "handle": 0xA0004B2D, "literal_index": 9622, "role": "calendar-year-unit"},
    {"key": "colorred", "lookup_site": 0x00ADDF44, "slot": 0x001E69A88, "handle": 0xA00045FF, "literal_index": 8959, "role": "rich-text-color-open"},
    {"key": "eventt740", "lookup_site": 0x00ADDFB4, "slot": 0x001E6B838, "handle": 0xA0004D6B, "literal_index": 9909, "role": "localized-text"},
    {"key": "color", "lookup_site": 0x00ADDFEC, "slot": 0x001E69A80, "handle": 0xA00045FD, "literal_index": 8958, "role": "rich-text-color-close"},
)
NATIVE_JOB_VACANCY_WORDS = {
    0x00ADDE64: 0xF0009AB3,
    0x00ADDE68: 0x91094273,
    0x00ADDE6C: 0xF9400260,
    0x00ADDE70: 0x52800021,
    0x00ADDE74: 0x97FDDAD4,
    0x00ADDE7C: 0xF9400260,
    0x00ADDE80: 0x528000E1,
    0x00ADDE84: 0x97FDDAD0,
    0x00ADDF88: 0xB9402701,
    0x00ADDF90: 0x9402CF5B,
    0x00ADE01C: 0x940C8BA6,
    0x00ADE018: 0xD2800001,
}
NATIVE_JOB_VACANCY_ARRAY_STORE_INDEX_SITES = {
    0: 0x00ADDED8,
    1: 0x00ADDEF4,
    2: 0x00ADDF2C,
    3: 0x00ADDF64,
    4: 0x00ADDF9C,
    5: 0x00ADDFD4,
    6: 0x00ADE00C,
}
NATIVE_HISTORY_SHARED_FORMAT_KEYS = (
    "colorred", "color", "de", "fami", "money", "wan",
    "fami0", "fami1", "fami2", "fami3", "fami4", "fami5", "fami6", "fami7",
    "fami10", "fami12", "fami16", "fami17",
    *(f"relation{relation_code}" for relation_code in range(-1, 6)),
    *(f"jobt{job_type}" for job_type in range(7)),
    *tuple(f"level_l{level}" for level in range(-1, 10)),
    *tuple(f"level_s{stage:02d}" for stage in range(14)),
    *(f"stype7{kind}" for kind in range(9)),
)

NATIVE_DEATH_FLY_HISTORY_BRANCHES = {
    19: {
        "target": 0x00AD4314,
        "array_length": 4,
        "array_length_pc": 0x00AD4320,
        "allocation_call_pc": 0x00AD4324,
        "key_sites": (
            {"key": "event0", "adrp_pc": 0x00AD434C, "add_pc": 0x00AD4350, "load_pc": 0x00AD4354, "slot": 0x01E6AF30, "literal_index": 9620, "load_register": 1},
            {"key": "event1", "adrp_pc": 0x00AD4390, "add_pc": 0x00AD4394, "load_pc": 0x00AD4398, "slot": 0x01E6AF40, "literal_index": 9622, "load_register": 1},
            {"key": "name", "adrp_pc": 0x00AD43EC, "add_pc": 0x00AD43F0, "load_pc": 0x00AD43F4, "slot": 0x01E6E478, "literal_index": 11325, "register": 21, "load_register": 0},
            {"key": "eventt190", "adrp_pc": 0x00AD4420, "add_pc": 0x00AD4424, "load_pc": 0x00AD4428, "slot": 0x01E6B508, "literal_index": 9807, "load_register": 1},
        ),
        "input_reads": {"deceased_person_id": 0x00AD43DC, "heir_person_id": 0x00AD4454},
        "array_store_indexes": {0: 0x00AD43C8, 1: 0x00AD4408, 2: 0x00AD4440, 3: 0x00AD4478},
        "calls": {
            0x00AD4324: 0x00A549C4,
            0x00AD4368: 0x00CC027C,
            0x00AD4378: 0x00F5955C,
            0x00AD43A4: 0x00CC027C,
            0x00AD43B8: 0x00E00B40,
            0x00AD43CC: 0x009465BC,
            0x00AD43E4: 0x00F5955C,
            0x00AD43FC: 0x00DF466C,
            0x00AD440C: 0x009465BC,
            0x00AD4434: 0x00CC027C,
            0x00AD4444: 0x009465BC,
            0x00AD445C: 0x00F5955C,
            0x00AD446C: 0x00DF466C,
            0x00AD447C: 0x009465BC,
        },
        "expected_words": {
            0x00AD4314: 0x90009B08, 0x00AD4318: 0x91094108, 0x00AD4320: 0x52800081,
            0x00AD4354: 0xF9400101, 0x00AD4370: 0x910083E0, 0x00AD4398: 0xF9400101,
            0x00AD43DC: 0x91009300, 0x00AD43F4: 0xF94002A0, 0x00AD4428: 0xF9400101,
            0x00AD4454: 0x9100A300, 0x00AD4464: 0xF94002A0,
            0x00AD43C8: 0xD2800001, 0x00AD4408: 0x52800021,
            0x00AD4440: 0x52800041, 0x00AD4478: 0x52800061,
        },
        "output_segments": [
            "event0 + root.ints['year'].ToString() + event1",
            "name{list[1]} (deceased person)",
            "eventt190",
            "name{list[2]} (first apprentice)",
        ],
    },
    20: {
        "target": 0x00AD76F8,
        "array_length": 3,
        "array_length_pc": 0x00AD7704,
        "allocation_call_pc": 0x00AD7708,
        "key_sites": (
            {"key": "event0", "adrp_pc": 0x00AD7730, "add_pc": 0x00AD7734, "load_pc": 0x00AD7738, "slot": 0x01E6AF30, "literal_index": 9620, "load_register": 1},
            {"key": "event1", "adrp_pc": 0x00AD7774, "add_pc": 0x00AD7778, "load_pc": 0x00AD777C, "slot": 0x01E6AF40, "literal_index": 9622, "load_register": 1},
            {"key": "name", "adrp_pc": 0x00AD77D4, "add_pc": 0x00AD77D8, "load_pc": 0x00AD77DC, "slot": 0x01E6E478, "literal_index": 11325, "load_register": 0},
            {"key": "eventt200", "adrp_pc": 0x00AD7808, "add_pc": 0x00AD780C, "load_pc": 0x00AD7810, "slot": 0x01E6B518, "literal_index": 9809, "load_register": 1},
        ),
        "input_reads": {"deceased_person_id": 0x00AD77C0},
        "array_store_indexes": {0: 0x00AD77AC, 1: 0x00AD77F0, 2: 0x00AD7828},
        "calls": {
            0x00AD7708: 0x00A549C4,
            0x00AD774C: 0x00CC027C,
            0x00AD775C: 0x00F5955C,
            0x00AD7788: 0x00CC027C,
            0x00AD779C: 0x00E00B40,
            0x00AD77B0: 0x009465BC,
            0x00AD77C8: 0x00F5955C,
            0x00AD77E4: 0x00DF466C,
            0x00AD77F4: 0x009465BC,
            0x00AD781C: 0x00CC027C,
            0x00AD782C: 0x009465BC,
        },
        "expected_words": {
            0x00AD76F8: 0xB0009AE8, 0x00AD76FC: 0x91094108, 0x00AD7704: 0x52800061,
            0x00AD7738: 0xF9400101, 0x00AD7754: 0x910083E0, 0x00AD777C: 0xF9400101,
            0x00AD77C0: 0x91009300, 0x00AD77DC: 0xF9400100, 0x00AD7810: 0xF9400101,
            0x00AD77AC: 0xD2800001, 0x00AD77F0: 0x52800021, 0x00AD7828: 0x52800041,
        },
        "output_segments": [
            "event0 + root.ints['year'].ToString() + event1",
            "name{list[1]} (deceased person)",
            "eventt200",
        ],
    },
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_hash(path: Path, expected: str) -> str:
    actual = sha256(path)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: {actual}")
    return actual


def module_source(candidates: dict[str, list[dict[str, object]]], shared_resources: dict[str, str]) -> str:
    lines = [
        "// Generated by scripts/analyze_native_history_text_resources.py; do not edit by hand.",
        "const freezeRows = (rows) => Object.freeze(rows.map((row) => Object.freeze(row)));",
        "",
        "export const NATIVE_HISTORY_RESOURCE_CANDIDATES = Object.freeze({",
    ]
    for event_id, rows in candidates.items():
        encoded = json.dumps(rows, ensure_ascii=False, indent=2)
        lines.append(f"  {json.dumps(event_id)}: freezeRows({encoded.splitlines()[0]}")
        lines.extend(f"  {line}" for line in encoded.splitlines()[1:])
        lines[-1] += "),"
    lines.extend([
        "});",
        "",
        f"export const NATIVE_HISTORY_SHARED_RESOURCES = Object.freeze({json.dumps(shared_resources, ensure_ascii=False)});",
        "",
    ])
    return "\n".join(lines)


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    header = f"Method: {signature}"
    starts = [i for i, line in enumerate(lines) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one method {header!r}; found {len(starts)}")
    start = starts[0]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def analyze_native_breakthrough_chance_history(binary: bytes, metadata: bytes,
                                                resources: dict[str, str],
                                                history_isil: str,
                                                person_isil: str,
                                                root_isil: str,
                                                person_year_analysis: dict[str, object],
                                                time_loop_analysis: dict[str, object]) -> dict[str, object]:
    """Bind events 29–31 to trigger gates, writer payloads, formatter resources, and year order."""
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    person_addday_method = method_body(person_isil, "System.Void addday()")
    root_ctoday_method = method_body(root_isil, "System.Void ctoday()")
    dispatch_table_va = 0x001A9A3BA
    dispatch_branch_base_va = 0x00AF1734
    specs = {
        29: {"target": 0x00AF2988, "suffix": "eventt291"},
        30: {"target": 0x00AF3B88, "suffix": "eventt300"},
        31: {"target": 0x00AF6D40, "suffix": "eventt310"},
    }
    common_key_offsets = {
        "event0": (0x50, 0x54, 0x58),
        "event1": (0xB8, 0xBC, 0xC0),
        "eventt290": (0xF0, 0xF4, 0xF8),
        "jobt": (0x140, 0x144, 0x148),
        "%": (0x1DC, 0x1E0, 0x1E4),
    }
    output_slots = [
        "event0",
        "native year.ToString()",
        "event1",
        "eventt290",
        "jobt{list[2]} resolved using the matching jobtN resource",
        "event-specific breakthrough-chance phrase",
        "list[3].ToString()",
        "literal percent sign",
    ]
    job_type_resources = {f"jobt{job_type}": resources.get(f"jobt{job_type}") for job_type in range(7)}
    if any(not isinstance(text, str) for text in job_type_resources.values()):
        raise ValueError("one or more native jobt0..jobt6 resource labels are missing")
    if (resources.get("event0") != "第" or resources.get("event1") != "年 "
        or resources.get("eventt290") != "在"
        or resources.get("eventt291") != "時產生了頓悟，突破成功率增加"
        or resources.get("eventt300") != "時偶遇強敵，奮力破敵後頓悟，突破成功率增加"
        or resources.get("eventt310") != "時偶食神果，突破機率增加"):
        raise ValueError("hash-pinned breakthrough-history localized resources changed")

    writer_anchors = {
        29: (
            "0x00B0E4A0 ADD W1, W8, 0x5",
            "0x00B0E4D8 MOVZ W9, 0x1D",
            "0x00B0E4E8 LDUR W9, [X29 - 0xD8]",
            "0x00B0E4F8 MOVZ W8, 0x5",
            "0x00B0E508 BL 0xB452A4",
            "0x00B0E544 MOVZ W9, 0x1D",
            "0x00B0E564 LDUR W9, [X29 - 0xD8]",
            "0x00B0E574 MOVZ W8, 0x5",
            "0x00B0E588 BL 0xB72B70",
        ),
        30: (
            "0x00B0E1C8 ADD W1, W8, 0xA",
            "0x00B0E200 MOVZ W9, 0x1E",
            "0x00B0E210 LDUR W9, [X29 - 0xD8]",
            "0x00B0E220 MOVZ W8, 0xA",
            "0x00B0E230 BL 0xB452A4",
            "0x00B0E27C MOVZ W9, 0x1E",
            "0x00B0E28C LDUR W9, [X19 + 0x28]",
            "0x00B0E29C STR W22, [X1 + 0x28]",
            "0x00B0E2A8 MOVZ W8, 0xA",
            "0x00B0E2BC BL 0xB72B70",
        ),
        31: (
            "0x00B10C0C MOVZ W8, 0xEB85",
            "0x00B10C10 MOVK W8, 0x41A70000",
            "0x00B10C18 FMOV S0, 10",
            "0x00B10C20 BL 0x16E6724",
            "0x00B10C24 FCVTZS W8, S0",
            "0x00B10C78 MOVZ W9, 0x1F",
            "0x00B10C88 LDUR W9, [X29 - 0xD8]",
            "0x00B10C98 STR W21, [X1 + 0x2C]",
            "0x00B10CA4 BL 0xB452A4",
            "0x00B10CE0 MOVZ W9, 0x1F",
            "0x00B10CF0 LDUR W9, [X19 + 0x28]",
            "0x00B10D00 LDUR W9, [X29 - 0xD8]",
            "0x00B10D10 STR W21, [X1 + 0x2C]",
            "0x00B10D20 BL 0xB72B70",
        ),
    }
    for event_id, anchors in writer_anchors.items():
        for anchor in anchors:
            if anchor not in person_addday_method:
                raise ValueError(f"person.addday event-{event_id} writer anchor changed: {anchor}")

    trigger_anchors = (
        "0x00B0DB68 BL 0xB2C9C8",
        "0x00B0E188 BL 0xD028EC",
        "0x00B0E194 BL 0x16E6848",
        "0x00B0E1A0 FCSEL D8, D11, D10, NE",
        "0x00B0E1A4 FCMP D8, D0",
        "0x00B0E1A8 B.LE 0xB10BEC",
        "0x00B0E1AC LDUR W8, [X29 - 0xD8]",
        "0x00B0E1B0 CMP W8, 0x3",
        "0x00B0E1B4 B.GE 0xB0E49C",
        "0x00B0E1B8 ORR W8, W8, 0x2",
        "0x00B0E1BC CMP W8, 0x2",
        "0x00B0E1C0 B.NE 0xB10BE0",
        "0x00B10BE0 LDR W8, [X19 + 0x90]",
        "0x00B10BE4 CMP W8, 0x1",
        "0x00B10BE8 B.EQ 0xB0E1C4",
        "0x00B10BF0 BL 0x16E6848",
        "0x00B10BF8 FCMP D8, D0",
        "0x00B10BFC B.LE 0xB10D28",
        "0x00B10C00 LDUR W8, [X29 - 0xD8]",
        "0x00B10C04 CMP W8, 0x3",
        "0x00B10C08 B.CS 0xB10D28",
    )
    for anchor in trigger_anchors:
        if anchor not in person_addday_method:
            raise ValueError(f"person.addday event-29/30/31 trigger anchor changed: {anchor}")
    threshold_page = adrp_target(binary, 0x00B0DDDC, 8)
    threshold_vas = {"base": threshold_page + 0x520, "tag4": threshold_page + 0x528}
    thresholds = {
        name: struct.unpack_from("<d", binary, file_offset_for_va(segments, address, 8))[0]
        for name, address in threshold_vas.items()
    }
    if threshold_page != 0x001A9A000 or thresholds != {"base": 1 / 3600, "tag4": 1 / 360}:
        raise ValueError(f"person.addday breakthrough threshold constants changed: {thresholds}")

    year_method = person_year_analysis.get("method", {})
    if (year_method.get("name") != "person.addhistory(System.Int32[] list)"
        or year_method.get("lookup_key") != "year"
        or "payload array element 0" not in year_method.get("writes_lookup_result_to", "")):
        raise ValueError("hash-pinned person.addhistory root.ints['year'] prefix evidence changed")
    if not (root_ctoday_method.index("Call root.ccrect0")
            < root_ctoday_method.index("Call root.ccrect1")
            < root_ctoday_method.index("Call person.addday")):
        raise ValueError("root.ctoday no longer processes person.addday after ccrect0/ccrect1")
    loop_order = time_loop_analysis.get("mainloop", {}).get("mainloop0_body_order", {}).get("call_order", [])
    mainloop_calls = [row.get("calls") for row in loop_order if row.get("method") == "System.Void mainloop0()"]
    if mainloop_calls != ["System.Void ctoday()", "System.Void showlrect0()", "root.addday", "root.dayevent"]:
        raise ValueError("hash-pinned mainloop0 no longer orders ctoday before year refresh/addday")
    if not any(row.get("method") == "System.Void showlrect0()" and row.get("calls") == "root.redate"
               for row in loop_order):
        raise ValueError("showlrect0 no longer refreshes root.ints['year'] through root.redate")

    event_reports: dict[str, object] = {}
    for event_id, spec in specs.items():
        entry_va = dispatch_table_va + (event_id - 2) * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target_va = dispatch_branch_base_va + (halfword << 2)
        if target_va != spec["target"]:
            raise ValueError(f"history.re event {event_id} dispatch target changed: {target_va:#x}")

        target = int(spec["target"])
        anchors = [
            f"0x{target:08X} ADRP X21, ",
            f"0x{target + 0x1C:08X} MOVZ W1, 0x8",
            f"0x{target + 0x20:08X} BL 0xA549C4",
            f"0x{target + 0x130:08X} ADD X0, X19, 0x28",
            f"0x{target + 0x150:08X} BL 0xDF466C",
            f"0x{target + 0x168:08X} BL 0xCC027C",
            f"0x{target + 0x1C0:08X} ADD X0, X19, 0x2C",
        ]
        for output_index, offset in enumerate((0x7C, 0xA0, 0xD8, 0x110, 0x174, 0x1AC, 0x1D4, 0x1EC)):
            index_register = "X1" if output_index == 0 else "W1"
            anchors.append(f"0x{target + offset:08X} MOVZ {index_register}, 0x{output_index:X}")
        suffix_anchor = f"0x{target + 0x1A0:08X} BL 0xCC027C"
        if suffix_anchor not in history_method:
            raise ValueError(f"history.re event {event_id} localized suffix lookup changed")
        anchors.append(suffix_anchor)
        for anchor in anchors:
            if anchor not in history_method:
                raise ValueError(f"history.re event {event_id} formatter anchor changed: {anchor}")

        key_bindings = []
        key_offsets = {**common_key_offsets, spec["suffix"]: (0x18C, 0x190, 0x194)}
        for key, (adrp_offset, add_offset, load_offset) in key_offsets.items():
            adrp_pc = target + adrp_offset
            add_pc = target + add_offset
            load_pc = target + load_offset
            slot = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal != key:
                raise ValueError(f"history.re event {event_id} expected StringLiteral {key}, found {literal!r}")
            key_bindings.append({
                "key": key,
                "text": "%" if key == "%" else resources.get(key),
                "string_literal_slot_va": hex(slot),
                "string_literal_handle": hex(handle),
                "metadata_literal_index": literal_index,
                "load_sites": [hex(adrp_pc), hex(add_pc), hex(load_pc)],
            })

        event_reports[str(event_id)] = {
            "dispatch": {
                "table_entry_va": hex(entry_va),
                "halfword": hex(halfword),
                "branch_base_va": hex(dispatch_branch_base_va),
                "branch_target_va": hex(target_va),
            },
            "input_payload": {
                "formatter_input": "[nativeYear, eventId, nativeJobType, breakthroughChanceIncrease]",
                "archive_persons_log_row": "[personId, nativeYear, eventId, nativeJobType, breakthroughChanceIncrease]",
                "job_type_read_at": "list[2] (+0x28 from Il2CppArray object)",
                "chance_increase_read_at": "list[3] (+0x2c from Il2CppArray object)",
                "job_type_range": [0, 6],
            },
            "output_array_length": 8,
            "output_slots": output_slots,
            "narrative_slots": list(range(8)),
            "dynamic_job_type_prefix": "jobt",
            "localized_suffix_key": spec["suffix"],
            "literal_bindings": key_bindings,
            "prototype_text_order": [
                "event0", "native year", "event1", "eventt290",
                f"jobt{{nativeJobType}}", spec["suffix"], "breakthroughChanceIncrease.ToString()", "%",
            ],
        }

    return {
        "status": "PASS_HASH_PINNED_BREAKTHROUGH_WRITERS_GATES_AND_HISTORY_FORMATTERS",
        "formatter_method": "infohistory.re(System.Int32[] list)",
        "input_event_id_source": "list[1]",
        "dispatch_table_va": hex(dispatch_table_va),
        "dispatch_branch_base_va": hex(dispatch_branch_base_va),
        "events": event_reports,
        "dynamic_job_type_resources": job_type_resources,
        "native_percent_suffix": {
            "slot": 7,
            "literal": "%",
            "interpretation": "The branch loads the percent sign StringLiteral and stores it in output slot 7 after the numeric chance increase.",
            "prototype_behavior": "Appended after list[3].ToString() in all three rendered event texts.",
        },
        "native_writer_and_year_order": {
            "writer_method": "person.addday()",
            "personal_writer_calls": {
                "29": "0xB0E508 -> person.addhistory (payload [nativeYear, 29, nativeJobType, 5])",
                "30": "0xB0E230 -> person.addhistory (payload [nativeYear, 30, nativeJobType, 10])",
                "31": "0xB10CA4 -> person.addhistory (payload [nativeYear, 31, nativeJobType, truncated Random.Range(10.0, 20.99)])",
            },
            "second_writer_calls": {
                "29": "0xB0E588 -> 0xB72B70",
                "30": "0xB0E2BC -> 0xB72B70",
                "31": "0xB10D20 -> 0xB72B70",
            },
            "year_prefix": "person.addhistory reads root.ints['year'] synchronously and writes it to personal payload element 0 before appending the row.",
            "native_order": [
                "mainloop0 -> ctoday (ccrect0 -> ccrect1 -> person.addday)",
                "mainloop0 -> showlrect0 -> root.redate",
                "mainloop0 -> root.addday",
            ],
            "event_time_year_interpretation": "Events 29–31 emitted during ctoday observe the cached year before this tick's root.redate refresh; this is a hash-pinned static call-order conclusion, not a controlled runtime observation.",
            "verification_sources": {
                "person_addday_isil_sha256": hashlib.sha256(PERSON_ISIL.read_bytes()).hexdigest(),
                "root_ctoday_isil_sha256": hashlib.sha256(ROOT_ISIL.read_bytes()).hexdigest(),
                "person_history_year_report_sha256": hashlib.sha256(PERSON_HISTORY_YEAR_ANALYSIS.read_bytes()).hexdigest(),
                "time_loop_report_sha256": hashlib.sha256(NATIVE_TIME_LOOP_ANALYSIS.read_bytes()).hexdigest(),
            },
            "scope_limit": "The report pins writer payloads and year timing. It does not claim complete event gate/RNG simulation or controlled original-app output parity.",
        },
        "trigger_gate_evidence": {
            "entry_scope": "These rules describe the event-29/30/31 branch after person.addday reaches its positive-event check; earlier adday eligibility gates remain separate.",
            "normalized_job_type": "person.addday calls dns.rejobt(person._job) at 0xB0DB68 and holds the result at local -0xD8.",
            "tag4_threshold": {
                "tag_lookup_call": "0xB0E188 -> 0xD028EC with tag ID 4",
                "tag4_present": thresholds["tag4"],
                "tag4_absent": thresholds["base"],
                "threshold_literal_vas": {key: hex(value) for key, value in threshold_vas.items()},
                "comparison": "Each Random.value sample succeeds only when sample < selected threshold.",
            },
            "first_sample_routes": {
                "job_type_gte_3": "event 29; adds 5 and writes personal plus second history payloads.",
                "job_type_0_or_2": "event 30; adds 10 and writes personal plus second history payloads.",
                "job_type_1_raw_job_1": "event 30; adds 10 and writes personal plus second history payloads.",
                "job_type_1_raw_job_other": "falls through to the second Random.value check for event 31.",
            },
            "second_sample_route": "After the first check misses (or normalized job type 1 has raw _job != 1), a second Random.value uses the same threshold. Event 31 requires that sample < threshold and normalized job type < 3; it adds the truncated Random.Range(10.0, 20.99) result.",
            "raw_threshold_load_page_va": hex(threshold_page),
            "raw_threshold_values": thresholds,
        },
        "limitations": [
            "The local season simulation integrates these gates and branch-specific state changes, but earlier addday draws and side effects remain incomplete, so whole-method Unity RNG alignment is not established.",
            "Original-app visual wrapping and controlled save/load rendering have not been compared.",
        ],
    }


def analyze_native_sect_breakthrough_chance_history(binary: bytes, metadata: bytes,
                                                     resources: dict[str, str],
                                                     history_isil: str,
                                                     person_isil: str,
                                                     root_isil: str) -> dict[str, object]:
    """Pin the root.addhistorya payload and sect history.re rows for events 29–31."""
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    person_adday_method = method_body(person_isil, "System.Void addday()")
    root_method = method_body(root_isil, "System.Void addhistorya(System.Int32[] list)")
    if "Call history.re, X0" not in root_method or "Call root.gethistoty1, X0, X1, X2" not in root_method:
        raise ValueError("root.addhistorya no longer synchronously formats and forwards history.re output")

    dispatch_table_va = 0x001A99F40
    dispatch_branch_base_va = 0x00AD1D1C
    specs = {
        29: {
            "target": 0x00AD45E0,
            "suffix": "eventt291",
            "writer_call": 0x00B0E588,
            "writer_anchor": (
                "0x00B0E544 MOVZ W9, 0x1D", "0x00B0E548 STR W9, [X1 + 0x20]",
                "0x00B0E554 LDUR W9, [X19 + 0x28]", "0x00B0E558 STR W9, [X1 + 0x24]",
                "0x00B0E564 LDUR W9, [X29 - 0xD8]", "0x00B0E568 STR W9, [X1 + 0x28]",
                "0x00B0E574 MOVZ W8, 0x5", "0x00B0E578 STR W8, [X1 + 0x2C]",
            ),
            "literals": (
                (0x00AD4618, 0x00AD461C, 0x001E6AF30, "event0"),
                (0x00AD465C, 0x00AD4660, 0x001E6AF40, "event1"),
                (0x00AD46B8, 0x00AD46BC, 0x001E6E478, "name"),
                (0x00AD46FC, 0x00AD4700, 0x001E6B568, "eventt290"),
                (0x00AD4750, 0x00AD4754, 0x001E6D730, "jobt"),
                (0x00AD479C, 0x00AD47A0, 0x001E6B570, "eventt291"),
            ),
        },
        30: {
            "target": 0x00AD5DC0,
            "suffix": "eventt300",
            "writer_call": 0x00B0E2BC,
            "writer_anchor": (
                "0x00B0E27C MOVZ W9, 0x1E", "0x00B0E280 STR W9, [X1 + 0x20]",
                "0x00B0E28C LDUR W9, [X19 + 0x28]", "0x00B0E290 STR W9, [X1 + 0x24]",
                "0x00B0E29C STR W22, [X1 + 0x28]",
                "0x00B0E2A8 MOVZ W8, 0xA", "0x00B0E2AC STR W8, [X1 + 0x2C]",
            ),
            "literals": (
                (0x00AD5DF8, 0x00AD5DFC, 0x001E6AF30, "event0"),
                (0x00AD5E3C, 0x00AD5E40, 0x001E6AF40, "event1"),
                (0x00AD5E98, 0x00AD5E9C, 0x001E6E478, "name"),
                (0x00AD5EDC, 0x00AD5EE0, 0x001E6B568, "eventt290"),
                (0x00AD5F30, 0x00AD5F34, 0x001E6D730, "jobt"),
                (0x00AD5F7C, 0x00AD5F80, 0x001E6B580, "eventt300"),
            ),
        },
        31: {
            "target": 0x00AD4824,
            "suffix": "eventt310",
            "writer_call": 0x00B10D20,
            "writer_anchor": (
                "0x00B10CE0 MOVZ W9, 0x1F", "0x00B10CE4 STR W9, [X1 + 0x20]",
                "0x00B10CF0 LDUR W9, [X19 + 0x28]", "0x00B10CF4 STR W9, [X1 + 0x24]",
                "0x00B10D00 LDUR W9, [X29 - 0xD8]", "0x00B10D04 STR W9, [X1 + 0x28]",
                "0x00B10D10 STR W21, [X1 + 0x2C]",
            ),
            "literals": (
                (0x00AD485C, 0x00AD4860, 0x001E6AF30, "event0"),
                (0x00AD48A0, 0x00AD48A4, 0x001E6AF40, "event1"),
                (0x00AD48FC, 0x00AD4900, 0x001E6E478, "name"),
                (0x00AD4940, 0x00AD4944, 0x001E6B568, "eventt290"),
                (0x00AD4994, 0x00AD4998, 0x001E6D730, "jobt"),
                (0x00AD49E0, 0x00AD49E4, 0x001E6B588, "eventt310"),
            ),
        },
    }
    year_anchor = (
        "0x00AD1CCC ADRP X8, 0x13A0000",
        "0x00AD1CD0 ADD X8, X8, 0xD98",
        "0x00AD1CD4 LDR X1, [X8]",
        "0x00AD1CDC BL 0xB2B388",
        "0x00AD1CE0 STR W0, [X31 + 0x20]",
    )
    for anchor in year_anchor:
        if anchor not in history_method:
            raise ValueError(f"history.re shared native-year preamble changed: {anchor}")
    year_slot = add_target(binary, 0x00AD1CD0, 8, adrp_target(binary, 0x00AD1CCC, 8))
    year_handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, year_slot, 8))[0]
    year_index, year_literal = decode_string_literal_handle(metadata, year_handle)
    if year_literal != "year" or year_slot != 0x001E71D98:
        raise ValueError(f"history.re shared native-year key changed: {year_literal!r} at {year_slot:#x}")

    event_reports = {}
    for event_id, spec in specs.items():
        entry_va = dispatch_table_va + event_id * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target_va = dispatch_branch_base_va + (halfword << 2)
        if target_va != spec["target"]:
            raise ValueError(f"history.re sect event {event_id} dispatch target changed: {target_va:#x}")

        if f"0x{spec['writer_call']:08X} BL 0xB72B70" not in person_adday_method:
            raise ValueError(f"person.adday sect event {event_id} root.addhistorya call changed")
        for anchor in spec["writer_anchor"]:
            if anchor not in person_adday_method:
                raise ValueError(f"person.adday sect event {event_id} writer payload changed: {anchor}")

        literal_bindings = []
        for adrp_pc, add_pc, expected_slot, key in spec["literals"]:
            slot = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if slot != expected_slot or literal != key:
                raise ValueError(
                    f"history.re sect event {event_id} expected {key} at {expected_slot:#x}, found {literal!r} at {slot:#x}"
                )
            localized_text = resources.get(key) if key.startswith("event") else None
            if key.startswith("event") and not isinstance(localized_text, str):
                raise ValueError(f"history.re sect event {event_id} resource {key} is missing")
            literal_bindings.append({
                "key": key,
                "text": localized_text,
                "string_literal_slot_va": hex(slot),
                "metadata_literal_index": literal_index,
            })

        event_reports[str(event_id)] = {
            "dispatch": {
                "table_entry_va": hex(entry_va),
                "halfword": hex(halfword),
                "branch_base_va": hex(dispatch_branch_base_va),
                "branch_target_va": hex(target_va),
            },
            "writer": {
                "method": "person.adday() -> root.addhistorya(System.Int32[] list)",
                "call_site_va": hex(spec["writer_call"]),
                "payload": "[eventId, personId, normalizedJobType, breakthroughChanceIncrease]",
                "formatter_indexes": {"eventId": 0, "personId": 1, "normalizedJobType": 2, "increase": 3},
            },
            "year": {
                "source": "root.ints['year'] read once in history.re's common preamble before event dispatch",
                "string_literal_slot_va": hex(year_slot),
                "metadata_literal_index": year_index,
                "local_store_va": "0xad1ce0",
                "read_timing": "synchronous root.addhistorya formatter call",
            },
            "formatter_terms": [
                "event0", "native root year", "event1", "name{personId}", "eventt290",
                "jobt{normalizedJobType}", spec["suffix"], "increase.ToString()", "%",
            ],
            "literal_bindings": literal_bindings,
            "mapped_job_type_resources": {
                f"jobt{job_type}": resources[f"jobt{job_type}"] for job_type in range(7)
            },
        }

    return {
        "status": "PASS_HASH_PINNED_SECT_BREAKTHROUGH_WRITERS_DISPATCH_AND_FORMAT_RESOURCES",
        "method": "history.re(System.Int32[] list)",
        "root_addhistorya_calls_formatter_synchronously": True,
        "dispatch_table_va": hex(dispatch_table_va),
        "dispatch_branch_base_va": hex(dispatch_branch_base_va),
        "events": event_reports,
        "limitations": [
            "Original-app section-history wrapping and controlled save/load display have not been compared.",
            "Role values without a localized jobt0..jobt6 resource are preserved but have no local display mapping.",
        ],
    }


def analyze_native_championship_selected_master_gift_history(
    binary: bytes,
    metadata: bytes,
    resources: dict[str, str],
    history_isil: str,
    root_isil: str,
    championship_analysis: dict[str, object],
    token_resolution: dict[str, object],
) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    root_method = method_body(root_isil, "System.Void addhistorya(System.Int32[] list)")
    if "Call history.re, X0" not in root_method or "Call root.gethistoty1, X0, X1, X2" not in root_method:
        raise ValueError("root.addhistorya no longer formats and forwards history.re output")
    if championship_analysis.get("sources", {}).get("unity_framework", {}).get("sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]:
        raise ValueError("championship writer evidence targets a different UnityFramework")
    routes = championship_analysis.get("native_flow", {}).get("candidate_actions", {}).get(
        "dischampion_routes", {})
    if ("event 16 [16,masterId,candidateId]" not in routes.get("master_selected", "")
        or "event 15 [15]" not in routes.get("no_master", "")):
        raise ValueError("hash-pinned selected-master event-16/no-master event-15 writer evidence changed")
    if token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION":
        raise ValueError("hash-pinned native name-token resolver evidence is missing")

    table_address = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    if table_address != 0x001A99F40:
        raise ValueError(f"history.re primary dispatch table changed: {table_address:#x}")
    entry_va = table_address + NATIVE_CHAMPIONSHIP_GIFT_EVENT_ID * 2
    halfword = decode_halfword(binary, segments, entry_va)
    target = NATIVE_BOOK_WRITTEN_BRANCH_BASE + (halfword << 2)
    if target != NATIVE_CHAMPIONSHIP_GIFT_BRANCH_TARGET:
        raise ValueError(f"history.re event 16 selected-master dispatch target changed: {target:#x}")

    anchors = (
        "0x00AD7118 MOVZ W1, 0x5",
        "0x00AD711C BL 0xA549C4",
        "0x00AD7160 BL 0xCC027C",
        "0x00AD7170 BL 0xF5955C",
        "0x00AD719C BL 0xCC027C",
        "0x00AD71B0 BL 0xE00B40",
        "0x00AD71D4 ADD X0, X24, 0x24",
        "0x00AD71F4 BL 0xDF466C",
        "0x00AD7204 BL 0x9465BC",
        "0x00AD722C BL 0xCC027C",
        "0x00AD723C BL 0x9465BC",
        "0x00AD724C ADD X0, X24, 0x28",
        "0x00AD7268 BL 0xDF466C",
        "0x00AD7278 BL 0x9465BC",
        "0x00AD72A0 BL 0xCC027C",
        "0x00AD72B0 BL 0x9465BC",
    )
    for anchor in anchors:
        if anchor not in history_method:
            raise ValueError(f"history.re event-16 Cpp2IL anchor changed: {anchor}")
    if "System.String Concat(System.String str0, System.String str1)" not in method_body(
        Path(STRING_ISIL).read_text(encoding="utf-8"),
        "System.String Concat(System.String str0, System.String str1)",
    ):
        raise ValueError("System.String.Concat(String, String) evidence changed")

    allocation_word = read_word(binary, segments, target + 0xC)
    if (allocation_word & 0x7F80001F not in (0x52800001, 0xD2800001)
        or ((allocation_word >> 5) & 0xFFFF) != 5
        or branch_target(binary, segments, target + 0x10) != 0x00A549C4):
        raise ValueError("history.re event 16 no longer allocates a five-string output array")

    literal_bindings = []
    for key, adrp_pc, add_pc, load_pc, call_pc in NATIVE_CHAMPIONSHIP_HISTORY_SITES:
        slot_expected, index_expected = NATIVE_CHAMPIONSHIP_HISTORY_LITERAL_PINS[key]
        base_register = 19 if key == "name" else 8
        slot = add_target(binary, add_pc, base_register, adrp_target(binary, adrp_pc, base_register))
        if slot != slot_expected:
            raise ValueError(f"history.re event 16 {key} StringLiteral slot changed: {slot:#x}")
        expected_load = 0xF9400000 | (base_register << 5) | (0 if key == "name" else 1)
        load_word = read_word(binary, segments, load_pc)
        if load_word != expected_load:
            raise ValueError(f"history.re event 16 {key} StringLiteral load changed: {load_word:#x}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != key or literal_index != index_expected:
            raise ValueError(f"history.re event 16 StringLiteral changed for {key}: {literal}[{literal_index}]")
        role = "dynamic-token-prefix" if key == "name" else "localized-resource-key"
        expected_call = 0x00DF466C if role == "dynamic-token-prefix" else 0x00CC027C
        call_target = branch_target(binary, segments, call_pc)
        if call_target != expected_call:
            raise ValueError(f"history.re event 16 {key} call target changed: {call_target:#x}")
        binding = {
            "key": key,
            "role": role,
            "string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "lookup_instruction_vas": [hex(adrp_pc), hex(add_pc), hex(load_pc)],
            "call_site_va": hex(call_pc),
            "call_target_va": hex(call_target),
        }
        if role == "localized-resource-key":
            text = resources.get(literal)
            if not isinstance(text, str):
                raise ValueError(f"history.re event 16 resource {literal} is missing")
            binding["localized_text"] = text
        literal_bindings.append(binding)

    store_calls = {0: 0x00AD71C4, 1: 0x00AD7204, 2: 0x00AD723C, 3: 0x00AD7278, 4: 0x00AD72B0}
    raw_words = {hex(target): hex(read_word(binary, segments, target))}
    raw_words[hex(target + 0xC)] = hex(allocation_word)
    raw_words[hex(target + 0x10)] = hex(read_word(binary, segments, target + 0x10))
    for index, call_pc in store_calls.items():
        index_word = read_word(binary, segments, call_pc - 4)
        if (index_word & 0x7F80001F not in (0x52800001, 0xD2800001)
            or ((index_word >> 5) & 0xFFFF) != index
            or branch_target(binary, segments, call_pc) != 0x009465BC):
            raise ValueError(f"history.re event 16 output store {index} changed at {call_pc:#x}")
        raw_words[hex(call_pc - 4)] = hex(index_word)
        raw_words[hex(call_pc)] = hex(read_word(binary, segments, call_pc))

    missing_name = token_resolution.get("missing_dictionary_key_behavior", {}).get("person_name", {})
    if "leaves the dynamic value as String.Empty" not in missing_name.get("result", ""):
        raise ValueError("native missing-person name-token fallback changed")
    localized = {row["key"]: row.get("localized_text") for row in literal_bindings}
    return {
        "event_id": NATIVE_CHAMPIONSHIP_GIFT_EVENT_ID,
        "method": "history.re(System.Int32[] list)",
        "dispatch_table_va": hex(table_address),
        "dispatch_table_entry_va": hex(entry_va),
        "dispatch_halfword": hex(halfword),
        "branch_target_va": hex(target),
        "writer_evidence_report": str(CHAMPIONSHIP_CANDIDATE_ANALYSIS.relative_to(PROJECT)),
        "writer_payload": "[16, masterId, candidateId]",
        "input_indexes": {"master_person_id": 1, "candidate_person_id": 2},
        "return_shape": {
            "allocated_string_array_length": 5,
            "segments": [
                "event0 + root.ints['year'].ToString() + event1",
                "name{list[1]} (master person)",
                "eventt160",
                "name{list[2]} (candidate person)",
                "eventt161",
            ],
            "output_store_calls": {str(index): hex(pc) for index, pc in store_calls.items()},
        },
        "localized_resource_bindings": [binding for binding in literal_bindings if binding["role"] == "localized-resource-key"],
        "dynamic_token_prefix_bindings": [binding for binding in literal_bindings if binding["role"] == "dynamic-token-prefix"],
        "localized_text": {key: text for key, text in localized.items() if text is not None},
        "name_token_resolution_evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
        "raw_arm64_instruction_words": raw_words,
        "basis": "hash-pinned selected-master dischampion writer payload, history.re primary dispatch, five output stores, payload indexes, StringLiteral handles, missing-name fallback, and resources.assets TextAsset",
        "limitations": [
            "The root.this1 check occurs after the event-16 write and is part of the UI cleanup route; candidate return-to-outer-sect mutations remain unresolved.",
            "The sect-history archive persistence path, controlled original-app output, and final UI wrapping/layout remain unverified.",
            "The formatter reads root.ints['year'] at call time; exact native refresh timing is not confirmed by the prototype event snapshot.",
        ],
    }


def analyze_native_championship_no_master_event15_history(
    binary: bytes,
    metadata: bytes,
    resources: dict[str, str],
    history_isil: str,
    root_isil: str,
    championship_analysis: dict[str, object],
) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    root_method = method_body(root_isil, "System.Void addhistorya(System.Int32[] list)")
    if "Call history.re, X0" not in root_method or "Call root.gethistoty1, X0, X1, X2" not in root_method:
        raise ValueError("root.addhistorya no longer formats and forwards history.re output")
    no_master = championship_analysis.get("native_flow", {}).get("candidate_actions", {}).get(
        "dischampion_routes", {}).get("no_master", "")
    if "event 15 [15]" not in no_master or "event 15" not in no_master:
        raise ValueError("hash-pinned no-master event-15 writer payload evidence changed")

    table_address = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    if table_address != 0x001A99F40:
        raise ValueError(f"history.re primary dispatch table changed: {table_address:#x}")
    entry_va = table_address + NATIVE_CHAMPIONSHIP_EVENT15_ID * 2
    halfword = decode_halfword(binary, segments, entry_va)
    target = NATIVE_BOOK_WRITTEN_BRANCH_BASE + (halfword << 2)
    if target != NATIVE_CHAMPIONSHIP_EVENT15_BRANCH_TARGET:
        raise ValueError(f"history.re event 15 dispatch target changed: {target:#x}")

    allocation_word = read_word(binary, segments, target + 0xC)
    allocation_call = read_word(binary, segments, target + 0x10)
    if (((allocation_word >> 5) & 0xFFFF) != 1
        or allocation_word & 0x7F80001F not in (0x52800001, 0xD2800001)
        or branch_target(binary, segments, target + 0x10) != 0x00A549C4):
        raise ValueError("history.re event 15 no longer allocates a one-string output array")

    sites = (
        ("event0", 0x00AD5AF4, 0x00AD5AF8, 0x00AD5AFC, 0x00AD5B10, 0x001E6AF30, 9620),
        ("event1", 0x00AD5B38, 0x00AD5B3C, 0x00AD5B40, 0x00AD5B4C, 0x001E6AF40, 9622),
        ("eventt150", 0x00AD5B64, 0x00AD5B68, 0x00AD5B6C, 0x00AD5B78, 0x001E6B2D0, 9736),
    )
    literal_bindings = []
    raw_words = {
        hex(target): hex(read_word(binary, segments, target)),
        hex(target + 0xC): hex(allocation_word),
        hex(target + 0x10): hex(allocation_call),
    }
    for key, adrp_pc, add_pc, load_pc, call_pc, expected_slot, expected_index in sites:
        slot = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
        if slot != expected_slot:
            raise ValueError(f"history.re event 15 {key} StringLiteral slot changed: {slot:#x}")
        load_word = read_word(binary, segments, load_pc)
        if load_word != (0xF9400000 | (8 << 5) | 1):
            raise ValueError(f"history.re event 15 {key} StringLiteral load changed: {load_word:#x}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != key or literal_index != expected_index:
            raise ValueError(f"history.re event 15 StringLiteral changed for {key}: {literal}[{literal_index}]")
        call_target = branch_target(binary, segments, call_pc)
        if call_target != 0x00CC027C:
            raise ValueError(f"history.re event 15 {key} localization lookup changed: {call_target:#x}")
        text = resources.get(literal)
        if not isinstance(text, str):
            raise ValueError(f"history.re event 15 resource {literal} is missing")
        literal_bindings.append({
            "key": key,
            "role": "localized-resource-key",
            "string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "lookup_instruction_vas": [hex(adrp_pc), hex(add_pc), hex(load_pc)],
            "call_site_va": hex(call_pc),
            "call_target_va": hex(call_target),
            "localized_text": text,
        })
        for pc in (adrp_pc, add_pc, load_pc, call_pc):
            raw_words[hex(pc)] = hex(read_word(binary, segments, pc))

    store_index_pc = 0x00AD5BA0
    store_call_pc = 0x00AD5BA4
    store_index = read_word(binary, segments, store_index_pc)
    if (((store_index >> 5) & 0xFFFF) != 0
        or store_index & 0x7F80001F not in (0x52800001, 0xD2800001)
        or branch_target(binary, segments, store_call_pc) != 0x009465BC):
        raise ValueError("history.re event 15 output store changed")
    raw_words[hex(store_index_pc)] = hex(store_index)
    raw_words[hex(store_call_pc)] = hex(read_word(binary, segments, store_call_pc))
    if "0x00AD5B90 BL 0xE00DC8" not in history_method or "0x00AD5BA8 B 0xADA76C" not in history_method:
        raise ValueError("history.re event 15 one-segment concat/return anchors changed")

    return {
        "event_id": NATIVE_CHAMPIONSHIP_EVENT15_ID,
        "method": "history.re(System.Int32[] list)",
        "dispatch_table_va": hex(table_address),
        "dispatch_table_entry_va": hex(entry_va),
        "dispatch_halfword": hex(halfword),
        "branch_target_va": hex(target),
        "writer_evidence_report": str(CHAMPIONSHIP_CANDIDATE_ANALYSIS.relative_to(PROJECT)),
        "writer_payload": "[15]",
        "return_shape": {
            "allocated_string_array_length": 1,
            "segments": ["event0 + root.ints['year'].ToString() + event1 + eventt150"],
            "output_store_calls": {"0": hex(store_call_pc)},
        },
        "localized_resource_bindings": literal_bindings,
        "localized_text": {row["key"]: row["localized_text"] for row in literal_bindings},
        "raw_arm64_instruction_words": raw_words,
        "basis": "hash-pinned no-master writer payload, history.re event-15 dispatch, one-string allocation/store, localized-resource literal handles, and resources.assets TextAsset",
        "limitations": [
            "The formatter reads root.ints['year'] at call time; exact native refresh timing is not confirmed by the prototype event snapshot.",
            "The sect-history archive persistence path, controlled original-app output, and final UI wrapping/layout remain unverified.",
        ],
    }


def analyze_native_book_written_history(
    binary: bytes,
    metadata: bytes,
    resources: dict[str, str],
    history_isil: str,
    root_isil: str,
) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    root_method = method_body(root_isil, "System.Void addhistorya(System.Int32[] list)")
    if "Call history.re, X0" not in root_method or "Call root.gethistoty1, X0, X1, X2" not in root_method:
        raise ValueError("root.addhistorya no longer formats and forwards history.re output")
    if "0x00AD1D18 BR X10" not in history_method:
        raise ValueError("history.re event dispatch instruction changed")

    table_address = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    if table_address != 0x001A99F40:
        raise ValueError(f"history.re first jump-table address changed: {table_address:#x}")
    table_entry_address = table_address + NATIVE_BOOK_WRITTEN_EVENT_ID * 2
    table_halfword = decode_halfword(binary, segments, table_entry_address)
    branch_address = NATIVE_BOOK_WRITTEN_BRANCH_BASE + (table_halfword << 2)
    if branch_address != NATIVE_BOOK_WRITTEN_BRANCH_TARGET:
        raise ValueError(f"history.re event-12 branch changed: {branch_address:#x}")

    expected_words = dict(NATIVE_BOOK_WRITTEN_WORDS)
    expected_words.update({
        0x00AD1CCC: 0x90009D08,
        0x00AD1CD0: 0x91366108,
        0x00AD1CD4: 0xF9400101,
        0x00AD1CDC: 0x940165AB,
        0x00AD1CF8: 0xB8420EE8,
        0x00AD41F8: 0x910083E0,
        0x00AD4200: 0x941214D7,
        0x00AD4264: 0x91009300,
        0x00AD426C: 0x941214BC,
    })
    raw_words = {}
    for address, expected in expected_words.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"history.re event-12 instruction changed at {address:#x}: "
                f"expected {expected:#010x}, got {actual:#010x}"
            )
        raw_words[hex(address)] = hex(actual)

    calls = {
        0x00AD41AC: 0x00A549C4,
        0x00AD41F0: 0x00CC027C,
        0x00AD4200: 0x00F5955C,
        0x00AD422C: 0x00CC027C,
        0x00AD4240: 0x00E00B40,
        0x00AD4284: 0x00DF466C,
        0x00AD4294: 0x009465BC,
        0x00AD426C: 0x00F5955C,
        0x00AD42BC: 0x00CC027C,
        0x00AD42CC: 0x009465BC,
        0x00AD42E4: 0x00F5955C,
        0x00AD42FC: 0x00DF466C,
        0x00AD430C: 0x009465BC,
        0x00AD1CDC: 0x00B2B388,
    }
    for call_pc, expected_target in calls.items():
        actual_target = branch_target(binary, segments, call_pc)
        if actual_target != expected_target:
            raise ValueError(
                f"history.re event-12 call target changed at {call_pc:#x}: "
                f"expected {expected_target:#x}, got {actual_target:#x}"
            )

    resource_bindings = []
    for site in NATIVE_BOOK_WRITTEN_KEYS:
        slot = add_target(binary, site["add_pc"], 8, adrp_target(binary, site["adrp_pc"], 8))
        if slot != site["slot"]:
            raise ValueError(f"history.re event-12 {site['key']} StringLiteral slot changed: {slot:#x}")
        expected_rt = 1 if site["role"] == "localized-text" else 0
        word = read_word(binary, segments, site["load_pc"])
        if word & 31 != expected_rt or (word >> 5) & 31 != 8:
            raise ValueError(f"history.re event-12 {site['key']} key load register changed at {site['load_pc']:#x}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if literal != site["key"] or literal_index != site["literal_index"]:
            raise ValueError(
                f"history.re event-12 StringLiteral changed at {slot:#x}: "
                f"expected {site['key']}[{site['literal_index']}], got {literal}[{literal_index}]"
            )
        if site["role"] == "localized-text" and literal not in resources:
            raise ValueError(f"history.re event-12 localized resource {literal} is missing")
        resource_bindings.append({
            "key": literal,
            "role": site["role"],
            "localized_text": resources.get(literal) if site["role"] == "localized-text" else None,
            "string_literal_slot_va": hex(slot),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "key_load_instruction_va": hex(site["load_pc"]),
        })

    year_site = {"adrp_pc": 0x00AD1CCC, "add_pc": 0x00AD1CD0, "load_pc": 0x00AD1CD4, "slot": 0x001E71D98, "literal_index": 13153}
    year_slot = add_target(binary, year_site["add_pc"], 8, adrp_target(binary, year_site["adrp_pc"], 8))
    if year_slot != year_site["slot"]:
        raise ValueError(f"history.re event year StringLiteral slot changed: {year_slot:#x}")
    year_handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, year_slot, 8))[0]
    year_literal_index, year_literal = decode_string_literal_handle(metadata, year_handle)
    if year_literal != "year" or year_literal_index != year_site["literal_index"]:
        raise ValueError(f"history.re event year key changed: {year_literal}[{year_literal_index}]")

    string_isil = (PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/String.txt").read_text(encoding="utf-8")
    concat_method = method_body(string_isil, "System.String Concat(System.String str0, System.String str1)")
    if "0x00DF466C STP" not in concat_method:
        raise ValueError("0xDF466C is no longer the pinned System.String.Concat(String, String) method")

    branch_anchors = (
        "0x00AD1CF8 LDR W8, [X23 + 0x20]!",
        "0x00AD1D18 BR X10",
        "0x00AD41A8 MOVZ W1, 0x4",
        "0x00AD41F0 BL 0xCC027C",
        "0x00AD422C BL 0xCC027C",
        "0x00AD4240 BL 0xE00B40",
        "0x00AD4264 ADD X0, X24, 0x24",
        "0x00AD426C BL 0xF5955C",
        "0x00AD4284 BL 0xDF466C",
        "0x00AD4288 MOV X2, X0",
        "0x00AD428C MOV X0, X20",
        "0x00AD4290 MOVZ W1, 0x1",
        "0x00AD42BC BL 0xCC027C",
        "0x00AD42DC ADD X0, X24, 0x28",
        "0x00AD42E4 BL 0xF5955C",
        "0x00AD42FC BL 0xDF466C",
        "0x00AD4300 MOV X2, X0",
        "0x00AD4304 MOV X0, X20",
        "0x00AD4308 MOVZ W1, 0x3",
    )
    for anchor in branch_anchors:
        if anchor not in history_method:
            raise ValueError(f"history.re event-12 Cpp2IL anchor changed: {anchor}")

    get_history_method = method_body(
        root_isil,
        "UnityEngine.GameObject gethistoty1(System.String[] text, System.Int32 type = 0)",
    )
    if "Call root.showtextwithbt, X0, X1, X2, X3" not in get_history_method:
        raise ValueError("root.gethistoty1 no longer forwards its history text array to root.showtextwithbt")

    return {
        "event_id": NATIVE_BOOK_WRITTEN_EVENT_ID,
        "method": "history.re(System.Int32[] list)",
        "dispatch_value_source": "list[0] (sect history payload element 0)",
        "dispatch_table_va": hex(table_address),
        "dispatch_table_entry_va": hex(table_entry_address),
        "dispatch_halfword": hex(table_halfword),
        "branch_target_va": hex(branch_address),
        "input_payload": [NATIVE_BOOK_WRITTEN_EVENT_ID, "author person ID", "book ID"],
        "current_year_lookup": {
            "key": year_literal,
            "string_literal_slot_va": hex(year_slot),
            "string_literal_handle": hex(year_handle),
            "metadata_literal_index": year_literal_index,
            "dictionary_getter_va": hex(calls[0x00AD1CDC]),
            "display_year_source": "root.ints['year'] at formatter call time, converted to text",
        },
        "return_shape": {
            "allocated_string_array_length": 4,
            "segments": [
                {"index": 0, "composition": "event0 + root.ints['year'].ToString() + event1", "literal_text": f"{resources['event0']}{{year}}{resources['event1']}"},
                {"index": 1, "composition": "'name' + list[1].ToString(), a downstream reference token rather than a lookup in this formatter"},
                {"index": 2, "composition": "w1re", "literal_text": resources["w1re"]},
                {"index": 3, "composition": "'book' + list[2].ToString(), a downstream reference token when list.Length >= 3"},
            ],
        },
        "dynamic_reference_tokens": {
            "name": {"array_index": 1, "id_source": "list[1]", "format": "name{author_id}"},
            "book": {"array_index": 3, "id_source": "list[2]", "format": "book{book_id}", "length_gate": "list.Length >= 3"},
            "construction": "The formatter concatenates each literal prefix with the corresponding Int32.ToString() result; it does not resolve either ID to a display name/title in this branch.",
            "concat_method": "System.String.Concat(System.String, System.String) at 0xDF466C",
            "downstream_consumer": "root.addhistorya -> root.gethistoty1 -> root.showtextwithbt",
            "downstream_resolution": "verified-for-name-and-book-tokens-by-root.showtextwithbt; see native-history-token-resolution-analysis.json",
        },
        "downstream_display_path": {
            "formatter_consumer": "root.addhistorya -> root.gethistoty1",
            "text_array_consumer": "root.showtextwithbt(String[] text)",
            "token_resolution": "name{ID} and book{ID} lookups are hash-pinned; gethistoty1 forwards the original String[] unchanged; formatter segment order is verified, while final visual wrapping remains unresolved",
        },
        "resource_bindings": resource_bindings,
        "native_call_targets": {hex(pc): hex(target) for pc, target in calls.items()},
        "optional_book_title_length_gate": {
            "compare_instruction_va": hex(0x00AD42D4),
            "branch_instruction_va": hex(0x00AD42D8),
            "branch_target_va": hex(0x00AE923C),
            "condition": "skip the book segment when list.Length <= 2",
        },
        "root.addhistorya_consumer": {
            "history_formatter_call_count": 1,
            "passes_output_to": "root.gethistoty1(String[] text, type=0)",
            "sect_history_archive_binding": "unknown",
        },
        "raw_arm64_instruction_words": raw_words,
        "basis": "ARM64 dispatch halfword, instruction words, branch targets, IL2CPP StringLiteral handles, and hash-pinned resources.assets TextAsset",
        "limitations": [
            "0xDF466C is System.String.Concat(String, String), not a lookup helper. The separate root.showtextwithbt token-resolution paths are verified in native-history-token-resolution-analysis.json.",
            "The sect-history archive table destination and rendering of root.gethistoty1 String[] segments remain unresolved.",
            "Unity runtime presentation and controlled original-app output were not observed.",
        ],
    }


def analyze_native_relation_death_sect_history(
    binary: bytes,
    metadata: bytes,
    resources: dict[str, str],
    history_isil: str,
    death_analysis: dict[str, object],
    personal_formatter: dict[str, object],
    token_resolution: dict[str, object],
) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    mydicstring_cs = MYDICSTRING_CS.read_text(encoding="utf-8")
    if "public mydicstring helps; //Field offset: 0xB8" not in root_cs:
        raise ValueError("root.helps native dictionary field declaration changed")
    if "public Dictionary<String, String> re; //Field offset: 0x10" not in mydicstring_cs:
        raise ValueError("mydicstring.re native Dictionary field declaration changed")
    if "public string get_Item(string i) { }" not in mydicstring_cs:
        raise ValueError("mydicstring string-key indexer declaration changed")
    table_address = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    if table_address != 0x001A99F40:
        raise ValueError(f"history.re primary dispatch table changed: {table_address:#x}")

    writer = death_analysis.get("person_reladead", {})
    if (death_analysis.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or writer.get("sect_history_payload") != "[eventId, relatedPersonId, relationCode, deceasedPersonId]"):
        raise ValueError("hash-pinned person.reladead sect-history payload evidence changed")
    if (personal_formatter.get("status") != "PASS_HASH_PINNED_PERSONAL_HISTORY_FORMATTER_AND_EVENT_TEXT_KEYS"
        or personal_formatter.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]):
        raise ValueError("hash-pinned related-person formatter resource evidence is missing")
    relation_assemblies = personal_formatter.get("native_relationship_event_segment_assemblies", {})
    if token_resolution.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]:
        raise ValueError("hash-pinned native history token resolver targets a different UnityFramework")

    branches = {}
    shared_relation_labels = None
    for event_id, spec in NATIVE_RELATION_DEATH_BRANCHES.items():
        entry_va = table_address + event_id * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target = NATIVE_BOOK_WRITTEN_BRANCH_BASE + (halfword << 2)
        if target != spec["target"]:
            raise ValueError(f"history.re event {event_id} primary dispatch target changed: {target:#x}")

        assembly = relation_assemblies.get(str(event_id), {})
        texts = assembly.get("verified_resource_texts", {})
        tail_keys = NATIVE_RELATION_HISTORY_EVENTS_FOR_SECT[event_id]
        if (assembly.get("event_id") != event_id
            or texts.get("eventt470") != resources.get("eventt470")
            or texts.get("eventt471") != resources.get("eventt471")
            or texts.get(tail_keys[-1]) != resources.get(tail_keys[-1])):
            raise ValueError(f"personal formatter's event-{event_id} localized resource evidence changed")
        personal_labels = assembly.get("relation_labels")
        if not isinstance(personal_labels, dict):
            raise ValueError(f"event-{event_id} personal formatter relation-code labels are missing")
        labels = {}
        relation_resource_values = {}
        for relation_code in range(-1, 6):
            resource_key = f"relation{relation_code}"
            label = resources.get(resource_key)
            if not isinstance(label, str):
                raise ValueError(f"event-{event_id} localized relation resource {resource_key} is missing")
            code_key = str(relation_code)
            if personal_labels.get(code_key) != label:
                raise ValueError(
                    f"event-{event_id} personal formatter label disagrees with {resource_key} resource"
                )
            labels[code_key] = label
            relation_resource_values[code_key] = {"key": resource_key, "localized_text": label}
        if shared_relation_labels is None:
            shared_relation_labels = labels
        elif labels != shared_relation_labels:
            raise ValueError("related-death event relation resource tables no longer agree")

        relation_lookup = spec["relation_lookup"]
        relation_lookup_anchors = (
            (relation_lookup["root_load"], "LDR X8, [X25]"),
            (relation_lookup["root_load"] + 4, "LDR X8, [X8 + 0xB8]"),
            (relation_lookup["root_load"] + 8, "LDR X23, [X8 + 0x18]"),
            (relation_lookup["int_to_string"] - 8, "MOV X0, X22"),
            (relation_lookup["int_to_string"] - 4, "MOVZ X1, 0x0"),
            (relation_lookup["int_to_string"], "BL 0xF5955C"),
            (relation_lookup["key_concat"] - 4, "MOVZ X2, 0x0"),
            (relation_lookup["key_concat"], "BL 0xDF466C"),
            (relation_lookup["dictionary_get"] - 4, "MOV X0, X23"),
            (relation_lookup["dictionary_get"], "BL 0xCC027C"),
            (relation_lookup["output_store"] - 4, "MOVZ W1, 0x4"),
            (relation_lookup["output_store"], "BL 0x9465BC"),
        )
        for address, instruction in relation_lookup_anchors:
            anchor = f"0x{address:08X} {instruction}"
            if anchor not in history_method:
                raise ValueError(f"event-{event_id} direct relation resource lookup changed: {anchor}")
        relation_call_targets = {
            "int_to_string": 0x00F5955C,
            "key_concat": 0x00DF466C,
            "dictionary_get": 0x00CC027C,
            "output_store": 0x009465BC,
        }
        relation_call_evidence = {}
        for call_name, expected_target in relation_call_targets.items():
            call_pc = relation_lookup[call_name]
            actual_target = branch_target(binary, segments, call_pc)
            if actual_target != expected_target:
                raise ValueError(f"event-{event_id} direct relation lookup call changed at {call_pc:#x}")
            relation_call_evidence[call_name] = {
                "call_site_va": hex(call_pc),
                "call_target_va": hex(actual_target),
                "instruction_word": hex(read_word(binary, segments, call_pc)),
            }

        literal_bindings = []
        for site in NATIVE_RELATION_DEATH_LITERAL_SITES[event_id]:
            base_register = site["base_register"]
            slot = add_target(binary, site["add_pc"], base_register,
                              adrp_target(binary, site["adrp_pc"], base_register))
            if slot != site["slot_va"]:
                raise ValueError(
                    f"history.re event {event_id} {site['key']} StringLiteral slot changed: {slot:#x}"
                )
            expected_load = 0xF9400000 | (base_register << 5) | site["destination_register"]
            load_word = read_word(binary, segments, site["load_pc"])
            if load_word != expected_load:
                raise ValueError(
                    f"history.re event {event_id} {site['key']} StringLiteral load changed at {site['load_pc']:#x}"
                )
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal_index != site["literal_index"] or literal != site["key"]:
                raise ValueError(
                    f"history.re event {event_id} StringLiteral changed for {site['key']}: "
                    f"index={literal_index}, literal={literal!r}"
                )
            call_target = branch_target(binary, segments, site["call_pc"])
            if call_target != site["expected_call_target"]:
                raise ValueError(
                    f"history.re event {event_id} {site['key']} call target changed at {site['call_pc']:#x}"
                )
            binding = {
                "key": literal,
                "role": site["role"],
                "string_literal_slot_va": hex(slot),
                "string_literal_handle": hex(handle),
                "metadata_literal_index": literal_index,
                "lookup_instruction_vas": [hex(site["adrp_pc"]), hex(site["add_pc"]), hex(site["load_pc"])],
                "call_site_va": hex(site["call_pc"]),
                "call_target_va": hex(call_target),
                "raw_instruction_words": {
                    hex(site["adrp_pc"]): hex(read_word(binary, segments, site["adrp_pc"])),
                    hex(site["add_pc"]): hex(read_word(binary, segments, site["add_pc"])),
                    hex(site["load_pc"]): hex(load_word),
                    hex(site["call_pc"]): hex(read_word(binary, segments, site["call_pc"])),
                },
            }
            if site["role"] == "localized-resource-key":
                text = resources.get(literal)
                if not isinstance(text, str):
                    raise ValueError(f"history.re event {event_id} localized resource {literal} is missing")
                binding["localized_text"] = text
            literal_bindings.append(binding)

        raw_words = {}
        allocation_pc = target + 0xC
        allocation_call_pc = target + 0x10
        relation_read_pc = target + 0x28
        allocation_word = read_word(binary, segments, allocation_pc)
        if (allocation_word & 0x7F80001F not in (0x52800001, 0xD2800001)
            or ((allocation_word >> 5) & 0xFFFF) != 5):
            raise ValueError(f"history.re event {event_id} no longer allocates a five-string output array")
        if branch_target(binary, segments, allocation_call_pc) != 0x00A549C4:
            raise ValueError(f"history.re event {event_id} String[] allocator call changed")
        if read_word(binary, segments, relation_read_pc) != 0xB8428EC8:
            raise ValueError(f"history.re event {event_id} no longer reads payload[2] for relation selection")
        raw_words.update({
            hex(target): hex(read_word(binary, segments, target)),
            hex(allocation_pc): hex(allocation_word),
            hex(allocation_call_pc): hex(read_word(binary, segments, allocation_call_pc)),
            hex(relation_read_pc): hex(read_word(binary, segments, relation_read_pc)),
        })

        for index, call_pc in spec["store_calls"].items():
            index_word = read_word(binary, segments, call_pc - 4)
            if (index_word & 0x7F80001F not in (0x52800001, 0xD2800001)
                or ((index_word >> 5) & 0xFFFF) != index):
                raise ValueError(f"history.re event {event_id} output store index {index} changed at {call_pc - 4:#x}")
            if branch_target(binary, segments, call_pc) != 0x009465BC:
                raise ValueError(f"history.re event {event_id} String[] store call changed at {call_pc:#x}")
            raw_words[hex(call_pc - 4)] = hex(index_word)
            raw_words[hex(call_pc)] = hex(read_word(binary, segments, call_pc))

        for index_anchor in (spec["source_name_anchor"], spec["related_name_anchor"]):
            if index_anchor not in history_method:
                raise ValueError(f"history.re event-{event_id} payload-name index anchor changed: {index_anchor}")
        if "0x00AD1D18 BR X10" not in history_method:
            raise ValueError("history.re primary dispatch instruction changed")

        branches[str(event_id)] = {
            "event_id": event_id,
            "dispatch_table_entry_va": hex(entry_va),
            "dispatch_halfword": hex(halfword),
            "dispatch_branch_base_va": hex(NATIVE_BOOK_WRITTEN_BRANCH_BASE),
            "branch_target_va": hex(target),
            "writer_payload": writer["sect_history_payload"],
            "input_indexes": {
                "relation_code": 2,
                "deceased_person_id": spec["source_name_input_index"],
                "affected_person_id": spec["related_name_input_index"],
            },
            "return_shape": {
                "allocated_string_array_length": 5,
                "segments": [
                    "event0 + root.ints['year'].ToString() + event1 + eventt470 + root.helps.re['relation' + list[2].ToString()]",
                    "name{list[3]} (deceased person)",
                    "eventt471",
                    "name{list[1]} (affected related person)",
                    tail_keys[-1],
                ],
                "output_store_calls": {str(index): hex(pc) for index, pc in spec["store_calls"].items()},
            },
            "localized_resource_bindings": [
                binding for binding in literal_bindings if binding["role"] == "localized-resource-key"
            ],
            "dynamic_token_prefix_bindings": [
                binding for binding in literal_bindings if binding["role"] == "dynamic-token-prefix"
            ],
            "relation_labels": labels,
            "relation_resource_lookup": {
                "input_payload_index": 2,
                "input_value": "list[2]",
                "key_expression": "relation + list[2].ToString()",
                "root_resource_path": "root.helps.re",
                "dictionary_key_pattern": "relation{list[2].ToString()}",
                "intermediate_relation_array_index": 4,
                "outer_joined_display_segment_index": 0,
                "call_sites": {name: hex(pc) for name, pc in relation_lookup.items()},
                "calls": relation_call_evidence,
                "resource_values_by_relation_code": relation_resource_values,
                "cross_check": "The resource TextAsset values equal the corresponding hash-pinned personal formatter labels.",
            },
            "name_token_resolution_evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
            "raw_arm64_instruction_words": raw_words,
            "basis": "hash-pinned primary history.re jump-table entry, five output stores, payload index loads, person.reladead sect-writer schema, and corresponding localized personal formatter branches",
            "limitations": [
                "The direct relation{code} lookup through root.helps.re is pinned for codes -1 through 5; behavior for other codes is outside the observed writer domain.",
                "The formatter reads root.ints['year'] at call time; the prototype uses its captured local year because native refresh timing remains unresolved.",
                "The separate sect-history (history.re) writer-to-archive save path, controlled original-app output, and final wrapping/layout remain unresolved.",
            ],
        }

    return {
        "method": "history.re(System.Int32[] list)",
        "dispatch_table_va": hex(table_address),
        "dispatch_value_source": "list[0] (sect-history event ID)",
        "writer_method": "person.reladead -> root.addhistorya(System.Int32[])",
        "writer_evidence_report": str(PERSON_DEATH_ANALYSIS.relative_to(PROJECT)),
        "personal_resource_evidence_report": str(PERSON_HISTORY_FORMATTER_ANALYSIS.relative_to(PROJECT)),
        "events": branches,
        "relation_labels": shared_relation_labels,
        "limitations": [
            "Each branch's five-slot output order, payload name indexes, localized StringLiteral slots/handles, relation/name token-prefix handles, and direct root.helps.re relation lookup are instruction-pinned.",
            "The separate sect-history archive destination, native year refresh timing, and controlled original-app visual output remain unknown.",
        ],
    }


def analyze_native_guest_departure_sect_history(
    binary: bytes,
    metadata: bytes,
    resources: dict[str, str],
    history_isil: str,
    writer_analysis: dict[str, object],
    token_resolution: dict[str, object],
) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    table_address = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    if table_address != 0x001A99F40:
        raise ValueError(f"history.re primary dispatch table changed: {table_address:#x}")
    if (writer_analysis.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or token_resolution.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION"):
        raise ValueError("hash-pinned guest writer or info/name token evidence is missing or targets another build")
    token_resolvers = token_resolution.get("token_resolvers", {})
    for key in ("info", "name"):
        marker = token_resolvers.get(key, {}).get("marker", {})
        slot, literal_index = NATIVE_GUEST_HISTORY_LITERAL_PINS[key]
        if marker.get("global_slot_va") != hex(slot) or marker.get("metadata_literal_index") != literal_index:
            raise ValueError(f"root.showtextwithbt {key} token marker no longer matches guest-history formatter")

    writer_events = writer_analysis.get("event_records", {})
    branches = {}
    for event_id, spec in NATIVE_GUEST_HISTORY_BRANCHES.items():
        writer = writer_events.get(f"event_{event_id}", {})
        expected_payload = [event_id, "source-person-id", "target-person-id"]
        if writer.get("root_payload") != expected_payload:
            raise ValueError(f"hash-pinned event-{event_id} root writer payload changed")
        entry_va = table_address + event_id * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target = NATIVE_BOOK_WRITTEN_BRANCH_BASE + (halfword << 2)
        if target != spec["target"]:
            raise ValueError(f"history.re event {event_id} primary dispatch target changed: {target:#x}")

        raw_words = {}
        allocation_pc = target + 0xC
        allocation_call_pc = spec["allocation_call"]
        allocation_word = read_word(binary, segments, allocation_pc)
        if (allocation_word & 0x7F80001F not in (0x52800001, 0xD2800001)
            or ((allocation_word >> 5) & 0xFFFF) != spec["array_length"]):
            raise ValueError(f"history.re event {event_id} String[] length changed")
        if branch_target(binary, segments, allocation_call_pc) != 0x00A549C4:
            raise ValueError(f"history.re event {event_id} String[] allocator call changed")
        concat_call = spec["concat_call"]
        if branch_target(binary, segments, concat_call) != 0x00E00DC8:
            raise ValueError(f"history.re event {event_id} opening segment concat target changed")
        for anchor in spec["concat_anchors"]:
            if anchor not in history_method:
                raise ValueError(f"history.re event-{event_id} calendar-opening segment order changed: {anchor}")
        raw_words.update({
            hex(target): hex(read_word(binary, segments, target)),
            hex(allocation_pc): hex(allocation_word),
            hex(allocation_call_pc): hex(read_word(binary, segments, allocation_call_pc)),
            hex(concat_call): hex(read_word(binary, segments, concat_call)),
        })

        literal_bindings = []
        for site in spec["keys"]:
            base_register = site["base_register"]
            slot = add_target(binary, site["add_pc"], base_register,
                              adrp_target(binary, site["adrp_pc"], base_register))
            if slot != site["slot_va"]:
                raise ValueError(f"history.re event {event_id} {site['key']} StringLiteral slot changed: {slot:#x}")
            load_word = read_word(binary, segments, site["load_pc"])
            expected_load = 0xF9400000 | (base_register << 5) | site["destination_register"]
            if load_word != expected_load:
                raise ValueError(f"history.re event {event_id} {site['key']} StringLiteral load changed")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal_index != site["literal_index"] or literal != site["key"]:
                raise ValueError(f"history.re event {event_id} StringLiteral changed for {site['key']}")
            call_target = branch_target(binary, segments, site["call_pc"])
            if call_target != site["expected_call_target"]:
                raise ValueError(f"history.re event {event_id} {site['key']} call target changed")
            binding = {
                "key": literal,
                "role": site["role"],
                "string_literal_slot_va": hex(slot),
                "string_literal_handle": hex(handle),
                "metadata_literal_index": literal_index,
                "lookup_instruction_vas": [hex(site["adrp_pc"]), hex(site["add_pc"]), hex(site["load_pc"])],
                "call_site_va": hex(site["call_pc"]),
                "call_target_va": hex(call_target),
                "raw_instruction_words": {
                    hex(site["adrp_pc"]): hex(read_word(binary, segments, site["adrp_pc"])),
                    hex(site["add_pc"]): hex(read_word(binary, segments, site["add_pc"])),
                    hex(site["load_pc"]): hex(load_word),
                    hex(site["call_pc"]): hex(read_word(binary, segments, site["call_pc"])),
                },
            }
            if site["role"] == "localized-resource-key":
                text = resources.get(literal)
                if not isinstance(text, str):
                    raise ValueError(f"history.re event {event_id} localized resource {literal} is missing")
                binding["localized_text"] = text
            literal_bindings.append(binding)

        for index, call_pc in spec["store_calls"].items():
            index_word = read_word(binary, segments, call_pc - 4)
            if (index_word & 0x7F80001F not in (0x52800001, 0xD2800001)
                or ((index_word >> 5) & 0xFFFF) != index):
                raise ValueError(f"history.re event {event_id} output store index changed at {call_pc - 4:#x}")
            if branch_target(binary, segments, call_pc) != 0x009465BC:
                raise ValueError(f"history.re event {event_id} String[] store call changed at {call_pc:#x}")
            raw_words[hex(call_pc - 4)] = hex(index_word)
            raw_words[hex(call_pc)] = hex(read_word(binary, segments, call_pc))

        for anchor in (spec["info_index_anchor"], spec["name_index_anchor"]):
            if anchor not in history_method:
                raise ValueError(f"history.re event-{event_id} person-ID payload index changed: {anchor}")
        if "0x00AD1D18 BR X10" not in history_method:
            raise ValueError("history.re primary dispatch instruction changed")

        segments_out = [
            "event0 + root.ints['year'].ToString() + event1 + eventt630",
            "info{list[1]} (source person name)",
            "eventt631",
            "name{list[2]} (target person name)",
        ] + (["eventt632"] if event_id == 63 else ["eventt640", "name{list[2]} (target person name)", "eventt641"])
        branches[str(event_id)] = {
            "event_id": event_id,
            "dispatch_table_entry_va": hex(entry_va),
            "dispatch_halfword": hex(halfword),
            "dispatch_branch_base_va": hex(NATIVE_BOOK_WRITTEN_BRANCH_BASE),
            "branch_target_va": hex(target),
            "writer_root_payload": expected_payload,
            "history_write_order": writer.get("history_order"),
            "input_indexes": {"source_person_id": spec["info_input_index"], "target_person_id": spec["name_input_index"]},
            "return_shape": {
                "allocated_string_array_length": spec["array_length"],
                "segments": segments_out,
                "output_store_calls": {str(index): hex(pc) for index, pc in spec["store_calls"].items()},
            },
            "localized_resource_bindings": [binding for binding in literal_bindings if binding["role"] == "localized-resource-key"],
            "dynamic_token_prefix_bindings": [binding for binding in literal_bindings if binding["role"] == "dynamic-token-prefix"],
            "token_resolution_evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
            "raw_arm64_instruction_words": raw_words,
            "basis": "hash-pinned history.re dispatch, String[] allocation and stores, info/name payload indexes, guest incident root writer schema, StringLiteral handles and localized TextAsset strings",
            "limitations": [
                "The info token displays the source person's concatenated name fields; native clickable-person styling is not reconstructed in this text prototype.",
                "The target name token uses the separate name resolver, including its censor and optional star behavior; missing person keys resolve to an empty string.",
                "The formatter reads root.ints['year'] at call time; the prototype uses its captured local year because native refresh timing remains unresolved.",
                "The event-64 checkprot injury and other preceding patrol fallout are separate from this history formatter and remain partly unresolved.",
                "The separate sect-history (history.re) writer-to-archive save path, controlled original-app output, and final wrapping/layout remain unresolved.",
            ],
        }

    return {
        "method": "history.re(System.Int32[] list)",
        "dispatch_table_va": hex(table_address),
        "dispatch_value_source": "list[0] (sect-history event ID)",
        "writer_method": "root.guestevent -> person.addhistory/root.addhistorya",
        "writer_evidence_report": str(GUEST_DEPARTURE_ANALYSIS.relative_to(PROJECT)),
        "token_resolution_evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
        "events": branches,
    }


def analyze_native_death_fly_history(binary: bytes, metadata: bytes, resources: dict[str, str],
                                     history_isil: str, death_analysis: dict[str, object]) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    dispatch_table = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    if dispatch_table != 0x001A99F40:
        raise ValueError(f"history.re dispatch table changed: {dispatch_table:#x}")

    writer_history = death_analysis.get("person_deadfly", {}).get("history", {})
    if (writer_history.get("heir_event_id") != 19 or writer_history.get("no_heir_event_id") != 20
        or writer_history.get("event_19_payload") != "[19, deceasedPersonId, heirPersonId]"
        or writer_history.get("event_20_payload") != "[20, deceasedPersonId]"):
        raise ValueError("hash-pinned person.deadfly event-19/20 payload evidence changed")

    reports = {}
    for event_id, spec in NATIVE_DEATH_FLY_HISTORY_BRANCHES.items():
        entry_va = dispatch_table + event_id * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target = NATIVE_BOOK_WRITTEN_BRANCH_BASE + (halfword << 2)
        if target != spec["target"]:
            raise ValueError(f"history.re event {event_id} dispatch target changed: {target:#x}")

        raw_words = {}
        for pc, expected in spec["expected_words"].items():
            actual = read_word(binary, segments, pc)
            if actual != expected:
                raise ValueError(
                    f"history.re event {event_id} instruction changed at {pc:#x}: "
                    f"expected {expected:#010x}, got {actual:#010x}"
                )
            raw_words[hex(pc)] = hex(actual)

        literal_bindings = []
        for site in spec["key_sites"]:
            register = site.get("register", 8)
            slot = add_target(binary, site["add_pc"], register, adrp_target(binary, site["adrp_pc"], register))
            if slot != site["slot"]:
                raise ValueError(f"history.re event {event_id} {site['key']} slot changed: {slot:#x}")
            load = read_word(binary, segments, site["load_pc"])
            if load & 31 != site["load_register"] or (load >> 5) & 31 != register:
                raise ValueError(f"history.re event {event_id} {site['key']} load register changed")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal != site["key"] or literal_index != site["literal_index"]:
                raise ValueError(
                    f"history.re event {event_id} StringLiteral changed at {slot:#x}: "
                    f"expected {site['key']}[{site['literal_index']}], got {literal}[{literal_index}]"
                )
            localized_text = resources.get(literal) if literal.startswith("event") else None
            if literal.startswith("event") and not isinstance(localized_text, str):
                raise ValueError(f"history.re event {event_id} localized resource {literal} is missing")
            literal_bindings.append({
                "key": literal,
                "localized_text": localized_text,
                "role": "localized-text" if localized_text is not None else "dynamic-reference-token-prefix",
                "string_literal_slot_va": hex(slot),
                "string_literal_handle": hex(handle),
                "metadata_literal_index": literal_index,
                "key_load_instruction_va": hex(site["load_pc"]),
            })

        call_targets = {}
        for pc, expected_target in spec["calls"].items():
            actual_target = branch_target(binary, segments, pc)
            if actual_target != expected_target:
                raise ValueError(
                    f"history.re event {event_id} call target changed at {pc:#x}: "
                    f"expected {expected_target:#x}, got {actual_target:#x}"
                )
            call_targets[hex(pc)] = hex(actual_target)

        store_indexes = {}
        for index, pc in spec["array_store_indexes"].items():
            word = read_word(binary, segments, pc)
            immediate = (word >> 5) & 0xFFFF
            if word & 0x7F80001F not in (0x52800001, 0xD2800001) or immediate != index:
                raise ValueError(f"history.re event {event_id} output store index {index} changed at {pc:#x}")
            store_indexes[str(index)] = {"instruction_va": hex(pc), "raw_word": hex(word)}

        input_reads = {name: hex(pc) for name, pc in spec["input_reads"].items()}
        for name, pc in spec["input_reads"].items():
            if read_word(binary, segments, pc) != 0x91009300 and not (event_id == 19 and name == "heir_person_id" and read_word(binary, segments, pc) == 0x9100A300):
                raise ValueError(f"history.re event {event_id} {name} payload read changed at {pc:#x}")

        text_key = f"eventt{event_id}0"
        text = resources.get(text_key)
        if not isinstance(text, str):
            raise ValueError(f"history.re event {event_id} text key {text_key} is missing")
        payload = writer_history["event_19_payload" if event_id == 19 else "event_20_payload"]
        reports[str(event_id)] = {
            "event_id": event_id,
            "method": "history.re(System.Int32[] list)",
            "dispatch_value_source": "list[0] (sect history payload element 0)",
            "dispatch_table_va": hex(dispatch_table),
            "dispatch_table_entry_va": hex(entry_va),
            "dispatch_halfword": hex(halfword),
            "branch_target_va": hex(target),
            "writer_payload": payload,
            "allocated_string_array_length": spec["array_length"],
            "current_year_source": "root.ints['year'] loaded before dispatch; captured prototype season is used for local display",
            "ordered_output_segments": spec["output_segments"],
            "resource_bindings": literal_bindings,
            "dynamic_reference_tokens": {
                "name": {
                    "token_format": "name{personId}",
                    "downstream_resolution": "root.showtextwithbt name lookup; unresolved person IDs render String.Empty",
                }
            },
            "payload_reads": input_reads,
            "output_array_stores": store_indexes,
            "localized_message_key": text_key,
            "localized_message_text": text,
            "native_call_targets": call_targets,
            "raw_arm64_instruction_words": raw_words,
            "basis": "hash-pinned history.re dispatch entry, String[] allocation, payload reads, StringLiteral handles, output stores, person.deadfly writer payload, and resources.assets TextAsset",
        }
    return {
        "method": "history.re(System.Int32[] list)",
        "writer_evidence_report": "research/evidence/native-person-death-analysis.json",
        "writer_evidence_sha256": EXPECTED_HASHES[PERSON_DEATH_ANALYSIS],
        "events": reports,
        "limitations": [
            "Native root.ints['year'] is read at formatter call time; original event-time refresh order is unverified.",
            "The separate sect-history archive destination and controlled original-app output remain unverified.",
            "ieventt190 and ieventt200 are resource candidates; these two confirmed history.re branches use eventt190 and eventt200 respectively.",
        ],
    }


def analyze_native_lifespan_pill_sect_history(binary: bytes, metadata: bytes, resources: dict[str, str],
                                              history_isil: str, pill_analysis: dict[str, object],
                                              string_isil: str,
                                              token_resolution: dict[str, object]) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    table_address = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    if table_address != NATIVE_JOB_VACANCY_SECONDARY_TABLE_BASE:
        raise ValueError(f"history.re secondary dispatch table changed: {table_address:#x}")
    table_entry_address = table_address + (93 - 67) * 2
    halfword = decode_halfword(binary, segments, table_entry_address)
    branch_target_va = NATIVE_JOB_VACANCY_BRANCH_BASE + (halfword << 2)
    if branch_target_va != 0x00ADD720:
        raise ValueError(f"history.re event 93 secondary-table target changed: {branch_target_va:#x}")

    writer = next((source for source in pill_analysis.get("sources", [])
                   if source.get("method") == "root.useitem2(System.String)"), None)
    expected_writer_instructions = {
        "0x00b959d8": "MOVZ W9, 0x5D",
        "0x00b959dc": "STR W9, [X1 + 0x20]",
        "0x00b959e8": "LDR W8, [X20 + 0x28]",
        "0x00b959ec": "STR W8, [X1 + 0x24]",
        "0x00b959f4": "BL 0xB72B70",
    }
    if (pill_analysis.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or not writer
        or writer.get("sha256") != EXPECTED_HASHES[ROOT_ISIL]
        or any(writer.get("instructions", {}).get(pc) != instruction
               for pc, instruction in expected_writer_instructions.items())
        or "The same successful branch writes event 93 to both root.addhistorya and person.addhistory."
        not in pill_analysis.get("derived_facts", [])):
        raise ValueError("hash-pinned root.useitem2 event-93 sect writer evidence changed")
    name_token = token_resolution.get("token_resolvers", {}).get("name", {})
    name_marker = name_token.get("marker", {})
    if (token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION"
        or token_resolution.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or name_token.get("token_format") != "name{personId}"
        or name_marker.get("global_slot_va") != "0x1e6e478"
        or name_marker.get("handle") != "0xa000587b"
        or name_marker.get("literal") != "name"):
        raise ValueError("hash-pinned native name-token resolver evidence changed")

    expected_words = {
        0x00ADD720: 0xF0009AA8,
        0x00ADD72C: 0x52800061,
        0x00ADD730: 0x97FDDCA5,
        0x00ADD758: 0xB0009C68, 0x00ADD75C: 0x913CC108, 0x00ADD760: 0xF9400101,
        0x00ADD79C: 0xB0009C68, 0x00ADD7A0: 0x913D0108, 0x00ADD7A4: 0xF9400101,
        0x00ADD7D4: 0xD2800001,
        0x00ADD7E8: 0x91009300,
        0x00ADD7FC: 0xB0009C88, 0x00ADD800: 0x9111E108, 0x00ADD804: 0xF9400100,
        0x00ADD808: 0xD2800002,
        0x00ADD818: 0x52800021,
        0x00ADD830: 0xD0009C68, 0x00ADD834: 0x9125A108, 0x00ADD838: 0xF9400101,
        0x00ADD850: 0x52800041,
    }
    raw_words = {}
    for address, expected in expected_words.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"history.re event 93 instruction changed at {address:#x}: "
                f"expected {expected:#010x}, got {actual:#010x}"
            )
        raw_words[hex(address)] = hex(actual)

    call_targets = {
        0x00ADD730: 0x00A549C4,
        0x00ADD774: 0x00CC027C,
        0x00ADD784: 0x00F5955C,
        0x00ADD7B0: 0x00CC027C,
        0x00ADD7C4: 0x00E00B40,
        0x00ADD7D8: 0x009465BC,
        0x00ADD7F0: 0x00F5955C,
        0x00ADD80C: 0x00DF466C,
        0x00ADD81C: 0x009465BC,
        0x00ADD844: 0x00CC027C,
        0x00ADD854: 0x009465BC,
    }
    for pc, expected in call_targets.items():
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"history.re event 93 call changed at {pc:#x}: {actual:#x}")

    string_literal_load_sites = {
        "event0": (0x00ADD758, 0x00ADD75C),
        "event1": (0x00ADD79C, 0x00ADD7A0),
        "name": (0x00ADD7FC, 0x00ADD800),
        "eventt930": (0x00ADD830, 0x00ADD834),
    }
    expected_literal_slots = {
        "event0": 0x001E6AF30,
        "event1": 0x001E6AF40,
        "name": 0x001E6E478,
        "eventt930": 0x001E6B968,
    }
    for key, (adrp_pc, add_pc) in string_literal_load_sites.items():
        address = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
        if address != expected_literal_slots[key]:
            raise ValueError(f"history.re event 93 {key} StringLiteral storage slot changed: {address:#x}")

    string_concat_three = method_body(
        string_isil,
        "System.String Concat(System.String str0, System.String str1, System.String str2)",
    )
    if "0x00E00B40 STP" not in string_concat_three:
        raise ValueError("0xE00B40 is no longer the pinned System.String.Concat(String, String, String) method")

    store_indexes = {0: 0x00ADD7D4, 1: 0x00ADD818, 2: 0x00ADD850}
    for index, pc in store_indexes.items():
        word = read_word(binary, segments, pc)
        if (word & 0x7F80001F not in (0x52800001, 0xD2800001)
            or ((word >> 5) & 0xFFFF) != index):
            raise ValueError(f"history.re event 93 output store index {index} changed at {pc:#x}")

    string_literals = (
        {"key": "event0", "slot": 0x001E6AF30, "handle": 0xA0004B29, "index": 9620, "role": "calendar-prefix"},
        {"key": "event1", "slot": 0x001E6AF40, "handle": 0xA0004B2D, "index": 9622, "role": "calendar-year-unit"},
        {"key": "name", "slot": 0x001E6E478, "handle": 0xA000587B, "index": 11325, "role": "dynamic-reference-token-prefix"},
        {"key": "eventt930", "slot": 0x001E6B968, "handle": 0xA0004DB7, "index": 9947, "role": "localized-text"},
    )
    bindings = []
    for site in string_literals:
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, site["slot"], 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if (handle != site["handle"] or literal != site["key"] or literal_index != site["index"]):
            raise ValueError(f"history.re event 93 StringLiteral changed for {site['key']}")
        text = resources.get(literal) if site["role"] == "localized-text" else None
        if site["role"] == "localized-text" and not isinstance(text, str):
            raise ValueError("history.re event 93 resource eventt930 is missing")
        bindings.append({
            "key": literal,
            "role": site["role"],
            "localized_text": text,
            "string_literal_slot_va": hex(site["slot"]),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "string_literal_load_sites": [hex(pc) for pc in string_literal_load_sites[literal]],
        })

    anchors = (
        "0x00ADD72C MOVZ W1, 0x3",
        "0x00ADD7E8 ADD X0, X24, 0x24",
        "0x00ADD80C BL 0xDF466C",
        "0x00ADD838 LDR X1, [X8]",
        "0x00ADD854 BL 0x9465BC",
    )
    for anchor in anchors:
        if anchor not in history_method:
            raise ValueError(f"history.re event-93 Cpp2IL anchor changed: {anchor}")

    return {
        "event_id": 93,
        "method": "history.re(System.Int32[] list)",
        "dispatch_table_va": hex(table_address),
        "dispatch_table_entry_va": hex(table_entry_address),
        "dispatch_table_index": 93 - 67,
        "dispatch_halfword": hex(halfword),
        "dispatch_branch_base_va": hex(NATIVE_JOB_VACANCY_BRANCH_BASE),
        "branch_target_va": hex(branch_target_va),
        "writer_payload": [93, "discipleId"],
        "writer_method": "root.useitem2(System.String) -> root.addhistorya(System.Int32[])",
        "writer_evidence_report": "research/evidence/native-lifespan-pill-analysis.json",
        "writer_evidence_sha256": EXPECTED_HASHES[LIFESPAN_PILL_ANALYSIS],
        "name_token_resolution_evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
        "name_token_resolution_evidence_sha256": EXPECTED_HASHES[TOKEN_RESOLUTION_ANALYSIS],
        "return_shape": {
            "string_array_length": 3,
            "ordered_output_segments": [
                "event0 + root.ints['year'].ToString() + event1",
                "name{list[1]} (disciple who used the pill)",
                "eventt930",
            ],
        },
        "resource_bindings": bindings,
        "name_token_resolution": "root.showtextwithbt name{personId}; missing IDs render String.Empty, and known names use root.censor plus optional onstar marker",
        "native_call_targets": {hex(pc): hex(target) for pc, target in call_targets.items()},
        "output_array_stores": {str(index): hex(pc) for index, pc in store_indexes.items()},
        "raw_arm64_instruction_words": raw_words,
        "basis": "hash-pinned secondary history.re dispatch, event-93 ARM64 branch, metadata StringLiteral handles, root.useitem2 writer report, native name-token resolver and resources.assets TextAsset",
        "limitations": [
            "The formatter reads root.ints['year'] at call time; native event-time year refresh order remains unknown.",
            "The separate sect-history archive destination and controlled original-app text layout remain unverified.",
        ],
    }


def analyze_native_tag12_survival_sect_history(binary: bytes, metadata: bytes, resources: dict[str, str],
                                                history_isil: str, death_analysis: dict[str, object],
                                                token_resolution: dict[str, object],
                                                string_isil: str) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    table_address = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    if table_address != NATIVE_JOB_VACANCY_SECONDARY_TABLE_BASE:
        raise ValueError(f"history.re secondary dispatch table changed: {table_address:#x}")
    table_entry_address = table_address + (97 - 67) * 2
    halfword = decode_halfword(binary, segments, table_entry_address)
    branch_target_va = NATIVE_JOB_VACANCY_BRANCH_BASE + (halfword << 2)
    if branch_target_va != 0x00AE07B4:
        raise ValueError(f"history.re event 97 secondary-table target changed: {branch_target_va:#x}")

    tag12 = death_analysis.get("person_lvup", {}).get("tag_12_survival", {})
    writer_sites = {
        "tag_12_sect_event_id": (0x00B43ABC, 0x52800C29),
        "tag_12_sect_event_store": (0x00B43AC0, 0xB9002029),
        "tag_12_sect_person_id_load": (0x00B43ACC, 0xB9402A68),
        "tag_12_sect_person_id_store": (0x00B43AD0, 0xB9002428),
    }
    writer_words = {}
    for key, (address, expected) in writer_sites.items():
        actual = read_word(binary, segments, address)
        if actual != expected or tag12.get("instruction_words", {}).get(key) != hex(expected):
            raise ValueError(f"person.lvup event-97 writer instruction changed at {address:#x}")
        writer_words[hex(address)] = hex(actual)
    history_call = 0x00B43AE0
    history_call_target = branch_target(binary, segments, history_call)
    if (death_analysis.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or tag12.get("history_event_id") != 97
        or tag12.get("sect_history_payload") != "[97, person.id]"
        or tag12.get("sect_history_call_site") != hex(history_call)
        or tag12.get("sect_history_helper") != hex(history_call_target)
        or history_call_target != 0x00B72B70):
        raise ValueError("hash-pinned person.lvup tag-12 event-97 sect-writer evidence changed")

    name_token = token_resolution.get("token_resolvers", {}).get("name", {})
    name_marker = name_token.get("marker", {})
    if (token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION"
        or token_resolution.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or name_token.get("token_format") != "name{personId}"
        or name_marker.get("global_slot_va") != "0x1e6e478"
        or name_marker.get("handle") != "0xa000587b"
        or name_marker.get("literal") != "name"):
        raise ValueError("hash-pinned native name-token resolver evidence changed")

    expected_words = {
        0x00AE07B4: 0x90009AA8,
        0x00AE07C0: 0x52800061,
        0x00AE07C4: 0x97FDD080,
        0x00AE07EC: 0xD0009C48, 0x00AE07F0: 0x913CC108,
        0x00AE0830: 0xD0009C48, 0x00AE0834: 0x913D0108,
        0x00AE0858: 0x940C80BA,
        0x00AE0868: 0xD2800001,
        0x00AE0890: 0xD0009C68, 0x00AE0894: 0x9111E108, 0x00AE0898: 0xF9400100,
        0x00AE08AC: 0x52800021,
        0x00AE08C4: 0xF0009C48, 0x00AE08C8: 0x91262108,
        0x00AE08E4: 0x52800041,
    }
    raw_words = dict(writer_words)
    for address, expected in expected_words.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"history.re event 97 instruction changed at {address:#x}: "
                f"expected {expected:#010x}, got {actual:#010x}"
            )
        raw_words[hex(address)] = hex(actual)

    call_targets = {
        0x00AE07C4: 0x00A549C4,
        0x00AE0808: 0x00CC027C,
        0x00AE0818: 0x00F5955C,
        0x00AE0844: 0x00CC027C,
        0x00AE0858: 0x00E00B40,
        0x00AE086C: 0x009465BC,
        0x00AE0884: 0x00F5955C,
        0x00AE08A0: 0x00DF466C,
        0x00AE08B0: 0x009465BC,
        0x00AE08D8: 0x00CC027C,
        0x00AE08E8: 0x009465BC,
        history_call: 0x00B72B70,
    }
    for pc, expected in call_targets.items():
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"history.re event 97 call changed at {pc:#x}: {actual:#x}")

    string_concat_three = method_body(
        string_isil,
        "System.String Concat(System.String str0, System.String str1, System.String str2)",
    )
    if "0x00E00B40 STP" not in string_concat_three:
        raise ValueError("0xE00B40 is no longer the pinned System.String.Concat(String, String, String) method")

    string_literal_load_sites = {
        "event0": (0x00AE07EC, 0x00AE07F0),
        "event1": (0x00AE0830, 0x00AE0834),
        "name": (0x00AE0890, 0x00AE0894),
        "eventt970": (0x00AE08C4, 0x00AE08C8),
    }
    string_literals = (
        {"key": "event0", "slot": 0x001E6AF30, "handle": 0xA0004B29, "index": 9620, "role": "calendar-prefix"},
        {"key": "event1", "slot": 0x001E6AF40, "handle": 0xA0004B2D, "index": 9622, "role": "calendar-year-unit"},
        {"key": "name", "slot": 0x001E6E478, "handle": 0xA000587B, "index": 11325, "role": "dynamic-reference-token-prefix"},
        {"key": "eventt970", "slot": 0x001E6B988, "handle": 0xA0004DBF, "index": 9951, "role": "localized-text"},
    )
    bindings = []
    for site in string_literals:
        adrp_pc, add_pc = string_literal_load_sites[site["key"]]
        slot_address = add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))
        if slot_address != site["slot"]:
            raise ValueError(f"history.re event 97 {site['key']} StringLiteral storage slot changed: {slot_address:#x}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, site["slot"], 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if (handle != site["handle"] or literal != site["key"] or literal_index != site["index"]):
            raise ValueError(f"history.re event 97 StringLiteral changed for {site['key']}")
        text = resources.get(literal) if site["role"] == "localized-text" else None
        if site["role"] == "localized-text" and not isinstance(text, str):
            raise ValueError("history.re event 97 resource eventt970 is missing")
        bindings.append({
            "key": literal,
            "role": site["role"],
            "localized_text": text,
            "string_literal_slot_va": hex(site["slot"]),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "string_literal_load_sites": [hex(adrp_pc), hex(add_pc)],
        })

    store_indexes = {0: 0x00AE0868, 1: 0x00AE08AC, 2: 0x00AE08E4}
    for index, pc in store_indexes.items():
        word = read_word(binary, segments, pc)
        if (word & 0x7F80001F not in (0x52800001, 0xD2800001)
            or ((word >> 5) & 0xFFFF) != index):
            raise ValueError(f"history.re event 97 output store index {index} changed at {pc:#x}")

    for anchor in (
        "0x00AE07C0 MOVZ W1, 0x3",
        "0x00AE087C ADD X0, X24, 0x24",
        "0x00AE08A0 BL 0xDF466C",
        "0x00AE08C8 ADD X8, X8, 0x988",
        "0x00AE08E8 BL 0x9465BC",
    ):
        if anchor not in history_method:
            raise ValueError(f"history.re event-97 Cpp2IL anchor changed: {anchor}")

    return {
        "event_id": 97,
        "method": "history.re(System.Int32[] list)",
        "dispatch_table_va": hex(table_address),
        "dispatch_table_entry_va": hex(table_entry_address),
        "dispatch_table_index": 97 - 67,
        "dispatch_halfword": hex(halfword),
        "dispatch_branch_base_va": hex(NATIVE_JOB_VACANCY_BRANCH_BASE),
        "branch_target_va": hex(branch_target_va),
        "writer_payload": [97, "personId"],
        "writer_method": "person.lvup tag-12 survival -> root.addhistorya(System.Int32[])",
        "writer_evidence_report": "research/evidence/native-person-death-analysis.json",
        "writer_evidence_sha256": EXPECTED_HASHES[PERSON_DEATH_ANALYSIS],
        "name_token_resolution_evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
        "name_token_resolution_evidence_sha256": EXPECTED_HASHES[TOKEN_RESOLUTION_ANALYSIS],
        "return_shape": {
            "string_array_length": 3,
            "ordered_output_segments": [
                "event0 + root.ints['year'].ToString() + event1",
                "name{list[1]} (disciple who survived the breakthrough)",
                "eventt970",
            ],
        },
        "resource_bindings": bindings,
        "native_call_targets": {hex(pc): hex(target) for pc, target in call_targets.items()},
        "output_array_stores": {str(index): hex(pc) for index, pc in store_indexes.items()},
        "raw_arm64_instruction_words": raw_words,
        "basis": "hash-pinned person.lvup tag-12 writer, secondary history.re dispatch, event-97 ARM64 branch, metadata StringLiteral handles, native name-token resolver and resources.assets TextAsset",
        "limitations": [
            "The formatter reads root.ints['year'] at call time; native event-time year refresh order remains unknown.",
            "The separate sect-history archive destination and controlled original-app text layout remain unverified.",
        ],
    }


def analyze_native_exile_outcome_sect_history(binary: bytes, metadata: bytes, resources: dict[str, str],
                                               history_isil: str, exile_analysis: dict[str, object],
                                               token_resolution: dict[str, object],
                                               string_isil: str) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    table_address = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    if table_address != NATIVE_JOB_VACANCY_SECONDARY_TABLE_BASE:
        raise ValueError(f"history.re secondary dispatch table changed: {table_address:#x}")
    root_history = exile_analysis.get("root_history", {})
    if (exile_analysis.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or root_history.get("storage_field") != "root.hislist at +0x190"
        or root_history.get("payload_array_length") != 2):
        raise ValueError("hash-pinned root.exile history-writer evidence changed")

    name_token = token_resolution.get("token_resolvers", {}).get("name", {})
    name_marker = name_token.get("marker", {})
    if (token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION"
        or token_resolution.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or name_token.get("token_format") != "name{personId}"
        or name_marker.get("global_slot_va") != "0x1e6e478"
        or name_marker.get("handle") != "0xa000587b"
        or name_marker.get("literal") != "name"):
        raise ValueError("hash-pinned native name-token resolver evidence changed")

    specs = {
        105: {
            "branch": 0x00ADC420,
            "resource": "eventt1050",
            "text": "被掌門逐出師門。他痛哭流涕，一步三回頭的下了山",
            "literal_slot": 0x001E6AFE0,
            "literal_handle": 0xA0004B55,
            "literal_index": 9642,
            "instructions": {
                0x00ADC420: 0x90009AC8, 0x00ADC42C: 0x52800061, 0x00ADC430: 0x97FDE165,
                0x00ADC458: 0xD0009C68, 0x00ADC45C: 0x913CC108,
                0x00ADC49C: 0xD0009C68, 0x00ADC4A0: 0x913D0108,
                0x00ADC4C4: 0x940C919F, 0x00ADC4D4: 0xD2800001,
                0x00ADC4FC: 0xD0009C88, 0x00ADC500: 0x9111E108, 0x00ADC508: 0xD2800002,
                0x00ADC518: 0x52800021, 0x00ADC530: 0xD0009C68, 0x00ADC534: 0x913F8108,
                0x00ADC550: 0x52800041,
            },
            "calls": {
                0x00ADC430: 0x00A549C4, 0x00ADC474: 0x00CC027C, 0x00ADC484: 0x00F5955C,
                0x00ADC4B0: 0x00CC027C, 0x00ADC4C4: 0x00E00B40, 0x00ADC4D8: 0x009465BC,
                0x00ADC4F0: 0x00F5955C, 0x00ADC50C: 0x00DF466C, 0x00ADC51C: 0x009465BC,
                0x00ADC544: 0x00CC027C, 0x00ADC554: 0x009465BC,
            },
            "key_load_sites": {
                "event0": (0x00ADC458, 0x00ADC45C), "event1": (0x00ADC49C, 0x00ADC4A0),
                "name": (0x00ADC4FC, 0x00ADC500), "eventt1050": (0x00ADC530, 0x00ADC534),
            },
            "store_indexes": {0: 0x00ADC4D4, 1: 0x00ADC518, 2: 0x00ADC550},
            "anchors": (
                "0x00ADC42C MOVZ W1, 0x3", "0x00ADC4E8 ADD X0, X24, 0x24",
                "0x00ADC50C BL 0xDF466C", "0x00ADC554 BL 0x9465BC",
            ),
        },
        106: {
            "branch": 0x00ADF854,
            "resource": "eventt1060",
            "text": "被掌門逐出師門。他離去前一言不發，眼神中似有恨意",
            "literal_slot": 0x001E6AFE8,
            "literal_handle": 0xA0004B57,
            "literal_index": 9643,
            "instructions": {
                0x00ADF854: 0xB0009AA8, 0x00ADF860: 0x52800061, 0x00ADF864: 0x97FDD458,
                0x00ADF88C: 0xF0009C48, 0x00ADF890: 0x913CC108,
                0x00ADF8D0: 0xF0009C48, 0x00ADF8D4: 0x913D0108,
                0x00ADF8F8: 0x940C8492, 0x00ADF908: 0xD2800001,
                0x00ADF930: 0xF0009C68, 0x00ADF934: 0x9111E108, 0x00ADF93C: 0xD2800002,
                0x00ADF94C: 0x52800021, 0x00ADF964: 0xF0009C48, 0x00ADF968: 0x913FA108,
                0x00ADF984: 0x52800041,
            },
            "calls": {
                0x00ADF864: 0x00A549C4, 0x00ADF8A8: 0x00CC027C, 0x00ADF8B8: 0x00F5955C,
                0x00ADF8E4: 0x00CC027C, 0x00ADF8F8: 0x00E00B40, 0x00ADF90C: 0x009465BC,
                0x00ADF924: 0x00F5955C, 0x00ADF940: 0x00DF466C, 0x00ADF950: 0x009465BC,
                0x00ADF978: 0x00CC027C, 0x00ADF988: 0x009465BC,
            },
            "key_load_sites": {
                "event0": (0x00ADF88C, 0x00ADF890), "event1": (0x00ADF8D0, 0x00ADF8D4),
                "name": (0x00ADF930, 0x00ADF934), "eventt1060": (0x00ADF964, 0x00ADF968),
            },
            "store_indexes": {0: 0x00ADF908, 1: 0x00ADF94C, 2: 0x00ADF984},
            "anchors": (
                "0x00ADF860 MOVZ W1, 0x3", "0x00ADF91C ADD X0, X24, 0x24",
                "0x00ADF940 BL 0xDF466C", "0x00ADF988 BL 0x9465BC",
            ),
        },
    }
    shared_literals = {
        "event0": (0x001E6AF30, 0xA0004B29, 9620),
        "event1": (0x001E6AF40, 0xA0004B2D, 9622),
        "name": (0x001E6E478, 0xA000587B, 11325),
    }
    string_concat_three = method_body(
        string_isil,
        "System.String Concat(System.String str0, System.String str1, System.String str2)",
    )
    if "0x00E00B40 STP" not in string_concat_three:
        raise ValueError("0xE00B40 is no longer the pinned System.String.Concat(String, String, String) method")

    reports = {}
    for event_id, spec in specs.items():
        payload = root_history.get(f"event_{event_id}_payload")
        if payload != [event_id, "root.exile num"]:
            raise ValueError(f"hash-pinned root.exile event-{event_id} payload changed: {payload}")
        table_entry_address = table_address + (event_id - 67) * 2
        halfword = decode_halfword(binary, segments, table_entry_address)
        branch_target_va = NATIVE_JOB_VACANCY_BRANCH_BASE + (halfword << 2)
        if branch_target_va != spec["branch"]:
            raise ValueError(f"history.re event {event_id} dispatch target changed: {branch_target_va:#x}")

        raw_words = {}
        for address, expected in spec["instructions"].items():
            actual = read_word(binary, segments, address)
            if actual != expected:
                raise ValueError(
                    f"history.re event {event_id} instruction changed at {address:#x}: "
                    f"expected {expected:#010x}, got {actual:#010x}"
                )
            raw_words[hex(address)] = hex(actual)
        for pc, expected in spec["calls"].items():
            actual = branch_target(binary, segments, pc)
            if actual != expected:
                raise ValueError(f"history.re event {event_id} call changed at {pc:#x}: {actual:#x}")
        if not isinstance(resources.get(spec["resource"]), str) or resources[spec["resource"]] != spec["text"]:
            raise ValueError(f"history.re event {event_id} localized resource changed for {spec['resource']}")

        bindings = []
        for key, (slot, expected_handle, expected_index) in shared_literals.items():
            load_sites = spec["key_load_sites"][key]
            actual_slot = add_target(binary, load_sites[1], 8, adrp_target(binary, load_sites[0], 8))
            if actual_slot != slot:
                raise ValueError(f"history.re event {event_id} {key} StringLiteral slot changed: {actual_slot:#x}")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if handle != expected_handle or literal != key or literal_index != expected_index:
                raise ValueError(f"history.re event {event_id} shared StringLiteral changed for {key}")
            bindings.append({
                "key": key, "role": "dynamic-reference-token-prefix" if key == "name" else "calendar-format-key",
                "string_literal_slot_va": hex(slot), "string_literal_handle": hex(handle),
                "metadata_literal_index": literal_index,
                "string_literal_load_sites": [hex(pc) for pc in load_sites],
            })
        event_sites = spec["key_load_sites"][spec["resource"]]
        slot = add_target(binary, event_sites[1], 8, adrp_target(binary, event_sites[0], 8))
        if slot != spec["literal_slot"]:
            raise ValueError(f"history.re event {event_id} event-text StringLiteral slot changed: {slot:#x}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if handle != spec["literal_handle"] or literal != spec["resource"] or literal_index != spec["literal_index"]:
            raise ValueError(f"history.re event {event_id} localized StringLiteral changed")
        bindings.append({
            "key": literal, "role": "localized-text", "localized_text": resources[literal],
            "string_literal_slot_va": hex(slot), "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "string_literal_load_sites": [hex(pc) for pc in event_sites],
        })

        for index, pc in spec["store_indexes"].items():
            word = read_word(binary, segments, pc)
            if (word & 0x7F80001F not in (0x52800001, 0xD2800001)
                or ((word >> 5) & 0xFFFF) != index):
                raise ValueError(f"history.re event {event_id} output store index {index} changed at {pc:#x}")
        for anchor in spec["anchors"]:
            if anchor not in history_method:
                raise ValueError(f"history.re event-{event_id} Cpp2IL anchor changed: {anchor}")

        reports[str(event_id)] = {
            "event_id": event_id,
            "method": "history.re(System.Int32[] list)",
            "dispatch_table_va": hex(table_address),
            "dispatch_table_entry_va": hex(table_entry_address),
            "dispatch_table_index": event_id - 67,
            "dispatch_halfword": hex(halfword),
            "dispatch_branch_base_va": hex(NATIVE_JOB_VACANCY_BRANCH_BASE),
            "branch_target_va": hex(branch_target_va),
            "writer_payload": [event_id, "expelledDiscipleId"],
            "writer_payload_native_form": payload,
            "writer_method": "root.exile -> root.addhistorya(System.Int32[])",
            "writer_evidence_report": str(EXILE_OUTCOME_ANALYSIS.relative_to(PROJECT)),
            "writer_evidence_sha256": EXPECTED_HASHES[EXILE_OUTCOME_ANALYSIS],
            "name_token_resolution_evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
            "name_token_resolution_evidence_sha256": EXPECTED_HASHES[TOKEN_RESOLUTION_ANALYSIS],
            "return_shape": {
                "string_array_length": 3,
                "ordered_output_segments": [
                    "event0 + root.ints['year'].ToString() + event1",
                    "name{list[1]} (disciple expelled by the sect)",
                    spec["resource"],
                ],
            },
            "resource_bindings": bindings,
            "native_call_targets": {hex(pc): hex(target) for pc, target in spec["calls"].items()},
            "output_array_stores": {str(index): hex(pc) for index, pc in spec["store_indexes"].items()},
            "raw_arm64_instruction_words": raw_words,
            "basis": "hash-pinned root.exile writer report, secondary history.re dispatch, branch instructions, metadata StringLiteral handles, native name-token resolver and resources.assets TextAsset",
            "limitations": [
                "The formatter reads root.ints['year'] at call time; native event-time year refresh order remains unknown.",
                "The separate sect-history archive destination and controlled original-app text layout remain unverified.",
            ],
        }
    return {
        "method": "history.re(System.Int32[] list)",
        "writer_evidence_report": str(EXILE_OUTCOME_ANALYSIS.relative_to(PROJECT)),
        "writer_evidence_sha256": EXPECTED_HASHES[EXILE_OUTCOME_ANALYSIS],
        "events": reports,
        "limitations": [
            "Both event 105/106 branches use the prototype's captured local year because native root.ints['year'] refresh timing remains unknown.",
            "The separate sect-history archive destination and controlled original-app output remain unverified.",
        ],
    }


def analyze_native_job_vacancy_history(binary: bytes, metadata: bytes, resources: dict[str, str],
                                       history_isil: str, death_analysis: dict[str, object],
                                       job_role_analysis: dict[str, object], string_isil: str) -> dict[str, object]:
    segments = macho_segments(binary)
    history_method = method_body(history_isil, "System.String[] re(System.Int32[] list)")
    if death_analysis.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]:
        raise ValueError("hash-pinned person.deadfly evidence targets another UnityFramework")
    dispatch_words = {
        0x00AD93E0: 0x51010D09, 0x00AD93E4: 0x7101113F, 0x00AD93E8: 0x54043C68,
        0x00AD93EC: 0x90007E0A, 0x00AD93F0: 0x913F194A, 0x00AD93F4: 0x1000008B,
        0x00AD93F8: 0x7869794C, 0x00AD93FC: 0x8B0C096B, 0x00AD9400: 0xD61F0160,
    }
    raw_words = {}
    for address, expected in {**dispatch_words, **NATIVE_JOB_VACANCY_WORDS}.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(
                f"history.re event 74 instruction changed at {address:#x}: "
                f"expected {expected:#010x}, got {actual:#010x}"
            )
        raw_words[hex(address)] = hex(actual)

    table_address = add_target(binary, 0x00AD93F0, 10, adrp_target(binary, 0x00AD93EC, 10))
    if table_address != NATIVE_JOB_VACANCY_SECONDARY_TABLE_BASE:
        raise ValueError(f"history.re secondary dispatch table changed: {table_address:#x}")
    table_entry_address = table_address + (NATIVE_JOB_VACANCY_EVENT_ID - 67) * 2
    halfword = decode_halfword(binary, segments, table_entry_address)
    branch_target_va = NATIVE_JOB_VACANCY_BRANCH_BASE + (halfword << 2)
    if branch_target_va != NATIVE_JOB_VACANCY_BRANCH_TARGET:
        raise ValueError(f"history.re event 74 secondary-table target changed: {branch_target_va:#x}")

    writer_cleanup = death_analysis.get("person_deadfly", {}).get("job_cleanup", {})
    if writer_cleanup != {
        "condition": "person._job >= 2",
        "event_id": NATIVE_JOB_VACANCY_EVENT_ID,
        "event_payload": "[74, nativeJobCode]",
        "remove_mapping_call": "root.setjob(nativeJobCode, -1)",
        "new_job_code": 0,
    }:
        raise ValueError("hash-pinned person.deadfly event-74 writer evidence changed")

    role_decoder = job_role_analysis.get("method_evidence", {}).get("role_title_decoder", {})
    if (job_role_analysis.get("target", {}).get("framework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or role_decoder.get("name") != "root.rejob(System.Int32 job)"
        or role_decoder.get("entry") != "0x00B91CFC"):
        raise ValueError("native root.rejob title evidence is missing or targets another UnityFramework")

    key_sites = []
    key_lookup_words = {
        "event0": (0x00ADDEAC, 0x00ADDEB0, 0x00ADDEB4, (0xB0009C68, 0x913CC108, 0xF9400101)),
        "event1": (0x00ADDF0C, 0x00ADDF10, 0x00ADDF14, (0xB0009C68, 0x913D0108, 0xF9400101)),
        "colorred": (0x00ADDF44, 0x00ADDF48, 0x00ADDF4C, (0x90009C68, 0x912A2108, 0xF9400101)),
        "eventt740": (0x00ADDFB4, 0x00ADDFB8, 0x00ADDFBC, (0xD0009C68, 0x9120E108, 0xF9400101)),
        "color": (0x00ADDFEC, 0x00ADDFF0, 0x00ADDFF4, (0x90009C68, 0x912A0108, 0xF9400101)),
    }
    for site in NATIVE_JOB_VACANCY_KEY_SITES:
        text = resources.get(site["key"])
        if not isinstance(text, str):
            raise ValueError(f"history.re event 74 resource {site['key']} is missing")
        adrp_pc, add_pc, load_pc, expected_words = key_lookup_words[site["key"]]
        actual_words = tuple(read_word(binary, segments, pc) for pc in (adrp_pc, add_pc, load_pc))
        if actual_words != expected_words:
            raise ValueError(f"history.re event 74 {site['key']} lookup instructions changed")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, site["slot"], 8))[0]
        literal_index, literal = decode_string_literal_handle(metadata, handle)
        if (handle != site["handle"] or literal != site["key"]
            or literal_index != site["literal_index"]):
            raise ValueError(f"history.re event 74 StringLiteral changed for {site['key']}")
        key_sites.append({
            "key": literal,
            "role": site["role"],
            "localized_text": text,
            "string_literal_slot_va": hex(site["slot"]),
            "string_literal_handle": hex(handle),
            "metadata_literal_index": literal_index,
            "lookup_static_field_va": hex(add_target(binary, add_pc, 8, adrp_target(binary, adrp_pc, 8))),
            "lookup_instruction_vas": [hex(adrp_pc), hex(add_pc), hex(load_pc)],
        })

    for index, pc in NATIVE_JOB_VACANCY_ARRAY_STORE_INDEX_SITES.items():
        word = read_word(binary, segments, pc)
        immediate = (word >> 5) & 0xFFFF
        if word & 0x7F80001F not in (0x52800001, 0xD2800001) or immediate != index:
            raise ValueError(f"history.re event 74 output store index {index} changed at {pc:#x}")
    output_store_calls = {
        **{pc + 4: 0x009465BC for pc in NATIVE_JOB_VACANCY_ARRAY_STORE_INDEX_SITES.values()},
        0x00ADE030: 0x009465BC,
    }
    for pc, expected_target in output_store_calls.items():
        actual_target = branch_target(binary, segments, pc)
        if actual_target != expected_target:
            raise ValueError(f"history.re event 74 array-store call changed at {pc:#x}: {actual_target:#x}")
    if 0x00ADE01C not in [int(address, 16) for address in raw_words]:
        raise ValueError("history.re event 74 String.Concat call anchor is missing")
    string_concat_array = method_body(string_isil, "System.String Concat(System.String[] values)")
    if "0x00E00EB4 STP" not in string_concat_array:
        raise ValueError("0xE00EB4 is no longer the pinned System.String.Concat(String[]) method")

    anchors = (
        "0x00AD93E0 SUB W9, W8, 0x43",
        "0x00AD93E4 CMP W9, 0x44",
        "0x00AD93F8 LDRH W12, [X10, X9, LSL #1]",
        "0x00AD93FC ADD X11, X11, X12, 0x2, LSL",
        "0x00AD9400 BR X11",
        "0x00ADDF88 LDR W1, [X24 + 0x24]",
        "0x00ADDF90 BL 0xB91CFC",
        "0x00ADE01C BL 0xE00EB4",
    )
    for anchor in anchors:
        if anchor not in history_method:
            raise ValueError(f"history.re event-74 Cpp2IL anchor changed: {anchor}")

    return {
        "event_id": NATIVE_JOB_VACANCY_EVENT_ID,
        "method": "history.re(System.Int32[] list)",
        "dispatch_value_source": "list[0] (sect history payload element 0)",
        "dispatch_table_va": hex(table_address),
        "dispatch_table_entry_va": hex(table_entry_address),
        "dispatch_table_index": NATIVE_JOB_VACANCY_EVENT_ID - 67,
        "dispatch_halfword": hex(halfword),
        "dispatch_branch_base_va": hex(NATIVE_JOB_VACANCY_BRANCH_BASE),
        "branch_target_va": hex(branch_target_va),
        "writer_payload": writer_cleanup["event_payload"],
        "writer_condition": writer_cleanup["condition"],
        "job_code_source": "person._job copied to list[1] before root.setjob clears the assignment",
        "root_rejob_title_decoder": {
            "method": role_decoder["name"],
            "entry_va": role_decoder["entry"],
            "evidence_report": "research/evidence/native-job-role-analysis.json",
            "supported_core_codes": role_decoder.get("core_codes", []),
            "supported_role_families": role_decoder.get("title_families", []),
            "unknown_codes": "not rendered by the prototype",
        },
        "return_shape": {
            "outer_string_array_length": 1,
            "inner_string_array_length": 7,
            "inner_segments": [
                {"index": 0, "composition": "event0"},
                {"index": 1, "composition": "root.ints['year'].ToString()"},
                {"index": 2, "composition": "event1"},
                {"index": 3, "composition": "colorred"},
                {"index": 4, "composition": "root.rejob(list[1])"},
                {"index": 5, "composition": "eventt740"},
                {"index": 6, "composition": "color"},
            ],
            "joined_string_method": "System.String Concat(System.String[] values)",
            "joined_string_call_va": "0x00ADE01C",
            "outer_array_store_index": 0,
        },
        "resource_bindings": key_sites,
        "output_array_store_indexes": {str(index): hex(pc) for index, pc in NATIVE_JOB_VACANCY_ARRAY_STORE_INDEX_SITES.items()},
        "output_array_store_calls": {hex(pc): hex(target) for pc, target in output_store_calls.items()},
        "native_call_targets": {
            "0x00ADDF90": "0x00B91CFC",
            "0x00ADE01C": "0x00E00EB4",
        },
        "raw_arm64_instruction_words": raw_words,
        "basis": "hash-pinned secondary history.re dispatch table, event-74 branch words, StringLiteral handles, native role decoder, death-cleanup writer payload, and resources.assets TextAsset",
        "limitations": [
            "The formatter reads root.ints['year'] at call time; original event-time refresh order is unknown.",
            "The separate sect-history archive destination and controlled original-app rendering remain unverified.",
            "The prototype renders only role codes mapped by the pinned root.rejob title families.",
        ],
    }


def analyze_native_adday_guest_personal_history_formatter(
    binary: bytes, metadata: bytes, resources: dict[str, object], info_history_isil: str,
    history_isil: str,
) -> dict[str, object]:
    segments = macho_segments(binary)
    sites = [
        {"event_id": 566, "key": "event0", "adrp": 0x00B0638C, "add": 0x00B06390, "load": 0x00B06394,
         "slot": 0x01E6AF30, "literal_index": 9620, "helper_pc": 0x00B063A8, "helper": 0x00CC027C, "register": 1},
        {"event_id": 566, "key": "event1", "adrp": 0x00B063D8, "add": 0x00B063DC, "load": 0x00B063E0,
         "slot": 0x01E6AF40, "literal_index": 9622, "helper_pc": 0x00B063EC, "helper": 0x00CC027C, "register": 1},
        {"event_id": 566, "key": "name", "adrp": 0x00B06434, "add": 0x00B06438, "load": 0x00B0643C,
         "slot": 0x01E6E478, "literal_index": 11325, "helper_pc": 0x00B06444, "helper": 0x00DF466C, "register": 0},
        {"event_id": 566, "key": "eventt5630", "adrp": 0x00B06468, "add": 0x00B0646C, "load": 0x00B06470,
         "slot": 0x01E6B6D8, "literal_index": 9865, "helper_pc": 0x00B0647C, "helper": 0x00CC027C, "register": 1},
        {"event_id": 566, "key": "stype7", "adrp": 0x00B064AC, "add": 0x00B064B0, "load": 0x00B064B4,
         "slot": 0x01E702F0, "literal_index": 12300, "helper_pc": 0x00B064BC, "helper": 0x00DF466C, "register": 0},
        {"event_id": 568, "key": "event0", "adrp": 0x00B0654C, "add": 0x00B06550, "load": 0x00B06554,
         "slot": 0x01E6AF30, "literal_index": 9620, "helper_pc": 0x00B06568, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "event1", "adrp": 0x00B065B4, "add": 0x00B065B8, "load": 0x00B065BC,
         "slot": 0x01E6AF40, "literal_index": 9622, "helper_pc": 0x00B065C8, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "eventt5650", "adrp": 0x00B065EC, "add": 0x00B065F0, "load": 0x00B065F4,
         "slot": 0x01E6B6F0, "literal_index": 9868, "helper_pc": 0x00B06600, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "stype7", "adrp": 0x00B0663C, "add": 0x00B06640, "load": 0x00B06644,
         "slot": 0x01E702F0, "literal_index": 12300, "helper_pc": 0x00B0664C, "helper": 0x00DF466C, "register": 0},
        {"event_id": 568, "key": "eventt5651", "adrp": 0x00B06688, "add": 0x00B0668C, "load": 0x00B06690,
         "slot": 0x01E6B6F8, "literal_index": 9869, "helper_pc": 0x00B0669C, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "name", "adrp": 0x00B066EC, "add": 0x00B066F0, "load": 0x00B066F4,
         "slot": 0x01E6E478, "literal_index": 11325, "helper_pc": 0x00B066FC, "helper": 0x00DF466C, "register": 0},
        {"event_id": 568, "key": "eventt5652", "adrp": 0x00B06720, "add": 0x00B06724, "load": 0x00B06728,
         "slot": 0x01E6B700, "literal_index": 9870, "helper_pc": 0x00B06734, "helper": 0x00CC027C, "register": 1},
    ]
    evidence_sites = []
    for site in sites:
        slot = add_target(binary, site["add"], 8, adrp_target(binary, site["adrp"], 8))
        if slot != site["slot"]:
            raise ValueError(f"event {site['event_id']} {site['key']} global slot changed: {slot:#x}")
        for pc, operation in ((site["adrp"], "ADRP X8,"), (site["add"], "ADD X8, X8,"),
                              (site["load"], f"LDR X{site['register']}, [X8]")):
            anchor = f"0x{pc:08X} {operation}"
            if anchor not in info_history_isil:
                raise ValueError(f"event {site['event_id']} {site['key']} instruction anchor changed: {anchor}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, key = decode_string_literal_handle(metadata, handle)
        if key != site["key"] or literal_index != site["literal_index"]:
            raise ValueError(f"event {site['event_id']} StringLiteral mismatch at {slot:#x}: {key!r}[{literal_index}]")
        helper = branch_target(binary, segments, site["helper_pc"])
        if helper != site["helper"]:
            raise ValueError(f"event {site['event_id']} {key} helper changed: {helper:#x}")
        if key.startswith("eventt") and not isinstance(resources.get(key), str):
            raise ValueError(f"event {site['event_id']} TextAsset resource {key} is missing")
        evidence_sites.append({
            "event_id": site["event_id"], "key": key,
            "instructions": [hex(site["adrp"]), hex(site["add"]), hex(site["load"])],
            "slot_va": hex(slot), "string_literal_handle": hex(handle),
            "literal_index": literal_index, "reference_helper_call": hex(site["helper_pc"]),
            "reference_helper_target": hex(helper),
        })

    for type1 in range(9):
        if not isinstance(resources.get(f"stype7{type1}"), str):
            raise ValueError(f"native guest species resource stype7{type1} is missing")

    def require_helper(pc: int, expected: int) -> None:
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"native guest formatter helper at {pc:#x} changed: {actual:#x}")

    def require_array_index(pc: int, index: int) -> None:
        expected_words = {
            0x52800000 | (index << 5) | 1,  # MOVZ W1, index
            0xD2800000 | (index << 5) | 1,  # MOVZ X1, index
        }
        if read_word(binary, segments, pc) not in expected_words:
            raise ValueError(f"native guest formatter output index at {pc:#x} changed")
        require_helper(pc + 4, 0x009465BC)  # Array.Set(index, value)

    require_array_index(0x00B06410, 0)
    require_array_index(0x00B06450, 1)
    require_array_index(0x00B064F0, 2)
    require_array_index(0x00B06578, 0)
    require_array_index(0x00B0659C, 1)
    require_array_index(0x00B065D4, 2)
    require_array_index(0x00B0660C, 3)
    require_array_index(0x00B06670, 4)
    require_array_index(0x00B066A8, 5)
    require_helper(0x00B064D4, 0x00CC027C)  # localize stype7 + nativeType1
    require_helper(0x00B064E4, 0x00DF466C)  # concatenate eventt5630 + species
    require_helper(0x00B06664, 0x00CC027C)  # localize stype7 + nativeType1
    require_helper(0x00B066B8, 0x00E00EB4)  # concatenate the six scratch segments
    require_array_index(0x00B066C8, 0)
    require_array_index(0x00B06708, 1)
    require_array_index(0x00B06740, 2)

    sect_dispatch_table = add_target(binary, 0x00AE1B88, 9, adrp_target(binary, 0x00AE1B84, 9))
    if sect_dispatch_table != 0x001A9A050:
        raise ValueError(f"history.re adday guest dispatch table changed: {sect_dispatch_table:#x}")
    for anchor in (
        "0x00AE1B78 SUB W8, W8, 0x88",
        "0x00AE1B7C CMP W8, 0x1B4",
        "0x00AE1B84 ADRP X9,",
        "0x00AE1B88 ADD X9, X9, 0x50",
        "0x00AE1B8C ADR X10, 0xFFFFFFFFFFFF8BE0",
        "0x00AE1B90 LDRH W11, [X9, X8, LSL #1]",
        "0x00AE1B94 ADD X10, X10, X11, 0x2, LSL",
    ):
        if anchor not in history_isil:
            raise ValueError(f"history.re adday guest dispatch anchor changed: {anchor}")

    def decode_adr_target(pc: int) -> int:
        word = read_word(binary, segments, pc)
        immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 0x3)
        if immediate & (1 << 20):
            immediate -= 1 << 21
        return pc + immediate

    sect_relative_base = decode_adr_target(0x00AE1B8C)
    if sect_relative_base != 0x00ADA76C:
        raise ValueError(f"history.re adday guest dispatch base changed: {sect_relative_base:#x}")
    sect_targets = {}
    for event_id, expected_target in ((566, 0x00AE765C), (568, 0x00AE2890)):
        entry_va = sect_dispatch_table + (event_id - 0x88) * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target = sect_relative_base + (halfword << 2)
        if target != expected_target:
            raise ValueError(f"history.re sect event {event_id} target changed: {target:#x}")
        sect_targets[str(event_id)] = {
            "index": event_id - 0x88,
            "entry_va": hex(entry_va),
            "halfword": hex(halfword),
            "target": hex(target),
        }

    sect_sites = [
        {"event_id": 566, "key": "event0", "adrp": 0x00AE7694, "add": 0x00AE7698, "load": 0x00AE769C,
         "slot": 0x01E6AF30, "literal_index": 9620, "helper_pc": 0x00AE76B0, "helper": 0x00CC027C, "register": 1},
        {"event_id": 566, "key": "event1", "adrp": 0x00AE76D8, "add": 0x00AE76DC, "load": 0x00AE76E0,
         "slot": 0x01E6AF40, "literal_index": 9622, "helper_pc": 0x00AE76EC, "helper": 0x00CC027C, "register": 1},
        {"event_id": 566, "key": "name", "adrp": 0x00AE7738, "add": 0x00AE773C, "load": 0x00AE7740,
         "slot": 0x01E6E478, "literal_index": 11325, "helper_pc": 0x00AE7748, "helper": 0x00DF466C, "register": 0},
        {"event_id": 566, "key": "eventt5630", "adrp": 0x00AE776C, "add": 0x00AE7770, "load": 0x00AE7774,
         "slot": 0x01E6B6D8, "literal_index": 9865, "helper_pc": 0x00AE7780, "helper": 0x00CC027C, "register": 1},
        {"event_id": 566, "key": "stype7", "adrp": 0x00AE77B4, "add": 0x00AE77B8, "load": 0x00AE77BC,
         "slot": 0x01E702F0, "literal_index": 12300, "helper_pc": 0x00AE77C4, "helper": 0x00DF466C, "register": 0},
        {"event_id": 568, "key": "event0", "adrp": 0x00AE28D8, "add": 0x00AE28DC, "load": 0x00AE28E0,
         "slot": 0x01E6AF30, "literal_index": 9620, "helper_pc": 0x00AE28F4, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "event1", "adrp": 0x00AE2938, "add": 0x00AE293C, "load": 0x00AE2940,
         "slot": 0x01E6AF40, "literal_index": 9622, "helper_pc": 0x00AE294C, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "eventt5650", "adrp": 0x00AE2970, "add": 0x00AE2974, "load": 0x00AE2978,
         "slot": 0x01E6B6F0, "literal_index": 9868, "helper_pc": 0x00AE2984, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "stype7", "adrp": 0x00AE29C4, "add": 0x00AE29C8, "load": 0x00AE29CC,
         "slot": 0x01E702F0, "literal_index": 12300, "helper_pc": 0x00AE29D4, "helper": 0x00DF466C, "register": 0},
        {"event_id": 568, "key": "eventt5651", "adrp": 0x00AE2A10, "add": 0x00AE2A14, "load": 0x00AE2A18,
         "slot": 0x01E6B6F8, "literal_index": 9869, "helper_pc": 0x00AE2A24, "helper": 0x00CC027C, "register": 1},
        {"event_id": 568, "key": "name", "adrp": 0x00AE2A78, "add": 0x00AE2A7C, "load": 0x00AE2A80,
         "slot": 0x01E6E478, "literal_index": 11325, "helper_pc": 0x00AE2A88, "helper": 0x00DF466C, "register": 0},
        {"event_id": 568, "key": "eventt5652", "adrp": 0x00AE2AAC, "add": 0x00AE2AB0, "load": 0x00AE2AB4,
         "slot": 0x01E6B700, "literal_index": 9870, "helper_pc": 0x00AE2AC0, "helper": 0x00CC027C, "register": 1},
    ]
    sect_evidence_sites = []
    for site in sect_sites:
        slot = add_target(binary, site["add"], 8, adrp_target(binary, site["adrp"], 8))
        if slot != site["slot"]:
            raise ValueError(f"sect event {site['event_id']} {site['key']} global slot changed: {slot:#x}")
        for pc, operation in ((site["adrp"], f"ADRP X8,"), (site["add"], "ADD X8, X8,"),
                              (site["load"], f"LDR X{site['register']}, [X8]")):
            anchor = f"0x{pc:08X} {operation}"
            if anchor not in history_isil:
                raise ValueError(f"sect event {site['event_id']} {site['key']} instruction anchor changed: {anchor}")
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, key = decode_string_literal_handle(metadata, handle)
        if key != site["key"] or literal_index != site["literal_index"]:
            raise ValueError(f"sect event {site['event_id']} StringLiteral mismatch at {slot:#x}: {key!r}[{literal_index}]")
        helper = branch_target(binary, segments, site["helper_pc"])
        if helper != site["helper"]:
            raise ValueError(f"sect event {site['event_id']} {key} helper changed: {helper:#x}")
        if key.startswith("eventt") and not isinstance(resources.get(key), str):
            raise ValueError(f"sect event {site['event_id']} TextAsset resource {key} is missing")
        sect_evidence_sites.append({
            "event_id": site["event_id"], "key": key,
            "instructions": [hex(site["adrp"]), hex(site["add"]), hex(site["load"])],
            "slot_va": hex(slot), "string_literal_handle": hex(handle),
            "literal_index": literal_index, "reference_helper_call": hex(site["helper_pc"]),
            "reference_helper_target": hex(helper),
        })

    def require_sect_helper(pc: int, expected: int) -> None:
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"sect guest formatter helper at {pc:#x} changed: {actual:#x}")

    def require_sect_array_index(pc: int, index: int) -> None:
        expected_words = {
            0x52800000 | (index << 5) | 1,
            0xD2800000 | (index << 5) | 1,
        }
        if read_word(binary, segments, pc) not in expected_words:
            raise ValueError(f"sect guest formatter array index at {pc:#x} changed")
        require_sect_helper(pc + 4, 0x009465BC)

    for pc, index in ((0x00AE7710, 0), (0x00AE7754, 1), (0x00AE77F8, 2),
                      (0x00AE2904, 0), (0x00AE2920, 1), (0x00AE2958, 2),
                      (0x00AE2990, 3), (0x00AE29F8, 4), (0x00AE2A30, 5),
                      (0x00AE2A50, 0), (0x00AE2A94, 1), (0x00AE2ACC, 2)):
        require_sect_array_index(pc, index)
    require_sect_helper(0x00AE77DC, 0x00CC027C)
    require_sect_helper(0x00AE77EC, 0x00DF466C)
    require_sect_helper(0x00AE29EC, 0x00CC027C)
    require_sect_helper(0x00AE2A40, 0x00E00EB4)
    for type1 in range(9):
        if not isinstance(resources.get(f"stype7{type1}"), str):
            raise ValueError(f"native sect guest species resource stype7{type1} is missing")

    sect_formatter = {
        "source": "hash-pinned history.re jump table, raw ARM64 StringLiteral slots, matching IL2CPP metadata, resources.assets TextAsset, and array index writes",
        "dispatch_table_va": hex(sect_dispatch_table),
        "relative_base_va": hex(sect_relative_base),
        "events": {
            "566": {
                **sect_targets["566"],
                "input_payload": "[566, sourceId, nativeType1]",
                "output_array_length": 3,
                "output_slots": ["event0 + root.ints['year'] + event1", "name{sourceId}", "eventt5630 + stype7{nativeType1}"],
            },
            "568": {
                **sect_targets["568"],
                "input_payload": "[568, nativeType1, sourceId]",
                "scratch_array_length": 6,
                "output_array_length": 3,
                "output_slots": ["event0 + root.ints['year'] + event1 + eventt5650 + stype7{nativeType1} + eventt5651", "name{sourceId}", "eventt5652"],
            },
        },
        "string_literal_sites": sect_evidence_sites,
        "dynamic_species_lookup": {"prefix": "stype7", "suffix_range": [0, 8]},
        "limitations": ["The formatter reads root.ints['year'] synchronously; the prototype records the writer-time cache value.", "Controlled original-app line wrapping and runtime comparison remain unverified."],
    }

    return {
        "source": "raw ARM64 global StringLiteral slots, matching IL2CPP metadata, hash-pinned resources.assets TextAsset, and array index writes",
        "events": {
            "566": {
                "branch_target": "0x00B0634C", "input_payload": "[capturedYear, 566, sourceId, nativeType1]",
                "output_array_length": 3,
                "output_slots": ["event0 + capturedYear + event1", "name{sourceId}", "eventt5630 + stype7{nativeType1}"],
                "resources": {"eventt5630": resources["eventt5630"], **{f"stype7{i}": resources[f"stype7{i}"] for i in range(9)}},
            },
            "568": {
                "branch_target": "0x00B064FC", "input_payload": "[capturedYear, 568, nativeType1, sourceId]",
                "scratch_array_length": 6, "output_array_length": 3,
                "output_slots": ["event0 + capturedYear + event1 + eventt5650 + stype7{nativeType1} + eventt5651", "name{sourceId}", "eventt5652"],
                "resources": {key: resources[key] for key in ("eventt5650", "eventt5651", "eventt5652")},
            },
        },
        "string_literal_sites": evidence_sites,
        "dynamic_species_lookup": {
            "prefix": "stype7", "suffix_range": [0, 8],
            "helper_call_sites": ["0x00B064D0", "0x00B06664"],
        },
        "layout_scope": "The token resolver name{personId} and gethistoty1 unchanged-array forwarding are documented in native-history-token-resolution-analysis.json; original-app wrapping/runtime comparison remains unknown.",
        "cached_isil_reference_note": "Reference slots were recomputed from hash-pinned raw ARM64 ADRP/ADD instructions; Cpp2IL's printed absolute ADRP targets are not used as the slot addresses.",
        "sect_history_formatter": sect_formatter,
    }


def main() -> None:
    source_hashes = {
        str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): require_hash(path, EXPECTED_HASHES[path])
        for path in EXPECTED_HASHES
    }

    handover_analysis = json.loads(SECT_MASTER_HANDOVER_ANALYSIS.read_text(encoding="utf-8"))
    handover_history = handover_analysis.get("history", {})
    if (handover_history.get("event_id") != 139
        or handover_history.get("sect_payload_layout") != [139, "selectedPersonId"]):
        raise ValueError("hash-pinned sect-master event-139 writer evidence changed")

    itemtohome_analysis = json.loads(ITEMTOHOME_CALLERS_ANALYSIS.read_text(encoding="utf-8"))
    event78_history_calls = itemtohome_analysis.get("relationship_outcome_rules", {}).get("events", {}).get("78", {}).get("personal_history_calls", [])
    event80_history = next((row for row in event78_history_calls if row.get("event_id") == 80), None)
    if (event80_history is None or event80_history.get("call") != "0x00BD7374 -> person.addhistory"
        or event80_history.get("dispatch", {}).get("target") != "0xafbfa8"):
        raise ValueError("hash-pinned event-80 personal-history writer evidence changed")

    asset_manifest = json.loads(ASSET_INVENTORY.read_text(encoding="utf-8"))
    asset_entry = next(
        (item for item in asset_manifest["text_assets"] if item.get("private_sample") == str(PRIVATE_TEXT_ASSET.relative_to(PROJECT))),
        None,
    )
    if asset_entry is None or asset_entry.get("path_id") != 40 or asset_entry.get("name") != "af":
        raise ValueError("resources.assets TextAsset path_id 40/name af provenance changed")
    if asset_entry.get("sha256") != source_hashes[str(PRIVATE_TEXT_ASSET.relative_to(PROJECT))]:
        raise ValueError("the private TextAsset export no longer matches unity-assets.json")
    raw_asset_entry = next((item for item in asset_manifest["files"] if item.get("file") == str(RESOURCE_ASSET)), None)
    if raw_asset_entry is None:
        raise ValueError("unity-assets.json does not identify the installed resources.assets source")

    history_isil = HISTORY_ISIL.read_text(encoding="utf-8")
    root_isil = ROOT_ISIL.read_text(encoding="utf-8")
    person_isil = PERSON_ISIL.read_text(encoding="utf-8")
    string_isil = STRING_ISIL.read_text(encoding="utf-8")
    history_cs = HISTORY_CS.read_text(encoding="utf-8")
    root_cs = ROOT_CS.read_text(encoding="utf-8")
    if "Method: System.String[] re(System.Int32[] list)" not in history_isil:
        raise ValueError("history.re(Int32[]) method signature changed")
    if "public static String[] re(Int32[] list)" not in history_cs:
        raise ValueError("history.re(Int32[]) Cpp2IL declaration changed")
    if "Method: System.Void addhistorya(System.Int32[] list)" not in root_isil:
        raise ValueError("root.addhistorya(Int32[]) method signature changed")
    if root_isil.count("Call history.re, X0") != 1:
        raise ValueError("root.addhistorya no longer has one observed direct history.re call")
    if "public void addhistorya(Int32[] list)" not in root_cs:
        raise ValueError("root.addhistorya(Int32[]) Cpp2IL declaration changed")

    resources = json.loads(PRIVATE_TEXT_ASSET.read_text(encoding="utf-8"))
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    info_history_isil = INFO_HISTORY_ISIL.read_text(encoding="utf-8")
    native_adday_guest_personal_history = analyze_native_adday_guest_personal_history_formatter(
        binary, metadata, resources, info_history_isil, history_isil,
    )
    person_year_analysis = json.loads(PERSON_HISTORY_YEAR_ANALYSIS.read_text(encoding="utf-8"))
    time_loop_analysis = json.loads(NATIVE_TIME_LOOP_ANALYSIS.read_text(encoding="utf-8"))
    breakthrough_chance_history = analyze_native_breakthrough_chance_history(
        binary, metadata, resources, info_history_isil,
        person_isil, root_isil, person_year_analysis, time_loop_analysis,
    )
    sect_breakthrough_chance_history = analyze_native_sect_breakthrough_chance_history(
        binary, metadata, resources, history_isil, person_isil, root_isil,
    )
    candidates: dict[str, list[dict[str, object]]] = {}
    evidence_rows: list[dict[str, object]] = []
    for event_id in EVENT_IDS:
        pattern = re.compile(rf"^i?eventt{event_id}([0-9])$")
        rows = []
        for key in sorted(resources):
            match = pattern.fullmatch(key)
            if not match:
                continue
            text = resources[key]
            if not isinstance(text, str):
                raise ValueError(f"resource {key} is not a text string")
            rows.append({"key": key, "variant": int(match.group(1)), "text": text})
            evidence_rows.append({
                "event_id": event_id,
                "key": key,
                "variant": int(match.group(1)),
                "text_length": len(text),
                "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            })
        if event_id == 35:
            key = "eventt340"
            text = resources.get(key)
            if not isinstance(text, str):
                raise ValueError("event-35 relationship-prefix resource eventt340 is absent")
            rows.insert(0, {"key": key, "variant": 0, "role": "native-event-35-formatter-prefix", "text": text})
            evidence_rows.append({
                "event_id": event_id,
                "key": key,
                "role": "native-event-35-formatter-prefix",
                "variant": 0,
                "text_length": len(text),
                "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            })
        if event_id in (1, 2, 29, 30, 31, 57, 103, 104, 107, 108, 109, 110, 111, 117, 118, 119, 121, 138):
            for key, role in (("event0", "shared-calendar-year-prefix"), ("event1", "shared-calendar-year-unit")):
                text = resources.get(key)
                if not isinstance(text, str):
                    raise ValueError(f"shared event-2 resource {key} is absent from the pinned TextAsset")
                rows.insert(0 if key == "event0" else 1, {"key": key, "role": role, "text": text})
                evidence_rows.append({
                    "event_id": event_id,
                    "key": key,
                    "role": role,
                    "text_length": len(text),
                    "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                })
        if event_id in (29, 30, 31) and not any(row["key"] == "eventt290" for row in rows):
            text = resources.get("eventt290")
            if not isinstance(text, str):
                raise ValueError("shared breakthrough-history lead resource eventt290 is absent")
            rows.append({"key": "eventt290", "role": "shared-breakthrough-work-lead", "text": text})
            evidence_rows.append({
                "event_id": event_id,
                "key": "eventt290",
                "role": "shared-breakthrough-work-lead",
                "text_length": len(text),
                "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            })
        candidates[str(event_id)] = rows

    adday_companion_history = json.loads(ADDAY_COMPANION_HISTORY_ANALYSIS.read_text(encoding="utf-8"))
    companion_events = adday_companion_history.get("events", {})
    expected_companion_status = "PASS_HASH_PINNED_NATIVE_ADDAY_PERSONAL_HISTORY_EVENTS_103_104_107_108_109"
    companion_event_ids = (103, 104, 107, 108, 109)
    if (adday_companion_history.get("status") != expected_companion_status
        or adday_companion_history.get("target", {}).get("unityframework_sha256") != source_hashes[str(UNITY_FRAMEWORK)]
        or not all(str(event_id) in companion_events for event_id in companion_event_ids)):
        raise ValueError("hash-pinned adday companion formatter/writer evidence is missing")
    for event_id in companion_event_ids:
        source_event = companion_events[str(event_id)]
        if (source_event.get("event_id") != event_id
            or source_event.get("writer", {}).get("event_code") != event_id
            or not isinstance(source_event.get("output_array_length"), int)
            or source_event["output_array_length"] < 1):
            raise ValueError(f"hash-pinned adday companion event {event_id} writer/formatter evidence is invalid")
        for binding in source_event.get("resource_bindings", []):
            key = binding.get("key")
            expected_text = binding.get("localized_text")
            if not isinstance(key, str) or not key.startswith("eventt") or not isinstance(expected_text, str):
                continue
            if resources.get(key) != expected_text:
                raise ValueError(f"hash-pinned adday companion resource {key} is missing or mismatched")
            rows = candidates[str(event_id)]
            if not any(row.get("key") == key for row in rows):
                variant = int(key.removeprefix("eventt")[-1])
                rows.append({
                    "key": key,
                    "variant": variant,
                    "role": f"hash-pinned-event-{event_id}-formatter-resource",
                    "text": expected_text,
                })

    adday_pet_generation_bytes = ADDAY_PET_GENERATION_ANALYSIS.read_bytes()
    adday_pet_generation = json.loads(adday_pet_generation_bytes)
    no_partner_schedule = adday_pet_generation.get("analysis", {}).get("no_partner_upstream_schedule", {})
    event121 = no_partner_schedule.get("friend_apprentice_event_121", {})
    event121_formatter = event121.get("personal_formatter_dispatch", {})
    event121_resources = event121_formatter.get("resources", {})
    if (event121.get("status") != "HASH_PINNED_EFFECTS_RETURN_AND_PERSONAL_FORMATTER_DISPATCH"
        or event121_formatter.get("output_array_length") != 5
        or adday_pet_generation.get("target", {}).get("unityframework_sha256") != source_hashes[str(UNITY_FRAMEWORK)]):
        raise ValueError("hash-pinned event-121 effects or formatter evidence is missing")
    for key in ("eventt1210", "eventt1201"):
        expected_text = event121_resources.get(key, {}).get("text")
        if not isinstance(expected_text, str) or resources.get(key) != expected_text:
            raise ValueError(f"hash-pinned event-121 resource {key} is missing or mismatched")
        rows = candidates["121"]
        if not any(row.get("key") == key for row in rows):
            rows.append({
                "key": key,
                "variant": int(key.removeprefix("eventt")[-1]),
                "role": "hash-pinned-event-121-formatter-resource",
                "text": expected_text,
            })
    family_seven_events = adday_pet_generation.get("analysis", {}).get("no_partner_upstream_schedule", {}).get("family_seven_friend_events_122_123", {})
    family_seven_resources = family_seven_events.get("formatter_resources", {})
    family_seven_dispatch = family_seven_events.get("personal_formatter_dispatch", {})
    expected_family_seven_keys = {
        "eventt1220": "對魔域的",
        "eventt1221": "心懷愛慕，奈何正邪有別，心中黯然，突破機率減少5%",
        "eventt1230": "本對魔域的",
        "eventt1231": "心懷愛慕，一日在山下見到魔修殘害無辜，殺盡這些魔修之後，當年拜入宗門時定要一生剷除妖邪的誓言仿若洪鐘大呂在耳邊響起，",
        "eventt1232": "立時迷途知返，放下了這本不該存在的感情，胸中豁然，突破機率增加30%",
    }
    if (adday_pet_generation.get("target", {}).get("unityframework_sha256") != source_hashes[str(UNITY_FRAMEWORK)]
        or family_seven_events.get("status") != "HASH_PINNED_EFFECTS_RETURN_HISTORY_RESOURCES_AND_PERSONAL_FORMATTER_DISPATCH"
        or family_seven_dispatch.get("122", {}).get("output_array_length") != 5
        or family_seven_dispatch.get("123", {}).get("output_array_length") != 7
        or not {"122", "123"}.issubset(candidates)):
        raise ValueError("hash-pinned event-122/123 writer or personal formatter evidence is missing")
    source_hashes[str(ADDAY_PET_GENERATION_ANALYSIS.relative_to(PROJECT))] = hashlib.sha256(
        adday_pet_generation_bytes
    ).hexdigest()
    for key, expected_text in expected_family_seven_keys.items():
        resource = family_seven_resources.get(key, {})
        if (resource.get("text") != expected_text
            or resources.get(key) != expected_text
            or not any(row.get("key") == key for event_id in ("122", "123") for row in candidates[event_id])):
            raise ValueError(f"hash-pinned event-122/123 resource {key} is missing or mismatched")

    event142_keys = {row["key"] for row in candidates.get("142", [])}
    if not {"eventt1420", "eventt1421"}.issubset(event142_keys):
        raise ValueError("hash-pinned event-142 personal-history resources are missing")
    event143_keys = {row["key"] for row in candidates.get("143", [])}
    event144_keys = {row["key"] for row in candidates.get("144", [])}
    if not {"eventt1430", "eventt1431"}.issubset(event143_keys) or "eventt1440" not in event144_keys:
        raise ValueError("hash-pinned event-143/144 personal-history resources are missing")
    if (resources.get("eventt1430") != "被"
        or not isinstance(resources.get("eventt1431"), str)
        or "亡妻的替身" not in resources["eventt1431"]
        or not isinstance(resources.get("eventt1440"), str)
        or "亡夫的替身" not in resources["eventt1440"]):
        raise ValueError("hash-pinned event-143/144 personal-history resource text changed")

    event83_keys = {row["key"] for row in candidates.get("83", [])}
    if not {"eventt830", "eventt831", "eventt832"}.issubset(event83_keys):
        raise ValueError("hash-pinned event-83 personal-history resources are missing")
    event83_personal = json.loads(EVENT83_PERSONAL_HISTORY_ANALYSIS.read_text(encoding="utf-8"))
    event83_formatter = event83_personal.get("formatter", {})
    event83_sect_formatter = event83_personal.get("sect_formatter", {})
    if (event83_personal.get("status")
            != "PASS_HASH_PINNED_EVENT83_PERSONAL_AND_SECT_WRITERS_FORMATTERS_WITH_OPAQUE_W22"
        or event83_personal.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event83_personal.get("dispatch", {}).get("branch_target_va") != "0xafc47c"
        or event83_formatter.get("output_segment_count") != 7
        or [slot.get("index") for slot in event83_formatter.get("output_slots", [])] != list(range(7))
        or event83_formatter.get("literal_bindings", {}).get("eventt830", {}).get("literal") != "eventt830"
        or event83_formatter.get("literal_bindings", {}).get("eventt831", {}).get("literal") != "eventt831"
        or event83_formatter.get("literal_bindings", {}).get("eventt832", {}).get("literal") != "eventt832"
        or event83_sect_formatter.get("dispatch", {}).get("branch_target_va") != "0xade400"
        or event83_sect_formatter.get("output_segment_count") != 7
        or [slot.get("index") for slot in event83_sect_formatter.get("output_slots", [])] != list(range(7))
        or any(event83_sect_formatter.get("literal_bindings", {}).get(key, {}).get("literal") != key
               for key in ("eventt830", "eventt831", "eventt832"))):
        raise ValueError("hash-pinned event-83 personal/sect writer and formatter evidence is incomplete or changed")
    if any(resources.get(key) != event83_formatter["literal_bindings"][key].get("resource_text")
           for key in ("eventt830", "eventt831", "eventt832")):
        raise ValueError("event-83 formatter resource text no longer matches the pinned TextAsset")

    sect_events143_144_bytes = SECT_EVENTS143_144_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(sect_events143_144_bytes).hexdigest() != EXPECTED_HASHES[SECT_EVENTS143_144_HISTORY_ANALYSIS]:
        raise ValueError("hash-pinned event-143/144 sect-history evidence changed; rerun its analyzer and review the diff")
    sect_events143_144 = json.loads(sect_events143_144_bytes)
    sect_143_144_formatters = sect_events143_144.get("formatters", {})
    sect_143_144_dispatch_events = sect_events143_144.get("dispatch", {}).get("events", {})
    if (sect_events143_144.get("status") != "PASS_HASH_PINNED_EVENT143_144_SECT_WRITERS_AND_FORMATTERS"
        or sect_events143_144.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or sect_events143_144.get("writers", {}).get("event143", {}).get("row")
            != [143, "candidatePersonId", "sourcePersonId"]
        or sect_events143_144.get("writers", {}).get("event144", {}).get("row")
            != [144, "candidatePersonId", "sourcePersonId"]
        or sect_143_144_dispatch_events.get("143", {}).get("branch_target_va") != "0xae5500"
        or sect_143_144_dispatch_events.get("144", {}).get("branch_target_va") != "0xae6c10"
        or sect_143_144_formatters.get("input_shape") != "[eventId, candidatePersonId, sourcePersonId]"
        or sect_143_144_formatters.get("output_segment_count") != 5
        or sect_143_144_formatters.get("event143_output_slots") != [
            ["event0", "year.ToString()", "event1"], ["name{list[1]}"], ["eventt1430"],
            ["name{list[2]}"], ["eventt1431"],
        ]
        or sect_143_144_formatters.get("event144_output_slots") != [
            ["event0", "year.ToString()", "event1"], ["name{list[1]}"], ["eventt1430"],
            ["name{list[2]}"], ["eventt1440"],
        ]
        or any(
            sect_143_144_formatters.get("literal_bindings", {}).get(event_key, {}).get(literal_key, {}).get("literal")
            != literal_key
            for event_key, literal_keys in (
                ("event143", ("event0", "event1", "name", "eventt1430", "eventt1431")),
                ("event144", ("event0", "event1", "name", "eventt1430", "eventt1440")),
            )
            for literal_key in literal_keys
        )
        or any(resources.get(key) != sect_143_144_formatters.get("resource_text", {}).get(key)
               for key in ("eventt1430", "eventt1431", "eventt1440"))):
        raise ValueError("hash-pinned event-143/144 sect writer/formatter evidence is incomplete, changed, or targets another build")

    sect_events145_146_bytes = SECT_EVENTS145_146_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(sect_events145_146_bytes).hexdigest() != EXPECTED_HASHES[SECT_EVENTS145_146_HISTORY_ANALYSIS]:
        raise ValueError("hash-pinned event-145/146 sect-history evidence changed; rerun its analyzer and review the diff")
    sect_events145_146 = json.loads(sect_events145_146_bytes)
    sect_145_146_formatters = sect_events145_146.get("formatters", {})
    sect_145_146_events = sect_events145_146.get("dispatch", {}).get("events", {})
    sect_145_146_resources = sect_145_146_formatters.get("resource_text", {})
    if (sect_events145_146.get("status") != "PASS_HASH_PINNED_EVENT145_146_SECT_HISTORY_FORMATTERS"
        or sect_events145_146.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or sect_145_146_events.get("145", {}).get("branch_target_va") != "0xae6a24"
        or sect_145_146_events.get("146", {}).get("branch_target_va") != "0xae34d0"
        or sect_events145_146.get("writers", {}).get("payload_shape") != "[eventId, firstParticipantId, secondParticipantId]"
        or sect_145_146_formatters.get("output_segment_count") != 5
        or sect_145_146_formatters.get("output_slots", {}).get("145") != [
            ["event0", "year.ToString()", "event1"], ["name{list[1]}"], ["eventt1450"],
            ["name{list[2]}"], ["eventt1451", "eventt1453", "System.String.Concat"],
        ]
        or sect_145_146_formatters.get("output_slots", {}).get("146") != [
            ["event0", "year.ToString()", "event1"], ["name{list[1]}"], ["eventt1450"],
            ["name{list[2]}"], ["eventt1451", "eventt1460", "System.String.Concat"],
        ]
        or any(sect_145_146_formatters.get("literal_bindings", {}).get(event_key, {}).get(literal_key, {}).get("literal")
               != literal_key
               for event_key, literal_keys in (
                   ("145", ("event0", "event1", "name", "eventt1450", "eventt1451", "eventt1453")),
                   ("146", ("event0", "event1", "name", "eventt1450", "eventt1451", "eventt1460")),
               )
               for literal_key in literal_keys)
        or any(resources.get(key) != sect_145_146_resources.get(key)
               for key in ("eventt1450", "eventt1451", "eventt1453", "eventt1460"))):
        raise ValueError("hash-pinned event-145/146 sect writer/formatter evidence is incomplete, changed, or targets another build")
    if not {"eventt1450", "eventt1451", "eventt1453"}.issubset({row["key"] for row in candidates.get("145", [])}) \
            or "eventt1460" not in {row["key"] for row in candidates.get("146", [])}:
        raise ValueError("hash-pinned event-145/146 sect-history resources are missing from the candidate index")

    sect_event148_bytes = SECT_EVENT148_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(sect_event148_bytes).hexdigest() != EXPECTED_HASHES[SECT_EVENT148_HISTORY_ANALYSIS]:
        raise ValueError("hash-pinned event-148 sect-history evidence changed; rerun its analyzer and review the diff")
    sect_event148 = json.loads(sect_event148_bytes)
    sect_event148_writer = sect_event148.get("writer", {})
    sect_event148_formatter = sect_event148.get("formatter", {})
    if (sect_event148.get("status") != "PASS_HASH_PINNED_EVENT148_WRITER_DISPATCH_FORMATTER_AND_THRESHOLD_AUDIT"
        or sect_event148.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or sect_event148_writer.get("personal_history_rows", {}).get("payload") != [148, "source.id", "candidate.id"]
        or sect_event148_writer.get("sect_history_row", {}).get("payload") != [148, "source.id", "candidate.id"]
        or sect_event148.get("dispatch", {}).get("event148", {}).get("branch_target_va") != "0xae3cc4"
        or sect_event148_formatter.get("input_shape") != "[148, sourcePersonId, candidatePersonId]"
        or sect_event148_formatter.get("output_segment_count") != 5
        or sect_event148_formatter.get("output_slots") != [
            ["event0", "root.ints['year'].ToString()", "event1"],
            ["name{list[1]}", "sourcePersonId"], ["eventt1480"],
            ["name{list[2]}", "candidatePersonId"], ["eventt1481"],
        ]
        or any(sect_event148_formatter.get("literal_bindings", {}).get(key, {}).get("literal") != key
               for key in ("event0", "event1", "name", "eventt1480", "eventt1481"))
        or any(resources.get(key) != sect_event148_formatter.get("resource_text", {}).get(key)
               for key in ("eventt1480", "eventt1481"))):
        raise ValueError("hash-pinned event-148 sect writer/formatter evidence is incomplete, changed, or targets another build")
    if not {"eventt1480", "eventt1481"}.issubset({row["key"] for row in candidates.get("148", [])}):
        raise ValueError("hash-pinned event-148 sect-history resources are missing from the candidate index")

    event51_personal_bytes = EVENT51_PERSONAL_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event51_personal_bytes).hexdigest() != EXPECTED_EVENT51_PERSONAL_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-51/52 personal-history evidence changed; rerun its analyzer and review the diff")
    event51_personal = json.loads(event51_personal_bytes)
    if (event51_personal.get("status") != "PASS_HASH_PINNED_EVENT51_52_PERSONAL_HISTORY_AND_CALLBACK_YEAR_CACHE"
        or event51_personal.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event51_personal.get("formatter_dispatch", {}).get("51", {}).get("branch_target_va") != "0xaf230c"
        or event51_personal.get("formatter_dispatch", {}).get("52", {}).get("branch_target_va") != "0xaf2124"):
        raise ValueError("event-51/52 personal-history writer/formatter evidence is incomplete or targets another build")

    event53_personal_bytes = EVENT53_PERSONAL_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event53_personal_bytes).hexdigest() != EXPECTED_EVENT53_PERSONAL_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-53 personal-history evidence changed; rerun its analyzer and review the diff")
    event53_personal = json.loads(event53_personal_bytes)
    event53_formatter = event53_personal.get("formatter", {})
    if (event53_personal.get("status") != "PASS_HASH_PINNED_EVENT53_CALLER_PERSONAL_WRITER_AND_FIVE_SEGMENT_FORMATTER_AND_CURRENT_YEAR_CACHE_INTEGRATION"
        or event53_personal.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event53_formatter.get("branch_target_va") != "0xaf36a8"
        or event53_formatter.get("output_segment_count") != 5):
        raise ValueError("event-53 personal-history writer/formatter evidence is incomplete or targets another build")

    event54_personal_bytes = EVENT54_PERSONAL_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event54_personal_bytes).hexdigest() != EXPECTED_EVENT54_PERSONAL_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-54 personal-history evidence changed; rerun its analyzer and review the diff")
    event54_personal = json.loads(event54_personal_bytes)
    event54_formatter = event54_personal.get("formatter", {})
    if (event54_personal.get("status") != "PASS_HASH_PINNED_NATIVE_EVENT54_PERSONAL_HISTORY_FORMATTER"
        or event54_personal.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event54_personal.get("dispatch", {}).get("branch_target") != "0xaf485c"
        or event54_formatter.get("output_array_length") != 3
        or event54_formatter.get("ordered_output_segments") != [
            "event0 + year + event1 + eventt540 + fami{list[2]} + de",
            "info{list[3]} (created guest person)",
            "eventt541",
        ]):
        raise ValueError("event-54 personal-history formatter evidence is incomplete or targets another build")

    event55_personal_bytes = EVENT55_PERSONAL_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event55_personal_bytes).hexdigest() != EXPECTED_EVENT55_PERSONAL_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-55 personal-history evidence changed; rerun its analyzer and review the diff")
    event55_personal = json.loads(event55_personal_bytes)
    event55_formatter = event55_personal.get("formatter", {})
    if (event55_personal.get("status") != "PASS_HASH_PINNED_NATIVE_EVENT55_PERSONAL_HISTORY_FORMATTER"
        or event55_personal.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event55_personal.get("dispatch", {}).get("branch_target") != "0xaf6b44"
        or event55_formatter.get("output_array_length") != 6
        or event55_formatter.get("minimum_input_count") != 7
        or event55_formatter.get("ordered_output_segments") != [
            "event0 + year + event1 [+ fami{list[2]} + de when list[2] != -1]",
            "info{list[3]}",
            "eventt550",
            "name{list[4]}",
            "eventt551",
            "equip{list[5]}_{list[6]}",
        ]):
        raise ValueError("event-55 personal-history formatter evidence is incomplete or targets another build")
    print("PASS: personal infohistory event 55 maps the family-sentinel branch, two person references, gift phrase, and dynamic equipment token")

    event56_personal_bytes = EVENT56_PERSONAL_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event56_personal_bytes).hexdigest() != EXPECTED_EVENT56_PERSONAL_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-56 personal-history evidence changed; rerun its analyzer and review the diff")
    event56_personal = json.loads(event56_personal_bytes)
    event56_personal_formatter = event56_personal.get("formatter", {})
    if (event56_personal.get("status") != "PASS_HASH_PINNED_NATIVE_EVENT56_PERSONAL_HISTORY_FORMATTER"
        or event56_personal.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event56_personal.get("dispatch", {}).get("branch_target") != "0xaf183c"
        or event56_personal_formatter.get("output_array_length") != 5
        or event56_personal_formatter.get("ordered_output_segments") != [
            "event0 + year + event1",
            "name{list[2]} (victim person)",
            "eventt560 + fami{list[3]} + de",
            "info{list[4]} (attacker person)",
            "eventt561",
        ]):
        raise ValueError("event-56 personal-history formatter evidence is incomplete or targets another build")

    event58_personal_bytes = EVENT58_PERSONAL_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event58_personal_bytes).hexdigest() != EXPECTED_EVENT58_PERSONAL_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-58 personal-history evidence changed; rerun its analyzer and review the diff")
    event58_personal = json.loads(event58_personal_bytes)
    event58_personal_formatter = event58_personal.get("personal_formatter", {})
    event58_sect_formatter = event58_personal.get("sect_formatter", {})
    event58_sect_dispatch = event58_personal.get("sect_dispatch", {})
    if (event58_personal.get("status") != "PASS_HASH_PINNED_NATIVE_EVENT58_PERSONAL_AND_SECT_HISTORY_FORMATTERS"
        or event58_personal.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event58_personal.get("personal_dispatch", {}).get("branch_target") != "0xaf4e78"
        or event58_personal_formatter.get("output_array_length") != 5
        or event58_personal_formatter.get("ordered_output_segments") != [
            "event0 + year + event1",
            "name{list[2]} (selected person)",
            "eventt580 + fami{list[3]} + de",
            "info{list[4]} (expiring person)",
            "eventt581 + eventt582",
        ]
        or event58_sect_dispatch.get("table_va") != "0x1a99f40"
        or event58_sect_dispatch.get("unsigned_halfword_offset") != "0x1567"
        or event58_sect_dispatch.get("branch_target") != "0xad72b8"
        or event58_sect_formatter.get("output_array_length") != 7
        or event58_sect_formatter.get("ordered_output_segments") != [
            "event0 + year + event1",
            "name{list[1]} (selected person)",
            "eventt580 + fami{list[2]} + de",
            "info{list[3]} (expiring person)",
            "eventt581",
            "name{list[1]} (selected person repeated)",
            "eventt582",
        ]
        or event58_sect_dispatch.get("route") != "seven-segment formatter; family relation branch continues at suffix segments then shared return"
        or event58_sect_dispatch.get("return_value") != "the seven-element String[] allocated by this branch"):
        raise ValueError("event-58 personal formatter or sect-history dispatch evidence is incomplete or targets another build")
    if any(resources.get(key) != value for key, value in {
        "eventt580": "對",
        "eventt581": "一往情深，奈何落花有意流水無情，",
        "eventt582": "黯然神傷，突破率降低5%",
    }.items()):
        raise ValueError("event-58 localized personal-history resources changed")

    event69_history_bytes = EVENT69_LEAVE_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event69_history_bytes).hexdigest() != EXPECTED_EVENT69_LEAVE_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-69 leave history evidence changed; rerun analyze_native_event69_leave_history.py and review its diff")
    event69_history = json.loads(event69_history_bytes)
    event69_sect = event69_history.get("history_formatters", {}).get("sect", {})
    event69_binding = event69_sect.get("literal_bindings", {}).get("eventt690", {})
    event69_text = event69_history.get("resource_text", {}).get("eventt690")
    if (event69_history.get("status") != "PASS_HASH_PINNED_EVENT69_LEAVE_EXPIRY_EFFECTS_AND_PERSONAL_AND_SECT_HISTORY_FORMATTERS"
        or event69_history.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event69_sect.get("table", {}).get("event_id") != 69
        or event69_sect.get("branch_target_va") != "0xadceac"
        or event69_sect.get("output_segment_count") != 3
        or event69_binding.get("literal") != "eventt690"
        or not isinstance(event69_text, str) or not event69_text):
        raise ValueError("event-69 leave history formatter or eventt690 resource binding changed")
    candidates["69"] = [{"key": "eventt690", "variant": 0, "text": event69_text}]

    event70_history_bytes = EVENT70_HISTORY_ANALYSIS.read_bytes()
    if hashlib.sha256(event70_history_bytes).hexdigest() != EXPECTED_EVENT70_HISTORY_ANALYSIS_SHA256:
        raise ValueError("hash-pinned event-70 history formatter evidence changed; rerun analyze_native_event70_history.py and review its diff")
    event70_history = json.loads(event70_history_bytes)
    event70_bindings = event70_history.get("formatter", {}).get("resource_bindings", {})
    if (event70_history.get("status") != "PASS_HASH_PINNED_EVENT70_SECT_HISTORY_FORMATTER"
        or event70_history.get("dispatch", {}).get("event_id") != 70
        or event70_history.get("formatter", {}).get("branch_va") != "0xade904"
        or [segment for segment in event70_history.get("formatter", {}).get("ordered_output_segments", [])]
        != [
            "event0 + root.ints['year'].ToString() + event1",
            "name{list[1]} (candidate disciple returned to the sect)",
            "eventt700",
            "name{list[2]} (missing disciple found in the demonic realm)",
            "eventt701",
        ]
        or not all(key in event70_bindings for key in ("eventt700", "eventt701"))):
        raise ValueError("event-70 history formatter bindings changed")
    candidates["70"] = [
        {
            "key": key,
            "variant": int(key.removeprefix("eventt70")),
            "text": event70_bindings[key]["localized_text"],
        }
        for key in ("eventt700", "eventt701")
    ]

    if not evidence_rows:
        raise ValueError("no event-text resource candidates found")
    native_book_written_history = analyze_native_book_written_history(
        binary,
        metadata,
        resources,
        history_isil,
        root_isil,
    )
    death_analysis = json.loads(PERSON_DEATH_ANALYSIS.read_text(encoding="utf-8"))
    native_death_fly_history = analyze_native_death_fly_history(
        binary,
        metadata,
        resources,
        history_isil,
        death_analysis,
    )
    job_role_analysis = json.loads(JOB_ROLE_ANALYSIS.read_text(encoding="utf-8"))
    native_job_vacancy_history = analyze_native_job_vacancy_history(
        binary,
        metadata,
        resources,
        history_isil,
        death_analysis,
        job_role_analysis,
        string_isil,
    )
    token_resolution = json.loads(TOKEN_RESOLUTION_ANALYSIS.read_text(encoding="utf-8"))
    if token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION":
        raise ValueError("hash-pinned native history token-resolution report is missing or not passing")
    if token_resolution.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]:
        raise ValueError("native history token-resolution report targets a different UnityFramework")
    championship_candidate_analysis = json.loads(CHAMPIONSHIP_CANDIDATE_ANALYSIS.read_text(encoding="utf-8"))
    native_championship_event15_history = analyze_native_championship_no_master_event15_history(
        binary,
        metadata,
        resources,
        history_isil,
        root_isil,
        championship_candidate_analysis,
    )
    native_championship_gift_history = analyze_native_championship_selected_master_gift_history(
        binary,
        metadata,
        resources,
        history_isil,
        root_isil,
        championship_candidate_analysis,
        token_resolution,
    )
    personal_formatter = json.loads(PERSON_HISTORY_FORMATTER_ANALYSIS.read_text(encoding="utf-8"))
    partner_history = json.loads(PARTNER_HISTORY_ANALYSIS.read_text(encoding="utf-8"))
    adday_partner_formatter = json.loads(ADDAY_PARTNER_FORMATTER_ANALYSIS.read_text(encoding="utf-8"))
    adday_partner_writer = json.loads(ADDAY_PARTNER_WRITER_ANALYSIS.read_text(encoding="utf-8"))
    expected_adday_segments = [
        "event0 + list[0].ToString() + event1",
        "name{list[2]}",
        "eventt910 + tag{list[3]} + eventt911",
        "name{list[4]}",
    ]
    if (adday_partner_formatter.get("status") != "PASS_HASH_PINNED_NATIVE_ADDAY_EVENT_91_92_PERSONAL_FORMATTERS"
        or adday_partner_formatter.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or adday_partner_formatter.get("events", {}).get("91", {}).get("ordered_output_segments")
            != [*expected_adday_segments, "eventt912 + eventt913"]
        or adday_partner_formatter.get("events", {}).get("92", {}).get("ordered_output_segments")
            != [*expected_adday_segments, "eventt912 + eventt920"]):
        raise ValueError("hash-pinned event-91/92 personal formatter evidence is incomplete or changed")
    if (adday_partner_writer.get("status") != "PASS_HASH_PINNED_SPECIAL_SECOND_LVUP_BRANCH_AND_AFTERMATH"
        or adday_partner_writer.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or adday_partner_writer.get("special_branch", {}).get("history_payloads", {}).get("sect_input")
            != [91, "currentPerson.id", "tagId(17|18)", "currentPerson.partner"]
        or adday_partner_writer.get("special_branch", {}).get("history_payloads", {}).get("formatter_status")
            != "hash-pinned-event-91-92-five-segment-output"):
        raise ValueError("hash-pinned event-91/92 personal writer or field-order evidence is incomplete")
    if (partner_history.get("status") != "PASS_HASH_PINNED_RELATIONSHIP_PERSONAL_HISTORY_EVENT78_TRIGGER_SHARED_FAMILY7_EFFECTS_AND_EVENT80_HISTORY"
        or partner_history.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]):
        raise ValueError("hash-pinned personal event-80 formatter/writer evidence is missing")
    event80_personal_history = partner_history.get("events", {}).get("80", {})
    if (event80_personal_history.get("input_shape")
            != ["root.ints['year']", 80, "recipient person age", "partner person ID"]
        or event80_personal_history.get("returned_array", {}).get("ordered_components")
            != ["String.Concat(intermediate_array[0..4])", "name + list[3].ToString()",
                "ieventt801 + root.helps.re['homename']"]
        or event80_personal_history.get("writer_evidence", {}).get("person_addhistory_target_va") != "0x00B452A4"):
        raise ValueError("personal event-80 payload or formatter segment order changed")
    event59_evidence = json.loads(GUEST_EVENT59_ANALYSIS.read_text(encoding="utf-8"))
    event59_formatter = event59_evidence.get("sect_history_formatter", {})
    if (event59_evidence.get("status") != "PASS_HASH_PINNED_EVENT59_COMPENSATION_PATH"
        or event59_evidence.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event59_formatter.get("payload") != "[59, fami, actorId, selectedFriendId, displayAmount, displayFlag]"
        or event59_formatter.get("output_segments", [])[:4] != [
            "event0 + year + event1 + fami + fami{list[1]} + de",
            "info{list[2]}", "eventt590", "name{list[3]}",
        ]):
        raise ValueError("hash-pinned event-59 sect-history writer/formatter evidence is missing or changed")
    event60_history_evidence = json.loads(GUEST_EVENT60_HISTORY_ANALYSIS.read_text(encoding="utf-8"))
    event60_formatter = event60_history_evidence.get("formatter", {})
    if (event60_history_evidence.get("status") != "PASS_HASH_PINNED_NATIVE_SECT_EVENT60_HISTORY_FORMATTER"
        or event60_history_evidence.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event60_history_evidence.get("target", {}).get("metadata_sha256") != EXPECTED_HASHES[METADATA]
        or event60_formatter.get("payload") != "[60, fami-before-change, personId]"
        or event60_formatter.get("outer_segment_count") != 3
        or event60_formatter.get("segments") != [
            "event0 + root.ints['year'] + event1 + fami + fami{list[1]} + de",
            "info{list[2]} (source person name)",
            "eventt600",
        ]
        or event60_formatter.get("expanded_segments", [None, None, None])[2]
            != "無法突破心魔，墮為魔修，正氣盟發布了他的懸賞令"):
        raise ValueError("hash-pinned event-60 sect-history formatter evidence is missing or changed")
    if resources.get("eventt600") != event60_formatter.get("expanded_segments", [None, None, None])[2]:
        raise ValueError("event-60 localized eventt600 resource no longer matches the pinned formatter")
    event56_history_evidence = json.loads(GUEST_EVENT56_HISTORY_ANALYSIS.read_text(encoding="utf-8"))
    event56_formatter = event56_history_evidence.get("formatter", {})
    if (event56_history_evidence.get("status") != "PASS_HASH_PINNED_EVENT56_SECT_HISTORY_FORMATTER"
        or event56_history_evidence.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event56_history_evidence.get("target", {}).get("metadata_sha256") != EXPECTED_HASHES[METADATA]
        or event56_formatter.get("payload_layout") != [56, "victimPersonId", "attackerFamilyCode", "attackerPersonId"]
        or event56_formatter.get("ordered_output_segments") != [
            "event0 + root.ints['year'].ToString() + event1",
            "name{list[1]} (victim person)",
            "eventt560 + fami + fami{list[2]} + de",
            "info{list[3]} (attacker person)",
            "eventt561",
        ]):
        raise ValueError("hash-pinned event-56 sect-history formatter evidence is missing or changed")
    if (resources.get("eventt560") != "被"
        or resources.get("eventt561") != "設計陷害，身受重傷"):
        raise ValueError("event-56 localized text no longer matches the pinned formatter")
    native_legacy_creation = json.loads(NATIVE_LEGACY_CREATION_ANALYSIS.read_text(encoding="utf-8"))
    scheduled_guest_dispatch = native_legacy_creation.get("person_id_allocation", {}).get(
        "direct_callers", {}).get("person_addday_guest_creation_path", {}).get(
        "event_567_resolution", {}).get("guest_event_followup", {}).get(
        "scheduled_guest_event_dispatch", {})
    event34_prompt = scheduled_guest_dispatch.get("events", {}).get("34", {}).get(
        "ui_dispatch_partial_mapping", {}).get("prompt", {})
    if (native_legacy_creation.get("target", {}).get("unityframework_sha256") != EXPECTED_HASHES[UNITY_FRAMEWORK]
        or event34_prompt.get("string_array_length") != 4
        or event34_prompt.get("resource_keys") != ["eventt340", "eventt342"]
        or event34_prompt.get("text_template") != "name{candidateId} + eventt340 + fami{source.fami} + de + info{sourceId} + eventt342"
        or event34_prompt.get("segments", [None] * 4)[0].get("display_token") != "name{candidateId}"
        or event34_prompt.get("segments", [None] * 4)[2].get("display_token") != "info{sourceId}"
        or event34_prompt.get("localized_candidates") != {
            "eventt340": "在遊歷時和",
            "eventt342": "互通心意，意欲結為道侶，是否同意",
        }
        or resources.get("eventt340") != "在遊歷時和"
        or resources.get("eventt342") != "互通心意，意欲結為道侶，是否同意"):
        raise ValueError("hash-pinned event-34 prompt tokens, display rules, or localized resources changed")
    native_related_death_sect_history = analyze_native_relation_death_sect_history(
        binary,
        metadata,
        resources,
        history_isil,
        death_analysis,
        personal_formatter,
        token_resolution,
    )
    guest_departure_analysis = json.loads(GUEST_DEPARTURE_ANALYSIS.read_text(encoding="utf-8"))
    native_guest_departure_sect_history = analyze_native_guest_departure_sect_history(
        binary,
        metadata,
        resources,
        history_isil,
        guest_departure_analysis,
        token_resolution,
    )
    lifespan_pill_analysis = json.loads(LIFESPAN_PILL_ANALYSIS.read_text(encoding="utf-8"))
    native_lifespan_pill_history = analyze_native_lifespan_pill_sect_history(
        binary,
        metadata,
        resources,
        history_isil,
        lifespan_pill_analysis,
        string_isil,
        token_resolution,
    )
    native_tag12_survival_history = analyze_native_tag12_survival_sect_history(
        binary,
        metadata,
        resources,
        history_isil,
        death_analysis,
        token_resolution,
        string_isil,
    )
    exile_outcome_analysis = json.loads(EXILE_OUTCOME_ANALYSIS.read_text(encoding="utf-8"))
    native_exile_outcome_sect_history = analyze_native_exile_outcome_sect_history(
        binary,
        metadata,
        resources,
        history_isil,
        exile_outcome_analysis,
        token_resolution,
        string_isil,
    )
    native_book_written_history["dynamic_reference_tokens"]["downstream_resolution"] = {
        "status": "verified-for-name-book-and-legacy-tokens",
        "evidence_report": str(TOKEN_RESOLUTION_ANALYSIS.relative_to(PROJECT)),
        "scope": "root.showtextwithbt maps name{personId} to person.namel/namef and optional onstar marker, book{bookId} to book.get_name(), and legacy{legacyId} to legacy.get_name(); all three resolved names pass through root.censor.",
        "missing_dictionary_keys": token_resolution.get("missing_dictionary_key_behavior"),
    }
    native_book_written_history["downstream_display_path"]["token_resolution"] = (
        "name{ID}/book{ID}/legacy{ID} native lookups are hash-pinned; gethistoty1 forwards the original String[] unchanged and formatter segment order is verified; exact visual wrapping remains unresolved."
    )
    missing_evidence = sorted({
        evidence_file
        for evidence_files in EVENT_ID_SOURCES.values()
        for evidence_file in evidence_files
        if not (PROJECT / "research/evidence" / evidence_file).is_file()
    })
    if missing_evidence:
        raise FileNotFoundError(f"Missing event-writer evidence: {missing_evidence}")

    shared_history_resources = {}
    for key in NATIVE_HISTORY_SHARED_FORMAT_KEYS:
        text = resources.get(key)
        if not isinstance(text, str):
            raise ValueError(f"shared native history format resource {key} is missing")
        shared_history_resources[key] = text

    combat_settlement_evidence = json.loads(COMBAT_SETTLEMENT_ANALYSIS.read_text(encoding="utf-8"))
    combat_victory_evidence = combat_settlement_evidence.get("method", {}).get("victory", {}).get("success_history_event_1", {})
    combat_dispatch = combat_victory_evidence.get("formatter_dispatch", {})
    combat_layout = combat_victory_evidence.get("native_output_layout", {})
    combat_separators = combat_layout.get("static_separator_literals", {})
    if (combat_settlement_evidence.get("target", {}).get("unityframework_sha256") != source_hashes[str(UNITY_FRAMEWORK)]
        or combat_dispatch.get("jump_table_entry_va") != hex(NATIVE_COMBAT_VICTORY_TABLE_ENTRY_VA)
        or combat_dispatch.get("branch_target_va") != hex(NATIVE_COMBAT_VICTORY_BRANCH_TARGET)
        or combat_layout.get("base_slots") != [
            "event0",
            "native year.ToString()",
            "event1",
            "eventt10",
            "name + targetIndex.ToString() resolved through the root string dictionary",
            "eventt11",
        ]
        or combat_separators.get("resource_amount_separator", {}).get("text") != "X"
        or combat_separators.get("reward_pair_suffix", {}).get("text") != " "):
        raise ValueError("native combat event-1 formatter branch/layout evidence is missing or mismatched")

    OUTPUT_MODULE.write_text(module_source(candidates, shared_history_resources), encoding="utf-8")
    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_RESOURCE_CANDIDATE_INVENTORY",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": source_hashes[str(UNITY_FRAMEWORK)],
            "metadata_sha256": source_hashes[str(METADATA)],
        },
        "python_bytecode_cache_policy": {
            "excluded_patterns": ["**/__pycache__/**", "**/*.pyc"],
            "user_identified_pinned_source_cache": {
                "timestamp": "2026-10-30 11:29",
                "treatment": "excluded from source hashes; generated Python bytecode is not task source",
            },
            "dont_write_bytecode": sys.dont_write_bytecode,
        },
        "resource_asset": {
            "file": str(RESOURCE_ASSET),
            "sha256": source_hashes[str(RESOURCE_ASSET)],
            "text_asset_path_id": 40,
            "text_asset_name": "af",
            "export_file": str(PRIVATE_TEXT_ASSET.relative_to(PROJECT)),
            "export_sha256": source_hashes[str(PRIVATE_TEXT_ASSET.relative_to(PROJECT))],
            "event_text_candidate_count": len(evidence_rows),
            "event_ids_with_candidates": sorted(int(event_id) for event_id, rows in candidates.items() if rows),
            "event_id_candidate_counts": {event_id: len(rows) for event_id, rows in candidates.items() if rows},
            "candidates": evidence_rows,
        },
        "history_formatter": {
            "method": "history.re(System.Int32[] list)",
            "return_type": "System.String[]",
            "direct_call_site": "root.addhistorya(System.Int32[] list)",
            "direct_call_site_count_in_root_dump": 1,
            "method_evidence": [
                str(HISTORY_ISIL.relative_to(PROJECT)),
                str(ROOT_ISIL.relative_to(PROJECT)),
                str(HISTORY_CS.relative_to(PROJECT)),
                str(ROOT_CS.relative_to(PROJECT)),
            ],
        },
        "native_adday_guest_personal_history_events_566_568": native_adday_guest_personal_history,
        "native_adday_guest_sect_history_formatter_events_566_568": native_adday_guest_personal_history["sect_history_formatter"],
        "native_book_writing_event12": native_book_written_history,
        "native_sect_combat_victory_history_event1": {
            "report": "research/evidence/native-combat-settlement-analysis.json",
            "report_sha256": hashlib.sha256(COMBAT_SETTLEMENT_ANALYSIS.read_bytes()).hexdigest(),
            "writer": {
                "settlement_method": "root.ccrect0",
                "success_addhistorya_call": "0x00BD2178 -> root.addhistorya(int[])",
                "payload_schema": "[1, targetIndex, resourceId, rolledAmount, ...]",
            },
            "formatter": {
                "method": "history.re(System.Int32[] list)",
                "dispatch": combat_dispatch,
                "output_layout": combat_layout,
                "localized_resource_candidates": ["eventt10", "eventt11"],
            },
            "prototype_capture": {
                "target_and_reward_payload": "captured in nativeHistoryEvents at victory settlement, including zero-valued reward pairs",
                "display": "native event-1 base slots and reward-pair append order are reconstructed; each reward renders as resourceLabel + X + amount + trailing space, including zero-valued pairs",
            },
            "remaining_unknowns": [
                "native chronicle page wrapping/layout and controlled original-app visual parity",
            ],
        },
        "native_sect_championship_no_master_history_event15": native_championship_event15_history,
        "native_sect_championship_selected_master_gift_history_event16": native_championship_gift_history,
        "native_sect_related_death_history_events47_49": native_related_death_sect_history,
        "native_sect_guest_departure_history_events63_64": native_guest_departure_sect_history,
        "native_sect_guest_event59_history": {
            "report": str(GUEST_EVENT59_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": hashlib.sha256(GUEST_EVENT59_ANALYSIS.read_bytes()).hexdigest(),
            "writer_and_formatter": event59_formatter,
            "resource_keys": ["event0", "event1", "fami", "de", "info", "eventt590", "name",
                              "eventt591", "eventt592", "wan", "money"],
        },
        "native_sect_guest_event60_history": {
            "report": str(GUEST_EVENT60_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(GUEST_EVENT60_HISTORY_ANALYSIS.relative_to(PROJECT))],
            "writer_and_formatter": event60_formatter,
            "resource_keys": ["event0", "event1", "fami", "fami{fami-before-change}", "de", "info{personId}", "eventt600"],
        },
        "native_sect_guest_event56_history": {
            "report": str(GUEST_EVENT56_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(GUEST_EVENT56_HISTORY_ANALYSIS.relative_to(PROJECT))],
            "formatter": event56_formatter,
            "resource_keys": ["event0", "event1", "name{victimPersonId}", "eventt560", "fami", "fami{attackerFamilyCode}", "de", "info{attackerPersonId}", "eventt561"],
        },
        "native_guest_event34_relationship_prompt": {
            "report": str(NATIVE_LEGACY_CREATION_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(NATIVE_LEGACY_CREATION_ANALYSIS.relative_to(PROJECT))],
            "writer_and_prompt": event34_prompt,
            "resource_keys": ["name{candidateId}", "eventt340", "fami{source.fami}", "de", "info{sourceId}", "eventt342"],
            "prototype_token_rules": {
                "candidate": "name token applies native censor and on-star suffix",
                "source": "info token resolves namel + namef without censor or on-star",
            },
            "remaining_unknowns": ["native line wrapping", "controlled original-app prompt rendering"],
        },
        "native_death_fly_history_events_19_20": native_death_fly_history,
        "native_job_vacancy_history_event74": native_job_vacancy_history,
        "native_sect_lifespan_pill_history_event93": native_lifespan_pill_history,
        "native_sect_tag12_survival_history_event97": native_tag12_survival_history,
        "native_sect_exile_outcome_history_events105_106": native_exile_outcome_sect_history,
        "native_personal_adday_partner_history_events91_92": {
            "writer_report": str(ADDAY_PARTNER_WRITER_ANALYSIS.relative_to(PROJECT)),
            "writer_report_sha256": source_hashes[str(ADDAY_PARTNER_WRITER_ANALYSIS.relative_to(PROJECT))],
            "formatter_report": str(ADDAY_PARTNER_FORMATTER_ANALYSIS.relative_to(PROJECT)),
            "formatter_report_sha256": source_hashes[str(ADDAY_PARTNER_FORMATTER_ANALYSIS.relative_to(PROJECT))],
            "source_payload_order": ["eventId", "sourcePersonId", "tagId", "partnerPersonId"],
            "events": {
                event_id: adday_partner_formatter["events"][event_id]
                for event_id in ("91", "92")
            },
            "local_display_mapping": {
                "partner_id_field": "person.partner at +0xA4; person._age is at +0x6C and is not part of this payload",
                "dynamic_tokens": ["name{sourcePersonId}", "tag{tagId}", "name{partnerPersonId}"],
                "year_source": "the prototype captures its local event year; the original root.ints['year'] refresh point is unresolved",
            },
            "remaining_unknowns": [
                "controlled original-app UI wrapping and visual parity",
                "root.ints['year'] refresh timing at the event call site",
            ],
        },
        "native_personal_history_event80": {
            "report": str(PARTNER_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(PARTNER_HISTORY_ANALYSIS.relative_to(PROJECT))],
            "year_prefix_evidence": {
                "report": str(PERSON_HISTORY_YEAR_ANALYSIS.relative_to(PROJECT)),
                "report_sha256": source_hashes[str(PERSON_HISTORY_YEAR_ANALYSIS.relative_to(PROJECT))],
                "method": "person.addhistory(System.Int32[] list)",
                "behavior": "writes root.ints['year'] into payload element 0 before appending the row to person.history",
            },
            "analysis": event80_personal_history,
            "local_display_mapping": {
                "payload": "[80, age, partnerPersonId] after the native year prefix is removed",
                "partner_name": "name{partnerPersonId} resolves from the imported live-person list",
                "sect_name": "root.helps.re['homename']; the local importer maps native helps.homename to game.sectName",
            },
            "remaining_unknowns": [
                "root.ints['year'] refresh order at the source event",
                "controlled original-app display and save acceptance",
                "unknown tail-field meanings",
            ],
        },
        "native_personal_breakthrough_chance_events_29_30_31": {
            "target": {
                "unityframework_sha256": source_hashes[str(UNITY_FRAMEWORK)],
                "metadata_sha256": source_hashes[str(METADATA)],
                "person_addday_isil_sha256": source_hashes[str(PERSON_ISIL.relative_to(PROJECT))],
                "root_ctoday_isil_sha256": source_hashes[str(ROOT_ISIL.relative_to(PROJECT))],
                "infohistory_isil_sha256": source_hashes[str(INFO_HISTORY_ISIL.relative_to(PROJECT))],
                "text_asset_sha256": source_hashes[str(PRIVATE_TEXT_ASSET.relative_to(PROJECT))],
            },
            "persons_log_schema_report": str(PERSON_HISTORY_FORMATTER_ANALYSIS.relative_to(PROJECT)),
            "analysis": breakthrough_chance_history,
            "local_display_mapping": {
                "archive_persons_log_row": "[personId, nativeYear, eventId, nativeJobType, breakthroughChanceIncrease]",
                "year_source": "Use the stored nativeYear from the row; the native event callsite captures the cache before this tick's root.redate refresh.",
                "formatter_fields": ["nativeYear", "eventId", "nativeJobType", "breakthroughChanceIncrease"],
            },
            "prototype_integration_scope": "This evidence covers imported-row formatting and static personal-writer/year provenance; simulation callsite integration and whole-adday Unity RNG parity are reported separately.",
            "remaining_unknowns": [
                "complete shared Unity RNG alignment across earlier adday branches",
                "controlled original-app history rendering, wrapping, and save/load comparison",
            ],
        },
        "native_sect_breakthrough_chance_events_29_30_31": {
            "target": {
                "unityframework_sha256": source_hashes[str(UNITY_FRAMEWORK)],
                "metadata_sha256": source_hashes[str(METADATA)],
                "history_isil_sha256": source_hashes[str(HISTORY_ISIL.relative_to(PROJECT))],
                "person_adday_isil_sha256": source_hashes[str(PERSON_ISIL.relative_to(PROJECT))],
                "root_addhistorya_isil_sha256": source_hashes[str(ROOT_ISIL.relative_to(PROJECT))],
                "text_asset_sha256": source_hashes[str(PRIVATE_TEXT_ASSET.relative_to(PROJECT))],
            },
            "analysis": sect_breakthrough_chance_history,
            "prototype_integration_scope": "The local season simulation writes the second [eventId, personId, normalizedJobType, increase] row and renders the confirmed history.re name/job/resource order; whole-adday RNG alignment and original-app output remain open.",
        },
        "native_personal_history_event53": {
            "report": str(EVENT53_PERSONAL_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": EXPECTED_EVENT53_PERSONAL_HISTORY_ANALYSIS_SHA256,
            "writer": event53_personal["callback_writer"],
            "formatter": event53_personal["formatter"],
            "prototype_integration": event53_personal["prototype_implementation"],
            "remaining_unknowns": [
                "root.ints['year'] refresh timing at the event callback",
                "controlled original-app display comparison and full Unity RNG parity",
            ],
        },
        "native_personal_history_event54": {
            "report": str(EVENT54_PERSONAL_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": EXPECTED_EVENT54_PERSONAL_HISTORY_ANALYSIS_SHA256,
            "dispatch": event54_personal["dispatch"],
            "formatter": event54_formatter,
            "remaining_unknowns": [
                "root.ints['year'] refresh timing for the adday fallback guest writer",
                "controlled original-app rendered history comparison",
            ],
        },
        "native_personal_history_event56": {
            "report": str(EVENT56_PERSONAL_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": EXPECTED_EVENT56_PERSONAL_HISTORY_ANALYSIS_SHA256,
            "dispatch": event56_personal["dispatch"],
            "formatter": event56_personal_formatter,
            "remaining_unknowns": [
                "controlled original-app rendered history comparison",
                "event-56 expiry side-effect and Unity RNG parity",
            ],
        },
        "native_personal_history_event58": {
            "report": str(EVENT58_PERSONAL_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": EXPECTED_EVENT58_PERSONAL_HISTORY_ANALYSIS_SHA256,
            "dispatch": event58_personal["personal_dispatch"],
            "formatter": event58_personal_formatter,
            "sect_history_dispatch": event58_sect_dispatch,
            "remaining_unknowns": event58_personal["limitations"],
        },
        "native_sect_history_event58": {
            "report": str(EVENT58_PERSONAL_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": EXPECTED_EVENT58_PERSONAL_HISTORY_ANALYSIS_SHA256,
            "dispatch": event58_personal["sect_dispatch"],
            "formatter": event58_sect_formatter,
            "remaining_unknowns": event58_personal["limitations"],
        },
        "native_personal_history_event83": {
            "report": str(EVENT83_PERSONAL_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(EVENT83_PERSONAL_HISTORY_ANALYSIS.relative_to(PROJECT))],
            "dispatch": event83_personal["dispatch"],
            "writer": event83_personal["writer"],
            "formatter": event83_personal["formatter"],
            "prototype_representation": event83_personal["prototype_representation"],
            "remaining_unknowns": event83_personal["limitations"],
        },
        "native_sect_history_event83": {
            "dispatch": event83_sect_formatter["dispatch"],
            "formatter": event83_sect_formatter,
            "remaining_unknowns": event83_personal["limitations"],
        },
        "native_sect_history_event148": {
            "report": str(SECT_EVENT148_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(SECT_EVENT148_HISTORY_ANALYSIS.relative_to(PROJECT))],
            "dispatch": sect_event148["dispatch"],
            "writer": sect_event148_writer,
            "formatter": sect_event148_formatter,
            "remaining_unknowns": sect_event148["limitations"],
        },
        "native_sect_history_events143_144": {
            "report": str(SECT_EVENTS143_144_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(SECT_EVENTS143_144_HISTORY_ANALYSIS.relative_to(PROJECT))],
            "dispatch": sect_events143_144["dispatch"],
            "writers": sect_events143_144["writers"],
            "formatters": sect_143_144_formatters,
            "remaining_unknowns": sect_events143_144["limitations"],
        },
        "native_sect_history_events145_146": {
            "report": str(SECT_EVENTS145_146_HISTORY_ANALYSIS.relative_to(PROJECT)),
            "report_sha256": source_hashes[str(SECT_EVENTS145_146_HISTORY_ANALYSIS.relative_to(PROJECT))],
            "dispatch": sect_events145_146["dispatch"],
            "writers": sect_events145_146["writers"],
            "formatters": sect_145_146_formatters,
            "remaining_unknowns": sect_events145_146["limitations"],
        },
        "shared_history_format_resources": {
            key: {"text": text, "role": "hash-pinned shared native history resource text"}
            for key, text in shared_history_resources.items()
        },
        "event_id_sources": EVENT_ID_SOURCES,
        "source_hashes": source_hashes,
        "limitations": [
            "Resource-key candidates follow the naming patterns eventt + known event ID + one decimal variant digit, including observed i-prefixed event-18 variants; except for branches with separate branch-level bindings, the inventory alone does not prove which suffix history.re selects. Event 1's writer and branch are mapped, but its complete history.re segment order is not yet confirmed.",
            "The persons_log.sa serialization path for per-person person.addhistory rows is confirmed by native-person-history-year-analysis.json. The separate root.addhistorya -> history.re sect-chronicle persistence path remains a distinct open area.",
            "Personal event 80 is now branch-verified: event 78 writes the recipient's age and partner ID, the formatter returns three ordered segments, and root.helps.homename provides the sect name. The event-year cache refresh timing and controlled original-app display/save parity remain unresolved.",
            "Personal events 91/92 now have hash-pinned writer and five-segment formatter evidence; their partner field is person.partner at +0xA4, not age at +0x6C. Original UI wrapping and event-year refresh timing remain unresolved.",
            "Event 12's localized formatter segments and payload indices are pinned. Its name{ID}/book{ID} references and missing-ID fallbacks resolve in root.showtextwithbt, and root.gethistoty1 forwards the segment array unchanged; exact visual wrapping and UI layout remain unresolved.",
            "Unverified event text candidates remain read-only; branch-verified event 12, event 16, event 19/20, event 47/48/49, event 59/60, event 74, event 83, event 93, event 97, event 105/106, and personal event142/143/144/148 segments can drive prototype history entries. Event 148's sect writer and five-segment formatter are hash-pinned, but its adday trigger/RNG path and original chronicle layout remain unresolved. Event 83's personal and sect seven-segment formatters are mapped, while its W22 field value remains runtime/ASLR-opaque and the original chronicle layout is unobserved. Event-34's separate proposal prompt uses the pinned four-slot root.dayevent template and is not a history.re entry.",
        ],
    }
    OUTPUT_ANALYSIS.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"PASS: {len(evidence_rows)} event-text resource candidates across "
        f"{sum(bool(rows) for rows in candidates.values())} known event IDs; "
        "non-event-1 history.re direct suffix selection remains unverified"
    )
    print("PASS: personal infohistory event 566/568 bind raw StringLiteral keys, stype70..78, and ordered native output slots")
    print("PASS: sect history.re event 566/568 bind the secondary jump table, raw StringLiteral keys, stype70..78, and ordered output slots")
    print("PASS: combat victory event 1 stores its target/reward payload; eventt10/eventt11 candidates are inventoried")
    print("PASS: native event 12 sect formatter binds localized text and constructs name{ID}/book{ID} tokens; root.showtextwithbt display lookups are hash-pinned separately")
    print("PASS: personal events 29/30/31 hash-pin writer payloads, trigger thresholds/branch order, pre-redate year capture, formatter slots, and jobt0..jobt6 resources")
    print("PASS: sect events 29/30/31 hash-pin root.addhistorya payloads, history.re dispatch, name/job tokens, resource order, and call-time year")
    print("PASS: native event 15 binds the no-master writer payload to one eventt150 segment and native cached year")
    print("PASS: native event 16 binds the selected-master gift payload to five ordered segments, eventt160/eventt161, and master/candidate names")
    print("PASS: primary history.re events 47/48/49 map related-death payloads to five ordered sect-history segments, StringLiteral handles, and localized resources")
    print("PASS: primary history.re events 63/64 map guest-departure payloads to five/seven ordered segments, info/name tokens, StringLiteral handles, and localized resources")
    print("PASS: history.re event 59 maps the six-field compensation payload to date/family, info/name tokens, and conditional compensation segments")
    print("PASS: primary history.re event 56 maps the four-field injury payload to five ordered name/family/info history segments")
    print("PASS: personal infohistory event 58 maps five segments and sect history maps seven ordered unrequited-love segments")
    print("PASS: root.dayevent event 34 binds the four prompt slots, name/info display rules, and exact eventt340/eventt342 resources")
    print("PASS: history.re events 19/20 bind eventt190/eventt200 and reconstruct person.deadfly heir/no-heir segment arrays")
    print("PASS: secondary history.re table maps event 74 to root.rejob role title, colorred/eventt740/color, and the verified death-cleanup payload")
    print("PASS: secondary history.re table maps event 93 to the lifespan-pill writer payload, name{ID}, and eventt930 in native output order")
    print("PASS: secondary history.re table maps event 97 to the tag-12 survival payload, name{ID}, and eventt970 in native output order")
    print("PASS: secondary history.re table maps events 105/106 to the exile writer payloads, name{ID}, and eventt1050/eventt1060 in native output order")
    print("PASS: personal infohistory event 80 maps the event-78 writer payload to age, name{partnerId}, and ieventt801 + root.helps['homename']")
    print("PASS: personal infohistory event 53 maps the caller-owned decline writer to five ordered segments and localized eventt530")
    print("PASS: personal infohistory event 54 maps the fallback guest payload to three ordered conflict-history segments and localized eventt540/eventt541")
    print("PASS: personal infohistory event 56 maps the injury payload to five ordered personal-history segments and hash-pinned dynamic name/family/info references")
    print("PASS: personal infohistory event 142 maps the gift writer to eventt1420/eventt1421 with hash-pinned resources")
    print("PASS: personal infohistory events 143/144 map candidate/source person IDs and eventt1430/eventt1431/eventt1440 with hash-pinned resources")
    print("PASS: personal infohistory and sect history event 83 map all three adday writer paths to seven ordered segments; W22 runtime value remains explicitly unknown")
    print("PASS: sect history events 143/144 map candidate/source writer order, five native output segments, formatter targets, and localized resources")


if __name__ == "__main__":
    main()
