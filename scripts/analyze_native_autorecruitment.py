#!/usr/bin/env python3
"""Pin the automatic-apprentice creation branch in person.addday()."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    UNITY,
    METADATA,
    adrp_target,
    add_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)
from decode_native_calendar import decode_global_string, metadata_literal  # noqa: E402
from decode_native_checkprot import resolve_type_info  # noqa: E402

PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_DUMP_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
PERSON_FIELDS_SOURCE = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
PERSON_FIELDS_SOURCE_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
ASSEMBLY_ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
ASSEMBLY_ISIL_FILE_COUNT = 161
ASSEMBLY_ISIL_MANIFEST_SHA256 = "b39363e62eb9b7ecbc3cdf43cef313bd1a9f60b5ffb6c86a49799431a6d1c3fe"
ROOT_DAYEVENT_ENTRY = 0x00B93298
ROOT_ADDEVENT_ENTRY = 0x00BD5900
ROOT_GENERIC_LIST_ADD_ENTRY = 0x00B29F14
NATIVE_MASTER_DEATH_REPORT = PROJECT / "research/evidence/native-sect-master-death-analysis.json"
ROOT_ADDEVENT_CALLS = {
    ("person.txt", "System.Void leaveevent()", 0x00B4763C, "BL"),
    ("person.txt", "System.Void addday()", 0x00B1586C, "BL"),
    ("person.txt", "System.Void addday()", 0x00B16B9C, "BL"),
    ("person.txt", "System.Void addday()", 0x00B1B398, "BL"),
    ("person.txt", "System.Void addday()", 0x00B1E1A0, "BL"),
    ("person.txt", "System.Void addday()", 0x00B20FCC, "BL"),
    ("person.txt", "System.Void addday()", 0x00B21698, "BL"),
    ("person.txt", "System.Void addday()", 0x00B21A34, "BL"),
    ("person.txt", "System.Void addday()", 0x00B22528, "BL"),
}
ROOT_ADDEVENT_QUEUE_KEYS = {
    0x00B1586C: ("event51", 9627),
    0x00B16B9C: ("event164", 9625),
    0x00B1B398: ("event34", 9626),
    0x00B1E1A0: ("event113", 9623),
    0x00B20FCC: ("event34", 9626),
    0x00B21698: ("event78", 9629),
    0x00B21A34: ("event81", 9630),
    0x00B22528: ("event145", 9624),
    0x00B4763C: ("event71", 9628),
}
DAYEVENT_QUEUE_KEY_SITES = {
    0x00B9354C: ("job1dead", 0x00B93530, 0x00B93534, 0x01E6D6F0, 10892),
    0x00B935EC: ("gameend", 0x00B935DC, 0x00B935E0, 0x01E6C208, 10223),
    0x00B9363C: ("event34", 0x00B9362C, 0x00B93630, 0x01E6AF60, 9626),
    0x00B93830: ("event51", 0x00B93820, 0x00B93824, 0x01E6AF68, 9627),
    0x00B93B08: ("event71", 0x00B93AF8, 0x00B93AFC, 0x01E6AF70, 9628),
    0x00B93DBC: ("event78", 0x00B93DAC, 0x00B93DB0, 0x01E6AF78, 9629),
    0x00B93FC4: ("event81", 0x00B93FB4, 0x00B93FB8, 0x01E6AF80, 9630),
    0x00B94470: ("event113", 0x00B94460, 0x00B94464, 0x01E6AF48, 9623),
    0x00B948C0: ("event145", 0x00B948B0, 0x00B948B4, 0x01E6AF50, 9624),
    0x00B94BCC: ("event164", 0x00B94BBC, 0x00B94BC0, 0x01E6AF58, 9625),
}
EQUIP_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/equip.txt"
EQUIP_DUMP_SHA256 = "10a36808fc505cfc6f233fd7ad8f7ebb9ee1ceef9c21a2b0bacff30a21c81f75"
EQUIP_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
EQUIP_FIELDS_SHA256 = "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530"
MYOBJ_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/myobj.cs"
MYOBJ_FIELDS_SHA256 = "d1b11d9e19aab7bbf03ba6cafbd7e8f497d34ba99425480ab85aaac02b8a2be7"
EQUIPMENT_NAME_STRING_SITES = {
    "tier_prefix": (0x00B344D0, 0x00B344D4, 21, 0x01E6E2A8, "mlevel"),
    "subtype_prefix": (0x00B34520, 0x00B34524, 25, 0x01E6ACE8, "equip"),
    "suffix_pool_key": (0x00B345B4, 0x00B345B8, 8, 0x01E6FF28, "soulname"),
    "separator": (0x00B34650, 0x00B34654, 24, 0x01E72320, "·"),
    "split_delimiter": (0x00B345C4, 0x00B345C8, 21, 0x01E595F0, ","),
}
INT32_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Int32.txt"
INT32_DUMP_SHA256 = "127b9d75f2ffb3dcfdc59993988e58547866502c77156e652333cafe840c5b4f"
TRANSFORM_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Transform.txt"
TRANSFORM_DUMP_SHA256 = "81d9a4f3374450752309766a17fd60eb0fadffcccda76938afe338ddd9c29d35"
COMPONENT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Component.txt"
COMPONENT_DUMP_SHA256 = "1914b874501c7bb04b2425e4aa9f0bd81065343d07980305b687bc8c6710936c"
RANDOM_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt"
RANDOM_DUMP_SHA256 = "31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b"
STATIC_GAME_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
STATIC_GAME_DATA_SHA256 = "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246"
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"
RESOURCE_EXPORT_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
GENERIC_LIST_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
GENERIC_LIST_DUMP_SHA256 = "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
DNS_FIELDS_SHA256 = "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701"
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
DNS_DUMP_SHA256 = "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28"
LOADOLDSAVE_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadoldsave_d__52.txt"
LOADOLDSAVE_DUMP_SHA256 = "c0d6166bd5f8557cfd421a0f74c0449c64cd275b05a31f42ac567e602afd9e01"
DICTIONARY_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
DICTIONARY_DUMP_SHA256 = "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb"
KEYVALUEPAIR_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/KeyValuePair`2.txt"
KEYVALUEPAIR_DUMP_SHA256 = "a771bfc54d812cfea4ea02b5b0f302183bed13904aedd20dd319d7f525748ff4"
TYPE_INVENTORY = PROJECT / "research/evidence/il2cpp-game-types.json"
TYPE_INVENTORY_SHA256 = "fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb"
EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
OUTPUT = PROJECT / "research/evidence/native-autorecruitment-analysis.json"
TARGET = "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework"

# The event164 consumer, prompt construction, answer callbacks and their
# doevent branches are pinned separately from the person.addday producer.
RECRUITMENT_EVENT_INSTRUCTIONS = {
    0x00B13848: 0xAA0003F4,  # root.creatperson result is retained in X20
    0x00B16ADC: 0x9400A256,  # person.addtag(25) on the new person
    0x00B16AE4: 0xB9004288,  # selected rival ID -> new person +0x40
    0x00B16B38: 0x9100A260,  # caller person ID source (X19)
    0x00B16B54: 0x9100A280,  # newly-created person ID source (X20)
    0x00B16B70: 0x9100A2E0,  # selected rival ID source (X23)
    0x00B94BBC: 0xD00096A8,  # root.dayevent event164 literal page
    0x00B94BC0: 0x913D6108,  # event164 literal global slot
    0x00B94BC4: 0xF9400101,  # load event164 literal
    0x00B94BCC: 0x9409AE46,  # String equality comparison
    0x00B94BD0: 0x34FF8C00,  # non-match skips the event164 prompt
    0x00B94C00: 0xF9401500,  # queued payload slot 1: caller ID string
    0x00B94C08: 0x940F1340,  # parse caller ID
    0x00B94C0C: 0xB90013E0,  # retain caller ID at stack +0x10
    0x00B94C3C: 0xF9401900,  # queued payload slot 2: new person ID string
    0x00B94C44: 0x940F1331,  # parse new person ID
    0x00B94C48: 0xB9000FE0,  # retain new person ID at stack +0x0C
    0x00B94C78: 0xF9401D00,  # queued payload slot 3: selected rival ID string
    0x00B94C80: 0x940F1322,  # parse selected rival ID
    0x00B94C84: 0xB9000BE0,  # retain selected rival ID at stack +0x08
    0x00B93D4C: 0x94010824,  # root.showaskwhitname call
    0x00B94E24: 0x528014A9,  # yes callback event code 0xA5
    0x00B94E34: 0xB9400FE9,  # yes callback receives new person ID
    0x00B94E38: 0xB90026A9,  # yes callback payload slot 1
    0x00B94E44: 0xB94013E8,  # yes callback receives caller ID
    0x00B94E68: 0x528014C9,  # no callback event code 0xA6
    0x00B94E78: 0xB9400FE9,  # no callback receives new person ID
    0x00B94E7C: 0xB90024A9,  # no callback payload slot 1
    0x00B94E88: 0xB94013E8,  # no callback receives caller ID
    0x00B93D50: 0xF9406A60,  # reload root.events after opening the prompt
    0x00B93D58: 0xF9400302,  # load managed method metadata for List.RemoveAt
    0x00B93D5C: 0x52800001,  # RemoveAt index 0
    0x00B93D60: 0x9405C2F6,  # List<String[]>.RemoveAt(0)
    0x00BD9098: 0x7102953F,  # doevent event-code comparison for 0xA5
    0x00BD909C: 0x54003AE0,  # 0xA5 -> accept block
    0x00BD90A0: 0x7102993F,  # doevent event-code comparison for 0xA6
    0x00BD90A4: 0x540060C1,  # non-0xA6 -> common return
    0x00BD9300: 0x52800021,  # rejection sets live=true
    0x00BD9348: 0x52800021,  # rejection sets guest=true
    0x00BD938C: 0x5295C288,  # Random.Range family upper-bound low bits
    0x00BD9390: 0x72A81BE8,  # Random.Range family upper-bound high bits
    0x00BD9398: 0x1E221000,  # Random.Range family lower bound 4.0f
    0x00BD93A8: 0x1E380008,  # truncate family result toward zero
    0x00BD9420: 0x140001FB,  # rejection joins its history tail
    0x00BD98D4: 0x52800021,  # acceptance sets new person live=true
    0x00BD9928: 0xB9402A81,  # master ID passed to person.setmaster
    0x00BD99E4: 0x528014A9,  # acceptance caller history event 165
    0x00BD9A00: 0xB940268A,  # new person ID in event 165 payload
    0x00BD9A18: 0xB9402A88,  # master ID in event 165 payload
    0x00BD9A88: 0x528014E8,  # new person's revenge history event 167
    0x00BD9AD8: 0xB9406D08,  # new person's age in event 167 payload
    0x00BD9B28: 0xB9404129,  # selected rival ID in event 167 payload
    0x00BD9B44: 0xB9402A88,  # caller ID in event 167 payload
    0x00BD9B58: 0x14000057,  # event 167 is stored on the new person
    0x00BD9C70: 0x528014C9,  # rejection caller history event 166
    0x00BD9C8C: 0xB940268A,  # new person ID in event 166 payload
    0x00BD9CA4: 0xB9402A88,  # caller ID in event 166 payload
}

MAINLOOP_EVENT_SCHEDULE_INSTRUCTIONS = {
    0x00BCD444: 0x94000D44,  # root.addday
    0x00BCD44C: 0x97FF1793,  # root.dayevent
}

MAINLOOP_POPULATION_INSTRUCTIONS = {
    0x00BCD284: 0x940001D2,  # root.ctoday rebuilds persons0 before root.addday
}

# Pin the distinct dns.persons/dns.persons0 collection lifecycles so the
# recruitment denominator is not silently replaced with the playable roster.
REGISTRY_INSTRUCTIONS = {
    0x00B2DD54: 0xB0009874,  # dns TypeInfo ADRP in dns..cctor
    0x00B2DD58: 0x9132C294,  # dns TypeInfo ADD
    0x00B2DDA8: 0x9406458D,  # Dictionary constructor for persons
    0x00B2DDB4: 0xF8030C13,  # dns.persons static field +0x30
    0x00B2DDC4: 0x97FC9B70,  # allocate separate Dictionary instance for persons0
    0x00B2DDD0: 0x94064583,  # Dictionary constructor for persons0
    0x00B2DDDC: 0xF8038C13,  # dns.persons0 static field +0x38
    0x00BCDC6C: 0xB0009378,  # dns TypeInfo ADRP in root.ctoday
    0x00BCDC70: 0x9132C318,  # dns TypeInfo ADD
    0x00BCE704: 0xF9401D00,  # persons0 receiver for per-mainloop Clear
    0x00BCE718: 0x9403C997,  # Dictionary.Clear(persons0)
    0x00BCE724: 0xF9401900,  # persons receiver for enumeration
    0x00BCE764: 0x9403CBF0,  # Dictionary.GetEnumerator(persons)
    0x00BCE788: 0x94041F8A,  # enumerator.MoveNext
    0x00BCE88C: 0xB94033E1,  # current dictionary key passed to root.checklive
    0x00BCE890: 0x97FE8FC8,  # root.checklive(key)
    0x00BCE894: 0x3607F760,  # false skips insertion and advances the enumerator
    0x00BCE8B0: 0xF9401D14,  # persons0 receiver after checklive succeeds
    0x00BCE928: 0xB94033FB,  # enumerated key retained for Dictionary.Add
    0x00BCE9B0: 0xF9401BE2,  # enumerated value passed to Dictionary.Add
    0x00BCE9CC: 0x9403C6F6,  # Dictionary.Add(key, value) into persons0
    0x00BCE9D0: 0x17FFFF6C,  # loop to the next persons entry
    0x00B72800: 0x540006C0,  # checklive rejects the -1 sentinel
    0x00B72844: 0x340004C0,  # checklive rejects a missing persons key
    0x00B7288C: 0x3941A268,  # root.checklive reads person.fly
    0x00B728A4: 0x97FF3207,  # flying person is marked non-live
    0x00B728A8: 0x3941E268,  # root.checklive reads person.ispet
    0x00B728B0: 0x39418268,  # root.checklive reads person._live
    0x00B728BC: 0x3944DA68,  # root.checklive reads person._leave
    0x00B728C4: 0x3944F268,  # root.checklive reads person.onevent
    0x00B728CC: 0x39456268,  # root.checklive reads person._guest
    0x00B728D4: 0x540000C1,  # non-guest accepted entries return true
    0x00B55B38: 0xB000973A,  # dns TypeInfo ADRP in root.creatperson
    0x00B55B3C: 0x9132C35A,  # dns TypeInfo ADD
    0x00B562E4: 0xF9405C08,  # dns.static_fields
    0x00B562E8: 0xF9401900,  # persons +0x30 receiver
    0x00B562FC: 0xB90003F4,  # new person ID argument
    0x00B56304: 0xAA1303E2,  # new person value argument
    0x00B56308: 0x9405A84F,  # Dictionary.set_Item
    0x00B4EFE8: 0x90009776,  # dns TypeInfo ADRP in root.varinit
    0x00B4EFEC: 0x9132C2D6,  # dns TypeInfo ADD
    0x00B4F044: 0xF9401900,  # persons +0x30 receiver
    0x00B4F080: 0x9405C73D,  # Dictionary.Clear(persons)
    0x00B4F088: 0xF9405D08,  # dns.static_fields
    0x00B4F08C: 0xF9401D00,  # dns.persons0 static field +0x38
    0x00B4F098: 0x9405C737,  # Dictionary.Clear(persons0)
    0x00C093E4: 0xB000919C,  # dns TypeInfo ADRP in old-save coroutine
    0x00C093E8: 0x9132C39C,  # dns TypeInfo ADD
    0x00C09404: 0xF9401900,  # persons +0x30 receiver
    0x00C09418: 0x9402DE57,  # Dictionary.Clear(persons)
    0x00C09424: 0xF9401D00,  # dns.persons0 static field +0x38
    0x00C09430: 0x9402DE51,  # Dictionary.Clear(persons0)
}

# These sites pin the fallback gate, root.creatperson arguments, and the
# documented post-creation calls to their shipped ARM64 instruction words.
INSTRUCTIONS = {
    0x00B0CDE0: 0xD0009979,  # ADRP dns TypeInfo global
    0x00B0CDE4: 0x9132C339,  # ADD TypeInfo global offset
    0x00B13714: 0x942F4C4D,  # Random.value
    0x00B13718: 0x52945688,  # MOVZ W8, 0xA2B4
    0x00B1371C: 0x72A72228,  # MOVK W8, 0x39110000
    0x00B13724: 0x1E212000,  # FCMP S0, S1
    0x00B13728: 0x540015A5,  # B.PL 0xB139DC
    0x00B13730: 0x942F4C46,  # Random.value
    0x00B13734: 0x1E204008,  # save second Random.value
    0x00B13750: 0xF9401D00,  # collection receiver load
    0x00B13754: 0xB407A4E0,  # null guard
    0x00B13764: 0x9406B1EA,  # Dictionary.get_Count
    0x00B13768: 0x1E220000,  # SCVTF S0, W0
    0x00B1376C: 0x1E249001,  # FMOV S1, 10
    0x00B13770: 0x1E201820,  # FDIV S0, S1, S0
    0x00B13774: 0x1E202100,  # FCMP S8, S0
    0x00B13778: 0x54001325,  # B.PL 0xB139DC
    0x00B1377C: 0xAA1303E0,  # person.apprenticescount receiver
    0x00B13784: 0x9400B48B,  # person.apprenticescount
    0x00B137A4: 0xF9413D08,  # level limit table
    0x00B137B4: 0x6B0A013F,  # CMP count, level limit
    0x00B137B8: 0x5407B7C2,  # unsigned index bounds failure
    0x00B137C0: 0xB9402108,  # load level limit
    0x00B137C4: 0x6B0802BF,  # CMP apprentices, limit
    0x00B137C8: 0x540010AA,  # B.GE 0xB139DC
    0x00B137D0: 0x942F4C1E,  # Random.value for type
    0x00B137D8: 0x1E212000,  # FCMP S0, S1
    0x00B137E4: 0x1A884134,  # CSEL type 4/3
    0x00B137E8: 0x5295C288,  # MOVZ range upper 4.99 bits
    0x00B137EC: 0x72A813E8,  # MOVK range upper 4.99 bits
    0x00B137FC: 0x942F4BCA,  # Random.Range(float,float)
    0x00B13800: 0x1E380008,  # FCVTZS level
    0x00B13840: 0xD2800003,  # root.creatperson third argument 0
    0x00B13844: 0x9401087B,  # root.creatperson
    0x00B13894: 0x94013918,  # root.savenewface
    0x00B13898: 0x528001E0,  # age minimum 15
    0x00B1389C: 0x528003C1,  # age maximum 30
    0x00B138A4: 0x942F4BB7,  # Random.Range(int,int)
    0x00B138B4: 0x9400AEB4,  # person.set_age
    0x00B138BC: 0x942F4BE3,  # Random.value for family selection
    0x00B138C0: 0x1E22C008,  # convert family sample to double
    0x00B138C4: 0xB0007948,  # ADRP family chance literal
    0x00B138C8: 0xFD44E509,  # LDR D9, [X8,#0x9C8]
    0x00B138CC: 0x1E692100,  # FCMP D8, D9
    0x00B138D0: 0x54000748,  # B.HI 0xB139B8
    0x00B138D8: 0x52800061,  # family 3
    0x00B138E0: 0x9400AED1,  # person.set_fami
    0x00B138E8: 0x942F4BD8,  # second Random.value
    0x00B138EC: 0x1E22C000,  # convert second sample to double
    0x00B138F0: 0x1E692000,  # FCMP D0, D9
    0x00B138F4: 0x54000625,  # B.PL 0xB139B8
    0x00B13910: 0x9407BBF7,  # List<Int32>.Contains
    0x00B13914: 0x370000A0,  # tag 5 present -> skip add
    0x00B13920: 0xD2800002,  # tag id 5
    0x00B13924: 0x9400AEC4,  # person.addtag
    0x00B13928: 0x5295C288,  # MOVZ range upper 6.99 bits
    0x00B1392C: 0x72A81BE8,  # MOVK range upper 6.99 bits
    0x00B13934: 0x1E221000,  # equipment range minimum 4
    0x00B13938: 0xD2800000,  # Random.Range receiver
    0x00B1393C: 0x942F4B7A,  # Random.Range(float,float)
    0x00B13940: 0x1E380008,  # FCVTZS equipment level
    0x00B13988: 0x94018C9A,  # root.createquip(level,-1,-1)
    0x00B13998: 0x12800021,  # equipment owner -1
    0x00B139A0: 0x9400824F,  # equip.set_owner
    0x00B139B4: 0x9400AEBF,  # person.setequip
    0x00B139B8: 0xF00079C8,  # ADRP second family/equipment literal
    0x00B139BC: 0xFD461100,  # LDR D0, [X8,#0xC20]
    0x00B139C0: 0x1E602100,  # FCMP D8, D0
    0x00B139C4: 0x5400E7C9,  # B.LS 0xB156BC
    0x00B139CC: 0x52800021,  # family 1
    0x00B139D4: 0x9400AE94,  # person.set_fami
    0x00B139D8: 0x14000761,  # B 0xB1575C
    0x00B156C0: 0x52800041,  # family 2
    0x00B156C8: 0x9400A757,  # person.set_fami
    0x00B156CC: 0x5295C288,  # MOVZ range upper 5.99 bits
    0x00B156D0: 0x72A817E8,  # equipment range upper 5.99 bits
    0x00B156D4: 0x1E270101,  # equipment range maximum register
    0x00B156D8: 0x1E2703E0,  # equipment range minimum 0
    0x00B156E0: 0x942F4411,  # Random.Range(float,float)
    0x00B1572C: 0x94018531,  # root.createquip(level,-1,-1)
    0x00B15744: 0x94007AE6,  # equip.set_owner
    0x00B15758: 0x9400A756,  # person.setequip
    0x00B1575C: 0xAA1403E0,  # common post-family path
    0x00B1576C: 0x5295C288,  # MOVZ sublevel range upper 7.99 bits
    0x00B15770: 0x72A81FE8,  # MOVK sublevel range upper 7.99 bits
    0x00B15778: 0x1E2703E0,  # sublevel range minimum 0
    0x00B1577C: 0xD2800000,  # Random.Range receiver
    0x00B15768: 0x9400AA7A,  # person.set_level_l
    0x00B15780: 0x942F43E9,  # Random.Range(float,float)
    0x00B157A4: 0x9400AA9B,  # person.set_level_s
    0x00B157A8: 0x52800028,  # byte value 1
    0x00B157AC: 0x3904F288,  # byte [person+0x13C] = 1
    0x00B157BC: 0x9400A641,  # person.set_live(false)
    0x00B157C4: 0x942F4421,  # next Random.value
    0x00B157D4: 0x1E212000,  # FCMP S0, S1
    0x00B157D8: 0x540004E5,  # B.PL 0xB15874
}

APPRENTICESCOUNT_INSTRUCTIONS = {
    0x00B40A04: 0xF9405A60,  # apprentices list
    0x00B40A24: 0xB9401808,  # List.Count
    0x00B40A58: 0xF9400303,  # root.checklive list index argument
    0x00B40A60: 0xAA1503E1,  # List.get_Item index
    0x00B40A64: 0x940703B2,  # List<Int32>.get_Item
    0x00B40A74: 0xD2800002,  # root.checklive third argument
    0x00B40A78: 0x9400C74E,  # root.checklive
    0x00B40A7C: 0x0B000294,  # add checklive result
    0x00B40A80: 0x110006B5,  # advance apprentice index
}

LOW_HALF_EVENT_INSTRUCTIONS = {
    0x00B157DC: 0x35000068,  # lazy-initialization branch
    0x00B157EC: 0xF9401515,  # root receiver for event append
    0x00B157FC: 0x52800061,  # three-element string array
    0x00B15800: 0x97FCFC71,  # allocate string array
    0x00B1580C: 0xB0009AA8,  # event51 StringLiteral page
    0x00B15810: 0x913DA108,  # add the slot offset within the ADRP page
    0x00B15814: 0xF9400102,  # event string literal handle
    0x00B15818: 0xAA1603E0,  # string array receiver, slot 0
    0x00B1581C: 0xD2800001,  # array slot 0
    0x00B15820: 0x97F8C367,  # write literal to slot 0
    0x00B15824: 0x9100A260,  # caller.id address (+0x28)
    0x00B15828: 0xD2800001,  # Int32.ToString provider argument
    0x00B1582C: 0x94110F4C,  # caller id ToString
    0x00B15834: 0xAA1603E0,  # string array receiver, slot 1
    0x00B15838: 0x52800021,  # array slot 1
    0x00B1583C: 0x97F8C360,  # write caller id string to slot 1
    0x00B15840: 0x9100A280,  # created person id address (+0x28)
    0x00B15844: 0xD2800001,  # Int32.ToString provider argument
    0x00B15848: 0x94110F45,  # created person id ToString
    0x00B15850: 0xAA1603E0,  # string array receiver, slot 2
    0x00B15854: 0x52800041,  # array slot 2
    0x00B15858: 0x97F8C359,  # write created person id string to slot 2
    0x00B1585C: 0xB406F2B5,  # root receiver null guard
    0x00B15860: 0xAA1503E0,  # root.addevent receiver
    0x00B15864: 0xAA1603E1,  # event array argument
    0x00B15868: 0xD2800002,  # default third argument
    0x00B1586C: 0x94030025,  # root.addevent
    0x00B15870: 0x17FFDEC3,  # common adday epilogue
}

# The >= 0.5 continuation scans the nested collection and queues event164 if
# the scan retains a candidate. A separate >= 0.7 edge elsewhere in addday
# enters the creator block at 0xB159A0; keeping both branches anchored prevents
# conflating those control-flow paths.
HIGH_HALF_INSTRUCTIONS = {
    0x00B150A0: 0x942F45EA,  # separate Random.value call for the >= 0.7 creator edge
    0x00B150A4: 0x1E22C000,  # convert Random.value to double
    0x00B150A8: 0xB203E7E8,  # build low bits of 0.7 double
    0x00B150AC: 0xF2E7FCC8,  # finish 0.7 double
    0x00B150B0: 0x9E670101,  # FMOV D1, X8
    0x00B150B4: 0x1E612000,  # compare against 0.7
    0x00B150B8: 0x54004745,  # B.PL to separate creator block 0xB159A0
    0x00B157D8: 0x540004E5,  # Random.value >= 0.5 enters the scan branch
    0x00B15874: 0x35000068,  # root initialization guard
    0x00B15880: 0xF9405C08,  # load root nested object at +0xB8
    0x00B15884: 0xF9401900,  # load enumerated collection at nested +0x30
    0x00B1589C: 0x9406AFA2,  # obtain collection enumerator
    0x00B158FC: 0x36008CA0,  # loop exit to enumerator cleanup
    0x00B158E0: 0xAA0003F7,  # retain each candidate passing all filters
    0x00B15918: 0x97F8C35B,  # current candidate lookup
    0x00B15920: 0xB9409408,  # candidate family field
    0x00B15924: 0x71001D1F,  # compare family to 7
    0x00B15928: 0x1A9803FC,  # family candidate predicate
    0x00B1592C: 0x35FFFDFC,  # reject candidates outside family 7
    0x00B15940: 0x39418008,  # candidate live field
    0x00B15944: 0x7100011F,  # compare live to false
    0x00B15948: 0x1A9813FC,  # live candidate predicate
    0x00B1594C: 0x35FFFCFC,  # reject non-live candidates
    0x00B15954: 0x942F43BD,  # UnityEngine.Random.get_value
    0x00B15958: 0x1E270341,  # compare random draw with float32 0.1
    0x00B1595C: 0x1E212000,
    0x00B15960: 0x1A9843FC,  # random acceptance predicate
    0x00B15964: 0x35FFFC3C,  # reject draws >= 0.1
    0x00B15978: 0xB940D808,  # candidate level_l field
    0x00B1597C: 0x7100091F,  # compare candidate level_l to 2
    0x00B15980: 0x1A9FB31C,  # level candidate predicate
    0x00B15984: 0x7103379F,
    0x00B15988: 0x54FFFB40,  # skip candidates with level_l < 2
    0x00B1598C: 0x3500885C,
    0x00B15990: 0xF9400361,  # read current candidate for retention
    0x00B1599C: 0x17FFFFD1,  # continue collection iteration
    0x00B159E8: 0x94010012,  # separate 0.7-gated root.creatperson call
    0x00B16AA8: 0xB4FB46B7,  # no retained candidate -> common epilogue
    0x00B16AD4: 0x52800321,  # tag id 25
    0x00B16ADC: 0x9400A256,  # person.addtag
    0x00B16AE0: 0xB84282E8,  # selected candidate id
    0x00B16AE4: 0xB9004288,  # store candidate id at receiver +0x40
    0x00B16B0C: 0xF9400100,  # allocate String[]
    0x00B16B10: 0x52800081,  # array length 4
    0x00B16B14: 0x97FCF7AC,  # allocate String[]
    0x00B16B20: 0x90009AA8,  # event164 StringLiteral page
    0x00B16B24: 0x913D6108,  # event164 StringLiteral slot
    0x00B16B28: 0xF9400102,  # load event164 literal handle
    0x00B16B30: 0xD2800001,  # array slot 0
    0x00B16B34: 0x97F8BEA2,  # write array slot 0
    0x00B16B38: 0x9100A260,  # caller.id address
    0x00B16B40: 0x94110A87,  # caller ID ToString
    0x00B16B48: 0xAA1603E0,
    0x00B16B4C: 0x52800021,  # array slot 1
    0x00B16B50: 0x97F8BE9B,  # write array slot 1
    0x00B16B54: 0x9100A280,  # X20.id address
    0x00B16B5C: 0x94110A80,  # X20 ID ToString
    0x00B16B68: 0x52800041,  # array slot 2
    0x00B16B6C: 0x97F8BE94,  # write array slot 2
    0x00B16B70: 0x9100A2E0,  # X23.id address
    0x00B16B78: 0x94110A79,  # candidate ID ToString
    0x00B16B80: 0xAA1603E0,
    0x00B16B84: 0x52800061,  # array slot 3
    0x00B16B88: 0x97F8BE8D,  # write array slot 3
    0x00B16B9C: 0x9402FB59,  # root.addevent(String[])
    0x00B16BA0: 0x17FFD9F7,  # common adday epilogue
}

ROOT_ADDEVENT_INSTRUCTIONS = {
    0x00BD593C: 0xF9406A60,  # root.events at +0xD0
    0x00BD5940: 0xB4000100,  # null guard
    0x00BD594C: 0xF9400102,  # event-list helper argument
    0x00BD595C: 0x17FD516E,  # tail to List<String[]>.Add
}

UI_PATH_FIND_SITES = {
    "root.showcrect00": {
        "signature": "System.Void showcrect00()",
        "adrp": 0x00B6ED48, "adrp_word": 0x900097E8,
        "add": 0x00B6ED4C, "add_word": 0x91000108,
        "load": 0x00B6ED58, "load_word": 0xF9400101,
        "transform_call": 0x00B6ED60, "transform_target": 0x016F8F94,
        "component_transform_call": 0x00B6ED40, "component_transform_target": 0x016E8AE4,
    },
    "root.showjob1": {
        "signature": "System.Void showjob1()",
        "adrp": 0x00B6C810, "adrp_word": 0xD00097E8,
        "add": 0x00B6C814, "add_word": 0x91000108,
        "load": 0x00B6C820, "load_word": 0xF9400101,
        "transform_call": 0x00B6C828, "transform_target": 0x016F8F94,
        "component_transform_call": 0x00B6C808, "component_transform_target": 0x016E8AE4,
    },
}

CALLS = {
    0x00B13764: 0x00CBFF0C,
    0x00B13784: 0x00B409B0,
    0x00B137FC: 0x0016E6724,
    0x00B13844: 0x00B55A30,
    0x00B13894: 0x00B61CF4,
    0x00B138A4: 0x0016E6780,
    0x00B138B4: 0x00B3F384,
    0x00B138E0: 0x00B3F424,
    0x00B13910: 0x00D028EC,
    0x00B13924: 0x00B3F434,
    0x00B1393C: 0x0016E6724,
    0x00B13988: 0x00B76BF0,
    0x00B139A0: 0x00B342DC,
    0x00B139B4: 0x00B3F4B0,
    0x00B139D4: 0x00B3F424,
    0x00B156C8: 0x00B3F424,
    0x00B156E0: 0x0016E6724,
    0x00B1572C: 0x00B76BF0,
    0x00B15744: 0x00B342DC,
    0x00B15758: 0x00B3F4B0,
    0x00B15768: 0x00B40150,
    0x00B15780: 0x0016E6724,
    0x00B157A4: 0x00B40210,
    0x00B157BC: 0x00B3F0C0,
    0x00B15800: 0x00A549C4,
    0x00B1582C: 0x00F5955C,
    0x00B15848: 0x00F5955C,
    0x00B1586C: 0x00BD5900,
}

# Prove that auto-recruitment passes the created equipment's category/type as
# the person.equip[] index, and that person.setequip stores the item ID there.
EQUIPMENT_TYPE_SLOT_INSTRUCTIONS = {
    0x00B139A4: 0xB9402EA1,  # load equip.type (+0x2C) into setter arg W1
    0x00B139A8: 0xB94012A2,  # load myobj.id (+0x10) into setter arg W2
    0x00B15748: 0xB9402EA1,  # second branch: load equip.type into setter arg W1
    0x00B1574C: 0xB94012A2,  # second branch: load myobj.id into setter arg W2
    0x00B3F4BC: 0xF9406408,  # person.setequip loads person.equip[] at +0xC8
    0x00B3F4C4: 0xB9401909,  # compare requested index with List<T>.Count
    0x00B3F4C8: 0x6B01013F,  # compare requested slot index W1 with Count
    0x00B3F4CC: 0x54000189,  # unsigned out-of-range slot branch
    0x00B3F4D0: 0x8B21C908,  # address backing-array element at index W1
    0x00B3F4D4: 0xB9002102,  # store supplied equipment ID W2 at that element
}


def instruction_word(binary: bytes, segments: list[tuple[int, int, int, str]], va: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, va, 4))[0]


def double_literal(binary: bytes, segments: list[tuple[int, int, int, str]], adrp_pc: int, load_pc: int,
                   expected_register: int) -> dict:
    base = adrp_target(binary, adrp_pc, 8)
    word = instruction_word(binary, segments, load_pc)
    if word & 0xFFC00000 != 0xFD400000 or word & 31 != expected_register or (word >> 5) & 31 != 8:
        raise ValueError(f"expected LDR D{expected_register}, [X8, #imm] at {load_pc:#x}; got {word:#010x}")
    address = base + ((word >> 10) & 0xFFF) * 8
    file_offset = file_offset_for_va(segments, address, 8)
    raw = binary[file_offset:file_offset + 8]
    value = struct.unpack("<d", raw)[0]
    return {"address": f"0x{address:08X}", "bytes_hex": raw.hex(), "float64": value}


def float_from_movz_movk(binary: bytes, segments: list[tuple[int, int, int, str]], low_pc: int, high_pc: int) -> dict:
    low = instruction_word(binary, segments, low_pc)
    high = instruction_word(binary, segments, high_pc)
    if low & 0x7F800000 != 0x52800000 or high & 0x7F800000 != 0x72800000:
        raise ValueError(f"expected MOVZ/MOVK float bits at {low_pc:#x}/{high_pc:#x}")
    if low & 31 != high & 31:
        raise ValueError(f"MOVZ/MOVK destination registers differ at {low_pc:#x}/{high_pc:#x}")
    bits = ((high >> 5) & 0xFFFF) << 16 | ((low >> 5) & 0xFFFF)
    return {"bits_hex": f"0x{bits:08X}", "float32": struct.unpack("<f", struct.pack("<I", bits))[0]}


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}\n"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL listing has no method {signature}")
    next_method = text.find("\nMethod: ", start + len(marker))
    return text[start:next_method if next_method >= 0 else len(text)]


def require_instruction(body: str, address: int, token: str) -> str:
    address_text = f"0x{address:08X}"
    match = re.search(rf"^\s*{address_text}\s+(.+)$", body, re.MULTILINE)
    if not match or token not in match.group(1):
        raise ValueError(f"Cpp2IL listing lacks {address_text} {token}")
    return match.group(1).strip()


def random_callsite_census(
    body: str,
    start: int,
    end: int,
    binary: bytes,
    segments: list[tuple[int, int, int, str]],
) -> dict:
    """Count direct UnityEngine.Random wrapper calls in a pinned adday address window."""
    targets = {
        0x016E6848: "get_value",
        0x016E6724: "Range(System.Single,System.Single)",
        0x016E6780: "Range(System.Int32,System.Int32)",
    }
    sites = {name: [] for name in targets.values()}
    for line in body.splitlines():
        match = re.match(r"^\s*(0x[0-9A-Fa-f]{8})\s+BL 0x([0-9A-Fa-f]+)", line)
        if not match:
            continue
        address = int(match.group(1), 16)
        target = int(match.group(2), 16)
        if start <= address <= end and target in targets:
            observed_target = branch_target(binary, segments, address)
            if observed_target != target:
                raise ValueError(
                    f"UnityEngine.Random call target mismatch at {address:#x}: "
                    f"ISIL={target:#x}, binary={observed_target:#x}"
                )
            sites[targets[target]].append(f"0x{address:08X}")
    expected = {
        "get_value": 98,
        "Range(System.Single,System.Single)": 35,
        "Range(System.Int32,System.Int32)": 2,
    }
    counts = {name: len(addresses) for name, addresses in sites.items()}
    if counts != expected:
        raise ValueError(f"event81 pre-selector Random callsite census changed: {counts}")
    return {
        "authority": "hash-pinned person.adday ISIL instructions cross-checked against direct ARM64 BL targets",
        "instruction_window": [f"0x{start:08X}", f"0x{end:08X}"],
        "static_callsite_count": sum(counts.values()),
        "callsite_counts": counts,
        "callsite_addresses": sites,
        "limitation": "Static callsite inventory only; it does not assert dynamic execution, branch-path order, loop count, Unity RNG state, or draws inside indirect native calls.",
    }


def dayevent_callsite_census(binary: bytes, segments: list[tuple[int, int, int, str]]) -> dict:
    """Pin every direct B/BL reference to root.dayevent in the ISIL .txt corpus."""
    expected = {
        ("root.txt", "System.Void ondayevent()", 0x00B93284, "B"),
        ("root.txt", "System.Void useitemv(System.Int32 p0n, System.Int32 num)", 0x00B953A4, "BL"),
        ("root.txt", "System.Void useitem2(System.String text)", 0x00B95E08, "BL"),
        ("root.txt", "System.Void dischoosejob1(System.Int32 n)", 0x00BA2068, "BL"),
        ("root.txt", "System.Void mainloop0()", 0x00BCD44C, "BL"),
        ("root.txt", "System.Void dayevent()", 0x00B937F0, "BL"),
        ("root.txt", "System.Void doevent(System.Int32[] temp)", 0x00BD9CC0, "BL"),
        ("root_NestedType___c__DisplayClass431_0.txt", "System.Void <gameend>b__0()", 0x00BF4DB0, "B"),
        ("root_NestedType__loadsceen_d__326.txt", "System.Boolean MoveNext()", 0x00C0BB64, "BL"),
    }
    pattern = re.compile(r"^\s*0x([0-9A-Fa-f]+)\s+(BL|B)\s+0x([0-9A-Fa-f]+)\b")
    files = sorted(ASSEMBLY_ISIL_DIR.glob("*.txt"))
    if len(files) != ASSEMBLY_ISIL_FILE_COUNT:
        raise ValueError(f"Assembly-CSharp ISIL .txt count changed: {len(files)}")

    manifest = hashlib.sha256()
    found = []
    matching_file_hashes = {}
    for path in files:
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        manifest.update(path.name.encode("utf-8") + b"\0" + digest.encode("ascii") + b"\n")
        method = ""
        for line_number, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
            if line.startswith("Method: "):
                method = line[len("Method: "):].strip()
            match = pattern.match(line)
            if not match:
                continue
            address = int(match.group(1), 16)
            opcode = match.group(2)
            printed_target = int(match.group(3), 16)
            if printed_target != ROOT_DAYEVENT_ENTRY:
                continue
            word = instruction_word(binary, segments, address)
            if opcode == "BL":
                target = branch_target(binary, segments, address)
            else:
                if word & 0xFC000000 != 0x14000000:
                    raise ValueError(f"dayevent tail branch opcode changed at {address:#x}: {word:#010x}")
                target = address + (sign_extend(word & 0x03FFFFFF, 26) << 2)
            if target != ROOT_DAYEVENT_ENTRY:
                raise ValueError(f"dayevent call target changed at {address:#x}: {target:#x}")
            found.append((path.name, method, address, opcode))
            matching_file_hashes[path.name] = digest
    expected_list = sorted(expected)
    if sorted(found) != expected_list:
        raise ValueError(f"root.dayevent direct-reference census changed: {found}")
    manifest_hash = manifest.hexdigest()
    if manifest_hash != ASSEMBLY_ISIL_MANIFEST_SHA256:
        raise ValueError(f"Assembly-CSharp ISIL .txt manifest changed: {manifest_hash}")

    callers = []
    internal_reentries = []
    for filename, method, address, opcode in sorted(found):
        row = {
            "file": filename,
            "method": method,
            "address": f"0x{address:08X}",
            "opcode": opcode,
            "call_target": f"0x{ROOT_DAYEVENT_ENTRY:08X}",
            "raw_arm64_word": f"0x{instruction_word(binary, segments, address):08X}",
            "file_sha256": matching_file_hashes[filename],
        }
        if filename == "root.txt" and method == "System.Void dayevent()":
            internal_reentries.append(row)
        else:
            callers.append(row)
    if len(callers) != 8 or len(internal_reentries) != 1:
        raise ValueError("root.dayevent caller/reentry partition changed")
    return {
        "method_entry": f"0x{ROOT_DAYEVENT_ENTRY:08X}",
        "scan_scope": "all direct B/BL references in sorted Assembly-CSharp ISIL *.txt files; non-.txt artifacts and __pycache__ are excluded",
        "files_scanned": len(files),
        "source_manifest_sha256": manifest_hash,
        "direct_caller_count": len(callers),
        "direct_callers": callers,
        "internal_reentry_count": len(internal_reentries),
        "internal_reentries": internal_reentries,
    }


def dayevent_queue_key_census(binary: bytes, metadata: bytes,
                              segments: list[tuple[int, int, int, str]], root_listing: str) -> dict:
    """Decode every direct StringLiteral comparison in root.dayevent."""
    body = method_body(root_listing, "System.Void dayevent()")
    lines = body.splitlines()
    comparison = re.compile(r"^\s*0x([0-9A-Fa-f]+)\s+BL 0xE004E4\b")
    literal_load = re.compile(r"^\s*0x([0-9A-Fa-f]+)\s+LDR X1, \[X(\d+)\]$")
    adrp = re.compile(r"^\s*0x([0-9A-Fa-f]+)\s+ADRP X(\d+),")
    add = re.compile(r"^\s*0x([0-9A-Fa-f]+)\s+ADD X(\d+), X(\d+),")
    comparisons = []
    for index, line in enumerate(lines):
        match = comparison.match(line)
        if not match:
            continue
        call_pc = int(match.group(1), 16)
        loads = [(i, literal_load.match(lines[i])) for i in range(max(0, index - 5), index)]
        loads = [(i, item) for i, item in loads if item]
        if not loads:
            raise ValueError(f"dayevent comparison lacks a StringLiteral argument at {call_pc:#x}")
        load_index, load_match = loads[-1]
        register = int(load_match.group(2))
        adrp_pc = add_pc = None
        for i in range(max(0, load_index - 6), load_index):
            adrp_match = adrp.match(lines[i])
            if adrp_match and int(adrp_match.group(2)) == register:
                adrp_pc, add_pc = int(adrp_match.group(1), 16), None
            add_match = add.match(lines[i])
            if (add_match and adrp_pc is not None and int(add_match.group(2)) == register
                    and int(add_match.group(3)) == register):
                add_pc = int(add_match.group(1), 16)
        expected = DAYEVENT_QUEUE_KEY_SITES.get(call_pc)
        if expected is None or adrp_pc is None or add_pc is None:
            raise ValueError(f"unexpected or unresolved root.dayevent string comparison at {call_pc:#x}")
        expected_key, expected_adrp, expected_add, expected_slot, expected_index = expected
        if (adrp_pc, add_pc) != (expected_adrp, expected_add):
            raise ValueError(f"StringLiteral instruction pair changed for {call_pc:#x}: {adrp_pc:#x}/{add_pc:#x}")
        decoded = decode_global_string(
            binary, metadata, segments, f"root.dayevent:{call_pc:#x}",
            (adrp_pc, add_pc, register, expected_slot, expected_key),
        )
        if decoded["metadata_string_literal_index"] != expected_index:
            raise ValueError(f"StringLiteral metadata index changed at {call_pc:#x}")
        comparisons.append({
            "comparison_call": f"0x{call_pc:08X}",
            "string_literal_slot_va": f"0x{expected_slot:08X}",
            "metadata_string_literal_index": expected_index,
            "key": expected_key,
            "reference_instruction_addresses": [f"0x{adrp_pc:08X}", f"0x{add_pc:08X}"],
        })
    if len(comparisons) != len(DAYEVENT_QUEUE_KEY_SITES):
        raise ValueError(f"root.dayevent direct string-comparison count changed: {len(comparisons)}")
    if {int(item["comparison_call"], 16) for item in comparisons} != set(DAYEVENT_QUEUE_KEY_SITES):
        raise ValueError("root.dayevent direct string-comparison sites are incomplete")
    return {
        "method_entry": f"0x{ROOT_DAYEVENT_ENTRY:08X}",
        "scan_scope": "all direct BL 0xE004E4 string-comparison calls in the hash-pinned root.dayevent method; each X1 StringLiteral slot and metadata index is decoded from UnityFramework and global-metadata.dat",
        "direct_string_comparison_count": len(comparisons),
        "keys": comparisons,
    }


def root_addevent_callsite_census(binary: bytes, segments: list[tuple[int, int, int, str]]) -> dict:
    """Pin all direct calls that append String[] payloads to root.events."""
    pattern = re.compile(r"^\s*0x([0-9A-Fa-f]+)\s+(BL|B)\s+0x([0-9A-Fa-f]+)\b")
    files = sorted(ASSEMBLY_ISIL_DIR.glob("*.txt"))
    if len(files) != ASSEMBLY_ISIL_FILE_COUNT:
        raise ValueError(f"Assembly-CSharp ISIL .txt count changed: {len(files)}")
    manifest = hashlib.sha256()
    found = []
    source_hashes = {}
    for path in files:
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        manifest.update(path.name.encode("utf-8") + b"\0" + digest.encode("ascii") + b"\n")
        method = ""
        for line in raw.decode("utf-8", errors="replace").splitlines():
            if line.startswith("Method: "):
                method = line[len("Method: "):].strip()
            match = pattern.match(line)
            if not match or int(match.group(3), 16) != ROOT_ADDEVENT_ENTRY:
                continue
            address = int(match.group(1), 16)
            opcode = match.group(2)
            if opcode != "BL" or branch_target(binary, segments, address) != ROOT_ADDEVENT_ENTRY:
                raise ValueError(f"root.addevent call target or opcode changed at {address:#x}")
            found.append((path.name, method, address, opcode))
            source_hashes[path.name] = digest
    if sorted(found) != sorted(ROOT_ADDEVENT_CALLS):
        raise ValueError(f"root.addevent direct-call census changed: {found}")
    manifest_hash = manifest.hexdigest()
    if manifest_hash != ASSEMBLY_ISIL_MANIFEST_SHA256:
        raise ValueError(f"Assembly-CSharp ISIL .txt manifest changed: {manifest_hash}")
    callsites = [{
        "file": filename,
        "method": method,
        "address": f"0x{address:08X}",
        "opcode": opcode,
        "call_target": f"0x{ROOT_ADDEVENT_ENTRY:08X}",
        "raw_arm64_word": f"0x{instruction_word(binary, segments, address):08X}",
        "file_sha256": source_hashes[filename],
    } for filename, method, address, opcode in sorted(found)]
    return {
        "method_entry": f"0x{ROOT_ADDEVENT_ENTRY:08X}",
        "scan_scope": "all direct B/BL references in sorted Assembly-CSharp ISIL *.txt files; only verified BL calls to root.addevent are retained",
        "files_scanned": len(files),
        "source_manifest_sha256": manifest_hash,
        "direct_call_count": len(callsites),
        "callsites": callsites,
    }


def generic_list_add_field_offset_census(
    binary: bytes,
    segments: list[tuple[int, int, int, str]],
) -> dict:
    """Inventory direct calls to the shared List<T>.Add body and +0xD0 receiver flows."""
    pattern = re.compile(r"^\s*(B|BL)\s+0x([0-9A-Fa-f]+)\b")
    field_load = re.compile(r"\bLDR\s+(X\d+),\s*\[(X\d+)\s*\+\s*0xD0\]", re.I)
    move_receiver = re.compile(r"\bMOV\s+X0,\s*(X\d+)\b", re.I)
    files = sorted(ASSEMBLY_ISIL_DIR.glob("*.txt"))
    if len(files) != ASSEMBLY_ISIL_FILE_COUNT:
        raise ValueError(f"Assembly-CSharp ISIL .txt count changed: {len(files)}")
    manifest = hashlib.sha256()
    calls = []
    receiver_flows = []
    field_refs = []
    source_hashes = {}
    for path in files:
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        manifest.update(path.name.encode("utf-8") + b"\0" + digest.encode("ascii") + b"\n")
        source_hashes[path.name] = digest
        method = ""
        instructions = []

        def flush_method() -> None:
            for index, (address, text) in enumerate(instructions):
                match = pattern.match(text)
                if not match or int(match.group(2), 16) != ROOT_GENERIC_LIST_ADD_ENTRY:
                    continue
                opcode = match.group(1)
                actual_target = (branch_target(binary, segments, address) if opcode == "BL"
                                 else unconditional_branch_target(binary, segments, address))
                if actual_target != ROOT_GENERIC_LIST_ADD_ENTRY:
                    raise ValueError(f"generic List<T>.Add branch target changed at {address:#x}")
                calls.append({
                    "file": path.name,
                    "method": method,
                    "address": f"0x{address:08X}",
                    "opcode": opcode,
                    "file_sha256": digest,
                })
                # The same generic body is shared by many reference-type lists. Record
                # only nearby field loads whose loaded value is passed as the Add list.
                for load_index in range(max(0, index - 24), index):
                    load_match = field_load.search(instructions[load_index][1])
                    if not load_match:
                        continue
                    destination = load_match.group(1).upper()
                    passed_as_receiver = destination == "X0"
                    if not passed_as_receiver:
                        passed_as_receiver = any(
                            move_receiver.search(instructions[k][1])
                            and move_receiver.search(instructions[k][1]).group(1).upper() == destination
                            for k in range(load_index + 1, index)
                        )
                    if passed_as_receiver:
                        receiver_flows.append({
                            "file": path.name,
                            "method": method,
                            "field_load": f"0x{instructions[load_index][0]:08X}",
                            "field_base_register": load_match.group(2).upper(),
                            "list_register": destination,
                            "add_call": f"0x{address:08X}",
                            "opcode": opcode,
                            "file_sha256": digest,
                        })

            for address, text in instructions:
                if field_load.search(text):
                    field_refs.append({
                        "file": path.name,
                        "method": method,
                        "address": f"0x{address:08X}",
                        "instruction": text.strip(),
                        "file_sha256": digest,
                    })

        for line in raw.decode("utf-8", errors="replace").splitlines():
            if line.startswith("Method: "):
                flush_method()
                method = line[len("Method: "):].strip()
                instructions = []
                continue
            match = re.match(r"^\s*0x([0-9A-Fa-f]+)\s+(.+)$", line)
            if match:
                instructions.append((int(match.group(1), 16), match.group(2)))
        flush_method()

    manifest_hash = manifest.hexdigest()
    if manifest_hash != ASSEMBLY_ISIL_MANIFEST_SHA256:
        raise ValueError(f"Assembly-CSharp ISIL .txt manifest changed: {manifest_hash}")
    if len(calls) != 477:
        raise ValueError(f"generic List<T>.Add direct-call count changed: {len(calls)}")
    expected_queue_flows = {
        ("root.txt", "System.Void ctoday()", "0x00BCFF88", "0x00BCFFE0"),
        ("root.txt", "System.Void addevent(System.String[] temp)", "0x00BD593C", "0x00BD595C"),
    }
    observed_queue_flows = {
        (row["file"], row["method"], row["field_load"], row["add_call"])
        for row in receiver_flows
        if row["file"] == "root.txt" and row["method"] in {
            "System.Void ctoday()", "System.Void addevent(System.String[] temp)"
        }
    }
    if observed_queue_flows != expected_queue_flows:
        raise ValueError(f"root.events +0xD0 List.Add receiver flows changed: {sorted(observed_queue_flows)}")
    return {
        "generic_list_add_entry": f"0x{ROOT_GENERIC_LIST_ADD_ENTRY:08X}",
        "scan_scope": "all direct B/BL references to the shared generic List<T>.Add implementation in the hash-pinned 161-file Assembly-CSharp ISIL corpus; field-offset +0xD0 candidate flows are bounded to the preceding 24 instructions",
        "files_scanned": len(files),
        "source_manifest_sha256": manifest_hash,
        "direct_add_call_count": len(calls),
        "field_offset_d0_load_count": len(field_refs),
        "field_offset_d0_load_sites": field_refs,
        "nearby_field_loads_passed_as_add_list_receiver": receiver_flows,
        "root_events_direct_append_paths": [
            row for row in receiver_flows
            if (row["file"], row["method"], row["field_load"], row["add_call"]) in expected_queue_flows
        ],
        "scope_note": "The corpus scan found two root.events +0xD0 values passed directly as the List<T>.Add receiver: root.addevent and root.ctoday. Other +0xD0 references belong to distinct object bases or reads; this bounded register-flow inventory does not exclude indirect, reflective, or serialized queue mutation.",
    }


def stack_local_reaching_definition_census(method_body_text: str, use_address: int, offset: int) -> dict:
    """Find nearby CFG reaching stores to one direct SP-relative Int32 local."""
    instruction_pattern = re.compile(r"^\s*0x([0-9A-Fa-f]+)\s+(.+)$")
    branch_pattern = re.compile(
        r"^(B(?:\.[A-Z]+)?|CBZ|CBNZ|TBZ|TBNZ)\b.*?(0x[0-9A-Fa-f]+)$", re.I
    )
    store_pattern = re.compile(
        rf"\b(?:STR|STUR)\s+W\d+,\s*\[X31\s*\+\s*0x{offset:X}\]", re.I
    )
    instructions = []
    for line in method_body_text.splitlines():
        match = instruction_pattern.match(line)
        if match:
            instructions.append((int(match.group(1), 16), match.group(2)))
    by_address = {address: index for index, (address, _) in enumerate(instructions)}
    if use_address not in by_address or not instructions:
        raise ValueError(f"stack local use {use_address:#x} is missing from the method body")
    block_starts = {instructions[0][0], use_address}
    for index, (address, text) in enumerate(instructions):
        branch = branch_pattern.match(text.strip())
        is_return = bool(re.match(r"^(RET|BR)\b", text.strip()))
        if branch:
            target = int(branch.group(2), 16)
            if target in by_address:
                block_starts.add(target)
            if index + 1 < len(instructions):
                block_starts.add(instructions[index + 1][0])
        elif is_return and index + 1 < len(instructions):
            block_starts.add(instructions[index + 1][0])

    ordered_starts = sorted(block_starts)
    address_to_block = {address: index for index, address in enumerate(ordered_starts)}
    blocks = []
    for index, start in enumerate(ordered_starts):
        lo = by_address[start]
        hi = by_address[ordered_starts[index + 1]] if index + 1 < len(ordered_starts) else len(instructions)
        blocks.append(instructions[lo:hi])
    predecessors = [set() for _ in blocks]
    successors = [set() for _ in blocks]
    for block_index, block in enumerate(blocks):
        _, tail = block[-1]
        branch = branch_pattern.match(tail.strip())
        if branch:
            mnemonic = branch.group(1).upper()
            target = int(branch.group(2), 16)
            target_block = address_to_block.get(target)
            if target_block is not None:
                successors[block_index].add(target_block)
            if mnemonic != "B" and block_index + 1 < len(blocks):
                successors[block_index].add(block_index + 1)
        elif not re.match(r"^(RET|BR)\b", tail.strip()) and block_index + 1 < len(blocks):
            successors[block_index].add(block_index + 1)
    for block_index, outgoing in enumerate(successors):
        for target_block in outgoing:
            predecessors[target_block].add(block_index)

    use_block = address_to_block[use_address]
    initial = list(predecessors[use_block])
    visited = set()
    definitions = []
    while initial:
        block_index = initial.pop()
        if block_index in visited:
            continue
        visited.add(block_index)
        matches = [item for item in blocks[block_index] if store_pattern.search(item[1])]
        if matches:
            definitions.extend(matches)
        else:
            initial.extend(predecessors[block_index])
    unique = sorted(set(definitions))
    return {
        "use_address": f"0x{use_address:08X}",
        "stack_offset": f"0x{offset:X}",
        "cfg_block_count": len(blocks),
        "predecessor_blocks_visited": len(visited),
        "direct_store_reaching_definition_candidates": [
            {"address": f"0x{address:08X}", "instruction": text.strip()}
            for address, text in unique
        ],
        "scope_note": "Computed from direct conditional/unconditional branches and direct STR/STUR Wn to [SP+offset] in the hash-pinned method body. Register aliases, pointer-based stores, indirect branches, and semantic path conditions are not resolved.",
    }


def unconditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = instruction_word(binary, segments, pc)
    if word & 0xFC000000 != 0x14000000:
        raise ValueError(f"expected B at {pc:#x}; got {word:#010x}")
    immediate = word & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return pc + (immediate << 2)


def conditional_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = instruction_word(binary, segments, pc)
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"expected B.cond at {pc:#x}; got {word:#010x}")
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return pc + (immediate << 2)


def main() -> None:
    binary = UNITY.read_bytes()
    binary_hash = hashlib.sha256(binary).hexdigest()
    if binary_hash != EXPECTED_UNITY_SHA256:
        raise ValueError(f"UnityFramework hash changed: {binary_hash}")
    dump = PERSON_DUMP.read_bytes()
    dump_hash = hashlib.sha256(dump).hexdigest()
    if dump_hash != PERSON_DUMP_SHA256:
        raise ValueError(f"Cpp2IL person.txt hash changed: {dump_hash}")
    root_dump = ROOT_DUMP.read_bytes()
    root_dump_hash = hashlib.sha256(root_dump).hexdigest()
    if root_dump_hash != ROOT_DUMP_SHA256:
        raise ValueError(f"Cpp2IL root.txt hash changed: {root_dump_hash}")
    equip_dump = EQUIP_DUMP.read_bytes()
    equip_dump_hash = hashlib.sha256(equip_dump).hexdigest()
    if equip_dump_hash != EQUIP_DUMP_SHA256:
        raise ValueError(f"Cpp2IL equip.txt hash changed: {equip_dump_hash}")
    equip_fields_dump = EQUIP_FIELDS.read_bytes()
    equip_fields_hash = hashlib.sha256(equip_fields_dump).hexdigest()
    if equip_fields_hash != EQUIP_FIELDS_SHA256:
        raise ValueError(f"Cpp2IL equip.cs hash changed: {equip_fields_hash}")
    equip_fields_listing = equip_fields_dump.decode("utf-8")
    equipment_field_declarations = {
        "onchange": "public bool onchange; //Field offset: 0x28",
        "soulb": "public bool soulb; //Field offset: 0x29",
        "type": "public int type; //Field offset: 0x2C",
        "type1": "public int type1; //Field offset: 0x30",
        "tempcan": "public bool tempcan; //Field offset: 0x34",
        "_owner": "public int _owner; //Field offset: 0x38",
        "maker": "public int maker; //Field offset: 0x3C",
        "mar": "public bool mar; //Field offset: 0x40",
        "_name": "public string _name; //Field offset: 0x48",
        "level": "public int level; //Field offset: 0x50",
        "soul": "public int soul; //Field offset: 0x54",
        "soulname": "public string soulname; //Field offset: 0x58",
        "facekey": "public List<String> facekey; //Field offset: 0x60",
        "facevalue": "public List<Int32> facevalue; //Field offset: 0x68",
    }
    if any(declaration not in equip_fields_listing for declaration in equipment_field_declarations.values()):
        raise ValueError("Cpp2IL equip serializable field type or offset changed")
    myobj_fields_dump = MYOBJ_FIELDS.read_bytes()
    myobj_fields_hash = hashlib.sha256(myobj_fields_dump).hexdigest()
    if myobj_fields_hash != MYOBJ_FIELDS_SHA256:
        raise ValueError(f"Cpp2IL myobj.cs hash changed: {myobj_fields_hash}")
    myobj_fields_listing = myobj_fields_dump.decode("utf-8")
    if "public class equip : myobj" not in equip_fields_listing or "public int id; //Field offset: 0x10" not in myobj_fields_listing:
        raise ValueError("equip inheritance or myobj.id field layout changed")
    int32_dump = INT32_DUMP.read_bytes()
    int32_dump_hash = hashlib.sha256(int32_dump).hexdigest()
    if int32_dump_hash != INT32_DUMP_SHA256:
        raise ValueError(f"Cpp2IL Int32.txt hash changed: {int32_dump_hash}")
    person_fields_dump = PERSON_FIELDS_SOURCE.read_bytes()
    person_fields_hash = hashlib.sha256(person_fields_dump).hexdigest()
    if person_fields_hash != PERSON_FIELDS_SOURCE_SHA256:
        raise ValueError(f"Cpp2IL person.cs hash changed: {person_fields_hash}")
    person_fields_listing = person_fields_dump.decode("utf-8")
    if ("public int id; //Field offset: 0x28" not in person_fields_listing
            or "public int _pet; //Field offset: 0xDC" not in person_fields_listing):
        raise ValueError("Cpp2IL person.id or person._pet field layout changed")
    transform_dump = TRANSFORM_DUMP.read_bytes()
    transform_dump_hash = hashlib.sha256(transform_dump).hexdigest()
    if transform_dump_hash != TRANSFORM_DUMP_SHA256:
        raise ValueError(f"Cpp2IL Transform.txt hash changed: {transform_dump_hash}")
    component_dump = COMPONENT_DUMP.read_bytes()
    component_dump_hash = hashlib.sha256(component_dump).hexdigest()
    if component_dump_hash != COMPONENT_DUMP_SHA256:
        raise ValueError(f"Cpp2IL Component.txt hash changed: {component_dump_hash}")
    random_dump = RANDOM_DUMP.read_bytes()
    random_dump_hash = hashlib.sha256(random_dump).hexdigest()
    if random_dump_hash != RANDOM_DUMP_SHA256:
        raise ValueError(f"Cpp2IL Random.txt hash changed: {random_dump_hash}")
    static_data_bytes = STATIC_GAME_DATA.read_bytes()
    static_data_hash = hashlib.sha256(static_data_bytes).hexdigest()
    if static_data_hash != STATIC_GAME_DATA_SHA256:
        raise ValueError(f"recovered static game data hash changed: {static_data_hash}")
    resource_export_bytes = RESOURCE_EXPORT.read_bytes()
    resource_export_hash = hashlib.sha256(resource_export_bytes).hexdigest()
    if resource_export_hash != RESOURCE_EXPORT_SHA256:
        raise ValueError(f"resource export hash changed: {resource_export_hash}")
    generic_list_dump = GENERIC_LIST_DUMP.read_bytes()
    generic_list_dump_hash = hashlib.sha256(generic_list_dump).hexdigest()
    if generic_list_dump_hash != GENERIC_LIST_DUMP_SHA256:
        raise ValueError(f"Cpp2IL generic List<T>.txt hash changed: {generic_list_dump_hash}")
    generic_list_listing = generic_list_dump.decode("utf-8")
    generic_list_default_ctor_body = method_body(generic_list_listing, "System.Void .ctor()")
    generic_list_remove_at_body = method_body(generic_list_listing, "System.Void RemoveAt(System.Int32 index)")
    require_instruction(generic_list_remove_at_body, 0x00D04938, "STP")
    dns_fields = DNS_FIELDS.read_bytes()
    dns_fields_hash = hashlib.sha256(dns_fields).hexdigest()
    if dns_fields_hash != DNS_FIELDS_SHA256:
        raise ValueError(f"Cpp2IL dns.cs hash changed: {dns_fields_hash}")
    dns_fields_listing = dns_fields.decode("utf-8")
    persons_declaration = "public static Dictionary<Int32, person> persons; //Field offset: 0x30"
    persons0_declaration = "public static Dictionary<Int32, person> persons0; //Field offset: 0x38"
    if persons_declaration not in dns_fields_listing or persons0_declaration not in dns_fields_listing:
        raise ValueError("dns.persons/persons0 static field layout changed")
    dns_dump = DNS_DUMP.read_bytes()
    dns_dump_hash = hashlib.sha256(dns_dump).hexdigest()
    if dns_dump_hash != DNS_DUMP_SHA256:
        raise ValueError(f"Cpp2IL dns.txt hash changed: {dns_dump_hash}")
    oldsave_dump = LOADOLDSAVE_DUMP.read_bytes()
    oldsave_dump_hash = hashlib.sha256(oldsave_dump).hexdigest()
    if oldsave_dump_hash != LOADOLDSAVE_DUMP_SHA256:
        raise ValueError(f"Cpp2IL old-save coroutine hash changed: {oldsave_dump_hash}")
    dictionary_dump = DICTIONARY_DUMP.read_bytes()
    dictionary_dump_hash = hashlib.sha256(dictionary_dump).hexdigest()
    if dictionary_dump_hash != DICTIONARY_DUMP_SHA256:
        raise ValueError(f"Cpp2IL Dictionary<T,T>.txt hash changed: {dictionary_dump_hash}")
    keyvaluepair_dump = KEYVALUEPAIR_DUMP.read_bytes()
    keyvaluepair_dump_hash = hashlib.sha256(keyvaluepair_dump).hexdigest()
    if keyvaluepair_dump_hash != KEYVALUEPAIR_DUMP_SHA256:
        raise ValueError(f"Cpp2IL KeyValuePair<T,T>.txt hash changed: {keyvaluepair_dump_hash}")
    type_inventory_bytes = TYPE_INVENTORY.read_bytes()
    type_inventory_hash = hashlib.sha256(type_inventory_bytes).hexdigest()
    if type_inventory_hash != TYPE_INVENTORY_SHA256:
        raise ValueError(f"IL2CPP game-type inventory hash changed: {type_inventory_hash}")
    type_inventory = json.loads(type_inventory_bytes)
    metadata = METADATA.read_bytes()
    metadata_hash = hashlib.sha256(metadata).hexdigest()
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError(f"global-metadata.dat hash changed: {metadata_hash}")
    static_data = json.loads(static_data_bytes)
    resource_export = json.loads(resource_export_bytes)
    recruitment_resource_keys = (
        "eventt1640", "eventt1641", "eventt1642", "eventt1650", "eventt1651",
        "eventt1660", "eventt1661", "eventt1670", "eventt1671", "eventt1672",
    )
    recruitment_resource_text = {key: resource_export.get(key) for key in recruitment_resource_keys}
    expected_recruitment_resource_text = {
        "eventt1640": "帶回了一名叫做",
        "eventt1641": "的年輕人，其全家都為魔修",
        "eventt1642": "所殺，他欲拜入宗門，學習功法，報仇雪恨，是否同意？",
        "eventt1650": "拜入",
        "eventt1651": "門下",
        "eventt1660": "欲拜入",
        "eventt1661": "門下，被掌門趕走了",
        "eventt1670": "歲，全家為魔修",
        "eventt1671": "所殺，為學藝報仇拜入",
        "eventt1672": "門下",
    }
    if recruitment_resource_text != expected_recruitment_resource_text:
        raise ValueError(f"recruitment resource strings changed: {recruitment_resource_text}")
    if static_data.get("target", {}).get("unityframework_sha256") != binary_hash:
        raise ValueError("recovered static game data targets a different UnityFramework")
    apprentice_rows = [
        row for row in static_data.get("named_direct_dns_fields", [])
        if row.get("name") == "apprentice"
    ]
    if len(apprentice_rows) != 1:
        raise ValueError(f"expected one direct dns.apprentice field row, found {len(apprentice_rows)}")
    apprentice_row = apprentice_rows[0]
    apprentice_values = apprentice_row.get("typed_values")
    if apprentice_row.get("declared_type") != "Int32[]" or apprentice_row.get("native_field_offset") != "0x278":
        raise ValueError("dns.apprentice field type or native offset changed")
    if apprentice_values != list(range(10)) + [9] or apprentice_row.get("native_array_length") != 11:
        raise ValueError(f"dns.apprentice limit table changed: {apprentice_values}")
    if apprentice_row.get("field_rva_sha256") != "75be9a630f6d4877a7882aaa5de079889f43d9ae4174910ff6120c81f31d2e47":
        raise ValueError("dns.apprentice FieldRVA hash changed")
    segments = macho_segments(binary)
    population_typeinfo_storage = add_target(
        binary, 0x00B0CDE4, 25, adrp_target(binary, 0x00B0CDE0, 25)
    )
    population_typeinfo = resolve_type_info(
        binary, metadata, segments, type_inventory, population_typeinfo_storage
    )
    if population_typeinfo_storage != 0x1E3ACB0 or population_typeinfo.get("class_name") != "dns":
        raise ValueError(f"person.adday population collection type changed: {population_typeinfo}")
    dns_typeinfo_paths = {
        "root.creatperson": add_target(
            binary, 0x00B55B3C, 26, adrp_target(binary, 0x00B55B38, 26)
        ),
        "dns..cctor": add_target(
            binary, 0x00B2DD58, 20, adrp_target(binary, 0x00B2DD54, 20)
        ),
        "root.varinit": add_target(
            binary, 0x00B4EFEC, 22, adrp_target(binary, 0x00B4EFE8, 22)
        ),
        "root.loadoldsave": add_target(
            binary, 0x00C093E8, 28, adrp_target(binary, 0x00C093E4, 28)
        ),
    }
    registry_typeinfo = {
        name: resolve_type_info(binary, metadata, segments, type_inventory, storage)
        for name, storage in dns_typeinfo_paths.items()
    }
    if any(row.get("class_name") != "dns" for row in registry_typeinfo.values()):
        raise ValueError(f"a collection lifecycle path no longer resolves to dns: {registry_typeinfo}")
    if any(row.get("usage_global") != "0x1e3acb0" for row in registry_typeinfo.values()):
        raise ValueError(f"dns collection lifecycle paths resolve to different TypeInfo globals: {registry_typeinfo}")
    listing = dump.decode("utf-8")
    root_listing = root_dump.decode("utf-8")
    dayevent_dispatch_census = dayevent_callsite_census(binary, segments)
    dayevent_queue_key_dispatch = dayevent_queue_key_census(binary, metadata, segments, root_listing)
    root_addevent_dispatch_census = root_addevent_callsite_census(binary, segments)
    generic_list_add_census = generic_list_add_field_offset_census(binary, segments)
    master_death_report_raw = NATIVE_MASTER_DEATH_REPORT.read_bytes()
    master_death_report_hash = hashlib.sha256(master_death_report_raw).hexdigest()
    master_death_report = json.loads(master_death_report_raw)
    master_death_queue = master_death_report.get("event_queue_producers", {})
    job1dead_writer = master_death_queue.get("job1dead_sentinel", {})
    if (master_death_report.get("status") != "PASS_HASH_PINNED_STATIC_RECOVERY"
            or master_death_report.get("target", {}).get("unityframework_sha256") != binary_hash
            or master_death_report.get("source_hashes", {}).get("root_isil") != root_dump_hash
            or master_death_report.get("source_hashes", {}).get("person_isil") != dump_hash
            or master_death_report.get("source_hashes", {}).get("global_metadata") != metadata_hash
            or master_death_queue.get("queue_field") != "root.events: List<String[]> at +0xD0"
            or job1dead_writer.get("producer_method") != "root.ctoday()"
            or job1dead_writer.get("append_call") != "0x00BCFFE0 -> List<String[]>.Add"
            or job1dead_writer.get("string_reference", {}).get("literal") != "job1dead"):
        raise ValueError("independent root.ctoday direct queue-writer evidence changed or targets a different build")
    direct_queue_writer_evidence = {
        "source_report": "research/evidence/native-sect-master-death-analysis.json",
        "source_report_sha256": master_death_report_hash,
        "queue_field": master_death_queue["queue_field"],
        "producer_method": job1dead_writer["producer_method"],
        "record": job1dead_writer["record"],
        "append_call": job1dead_writer["append_call"],
        "conditions": job1dead_writer["conditions"],
        "string_literal": job1dead_writer["string_reference"]["literal"],
        "scope_note": "This verified root.ctoday List<String[]>.Add path bypasses root.addevent. The complete pinned ISIL corpus also records 477 direct calls to the shared List<T>.Add body and only two nearby root.events +0xD0 receiver flows (ctoday and addevent); indirect, reflective, or serialized mutation remains outside that census.",
    }
    report_key_rows = master_death_queue.get("direct_addevent_event_keys", [])
    report_key_map = {
        int(row["address"], 16): (row["literal"], row["literal_index"])
        for row in report_key_rows
    }
    if report_key_map != ROOT_ADDEVENT_QUEUE_KEYS or len(report_key_rows) != len(ROOT_ADDEVENT_QUEUE_KEYS):
        raise ValueError(f"direct root.addevent key map changed: {report_key_rows}")
    dispatched_literal_indices = {
        item["key"]: item["metadata_string_literal_index"]
        for item in dayevent_queue_key_dispatch["keys"]
    }
    if any(dispatched_literal_indices.get(key) != literal_index
           for key, literal_index in ROOT_ADDEVENT_QUEUE_KEYS.values()):
        raise ValueError("root.addevent producer keys do not bind to root.dayevent dispatch StringLiterals")
    identified_producer_keys = {key for key, _ in ROOT_ADDEVENT_QUEUE_KEYS.values()} | {"job1dead"}
    dispatch_keys_without_identified_writer = [
        item["key"] for item in dayevent_queue_key_dispatch["keys"]
        if item["key"] not in identified_producer_keys
    ]
    queue_producer_key_map = {
        "direct_root_addevent_key_count": len(report_key_rows),
        "direct_root_addevent_keys": [
            {"callsite": f"0x{address:08X}", "key": key, "metadata_string_literal_index": index}
            for address, (key, index) in sorted(ROOT_ADDEVENT_QUEUE_KEYS.items())
        ],
        "direct_root_ctoday_writer": {
            "method": direct_queue_writer_evidence["producer_method"],
            "key": direct_queue_writer_evidence["string_literal"],
            "append_call": direct_queue_writer_evidence["append_call"],
        },
        "dispatch_keys_without_identified_writer": dispatch_keys_without_identified_writer,
        "scope_note": "Producer keys above cover the nine direct root.addevent calls and root.ctoday. The 161-file hash-pinned direct List<T>.Add corpus census found only these two root.events +0xD0 receiver flows; gameend has no producer in the identified paths. Indirect, reflective, or serialized mutation remains outside the direct-call census.",
    }
    equip_listing = equip_dump.decode("utf-8")
    dns_listing = dns_dump.decode("utf-8")
    oldsave_listing = oldsave_dump.decode("utf-8")
    dictionary_listing = dictionary_dump.decode("utf-8")
    keyvaluepair_listing = keyvaluepair_dump.decode("utf-8")
    keyvaluepair_key_body = method_body(keyvaluepair_listing, "TKey get_Key()")
    keyvaluepair_value_body = method_body(keyvaluepair_listing, "TValue get_Value()")
    if not keyvaluepair_key_body.startswith("Method: TKey get_Key()") or not keyvaluepair_value_body.startswith("Method: TValue get_Value()"):
        raise ValueError("Cpp2IL KeyValuePair accessor signatures changed")
    body = method_body(listing, "System.Void addday()")
    apprenticescount_body = method_body(listing, "System.Int32 apprenticescount()")
    root_addevent_body = method_body(root_listing, "System.Void addevent(System.String[] temp)")
    root_dayevent_body = method_body(root_listing, "System.Void dayevent()")
    root_doevent_body = method_body(root_listing, "System.Void doevent(System.Int32[] temp)")
    root_mainloop_body = method_body(root_listing, "System.Void mainloop0()")
    root_ctoday_body = method_body(root_listing, "System.Void ctoday()")
    root_checklive_body = method_body(root_listing, "System.Boolean checklive(System.Int32 p0n)")
    root_checkrela_body = method_body(root_listing, "System.Boolean checkrela(System.Int32 p0n, System.Int32 p1n, System.Int32 type = 0)")
    root_getpe_body = method_body(root_listing, "System.Collections.Generic.List`1<System.Int32> getpe(System.Int32 p0n)")
    person_fallin_body = method_body(listing, "System.Void fallin(person p0)")
    require_instruction(root_checklive_body, 0x00B727B0, "SUB X31, X31, 0x30")
    require_instruction(root_checkrela_body, 0x00B72904, "SUB X31, X31, 0x50")
    checkrela_type2_instructions = {
        "same_id_compare": require_instruction(root_checkrela_body, 0x00B7297C, "CMP W22, W19"),
        "same_id_true_branch": require_instruction(root_checkrela_body, 0x00B72980, "B.EQ 0xB72B34"),
        "master_check_minimum_type": require_instruction(root_checkrela_body, 0x00B729F0, "CMP W21, 0x1"),
        "master_check_skipped_below_type_one": require_instruction(root_checkrela_body, 0x00B729F4, "B.LT 0xB72A30"),
        "candidate_master_field": require_instruction(root_checkrela_body, 0x00B72A00, "LDR W9, [X8 + 0x98]"),
        "candidate_master_source_compare": require_instruction(root_checkrela_body, 0x00B72A04, "CMP W9, W22"),
        "candidate_master_source_true_branch": require_instruction(root_checkrela_body, 0x00B72A08, "B.EQ 0xB72B34"),
        "source_master_field": require_instruction(root_checkrela_body, 0x00B72A10, "LDR W9, [X23 + 0x98]"),
        "source_master_candidate_compare": require_instruction(root_checkrela_body, 0x00B72A14, "CMP W9, W19"),
        "source_master_candidate_true_branch": require_instruction(root_checkrela_body, 0x00B72A18, "B.EQ 0xB72B34"),
        "type_one_boundary": require_instruction(root_checkrela_body, 0x00B72A1C, "CMP W21, 0x1"),
        "type_one_skips_partner_check": require_instruction(root_checkrela_body, 0x00B72A20, "B.EQ 0xB72A30"),
        "partner_field": require_instruction(root_checkrela_body, 0x00B72A24, "LDR W8, [X8 + 0xA4]"),
        "candidate_partner_source_compare": require_instruction(root_checkrela_body, 0x00B72A28, "CMP W8, W22"),
        "candidate_partner_source_true_branch": require_instruction(root_checkrela_body, 0x00B72A2C, "B.EQ 0xB72B34"),
        "first_getpe_call": require_instruction(root_checkrela_body, 0x00B72A38, "BL 0xBD9E54"),
        "second_getpe_call": require_instruction(root_checkrela_body, 0x00B72A64, "BL 0xBD9E54"),
        "first_getpe_count": require_instruction(root_checkrela_body, 0x00B72A80, "LDR W9, [X21 + 0x18]"),
        "second_getpe_count": require_instruction(root_checkrela_body, 0x00B72A8C, "LDR W8, [X20 + 0x18]"),
        "first_list_item": require_instruction(root_checkrela_body, 0x00B72AEC, "BL 0xD0192C"),
        "second_list_item": require_instruction(root_checkrela_body, 0x00B72B04, "BL 0xD0192C"),
        "list_item_compare": require_instruction(root_checkrela_body, 0x00B72B0C, "CMP W24, W8"),
        "ignore_minus_one_member": require_instruction(root_checkrela_body, 0x00B72B2C, "ADDS W31, W8, 0x1"),
        "shared_member_true_return": require_instruction(root_checkrela_body, 0x00B72B34, "MOVZ W0, 0x1"),
        "no_shared_member_false_return": require_instruction(root_checkrela_body, 0x00B72B50, "MOVZ W0, 0x0"),
    }
    require_instruction(root_getpe_body, 0x00BD9E54, "SUB X31, X31, 0x50")
    root_getpe_instructions = {
        "minus_one_input_check": require_instruction(root_getpe_body, 0x00BD9ED0, "ADDS W31, W20, 0x1"),
        "minus_one_returns_null": require_instruction(root_getpe_body, 0x00BD9ED4, "B.EQ 0xBDA234"),
        "direct_father_field": require_instruction(root_getpe_body, 0x00BD9F54, "LDR W8, [X8 + 0x9C]"),
        "direct_father_list_add": require_instruction(root_getpe_body, 0x00BD9F68, "BL 0xB29F14"),
        "direct_mother_field": require_instruction(root_getpe_body, 0x00BD9F98, "LDR W8, [X8 + 0xA0]"),
        "direct_mother_list_add": require_instruction(root_getpe_body, 0x00BD9FAC, "BL 0xB29F14"),
        "paternal_recursion_skips_negative_id": require_instruction(root_getpe_body, 0x00BD9FE0, "TBNZ X8, 0x1F, 0xBDA0E8"),
        "paternal_parent_record_required": require_instruction(root_getpe_body, 0x00BDA044, "CBZ X8, 0xBDA254"),
        "paternal_age_compare": require_instruction(root_getpe_body, 0x00BDA07C, "CMP W22, W8"),
        "paternal_recursion_skips_parent_not_older": require_instruction(root_getpe_body, 0x00BDA080, "B.LE 0xBDA0E8"),
        "paternal_recursive_call": require_instruction(root_getpe_body, 0x00BDA0C8, "BL 0xBD9E54"),
        "paternal_lineage_add_range": require_instruction(root_getpe_body, 0x00BDA0E4, "BL 0xD02494"),
        "maternal_recursion_skips_negative_id": require_instruction(root_getpe_body, 0x00BDA128, "TBNZ X8, 0x1F, 0xBDA238"),
        "maternal_parent_record_required": require_instruction(root_getpe_body, 0x00BDA18C, "CBZ X8, 0xBDA254"),
        "maternal_age_compare": require_instruction(root_getpe_body, 0x00BDA1C4, "CMP W22, W8"),
        "maternal_recursion_skips_parent_not_older": require_instruction(root_getpe_body, 0x00BDA1C8, "B.LE 0xBDA238"),
        "maternal_recursive_call": require_instruction(root_getpe_body, 0x00BDA210, "BL 0xBD9E54"),
        "maternal_lineage_add_range": require_instruction(root_getpe_body, 0x00BDA22C, "BL 0xD02494"),
        "null_result": require_instruction(root_getpe_body, 0x00BDA234, "MOVZ X21, 0x0"),
        "missing_record_exception_path": require_instruction(root_getpe_body, 0x00BDA254, "BL 0xA54B98"),
    }
    root_getpe_semantics = {
        "input_minus_one": "Returns null for input id -1.",
        "direct_members": "Creates List<Int32> and adds the person's stored father (+0x9C) and mother (+0xA0) IDs directly, including stored -1 sentinels.",
        "recursive_members": "For each nonnegative parent ID, resolves the parent record and recursively appends that parent's getpe list only when parent age (+0x6C) is strictly greater than the child's age; a missing parent record reaches the native exception path.",
        "ancestry_result": "The result is the recorded parent/ancestor ID list; no self ID is added. root.checkrela ignores -1 when comparing the two lists.",
        "field_layout_source": {
            "path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs",
            "sha256": person_fields_hash,
            "father": "public int father; //Field offset: 0x9C",
            "mother": "public int mother; //Field offset: 0xA0",
            "age": "public int _age; //Field offset: 0x6C",
        },
        "root_isil_source": {
            "path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
            "sha256": root_dump_hash,
            "method": "System.Collections.Generic.List`1<System.Int32> getpe(System.Int32 p0n)",
        },
        "pinned_instructions": root_getpe_instructions,
    }
    person_fallin_type0_consumer = {
        "method": "person.fallin(person p0)",
        "checkrela_mode": 0,
        "semantics": "person.fallin calls root.checkrela(sourceId,candidateId,0) and returns before its probability gate when the predicate is true.",
        "source": {
            "path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt",
            "sha256": dump_hash,
        },
        "pinned_instructions": {
            "type_zero_argument": require_instruction(person_fallin_body, 0x00B451DC, "MOVZ W3, 0x0"),
            "checkrela_call": require_instruction(person_fallin_body, 0x00B451E4, "BL 0xB72904"),
            "related_pair_returns_before_rng": require_instruction(person_fallin_body, 0x00B451E8, "TBNZ X0, 0x0, 0xB45288"),
            "rng_call_after_relation_gate": require_instruction(person_fallin_body, 0x00B45270, "BL 0x16E6848"),
        },
    }
    event81_checkrela_type2 = {
        "mode": 2,
        "predicate": "For type 2, returns true for identical IDs, a direct master link in either direction, candidate.partner == sourceId, or a shared non--1 father/mother ancestor ID in the two root.getpe(id) lists.",
        "event81_effect": "The candidate is skipped when this predicate is true, so event81 requires the type-2 predicate to be false.",
        "getpe_membership_semantics": root_getpe_semantics,
        "other_native_consumer": person_fallin_type0_consumer,
        "pinned_instructions": checkrela_type2_instructions,
        "getpe_entry": require_instruction(root_getpe_body, 0x00BD9E54, "SUB X31, X31, 0x50"),
    }
    dns_cctor_body = method_body(dns_listing, "System.Void .cctor()")
    root_creator_body = method_body(root_listing, "person creatperson(System.Int32 type, System.Int32 level)")
    person_setequip_body = method_body(listing, "System.Void setequip(System.Int32 type, System.Int32 id0)")
    root_varinit_body = method_body(root_listing, "System.Void varinit()")
    oldsave_move_next_body = method_body(oldsave_listing, "System.Boolean MoveNext()")
    dictionary_clear_body = method_body(dictionary_listing, "System.Void Clear()")
    dictionary_set_item_body = method_body(dictionary_listing, "System.Void set_Item(TKey key, TValue value)")
    dictionary_add_body = method_body(dictionary_listing, "System.Void Add(TKey key, TValue value)")
    require_instruction(dictionary_clear_body, 0x00CC0D74, "STP")
    require_instruction(dictionary_set_item_body, 0x00CC0444, "STP")
    require_instruction(dictionary_add_body, 0x00CC05A4, "STP")
    registry_bodies = {
        "dns..cctor": dns_cctor_body,
        "root.creatperson": root_creator_body,
        "root.varinit": root_varinit_body,
        "root.loadoldsave": oldsave_move_next_body,
        "root.ctoday": root_ctoday_body,
        "root.checklive": root_checklive_body,
    }
    registry_instructions = {}
    for address, expected_word in REGISTRY_INSTRUCTIONS.items():
        body_name = (
            "dns..cctor" if 0x00B2D000 <= address < 0x00B30000 else
            "root.creatperson" if 0x00B55000 <= address < 0x00B57000 else
            "root.varinit" if 0x00B4E000 <= address < 0x00B50000 else
            "root.ctoday" if 0x00BCDC00 <= address <= 0x00BCE9D0 else
            "root.checklive" if 0x00B72700 <= address <= 0x00B72910 else
            "root.loadoldsave"
        )
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(
                f"registry ARM64 word changed at {address:#x}: "
                f"{actual_word:#010x} != {expected_word:#010x}"
            )
        registry_instructions[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(registry_bodies[body_name], address, ""),
            "method": body_name,
        }
    registry_call_targets = {
        0x00B2DDA8: 0x00CBF3DC,  # first Dictionary constructor
        0x00B2DDD0: 0x00CBF3DC,  # second Dictionary constructor
        0x00BCE718: 0x00CC0D74,  # ctoday clears persons0 before rebuilding it
        0x00BCE764: 0x00CC1724,  # persons.GetEnumerator
        0x00BCE788: 0x00CD65B0,  # persons enumerator.MoveNext
        0x00BCE890: 0x00B727B0,  # root.checklive(key)
        0x00BCE9CC: 0x00CC05A4,  # persons0.Add(key, value)
        0x00B56308: 0x00CC0444,  # Dictionary.set_Item
        0x00B4F080: 0x00CC0D74,  # root.varinit clears persons
        0x00B4F098: 0x00CC0D74,  # root.varinit clears persons0
        0x00C09418: 0x00CC0D74,  # old-save load clears persons
        0x00C09430: 0x00CC0D74,  # old-save load clears persons0
    }
    for call_site, expected_target in registry_call_targets.items():
        actual_target = branch_target(binary, segments, call_site)
        if actual_target != expected_target:
            raise ValueError(
                f"registry call target changed at {call_site:#x}: "
                f"{actual_target:#x} != {expected_target:#x}"
            )
    ctoday_typeinfo_storage = add_target(
        binary, 0x00BCDC70, 24, adrp_target(binary, 0x00BCDC6C, 24)
    )
    registry_typeinfo["root.ctoday"] = resolve_type_info(
        binary, metadata, segments, type_inventory, ctoday_typeinfo_storage
    )
    if ctoday_typeinfo_storage != 0x1E3ACB0 or registry_typeinfo["root.ctoday"].get("class_name") != "dns":
        raise ValueError(f"root.ctoday collection TypeInfo changed: {registry_typeinfo['root.ctoday']}")
    checklive_expectations = [
        "0x00B72800 B.EQ 0xB728D8",
        "0x00B72844 CBZ W0, 0xB728DC",
        "0x00B7288C LDRB W8, [X19 + 0x68]",
        "0x00B728A4 BL 0xB3F0C0",
        "0x00B728A8 LDRB W8, [X19 + 0x78]",
        "0x00B728B0 LDRB W8, [X19 + 0x60]",
        "0x00B728BC LDRB W8, [X19 + 0x136]",
        "0x00B728C4 LDRB W8, [X19 + 0x13C]",
        "0x00B728CC LDRB W8, [X19 + 0x158]",
        "0x00B728D4 B.NE 0xB728EC",
    ]
    for expected in checklive_expectations:
        if expected not in root_checklive_body:
            raise ValueError(f"root.checklive eligibility anchor missing: {expected}")
    if branch_target(binary, segments, 0x00BCD284) != 0x00BCD9CC:
        raise ValueError("root.mainloop0 no longer calls root.ctoday at 0x00BCD284")
    mainloop_population_schedule = {
        f"0x{address:08X}": {
            "raw_arm64_word": f"0x{instruction_word(binary, segments, address):08X}",
            "isil": require_instruction(root_mainloop_body, address, "BL"),
            "call_target": f"0x{branch_target(binary, segments, address):08X}",
        }
        for address, expected_word in MAINLOOP_POPULATION_INSTRUCTIONS.items()
    }
    for address, expected_word in MAINLOOP_POPULATION_INSTRUCTIONS.items():
        if instruction_word(binary, segments, address) != expected_word:
            raise ValueError(f"mainloop population instruction changed at {address:#x}")
        registry_instructions[f"0x{call_site:08X}"]["call_target"] = f"0x{actual_target:08X}"
    transform_find_body = method_body(transform_dump.decode("utf-8"), "UnityEngine.Transform Find(System.String n)")
    component_transform_body = method_body(component_dump.decode("utf-8"), "UnityEngine.Transform get_transform()")
    random_value_body = method_body(random_dump.decode("utf-8"), "System.Single get_value()")
    person_getfami_body = method_body(listing, "System.Int32 get_fami()")
    person_getlive_body = method_body(listing, "System.Boolean get_live()")
    person_getlevell_body = method_body(listing, "System.Int32 get_level_l()")
    person_addtag_body = method_body(listing, "System.Void addtag(System.Int32 n)")
    ui_path_bodies = {
        name: method_body(root_listing, site["signature"])
        for name, site in UI_PATH_FIND_SITES.items()
    }
    int32_tostring_body = method_body(int32_dump.decode("utf-8"), "System.String ToString()")
    if not int32_tostring_body.startswith("Method: System.String ToString()\n\nDisassembly:\n\t0x00F5955C"):
        raise ValueError("Int32.ToString body no longer begins at the event payload conversion target")
    additional_direct_producer_payloads = {}
    producer_keys_by_call = {
        item["callsite"]: item["key"]
        for item in queue_producer_key_map["direct_root_addevent_keys"]
    }
    payload_specs = {
        "event113": {
            "append_call": 0x00B1E1A0,
            "instructions": {
                0x00B1E128: "MOVZ W1, 0x3",
                0x00B1E12C: "BL 0xA549C4",
                0x00B1E14C: "BL 0x9465BC",
                0x00B1E150: "ADD X0, X19, 0x28",
                0x00B1E158: "BL 0xF5955C",
                0x00B1E16C: "LDR W8, [X19 + 0xDC]",
                0x00B1E17C: "BL 0xF5955C",
                0x00B1E18C: "BL 0x9465BC",
                0x00B1E1A0: "BL 0xBD5900",
            },
            "elements": [
                {"index": 0, "value": "event113", "evidence": "literal at the direct root.addevent callsite, cross-bound to root.dayevent dispatcher"},
                {"index": 1, "value": "person.id.ToString()", "field_offset": "0x28", "evidence": "Int32.ToString at 0x00F5955C"},
                {"index": 2, "value": "person._pet.ToString()", "field_offset": "0xDC", "evidence": "Int32.ToString at 0x00F5955C"},
            ],
            "unresolved": [],
        },
        "event81": {
            "append_call": 0x00B21A34,
            "instructions": {
                0x00B219C4: "MOVZ W1, 0x3",
                0x00B219C8: "BL 0xA549C4",
                0x00B219E8: "BL 0x9465BC",
                0x00B219EC: "ADD X0, X19, 0x28",
                0x00B219F4: "BL 0xF5955C",
                0x00B21A08: "ADD X0, X31, 0x64",
                0x00B21A10: "BL 0xF5955C",
                0x00B21A20: "BL 0x9465BC",
                0x00B21A34: "BL 0xBD5900",
            },
            "elements": [
                {"index": 0, "value": "event81", "evidence": "literal at the direct root.addevent callsite, cross-bound to root.dayevent dispatcher"},
                {"index": 1, "value": "person.id.ToString()", "field_offset": "0x28", "evidence": "Int32.ToString at 0x00F5955C"},
                {"index": 2, "value": "current Int32 local at [SP+0x64].ToString()", "evidence": "Int32.ToString at 0x00F5955C", "value_origin": "unresolved"},
            ],
            "unresolved": ["The reaching definition and semantic role of the [SP+0x64] value are not established."],
        },
    }
    for event_key, spec in payload_specs.items():
        append_call = spec["append_call"]
        append_call_text = f"0x{append_call:08X}"
        if producer_keys_by_call.get(append_call_text) != event_key:
            raise ValueError(f"event {event_key} producer key map changed at {append_call_text}")
        pinned = {}
        for address, expected_instruction in spec["instructions"].items():
            observed_instruction = require_instruction(body, address, expected_instruction)
            pinned[f"0x{address:08X}"] = {
                "instruction": observed_instruction,
                "raw_arm64_word": f"0x{instruction_word(binary, segments, address):08X}",
            }
        additional_direct_producer_payloads[event_key] = {
            "producer_method": "person.addday()",
            "append_call": append_call_text,
            "array_type": "System.String[] (root.addevent parameter)",
            "array_length": 3,
            "elements": spec["elements"],
            "field_layout_source": {
                "path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs",
                "sha256": person_fields_hash,
                "person_id": "public int id; //Field offset: 0x28",
                "person_live": "public bool _live; //Field offset: 0x60",
                "person_age": "public int _age; //Field offset: 0x6C",
                "person_linggen": "public int _linggen; //Field offset: 0x80",
                "person_job": "public int _job; //Field offset: 0x90",
                "person_father": "public int father; //Field offset: 0x9C",
                "person_mother": "public int mother; //Field offset: 0xA0",
                "person_partner": "public int partner; //Field offset: 0xA4",
                "person_tags": "public List<Int32> tags; //Field offset: 0xC0",
                "person_level_l": "public int _level_l; //Field offset: 0xD8",
                "person_leave": "public bool _leave; //Field offset: 0x136",
                "person_onevent": "public bool onevent; //Field offset: 0x13C",
                "person_friends": "public List<Int32> friends; //Field offset: 0x140",
                "person_enemy": "public List<Int32> enemy; //Field offset: 0x150",
                "person_guest": "public bool _guest; //Field offset: 0x158",
                "person_pet": "public int _pet; //Field offset: 0xDC",
            },
            "int32_tostring_source": {
                "path": ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Int32.txt",
                "sha256": int32_dump_hash,
                "method_entry": "0x00F5955C",
            },
            "instruction_evidence": pinned,
            "unresolved": spec["unresolved"],
        }
    event81_stack_local_census = stack_local_reaching_definition_census(body, 0x00B21A08, 0x64)
    event81_definition_sites = {
        row["address"] for row in event81_stack_local_census["direct_store_reaching_definition_candidates"]
    }
    expected_event81_definition_sites = {"0x00B185AC", "0x00B188C8", "0x00B1BA6C"}
    if event81_definition_sites != expected_event81_definition_sites:
        raise ValueError(f"event81 stack-local reaching definitions changed: {sorted(event81_definition_sites)}")
    for address, expected_instruction in {
        0x00B185A8: "MOVN W8, 0x0",
        0x00B188C4: "BL 0x946724",
        0x00B1BA68: "LDR W8, [X20 + 0x28]",
        0x00B1BA58: "MOV X0, X20",
        0x00B1BA64: "BL 0xB3F4B0",
    }.items():
        require_instruction(body, address, expected_instruction)
    event81_key_getter_context = {
        "enumerator_current": require_instruction(body, 0x00B18654, "BL 0x9465E4"),
        "current_pair_spill": require_instruction(body, 0x00B18658, "STP X0, X1, [X31 + 0x50]"),
        "key_getter_call": require_instruction(body, 0x00B18680, "BL 0x946724"),
        "paired_value_getter_call": require_instruction(body, 0x00B186E4, "BL 0x946684"),
        "cpp2il_key_accessor": "TKey get_Key()",
        "cpp2il_value_accessor": "TValue get_Value()",
        "key_accessor_signature_entry": "0x00CF9A54",
        "value_accessor_signature_entry": "0x00CF9AEC",
        "interpretation": "In this addday dictionary-enumerator context, helper 0x00946724 returns the enumerated KeyValuePair key, an Int32 person ID.",
    }
    event81_scan_threshold_bits = 0x3FE6666666666666
    event81_scan_threshold = struct.unpack("<d", struct.pack("<Q", event81_scan_threshold_bits))[0]
    if event81_scan_threshold != 0.7:
        raise ValueError(f"event81 persons0 scan threshold changed: {event81_scan_threshold!r}")
    event81_preselector_rng_census = random_callsite_census(
        body, 0x00B0DDA4, 0x00B184D0, binary, segments
    )
    event81_candidate_search_instructions = {
        "adday_age_field": require_instruction(body, 0x00B0DB30, "LDR W8, [X19 + 0x6C]"),
        "adday_minimum_age_compare": require_instruction(body, 0x00B0DB34, "CMP W8, 0xF"),
        "adday_underage_returns": require_instruction(body, 0x00B0DB38, "B.LT 0xB0D37C"),
        "adday_onevent_field": require_instruction(body, 0x00B0DB3C, "LDRB W8, [X19 + 0x13C]"),
        "adday_onevent_returns": require_instruction(body, 0x00B0DB40, "TBNZ X8, 0x0, 0xB0D37C"),
        "adday_leave_field": require_instruction(body, 0x00B0DB44, "LDRB W8, [X19 + 0x136]"),
        "adday_leave_returns": require_instruction(body, 0x00B0DB48, "TBNZ X8, 0x0, 0xB0D37C"),
        "sentinel_default": require_instruction(body, 0x00B185A8, "MOVN W8, 0x0"),
        "random_value_call": require_instruction(body, 0x00B185B4, "BL 0x16E6848"),
        "scan_threshold_high_word": require_instruction(body, 0x00B185C0, "MOVK X8, 0x3FE60000"),
        "scan_threshold_immediate": require_instruction(body, 0x00B185BC, "ORR X8, X31, 0x6666666666666666"),
        "scan_threshold_to_fp": require_instruction(body, 0x00B185C4, "FMOV D1, X8"),
        "scan_threshold_compare": require_instruction(body, 0x00B185C8, "FCMP D0, D1"),
        "skip_scan_at_or_above_threshold": require_instruction(body, 0x00B185CC, "B.PL 0xB188E4"),
        "source_job_field": require_instruction(body, 0x00B0DB4C, "LDR W21, [X19 + 0x90]"),
        "source_job_mapper_call": require_instruction(body, 0x00B0DB68, "BL 0xB2C9C8"),
        "mapped_source_job_local": require_instruction(body, 0x00B0DB6C, "STUR W0, [X29 - 0xD8]"),
        "clear_source_enemy": require_instruction(body, 0x00B0DB78, "BL 0xB46958"),
        "clear_source_refriends": require_instruction(body, 0x00B0DB84, "BL 0xB46DA0"),
        "clear_source_friends": require_instruction(body, 0x00B0DB90, "BL 0xB46B6C"),
        "conditional_live_partner_prelude": require_instruction(body, 0x00B0DB98, "TBZ X8, 0x0, 0xB0DDA4"),
        "candidate_scan_source_partner_gate": require_instruction(body, 0x00B1855C, "B.NE 0xB1BC30"),
        "candidate_scan_source_tag_14_gate": require_instruction(body, 0x00B1857C, "TBNZ X0, 0x0, 0xB1BC30"),
        "candidate_scan_source_level_gate": require_instruction(body, 0x00B18588, "B.LT 0xB1BC30"),
        "candidate_scan_source_friends_count": require_instruction(body, 0x00B18594, "LDR W8, [X8 + 0x18]"),
        "candidate_scan_source_friends_empty": require_instruction(body, 0x00B18598, "CBNZ W8, 0xB1BC30"),
        "candidate_scan_source_minimum_age": require_instruction(body, 0x00B185A4, "B.LT 0xB1BC30"),
        "candidate_pool": require_instruction(body, 0x00B185E8, "LDR X0, [X8 + 0x38]"),
        "enumerator_move_next": require_instruction(body, 0x00B18644, "BL 0xCD65B0"),
        "enumerator_exhausted_path": require_instruction(body, 0x00B18648, "TBZ X0, 0x0, 0xB188CC"),
        "key_lookup_in_dns_persons": require_instruction(body, 0x00B1869C, "BL 0xCC027C"),
        "candidate_level": require_instruction(body, 0x00B186EC, "LDR W8, [X0 + 0xD8]"),
        "source_level": require_instruction(body, 0x00B186F0, "LDR W9, [X19 + 0xD8]"),
        "level_compare": require_instruction(body, 0x00B186F4, "CMP W8, W9"),
        "level_mismatch_skips": require_instruction(body, 0x00B186F8, "B.NE 0xB1863C"),
        "live_candidate_check": require_instruction(body, 0x00B186CC, "BL 0xB727B0"),
        "live_candidate_required": require_instruction(body, 0x00B186D0, "TBZ X0, 0x0, 0xB1863C"),
        "source_enemy_membership_check": require_instruction(body, 0x00B18720, "BL 0xD028EC"),
        "enemy_candidate_skips": require_instruction(body, 0x00B18724, "TBNZ X0, 0x0, 0xB1863C"),
        "relationship_predicate_type": require_instruction(body, 0x00B18764, "MOVZ W3, 0x2"),
        "relationship_predicate_call": require_instruction(body, 0x00B1876C, "BL 0xB72904"),
        "related_candidate_skips": require_instruction(body, 0x00B18770, "TBNZ X0, 0x0, 0xB1863C"),
        "candidate_master_field": require_instruction(body, 0x00B1878C, "LDR W8, [X0 + 0x98]"),
        "candidate_master_source_skips": require_instruction(body, 0x00B18798, "B.EQ 0xB1863C"),
        "source_master_candidate_skips": require_instruction(body, 0x00B187B0, "B.EQ 0xB1863C"),
        "candidate_friends_field": require_instruction(body, 0x00B187CC, "LDR X8, [X0 + 0x140]"),
        "candidate_friends_count": require_instruction(body, 0x00B187D4, "LDR W8, [X8 + 0x18]"),
        "candidate_friends_nonempty_skips": require_instruction(body, 0x00B187D8, "CBNZ W8, 0xB1863C"),
        "candidate_tag_10_contains": require_instruction(body, 0x00B1880C, "BL 0xD028EC"),
        "candidate_tag_10_skips": require_instruction(body, 0x00B18810, "TBNZ X0, 0x0, 0xB1863C"),
        "candidate_tag_14_contains": require_instruction(body, 0x00B18844, "BL 0xD028EC"),
        "candidate_tag_14_skips": require_instruction(body, 0x00B18848, "TBNZ X0, 0x0, 0xB1863C"),
        "candidate_sex_compare": require_instruction(body, 0x00B1886C, "CMP W20, W0"),
        "same_sex_candidate_skips": require_instruction(body, 0x00B18870, "B.EQ 0xB1863C"),
        "candidate_partner_field": require_instruction(body, 0x00B1888C, "LDR W8, [X0 + 0xA4]"),
        "partnered_candidate_skips": require_instruction(body, 0x00B18894, "B.NE 0xB1863C"),
        "candidate_age_field": require_instruction(body, 0x00B188B0, "LDR W8, [X0 + 0x6C]"),
        "underage_candidate_skips": require_instruction(body, 0x00B188B8, "B.LT 0xB1863C"),
        "store_selected_key": require_instruction(body, 0x00B188C8, "STR W0, [X31 + 0x64]"),
        "scan_disposal_marker": require_instruction(body, 0x00B188CC, "MOVZ W20, 0x181"),
        "scan_disposal_compare": require_instruction(body, 0x00B188D8, "CMP W20, 0x181"),
        "scan_result_joins_without_factory_fallback": require_instruction(body, 0x00B188DC, "B.EQ 0xB1BA9C"),
        "generated_branch_job_local_load": require_instruction(body, 0x00B188E4, "LDUR W8, [X29 - 0xD8]"),
        "generated_branch_job_or_2": require_instruction(body, 0x00B188E8, "ORR W8, W8, 0x2"),
        "generated_branch_job_compare_2": require_instruction(body, 0x00B188EC, "CMP W8, 0x2"),
        "generated_branch_rejects_other_job_classes": require_instruction(body, 0x00B188F0, "B.NE 0xB1BA9C"),
        "source_sex_getter": require_instruction(body, 0x00B188FC, "BL 0xB3EF28"),
        "source_sex_compare": require_instruction(body, 0x00B18900, "CMP W0, 0x3"),
        "opposite_sex_selection": require_instruction(body, 0x00B18908, "CINC W20, W8, EQ"),
        "factory_first_argument_opposite_sex": require_instruction(body, 0x00B18930, "MOV X1, X20"),
        "factory_second_argument_source_linggen": require_instruction(body, 0x00B1892C, "LDR W2, [X19 + 0x80]"),
        "created_person_factory": require_instruction(body, 0x00B18938, "BL 0xB55A30"),
        "created_person_receiver": require_instruction(body, 0x00B1893C, "MOV X20, X0"),
        "created_person_id_read": require_instruction(body, 0x00B1BA68, "LDR W8, [X20 + 0x28]"),
        "store_created_person_id": require_instruction(body, 0x00B1BA6C, "STR W8, [X31 + 0x64]"),
    }
    event81_append_instructions = {
        "candidate_id_required": require_instruction(body, 0x00B1BAA4, "B.EQ 0xB1BC30"),
        "source_father_field": require_instruction(body, 0x00B1BAA8, "LDR W8, [X19 + 0x9C]"),
        "father_match_compare": require_instruction(body, 0x00B1BB04, "CMP W8, W9"),
        "father_mismatch_skips_probability": require_instruction(body, 0x00B1BB08, "B.NE 0xB1BB28"),
        "father_probability_draw": require_instruction(body, 0x00B1BB10, "BL 0x16E6848"),
        "father_reject_threshold_low": require_instruction(body, 0x00B1BB14, "MOVZ W8, 0xCCCD"),
        "father_reject_threshold_high": require_instruction(body, 0x00B1BB18, "MOVK W8, 0x3F4C0000"),
        "father_shared_rejects_below_threshold": require_instruction(body, 0x00B1BB24, "B.MI 0xB1BC28"),
        "source_mother_field": require_instruction(body, 0x00B1BB34, "LDR W8, [X19 + 0xA0]"),
        "mother_match_compare": require_instruction(body, 0x00B1BB90, "CMP W8, W9"),
        "mother_mismatch_skips_probability": require_instruction(body, 0x00B1BB94, "B.NE 0xB1BBB4"),
        "mother_probability_draw": require_instruction(body, 0x00B1BB9C, "BL 0x16E6848"),
        "mother_reject_threshold_low": require_instruction(body, 0x00B1BBA0, "MOVZ W8, 0xCCCD"),
        "mother_reject_threshold_high": require_instruction(body, 0x00B1BBA4, "MOVK W8, 0x3F4C0000"),
        "mother_shared_rejects_below_threshold": require_instruction(body, 0x00B1BBB0, "B.MI 0xB1BC28"),
        "candidate_sex_getter": require_instruction(body, 0x00B1BC0C, "BL 0xB3EF28"),
        "source_sex_getter": require_instruction(body, 0x00B1BC1C, "BL 0xB3EF28"),
        "candidate_sex_compare": require_instruction(body, 0x00B1BC20, "CMP W20, W0"),
        "opposite_sex_required": require_instruction(body, 0x00B1BC24, "B.NE 0xB20E68"),
        "same_sex_clears_candidate_id": require_instruction(body, 0x00B1BC28, "MOVN W8, 0x0"),
        "same_sex_sentinel_store": require_instruction(body, 0x00B1BC2C, "STR W8, [X31 + 0x64]"),
        "candidate_id_rechecked": require_instruction(body, 0x00B20E70, "B.EQ 0xB1BC30"),
        "candidate_partner_field": require_instruction(body, 0x00B20EB4, "LDR W8, [X8 + 0xA4]"),
        "candidate_partner_minus_one_check": require_instruction(body, 0x00B20EB8, "ADDS W31, W8, 0x1"),
        "partnered_candidate_skips_event81_append": require_instruction(body, 0x00B20EBC, "B.NE 0xB1BC30"),
        "source_setfriends0_call": require_instruction(body, 0x00B20ECC, "BL 0xB404C8"),
        "candidate_setfriends0_call": require_instruction(body, 0x00B20F1C, "BL 0xB404C8"),
        "candidate_onevent_set_true": require_instruction(body, 0x00B20F24, "STRB W8, [X20 + 0x13C]"),
        "source_onevent_set_true": require_instruction(body, 0x00B20F28, "STRB W8, [X19 + 0x13C]"),
        "candidate_guest_field": require_instruction(body, 0x00B20F2C, "LDRB W9, [X20 + 0x158]"),
        "guest_candidate_skips_event81_append": require_instruction(body, 0x00B20F38, "TBZ X9, 0x0, 0xB219A4"),
        "event81_array_length": require_instruction(body, 0x00B219C4, "MOVZ W1, 0x3"),
        "event81_source_id_to_string": require_instruction(body, 0x00B219EC, "ADD X0, X19, 0x28"),
        "event81_selected_id_to_string": require_instruction(body, 0x00B21A08, "ADD X0, X31, 0x64"),
        "event81_root_addevent_append": require_instruction(body, 0x00B21A34, "BL 0xBD5900"),
    }
    event81_rejobt_body = method_body(dns_listing, "System.Int32 rejobt(System.Int32 n)")
    event81_rejobt_instructions = {
        "compare_99": require_instruction(event81_rejobt_body, 0x00B2C9C8, "CMP W0, 0x63"),
        "divide_by_100_magic_low": require_instruction(event81_rejobt_body, 0x00B2C9CC, "MOVZ W8, 0x851F"),
        "divide_by_100_magic_high": require_instruction(event81_rejobt_body, 0x00B2C9D0, "MOVK W8, 0x51EB0000"),
        "divide_by_100_product": require_instruction(event81_rejobt_body, 0x00B2C9D4, "UMADDL X8, X0, X8, X31"),
        "divide_by_100_shift": require_instruction(event81_rejobt_body, 0x00B2C9D8, "UBFM X8, X8, 0x25, 0x3F"),
        "low_byte_for_divide_by_10": require_instruction(event81_rejobt_body, 0x00B2C9DC, "AND W9, W0, 0xFF"),
        "divide_by_10_magic": require_instruction(event81_rejobt_body, 0x00B2C9E0, "MOVZ W10, 0xCD"),
        "divide_by_10_product": require_instruction(event81_rejobt_body, 0x00B2C9E4, "MUL W9, W9, W10"),
        "divide_by_10_shift": require_instruction(event81_rejobt_body, 0x00B2C9E8, "UBFM W9, W9, 0xB, 0x1F"),
        "select_large_job_bucket": require_instruction(event81_rejobt_body, 0x00B2C9EC, "CSEL W8, W8, W9, HI"),
        "compare_10": require_instruction(event81_rejobt_body, 0x00B2C9F0, "CMP W0, 0xA"),
        "preserve_small_job_value": require_instruction(event81_rejobt_body, 0x00B2C9F4, "CSEL W0, W0, W8, LT"),
        "return_mapped_job": require_instruction(event81_rejobt_body, 0x00B2C9F8, "RET"),
    }
    event81_job_branch = {
        "source_field": "person._job (+0x90)",
        "mapper": "dns.rejobt(System.Int32 n)",
        "mapper_result": "signed n < 10 returns n; 10 <= n <= 99 returns 0; n >= 100 returns floor((n & 0xFF) / 10)",
        "factory_gate": "(dns.rejobt(source._job) | 2) == 2, so the mapped result must be 0 or 2",
        "factory_gate_effect": "A mapped value other than 0 or 2 leaves the initialized -1 candidate ID unchanged.",
        "scan_branch_effect": "The Random.value < 0.7 path scans persons0 only; after scan disposal it joins the common continuation and does not fall through to root.creatperson.",
        "factory_arguments": {
            "type": "the opposite sex selected from person.get_sex(): getter result 3 maps to 4, every other result maps to 3",
            "level": "source._linggen (person field +0x80) passed as root.creatperson's second integer argument",
        },
        "mapper_instructions": event81_rejobt_instructions,
    }
    event81_append_gate = {
        "required_before_append": [
            "selected candidate ID is not -1",
            "if source.father != -1 and candidate.father == source.father, Random.value must be >= 0.8 to retain the candidate",
            "if source.mother != -1 and candidate.mother == source.mother, Random.value must be >= 0.8 to retain the candidate",
            "candidate.get_sex() != source.get_sex(); same-sex candidates reset the stack-local candidate ID to -1",
            "candidate.partner == -1",
            "candidate._guest == false; guest candidates branch to a different handler path",
        ],
        "pre_append_side_effects": [
            "person.setfriends0(candidateId) on the source",
            "person.setfriends0(sourceId) on the candidate",
            "candidate.onevent = true",
            "source.onevent = true",
        ],
        "parent_match_probability": {"reject_when": "Random.value < 0.8", "float32_bits": "0x3F4CCCCD"},
        "payload": ["event81", "source.id.ToString()", "selected candidate ID.ToString()"],
        "pinned_instructions": event81_append_instructions,
    }
    event81_candidate_search = {
        "pool": "dns.persons0 (Dictionary<Int32, person>, field offset 0x38)",
        "adday_entry_gates": {
            "required": ["source.age >= 15", "source.onevent == false", "source._leave == false"],
            "pre_selector_side_effects": [
                "dns.rejobt(source._job) is computed and retained before candidate selection",
                "source.clearenemy()",
                "source.clearrefriends()",
                "source.clearfriends()",
            ],
            "conditional_prelude": "A _live/partner maintenance path runs before the event81 selector when source._live is true. The joined pre-selector region contains 135 static UnityEngine.Random callsites; branch and state conditions make the exact executed draw sequence unresolved.",
            "preselector_random_callsite_census": event81_preselector_rng_census,
            "selector_source_gates": [
                "source.partner == -1",
                "source.tags excludes 14",
                "source._level_l >= 2",
                "source.friends is non-null and empty after clearfriends()",
                "source.age >= 15",
            ],
            "instruction_range": ["0x00B0DB30", "0x00B185A4"],
        },
        "scan_gate": "Random.value < 0.7; a value >= 0.7 branches past the persons0 scan",
        "scan_threshold": {"value": event81_scan_threshold, "ieee754_bits": f"0x{event81_scan_threshold_bits:016X}"},
        "enumeration_selection": "The first enumerated key whose candidate passes all checks below is stored; failed candidates continue the enumerator and exhaustion leaves the -1 sentinel unchanged.",
        "candidate_checks": [
            "root.checklive(candidateId) must return true",
            "candidate._level_l == source._level_l",
            "source.enemy must not contain candidateId",
            "root.checkrela(sourceId, candidateId, 2) must return false; type 2 checks direct master links, candidate.partner == sourceId, and shared non--1 father/mother ancestor IDs from root.getpe",
            "candidate.master != source.id and source.master != candidateId",
            "candidate.friends is non-null and empty",
            "candidate.tags contains neither 10 nor 14",
            "candidate.sexCode != source.sexCode",
            "candidate.partner == -1",
            "candidate.age >= 15",
        ],
        "alternate_candidate_source": "A separate branch calls root.creatperson at 0x00B18938; the returned person's id is written to the same stack local at 0x00B1BA6C.",
        "generated_person_branch": event81_job_branch,
        "event81_append_gate": event81_append_gate,
        "payload_use": "The stack local is converted to String for event81 payload[2] at 0x00B21A08.",
        "relationship_predicate": event81_checkrela_type2,
        "pinned_instructions": event81_candidate_search_instructions,
    }
    if branch_target(binary, segments, 0x00B1BA64) != 0x00B3F4B0:
        raise ValueError("event81 person.setequip receiver path changed")
    event81_value_candidates = [
        {"store_address": "0x00B185AC", "value": "-1", "semantic_value": "initial no-candidate sentinel", "evidence": "initialized before the persons0 enumerator scan"},
        {"store_address": "0x00B188C8", "value": "W0 returned by call 0x00946724", "semantic_value": "first qualifying enumerated KeyValuePair<Int32, person>.Key (person ID) from dns.persons0", "evidence": "person.addday spills enumerator Current, filters its value, calls the key accessor, stores the key, and exits the scan"},
        {"store_address": "0x00B1BA6C", "value": "person.id", "semantic_value": "id of a person returned by root.creatperson", "field_offset": "0x28", "evidence": "root.creatperson returns X0 at 0x00B18938; X20 retains that person before its id is stored here"},
    ]
    additional_direct_producer_payloads["event81"]["stack_local_reaching_definition_census"] = event81_stack_local_census
    additional_direct_producer_payloads["event81"]["key_getter_call_context"] = event81_key_getter_context
    additional_direct_producer_payloads["event81"]["candidate_search"] = event81_candidate_search
    additional_direct_producer_payloads["event81"]["elements"][2]["value_origin"] = "three stack-local definitions, the selector, and append gates are mapped: initial -1 sentinel; first qualifying dns.persons0 key when Random.value < 0.7; or generated root.creatperson result when Random.value >= 0.7 and dns.rejobt(source._job) maps to 0 or 2"
    additional_direct_producer_payloads["event81"]["elements"][2]["value_origin_candidates"] = event81_value_candidates
    additional_direct_producer_payloads["event81"]["unresolved"] = [
        "Unity RNG state/order, event81 producer integration in the prototype, and missing-record/null exception behavior remain open.",
        "Full event81/82 and event113/114 wedding/history parity remains unresolved."
    ]
    equip_get_name_body = method_body(equip_listing, "System.String get_name()")
    equip_initname_body = method_body(equip_listing, "System.String initname()")
    equip_constructor_body = method_body(equip_listing, "System.Void .ctor()")
    equip_initname_isil = equip_initname_body.split("ISIL:\n", 1)[1]
    equipment_name_draw_lines = re.findall(r"^\s*\d+\s+Call Random\.Range\b.*$", equip_initname_isil, re.MULTILINE)
    if len(equipment_name_draw_lines) != 2:
        raise ValueError(f"equip.initname Random.Range draw count changed: {equipment_name_draw_lines}")
    equipment_name_literals = {
        name: decode_global_string(binary, metadata, segments, name, site)
        for name, site in EQUIPMENT_NAME_STRING_SITES.items()
    }
    name_localization_keys = [
        *(f"mlevel{level}" for level in range(8)),
        *(f"equip{category}" for category in range(5)),
        *(f"equip{category}{subtype}" for category, subtype_count in ((0, 4), (1, 4), (2, 4), (3, 4), (4, 6))
          for subtype in range(subtype_count)),
    ]
    missing_name_keys = [key for key in name_localization_keys if not isinstance(resource_export.get(key), str)]
    soulname_pool = resource_export.get("soulname", "").split(",")
    if missing_name_keys:
        raise ValueError(f"equipment name localization keys are missing: {missing_name_keys}")
    if len(soulname_pool) != 93 or len(set(soulname_pool)) != 91:
        raise ValueError(f"soulname pool shape changed: {len(soulname_pool)} entries / {len(set(soulname_pool))} unique")
    pool_frequency = {}
    for item in soulname_pool:
        pool_frequency[item] = pool_frequency.get(item, 0) + 1
    duplicate_pool_entries = {item: count for item, count in pool_frequency.items() if count > 1}
    if duplicate_pool_entries != {"小": 2, "清": 2}:
        raise ValueError(f"soulname duplicate index weights changed: {duplicate_pool_entries}")
    data_source = (PROJECT / "src/data.mjs").read_text(encoding="utf-8")
    pool_literal = re.search(
        r"export const NATIVE_EQUIPMENT_NAME_SUFFIX_POOL = Object\.freeze\(\s*'([^']*)'\.split\(','\),\s*\);",
        data_source,
    )
    if not pool_literal or pool_literal.group(1).split(",") != soulname_pool:
        raise ValueError("prototype equipment name pool no longer exactly matches the pinned soulname localization")
    native_save_dir = PROJECT / ".research-cache/original-app-sandbox-documents-20261021"
    native_name_sample_files = [native_save_dir / f"equips{category}_n_value.sa" for category in range(5)]
    native_name_sample_corroboration = {"status": "UNAVAILABLE_NATIVE_SAVE_SNAPSHOT"}
    native_equipment_field_corroboration = {"status": "UNAVAILABLE_NATIVE_SAVE_SNAPSHOT"}
    if all(path.is_file() for path in native_name_sample_files):
        native_name_record_count = 0
        native_named_record_count = 0
        native_dot_name_count = 0
        native_two_suffix_count = 0
        native_suffix_pool_match_count = 0
        native_name_sample_sources = []
        equipment_field_presence = {field: 0 for field in equipment_field_declarations}
        equipment_field_states = {
            "onchange": {"false": 0, "true": 0, "other_type": 0},
            "soulb": {"false": 0, "true": 0, "other_type": 0},
            "tempcan": {"false": 0, "true": 0, "other_type": 0},
            "mar": {"false": 0, "true": 0, "other_type": 0},
            "soulname": {"empty_string": 0, "nonempty_string": 0, "other_type": 0},
            "facekey": {"empty_list": 0, "nonempty_list": 0, "other_type": 0},
            "facevalue": {"empty_list": 0, "nonempty_list": 0, "other_type": 0},
        }
        allowed_suffixes = set(soulname_pool)
        for path in native_name_sample_files:
            payload = path.read_bytes()
            native_name_sample_sources.append({
                "path": str(path.relative_to(PROJECT)),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "bytes": len(payload),
            })
            contents = payload.decode("utf-8")
            records = json.loads("[" + contents.rstrip().rstrip(",") + "]")
            for serialized in records:
                record = json.loads(serialized) if isinstance(serialized, str) else serialized
                if not isinstance(record, dict):
                    continue
                native_name_record_count += 1
                for field in equipment_field_presence:
                    if field in record:
                        equipment_field_presence[field] += 1
                for field in ("onchange", "soulb", "tempcan", "mar"):
                    value = record.get(field)
                    state = "true" if value is True else "false" if value is False else "other_type"
                    if field in record:
                        equipment_field_states[field][state] += 1
                soulname_value = record.get("soulname")
                if "soulname" in record:
                    soulname_state = "empty_string" if soulname_value == "" else "nonempty_string" if isinstance(soulname_value, str) else "other_type"
                    equipment_field_states["soulname"][soulname_state] += 1
                for field in ("facekey", "facevalue"):
                    value = record.get(field)
                    if field in record:
                        list_state = "empty_list" if isinstance(value, list) and not value else "nonempty_list" if isinstance(value, list) else "other_type"
                        equipment_field_states[field][list_state] += 1
                name = record.get("_name")
                if not isinstance(name, str) or not name:
                    continue
                native_named_record_count += 1
                if "·" not in name:
                    continue
                native_dot_name_count += 1
                suffix_tokens = list(name.rsplit("·", 1)[1])
                if len(suffix_tokens) != 2:
                    continue
                native_two_suffix_count += 1
                if all(token in allowed_suffixes for token in suffix_tokens):
                    native_suffix_pool_match_count += 1
        if not (native_suffix_pool_match_count == native_two_suffix_count == native_dot_name_count
                and native_named_record_count == native_name_record_count):
            raise ValueError("native saved equipment names no longer match the recovered two-entry soulname suffix shape")
        native_name_sample_corroboration = {
            "status": "PASS_AGGREGATE_NAME_PATTERN_MATCH",
            "source_files": native_name_sample_sources,
            "equipment_records": native_name_record_count,
            "named_records": native_named_record_count,
            "middle_dot_names": native_dot_name_count,
            "two_character_suffix_names": native_two_suffix_count,
            "suffixes_composed_from_soulname_pool": native_suffix_pool_match_count,
            "privacy": "Only aggregate counts and file digests are retained; no saved item names or IDs are emitted.",
        }
        native_equipment_field_corroboration = {
            "status": "PASS_AGGREGATE_EQUIPMENT_FIELD_SHAPE" if all(
                count == native_name_record_count for count in equipment_field_presence.values()
            ) else "PARTIAL_AGGREGATE_EQUIPMENT_FIELD_SHAPE",
            "source_files": native_name_sample_sources,
            "equipment_records": native_name_record_count,
            "field_presence_counts": equipment_field_presence,
            "aggregate_states": equipment_field_states,
            "privacy": "Only aggregate field-presence/state counts and source digests are retained; no saved item values, names, or IDs are emitted.",
        }
    equipment_name_creator_body = method_body(
        root_listing,
        "equip createquip(System.Int32 lv, System.Int32 maker, System.Int32 type0 = -1)",
    )
    equipment_save_body = method_body(root_listing, "System.Void savenewequip(equip e1)")
    if "Call equip.initname" not in equip_get_name_body:
        raise ValueError("equip.get_name no longer calls equip.initname for an empty name")
    if (equipment_name_creator_body.find("Call equip.get_name") < 0
        or equipment_name_creator_body.find("Call root.savenewequip") < equipment_name_creator_body.find("Call equip.get_name")):
        raise ValueError("root.createquip name generation/save order changed")

    equip_ctor_calls = {
        "facekey_list_constructor": 0x00B2C964,
        "facevalue_list_constructor": 0x00B2C988,
    }
    equip_ctor_field_stores = {
        "facekey": (0x00B2C96C, 0xF8060C14, 0x60),
        "facevalue": (0x00B2C990, 0xF8068C14, 0x68),
    }
    face_ctor_evidence = {"list_constructors": {}, "field_stores": {}}
    for field, call_site in equip_ctor_calls.items():
        actual_word = instruction_word(binary, segments, call_site)
        target = branch_target(binary, segments, call_site)
        if target != 0x00D01254:
            raise ValueError(f"equip.{field} no longer calls the pinned List<T> default constructor")
        face_ctor_evidence["list_constructors"][field] = {
            "address": f"0x{call_site:08X}",
            "raw_arm64_word": f"0x{actual_word:08X}",
            "call_target": f"0x{target:08X}",
            "isil": require_instruction(equip_constructor_body, call_site, "BL"),
        }
    for field, (address, expected_word, offset) in equip_ctor_field_stores.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"equip.{field} constructor field store changed at {address:#x}: {actual_word:#010x}")
        face_ctor_evidence["field_stores"][field] = {
            "address": f"0x{address:08X}",
            "raw_arm64_word": f"0x{actual_word:08X}",
            "field_offset": f"0x{offset:02X}",
            "isil": require_instruction(equip_constructor_body, address, "STR"),
        }
    if "Move [X19+16], X1" not in generic_list_default_ctor_body:
        raise ValueError("List<T> default constructor no longer installs its empty backing array")
    if re.search(r"\bSTR\s+W\d+, \[X19 \+ 0x(?:18|1C)\]", generic_list_default_ctor_body):
        raise ValueError("List<T> default constructor now explicitly writes a nonzero count/version field")
    createquip_call_site = 0x00B76E0C
    if branch_target(binary, segments, createquip_call_site) != 0x00B2C898:
        raise ValueError("root.createquip no longer calls equip..ctor at the pinned creation site")
    createquip_raw = equipment_name_creator_body.split("ISIL:", 1)[0]
    # Ignore the X31/X29 stack frame accesses; no other register reads or
    # writes facekey/facevalue offsets, and no address-of-field ADD is formed.
    face_list_memory_refs = [
        match.group(0).strip()
        for match in re.finditer(r"^\s*0x[0-9A-Fa-f]+\s+.*\[(X\d+) \+ 0x(60|68)\]", createquip_raw, re.MULTILINE)
        if match.group(1) not in {"X29", "X31"}
    ]
    face_list_address_refs = re.findall(r"\bADD X\d+, X\d+, 0x(?:60|68)\b", createquip_raw)
    save_face_refs = [
        match.group(0).strip()
        for match in re.finditer(r"^\s*0x[0-9A-Fa-f]+\s+.*\[(X\d+) \+ 0x(60|68)\]", equipment_save_body, re.MULTILINE)
        if match.group(1) not in {"X29", "X31"}
    ]
    if face_list_memory_refs or face_list_address_refs or save_face_refs:
        raise ValueError("root.createquip/save path now directly accesses equip.facekey/facevalue")
    if "STRB W31, [X19 + 0x28]" not in equipment_save_body or "Call JsonUtility.ToJson, X0" not in equipment_save_body:
        raise ValueError("root.savenewequip no longer only clears onchange before serializing the equipment")
    if "Call equip..ctor" not in equipment_name_creator_body or "Call root.savenewequip" not in equipment_name_creator_body:
        raise ValueError("auto-recruit equipment path no longer uses the analyzed constructor/save chain")
    native_empty_string = decode_global_string(
        binary,
        metadata,
        segments,
        "equip_constructor_empty_string",
        (0x00B2C8BC, 0x00B2C8C0, 24, 0x01E582B0, ""),
    )
    if native_empty_string["literal"] != "":
        raise ValueError("equip constructor's shared default string is no longer empty")
    empty_string_stores = {}
    for field, (address, expected_word, offset) in {
        "_name": (0x00B2C93C, 0xF8048C01, 0x48),
        "soulname": (0x00B2C94C, 0xF8058C01, 0x58),
    }.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"equip constructor empty-string store changed for {field} at {address:#x}")
        empty_string_stores[field] = {
            "address": f"0x{address:08X}",
            "raw_arm64_word": f"0x{actual_word:08X}",
            "field_offset": f"0x{offset:02X}",
            "isil": require_instruction(equip_constructor_body, address, "STR X1"),
        }
    saved_change_pc = 0x00B776A8
    saved_change_word = instruction_word(binary, segments, saved_change_pc)
    if saved_change_word != 0x3900A27F or "STRB W31, [X19 + 0x28]" not in equipment_save_body:
        raise ValueError("root.savenewequip no longer clears equip.onchange before serialization")
    onchange_evidence = {
        "address": f"0x{saved_change_pc:08X}",
        "raw_arm64_word": f"0x{saved_change_word:08X}",
        "isil": require_instruction(equipment_save_body, saved_change_pc, "STRB"),
        "meaning": "W31 is the zero register; this writes false to equip.onchange at +0x28 before JsonUtility.ToJson.",
    }
    zero_default_field_offsets = {"soulb": 0x29, "tempcan": 0x34, "mar": 0x40, "soul": 0x54}
    untouched_zero_default_refs = {}
    for field, offset in zero_default_field_offsets.items():
        field_refs = []
        for label, method in (("equip_constructor", equip_constructor_body), ("root_createquip", equipment_name_creator_body)):
            raw = method.split("ISIL:", 1)[0]
            refs = [
                match.group(0).strip()
                for match in re.finditer(
                    rf"^\s*0x[0-9A-Fa-f]+\s+(?:STR(?:B|H)?|STUR(?:B|H)?|STP|STNP)\b.*\[(X\d+) \+ 0x{offset:X}\]",
                    raw,
                    re.MULTILINE,
                )
                if match.group(1) not in {"X29", "X31"}
            ]
            if refs:
                field_refs.append({"method": label, "references": refs})
        if field_refs:
            raise ValueError(f"equip {field} is no longer zero-initialized on root.createquip path: {field_refs}")
        untouched_zero_default_refs[field] = []
    equipment_face_metadata_evidence = {
        "status": "PASS_HASH_PINNED_EMPTY_FACE_METADATA",
        "fields": {
            "facekey": {"type": "List<String>", "native_offset": "0x60", "created_content": []},
            "facevalue": {"type": "List<Int32>", "native_offset": "0x68", "created_content": []},
        },
        "equip_constructor": {
            "method": "equip..ctor()",
            "constructor_calls": face_ctor_evidence["list_constructors"],
            "field_stores": face_ctor_evidence["field_stores"],
            "generic_list_default_constructor": {
                "target": "0x00D01254",
                "empty_backing_array_installed": "Move [X19+16], X1",
                "count_and_version_fields_written": False,
                "interpretation": "Each newly allocated List<T> uses the empty backing array and keeps its zero-initialized count at zero.",
                "cpp2il_generic_list_sha256": generic_list_dump_hash,
            },
            "cpp2il_equip_fields_sha256": equip_fields_hash,
        },
        "creation_path": {
            "root_createquip_constructor_call": {
                "address": "0x00B76E0C",
                "raw_arm64_word": f"0x{instruction_word(binary, segments, createquip_call_site):08X}",
                "call_target": "0x00B2C898",
                "isil": require_instruction(equipment_name_creator_body, createquip_call_site, "BL"),
            },
            "root_createquip_direct_face_field_references": face_list_memory_refs + face_list_address_refs,
            "root_savenewequip_direct_face_field_references": save_face_refs,
            "save_mutation": "root.savenewequip writes onchange at +0x28, then calls JsonUtility.ToJson; it does not write facekey or facevalue.",
            "scope": "This proves the auto-created root.createquip item keeps both constructor-created lists empty before serialization; it does not resolve other root.creatperson fields or Unity RNG state.",
            "cpp2il_root_sha256": root_dump_hash,
        },
    }
    equipment_native_field_projection = {
        "status": "PASS_HASH_PINNED_AUTORECRUIT_EQUIPMENT_NATIVE_FIELD_PROJECTION",
        "prototype_mapping": {
            "onchange": {"prototype_field": "onchange", "native_offset": "0x28", "value": False, "source": "root.savenewequip clears the flag immediately before serialization"},
            "soulb": {"prototype_field": "soulb", "native_offset": "0x29", "value": False, "source": "zero-initialized equip object; root.createquip does not write it"},
            "type": {"prototype_field": "categoryId", "native_offset": "0x2C", "value": "selectedCategory.id"},
            "type1": {"prototype_field": "nativeType1", "native_offset": "0x30", "value": "selectedCategory.subtypeId"},
            "tempcan": {"prototype_field": "tempcan", "native_offset": "0x34", "value": False, "source": "zero-initialized equip object; root.createquip does not write it"},
            "_owner": {"prototype_field": "nativeOwner", "native_offset": "0x38", "value": -1},
            "maker": {"prototype_field": "maker", "native_offset": "0x3C", "value": -1},
            "mar": {"prototype_field": "mar", "native_offset": "0x40", "value": False, "source": "zero-initialized equip object; root.createquip does not write it"},
            "_name": {"prototype_field": "name", "native_offset": "0x48", "value": "root.createquip -> equip.get_name -> equip.initname"},
            "level": {"prototype_field": "level", "native_offset": "0x50", "value": "generated level"},
            "soul": {"prototype_field": "soul", "native_offset": "0x54", "value": 0, "source": "zero-initialized equip object; root.createquip does not write it"},
            "soulname": {"prototype_field": "soulname", "native_offset": "0x58", "value": "", "source": "equip..ctor stores the decoded empty string"},
            "facekey": {"prototype_field": "facekey", "native_offset": "0x60", "value": []},
            "facevalue": {"prototype_field": "facevalue", "native_offset": "0x68", "value": []},
        },
        "empty_string": {
            "decoded_literal": native_empty_string,
            "constructor_field_stores": empty_string_stores,
        },
        "onchange_store": onchange_evidence,
        "zero_initialized_fields_not_written_by_constructor_or_root_createquip": untouched_zero_default_refs,
        "cpp2il_equip_fields_sha256": equip_fields_hash,
        "cpp2il_root_sha256": root_dump_hash,
        "scope": "The browser's auto-created item now projects all public equip fields: dynamic values are mapped to the existing model fields, and constructor/save-time defaults are explicit. Other root.creatperson fields and Unity RNG parity remain outside this equipment projection.",
    }
    equipment_name_draw_evidence = {}
    for address, expected_word in {0x00B34620: 0x942EC858, 0x00B34640: 0x942EC850}.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"equip.initname Random.Range call changed at {address:#x}: {actual_word:#010x}")
        equipment_name_draw_evidence[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(equip_initname_body, address, "BL"),
        }

    anchored = {}
    for address, expected_word in INSTRUCTIONS.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"ARM64 word changed at {address:#x}: {actual_word:#010x} != {expected_word:#010x}")
        anchored[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(body, address, ""),
        }
    for call_site, expected_target in CALLS.items():
        actual_target = branch_target(binary, segments, call_site)
        if actual_target != expected_target:
            raise ValueError(f"call target changed at {call_site:#x}: {actual_target:#x} != {expected_target:#x}")
        key = f"0x{call_site:08X}"
        if key not in anchored:
            anchored[key] = {
                "raw_arm64_word": f"0x{instruction_word(binary, segments, call_site):08X}",
                "isil": require_instruction(body, call_site, "BL"),
            }
        anchored[key]["call_target"] = f"0x{actual_target:08X}"

    low_half_event_evidence = {}
    for address, expected_word in LOW_HALF_EVENT_INSTRUCTIONS.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"low-half event ARM64 word changed at {address:#x}: {actual_word:#010x} != {expected_word:#010x}")
        low_half_event_evidence[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(body, address, ""),
        }
    high_half_evidence = {}
    for address, expected_word in HIGH_HALF_INSTRUCTIONS.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"high-half route ARM64 word changed at {address:#x}: {actual_word:#010x} != {expected_word:#010x}")
        high_half_evidence[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(body, address, ""),
        }
    event_literal_page = adrp_target(binary, 0x00B1580C, 8)
    event_literal_slot = add_target(binary, 0x00B15810, 8, event_literal_page)
    if event_literal_slot != 0x01E6AF68:
        raise ValueError(f"fixed event StringLiteral slot changed: {event_literal_slot:#x}")
    event_literal_handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, event_literal_slot, 8))[0]
    event_literal_usage_kind = (event_literal_handle & 0xE0000000) >> 29
    event_literal_index = (event_literal_handle & 0x1FFFFFFF) >> 1
    if event_literal_usage_kind != 5:
        raise ValueError(f"expected StringLiteral usage kind 5, got {event_literal_usage_kind}")
    event_literal, event_literal_byte_length, event_literal_data_index = metadata_literal(metadata, event_literal_index)
    if event_literal != "event51":
        raise ValueError(f"expected low-half queued key 'event51', got {event_literal!r}")
    ui_path_page = adrp_target(binary, UI_PATH_FIND_SITES["root.showcrect00"]["adrp"], 8)
    ui_path_slot = add_target(binary, UI_PATH_FIND_SITES["root.showcrect00"]["add"], 8, ui_path_page)
    if ui_path_slot != 0x01E6A000:
        raise ValueError(f"shared UI transform-path StringLiteral slot changed: {ui_path_slot:#x}")
    ui_path_handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, ui_path_slot, 8))[0]
    ui_path_usage_kind = (ui_path_handle & 0xE0000000) >> 29
    ui_path_index = (ui_path_handle & 0x1FFFFFFF) >> 1
    if ui_path_usage_kind != 5:
        raise ValueError(f"expected UI transform-path StringLiteral usage kind 5, got {ui_path_usage_kind}")
    ui_path_literal, ui_path_byte_length, ui_path_data_index = metadata_literal(metadata, ui_path_index)
    if ui_path_literal != "crect0/content/block0":
        raise ValueError(f"shared UI transform-path literal changed: {ui_path_literal!r}")
    scan_threshold = float_from_movz_movk(binary, segments, 0x00B158D0, 0x00B158D4)
    if struct.pack("<f", scan_threshold["float32"]) != struct.pack("<f", 0.1):
        raise ValueError("high-half candidate filter threshold changed from float32 0.1")
    require_instruction(random_value_body, 0x016E6848, "STP")
    for address in (0x00B15954, 0x00B150A0):
        if branch_target(binary, segments, address) != 0x016E6848:
            raise ValueError(f"Random.value call target changed at {address:#x}")
    for address, target in (
        (0x00B15918, 0x00946684),
        (0x00B16B14, 0x00A549C4),
        (0x00B16B34, 0x009465BC),
        (0x00B16B50, 0x009465BC),
        (0x00B16B6C, 0x009465BC),
        (0x00B16B88, 0x009465BC),
        (0x00B16B40, 0x00F5955C),
        (0x00B16B5C, 0x00F5955C),
        (0x00B16B78, 0x00F5955C),
        (0x00B16ADC, 0x00B3F434),
        (0x00B16B9C, 0x00BD5900),
        (0x00B159E8, 0x00B55A30),
    ):
        if branch_target(binary, segments, address) != target:
            raise ValueError(f"high-half call target changed at {address:#x}")
        high_half_evidence[f"0x{address:08X}"]["call_target"] = f"0x{target:08X}"
    require_instruction(person_getfami_body, 0x00B3F41C, "LDR W0, [X0 + 0x94]")
    require_instruction(person_getlive_body, 0x00B3F0B8, "LDRB W0, [X0 + 0x60]")
    require_instruction(person_getlevell_body, 0x00B40148, "LDR W0, [X0 + 0xD8]")
    require_instruction(person_addtag_body, 0x00B3F434, "SUB")
    if conditional_branch_target(binary, segments, 0x00B157D8) != 0x00B15874:
        raise ValueError("0.5 continuation no longer branches to the high-half scan")
    if conditional_branch_target(binary, segments, 0x00B150B8) != 0x00B159A0:
        raise ValueError("separate creator gate no longer branches to 0xB159A0")
    incoming_creator_edges = []
    for line in body.splitlines():
        if not re.match(r"^\s*0x[0-9A-Fa-f]+\s+(?:B(?:\.[A-Z]+)?|CBZ|CBNZ|TBZ|TBNZ)\b", line):
            continue
        targets = re.findall(r"0x([0-9A-Fa-f]+)", line)
        if targets and int(targets[-1], 16) == 0x00B159A0:
            incoming_creator_edges.append(int(re.match(r"^\s*0x([0-9A-Fa-f]+)", line).group(1), 16))
    if incoming_creator_edges != [0x00B150B8]:
        raise ValueError(f"unexpected direct control-flow entries to creator block 0xB159A0: {incoming_creator_edges}")
    creator_gate_bits = 0x3FE6666666666666
    creator_gate_threshold = struct.unpack("<d", struct.pack("<Q", creator_gate_bits))[0]
    if creator_gate_threshold != 0.7:
        raise ValueError("adjacent creator gate threshold changed")
    high_event_slot = add_target(binary, 0x00B16B24, 8, adrp_target(binary, 0x00B16B20, 8))
    high_event_handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, high_event_slot, 8))[0]
    high_event_usage_kind = (high_event_handle & 0xE0000000) >> 29
    high_event_index = (high_event_handle & 0x1FFFFFFF) >> 1
    if high_event_usage_kind != 5:
        raise ValueError(f"high-half event value is not a StringLiteral: kind={high_event_usage_kind}")
    high_event_literal, high_event_byte_length, high_event_data_index = metadata_literal(metadata, high_event_index)
    if high_event_literal != "event164":
        raise ValueError(f"high-half StringLiteral changed: {high_event_literal!r}")
    high_half_evidence["event164_string_literal"] = {
        "global_slot_va": f"0x{high_event_slot:08X}",
        "encoded_usage": f"0x{high_event_handle:08X}",
        "usage_kind": high_event_usage_kind,
        "metadata_string_literal_index": high_event_index,
        "metadata_data_index": high_event_data_index,
        "utf8_byte_length": high_event_byte_length,
        "text": high_event_literal,
        "global_metadata_sha256": metadata_hash,
        "reference_instructions": ["0x00B16B20", "0x00B16B24", "0x00B16B28"],
    }
    high_creator_gate = {
        "entry_branch": "0x00B150B8",
        "target": "0x00B159A0",
        "random_source": "UnityEngine.Random.value at 0x00B150A0",
        "comparison": "Random.value >= 0.7",
        "threshold_float64_bits": f"0x{creator_gate_bits:016X}",
        "direct_incoming_edges_to_creator_block": [f"0x{address:08X}" for address in incoming_creator_edges],
        "relation_to_high_half_scan": "separate direct branch; the 0.5 branch at 0x00B157D8 enters 0x00B15874 and does not directly enter this creator block",
    }
    high_half_evidence["separate_creator_gate"] = high_creator_gate
    high_half_evidence["candidate_collection_scan"] = {
        "entry_branch": {
            "address": "0x00B157D8",
            "condition": "Random.value >= 0.5",
            "target": "0x00B15874",
        },
        "collection_field_path": "root +0xB8, then +0x30",
        "candidate_predicates": {
            "person.get_fami": "== 7 (getter field +0x94)",
            "person.get_live": "true (getter field +0x60)",
            "UnityEngine.Random.value": f"< {scan_threshold['float32']} (float32 threshold bits {scan_threshold['bits_hex']})",
            "person.get_level_l": ">= 2 (getter field +0xD8)",
        },
        "selection": "each passing current item overwrites X23; after the loop X23 is the last passing item in runtime enumeration order, or null when none pass",
        "selected_item_followup": {
            "guard": "X23 == null branches to the common adday epilogue",
            "new_person_identity": "root.creatperson returns X0 at 0x00B13844; 0x00B13848 moves it into X20",
            "tag_call": "person.addtag(25) on newly-created person X20 at 0x00B16ADC",
            "field_write": "selected X23.id is stored at [newPerson X20+0x40] at 0x00B16AE4",
            "selected_item_role": "the event164 text places X23 after eventt1641 as the revenge target",
        },
        "event_when_candidate_exists": {
            "array_length": 4,
            "array_values": [
                "StringLiteral 'event164'",
                "original adday caller person.id.ToString() (X19)",
                "newly-created person.id.ToString() (X20, root.creatperson return)",
                "selected revenge-target person.id.ToString() (X23)",
            ],
            "receiver": "root.addevent(String[]) at 0x00BD5900",
            "effect": "root.addevent appends the array to root.events at +0xD0",
            "continuation": "common person.adday epilogue at 0x00B0D37C",
            "evidence_instructions": [
                "0x00B157D8", "0x00B15874", "0x00B15880", "0x00B15884", "0x00B1589C",
                "0x00B15920", "0x00B1592C", "0x00B15940", "0x00B1594C", "0x00B15954",
                "0x00B15964", "0x00B15978", "0x00B15988", "0x00B1599C", "0x00B16AA8",
                "0x00B16ADC", "0x00B16AE0", "0x00B16AE4", "0x00B16B14", "0x00B16B20",
                "0x00B16B24", "0x00B16B28", "0x00B16B34", "0x00B16B40", "0x00B16B50",
                "0x00B16B5C", "0x00B16B6C", "0x00B16B78", "0x00B16B88", "0x00B16B9C",
                "0x00B16BA0",
            ],
        },
        "unity_random_dump_sha256": random_dump_hash,
    }

    recruitment_event_bodies = {}
    for address, expected_word in RECRUITMENT_EVENT_INSTRUCTIONS.items():
        if address < 0x00B20000:
            instruction_body = body
        elif 0x00B93000 <= address < 0x00B95000:
            instruction_body = root_dayevent_body
        else:
            instruction_body = root_doevent_body
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(
                f"recruitment event ARM64 word changed at {address:#x}: "
                f"{actual_word:#010x} != {expected_word:#010x}"
            )
        recruitment_event_bodies[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(instruction_body, address, ""),
        }

    recruitment_event_call_targets = {
        0x00B94BCC: 0x00E004E4,  # System.String.op_Equality
        0x00B94C08: 0x00F59908,  # System.Int32.Parse
        0x00B94C44: 0x00F59908,
        0x00B94C80: 0x00F59908,
        0x00B93D4C: 0x00BD5DDC,  # root.showaskwhitname
        0x00B93D60: 0x00D04938,  # generic List<T>.RemoveAt
        0x00BD925C: 0x00B402EC,  # person.setfriends
        0x00BD9308: 0x00B3F0C0,  # person.set_live
        0x00BD9350: 0x00B402AC,  # person.set_guest
        0x00BD93A0: 0x016E6724,  # UnityEngine.Random.Range(float,float)
        0x00BD93C8: 0x00B3F424,  # person.set_fami
        0x00BD9404: 0x00B85B28,  # root.guestevent
        0x00BD9410: 0x00B72B70,  # root.addhistorya
        0x00BD98DC: 0x00B3F0C0,  # person.set_live
        0x00BD9930: 0x00B4BEC8,  # person.setmaster
        0x00BD9974: 0x00B485C4,  # person.itemtohome
        0x00BD9980: 0x00B72B70,  # root.addhistorya
        0x00BD9A2C: 0x00B452A4,  # person.addhistory
        0x00BD9CB8: 0x00B452A4,  # person.addhistory
    }
    for address, expected_target in recruitment_event_call_targets.items():
        actual_target = branch_target(binary, segments, address)
        if actual_target != expected_target:
            raise ValueError(
                f"recruitment event call target changed at {address:#x}: "
                f"{actual_target:#x} != {expected_target:#x}"
            )
        key = f"0x{address:08X}"
        recruitment_event_bodies[key] = {
            "raw_arm64_word": f"0x{instruction_word(binary, segments, address):08X}",
            "isil": require_instruction(
                root_dayevent_body if 0x00B93000 <= address < 0x00B95000 else root_doevent_body,
                address,
                "BL",
            ),
            "call_target": f"0x{actual_target:08X}",
        }
    recruitment_event_bodies["0x00B93D60"]["target_signature"] = (
        "System.Void List<String[]>.RemoveAt(System.Int32 index)"
    )

    if conditional_branch_target(binary, segments, 0x00BD909C) != 0x00BD97F8:
        raise ValueError("doevent code 0xA5 no longer enters the acceptance block")
    if conditional_branch_target(binary, segments, 0x00BD90A4) != 0x00BD9CBC:
        raise ValueError("doevent non-0xA6 values no longer skip the rejection block")
    if unconditional_branch_target(binary, segments, 0x00BD9420) != 0x00BD9C0C:
        raise ValueError("doevent rejection path no longer joins the event-166 history tail")
    if unconditional_branch_target(binary, segments, 0x00BD9B58) != 0x00BD9CB4:
        raise ValueError("doevent acceptance path no longer stores the event-167 history")
    family_max_bits = ((instruction_word(binary, segments, 0x00BD9390) >> 5) & 0xFFFF) << 16
    family_max_bits |= (instruction_word(binary, segments, 0x00BD938C) >> 5) & 0xFFFF
    family_max = struct.unpack("<f", struct.pack("<I", family_max_bits))[0]
    expected_family_max = struct.unpack("<f", struct.pack("<f", 6.99))[0]
    if family_max != expected_family_max:
        raise ValueError(f"rejection family Random.Range upper bound changed: {family_max}")
    recruitment_event_bodies["0x00BD909C"]["branch_target"] = "0x00BD97F8"
    recruitment_event_bodies["0x00BD90A4"]["branch_target"] = "0x00BD9CBC"
    recruitment_event_bodies["0x00BD9420"]["branch_target"] = "0x00BD9C0C"
    recruitment_event_bodies["0x00BD9B58"]["branch_target"] = "0x00BD9CB4"
    recruitment_event_bodies["family_random_range"] = {
        "lower_bound_float32": 4.0,
        "upper_bound_bits": f"0x{family_max_bits:08X}",
        "upper_bound_float32": family_max,
        "integer_result": "FCVTZS truncates toward zero, yielding family 4 through 6",
    }
    mainloop_schedule = {}
    mainloop_targets = {0x00BCD444: 0x00BD0954, 0x00BCD44C: 0x00B93298}
    for address, expected_word in MAINLOOP_EVENT_SCHEDULE_INSTRUCTIONS.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"mainloop event schedule instruction changed at {address:#x}: {actual_word:#010x}")
        target = branch_target(binary, segments, address)
        if target != mainloop_targets[address]:
            raise ValueError(f"mainloop event schedule call target changed at {address:#x}: {target:#x}")
        mainloop_schedule[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(root_mainloop_body, address, "BL"),
            "call_target": f"0x{target:08X}",
        }
    recruitment_event_evidence = {
        "status": "STATICALLY_MAPPED_AND_PARTIALLY_PROTOTYPE_INTEGRATED",
        "consumer": {
            "method": "root.dayevent()",
            "event_list": "root.events at +0xD0; examines entry 0",
            "event_key": "event164",
            "prompt_call": "root.showaskwhitname(System.String[], doevent, yesPayload, doevent, noPayload, 0)",
            "payload_roles": [
                "slot 0: event164",
                "slot 1: initiating caller person ID (X19)",
                "slot 2: new person ID returned by root.creatperson into X20",
                "slot 3: selected revenge target ID retained in X23 and stored at [newPerson+0x40]",
            ],
            "prompt_resource_order": [
                "eventt1640",
                "name of the new person in payload slot 2",
                "eventt1641",
                "name of the selected target in payload slot 3",
                "eventt1642",
            ],
            "callbacks": {
                "yes": {"method": "root.doevent", "payload": [165, "newPersonId", "callerId"]},
                "no": {"method": "root.doevent", "payload": [166, "newPersonId", "callerId"]},
            },
            "queue_lifecycle": {
                "prompt_call": "root.showaskwhitname at 0x00B93D4C",
                "after_prompt_call": "root.dayevent reloads root.events at 0x00B93D50",
                "dequeue_call": "List<String[]>.RemoveAt(0) at 0x00B93D60",
                "semantics": "the event queue head is removed immediately after the prompt is opened; callback payloads are passed separately to the UI handler",
                "cpp2il_generic_list_txt_sha256": generic_list_dump_hash,
            },
            "scheduling": {
                "method": "root.mainloop0()",
                "addday_call": "root.addday at 0x00BCD444",
                "dayevent_call": "root.dayevent at 0x00BCD44C, immediately after root.addday",
                "event_availability": "event164 is enqueued during person.adday called from root.addday before this root.dayevent invocation; earlier queued records can precede it",
                "instruction_evidence": mainloop_schedule,
                "root_dump_sha256": root_dump_hash,
            },
            "dispatcher_callsite_census": dayevent_dispatch_census,
            "dispatcher_key_census": dayevent_queue_key_dispatch,
            "queue_producer_callsite_census": root_addevent_dispatch_census,
            "generic_list_add_field_offset_census": generic_list_add_census,
            "direct_queue_writer_evidence": direct_queue_writer_evidence,
            "queue_producer_key_map": queue_producer_key_map,
            "additional_direct_producer_payloads": additional_direct_producer_payloads,
            "modeled_browser_prompt_arbitration": {
                "collections": [
                    "pendingNativeMasterDeaths",
                    "pendingNativeAutoRecruitments",
                    "pendingNativeBirths",
                    "pendingNativeGuestRelationshipProposals",
                    "pendingNativeRelationshipProposals",
                ],
                "ordering": "enqueueNativePrompt assigns one monotonic nativePromptOrder across these five modeled collections; the UI sorts their current heads and renders one prompt at a time",
                "unmodeled_native_queue_behavior": "all nine direct root.addevent callsites are mapped to their index-zero keys, plus the root.ctoday job1dead List.Add writer; the hash-pinned corpus scan found only these two nearby root.events +0xD0 List.Add receiver flows, while gameend has no producer among the identified paths. Indirect/reflective/serialized mutation, full payload-to-handler coverage, and effects beyond the five modeled browser collections remain unestablished",
            },
            "resources": recruitment_resource_text,
            "resource_export_sha256": resource_export_hash,
        },
        "outcomes": {
            "accept": {
                "dispatch_code": 165,
                "new_person": ["person.set_live(true)", "person.setmaster(callerId)", "person.itemtohome()"],
                "global_history": "root.addhistorya receives the event payload",
                "personal_history": [
                    {"person": "caller", "payload": [165, "newPersonId", "callerId"], "text_keys": ["eventt1650", "eventt1651"]},
                    {"person": "newPerson", "payload": [167, "age", "revengeTargetId", "callerId"], "text_keys": ["eventt1670", "eventt1671", "eventt1672"]},
                ],
            },
            "decline": {
                "dispatch_code": 166,
                "new_person": [
                    "person.setfriends(callerId)",
                    "person.set_live(true)",
                    "person.set_guest(true)",
                    "person.set_fami(truncate(Random.Range(4.0f, 6.99f)))",
                    "root.guestevent(newPerson)",
                ],
                "global_history": "root.addhistorya receives the event payload",
                "personal_history": [
                    {"person": "caller", "payload": [166, "newPersonId", "callerId"], "text_keys": ["eventt1660", "eventt1661"]},
                ],
            },
        },
        "instructions": recruitment_event_bodies,
        "limitations": [
            "This route is statically mapped from hash-pinned ARM64 and Cpp2IL listings; the original UI was not replayed interactively in this increment.",
            "The complete direct root.dayevent callsite inventory is pinned over the 161-file Assembly-CSharp ISIL .txt corpus; no original-runtime interaction was replayed to verify how each caller presents a queued prompt.",
            "Ten direct root.dayevent StringLiteral comparison keys, all nine direct root.addevent callsites and their index-zero keys, and the separate root.ctoday direct List<String[]>.Add writer for job1dead are pinned. A 161-file hash-pinned scan of 477 direct calls to the shared List<T>.Add body found only the root.addevent and root.ctoday root.events receiver flows; the identified paths do not produce gameend. Indirect/reflective/serialized mutation, remaining array payload fields and handler parity, native queue persistence across save/reload, Unity RNG, complete equipment generation, and original-runtime UI parity remain unresolved.",
        ],
    }
    ui_path_uses = {}
    for name, site in UI_PATH_FIND_SITES.items():
        ui_body = ui_path_bodies[name]
        raw_words = {}
        for pc_key, word_key, expected_text in (
            ("adrp", "adrp_word", "ADRP X8"),
            ("add", "add_word", "ADD X8, X8"),
            ("load", "load_word", "LDR X1, [X8]"),
        ):
            pc = site[pc_key]
            actual_word = instruction_word(binary, segments, pc)
            if actual_word != site[word_key]:
                raise ValueError(f"{name} ARM64 word changed at {pc:#x}: {actual_word:#010x}")
            raw_words[f"0x{pc:08X}"] = {
                "raw_arm64_word": f"0x{actual_word:08X}",
                "isil": require_instruction(ui_body, pc, expected_text),
            }
        page = adrp_target(binary, site["adrp"], 8)
        slot = add_target(binary, site["add"], 8, page)
        if slot != ui_path_slot:
            raise ValueError(f"{name} loads a different UI path string slot: {slot:#x}")
        for pc_key, target_key, expected_token in (
            ("component_transform_call", "component_transform_target", "BL"),
            ("transform_call", "transform_target", "BL"),
        ):
            pc = site[pc_key]
            if branch_target(binary, segments, pc) != site[target_key]:
                raise ValueError(f"{name} call target changed at {pc:#x}")
            raw_words[f"0x{pc:08X}"] = {
                "raw_arm64_word": f"0x{instruction_word(binary, segments, pc):08X}",
                "isil": require_instruction(ui_body, pc, expected_token),
                "call_target": f"0x{site[target_key]:08X}",
            }
        require_instruction(component_transform_body, site["component_transform_target"], "STP")
        require_instruction(transform_find_body, site["transform_target"], "STP")
        if "Call Component.get_transform" not in ui_body or "Call Transform.Find, X0, X1" not in ui_body:
            raise ValueError(f"{name} no longer resolves the literal through Component.get_transform/Transform.Find")
        ui_path_uses[name] = {
            "method": site["signature"],
            "global_string_slot_va": f"0x{slot:08X}",
            "string_literal_index": ui_path_index,
            "transform_find_call": f"0x{site['transform_call']:08X}",
            "transform_find_target_signature": "UnityEngine.Transform Find(System.String n)",
            "component_get_transform_call": f"0x{site['component_transform_call']:08X}",
            "component_get_transform_target_signature": "UnityEngine.Transform get_transform()",
            "operation": "passes the shared StringLiteral as Transform.Find's path after obtaining a Component transform",
            "raw_evidence": raw_words,
        }
    root_events_read_word = instruction_word(binary, segments, 0x00B934F8)
    if root_events_read_word != 0xF9406A60:
        raise ValueError(f"root.dayevent root.events field load changed: {root_events_read_word:#010x}")
    require_instruction(root_dayevent_body, 0x00B934F8, "LDR X0, [X19 + 0xD0]")
    dayevent_direct_find_calls = []
    for match in re.finditer(r"^\s*0x([0-9A-Fa-f]+)\s+BL 0x[0-9A-Fa-f]+", root_dayevent_body, re.MULTILINE):
        pc = int(match.group(1), 16)
        if branch_target(binary, segments, pc) == 0x016F8F94:
            dayevent_direct_find_calls.append(f"0x{pc:08X}")
    if dayevent_direct_find_calls:
        raise ValueError(f"root.dayevent now directly calls Transform.Find at {dayevent_direct_find_calls}")
    for address in (0x00B1582C, 0x00B15848):
        require_instruction(int32_tostring_body, 0x00F5955C, "STP")
        if branch_target(binary, segments, address) != 0x00F5955C:
            raise ValueError(f"event ID conversion call target changed at {address:#x}")
    low_half_event_evidence["array_value_conversions"] = {
        "caller_id": "person.id at +0x28 -> System.Int32.ToString() at 0x00F5955C -> array[1]",
        "created_person_id": "new person.id at +0x28 -> System.Int32.ToString() at 0x00F5955C -> array[2]",
        "fixed_array_value": "resolved IL2CPP StringLiteral -> array[0]",
    }
    low_half_event_evidence["fixed_string_literal"] = {
        "global_slot_va": f"0x{event_literal_slot:08X}",
        "encoded_usage": f"0x{event_literal_handle:08X}",
        "usage_kind": event_literal_usage_kind,
        "metadata_string_literal_index": event_literal_index,
        "metadata_data_index": event_literal_data_index,
        "utf8_byte_length": event_literal_byte_length,
        "text": event_literal,
        "global_metadata_sha256": metadata_hash,
        "reference_instructions": ["0x00B1580C", "0x00B15814"],
        "consumer": "root.dayevent() compares root.events[0] with event51 at 0x00B9381C-0x00B93830, builds the eventt510/eventt511/eventt512 prompt, and supplies event52/event53 callbacks; event71/event72 are a separate event71 key branch",
    }
    low_half_event_evidence["separate_ui_path_literal"] = {
        "global_slot_va": f"0x{ui_path_slot:08X}",
        "encoded_usage": f"0x{ui_path_handle:08X}",
        "usage_kind": ui_path_usage_kind,
        "metadata_string_literal_index": ui_path_index,
        "metadata_data_index": ui_path_data_index,
        "utf8_byte_length": ui_path_byte_length,
        "text": ui_path_literal,
        "global_metadata_sha256": metadata_hash,
        "consumers": ["root.showcrect00", "root.showjob1"],
        "relationship_to_event51": "separate string slot, separate metadata literal, and separate native uses",
    }
    low_half_event_evidence["shared_ui_path_uses"] = ui_path_uses
    low_half_event_evidence["event_ui_flow_boundary"] = {
        "events_consumer_method": "root.dayevent()",
        "events_consumer_entry": "0x00B93298",
        "root_events_read": {
            "address": "0x00B934F8",
            "raw_arm64_word": f"0x{root_events_read_word:08X}",
            "isil": require_instruction(root_dayevent_body, 0x00B934F8, "LDR X0, [X19 + 0xD0]"),
        },
        "direct_transform_find_call_sites": dayevent_direct_find_calls,
        "interpretation": "root.dayevent reads root.events and consumes the event51 key through its prompt branch; crect0/content/block0 is a separate Transform.Find path literal used by showcrect00/showjob1",
        "root_dump_sha256": root_dump_hash,
    }
    root_addevent_evidence = {}
    for address, expected_word in ROOT_ADDEVENT_INSTRUCTIONS.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"root.addevent ARM64 word changed at {address:#x}: {actual_word:#010x} != {expected_word:#010x}")
        root_addevent_evidence[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(root_addevent_body, address, ""),
        }
    root_list_add_target = unconditional_branch_target(binary, segments, 0x00BD595C)
    common_epilogue_target = unconditional_branch_target(binary, segments, 0x00B15870)
    if root_list_add_target != 0x00B29F14:
        raise ValueError("root.addevent List<String[]> append target changed")
    if common_epilogue_target != 0x00B0D37C:
        raise ValueError("low-half event branch no longer returns to the common adday epilogue")
    root_addevent_evidence["0x00BD595C"]["branch_target"] = f"0x{root_list_add_target:08X}"

    apprenticescount_evidence = {}
    for address, expected_word in APPRENTICESCOUNT_INSTRUCTIONS.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(f"apprenticescount ARM64 word changed at {address:#x}: {actual_word:#010x} != {expected_word:#010x}")
        isil = require_instruction(apprenticescount_body, address, "")
        apprenticescount_evidence[f"0x{address:08X}"] = {"raw_arm64_word": f"0x{actual_word:08X}", "isil": isil}
    checklive_target = branch_target(binary, segments, 0x00B40A78)
    get_item_target = branch_target(binary, segments, 0x00B40A64)
    if checklive_target != 0x00B727B0 or get_item_target != 0x00D0192C:
        raise ValueError("apprenticescount no longer gets each ID and filters it through root.checklive")
    apprenticescount_evidence["0x00B40A64"]["call_target"] = f"0x{get_item_target:08X}"
    apprenticescount_evidence["0x00B40A78"]["call_target"] = f"0x{checklive_target:08X}"

    chance_7200_bits = (((instruction_word(binary, segments, 0x00B1371C) >> 5) & 0xFFFF) << 16
                       | ((instruction_word(binary, segments, 0x00B13718) >> 5) & 0xFFFF))
    if chance_7200_bits != 0x3911A2B4 or struct.pack("<f", 1 / 7200) != struct.pack("<I", chance_7200_bits):
        raise ValueError("1/7200 float32 threshold changed")
    family_probability = double_literal(binary, segments, 0x00B138C4, 0x00B138C8, 9)
    family_split = double_literal(binary, segments, 0x00B139B8, 0x00B139BC, 0)
    if family_probability["float64"] != 0.1 or family_split["float64"] != 0.4:
        raise ValueError("post-creation family/equipment probability literals changed")
    range_literals = {
        "creator_level_upper": float_from_movz_movk(binary, segments, 0x00B137E8, 0x00B137EC),
        "tag5_equipment_upper": float_from_movz_movk(binary, segments, 0x00B13928, 0x00B1392C),
        "family2_equipment_upper": float_from_movz_movk(binary, segments, 0x00B156CC, 0x00B156D0),
        "sublevel_upper": float_from_movz_movk(binary, segments, 0x00B1576C, 0x00B15770),
    }
    expected_ranges = {"creator_level_upper": 4.99, "tag5_equipment_upper": 6.99,
                       "family2_equipment_upper": 5.99, "sublevel_upper": 7.99}
    for name, expected in expected_ranges.items():
        if struct.pack("<f", range_literals[name]["float32"]) != struct.pack("<f", expected):
            raise ValueError(f"float range literal {name} changed")

    game_source = (PROJECT / "src/game.mjs").read_text(encoding="utf-8")
    ui_source = (PROJECT / "src/main.mjs").read_text(encoding="utf-8")
    engine_tests = (PROJECT / "test/native-autorecruitment.test.mjs").read_text(encoding="utf-8")
    ui_tests = (PROJECT / "test/ui.test.mjs").read_text(encoding="utf-8")
    condition_constructor_path = PROJECT / "research/evidence/native-legacy-creation-analysis.json"
    condition_constructor_report = json.loads(condition_constructor_path.read_text(encoding="utf-8"))
    if condition_constructor_report.get("target", {}).get("unityframework_sha256") != EXPECTED_UNITY_SHA256:
        raise ValueError("condition constructor evidence belongs to a different UnityFramework build")
    condition_constructor = condition_constructor_report.get("condition_constructor", {})
    condition_array_defaults = {
        key: value.get("values")
        for key, value in condition_constructor.get("arrays", {}).items()
        if key in ("c0", "c1", "c2", "c3", "c4")
    }
    expected_condition_defaults = {
        "c0": [1, 1],
        "c1": [1] * 8,
        "c2": [1] * 8,
        "c3": [1] * 9,
        "c4": [1] * 6,
    }
    if condition_constructor.get("entry") != "0x00B33C04" or condition_array_defaults != expected_condition_defaults:
        raise ValueError("cond..ctor c0-c4 defaults no longer match the generated equipment projection")
    event81_value_candidate_rows = additional_direct_producer_payloads["event81"]["elements"][2]["value_origin_candidates"]
    event81_payload_slice_gate = (
        additional_direct_producer_payloads["event81"]["array_length"] == 3
        and additional_direct_producer_payloads["event113"]["array_length"] == 3
        and additional_direct_producer_payloads["event113"]["elements"][2]["value"] == "person._pet.ToString()"
        and [row["store_address"] for row in event81_value_candidate_rows] == ["0x00B185AC", "0x00B188C8", "0x00B1BA6C"]
        and [row["semantic_value"] for row in event81_value_candidate_rows] == [
            "initial no-candidate sentinel",
            "first qualifying enumerated KeyValuePair<Int32, person>.Key (person ID) from dns.persons0",
            "id of a person returned by root.creatperson",
        ]
        and "candidate_search" in additional_direct_producer_payloads["event81"]
        and additional_direct_producer_payloads["event81"]["candidate_search"]["scan_gate"]
            == "Random.value < 0.7; a value >= 0.7 branches past the persons0 scan"
    )
    event81_candidate_search_report = additional_direct_producer_payloads["event81"]["candidate_search"]
    event81_selector_and_append_gate = (
        event81_candidate_search_report["adday_entry_gates"]["required"]
            == ["source.age >= 15", "source.onevent == false", "source._leave == false"]
        and event81_candidate_search_report["adday_entry_gates"]["preselector_random_callsite_census"]["static_callsite_count"]
            == 135
        and event81_candidate_search_report["adday_entry_gates"]["pre_selector_side_effects"]
            == [
                "dns.rejobt(source._job) is computed and retained before candidate selection",
                "source.clearenemy()",
                "source.clearrefriends()",
                "source.clearfriends()",
            ]
        and event81_candidate_search_report["generated_person_branch"]["factory_gate"]
            == "(dns.rejobt(source._job) | 2) == 2, so the mapped result must be 0 or 2"
        and event81_candidate_search_report["generated_person_branch"]["mapper_result"]
            == "signed n < 10 returns n; 10 <= n <= 99 returns 0; n >= 100 returns floor((n & 0xFF) / 10)"
        and event81_candidate_search_report["event81_append_gate"]["parent_match_probability"]["float32_bits"]
            == "0x3F4CCCCD"
        and any("candidate.get_sex() != source.get_sex()" in condition for condition in event81_candidate_search_report["event81_append_gate"]["required_before_append"])
        and any("candidate.partner == -1" in condition for condition in event81_candidate_search_report["event81_append_gate"]["required_before_append"])
        and any("candidate._guest == false; guest candidates branch to a different handler path" in condition for condition in event81_candidate_search_report["event81_append_gate"]["required_before_append"])
        and event81_candidate_search_report["event81_append_gate"]["payload"]
            == ["event81", "source.id.ToString()", "selected candidate ID.ToString()"]
    )
    integration_checks = {
        "checklive_filtered_persons0_snapshot": "const nativePersons0 = xunStartPeople.filter((person) => isNativeCheckliveEligible(person, game));" in game_source,
        "strict_probability_and_capacity_gates": "NATIVE_AUTO_RECRUITMENT_CHANCE = Math.fround(1 / 7200)" in game_source
            and "NATIVE_AUTO_RECRUITMENT_APPRENTICE_LIMITS" in game_source,
        "b13844_creator_and_event51_event164_branches": "const highBranchSample = drawValue();" in game_source
            and "const highBranchRoll = nativeFloat(highBranchSample.value);" in game_source
            and "const pendingEvent = {\n      eventId: 51," in game_source
            and "candidate.fami !== 7 || candidate.alive !== true" in game_source
            and "candidate.nativeLevelL >= 2" in game_source
            and "person.enemy0 = target.id" in game_source
            and "eventId: 164," in game_source
            and "event164 offer can be saved" in engine_tests,
        "native_event81_selector_and_append_gate": event81_selector_and_append_gate,
        "root_createquip_generation_and_setequip_slots": "function createNativeAutoRecruitmentEquipment" in game_source
            and "generateNativeEquipmentEffects(selectedCategory.id, level, rng)" in game_source
            and "generateNativeEquipmentConditionC1(level, rng)" in game_source
            and "allocateNativeEquipmentRecordId(game, selectedCategory.id, level)" in game_source
            and "nativeAutoRecruitmentEquipmentIds: generatedEquipment.map(({ id }) => id)" in game_source
            and "person.equipmentIds[item.categoryId] = item.id" in game_source,
        "equip_initname_suffix_draw_order_and_name_construction": "const firstIndex = nativeIntRange(rng, 0, suffixPool.length);" in game_source
            and "const secondIndex = nativeIntRange(rng, 0, suffixPool.length);" in game_source
            and "`${EQUIPMENT_TIERS[level]}${category.subtype}·${firstSuffix}${secondSuffix}`" in game_source
            and "nativeNameCoverage: 'verified-equip-initname-name-format'" in game_source,
        "native_equipment_empty_face_metadata": "facekey: []," in game_source
            and "facevalue: []," in game_source
            and equipment_face_metadata_evidence["status"] == "PASS_HASH_PINNED_EMPTY_FACE_METADATA",
        "native_equipment_field_defaults": "onchange: false," in game_source
            and "tempcan: false," in game_source
            and "soulname: nativeName.soulname," in game_source
            and equipment_native_field_projection["status"] == "PASS_HASH_PINNED_AUTORECRUIT_EQUIPMENT_NATIVE_FIELD_PROJECTION",
        "native_equipment_condition_defaults": "nativeConditions: {" in game_source
            and "c0: [1, 1]," in game_source
            and "c2: Array(8).fill(1)," in game_source
            and "c3: Array(9).fill(1)," in game_source
            and "c4: Array(6).fill(1)," in game_source
            and "equip.createquip preserves constructor defaults and applies the native c0 marker for subtype 0" in engine_tests,
        "event164_persisted_callback_queue": "pendingNativeAutoRecruitments" in game_source
            and "export function resolveNativeAutoRecruitment" in game_source,
        "shared_fifo_prompt_arbitration": all(name in game_source for name in (
            "pendingNativeMasterDeaths", "pendingNativeAutoRecruitments", "pendingNativeBirths",
            "pendingNativeGuestRelationshipProposals", "pendingNativeRelationshipProposals",
        )) and "nativePromptSequence = Math.max(previousSequence, highestOrder) + 1" in game_source
            and "queued.sort((left, right) => {" in ui_source
            and "leftOrder - rightOrder" in ui_source
            and "job1dead and modeled relationship prompts render in shared FIFO queue order" in ui_tests,
        "native_dayevent_queue_keys": [item["key"] for item in dayevent_queue_key_dispatch["keys"]] == [
            "job1dead", "gameend", "event34", "event51", "event71", "event78", "event81",
            "event113", "event145", "event164",
        ] and dayevent_queue_key_dispatch["direct_string_comparison_count"] == 10,
        "native_root_addevent_producer_census": root_addevent_dispatch_census["direct_call_count"] == 9
            and sum(call["method"] == "System.Void addday()" for call in root_addevent_dispatch_census["callsites"]) == 8
            and sum(call["method"] == "System.Void leaveevent()" for call in root_addevent_dispatch_census["callsites"]) == 1,
        "native_root_events_ctoday_direct_writer": direct_queue_writer_evidence["producer_method"] == "root.ctoday()"
            and direct_queue_writer_evidence["string_literal"] == "job1dead"
            and direct_queue_writer_evidence["append_call"] == "0x00BCFFE0 -> List<String[]>.Add",
        "native_root_addevent_producer_key_map": len(queue_producer_key_map["direct_root_addevent_keys"]) == 9
            and queue_producer_key_map["dispatch_keys_without_identified_writer"] == ["gameend"],
        "native_root_events_direct_add_writer_census": generic_list_add_census["direct_add_call_count"] == 477
            and generic_list_add_census["files_scanned"] == ASSEMBLY_ISIL_FILE_COUNT
            and {(row["method"], row["add_call"]) for row in generic_list_add_census["root_events_direct_append_paths"]}
                == {("System.Void ctoday()", "0x00BCFFE0"), ("System.Void addevent(System.String[] temp)", "0x00BD595C")},
        "native_event81_event113_payload_field_slices": event81_payload_slice_gate,
        "event165_itemtohome_ownership_and_effect_refresh": "const itemToHome = applyNativeItemToHome(game, person)" in game_source
            and "masterRosterUpdated: masterTransition.masterRosterUpdated, itemToHome," in game_source
            and "event165 calls itemtohome after assigning the new disciple to its master" in engine_tests
            and "itemtohome clears and rebuilds the equipment effect vector from the generated equipment" in engine_tests,
        "localized_decision_modal": "native-choice-panel" in ui_source
            and "resolve-native-auto-recruitment" in ui_source,
        "engine_and_ui_regressions": "event164 offer can be saved" in engine_tests
            and "event164 renders a resumable" in ui_tests,
    }
    if not all(integration_checks.values()):
        missing = [name for name, passed in integration_checks.items() if not passed]
        raise ValueError(f"prototype recruitment integration checks failed: {missing}")
    equipment_report_paths = [
        "research/evidence/equipment-generation-analysis.json",
        "research/evidence/native-equipment-condition-generation-analysis.json",
        "research/evidence/native-equipment-slots-analysis.json",
        "research/evidence/native-legacy-creation-analysis.json",
    ]
    equipment_reports = []
    for relative_path in equipment_report_paths:
        report_path = PROJECT / relative_path
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if not isinstance(report, dict):
            raise ValueError(f"equipment source report is not an object: {relative_path}")
        equipment_reports.append({
            "path": relative_path,
            "sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
        })
    equipment_slots_report = json.loads(
        (PROJECT / "research/evidence/native-equipment-slots-analysis.json").read_text(encoding="utf-8")
    )
    equipment_slot_count = equipment_slots_report.get("native_layout", {}).get("slot_count")
    slot_rows = equipment_slots_report.get("category_mapping", {}).get("prototype_mapping", [])
    expected_category_slots = [
        {"slot": category_id, "category_id": category_id}
        for category_id in range(5)
    ]
    actual_category_slots = [
        {"slot": row.get("slot"), "category_id": row.get("category_id")}
        for row in slot_rows
    ]
    if equipment_slot_count != 5 or actual_category_slots != expected_category_slots:
        raise ValueError(f"equipment slot/category inventory changed: {equipment_slot_count}, {actual_category_slots}")
    equipment_slot_instruction_evidence = {}
    for address, expected_word in EQUIPMENT_TYPE_SLOT_INSTRUCTIONS.items():
        actual_word = instruction_word(binary, segments, address)
        if actual_word != expected_word:
            raise ValueError(
                f"equipment type-to-slot ARM64 word changed at {address:#x}: "
                f"{actual_word:#010x} != {expected_word:#010x}"
            )
        method = person_setequip_body if address >= 0x00B30000 else body
        token = (
            "STR W2" if address == 0x00B3F4D4 else
            "ADD X8" if address == 0x00B3F4D0 else
            "B.LS" if address == 0x00B3F4CC else
            "CMP" if address == 0x00B3F4C8 else
            "LDR W9" if address == 0x00B3F4C4 else
            "LDR X8" if address == 0x00B3F4BC else
            "BL" if address in {0x00B139B4, 0x00B15758} else
            "LDR W1" if address in {0x00B139A4, 0x00B15748} else
            "LDR W2"
        )
        # The two setter BL instructions are also pinned in CALLS, which maps
        # them to person.setequip at 0x00B3F4B0.
        if address in {0x00B139B4, 0x00B15758}:
            if CALLS.get(address) != 0x00B3F4B0:
                raise ValueError(f"auto-recruit setter call target changed at {address:#x}")
        equipment_slot_instruction_evidence[f"0x{address:08X}"] = {
            "raw_arm64_word": f"0x{actual_word:08X}",
            "isil": require_instruction(method, address, token),
        }
    equipment_type_slot_mapping = {
        "status": "PASS_HASH_PINNED_TYPE_TO_NATIVE_SLOT_DATAFLOW",
        "coverage": "Both mapped root.adday auto-recruit equipment branches.",
        "field_sources": {
            "equip.type": {"offset": "0x2C", "source": "hash-pinned equip.cs"},
            "myobj.id": {"offset": "0x10", "source": "hash-pinned myobj.cs; equip inherits myobj"},
            "person.equip": {"offset": "0xC8", "length": equipment_slot_count, "source": "native-equipment-slots-analysis.json"},
        },
        "callsite_dataflow": [
            {
                "type_load": "0x00B139A4",
                "item_id_load": "0x00B139A8",
                "setter_call": "0x00B139B4",
                "setter_target": "0x00B3F4B0",
            },
            {
                "type_load": "0x00B15748",
                "item_id_load": "0x00B1574C",
                "setter_call": "0x00B15758",
                "setter_target": "0x00B3F4B0",
            },
        ],
        "setter_effect": "person.setequip compares argument type with person.equip[].Count and branches on an out-of-range index; for an in-range index it stores argument id0 at the backing-array element selected by type.",
        "conclusion": "For both auto-recruitment branches, the created equip.type value is passed unchanged as the person.equip[] index; numeric equipment category ID therefore equals native slot index on this route.",
        "limitations": "This static call/dataflow proof does not verify the original serialized equipment UI callback, displayed localized label mapping, or controlled in-app equipping behavior.",
        "pinned_instructions": equipment_slot_instruction_evidence,
        "pinned_setter_calls": {
            "0x00B139B4": {"target": "0x00B3F4B0", "isil": anchored["0x00B139B4"]["isil"]},
            "0x00B15758": {"target": "0x00B3F4B0", "isil": anchored["0x00B15758"]["isil"]},
        },
        "cpp2il_equip_fields_sha256": equip_fields_hash,
        "cpp2il_myobj_fields_sha256": myobj_fields_hash,
        "unityframework_sha256": binary_hash,
        "cpp2il_person_sha256": dump_hash,
        "native_slot_analysis_sha256": next(
            row["sha256"] for row in equipment_reports if row["path"] == "research/evidence/native-equipment-slots-analysis.json"
        ),
    }
    prototype_integration = {
        "status": "PARTIAL_AUTO_RECRUITMENT_AND_EVENT164_INTEGRATED",
        "checks": integration_checks,
        "scope": "The browser prototype integrates the mapped B13710 to root.creatperson call at 0x00B13844 for known fields and side effects, including the low-half event51 path and high-half event164 revenge-target scan and pending callback. It uses a checklive-filtered xun-start persons0 snapshot, models the strict 1/7200 and 10/count gates and known apprentice capacity, creates recovered root.createquip category/effect/condition/native-ID records at their mapped draw positions, and writes each returned ID into the native slot selected by the created equip.type. Generated equipment carries the exact cond..ctor c0-c4 defaults and recovered c1 array, so accepting event164 follows the mapped event165 person.itemtohome callback through known ownership transfer and equipment effect-vector rebuilding. The browser also assigns a shared monotonic nativePromptOrder across its five modeled callback collections and renders only the earliest modeled head. Ten direct root.dayevent keys, all nine direct root.addevent callsites with their index-zero keys, and the separate root.ctoday job1dead direct List.Add writer are hash-pinned. The 161-file direct List<T>.Add census found only these two root.events receiver flows; the identified paths do not produce gameend. Indirect/reflective/serialized mutation, remaining payload fields and handler parity, native queue persistence, complete generated-person parity, Unity RNG state, and original-runtime UI behavior remain open.",
        "equipment_generation": {
            "status": "PARTIAL_ROOT_CREATEQUIP_PATH_INTEGRATED",
            "implemented": [
                "Native category selection and category-scoped level × 10000 equipment ID allocation with duplicate avoidance.",
                "Eleven effect slots, recovered effect values, exact cond..ctor defaults for c0-c4, and the generated native condition c1 vector.",
                "Persistent item records and person.setequip category-slot writes; repeated same-category calls replace only the later slot reference.",
                "The recovered native name prefix order (tier then localized subtype), plus both equip.initname suffix draws.",
                "Generation occurs before the native level_s and subsequent event-branch random draws.",
            ],
            "name_generation": {
                "status": "PASS_HASH_PINNED_PREFIX_SEPARATOR_AND_SUFFIX_POOL_INTEGRATED",
                "method_chain": ["root.createquip", "equip.get_name", "equip.initname", "root.savenewequip"],
                "verified_name_sequence": "mlevel{equip.level} + equip{equip.type}{equip.type1} + · + two soulname entries",
                "decoded_string_literals": equipment_name_literals,
                "suffix_random_draws": 2,
                "suffix_draw_evidence": equipment_name_draw_evidence,
                "suffix_pool": {
                    "localization_key": equipment_name_literals["suffix_pool_key"]["literal"],
                    "delimiter": equipment_name_literals["split_delimiter"]["literal"],
                    "entries": len(soulname_pool),
                    "unique_entries": len(set(soulname_pool)),
                    "duplicate_index_weights": duplicate_pool_entries,
                    "preserve_duplicate_indices": True,
                    "resource_export_sha256": resource_export_hash,
                },
                "saved_native_name_sample_corroboration": native_name_sample_corroboration,
                "cpp2il_equip_txt_sha256": equip_dump_hash,
                "remaining": "Unity global RNG state parity remains unverified; the key, localized pool, delimiter, separator, name order, and two integer-draw positions are mapped.",
            },
            "face_metadata": equipment_face_metadata_evidence,
            "native_field_projection": equipment_native_field_projection,
            "native_condition_constructor_defaults": {
                "status": "PASS_HASH_PINNED_COND_CTOR_C0_C4_DEFAULTS",
                "method": condition_constructor.get("method"),
                "entry": condition_constructor.get("entry"),
                "values": expected_condition_defaults,
                "source_report": "research/evidence/native-legacy-creation-analysis.json",
                "source_report_sha256": hashlib.sha256(condition_constructor_path.read_bytes()).hexdigest(),
            },
            "type_to_native_slot_mapping": equipment_type_slot_mapping,
            "saved_native_equipment_field_corroboration": native_equipment_field_corroboration,
            "evidence_reports": equipment_reports,
            "remaining": [
                "Unity Random stream parity and remaining root.creatperson fields are unresolved.",
                "The original serialized equipment UI callback, displayed category labels, and controlled original-app equip interaction remain unverified.",
            ],
        },
        "remaining": [
            "The event51 prompt and event52/event53 callback state transitions are integrated in the browser prototype; exact dynamic info<id>/name<id> resource lookup and the callback personal-history tail remain partial.",
            "Unity RNG state and remaining root.creatperson field parity are not reproduced.",
            "Ten direct root.dayevent comparison keys, the index-zero key for each of nine direct root.addevent callsites, and the separate root.ctoday job1dead direct List.Add writer are evidenced. The 161-file direct List<T>.Add census found only the root.addevent and root.ctoday root.events receiver flows; neither identified path produces gameend. Indirect/reflective/serialized mutation, remaining payload fields and handler parity, native save/reload persistence, and full caller-context behavior remain unresolved.",
            "Native roster entries omitted by the browser import mapping and controlled original-app behavior remain unverified.",
        ],
    }

    result = {
        "status": "PASS_HASH_PINNED_PARTIAL_AUTORECRUITMENT_ROUTE",
        "target": {
            "app": "/Applications/建立门派.app",
            "framework_path": TARGET,
            "unityframework_sha256": binary_hash,
            "global_metadata_sha256": metadata_hash,
            "cpp2il_person_txt_sha256": dump_hash,
            "cpp2il_root_txt_sha256": root_dump_hash,
            "cpp2il_equip_txt_sha256": equip_dump_hash,
            "cpp2il_equip_fields_cs_sha256": equip_fields_hash,
            "cpp2il_dns_txt_sha256": dns_dump_hash,
            "cpp2il_loadoldsave_txt_sha256": oldsave_dump_hash,
            "cpp2il_dictionary_txt_sha256": dictionary_dump_hash,
            "cpp2il_keyvaluepair_txt_sha256": keyvaluepair_dump_hash,
            "cpp2il_int32_txt_sha256": int32_dump_hash,
            "cpp2il_transform_txt_sha256": transform_dump_hash,
            "cpp2il_component_txt_sha256": component_dump_hash,
            "cpp2il_random_txt_sha256": random_dump_hash,
            "cpp2il_generic_list_txt_sha256": generic_list_dump_hash,
            "resource_export_sha256": resource_export_hash,
        },
        "method": "person.addday()",
        "route": {
            "entry": "0x00B13710",
            "creation_call": "0x00B13844",
            "fallback_exit": "0x00B139DC",
            "one_in_7200_gate": {
                "random_value_call": "0x00B13714",
                "threshold_float32": struct.unpack("<f", struct.pack("<I", chance_7200_bits))[0],
                "threshold_bits": f"0x{chance_7200_bits:08X}",
                "continues_when": "Random.value < float32(1/7200); equality and larger values branch to 0x00B139DC",
            },
            "population_gate": {
                "random_value_call": "0x00B13730",
                "count_call": "0x00B13764",
                "threshold": "10.0f / Dictionary.Count",
                "continues_when": "saved Random.value < threshold; equality and larger values branch to 0x00B139DC",
                "count_receiver_identity": "dns.persons0: Dictionary<Int32, person>, static field +0x38",
                "count_receiver_address": "0x00B13750 loads [dns.static_fields + 0x38] after resolving the dns TypeInfo global at 0x1E3ACB0",
                "count_receiver_type_info": population_typeinfo,
                "count_receiver_field_declaration": persons0_declaration,
            "count_semantics": "Dictionary live-entry Count after root.ctoday rebuilds persons0 from persons entries whose IDs pass root.checklive",
                "registry_lifecycle": {
                    "status": "CHECKLIVE_FILTERED_PERSONS_REBUILT_EACH_MAINLOOP",
                    "declarations": {
                        "persons": persons_declaration,
                        "persons0": persons0_declaration,
                    },
                    "type_info_resolution": registry_typeinfo,
                    "initializer": {
                        "method": "dns..cctor()",
                        "persons_dictionary_constructor": "0x00B2DDA8 -> Dictionary<Int32, person>..ctor() at 0x00CBF3DC",
                        "persons_field_store": "0x00B2DDB4 -> dns static field +0x30",
                        "persons0_dictionary_constructor": "0x00B2DDD0 -> separate Dictionary<Int32, person>..ctor() at 0x00CBF3DC",
                        "persons0_field_store": "0x00B2DDDC -> dns static field +0x38",
                        "interpretation": "dns.persons and dns.persons0 are separately allocated dictionary instances",
                    },
                    "mapped_creator_insert": {
                        "method": "root.creatperson(System.Int32 type, System.Int32 level)",
                        "receiver": "dns.persons at static field +0x30",
                        "key": "the generated person ID retained in W20",
                        "value": "the generated person instance retained in X19",
                        "dictionary_set_item": "0x00B56308 -> Dictionary.set_Item at 0x00CC0444",
                        "scope": "This pinned insertion site targets persons; it does not establish that persons0 has the same members.",
                    },
                    "independent_clear_paths": {
                        "root.varinit": {
                            "persons_clear": "0x00B4F080 -> Dictionary.Clear at 0x00CC0D74",
                            "persons0_clear": "0x00B4F098 -> Dictionary.Clear at 0x00CC0D74",
                        },
                        "root.loadoldsave.MoveNext": {
                            "persons_clear": "0x00C09418 -> Dictionary.Clear at 0x00CC0D74",
                            "persons0_clear": "0x00C09430 -> Dictionary.Clear at 0x00CC0D74",
                        },
                    },
                    "repopulation": {
                        "caller": "root.mainloop0() calls root.ctoday() at 0x00BCD284 before root.addday() at 0x00BCD444",
                        "method": "root.ctoday()",
                        "steps": [
                            "Clear dns.persons0 (+0x38) at 0x00BCE718.",
                            "Enumerate dns.persons (+0x30) from 0x00BCE764; loop with MoveNext at 0x00BCE788.",
                            "Pass each enumerated person ID key to root.checklive at 0x00BCE890.",
                            "Skip the entry when checklive returns false; the false branch at 0x00BCE894 returns to the enumerator loop.",
                            "When checklive returns true, add that enumerated key/value pair to dns.persons0 at 0x00BCE9CC.",
                        ],
                        "membership": "dns.persons0 is exactly the set of dns.persons entries whose key passes root.checklive during this rebuild.",
                        "checklive_eligibility": {
                            "rejected": ["ID -1", "missing persons key", "ispet", "not live", "leave", "onevent", "guest"],
                            "flying_side_effect": "A flying person is set live=false before the remaining eligibility checks; if it no longer passes, it is omitted from persons0.",
                            "field_offsets": {
                                "fly": "0x68",
                                "ispet": "0x78",
                                "live": "0x60",
                                "leave": "0x136",
                                "onevent": "0x13C",
                                "guest": "0x158",
                            },
                            "method_evidence": {f"0x{address:08X}": registry_instructions[f"0x{address:08X}"] for address in [0x00B72800, 0x00B72844, 0x00B7288C, 0x00B728A4, 0x00B728A8, 0x00B728B0, 0x00B728BC, 0x00B728C4, 0x00B728CC, 0x00B728D4]},
                        },
                        "mainloop_call_evidence": mainloop_population_schedule,
                        "scope": "The browser models the resolved checklive filter and flying-person live=false side effect over its xun-start roster snapshot; exact parity for native entries absent from imported saves remains open.",
                    },
                    "pinned_instructions": registry_instructions,
                    "dictionary_method_entries": {
                        "constructor": "0x00CBF3DC",
                        "set_Item": "0x00CC0444",
                        "Add": "0x00CC05A4",
                        "Clear": "0x00CC0D74",
                    },
                    "remaining_unknown": "Native membership is resolved and modeled over the browser xun-start roster; parity for native persons absent from imported saves remains unverified.",
                },
            },
            "live_apprentice_limit": {
                "count_method": "person.apprenticescount() at 0x00B409B0",
                "count_semantics": "counts apprentice IDs accepted by root.checklive",
                "limit_index": "caller._level_l at +0xD8",
                "continues_when": "live apprentice count < dns.apprentice[caller._level_l]",
                "failure": "branches to 0x00B139DC",
                "native_limit_table": {
                    "field": "dns.apprentice",
                    "declared_type": apprentice_row["declared_type"],
                    "values_by_level_l": apprentice_values,
                    "native_array_length": apprentice_row["native_array_length"],
                    "native_field_offset": apprentice_row["native_field_offset"],
                    "initializer_call_va": apprentice_row["initialize_array_call_va"],
                    "native_field_store_va": apprentice_row["native_field_store_va"],
                    "field_rva_sha256": apprentice_row["field_rva_sha256"],
                    "source_evidence": "research/evidence/recovered-static-game-data.json",
                    "source_evidence_sha256": static_data_hash,
                    "semantic_link": "0x00B137A4 loads dns.apprentice and 0x00B137C0 indexes it by caller._level_l before comparing the live apprentice count",
                },
                "raw_semantic_evidence": apprenticescount_evidence,
            },
            "creator_arguments": {
                "type": "Random.value < 0.5 selects 4; otherwise 3",
                "level": "truncate toward zero of Random.Range(0.0f, 4.99f), yielding 0 through 4",
                "third_argument": 0,
                "creator": "root.creatperson(type, level, 0)",
            },
            "separate_creator_branch": high_creator_gate,
        },
        "post_creation_when_nonnull": {
            "appearance": "root.savenewface is called with the generated face vector",
            "age": "Random.Range(15, 30) through the integer overload, then person.set_age",
            "family_and_equipment": {
                "family3_transient_gate": "first post-creation Random.value <= 0.1 calls person.set_fami(3); a later family branch may overwrite it",
                "tag5_and_first_equipment_gate": "only when that same first value is <= 0.1 and a second Random.value < 0.1; add tag 5 only if absent, then create and equip one item with level truncate(Random.Range(4.0f, 6.99f))",
                "family2_branch": "first post-creation Random.value <= 0.4 sets family 2 and creates/equips an item with level truncate(Random.Range(0.0f, 5.99f))",
                "family1_branch": "first post-creation Random.value > 0.4 sets family 1",
                "equipment_owner": -1,
                "equipment_type_and_id": "read from the created equip and passed to person.setequip",
            },
            "common_tail_before_next_unresolved_branch": {
                "level_l": 0,
                "level_s": "truncate(Random.Range(0.0f, 7.99f)), yielding 0 through 7",
                "person_byte_offset_0x13C": 1,
                "live": False,
                "next_gate": "Random.value < 0.5 enters the branch at 0x00B157DC; the >= 0.5 branch goes to 0x00B15874",
            "low_half_event_path": {
                "payload": "three strings: StringLiteral 'event51', caller person.id.ToString(), and created person.id.ToString()",
                "receiver": "root.addevent(String[]) at 0x00BD5900",
                "effect": "root.addevent appends the array to the root.events list at +0xD0",
                "continuation": "unconditional branch to shared person.adday epilogue 0x00B0D37C",
                "event_evidence": low_half_event_evidence,
                "root_addevent_evidence": root_addevent_evidence,
            },
            "high_half_path": high_half_evidence["candidate_collection_scan"],
            },
        },
        "event164_interaction": recruitment_event_evidence,
        "prototype_integration": prototype_integration,
        "evidence": {**anchored, "high_half_route": high_half_evidence},
        "remaining_unknowns": [
            "The browser now derives a checklive-filtered xun-start persons0 snapshot and applies the flying-person live=false side effect. Exact parity for native persons missing from browser imports remains unverified.",
            "The native root.dayevent entrypoint has eight direct external callsites plus one self-reentry; its ten direct comparison keys, all nine direct root.addevent callsites with index-zero keys, and a separate root.ctoday job1dead List.Add writer are pinned. The 161-file direct List<T>.Add census found only the root.addevent and root.ctoday root.events receiver flows; neither identified path produces gameend. Indirect/reflective/serialized mutation, remaining payload/handler parity, and native save/reload persistence remain unresolved. The browser preserves FIFO among five modeled callback collections.",
            "The prototype integrates mapped auto-recruitment gates, event164 accept/decline flow, the recovered root.createquip category/effect/condition/ID/slot slice with hash-pinned equip.type-to-slot dataflow for both recovered branches, and hash-pinned equip.initname tier/subtype/dot/soulname generation; face metadata, other root.creatperson fields, Unity RNG parity, and candidate ordering outside the recovered scan remain incomplete.",
            "Unity Random stream parity, all root.creatperson-generated field parity, and controlled original-app comparisons remain unverified.",
            "The other eight direct person.addday creation callsites retain partial route or contextual analyses and are not gameplay-integrated.",
        ],
        "prototype_integrated": True,
        "complete_original_gameplay_equivalence": "NOT VERIFIED",
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: hash-pinned person.adday auto-recruitment route written to {OUTPUT}")


if __name__ == "__main__":
    main()
