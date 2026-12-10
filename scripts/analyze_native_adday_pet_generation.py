#!/usr/bin/env python3
"""Pin the person.adday pet-generation gates and known creation writes."""

from __future__ import annotations

import hashlib
import json
import math
import re
import struct
from pathlib import Path

from analyze_native_person_history_formatter import decode_string_literal_handle
from extract_static_game_data import (
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    u32,
)


PROJECT = Path(__file__).resolve().parents[1]
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
DICTIONARY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
DICTIONARY_ENUMERATOR_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2_NestedType_Enumerator.txt"
LIST_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
GLOBAL_METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
METADATA_USAGE_TYPE = PROJECT / ".research-cache/cpp2il-source/LibCpp2IL/MetadataUsageType.cs"
RESOURCE_SAMPLE = PROJECT / "research/private/samples/resources.assets-40-af.json"
FACE_REPORT = PROJECT / "research/evidence/native-person-face-generation-analysis.json"
PRIOR_ROUTE_REPORT = PROJECT / "research/evidence/native-event81-113-prompt-analysis.json"
PERSONAL_HISTORY_REPORT = PROJECT / "research/evidence/native-event21-history-schema-analysis.json"
SECT_HISTORY_REPORT = PROJECT / "research/evidence/native-event53-sect-history-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-adday-pet-generation-analysis.json"
EXPECTED_EVENT121_TEXT = "一廂情願的愛上了自己的弟子"
EXPECTED_EVENT121_RESOURCES = {
    "event0": "第",
    "event1": "年 ",
    "eventt1210": EXPECTED_EVENT121_TEXT,
    "eventt1201": "，這般禁忌感情卻無法宣之於口，內心苦痛，突破機率-10%",
}
EXPECTED_FAMILY_SEVEN_RESOURCES = {
    "event0": "第",
    "event1": "年 ",
    "eventt1220": "對魔域的",
    "eventt1221": "心懷愛慕，奈何正邪有別，心中黯然，突破機率減少5%",
    "eventt1230": "本對魔域的",
    "eventt1231": "心懷愛慕，一日在山下見到魔修殘害無辜，殺盡這些魔修之後，當年拜入宗門時定要一生剷除妖邪的誓言仿若洪鐘大呂在耳邊響起，",
    "eventt1232": "立時迷途知返，放下了這本不該存在的感情，胸中豁然，突破機率增加30%",
}
EXPECTED_PERSONAL_HISTORY_REPORT_SHA256 = "4de60c650b356f1f7ca36a0962237971edbadbe54ccf8be54c60cc677af99bc2"
EXPECTED_SECT_HISTORY_REPORT_SHA256 = "cf4b599a94a49d39459fe93119a7ad9c7c88efde05b1434679b5dbe90319a43c"

EXPECTED_HASHES = {
    "UnityFramework": EXPECTED_UNITY_SHA256,
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "dns.txt": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "dns.cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "Dictionary`2.txt": "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb",
    "Dictionary`2_NestedType_Enumerator.txt": "0e88b69c280e737109877723d950c86c74a7bbdba79bf48b17425218bd6234f2",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "List`1.txt": "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d",
    "global-metadata.dat": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "MetadataUsageType.cs": "b827d28241c7e7cfef90347794ac40746d069c69648e9e51bbac540a4f427f77",
    "resources.assets-40-af.json": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "infohistory.txt": "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    "native-event21-history-schema-analysis.json": EXPECTED_PERSONAL_HISTORY_REPORT_SHA256,
    "native-event53-sect-history-analysis.json": EXPECTED_SECT_HISTORY_REPORT_SHA256,
}

RAW_WORDS = {
    0x00B0DDDC: 0xB0007C68,  # raw ADRP for the adday threshold page
    0x00B0DDE0: 0xFD42910A,  # D10 = Float64 1/3600 from VA 0x001A9A520
    0x00B0DDE4: 0xB0007C68,
    0x00B0DDE8: 0xFD42950B,  # neighboring threshold literal load into D11
    0x00B0DEC0: 0xB0007C68,  # D9 threshold page for one adday path
    0x00B0DEC4: 0xFD429909,  # D9 = Float64 1/36000 from VA 0x001A9A530
    0x00B0D958: 0xB0007C68,  # adday type switch table page
    0x00B0D95C: 0x9115C108,  # switch table address
    0x00B0D960: 0x10FFD0EA,  # relative switch target base
    0x00B0D964: 0x7869790B,  # indexed halfword table read
    0x00B0D968: 0x8B0B094A,  # scaled switch target
    0x00B0D96C: 0xD61F0140,  # BR X10
    0x00B138C4: 0xB0007948,  # D9 threshold page for another adday path
    0x00B138C8: 0xFD44E509,  # D9 = Float64 0.1 from VA 0x001A3C9C8
    0x00B18440: 0x54002F80,  # low 1/3600 roll reaches the no-partner friend scan
    0x00B18C3C: 0xB9413A68,  # source._feel read for event 122/123
    0x00B18C54: 0x51001501,  # event 122 feel -5
    0x00B18C60: 0x94009D8D,  # person.set_feel
    0x00B18C8C: 0x52800F49,  # personal event 122
    0x00B18C9C: 0xB9402A68,  # source.id in event 122 personal payload
    0x00B18CDC: 0x9400B172,  # person.addhistory
    0x00B18D18: 0x52800F49,  # sect event 122
    0x00B18D28: 0xB9402A68,  # source.id in event 122 sect payload
    0x00B18D6C: 0x94016781,  # root.addhistorya
    0x00B18D70: 0x17FFD183,  # event 122 returns from person.adday
    0x00B18DF0: 0x11007901,  # event 123 feel +30
    0x00B18DFC: 0x94009D26,  # person.set_feel
    0x00B18E28: 0x52800F69,  # personal event 123
    0x00B18E38: 0xB9402A68,  # source.id in event 123 personal payload
    0x00B18E78: 0x9400B10B,  # person.addhistory
    0x00B18EB4: 0x52800F69,  # sect event 123
    0x00B18EC4: 0xB9402A68,  # source.id in event 123 sect payload
    0x00B18EF0: 0xB94013E8,  # selected family-7 friend ID
    0x00B18F08: 0x9401671A,  # root.addhistorya
    0x00B18F30: 0x94009D8F,  # person.defriends(friendId)
    0x00B18F34: 0x17FFD112,  # event 123 returns from person.adday
    0x00B18AB0: 0xB9409508,  # candidate friend._fami load
    0x00B18AB4: 0x71001D1F,  # candidate friend._fami == 7
    0x00B18AB8: 0x54000BE0,  # first family-7 friend enters the 0.9 side roll
    0x00B18C38: 0x942F3704,  # UnityEngine.Random.value for family-7 side route
    0x00B18C40: 0x528CCCC9,  # 0.9 float32 threshold low word
    0x00B18C44: 0x72A7ECC9,  # 0.9 float32 threshold high word
    0x00B18C4C: 0x1E212000,  # compare Random.value with float32(0.9)
    0x00B18C50: 0x54000D05,  # high roll reaches alternate family-7 side route
    0x00B1CFE4: 0xF0007AA8,  # face override pair [slot 10, slot 11]
    0x00B1CFE8: 0xFD41E500,
    0x00B0CDE0: 0xD0009979,  # dns TypeInfo usage slot ADRP
    0x00B0CDE4: 0x9132C339,  # dns TypeInfo usage slot ADD
    0x00BCEBA0: 0x3941E2A8,  # root.ctoday person.ispet load
    0x00BCEBA4: 0x3707F688,  # pets jump directly to enumerator advance
    0x00BCEBA8: 0x394562A8,  # root.ctoday person._guest load
    0x00BCEBAC: 0x36000168,  # non-guests enter the non-guest route
    0x00BCEBB0: 0x394182A8,  # guest route person._live load
    0x00BCEBB4: 0x7100051F,   # guest route requires _live == true
    0x00BCEBB8: 0x54FFF641,   # dead guests advance enumerator without cday/addday
    0x00BCEBC4: 0x97FDC92B,  # guest route cday
    0x00BCEBD0: 0x97FCF876,  # guest route addday
    0x00BCEBD4: 0x17FFFFAB,  # guest route advances enumerator after addday
    0x00BCEBD8: 0x3941A2A8,  # non-guest route person._fly load
    0x00BCEBDC: 0x3707F528,  # flying people advance enumerator
    0x00BCEBE0: 0x394182A9,  # non-guest route person._live load
    0x00BCEBE4: 0x3944DAA8,  # non-guest route person._leave load
    0x00BCEBE8: 0x36000549,  # dead people branch to the leave gate
    0x00BCEBEC: 0x37000548,  # live leavers run leaveevent and advance
    0x00BCEC90: 0x3607EF88,  # dead non-leavers advance without addday
    0x00BCEC94: 0xAA1503E0,  # live leave route calls leaveevent
    0x00BCEC9C: 0x97FDE0A2,  # live leave route leaveevent call
    0x00BCECA0: 0x17FFFF78,  # leave route advances enumerator
    0x00BCEDE4: 0x97FDC8A3,  # active non-guest route cday
    0x00BCEE24: 0x97FCF7E1,  # active non-guest route addday
    0x00BCEE28: 0x17FFFF16,  # active non-guest route advances enumerator
    0x00B1BC20: 0x6B00029F,
    0x00B1BC24: 0x54029221,
    0x00B1AEA0: 0xF9405C08,
    0x00B1AEA4: 0xF9401D00,
    0x00B1AEBC: 0x94069A1A,
    0x00B1AE84: 0x12800008,
    0x00B1AE88: 0xB81243A8,
    0x00B1AF08: 0x9406EDAA,
    0x00B1AF30: 0xB9409014,
    0x00B1AF4C: 0x9400469F,
    0x00B1AF5C: 0xF9401914,
    0x00B1B034: 0xB940A408,
    0x00B1B038: 0x3100051F,
    0x00B1B010: 0x110006A8,
    0x00B1B014: 0x71000D1F,
    0x00B1B01C: 0x7100091F,
    0x00B1B050: 0xF940A008,
    0x00B1B058: 0xB9401908,
    0x00B1B09C: 0x71003D1F,
    0x00B1B0C8: 0x528001C8,
    0x00B1B100: 0x52800128,
    0x00B1B118: 0x942F2DCC,
    0x00B1B11C: 0x529999A8,
    0x00B1B120: 0x72A7B988,
    0x00B1B124: 0x1E270101,
    0x00B1B128: 0x1E212000,
    0x00B1BC34: 0x942F2B05,
    0x00B1BC38: 0x52945688,
    0x00B1BC3C: 0x72A73228,
    0x00B1BC48: 0x540001E5,
    0x00B1BC50: 0x7100051F,
    0x00B1BC54: 0x54000180,
    0x00B1BC74: 0x37000080,
    0x00B1BC80: 0x540110A0,
    0x00B1BC84: 0xD2800000,  # Random.value receiver
    0x00B1BC88: 0x942F2AF0,  # Random.value before the 1/36000 precursor gate
    0x00B1BC8C: 0x52808A68,  # MOVZ W8, 0x453
    0x00B1BC90: 0x72A6FD28,  # MOVK W8, 0x37E90000
    0x00B1BC9C: 0x54000345,  # B.PL 0xB1BD04
    0x00B1BCBC: 0x37000240,
    0x00B1BCDC: 0x37000140,
    0x00B1BCE8: 0x540000E0,
    0x00B1BCF4: 0x54000081,
    0x00B1BD00: 0x540159C0,
    0x00B1BD28: 0x54001560,
    0x00B1BD78: 0x370012E8,
    0x00B1BDA4: 0x9402FA13,
    0x00B1BDA8: 0x36001160,
    0x00B1BDC4: 0x94079ACA,
    0x00B1BDC8: 0x37001060,
    0x00B1BDD4: 0x54001000,
    0x00B1BE20: 0x54000DA0,
    0x00B1BE84: 0x942F2A71,
    0x00B1BE8C: 0xB200E7E8,
    0x00B1BE90: 0xF2E7FA68,
    0x00B1BE94: 0x9E670101,
    0x00B1BE9C: 0x540160A5,
    0x00B1BED8: 0x52800D09,
    0x00B1BFD0: 0x17FFC4EB,
    0x00B1EAD8: 0x52800CE9,
    0x00B1EBD0: 0x17FFB9EB,
    0x00B1BD04: 0xD2800000,  # Random.value before the 1/3600 gate
    0x00B1BD0C: 0x52945688,  # MOVZ W8, 0xA2B4
    0x00B1BD10: 0x72A73228,  # MOVK W8, 0x39910000
    0x00B1BD1C: 0x540015C5,  # B.PL 0xB1BFD4
    0x00B1BFD4: 0xF9406260,  # source.tags
    0x00B1BFF8: 0x942F2A14,  # Random.value
    0x00B1C014: 0x5400030D,  # first tag-4 chance branch
    0x00B1C074: 0xF9406260,  # second tag-4 chance branch
    0x00B1C098: 0x942F29EC,  # Random.value
    0x00B1C0AC: 0x54000C4D,  # second chance miss -> alternate route
    0x00B1C0C8: 0x36000B60,  # nativeFlags.Contains(0) gate
    0x00B1C0E8: 0x9407A098,  # nativeFlags.Remove(0)
    0x00B1C104: 0x9400C251,  # person..ctor
    0x00B1C1D8: 0x9406909B,  # add to root.persons
    0x00B1C1E8: 0x94008C8F,  # set fami = -1
    0x00B1C1F0: 0x3901E288,  # ispet = true
    0x00B1C200: 0x94008C61,  # set age = 0
    0x00B1C208: 0xB9009A88,  # master = source.id
    0x00B1C21C: 0x94008B43,  # source.get_sex
    0x00B1CF94: 0x94003AE6,  # dns.randomface
    0x00B1CFDC: 0x52800DC8,  # face slot 12 value 110
    0x00B1CFE0: 0xB90052A8,  # face slot 12 store
    0x00B1CFEC: 0xFD0026A0,  # face slot 10 store
    0x00B1CFF4: 0x942F2615,  # Random.value, branch selecting tags
    0x00B1D010: 0x94008909,  # source tag 20 path
    0x00B1D12C: 0x940088C2,  # pet tag 22 path
    0x00B1D168: 0x940088B3,  # source tag 21 path
    0x00B1D284: 0x9400886C,  # pet tag 23 path
    0x00B1D2AC: 0x528010A8,  # face slot 18 value 133
    0x00B1D2B0: 0xB9006AA8,  # face slot 18 store
    0x00B1D2B4: 0xFD0032A0,  # face slot 16 double store
    0x00B1D2E0: 0x9400E416,  # root.beauty
    0x00B1D2FC: 0x9401127E,  # root.savenewface
    0x00B1D2A4: 0xB0007BE8,  # face override pair [slot 16, slot 17]
    0x00B1D2A8: 0xFD42B100,
    0x00B1D37C: 0x942F2501,  # Random.Range in the history tail
    0x00B1D39C: 0x942F24F9,  # Random.Range in the history tail
    0x00B1D3CC: 0x17FFBFEC,  # return to person.adday's shared continuation
    0x00B1BA68: 0xB9402A88,  # source.id used for relation lookup
    0x00B1BAA8: 0xB9409E68,  # source.father
    0x00B1BAFC: 0xB9409D08,  # candidate.father
    0x00B1BB04: 0x6B09011F,  # candidate.father == source.father
    0x00B1BB08: 0x54000101,
    0x00B1BB10: 0x942F2B4E,  # Random.value in the shared-parent route
    0x00B1BB20: 0x1E212000,  # compare with float32(0.8)
    0x00B1BB24: 0x54000824,
    0x00B1BB34: 0xB940A268,  # source.mother
    0x00B1BB88: 0xB940A108,  # candidate.mother
    0x00B1BB90: 0x6B09011F,  # candidate.mother == source.mother
    0x00B1BB94: 0x54000101,
    0x00B1BB9C: 0x942F2B2B,  # Random.value in the shared-mother route
    0x00B1BBAC: 0x1E212000,  # compare with float32(0.8)
    0x00B1BBB0: 0x540003C4,
    0x00B1BC0C: 0x94008CC7,  # candidate.get_sex
    0x00B1BC1C: 0x94008CC3,  # source.get_sex
}

BL_TARGETS = {
    0x00B1AEBC: 0x00CC1724,
    0x00B1AF08: 0x00CD65B0,
    0x00B1AF4C: 0x00B2C9C8,
    0x00B1AF84: 0x00CC027C,
    0x00B1AFB4: 0x00B727B0,
    0x00B1B008: 0x00D028EC,
    0x00B1B06C: 0x00B3EF28,
    0x00B1B07C: 0x00B3EF28,
    0x00B1B0D4: 0x00D028EC,
    0x00B1B10C: 0x00D028EC,
    0x00B1B118: 0x016E6848,
    0x00B1BB10: 0x016E6848,
    0x00B1BB9C: 0x016E6848,
    0x00B1BC0C: 0x00B3EF28,
    0x00B1BC1C: 0x00B3EF28,
    0x00B1BC34: 0x016E6848,
    0x00B1BC88: 0x016E6848,
    0x00B1BDA4: 0x00BDA5F0,
    0x00B1BDC4: 0x00D028EC,
    0x00B1BE84: 0x016E6848,
    0x00B1BD08: 0x016E6848,
    0x00B1BFF8: 0x016E6848,
    0x00B1C098: 0x016E6848,
    0x00B1C0E8: 0x00D04348,
    0x00B1C104: 0x00B4CA48,
    0x00B1C1D8: 0x00CC0444,
    0x00B1C1E8: 0x00B3F424,
    0x00B1C200: 0x00B3F384,
    0x00B1C21C: 0x00B3EF28,
    0x00B1CF94: 0x00B2BB2C,
    0x00B1CFF4: 0x016E6848,
    0x00B1D010: 0x00B3F434,
    0x00B1D12C: 0x00B3F434,
    0x00B1D168: 0x00B3F434,
    0x00B1D284: 0x00B3F434,
    0x00B1D2E0: 0x00B56338,
    0x00B1D2FC: 0x00B61CF4,
    0x00B1D37C: 0x016E6780,
    0x00B1D39C: 0x016E6780,
}

CONDITIONAL_BRANCHES = {
    0x00B1AFD8: 0x00B1AF00,
    0x00B1B018: 0x00B1AF00,
    0x00B1B020: 0x00B1AF00,
    0x00B1B03C: 0x00B1AF00,
    0x00B1B084: 0x00B1AF00,
    0x00B1B0A0: 0x00B1AF00,
    0x00B1B12C: 0x00B1AF00,
    0x00B1BB08: 0x00B1BB28,
    0x00B1BB24: 0x00B1BC28,
    0x00B1BB94: 0x00B1BBB4,
    0x00B1BBB0: 0x00B1BC28,
    0x00B1BC48: 0x00B1BC84,
    0x00B1BD28: 0x00B1BFD4,
    0x00B1BDD4: 0x00B1BFD4,
    0x00B1BE20: 0x00B1BFD4,
    0x00B1BE9C: 0x00B1EAB0,
    0x00B1BC9C: 0x00B1BD04,
    0x00B1BD1C: 0x00B1BFD4,
    0x00B1C014: 0x00B1C074,
    0x00B1C0AC: 0x00B1C234,
}

TEST_BRANCHES = {
    0x00B1AF0C: 0x00B1B140,
    0x00B1AFB8: 0x00B1AF00,
    0x00B1B00C: 0x00B1AF00,
    0x00B1B05C: 0x00B1AF00,
    0x00B1B0D8: 0x00B1AF00,
    0x00B1B110: 0x00B1AF00,
    0x00B1BC74: 0x00B1BC84,
    0x00B1BD78: 0x00B1BFD4,
    0x00B1BDA8: 0x00B1BFD4,
    0x00B1BDC8: 0x00B1BFD4,
    0x00B1BCBC: 0x00B1BD04,
    0x00B1BCDC: 0x00B1BD04,
    0x00B1C0C8: 0x00B1C234,
}

UNCONDITIONAL_BRANCHES = {
    0x00B1BFD0: 0x00B0D37C,
    0x00B1EBD0: 0x00B0D37C,
    0x00B19A44: 0x00B0D37C,
    0x00B18D70: 0x00B0D37C,
    0x00B18F34: 0x00B0D37C,
}

EXPECTED_INSTRUCTIONS = {
    0x00B1AE84: "MOVN W8, 0x0",
    0x00B1AE88: "STUR W8, [X29 - 0xDC]",
    0x00B1AEA0: "LDR X8, [X0 + 0xB8]",
    0x00B1AEA4: "LDR X0, [X8 + 0x38]",
    0x00B1AEBC: "BL 0xCC1724",
    0x00B1AF08: "BL 0xCD65B0",
    0x00B1AF0C: "TBZ X0, 0x0, 0xB1B140",
    0x00B1AF30: "LDR W20, [X0 + 0x90]",
    0x00B1AF4C: "BL 0xB2C9C8",
    0x00B1AF5C: "LDR X20, [X8 + 0x30]",
    0x00B1AFB8: "TBZ X0, 0x0, 0xB1AF00",
    0x00B1AFD8: "B.GT 0xB1AF00",
    0x00B1AF84: "BL 0xCC027C",
    0x00B1AFB4: "BL 0xB727B0",
    0x00B1AFCC: "LDR W8, [X0 + 0xD8]",
    0x00B1AFD0: "LDR W9, [X19 + 0xD8]",
    0x00B1AFDC: "LDR X22, [X19 + 0x150]",
    0x00B1B008: "BL 0xD028EC",
    0x00B1B010: "ADD W8, W21, 0x1",
    0x00B1B014: "CMP W8, 0x3",
    0x00B1B018: "B.HI 0xB1AF00",
    0x00B1B01C: "CMP W8, 0x2",
    0x00B1B020: "B.EQ 0xB1AF00",
    0x00B1B034: "LDR W8, [X0 + 0xA4]",
    0x00B1B038: "ADDS W31, W8, 0x1",
    0x00B1B03C: "B.NE 0xB1AF00",
    0x00B1B050: "LDR X8, [X0 + 0x140]",
    0x00B1B058: "LDR W8, [X8 + 0x18]",
    0x00B1B05C: "CBNZ W8, 0xB1AF00",
    0x00B1B06C: "BL 0xB3EF28",
    0x00B1B07C: "BL 0xB3EF28",
    0x00B1B080: "CMP W20, W0",
    0x00B1B084: "B.EQ 0xB1AF00",
    0x00B1B098: "LDR W8, [X0 + 0x6C]",
    0x00B1B09C: "CMP W8, 0xF",
    0x00B1B0A0: "B.LT 0xB1AF00",
    0x00B1B0B4: "LDR X0, [X0 + 0xC0]",
    0x00B1B0C8: "MOVZ W8, 0xE",
    0x00B1B0D4: "BL 0xD028EC",
    0x00B1B0D8: "TBNZ X0, 0x0, 0xB1AF00",
    0x00B1B0EC: "LDR X0, [X0 + 0xC0]",
    0x00B1B100: "MOVZ W8, 0x9",
    0x00B1B10C: "BL 0xD028EC",
    0x00B1B110: "TBNZ X0, 0x0, 0xB1AF00",
    0x00B1B118: "BL 0x16E6848",
    0x00B1B11C: "MOVZ W8, 0xCCCD",
    0x00B1B120: "MOVK W8, 0x3DCC0000",
    0x00B1B124: "FMOV S1, W8",
    0x00B1B128: "FCMP S0, S1",
    0x00B1B12C: "B.PL 0xB1AF00",
    0x00B1BA68: "LDR W8, [X20 + 0x28]",
    0x00B1BAA8: "LDR W8, [X19 + 0x9C]",
    0x00B1BAFC: "LDR W8, [X8 + 0x9C]",
    0x00B1BB04: "CMP W8, W9",
    0x00B1BB08: "B.NE 0xB1BB28",
    0x00B1BB10: "BL 0x16E6848",
    0x00B1BB20: "FCMP S0, S1",
    0x00B1BB24: "B.MI 0xB1BC28",
    0x00B1BB34: "LDR W8, [X19 + 0xA0]",
    0x00B1BB88: "LDR W8, [X8 + 0xA0]",
    0x00B1BB90: "CMP W8, W9",
    0x00B1BB94: "B.NE 0xB1BBB4",
    0x00B1BB9C: "BL 0x16E6848",
    0x00B1BBAC: "FCMP S0, S1",
    0x00B1BBB0: "B.MI 0xB1BC28",
    0x00B1BC0C: "BL 0xB3EF28",
    0x00B1BC1C: "BL 0xB3EF28",
    0x00B1BC20: "CMP W20, W0",
    0x00B1BC24: "B.NE 0xB20E68",
    0x00B1BC34: "BL 0x16E6848",
    0x00B1BC38: "MOVZ W8, 0xA2B4",
    0x00B1BC3C: "MOVK W8, 0x39910000",
    0x00B1BC48: "B.PL 0xB1BC84",
    0x00B1BC50: "CMP W8, 0x1",
    0x00B1BC54: "B.EQ 0xB1BC84",
    0x00B1BC74: "TBNZ X0, 0x0, 0xB1BC84",
    0x00B1BC80: "B.EQ 0xB1DE94",
    0x00B1BC88: "BL 0x16E6848",
    0x00B1BC8C: "MOVZ W8, 0x453",
    0x00B1BC90: "MOVK W8, 0x37E90000",
    0x00B1BC9C: "B.PL 0xB1BD04",
    0x00B1BCBC: "TBNZ X0, 0x0, 0xB1BD04",
    0x00B1BCDC: "TBNZ X0, 0x0, 0xB1BD04",
    0x00B1BCE8: "B.EQ 0xB1BD04",
    0x00B1BCF4: "B.NE 0xB1BD04",
    0x00B1BD00: "B.EQ 0xB1E838",
    0x00B1BD28: "B.EQ 0xB1BFD4",
    0x00B1BD78: "TBNZ X8, 0x0, 0xB1BFD4",
    0x00B1BDA4: "BL 0xBDA5F0",
    0x00B1BDA8: "TBZ X0, 0x0, 0xB1BFD4",
    0x00B1BDC4: "BL 0xD028EC",
    0x00B1BDC8: "TBNZ X0, 0x0, 0xB1BFD4",
    0x00B1BDD4: "B.EQ 0xB1BFD4",
    0x00B1BE20: "B.EQ 0xB1BFD4",
    0x00B1BE84: "BL 0x16E6848",
    0x00B1BE8C: "ORR X8, X31, 0x3333333333333333",
    0x00B1BE90: "MOVK X8, 0x3FD30000",
    0x00B1BE94: "FMOV D1, X8",
    0x00B1BE9C: "B.PL 0xB1EAB0",
    0x00B1BED8: "MOVZ W9, 0x68",
    0x00B1BFD0: "B 0xB0D37C",
    0x00B1EAD8: "MOVZ W9, 0x67",
    0x00B1EBD0: "B 0xB0D37C",
    0x00B1BD08: "BL 0x16E6848",
    0x00B1BD0C: "MOVZ W8, 0xA2B4",
    0x00B1BD10: "MOVK W8, 0x39910000",
    0x00B1BD1C: "B.PL 0xB1BFD4",
    0x00B1BFD4: "LDR X0, [X19 + 0xC0]",
    0x00B1BFF8: "BL 0x16E6848",
    0x00B1C014: "B.LE 0xB1C074",
    0x00B1C074: "LDR X0, [X19 + 0xC0]",
    0x00B1C098: "BL 0x16E6848",
    0x00B1C0AC: "B.LE 0xB1C234",
    0x00B1C0C8: "TBZ X0, 0x0, 0xB1C234",
    0x00B1CFE4: "ADRP X8, 0xF57000",
    0x00B1CFE8: "LDR D0, [X8 + 0x3C8]",
    0x00B1C104: "BL 0xB4CA48",
    0x00B1C1F0: "STRB W8, [X20 + 0x78]",
    0x00B1C208: "STR W8, [X20 + 0x98]",
    0x00B1CF94: "BL 0xB2BB2C",
    0x00B1D2E0: "BL 0xB56338",
    0x00B1D2B4: "STR D0, [X21 + 0x60]",
    0x00B1D2A4: "ADRP X8, 0xF7D000",
    0x00B1D2A8: "LDR D0, [X8 + 0x560]",
    0x00B1D2FC: "BL 0xB61CF4",
    0x00B1D3CC: "B 0xB0D37C",
}

NO_PARTNER_GATE_INSTRUCTIONS = {
    0x00B0D958: "ADRP X8, 0xF8D000",
    0x00B0D95C: "ADD X8, X8, 0x570",
    0x00B0D960: "ADR X10, 0xFFFFFFFFFFFFFA1C",
    0x00B0D964: "LDRH W11, [X8, X9, LSL #1]",
    0x00B0D968: "ADD X10, X10, X11, 0x2, LSL",
    0x00B0D96C: "BR X10",
    0x00B0DEC0: "ADRP X8, 0xF8D000",
    0x00B0DEC4: "LDR D9, [X8 + 0x530]",
    0x00B138C4: "ADRP X8, 0xF29000",
    0x00B138C8: "LDR D9, [X8 + 0x9C8]",
    0x00B0DDE0: "LDR D10, [X8 + 0x520]",
    0x00B0DDE8: "LDR D11, [X8 + 0x528]",
    0x00B18404: "LDR W8, [X19 + 0xA4]",
    0x00B1840C: "B.EQ 0xB18D74",
    0x00B18440: "B.EQ 0xB18A30",
    0x00B18D7C: "BL 0xB409B0",
    0x00B18D80: "CMP W0, 0x1",
    0x00B18D84: "B.LT 0xB18410",
    0x00B18D88: "LDR X0, [X19 + 0x140]",
    0x00B18DA8: "LDR X21, [X19 + 0xB0]",
    0x00B18DD4: "BL 0xD028EC",
    0x00B18DD8: "TBNZ X0, 0x0, 0xB19924",
    0x00B18414: "BL 0x16E6848",
    0x00B1841C: "FCMP D0, D10",
    0x00B18420: "B.PL 0xB18444",
    0x00B18A44: "LDR W8, [X0 + 0x18]",
    0x00B18A4C: "B.GE 0xB18444",
    0x00B18AB0: "LDR W8, [X8 + 0x94]",
    0x00B18AB4: "CMP W8, 0x7",
    0x00B18AB8: "B.EQ 0xB18C34",
    0x00B18C38: "BL 0x16E6848",
    0x00B18C3C: "LDR W8, [X19 + 0x138]",
    0x00B18C40: "MOVZ W9, 0x6666",
    0x00B18C44: "MOVK W9, 0x3F660000",
    0x00B18C4C: "FCMP S0, S1",
    0x00B18C50: "B.PL 0xB18DF0",
    0x00B18C54: "SUB W1, W8, 0x5",
    0x00B18C60: "BL 0xB40294",
    0x00B18C8C: "MOVZ W9, 0x7A",
    0x00B18C9C: "LDR W8, [X19 + 0x28]",
    0x00B18CDC: "BL 0xB452A4",
    0x00B18D18: "MOVZ W9, 0x7A",
    0x00B18D28: "LDR W8, [X19 + 0x28]",
    0x00B18D6C: "BL 0xB72B70",
    0x00B18DF0: "ADD W1, W8, 0x1E",
    0x00B18DFC: "BL 0xB40294",
    0x00B18E28: "MOVZ W9, 0x7B",
    0x00B18E38: "LDR W8, [X19 + 0x28]",
    0x00B18E78: "BL 0xB452A4",
    0x00B18EB4: "MOVZ W9, 0x7B",
    0x00B18EC4: "LDR W8, [X19 + 0x28]",
    0x00B18EF0: "LDR W8, [X31 + 0x10]",
    0x00B18F08: "BL 0xB72B70",
    0x00B18F30: "BL 0xB4056C",
    0x00B18F34: "B 0xB0D37C",
    0x00B18474: "FCSEL D1, D9, D10, NE",
    0x00B1847C: "B.LE 0xB184CC",
    0x00B184A8: "TBNZ X0, 0x0, 0xB184CC",
    0x00B184C8: "B.GE 0xB19110",
    0x00B18504: "FCSEL D12, D1, D0, NE",
    0x00B1853C: "FCSEL D1, D1, D12, NE",
    0x00B18550: "B.LE 0xB1BC30",
    0x00B1855C: "B.NE 0xB1BC30",
    0x00B1857C: "TBNZ X0, 0x0, 0xB1BC30",
    0x00B18588: "B.LT 0xB1BC30",
    0x00B18598: "CBNZ W8, 0xB1BC30",
    0x00B185A4: "B.LT 0xB1BC30",
}

NO_PARTNER_GATE_CONDITIONAL_TARGETS = {
    0x00B1840C: 0x00B18D74,
    0x00B18420: 0x00B18444,
    0x00B18440: 0x00B18A30,
    0x00B18434: 0x00B18444,
    0x00B18A4C: 0x00B18444,
    0x00B18AB8: 0x00B18C34,
    0x00B18C50: 0x00B18DF0,
    0x00B1847C: 0x00B184CC,
    0x00B18488: 0x00B184CC,
    0x00B184BC: 0x00B184CC,
    0x00B184C8: 0x00B19110,
    0x00B18550: 0x00B1BC30,
    0x00B1855C: 0x00B1BC30,
    0x00B18588: 0x00B1BC30,
    0x00B185A4: 0x00B1BC30,
    0x00B18D84: 0x00B18410,
    0x00B18DA4: 0x00B18410,
}

NO_PARTNER_GATE_TEST_TARGETS = {
    0x00B184A8: 0x00B184CC,
    0x00B1857C: 0x00B1BC30,
    0x00B18DD8: 0x00B19924,
}

NO_PARTNER_EVENT121_INSTRUCTIONS = {
    0x00B19924: "LDR W8, [X19 + 0x138]",
    0x00B19928: "SUB W1, W8, 0xA",
    0x00B19934: "BL 0xB40294",
    0x00B19944: "MOVZ W1, 0x4",
    0x00B19948: "BL 0xA549C4",
    0x00B19960: "MOVZ W9, 0x79",
    0x00B19964: "STR W9, [X21 + 0x24]",
    0x00B19974: "STR W8, [X21 + 0x28]",
    0x00B1998C: "BL 0xD0192C",
    0x00B199A0: "STR W8, [X21 + 0x2C]",
    0x00B199B0: "BL 0xB452A4",
    0x00B199D8: "BL 0xA549C4",
    0x00B199EC: "MOVZ W9, 0x79",
    0x00B199F0: "STR W9, [X22 + 0x20]",
    0x00B199FC: "LDR W8, [X19 + 0x28]",
    0x00B19A00: "STR W8, [X22 + 0x24]",
    0x00B19A18: "BL 0xD0192C",
    0x00B19A2C: "STR W8, [X22 + 0x28]",
    0x00B19A40: "BL 0xB72B70",
    0x00B19A44: "B 0xB0D37C",
}

NO_PARTNER_FAMILY_SEVEN_INSTRUCTIONS = {
    0x00B18C3C: "LDR W8, [X19 + 0x138]",
    0x00B18C54: "SUB W1, W8, 0x5",
    0x00B18C60: "BL 0xB40294",
    0x00B18C8C: "MOVZ W9, 0x7A",
    0x00B18C9C: "LDR W8, [X19 + 0x28]",
    0x00B18CDC: "BL 0xB452A4",
    0x00B18D18: "MOVZ W9, 0x7A",
    0x00B18D28: "LDR W8, [X19 + 0x28]",
    0x00B18D6C: "BL 0xB72B70",
    0x00B18D70: "B 0xB0D37C",
    0x00B18DF0: "ADD W1, W8, 0x1E",
    0x00B18DFC: "BL 0xB40294",
    0x00B18E28: "MOVZ W9, 0x7B",
    0x00B18E38: "LDR W8, [X19 + 0x28]",
    0x00B18E78: "BL 0xB452A4",
    0x00B18EB4: "MOVZ W9, 0x7B",
    0x00B18EC4: "LDR W8, [X19 + 0x28]",
    0x00B18EF0: "LDR W8, [X31 + 0x10]",
    0x00B18F08: "BL 0xB72B70",
    0x00B18F30: "BL 0xB4056C",
    0x00B18F34: "B 0xB0D37C",
}

NO_PARTNER_EVENT121_CALL_TARGETS = {
    0x00B19934: 0x00B40294,  # person.set_feel
    0x00B199B0: 0x00B452A4,  # person.addhistory
    0x00B19A40: 0x00B72B70,  # root.addhistorya
}

NO_PARTNER_FAMILY_SEVEN_CALL_TARGETS = {
    0x00B18C60: 0x00B40294,  # person.set_feel for event 122
    0x00B18CDC: 0x00B452A4,  # person.addhistory for event 122
    0x00B18D6C: 0x00B72B70,  # root.addhistorya for event 122
    0x00B18DFC: 0x00B40294,  # person.set_feel for event 123
    0x00B18E78: 0x00B452A4,  # person.addhistory for event 123
    0x00B18F08: 0x00B72B70,  # root.addhistorya for event 123
    0x00B18F30: 0x00B4056C,  # person.defriends(friendId) after event 123
}

EVENT121_FORMATTER_RESOURCE_SITES = {
    "event0": (0x00AFF00C, 0x00AFF010, 0x00AFF014, 8, "X1"),
    "event1": (0x00AFF058, 0x00AFF05C, 0x00AFF060, 8, "X1"),
    "eventt1210": (0x00AFF0E8, 0x00AFF0EC, 0x00AFF0F0, 8, "X1"),
    "eventt1201": (0x00AFF158, 0x00AFF15C, 0x00AFF160, 8, "X1"),
    "name": (0x00AFF0B4, 0x00AFF0B8, 0x00AFF0BC, 21, "X0"),
}

FAMILY_SEVEN_FORMATTER_RESOURCE_SITES = {
    "event0": (0x00AF9BF8, 0x00AF9BFC, 0x00AF9C00, 8, "X1"),
    "event1": (0x00AF9C44, 0x00AF9C48, 0x00AF9C4C, 8, "X1"),
    "eventt1220": (0x00AF9CD4, 0x00AF9CD8, 0x00AF9CDC, 8, "X1"),
    "eventt1221": (0x00AF9D4C, 0x00AF9D50, 0x00AF9D54, 8, "X1"),
    "name": (0x00AF9CA0, 0x00AF9CA4, 0x00AF9CA8, 8, "X0"),
    "info": (0x00AF9D18, 0x00AF9D1C, 0x00AF9D20, 8, "X0"),
    "eventt1230": (0x00AFAB9C, 0x00AFABA0, 0x00AFABA4, 8, "X1"),
    "eventt1231": (0x00AFAC14, 0x00AFAC18, 0x00AFAC1C, 8, "X1"),
    "eventt1232": (0x00AFAC84, 0x00AFAC88, 0x00AFAC8C, 8, "X1"),
    "name_event123": (0x00AFAB68, 0x00AFAB6C, 0x00AFAB70, 21, "X0"),
    "info_event123": (0x00AFABE0, 0x00AFABE4, 0x00AFABE8, 8, "X0"),
}

APPRENTICE_COUNT_INSTRUCTIONS = {
    0x00B40A04: "LDR X0, [X19 + 0xB0]",
    0x00B40A24: "LDR W8, [X0 + 0x18]",
    0x00B40A60: "MOV X1, X21",
    0x00B40A78: "BL 0xB727B0",
    0x00B40A7C: "ADD W20, W20, W0",
}

CTODAY_EXPECTED_INSTRUCTIONS = {
    0x00BCEBA0: "LDRB W8, [X21 + 0x78]",
    0x00BCEBA4: "TBNZ X8, 0x0, 0xBCEA74",
    0x00BCEBA8: "LDRB W8, [X21 + 0x158]",
    0x00BCEBAC: "TBZ X8, 0x0, 0xBCEBD8",
    0x00BCEBB0: "LDRB W8, [X21 + 0x60]",
    0x00BCEBB4: "CMP W8, 0x1",
    0x00BCEBB8: "B.NE 0xBCEA80",
    0x00BCEBC4: "BL 0xB41070",
    0x00BCEBD0: "BL 0xB0CDA8",
    0x00BCEBD4: "B 0xBCEA80",
    0x00BCEBD8: "LDRB W8, [X21 + 0x68]",
    0x00BCEBDC: "TBNZ X8, 0x0, 0xBCEA80",
    0x00BCEBE0: "LDRB W9, [X21 + 0x60]",
    0x00BCEBE4: "LDRB W8, [X21 + 0x136]",
    0x00BCEBE8: "TBZ X9, 0x0, 0xBCEC90",
    0x00BCEBEC: "TBNZ X8, 0x0, 0xBCEC94",
    0x00BCEC90: "TBZ X8, 0x0, 0xBCEA80",
    0x00BCEC94: "MOV X0, X21",
    0x00BCEC9C: "BL 0xB46F24",
    0x00BCECA0: "B 0xBCEA80",
    0x00BCEDE4: "BL 0xB41070",
    0x00BCEE24: "BL 0xB0CDA8",
    0x00BCEE28: "B 0xBCEA80",
}

CTODAY_CONTROL_TARGETS = {
    0x00BCEBA4: ("test", 0x00BCEA74),
    0x00BCEBAC: ("test", 0x00BCEBD8),
    0x00BCEBB8: ("conditional", 0x00BCEA80),
    0x00BCEBD4: ("unconditional", 0x00BCEA80),
    0x00BCEBDC: ("test", 0x00BCEA80),
    0x00BCEBE8: ("test", 0x00BCEC90),
    0x00BCEBEC: ("test", 0x00BCEC94),
    0x00BCEC90: ("test", 0x00BCEA80),
    0x00BCECA0: ("unconditional", 0x00BCEA80),
    0x00BCEBC4: ("call", 0x00B41070),
    0x00BCEBD0: ("call", 0x00B0CDA8),
    0x00BCEC9C: ("call", 0x00B46F24),
    0x00BCEDE4: ("call", 0x00B41070),
    0x00BCEE24: ("call", 0x00B0CDA8),
    0x00BCEE28: ("unconditional", 0x00BCEA80),
}

FACE_LITERAL_SITES = {
    "slots_10_11": {
        "adrp_pc": 0x00B1CFE4,
        "load_pc": 0x00B1CFE8,
        "load_offset": 0x3C8,
        "slots": [10, 11],
        "values": [0, 80],
    },
    "slots_16_17": {
        "adrp_pc": 0x00B1D2A4,
        "load_pc": 0x00B1D2A8,
        "load_offset": 0x560,
        "slots": [16, 17],
        "values": [15, 200],
    },
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def parse_instructions(body: str) -> dict[int, str]:
    disassembly = body.split("\nISIL:", 1)[0]
    return {
        int(match.group(1), 16): match.group(2).strip()
        for line in disassembly.splitlines()
        if (match := re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line))
    }


def sign_extend(value: int, width: int) -> int:
    return value - (1 << width) if value & (1 << (width - 1)) else value


def conditional_target(pc: int, word: int) -> int:
    return pc + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)


def test_branch_target(pc: int, word: int) -> int:
    return pc + (sign_extend((word >> 5) & 0x3FFF, 14) << 2)

def unconditional_branch_target(pc: int, word: int) -> int:
    if word & 0xFC000000 != 0x14000000:
        raise ValueError(f"{pc:#x} is not an unconditional B: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def adday_d9_control_flow_evidence(person_isil: str, binary: bytes, segments) -> dict:
    """Trace D9 definitions to the tag-13 select through the pinned adday CFG."""
    body = method_body(person_isil, "System.Void addday()")
    text_instructions = parse_instructions(body)
    decoded = {}
    for pc, text in text_instructions.items():
        op, _, args = text.partition(" ")
        decoded[pc] = (op, args)
    addresses = sorted(decoded)
    if not addresses or addresses[0] != 0x00B0CDA8:
        raise ValueError("Pinned addday method entry changed")
    next_pc = {pc: addresses[i + 1] if i + 1 < len(addresses) else None for i, pc in enumerate(addresses)}

    switch_pc = 0x00B0D96C
    switch_page = adrp_target(binary, 0x00B0D958, expected_reg=8)
    switch_va = add_target(binary, 0x00B0D95C, 8, switch_page)
    adr_word = u32(binary, file_offset_for_va(segments, 0x00B0D960, 4))
    if adr_word & 0x9F000000 != 0x10000000:
        raise ValueError(f"adday switch base is no longer ADR: {adr_word:#010x}")
    adr_imm = (((adr_word >> 5) & 0x7FFFF) << 2) | ((adr_word >> 29) & 0x3)
    switch_base = 0x00B0D960 + sign_extend(adr_imm, 21)
    switch_count = 0x92  # W9 is range checked against 0x91 before the indexed read.
    switch_bytes = binary[
        file_offset_for_va(segments, switch_va, switch_count * 2):
        file_offset_for_va(segments, switch_va, switch_count * 2) + switch_count * 2
    ]
    if len(switch_bytes) != switch_count * 2:
        raise ValueError("adday type switch table is truncated")
    switch_targets = {
        switch_base + (struct.unpack_from("<H", switch_bytes, i * 2)[0] << 2)
        for i in range(switch_count)
    }
    if decoded.get(switch_pc) != ("BR", "X10") or not switch_targets.issubset(decoded):
        raise ValueError("adday type switch dispatch changed or targets left the pinned method")

    successors: dict[int, list[int]] = {pc: [] for pc in addresses}
    for pc, (op, args) in decoded.items():
        following = next_pc[pc]
        hex_operands = re.findall(r"0x([0-9A-Fa-f]+)", args)
        target = None
        if hex_operands:
            target = int(hex_operands[-1] if op in ("TBZ", "TBNZ") else hex_operands[0], 16)
        if op == "B":
            if target in decoded:
                successors[pc].append(target)
        elif op.startswith("B.") or op in ("CBZ", "CBNZ", "TBZ", "TBNZ"):
            if target in decoded:
                successors[pc].append(target)
            if following is not None:
                successors[pc].append(following)
        elif op == "BR":
            if pc != switch_pc:
                raise ValueError(f"Unexpected indirect branch in addday at {pc:#x}")
            successors[pc].extend(sorted(switch_targets))
        elif op not in ("RET", "BRK", "HLT") and following is not None:
            successors[pc].append(following)

    entry = addresses[0]
    selector = 0x00B18474
    reachable = set()
    stack = [entry]
    while stack:
        pc = stack.pop()
        if pc in reachable:
            continue
        reachable.add(pc)
        stack.extend(successors[pc])

    predecessors: dict[int, list[int]] = {pc: [] for pc in addresses}
    for pc, targets in successors.items():
        for target in targets:
            predecessors[target].append(pc)
    writers = {
        pc: op
        for pc, (op, args) in decoded.items()
        if args.split(",", 1)[0].strip() == "D9" and op not in ("STR", "STUR", "STP")
    }
    if set(writers) != {0x00B0D398, 0x00B0DEC4, 0x00B138C8}:
        raise ValueError(f"Unexpected addday D9 writes: {[hex(pc) for pc in sorted(writers)]}")
    incoming = {pc: set() for pc in reachable}
    outgoing = {pc: set() for pc in reachable}
    incoming[entry] = {"METHOD_ENTRY"}
    changed = True
    while changed:
        changed = False
        for pc in addresses:
            if pc not in reachable:
                continue
            merged = set(incoming[pc])
            for predecessor in predecessors[pc]:
                if predecessor in reachable:
                    merged.update(outgoing[predecessor])
            op = writers.get(pc)
            if op == "LDP":  # Restore the callee-saved D9 value captured at method entry.
                after = {"METHOD_ENTRY"}
            elif op:
                after = {hex(pc)}
            else:
                after = merged
            if merged != incoming[pc] or after != outgoing[pc]:
                incoming[pc] = merged
                outgoing[pc] = after
                changed = True
    if selector not in reachable:
        raise ValueError("The tag-13 D9 selector is unreachable in the pinned addday CFG")
    reaching = incoming[selector]
    expected_reaching = {"0xb0dec4", "METHOD_ENTRY"}
    if reaching != expected_reaching:
        raise ValueError(f"Unexpected tag-13 D9 reaching set: {sorted(reaching)}")
    return {
        "method_entry_va": hex(entry),
        "selector_va": hex(selector),
        "reachable_instruction_count": len(reachable),
        "type_switch": {
            "dispatch_va": hex(switch_pc),
            "table_va": hex(switch_va),
            "relative_target_base_va": hex(switch_base),
            "index_range": [0, switch_count - 1],
            "entry_count": switch_count,
            "unique_reachable_targets": len(switch_targets),
            "table_sha256": sha256(switch_bytes),
        },
        "d9_write_sites": [
            {"va": hex(pc), "instruction": text_instructions[pc], "reaches_selector": hex(pc) in reaching}
            for pc in sorted(writers)
        ],
        "reaching_definitions": sorted(reaching),
        "non_reaching_load_sites": [hex(pc) for pc in sorted(writers) if decoded[pc][0] == "LDR" and hex(pc) not in reaching],
        "entry_value_condition": "At the selector, tag-13 lookup nonzero selects D9; zero selects D10. The static CFG retains METHOD_ENTRY as a reaching D9 value, so the tag-13 condition on that path still needs semantic proof.",
    }


def find_pet_probe(value):
    if isinstance(value, dict):
        probe = value.get("pet_generation_route_static_probe")
        if isinstance(probe, dict):
            return probe
        for child in value.values():
            result = find_pet_probe(child)
            if result is not None:
                return result
    elif isinstance(value, list):
        for child in value:
            result = find_pet_probe(child)
            if result is not None:
                return result
    return None


def main() -> None:
    prior_report = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    prior_supplemental = prior_report.get("supplemental_hash_pinned_findings", {})
    if not isinstance(prior_supplemental, dict):
        prior_supplemental = {}
    scheduler = prior_supplemental.get("native_adday_scheduler_order")
    if isinstance(scheduler, dict):
        scheduler["status"] = "HASH_PINNED_SELECTED_GATE_CONTINUATIONS; PROTOTYPE_PARTIALLY_SCHEDULED; UPSTREAM_AND_ALTERNATE_ROUTE_COVERAGE_PARTIAL"
        scheduler["prototype_gap"] = {
            "file": "src/game.mjs",
            "event81_handling_lines": "12173-12208",
            "pet_creator": "createNativeAddayPet after event-81 handling",
            "guest_creator": "createNativeAddayGuest after the pet route",
            "observation": "The same-sex partner route and pet creator are wired. No-partner events 121/122/123 are modeled as early returns; when they miss, the D10 entry gate, unresolved tag-13/D9 reaching definition, tag-10 divisor gate, and three shared gates feed the same tag-4 pet creator. Other alternate side-route effects and whole-xun RNG order remain partial.",
        }
        scheduler["prototype_integration"] = {
            "status": "PARTIAL",
            "modeled_entry": "same-sex source/partner route with verified 1/3600, 1/36000, 1/3600 pre-gates",
            "modeled_pet_gates": "tag-4-dependent 1/36000 or 1/360000, then 1/3600 or 1/36000; flag 0 is required and removed before creation",
            "success_return": "0x00B1D3CC -> 0x00B0D37C skips guest creator 0x00B20144",
            "verification": "Focused pet/name/face tests and the selected native-save, game and UI test files passed; see native_adday_pet_generation_route_refinement for the exact commands.",
            "unresolved": [
                "effective no-partner D9 reaching definition, alternate side-route effects, and whole-xun draw chronology",
                "personal-history timestamp/formatter parity for events 103/104/107/108/109",
                "whole-xun RNG and controlled original-app creation output",
            ],
        }
        scheduler["implementation_gate"] = "Core partner and no-partner pet-creation gates are integrated through the shared creator. The tag-13 route stops with an explicit unknown because different D9 loads exist and the reaching definition is not resolved; other alternate no-partner side routes also remain explicit stops."
    paths = {
        "UnityFramework": UNITY,
        "person.txt": PERSON_ISIL,
        "person.cs": PERSON_FIELDS,
        "dns.txt": DNS_ISIL,
        "dns.cs": DNS_FIELDS,
        "root.txt": ROOT_ISIL,
        "infohistory.txt": INFOHISTORY_ISIL,
        "Dictionary`2.txt": DICTIONARY_ISIL,
        "Dictionary`2_NestedType_Enumerator.txt": DICTIONARY_ENUMERATOR_ISIL,
        "List`1.txt": LIST_ISIL,
        "global-metadata.dat": GLOBAL_METADATA,
        "MetadataUsageType.cs": METADATA_USAGE_TYPE,
        "resources.assets-40-af.json": RESOURCE_SAMPLE,
        "native-event21-history-schema-analysis.json": PERSONAL_HISTORY_REPORT,
        "native-event53-sect-history-analysis.json": SECT_HISTORY_REPORT,
    }
    source_hashes = {}
    source_bytes = {}
    for name, path in paths.items():
        data = path.read_bytes()
        digest = sha256(data)
        if digest != EXPECTED_HASHES[name]:
            raise ValueError(f"SHA-256 changed for {name}: expected {EXPECTED_HASHES[name]}, got {digest}")
        source_hashes[name] = digest
        source_bytes[name] = data

    resource_sample = json.loads(source_bytes["resources.assets-40-af.json"])
    if resource_sample.get("eventt1210") != EXPECTED_EVENT121_TEXT:
        raise ValueError("Packaged eventt1210 text changed; re-review the event-121 resource binding")

    fields = source_bytes["person.cs"].decode("utf-8")
    for field in (
        "public int id; //Field offset: 0x28",
        "public int _sex; //Field offset: 0x64",
        "public int _age; //Field offset: 0x6C",
        "public bool ispet; //Field offset: 0x78",
        "public int _fami; //Field offset: 0x94",
        "public int master; //Field offset: 0x98",
        "public int father; //Field offset: 0x9C",
        "public int mother; //Field offset: 0xA0",
        "public int partner; //Field offset: 0xA4",
        "public List<Int32> apprentices; //Field offset: 0xB0",
        "public List<Int32> friends; //Field offset: 0x140",
        "public List<Int32> apprentices; //Field offset: 0xB0",
        "public List<Int32> friends; //Field offset: 0x140",
    ):
        if field not in fields:
            raise ValueError(f"Native person field mapping changed: {field}")

    dns_fields = source_bytes["dns.cs"].decode("utf-8")
    for field in (
        "public static root root0; //Field offset: 0x28",
        "public static Dictionary<Int32, person> persons; //Field offset: 0x30",
        "public static Dictionary<Int32, person> persons0; //Field offset: 0x38",
        "public static Dictionary<Int32, Int32[]> personsface; //Field offset: 0x40",
    ):
        if field not in dns_fields:
            raise ValueError(f"Native dns static-field mapping changed: {field}")

    person_text = source_bytes["person.txt"].decode("utf-8")
    instructions = parse_instructions(method_body(person_text, "System.Void addday()"))
    for pc, expected in EXPECTED_INSTRUCTIONS.items():
        actual = instructions.get(pc)
        if actual != expected:
            raise ValueError(f"Cpp2IL instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")
    for pc, expected in NO_PARTNER_GATE_INSTRUCTIONS.items():
        actual = instructions.get(pc)
        if actual != expected:
            raise ValueError(f"No-partner gate instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")
    for pc, expected in NO_PARTNER_EVENT121_INSTRUCTIONS.items():
        actual = instructions.get(pc)
        if actual != expected:
            raise ValueError(f"No-partner event-121 instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")
    for pc, expected in NO_PARTNER_FAMILY_SEVEN_INSTRUCTIONS.items():
        actual = instructions.get(pc)
        if actual != expected:
            raise ValueError(f"No-partner family-7 instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")
    event121_random_calls = {
        hex(pc): instruction
        for pc, instruction in instructions.items()
        if 0x00B19924 <= pc <= 0x00B19A44 and instruction == "BL 0x16E6848"
    }
    if event121_random_calls:
        raise ValueError(f"Unexpected UnityEngine.Random.value call in event-121 block: {event121_random_calls}")

    apprentice_count = parse_instructions(method_body(person_text, "System.Int32 apprenticescount()"))
    for pc, expected in APPRENTICE_COUNT_INSTRUCTIONS.items():
        actual = apprentice_count.get(pc)
        if actual != expected:
            raise ValueError(f"apprenticescount instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")

    dns_text = source_bytes["dns.txt"].decode("utf-8")
    rejobt = parse_instructions(method_body(dns_text, "System.Int32 rejobt(System.Int32 n)"))
    if rejobt.get(0x00B2C9C8) != "CMP W0, 0x63":
        raise ValueError("The pinned dns.rejobt method no longer begins at 0xB2C9C8")

    dictionary_text = source_bytes["Dictionary`2.txt"].decode("utf-8")
    get_item = parse_instructions(method_body(dictionary_text, "TValue get_Item(TKey key)"))
    if 0x00CC027C not in get_item:
        raise ValueError("Dictionary.get_Item no longer resolves to 0xCC027C")
    get_enumerator = parse_instructions(method_body(
        dictionary_text,
        "System.Collections.Generic.Dictionary`2+Enumerator<TKey, TValue> GetEnumerator()",
    ))
    if 0x00CC1724 not in get_enumerator:
        raise ValueError("Dictionary.GetEnumerator no longer resolves to 0xCC1724")

    enumerator_text = source_bytes["Dictionary`2_NestedType_Enumerator.txt"].decode("utf-8")
    move_next = parse_instructions(method_body(enumerator_text, "System.Boolean MoveNext()"))
    if 0x00CD65B0 not in move_next:
        raise ValueError("Dictionary Enumerator.MoveNext no longer resolves to 0xCD65B0")

    binary = source_bytes["UnityFramework"]
    segments = macho_segments(binary)
    d10_threshold_page = adrp_target(binary, 0x00B0DDDC, expected_reg=8)
    d10_threshold_literal_va = d10_threshold_page + 0x520
    d10_threshold_value = struct.unpack_from(
        "<d", binary, file_offset_for_va(segments, d10_threshold_literal_va, 8)
    )[0]
    d10_definition_sites = []
    for pc, instruction in instructions.items():
        if not 0x00B0DDE0 <= pc <= 0x00B1841C:
            continue
        if re.match(r"^(?:LDR|LDUR|FMOV|FCVT|FCSEL|FADD|FSUB|FMUL|FDIV|FNEG|FABS) D10(?:,|$)", instruction):
            d10_definition_sites.append(pc)
        elif instruction.startswith(("LDP ", "LDNP ")) and re.search(r"^\S+\s+[^,]+,\s*D10(?:,|\s|$)", instruction):
            d10_definition_sites.append(pc)
    if (d10_threshold_literal_va != 0x001A9A520
            or not math.isclose(d10_threshold_value, 1 / 3600, rel_tol=0, abs_tol=0)
            or d10_definition_sites != [0x00B0DDE0]):
        raise ValueError(
            "No-partner D10 threshold changed: "
            f"literal={d10_threshold_literal_va:#x}, value={d10_threshold_value!r}, "
            f"definitions={[hex(pc) for pc in d10_definition_sites]}"
        )
    d10_threshold_evidence = {
        "definition_va": "0x00B0DDE0",
        "raw_instruction_word": hex(RAW_WORDS[0x00B0DDE0]),
        "literal_va": hex(d10_threshold_literal_va),
        "value": d10_threshold_value,
        "rational": "1/3600",
        "definitions_through_comparison": [hex(pc) for pc in d10_definition_sites],
        "comparison_va": "0x00B1841C",
    }
    d9_load_sites = [
        (pc, instruction)
        for pc, instruction in instructions.items()
        if re.match(r"^LDR D9, \[X8 \+ 0x[0-9A-F]+\]$", instruction)
    ]
    expected_d9_load_sites = [
        (0x00B0DEC4, "LDR D9, [X8 + 0x530]"),
        (0x00B138C8, "LDR D9, [X8 + 0x9C8]"),
    ]
    if sorted(d9_load_sites) != expected_d9_load_sites:
        raise ValueError(f"adday D9 literal-load sites changed: {[(hex(pc), text) for pc, text in d9_load_sites]}")
    d9_control_flow = adday_d9_control_flow_evidence(person_text, binary, segments)
    d9_register_sources = []
    for load_pc, expected_literal_va, expected_value, adrp_pc, offset in (
        (0x00B0DEC4, 0x001A9A530, 1 / 36000, 0x00B0DEC0, 0x530),
        (0x00B138C8, 0x001A3C9C8, 0.1, 0x00B138C4, 0x9C8),
    ):
        page = adrp_target(binary, adrp_pc, expected_reg=8)
        literal_va = page + offset
        value = struct.unpack_from("<d", binary, file_offset_for_va(segments, literal_va, 8))[0]
        if literal_va != expected_literal_va or not math.isclose(value, expected_value, rel_tol=0, abs_tol=0):
            raise ValueError(
                f"D9 literal changed at {load_pc:#x}: VA={literal_va:#x}, value={value!r}"
            )
        d9_register_sources.append({
            "load_va": hex(load_pc),
            "raw_load_word": hex(RAW_WORDS[load_pc]),
            "literal_va": hex(literal_va),
            "value": value,
            "rational_or_exact": "1/36000" if value == 1 / 36000 else "0.1",
        })
    d9_register_evidence = {
        "selector_va": "0x00B18474",
        "selector_instruction": instructions[0x00B18474],
        "effective_value_at_tag13_select": "UNRESOLVED_REACHING_DEFINITION",
        "observed_method_load_sites": d9_register_sources,
        "control_flow": d9_control_flow,
        "limitation": "Pinned adday CFG plus its indexed type switch shows 0x00B138C8 (D9=0.1) cannot reach 0x00B18474. The only explicit reaching load is 0x00B0DEC4 (D9=1/36000), but METHOD_ENTRY also reaches the selector. FCSEL chooses D9 only when the tag-13 lookup is nonzero; proving that condition cannot occur on METHOD_ENTRY paths remains necessary before fixing the probability.",
    }
    event121_second_table_va = add_target(
        binary, 0x00AF89D0, 10, adrp_target(binary, 0x00AF89CC, 10)
    )
    if event121_second_table_va != 0x001A9A452:
        raise ValueError(f"infohistory second dispatch table changed: {event121_second_table_va:#x}")
    event121_table_entry_va = event121_second_table_va + (121 - 78) * 2
    event121_table_halfword = struct.unpack_from(
        "<H", binary, file_offset_for_va(segments, event121_table_entry_va, 2)
    )[0]
    event121_formatter_branch = 0x00AF89E4 + (event121_table_halfword << 2)
    if event121_table_entry_va != 0x001A9A4A8 or event121_table_halfword != 0x197A or event121_formatter_branch != 0x00AFEFCC:
        raise ValueError(
            "infohistory event-121 dispatch changed: "
            f"entry={event121_table_entry_va:#x}, halfword={event121_table_halfword:#x}, "
            f"target={event121_formatter_branch:#x}"
        )
    infohistory_text = source_bytes["infohistory.txt"].decode("utf-8")
    formatter_instructions = parse_instructions(
        method_body(infohistory_text, "System.String[] re(System.Int32[] list)")
    )
    formatter_expected = {
        0x00AFEFCC: "ADRP X8, 0x1336000",
        0x00AFEFD8: "MOVZ W1, 0x5",
        0x00AFF014: "LDR X1, [X8]",
        0x00AFF028: "BL 0xCC027C",
        0x00AFF080: "BL 0xE00B40",
        0x00AFF0D4: "BL 0x9465BC",
        0x00AFF0FC: "BL 0xCC027C",
        0x00AFF144: "BL 0x9465BC",
        0x00AFF16C: "BL 0xCC027C",
        0x00AFF180: "B 0xAF9B94",
    }
    for pc, expected in formatter_expected.items():
        actual = formatter_instructions.get(pc)
        if actual != expected:
            raise ValueError(f"event-121 formatter instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")
    if f"0x{event121_formatter_branch:08X}" not in infohistory_text:
        raise ValueError("Resolved event-121 formatter target is absent from hash-pinned infohistory.txt")
    event121_formatter_resources = {}
    for key, (adrp_pc, add_pc, load_pc, register, destination) in EVENT121_FORMATTER_RESOURCE_SITES.items():
        slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(source_bytes["global-metadata.dat"], handle)
        if literal != key or formatter_instructions.get(load_pc) != f"LDR {destination}, [X{register}]":
            raise ValueError(f"event-121 formatter StringLiteral binding changed for {key} at {slot:#x}")
        if key in EXPECTED_EVENT121_RESOURCES and resource_sample.get(key) != EXPECTED_EVENT121_RESOURCES[key]:
            raise ValueError(f"event-121 localized resource changed: {key}")
        event121_formatter_resources[key] = {
            "slot_va": hex(slot),
            "metadata_literal_index": literal_index,
            "key": literal,
            "text": resource_sample.get(key),
            "role": "dynamic-name-token" if key == "name" else "localized-resource",
        }
    family_seven_formatter_dispatch = {}
    family_seven_formatter_resources = {}
    for event_id, expected_entry, expected_halfword, expected_target, output_array_length in (
        (122, 0x001A9A4AA, 0x0475, 0x00AF9BB8, 5),
        (123, 0x001A9A4AC, 0x0827, 0x00AFAA80, 7),
    ):
        table_entry_va = event121_second_table_va + (event_id - 78) * 2
        table_halfword = struct.unpack_from(
            "<H", binary, file_offset_for_va(segments, table_entry_va, 2)
        )[0]
        formatter_branch = 0x00AF89E4 + (table_halfword << 2)
        if (table_entry_va != expected_entry or table_halfword != expected_halfword
                or formatter_branch != expected_target):
            raise ValueError(
                f"infohistory event-{event_id} dispatch changed: entry={table_entry_va:#x}, "
                f"halfword={table_halfword:#x}, target={formatter_branch:#x}"
            )
        if f"0x{formatter_branch:08X}" not in infohistory_text:
            raise ValueError(f"Resolved event-{event_id} formatter target is absent from hash-pinned infohistory.txt")
        family_seven_formatter_dispatch[str(event_id)] = {
            "table_entry_va": hex(table_entry_va),
            "halfword": hex(table_halfword),
            "table_va": hex(event121_second_table_va),
            "dispatch_table": "infohistory second formatter table; event ID uses index eventId - 78",
            "branch_base_va": "0x00AF89E4",
            "branch_target_va": hex(formatter_branch),
            "method": "infohistory.re(System.Int32[] list)",
            "output_array_length": output_array_length,
        }
    family_seven_formatter_expected = {
        0x00AF9BC4: "MOVZ W1, 0x5",
        0x00AF9C00: "LDR X1, [X8]",
        0x00AF9CA8: "LDR X0, [X8]",
        0x00AF9CDC: "LDR X1, [X8]",
        0x00AF9D54: "LDR X1, [X8]",
        0x00AFAA8C: "MOVZ W1, 0x7",
        0x00AFAAC8: "LDR X1, [X8]",
        0x00AFAB14: "LDR X1, [X8]",
        0x00AFAB70: "LDR X0, [X21]",
        0x00AFABE8: "LDR X0, [X8]",
        0x00AFABA4: "LDR X1, [X8]",
        0x00AFAC1C: "LDR X1, [X8]",
        0x00AFAC58: "LDR X0, [X21]",
        0x00AFAC8C: "LDR X1, [X8]",
    }
    for pc, expected in family_seven_formatter_expected.items():
        actual = formatter_instructions.get(pc)
        if actual != expected:
            raise ValueError(f"family-7 formatter instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")
    for key, (adrp_pc, add_pc, load_pc, register, destination) in FAMILY_SEVEN_FORMATTER_RESOURCE_SITES.items():
        slot = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
        handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
        literal_index, literal = decode_string_literal_handle(source_bytes["global-metadata.dat"], handle)
        if key == "name_event123":
            expected_literal = "name"
        elif key in ("info", "info_event123"):
            expected_literal = "info"
        else:
            expected_literal = key
        if literal != expected_literal or formatter_instructions.get(load_pc) != f"LDR {destination}, [X{register}]":
            raise ValueError(f"family-7 formatter StringLiteral binding changed for {key} at {slot:#x}")
        if literal in EXPECTED_FAMILY_SEVEN_RESOURCES and resource_sample.get(literal) != EXPECTED_FAMILY_SEVEN_RESOURCES[literal]:
            raise ValueError(f"family-7 localized resource changed: {literal}")
        family_seven_formatter_resources[key] = {
            "slot_va": hex(slot),
            "metadata_literal_index": literal_index,
            "key": literal,
            "text": resource_sample.get(literal),
            "role": "dynamic-name-token" if literal == "name" else "dynamic-info-token" if literal == "info" else "localized-resource",
        }
    call_targets = {}
    branch_targets = {}
    root_text = source_bytes["root.txt"].decode("utf-8")
    ctoday = parse_instructions(method_body(root_text, "System.Void ctoday()"))
    for pc, expected in CTODAY_EXPECTED_INSTRUCTIONS.items():
        actual = ctoday.get(pc)
        if actual != expected:
            raise ValueError(f"root.ctoday instruction changed at {pc:#x}: expected {expected!r}, got {actual!r}")
    for pc, (kind, expected) in CTODAY_CONTROL_TARGETS.items():
        word = u32(binary, file_offset_for_va(segments, pc, 4))
        if kind == "test":
            actual = test_branch_target(pc, word)
        elif kind == "conditional":
            actual = conditional_target(pc, word)
        elif kind == "unconditional":
            actual = unconditional_branch_target(pc, word)
        elif kind == "call":
            actual = branch_target(binary, segments, pc)
            call_targets[hex(pc)] = hex(actual)
        else:
            raise ValueError(f"Unsupported ctoday control-flow check kind: {kind}")
        if actual != expected:
            raise ValueError(f"root.ctoday target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        if kind != "call":
            branch_targets[hex(pc)] = hex(actual)

    checklive = parse_instructions(method_body(root_text, "System.Boolean checklive(System.Int32 p0n)"))
    if 0x00B727B0 not in checklive:
        raise ValueError("root.checklive no longer resolves to 0xB727B0")

    list_text = source_bytes["List`1.txt"].decode("utf-8")
    list_contains = parse_instructions(method_body(list_text, "System.Boolean Contains(T item)"))
    if 0x00D028EC not in list_contains:
        raise ValueError("List<T>.Contains no longer resolves to 0xD028EC")
    list_get_count = parse_instructions(method_body(list_text, "System.Int32 get_Count()"))
    if list_get_count.get(0x00D0187C) != "LDR W0, [X0 + 0x18]":
        raise ValueError("List<T>.get_Count no longer reads the count field at +0x18")

    raw_words = {}
    for pc, expected in RAW_WORDS.items():
        actual = u32(binary, file_offset_for_va(segments, pc, 4))
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {pc:#x}: expected {expected:#010x}, got {actual:#010x}")
        raw_words[hex(pc)] = hex(actual)

    type_info_page = adrp_target(binary, 0x00B0CDE0, expected_reg=25)
    type_info_slot = add_target(binary, 0x00B0CDE4, expected_reg=25, base=type_info_page)
    type_info_offset = file_offset_for_va(segments, type_info_slot, 8)
    type_info_usage = struct.unpack_from("<Q", binary, type_info_offset)[0]
    metadata = source_bytes["global-metadata.dat"]
    metadata_magic, metadata_version = struct.unpack_from("<II", metadata, 0)
    if metadata_magic != 0xFAB11BAF or metadata_version != 31:
        raise ValueError(f"Unexpected global-metadata header: {metadata_magic:#x}, version {metadata_version}")
    usage_type = (type_info_usage & 0xE0000000) >> 29
    encoded_usage_index = type_info_usage & 0x1FFFFFFF
    decoded_usage_index = encoded_usage_index >> 1 if metadata_version >= 27 else encoded_usage_index
    if (type_info_slot != 0x001E3ACB0 or type_info_usage != 0x20008B6D
            or usage_type != 1 or decoded_usage_index != 0x45B6):
        raise ValueError(
            f"dns TypeInfo usage slot changed: {type_info_slot:#x} {type_info_usage:#x} "
            f"type={usage_type} index={decoded_usage_index:#x}"
        )
    type_info_slot_evidence = {
        "slot_va": hex(type_info_slot),
        "raw_usage": hex(type_info_usage),
        "metadata_version": metadata_version,
        "usage_type": "TypeInfo",
        "usage_type_value": usage_type,
        "encoded_index": hex(encoded_usage_index),
        "decoded_index": hex(decoded_usage_index),
        "type_name_resolution": "UNRESOLVED",
    }

    face_literal_pairs = {}
    for name, site in FACE_LITERAL_SITES.items():
        base = adrp_target(binary, site["adrp_pc"], expected_reg=8)
        load_word = u32(binary, file_offset_for_va(segments, site["load_pc"], 4))
        if load_word & 0xFFC00000 != 0xFD400000 or load_word & 31 != 0 or (load_word >> 5) & 31 != 8:
            raise ValueError(f"Face override load changed at {site['load_pc']:#x}: {load_word:#010x}")
        load_offset = ((load_word >> 10) & 0xFFF) * 8
        if load_offset != site["load_offset"]:
            raise ValueError(f"Face override load offset changed at {site['load_pc']:#x}: {load_offset:#x}")
        literal_va = base + load_offset
        literal_offset = file_offset_for_va(segments, literal_va, 8)
        values = list(struct.unpack_from("<ii", binary, literal_offset))
        if values != site["values"]:
            raise ValueError(f"Face override pair changed at {literal_va:#x}: {values}")
        face_literal_pairs[name] = {
            "adrp_pc": hex(site["adrp_pc"]),
            "adrp_page_from_raw_binary": hex(base),
            "load_pc": hex(site["load_pc"]),
            "load_offset": hex(load_offset),
            "effective_literal_va": hex(literal_va),
            "destination_slots": site["slots"],
            "int32_values": values,
        }

    for pc, expected in BL_TARGETS.items():
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"BL target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        call_targets[hex(pc)] = hex(actual)

    for pc, expected in CONDITIONAL_BRANCHES.items():
        word = u32(binary, file_offset_for_va(segments, pc, 4))
        actual = conditional_target(pc, word)
        if actual != expected:
            raise ValueError(f"conditional target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        branch_targets[hex(pc)] = hex(actual)
    for pc, expected in TEST_BRANCHES.items():
        word = u32(binary, file_offset_for_va(segments, pc, 4))
        actual = test_branch_target(pc, word)
        if actual != expected:
            raise ValueError(f"test-bit target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        branch_targets[hex(pc)] = hex(actual)
    for pc, expected in NO_PARTNER_GATE_CONDITIONAL_TARGETS.items():
        word = u32(binary, file_offset_for_va(segments, pc, 4))
        actual = conditional_target(pc, word)
        if actual != expected:
            raise ValueError(f"no-partner conditional target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        branch_targets[hex(pc)] = hex(actual)
    for pc, expected in NO_PARTNER_GATE_TEST_TARGETS.items():
        word = u32(binary, file_offset_for_va(segments, pc, 4))
        actual = test_branch_target(pc, word)
        if actual != expected:
            raise ValueError(f"no-partner test-bit target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        branch_targets[hex(pc)] = hex(actual)
    event121_call_targets = {}
    for pc, expected in NO_PARTNER_EVENT121_CALL_TARGETS.items():
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"no-partner event-121 call target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        event121_call_targets[hex(pc)] = hex(actual)
        call_targets[hex(pc)] = hex(actual)
    family_seven_call_targets = {}
    for pc, expected in NO_PARTNER_FAMILY_SEVEN_CALL_TARGETS.items():
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"no-partner family-7 call target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        family_seven_call_targets[hex(pc)] = hex(actual)
        call_targets[hex(pc)] = hex(actual)
    apprentice_count_call_target = branch_target(binary, segments, 0x00B18D7C)
    if apprentice_count_call_target != 0x00B409B0:
        raise ValueError(f"apprenticescount call target changed: {apprentice_count_call_target:#x}")
    call_targets[hex(0x00B18D7C)] = hex(apprentice_count_call_target)
    for pc, expected in UNCONDITIONAL_BRANCHES.items():
        word = u32(binary, file_offset_for_va(segments, pc, 4))
        actual = unconditional_branch_target(pc, word)
        if actual != expected:
            raise ValueError(f"unconditional target changed at {pc:#x}: expected {expected:#x}, got {actual:#x}")
        branch_targets[hex(pc)] = hex(actual)

    face_report = json.loads(FACE_REPORT.read_text(encoding="utf-8"))
    face_report_digest = sha256(FACE_REPORT.read_bytes())
    if face_report.get("target", {}).get("unityframework_sha256") != source_hashes["UnityFramework"]:
        raise ValueError("Face-generation evidence belongs to a different UnityFramework")
    face_analysis = face_report.get("analysis", {})
    table_draws = face_analysis.get("ordered_table_draws", [])
    fixed_draws = face_analysis.get("ordered_fixed_draws", [])
    expected_table_draws = [
        {"table": "c_bodyn", "call_va": "0xb2bbf4", "range_by_type": [[0, 10], [0, 4]], "output_index": 2},
        {"table": "c_bhairn", "call_va": "0xb2bc38", "range_by_type": [[0, 21], [0, 19]], "output_index": 7},
        {"table": "c_fhairn", "call_va": "0xb2bc7c", "range_by_type": [[0, 22], [0, 25]], "output_index": 8},
        {"table": "c_clothn", "call_va": "0xb2bcc4", "range_by_type": [[0, 4], [0, 10]], "output_index": 9},
        {"table": "c_brown", "call_va": "0xb2bd08", "range_by_type": [[0, 10], [0, 8]], "output_index": 4},
        {"table": "c_eyen", "call_va": "0xb2bd4c", "range_by_type": [[0, 21], [0, 13]], "output_index": 5},
        {"table": "c_moun", "call_va": "0xb2bd90", "range_by_type": [[0, 21], [0, 15]], "output_index": 6},
    ]
    expected_fixed_draws = [
        {"call_va": "0xb2bdb0", "range": [63, 110], "output_index": 12},
        {"call_va": "0xb2bdd0", "range": [34, 130], "output_index": 11, "also_writes_zero_index": 10},
        {"call_va": "0xb2bdf0", "range": [20, 160], "output_index": 18},
        {"call_va": "0xb2be10", "range": [20, 120], "output_index": 17},
        {"call_va": "0xb2be30", "range": [0, 360], "output_index": 16},
        {"call_va": "0xb2be50", "range": [20, 160], "output_index": 21},
        {"call_va": "0xb2be70", "range": [20, 120], "output_index": 20},
        {"call_va": "0xb2be90", "range": [0, 360], "output_index": 19},
        {"call_va": "0xb2beb0", "range": [20, 160], "output_index": 15},
        {"call_va": "0xb2bed0", "range": [20, 120], "output_index": 14},
        {"call_va": "0xb2bef0", "range": [0, 360], "output_index": 13},
    ]
    if (face_analysis.get("ordered_table_draws") != expected_table_draws
        or face_analysis.get("ordered_fixed_draws") != expected_fixed_draws
        or face_analysis.get("successful_path_random_range_call_count") != 18
        or face_analysis.get("random_range_semantics") != "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)"
        or face_analysis.get("result_vector", {}).get("output_count") != 22):
        raise ValueError("Hash-pinned face-generation draw sequence or output shape changed")
    source_hashes["native-person-face-generation-analysis.json"] = face_report_digest

    prior_route_data = PRIOR_ROUTE_REPORT.read_bytes()
    prior_route_digest = sha256(prior_route_data)
    prior_route = json.loads(prior_route_data)
    if prior_route.get("source_hashes", {}).get("unityframework") != source_hashes["UnityFramework"]:
        raise ValueError("The aggregate pet probe belongs to a different UnityFramework")
    pet_probe = find_pet_probe(prior_route)
    if not pet_probe:
        raise ValueError("The aggregate event81 report no longer contains its pet-generation probe")
    pet_gates = pet_probe.get("gates", [])
    expected_gate_selections = [
        ("1/36000", "1/360000"),
        ("1/3600", "1/36000"),
    ]
    actual_gate_selections = [
        (
            gate.get("threshold_selection", {}).get("when_tag_4_present"),
            gate.get("threshold_selection", {}).get("otherwise"),
        )
        for gate in pet_gates
    ]
    if actual_gate_selections != expected_gate_selections:
        raise ValueError("The pinned pet gate threshold selections changed")
    expected_predecessors = [
        "0x00B1BD1C",
        "0x00B1BD28",
        "0x00B1BD78",
        "0x00B1BDA8",
        "0x00B1BDC8",
        "0x00B1BDD4",
        "0x00B1BE20",
    ]
    if pet_probe.get("direct_predecessors") != expected_predecessors:
        raise ValueError("The direct predecessors into the pet gate changed")
    decoded_thresholds = {
        entry.get("name"): entry.get("value")
        for entry in pet_probe.get("decoded_threshold_literals", [])
    }
    expected_thresholds = {
        "D9": 1 / 36000,
        "D10": 1 / 3600,
        "D12": 1 / 360000,
    }
    for name, expected in expected_thresholds.items():
        actual = decoded_thresholds.get(name)
        if not isinstance(actual, (int, float)) or not math.isclose(actual, expected, rel_tol=1e-12):
            raise ValueError(f"Pinned pet threshold {name} changed: expected {expected}, got {actual}")
    source_hashes["native-event81-113-prompt-analysis.json"] = prior_route_digest

    threshold_1_36000 = struct.unpack("<f", struct.pack("<I", 0x37E90453))[0]
    threshold_1_3600 = struct.unpack("<f", struct.pack("<I", 0x3991A2B4))[0]
    threshold_0_8 = struct.unpack("<f", struct.pack("<I", 0x3F4CCCCD))[0]
    threshold_0_1 = struct.unpack("<f", struct.pack("<I", 0x3DCCCCCD))[0]
    threshold_0_3 = struct.unpack("<d", struct.pack("<Q", 0x3FD3333333333333))[0]
    if not math.isclose(threshold_1_36000, 1 / 36000, rel_tol=1e-7):
        raise ValueError("0x37E90453 no longer encodes float32(1/36000)")
    if not math.isclose(threshold_1_3600, 1 / 3600, rel_tol=1e-7):
        raise ValueError("0x3991A2B4 no longer encodes float32(1/3600)")
    if not math.isclose(threshold_0_8, 0.8, rel_tol=1e-7):
        raise ValueError("0x3F4CCCCD no longer encodes float32(0.8)")
    if not math.isclose(threshold_0_1, 0.1, rel_tol=1e-7):
        raise ValueError("0x3DCCCCCD no longer encodes float32(0.1)")
    if not math.isclose(threshold_0_3, 0.3, rel_tol=1e-15):
        raise ValueError("0x3FD3333333333333 no longer encodes Float64(0.3)")

    report = {
        "schema_version": 1,
        "target": {
            "application": "/Applications/建立门派.app",
            "unityframework_sha256": source_hashes["UnityFramework"],
            "architecture": "arm64",
            "cpp2il_method": "System.Void addday()",
            "person_adday_callsite_range": ["0x00B1BC84", "0x00B1D3CC"],
        },
        "source_hashes": source_hashes,
        "source_hash_scope": {
            "included_exact_files": sorted(source_hashes),
            "excluded": [
                "pinned-source __pycache__ generated at 2026-10-30 11:29; this generated directory was not read or included in any digest."
            ],
        },
        "analysis": {
            "no_partner_upstream_schedule": {
                "status": "HASH_PINNED_SELECTED_BRANCHES_AND_EVENT121_122_123_EFFECTS; D10_THRESHOLD_SOURCE_VERIFIED; D9_REACHING_DEFINITION_UNRESOLVED; PROTOTYPE_SCHEDULED_PARTIAL_NO_PARTNER_GATES; OTHER_ALTERNATE_ROUTES_UNRESOLVED",
                "d10_threshold": d10_threshold_evidence,
                "d9_register_evidence": d9_register_evidence,
                "entry": {
                    "partner_field_offset": "0xA4",
                    "minus_one_branch": "0x00B1840C -> 0x00B18D74",
                    "source_apprentice_count_call": "0x00B18D7C -> person.apprenticescount() at 0x00B409B0",
                    "zero_count": "count < 1 falls through to 0x00B18410",
                },
                "apprentice_friend_intersection": {
                    "source_friends_field_offset": "0x140",
                    "source_apprentices_field_offset": "0xB0",
                    "count_semantics": "apprenticescount iterates apprentices and sums root.checklive results; it is not the raw List.Count",
                    "scan": "When the live apprentice count is nonzero, adday scans source.friends and checks whether each friend ID is in source.apprentices. A match diverts to 0x00B19924; exhausting the scan reaches 0x00B18410.",
                },
                "friend_apprentice_event_121": {
                    "status": "HASH_PINNED_EFFECTS_RETURN_AND_PERSONAL_FORMATTER_DISPATCH",
                    "trigger": "The first source.friends ID also present in source.apprentices, after person.apprenticescount() reports at least one live apprentice.",
                    "feel_effect": "Reads person._feel at +0x138, subtracts 10, and calls person.set_feel at 0x00B40294; the setter stores the value and marks onchange.",
                    "personal_history": {
                        "callsite": "0x00B199B0 -> person.addhistory(System.Int32[]) at 0x00B452A4",
                        "payload_without_year": [121, "sourcePersonId", "firstMatchingFriendId"],
                        "year_behavior": "person.addhistory overwrites input slot 0 from root.ints['year']; independently pinned by native-event21-history-schema-analysis.json",
                        "prototype_archive_projection": {
                            "source_file": "src/native-archive-view.mjs",
                            "persons_log_row": ["sourcePersonId", "nativeYear", 121, "sourcePersonId", "firstMatchingFriendId"],
                            "ordering": "nextNativeHistorySequence shared with projected personal-history writers",
                            "round_trip": "native-save encode/decode regression verifies the event-121 row survives serialization",
                        },
                    },
                    "sect_history": {
                        "callsite": "0x00B19A40 -> root.addhistorya(System.Int32[]) at 0x00B72B70",
                        "payload": [121, "sourcePersonId", "firstMatchingFriendId"],
                        "writer_behavior_evidence": "native-event53-sect-history-analysis.json",
                    },
                    "return": "0x00B19A44 -> 0x00B0D37C exits this adday route before the shared pet gate and later guest creator.",
                    "unity_random_value_calls_in_block": event121_random_calls,
                    "verified_call_targets": event121_call_targets,
                    "personal_formatter_dispatch": {
                        "table_entry_va": hex(event121_table_entry_va),
                        "halfword": hex(event121_table_halfword),
                        "table_va": hex(event121_second_table_va),
                        "dispatch_table": "infohistory second formatter table; event ID 121 uses index 121 - 78",
                        "branch_base_va": "0x00AF89E4",
                        "branch_target_va": hex(event121_formatter_branch),
                        "method": "infohistory.re(System.Int32[] list)",
                        "output_array_length": 5,
                        "branch_target_present_in_hash_pinned_isil": True,
                        "resources": event121_formatter_resources,
                        "output_order": [
                            "event0 + native year + event1",
                            "name{list[2]} (source person)",
                            "eventt1210",
                            "name{list[3]} (matching apprentice friend)",
                            "eventt1201",
                        ],
                        "resource_source": "hash-pinned IL2CPP StringLiteral handles and research/private/samples/resources.assets-40-af.json",
                    },
                    "prototype_integration": {
                        "status": "WIRED_EVENT121_AND_PARTIAL_NO_PARTNER_GATES",
                        "file": "src/game.mjs",
                        "helper": "resolveNativeAddayNoPartnerEvent121",
                        "effects": "feel -10, personal event 121, sect event 121, personal persons_log projection, and return before pet gates/adday guest creator; on a miss, selected D10/tag10/shared gates may continue through pet creation",
                        "unknown_inputs": "When native apprentice/friend lists or source feel are not authoritative, the caller records an unknown and stops later adday effects.",
                        "remaining_no_partner_scope": "When events 121/122/123 do not trigger, the prototype runs the selected D10/D9 entry, tag-10 divisor and shared gates where the D9 reaching definition is not selected. It records an unknown and stops before guest creation at the unresolved D9 comparison, rare side routes, or unknown pet inputs.",
                    },
                },
                "family_seven_friend_events_122_123": {
                    "status": "HASH_PINNED_EFFECTS_RETURN_HISTORY_RESOURCES_AND_PERSONAL_FORMATTER_DISPATCH",
                    "trigger": "The no-partner route enters the ordered family-7 scan when its 1/3600 gate is low and source.enemy0 != -1. A second entry comes from the event-78 neighboring gate: when Random.value < 1/3600, source.friends is nonempty, and source.enemy0 == -1, 0x00B18440 branches to the same scan at 0x00B18A30. In either entry, the first friend whose _fami equals 7 reaches the shared effects at 0x00B18C34; the event-78 no-match path resumes at 0x00B18444 without the second Random.value draw.",
                    "event78_neighbor_entry": {
                        "first_gate_call_va": "0x00B18414",
                        "first_gate_threshold": "double(1/3600)",
                        "friends_count_gate_va": "0x00B18430",
                        "enemy0_equal_minus_one_branch_va": "0x00B18440",
                        "family_scan_entry_va": "0x00B18A30",
                        "family_load_va": "0x00B18AB0",
                        "family_value": 7,
                        "family_match_branch_va": "0x00B18AB8",
                        "shared_event122_123_effect_entry_va": "0x00B18C34",
                        "no_match_resume_va": "0x00B18444",
                        "authority": "UnityFramework ARM64; matching person.adday ISIL and raw instruction words are hash-pinned in native-partner-history-analysis.json",
                    },
                    "random_gate": {
                        "callsite": "0x00B18C38 -> UnityEngine.Random.value",
                        "threshold": "float32(0.9), loaded from 0x3F666666 words",
                        "branch": "B.PL at 0x00B18C50 routes values >= 0.9 to event 123; values < 0.9 reach event 122",
                    },
                    "event_122": {
                        "feel_effect": "Reads source._feel at +0x138, subtracts 5, and calls person.set_feel at 0x00B40294; the setter marks onchange.",
                        "personal_history": {
                            "callsite": "0x00B18CDC -> person.addhistory(System.Int32[]) at 0x00B452A4",
                            "payload_without_year": [122, "sourcePersonId", "firstFamilySevenFriendId"],
                            "year_behavior": "person.addhistory fills slot 0 from root.ints['year']; pinned by native-event21-history-schema-analysis.json",
                        },
                        "sect_history": {
                            "callsite": "0x00B18D6C -> root.addhistorya(System.Int32[]) at 0x00B72B70",
                            "payload": [122, "sourcePersonId", "firstFamilySevenFriendId"],
                        },
                        "return": "0x00B18D70 -> 0x00B0D37C exits adday before shared pet gates and later guest creation.",
                    },
                    "event_123": {
                        "feel_effect": "Reads source._feel at +0x138, adds 30, and calls person.set_feel at 0x00B40294; the setter marks onchange.",
                        "personal_history": {
                            "callsite": "0x00B18E78 -> person.addhistory(System.Int32[]) at 0x00B452A4",
                            "payload_without_year": [123, "sourcePersonId", "firstFamilySevenFriendId"],
                            "year_behavior": "person.addhistory fills slot 0 from root.ints['year']; pinned by native-event21-history-schema-analysis.json",
                        },
                        "sect_history": {
                            "callsite": "0x00B18F08 -> root.addhistorya(System.Int32[]) at 0x00B72B70",
                            "payload": [123, "sourcePersonId", "firstFamilySevenFriendId"],
                        },
                        "relationship_effect": "Calls person.defriends(firstFamilySevenFriendId) at 0x00B18F30 -> 0x00B4056C, then returns to 0x00B0D37C. The reciprocal refriends removal is applied only when that target relationship list is known.",
                    },
                    "verified_call_targets": family_seven_call_targets,
                    "personal_formatter_dispatch": family_seven_formatter_dispatch,
                    "formatter_resources": family_seven_formatter_resources,
                    "output_order": {
                        "122": ["event0 + native year + event1", "name{list[2]} (source person)", "eventt1220", "info{list[3]} (family-7 friend)", "eventt1221"],
                        "123": ["event0 + native year + event1", "name{list[2]} (source person)", "eventt1230", "info{list[3]} (family-7 friend)", "eventt1231", "name{list[2]} (source person)", "eventt1232"],
                    },
                    "prototype_integration": {
                        "status": "WIRED_EVENT122_AND_EVENT123_WITH_KNOWN_RELATIONSHIP_BOUNDARY",
                        "file": "src/game.mjs",
                        "helper": "applyNativeAddayFamilySevenFriendEvent",
                        "effects": "Applies feel delta, personal and sect history with native year, event formatter payload, early return, and the event-123 friend removal; marks reciprocal state only when that saved relationship list is authoritative.",
                        "unknown_effect": "Event 123 records a partial unresolved effect when the target refriends list is not authoritative.",
                    },
                },
                "selected_gate_chain": [
                    {
                        "entry": "0x00B18410",
                        "draw": "UnityEngine.Random.value at 0x00B18414",
                        "comparison": "D0 against D10 at 0x00B1841C; B.PL continues to 0x00B18444",
                        "miss_side_routes": ["0x00B18A30", "0x00B18444"],
                        "low_roll_side_route": "source.friends.Count >= 1 and source.enemy0 == -1 divert to 0x00B18A30 and scan friend IDs in order for person._fami == 7. If none match, control returns to 0x00B18444 without another Random.value draw. The first family-7 match consumes Random.value at 0x00B18C38 against float32(0.9): values below 0.9 apply event 122 (feel -5, personal and sect history, early return); values at least 0.9 apply event 123 (feel +30, histories, defriends, early return).",
                        "threshold_status": "D10 is Float64 1/3600 loaded at 0x00B0DDE0 from 0x001A9A520; raw-page decoding and no intervening D10 definition through this comparison are verified",
                    },
                    {
                        "entry": "0x00B18444",
                        "predicate": "source.tags.Contains(13) selects D9 or D10; a Random.value comparison branches to 0x00B184CC on B.LE",
                        "lower_roll_checks": "partner == -1, tag 14, friends count and native level can divert to 0x00B19110",
                        "threshold_register_values": "Tag 13 selects D9, but its effective value at 0x00B18474 is unresolved: D9=1/36000 at 0x00B0DEC4 and METHOD_ENTRY both reach the selector, while D9=0.1 at 0x00B138C8 is non-reaching. Without tag 13, D10=1/3600 is selected.",
                        "low_roll_side_route": "when tag 13 is absent, D10=1/3600 is selected; a hit reaches 0x00B19110 only when tag 14 is absent, friend count >= 1 and native level >= 2. With tag 13, D9 is selected but its reaching value is unresolved; a low roll can reach 0x00B19110 under the same tag-14/friends/native-level predicates.",
                    },
                    {
                        "entry": "0x00B184CC",
                        "predicate": "tag 10 selects a divisor built from Float64 bit patterns 0x4101000000009400 or 0x40BC000000002000; tag 13 multiplies that divisor by approximately 8",
                        "random_call": "0x00B1852C",
                        "pet_gate_branch": "B.LE at 0x00B18550 reaches shared pet gate 0x00B1BC30 when the random value is at least the computed reciprocal threshold",
                        "divisor": "tag 10 selects Float64 139264.0000011027 or 7168.000000007451; tag 13 multiplies by 8.000000000465661",
                        "lower_roll_side_route": "on a low roll, partner -1, tag 14 absent, native level >= 2, friends count == 0 and age >= 15 reach another 0.7 draw; >=0.7 diverts to 0x00B188E4, otherwise the side route continues from 0x00B185D0",
                    },
                    {
                        "entry": "0x00B1BC30",
                        "draws": [
                            {"callsite": "0x00B1BC34", "threshold": "float32(1/3600)", "no_partner_low_roll_route": "job != 1 and tag 13 absent reach 0x00B1DE94"},
                            {"callsite": "0x00B1BC88", "threshold": "float32(1/36000)", "no_partner_low_roll_route": "tags 4/13 absent, job != 1 and enemy0 == -1 reach 0x00B1E838"},
                            {"callsite": "0x00B1BD08", "threshold": "float32(1/3600)", "partner_minus_one": "both hit and miss converge to pet gate 0x00B1BFD4"},
                        ],
                        "prototype": "All three draws are scheduled for the no-partner route; the first two side-route effects remain explicit stop points.",
                    },
                ],
                "prototype_boundary": "Event-121 friend/apprentice and family-7 events 122/123 are modeled as early-return effects before the mapped no-partner entry and shared gates. The tag-13 D9 comparison and other alternate no-partner side effects remain explicit stop points; known no-partner paths can now create pets or continue to the guest route.",
                "remaining": [
                    "the effective tag-13 D9 reaching definition at 0x00B18474 and alternate no-partner side-route outputs",
                    "lower-roll side-route outputs and early returns other than the mapped events 121/122/123",
                    "whole-xun RNG and live dictionary order",
                    "controlled original-app comparison",
                ],
            },
            "pre_pet_ingress": {
                "candidate_enumeration": {
                    "collection_access": {
                        "native_type_info_slot": hex(type_info_slot),
                        "raw_type_info_usage": type_info_slot_evidence,
                        "static_fields_pointer_offset": "0xB8",
                        "collection_field_offset": "0x38",
                        "collection_name": "dns.persons0",
                        "collection_type": "Dictionary<Int32, person>",
                        "identity_status": "RAW_TYPEINFO_SLOT_AND_METADATA_USAGE_VERIFIED; DNS_STATIC_FIELD_OWNER_INFERRED_FROM_MATCHING_LAYOUT; TYPEINFO_INDEX_TO_MANAGED_NAME_UNRESOLVED",
                        "corroborating_sibling_field": {
                            "native_instruction": "0x00B1AF5C",
                            "offset": "0x30",
                            "source_field": "dns.persons",
                        },
                    },
                    "enumerator": {
                        "get_enumerator_callsite": "0x00B1AEBC",
                        "get_enumerator_target": "0x00CC1724",
                        "target_signature": "System.Collections.Generic.Dictionary`2+Enumerator<TKey, TValue> GetEnumerator()",
                        "move_next_callsite": "0x00B1AF08",
                        "move_next_target": "0x00CD65B0",
                        "move_next_signature": "System.Boolean MoveNext()",
                        "false_exit": "0x00B1AF0C -> 0x00B1B140",
                        "loop_back": "0x00B1AFB8 -> 0x00B1AF00",
                        "candidate_job_read": {
                            "instruction": "0x00B1AF30",
                            "person_field_offset": "0x90",
                        },
                        "candidate_job_normalizer": {
                            "callsite": "0x00B1AF4C",
                            "target": "0x00B2C9C8",
                            "signature": "dns.rejobt(System.Int32)",
                        },
                        "candidate_record_lookup": {
                            "callsite": "0x00B1AF84",
                            "target": "0x00CC027C",
                            "signature": "System.Collections.Generic.Dictionary`2.get_Item(TKey)",
                            "dictionary_field_offset": "0x30",
                            "dictionary_name": "dns.persons (inferred from matching dns static-field layout)",
                        },
                    "no_accepted_candidate_default": {
                        "instructions": ["0x00B1AE84", "0x00B1AE88"],
                        "value": -1,
                        "meaning": "If the enumerator exhausts without an accepted entry, the method retains the no-candidate sentinel.",
                    },
                        "ordered_candidate_filters": [
                            {
                                "site": "0x00B1AFB4",
                                "predicate": "root.checklive(candidateKey) == true",
                                "target": "0x00B727B0",
                            },
                            {
                                "sites": ["0x00B1AFCC", "0x00B1AFD0", "0x00B1AFD8"],
                                "predicate": "candidate._level_l <= source._level_l",
                            },
                            {
                                "sites": ["0x00B1AFE8", "0x00B1B008", "0x00B1B00C"],
                                "predicate": "source.enemy does not contain candidateKey",
                                "contains_target": "0x00D028EC",
                            },
                            {
                                "sites": ["0x00B1B010", "0x00B1B014", "0x00B1B018", "0x00B1B01C", "0x00B1B020"],
                                "predicate": "unsigned(dns.rejobt(candidate._job) + 1) <= 3 and != 2",
                            },
                            {
                                "sites": ["0x00B1B034", "0x00B1B038", "0x00B1B03C"],
                                "predicate": "candidate.partner == -1",
                            },
                            {
                                "sites": ["0x00B1B050", "0x00B1B058", "0x00B1B05C"],
                                "predicate": "candidate.friends.Count == 0",
                                "person_field_offset": "0x140",
                                "list_count_offset": "0x18",
                            },
                            {
                                "sites": ["0x00B1B06C", "0x00B1B07C", "0x00B1B080", "0x00B1B084"],
                                "predicate": "candidate.get_sex() != source.get_sex()",
                                "method_target": "0x00B3EF28",
                            },
                            {
                                "sites": ["0x00B1B098", "0x00B1B09C", "0x00B1B0A0"],
                                "predicate": "candidate.age >= 15",
                                "person_field_offset": "0x6C",
                            },
                            {
                                "sites": ["0x00B1B0B4", "0x00B1B0D4", "0x00B1B0D8"],
                                "predicate": "candidate.tags does not contain 14",
                                "person_field_offset": "0xC0",
                                "contains_target": "0x00D028EC",
                            },
                            {
                                "sites": ["0x00B1B0EC", "0x00B1B10C", "0x00B1B110"],
                                "predicate": "candidate.tags does not contain 9",
                                "person_field_offset": "0xC0",
                                "contains_target": "0x00D028EC",
                            },
                            {
                                "sites": ["0x00B1B118", "0x00B1B11C", "0x00B1B120", "0x00B1B124", "0x00B1B128", "0x00B1B12C"],
                                "predicate": "UnityEngine.Random.value < float32(0.1)",
                                "otherwise": "branch back to the next dictionary entry at 0x00B1AF00",
                            },
                        ],
                        "first_accepted_candidate_key": {
                            "read_callsite": "0x00B1B138",
                            "store": "0x00B1B13C -> [X29 - 0xDC]",
                            "selection_rule": "The first enumerated entry that passes every preceding filter and the conditional 0.1 roll is selected; a roll >= 0.1 continues to the next entry.",
                        },
                        "coverage_limit": "The predicate sequence is now pinned. The exact owner of type-info slot 0x0132ECB0 remains inferred from the matching dns field layout, and the live persons0 dictionary contents/order are not captured.",
                    },
                },
                "candidate_relationship_context": {
                    "candidate_id": {"field_offset": "0x28", "read_at": "0x00B1BA68"},
                    "same_father_route": {
                        "source_father_field": "0x9C",
                        "candidate_father_field": "0x9C",
                        "candidate_source_match_compare": "0x00B1BB04",
                        "mismatch_branch": "0x00B1BB08 -> 0x00B1BB28",
                        "random_callsite": "0x00B1BB10",
                        "threshold_float32": threshold_0_8,
                        "below_threshold_branch": "0x00B1BB24 -> 0x00B1BC28",
                    },
                    "same_mother_route": {
                        "source_mother_field": "0xA0",
                        "candidate_mother_field": "0xA0",
                        "candidate_source_match_compare": "0x00B1BB90",
                        "mismatch_branch": "0x00B1BB94 -> 0x00B1BBB4",
                        "random_callsite": "0x00B1BB9C",
                        "threshold_float32": threshold_0_8,
                        "below_threshold_branch": "0x00B1BBB0 -> 0x00B1BC28",
                    },
                    "candidate_sex_check": {
                        "candidate_get_sex_callsite": "0x00B1BC0C",
                        "source_get_sex_callsite": "0x00B1BC1C",
                        "comparison": "candidate.get_sex() == source.get_sex()",
                        "mismatch_branch": "0x00B1BC24 -> 0x00B20E68",
                    },
                    "scope_limit": "The candidate collection, ordered eligibility predicates and conditional 0.1 retry roll are pinned before the parent-match and sex checks. The static type-info slot owner and live dictionary contents/order remain inferred or unobserved; complete addday RNG order remains unresolved.",
                },
                "candidate_sex_check": {
                    "comparison": "candidate.get_sex() == source.get_sex()",
                    "branch_site": "0x00B1BC24",
                    "mismatch_target": "0x00B20E68",
                },
                "preliminary_random_route": {
                    "random_callsite": "0x00B1BC34",
                    "threshold": "1/3600",
                    "branch_site": "0x00B1BC48",
                    "random_at_or_above_threshold_target": "0x00B1BC84",
                    "below_threshold_checks": [
                        "source._job == 1 branches to 0x00B1BC84",
                        "source.tags.Contains(13) branches to 0x00B1BC84",
                        "otherwise source.partner == -1 branches to 0x00B1DE94; other values fall through to 0x00B1BC84",
                    ],
                },
                "conditional_1_in_36000_side_route": {
                    "random_callsite": "0x00B1BC88",
                    "branch_site": "0x00B1BC9C",
                    "random_at_or_above_threshold_target": "0x00B1BD04",
                    "below_threshold_checks": [
                        "source.tags.Contains(4) branches to 0x00B1BD04",
                        "source.tags.Contains(13) branches to 0x00B1BD04",
                        "source._job == 1 branches to 0x00B1BD04",
                        "source.enemy0 != -1 branches to 0x00B1BD04",
                        "if all prior checks pass and source.partner == -1, branch to 0x00B1E838",
                        "all remaining paths reach 0x00B1BD04 and its 1/3600 gate",
                    ],
                },
                "partner_master_ingress": {
                    "shared_pet_gate": "0x00B1BFD4",
                    "direct_conditions": [
                        "source.partner == -1",
                        "partner.ispet == true",
                        "root.checklive0(source.partner) == false",
                        "source.friends.Contains(source.partner) == true",
                        "source.master == -1",
                        "partner.master == -1",
                    ],
                    "when_all_direct_conditions_fail": {
                        "random_callsite": "0x00B1BE84",
                        "threshold_float64": threshold_0_3,
                        "threshold_bits": "0x3FD3333333333333",
                        "branch_site": "0x00B1BE9C",
                        "random_at_or_above_target": "0x00B1EAB0",
                        "random_below_threshold_effect": "writes relation-history entries tagged 0x68 and returns at 0x00B1BFD0 -> 0x00B0D37C",
                        "random_at_or_above_effect": "writes relation-history entries tagged 0x67 and returns at 0x00B1EBD0 -> 0x00B0D37C",
                        "either_outcome_reaches_pet_gate": False,
                    },
                },
                "scope_limit": "The candidate dictionary/enumerator, ordered candidate filters, conditional 0.1 retry roll and immediate parent-match/sex-check context are pinned. The collection owner is an explicit inference and live dictionary contents/order are unobserved. The report also pins conditional ingress from 0x00B1BC20 through 0x00B1BE9C and both direct side-route return tails; whole-xun RNG ordering remains outside this slice.",
            },
            "root_ctoday_call_sites": {
                "method": "root.ctoday()",
                "source": "root.txt (Cpp2IL arm64 disassembly and ISIL)",
                "pet_route": {
                    "predicate": "person.ispet (+0x78) == true",
                    "branch": "0x00BCEBA4 -> 0x00BCEA74 (enumerator advance)",
                    "effect": "Runs person.addage; bypasses both person.addday sites.",
                },
                "guest_route": {
                    "predicate": "non-pet, _guest (+0x158) == true, _live (+0x60) == true",
                    "calls": [
                        {"method": "person.cday", "isil_index": 1038, "native_callsite": "0x00BCEBC4"},
                        {"method": "person.addday", "isil_index": 1041, "native_callsite": "0x00BCEBD0"},
                    ],
                    "other_paths": "Dead guests branch to enumerator advance; after the guest addday call, an unconditional branch advances the enumerator.",
                },
                "non_guest_route": {
                    "predicate": "non-pet, _guest == false, _fly (+0x68) == false, _live (+0x60) == true, _leave (+0x136) == false",
                    "calls": [
                        {"method": "person.cday", "isil_index": 1187, "native_callsite": "0x00BCEDE4"},
                        {"method": "person.addday", "isil_index": 1201, "native_callsite": "0x00BCEE24"},
                    ],
                    "other_paths": "Flying people, dead non-leavers, and leavers run no second addday; leavers call leaveevent then advance the enumerator.",
                },
                "site_selection": "The guest route advances the enumerator after its call, so one person does not execute both addday sites in this method.",
                "prototype_gate_parity": "The prototype's pet early-continue and cdayEligible predicate match these high-level callsite gates.",
                "limit": "Static control flow only; dns.persons0 live contents/order and whole-xun RNG parity remain unresolved.",
            },
            "entry_gates": [
                {
                    "callsite": "0x00B1BC88",
                    "threshold_bits": "0x37E90453",
                    "threshold_float32": threshold_1_36000,
                    "threshold_fraction": "1/36000",
                    "branch_site": "0x00B1BC9C",
                    "branch_target": "0x00B1BD04",
                    "interpretation": "This is one conditional predecessor route; other direct predecessors also enter 0x00B1BD04.",
                },
                {
                    "callsite": "0x00B1BD08",
                    "threshold_bits": "0x3991A2B4",
                    "threshold_float32": threshold_1_3600,
                    "threshold_fraction": "1/3600",
                    "branch_site": "0x00B1BD1C",
                    "branch_target": "0x00B1BFD4",
                    "interpretation": "A miss branches directly to the tag-4 pet gate; a hit continues through partner/master checks.",
                },
            ],
            "pet_gates": [
                {
                    "entry": "0x00B1BFD4",
                    "tag4_test": "source.tags.Contains(4)",
                    "random_call": "0x00B1BFF8",
                    "threshold_registers": {"tag4": "D9", "otherwise": "D12"},
                    "threshold_values": {
                        "tag4": "1/36000",
                        "otherwise": "1/360000",
                    },
                    "additional_conditions": [
                        "source.tags.Contains(20) or source.tags.Contains(21) diverts to 0x00B1C074",
                        "nativeFlags.Contains(0) controls fallthrough versus the alternate path",
                    ],
                },
                {
                    "entry": "0x00B1C074",
                    "tag4_test": "source.tags.Contains(4)",
                    "random_call": "0x00B1C098",
                    "threshold_registers": {"tag4": "D10", "otherwise": "D9"},
                    "threshold_values": {
                        "tag4": "1/3600",
                        "otherwise": "1/36000",
                    },
                    "required_flag": "nativeFlags.Contains(0); the route removes flag 0 before person creation",
                    "creator_entry": "0x00B1C0F8",
                },
            ],
            "pet_gate_direct_predecessors": expected_predecessors,
            "created_person": {
                "constructor_callsite": "0x00B1C104",
                "persons_dictionary_add_callsite": "0x00B1C1D8",
                "fields": {
                    "fami": {"callsite": "0x00B1C1E8", "value": -1},
                    "ispet": {"store": "0x00B1C1F0", "value": True},
                    "age": {"callsite": "0x00B1C200", "value": 0},
                    "master": {"store": "0x00B1C208", "source": "source.id"},
                },
                "face": {
                    "type_selection": "source.get_sex() == 3 ? 4 : 3",
                    "randomface_callsite": "0x00B1CF94",
                    "randomface_table_draws": len(table_draws),
                    "randomface_fixed_range_draws": len(fixed_draws),
                    "known_overrides": {
                        "slot_12": 110,
                        "slot_10": 0,
                        "slot_11": 80,
                        "slot_16": 15,
                        "slot_17": 200,
                        "slot_18": 133,
                    },
                    "packed_literal_pairs": face_literal_pairs,
                    "beauty_callsite": "0x00B1D2E0",
                    "saveface_callsite": "0x00B1D2FC",
                },
                "tag_and_history_effects": {
                    "coin_callsite": "0x00B1CFF4",
                    "source_tags": [20, 21],
                    "pet_tags": [22, 23],
                    "post_saveface_random_range_calls": ["0x00B1D37C", "0x00B1D39C"],
                    "shared_return": "0x00B1D3CC -> 0x00B0D37C",
                },
            },
            "verified_raw_instruction_words": raw_words,
            "verified_direct_call_targets": call_targets,
            "verified_direct_branch_targets": branch_targets,
            "threshold_evidence": {
                "report": "research/evidence/native-event81-113-prompt-analysis.json",
                "report_sha256": prior_route_digest,
                "decoded_literals": {
                    name: value for name, value in decoded_thresholds.items()
                    if name in expected_thresholds
                },
                "candidate_retry_float32_0_1": threshold_0_1,
            },
        },
        "coverage": {
            "static_route": "HASH_PINNED_INSTRUCTIONS_AND_SELECTED_RAW_ARM64_WORDS",
            "root_ctoday_callsite_gates": "EXACT_STATIC_ARM64_BRANCH_AND_CALLSITE_MAP",
            "prototype_scheduled": True,
            "prototype_schedule_scope": "PARTIAL: same-sex partner route, rare partner relationship-break branch, no-partner events 121/122/123, D10 entry, tag-10 divisor, and three shared gates are wired through pet creation. The tag-13 D9 reaching definition and other alternate side-route effects remain explicit unknowns; full xun RNG and controlled original-app comparison remain unresolved.",
            "pet_name_generator": "Integrated into the scheduled pet creator; source key values and bounded namef draws remain hash-pinned.",
            "original_app_controlled_pet_creation": False,
        },
        "prototype_model": {
            "status": "PARTIALLY_SCHEDULED_AND_TESTED",
            "file": "src/game.mjs",
            "call_order": [
                "event-81 handling",
                "native pet route and creator",
                "adday guest creator",
            ],
            "success_return": "A created pet is committed to the xun-local roster and skips the later guest creator, matching 0x00B1D3CC -> 0x00B0D37C.",
            "modeled_gates": [
                "same-sex source/partner check",
                "1/3600, 1/36000 and 1/3600 pre-gates",
                "no-partner event-121 precheck, 1/3600 entry gate, tag-13 D9 stop, tag-10 divisor gate, and shared 1/3600, 1/36000 and 1/3600 gates",
                "known no-partner pet-gate miss continues to the guest route; resolved pet-gate success creates a pet and returns before the guest call",
                "rare non-pet partner path: checklive0, source-friend and both-master gates; reciprocal defriends/departner effects; 0.3 event 103/104 split and early return",
                "tag-4-dependent first and second pet gates",
                "nativeFlags flag-0 check and removal",
            ],
            "modeled_creation": [
                "person constructor, first-free ID, fami=-1, ispet=true, age=0 and master=source.id",
                "22-slot face, coin-selected slot 3, source/pet tags, pet13/pet14 and two soulname draws",
                "the rare non-pet partner route's known checklive0/friend/master checks, relationship mutations, event-103/104 split and early return",
                "events 107/108/109 are recorded with related IDs, but native payload/timestamp parity remains unverified",
            ],
            "verification": {
                "latest_no_partner_and_pet_creation_tests": "PASS 23/23; node --test test/native-adday-pet-creation.test.mjs test/native-adday-no-partner-event121.test.mjs",
                "latest_full_suite": "PASS 797/797; npm test",
            },
            "unresolved": [
        "effective tag-13 D9 reaching definition at 0x00B18474 and alternate no-partner side-route outputs",
                "native personal-history timestamp/formatter parity for events 103/104/107/108/109",
                "whole-xun Unity RNG, live dictionary state and controlled original-app output",
            ],
        },
        "supplemental_hash_pinned_findings": prior_supplemental,
        "unresolved": [
            "Exact static type-info owner for the inferred dns.persons0 collection and its live dictionary contents/order; whole-xun Unity RNG ordering across unrelated branches.",
            "No-partner route is partially mapped: the effective D9 reaching definition and alternate side-route effects remain unresolved; other event-history timing/formatters and creator side effects also remain incomplete.",
            "Controlled original-app pet-creation output and visual comparison.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "unityframework_sha256": source_hashes["UnityFramework"],
        "verified_raw_words": len(raw_words),
        "verified_direct_call_targets": len(call_targets),
        "verified_direct_branch_targets": len(branch_targets),
        "entry_thresholds": ["1/36000", "1/3600"],
        "pet_gate_thresholds": ["1/36000 vs 1/360000", "1/3600 vs 1/36000"],
        "pet_creation_scheduled": True,
        "pet_creation_schedule_scope": "partial same-sex partner route plus no-partner events 121/122/123 and mapped D10/tag-10/shared pet gates; the D9 reaching definition and other alternate side routes remain unresolved",
        "output": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
