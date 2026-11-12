#!/usr/bin/env python3
"""Hash-pin the special second person.adday -> person.lvup branch."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINARY = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
METADATA = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/"
    "global-metadata.dat"
)
ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_SOURCE = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
RESOURCES = ROOT / "research/private/samples/resources.assets-40-af.json"
DISASSEMBLY = ROOT / "research/evidence/native-person-adday-second-lvup-disassembly.txt"
SOURCE = ROOT / "src/game.mjs"
FOCUSED_TEST = ROOT / "test/native-adday-partner-breakthrough.test.mjs"
OUTPUT = ROOT / "research/evidence/native-person-adday-second-lvup-analysis.json"
FORMATTER_ANALYSIS = ROOT / "research/evidence/native-adday-partner-history-formatter-analysis.json"
RELASETENEMY_ANALYSIS = ROOT / "research/evidence/native-person-relasetenemy-analysis.json"

EXPECTED_BINARY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"
EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_WORDS = {
    0x00B13D14: 0xB940A668,  # ldr w8, [x19, #0xa4] (partner ID)
    0x00B13D1C: 0x540006C0,  # b.eq 0xb13df4 (no partner -> skip)
    0x00B13D4C: 0x36000540,  # tbz w0, #0, 0xb13df4 (checklive false -> skip)
    0x00B13DF0: 0x5406C68D,  # b.le 0xb216c0 (partner level <= current)
    0x00B216C8: 0x94007618,  # bl person.get_sex
    0x00B216CC: 0x7100101F,  # cmp w0, #4
    0x00B216D4: 0x1A881517,  # cinc w23, w8, eq; w8 was 17
    0x00B216E4: 0x94007754,  # bl person.addtag
    0x00B216F4: 0x52800081,  # mov w1, #4; sect payload length
    0x00B2170C: 0x52800B69,  # mov w9, #91
    0x00B21710: 0xB90022A9,  # str w9, [x21, #0x20]
    0x00B21720: 0xB90026A9,  # str current person ID, sect payload[1]
    0x00B2172C: 0xB9002AB7,  # str selected tag ID, sect payload[2]
    0x00B21738: 0xB940A668,  # ldr current person's partner ID from person.partner at +0xa4
    0x00B2173C: 0xB9002EA8,  # str partner ID, sect payload[3]
    0x00B21744: 0x528000A1,  # mov w1, #5; year-prefixed person payload length
    0x00B21760: 0x52800B69,  # second event-91 record
    0x00B21764: 0xB90026C9,  # str 91, person payload[1]; index 0 is filled by person.addhistory
    0x00B21774: 0xB9002AC9,  # str current person ID, person payload[2]
    0x00B21780: 0xB9002ED7,  # str selected tag ID, person payload[3]
    0x00B2178C: 0xB940A668,  # ldr source person's partner ID
    0x00B21790: 0xB90032C8,  # str partner ID, person payload[4]
    0x00B217B0: 0x54001625,  # b.pl 0xb21a74; Random.value >= 0.3 skips lvup
    0x00B217B4: 0x52A85908,  # movz w8, #0x42c8, lsl #16 (100.0f)
    0x00B217B8: 0xB9011268,  # str w8, [x19, #0x110] (_lvupsrate)
    0x00B217C4: 0x9400826F,  # bl person.lvup
    0x00B41A54: 0xB940EA69,  # ldr w9, [x19, #0xe8] (_level_s)
    0x00B41A58: 0x7100293F,  # cmp w9, #10
    0x00B41A5C: 0x5400370A,  # b.ge 0xb4213c
    0x00B41F3C: 0x94000B5B,  # bl person.getlvupsrate
    0x00B4213C: 0x52800128,  # mov w8, #9
    0x00B42140: 0xB900EA68,  # str w8, [x19, #0xe8] (_level_s = 9)
    0x00B42144: 0x52A85908,  # movz w8, #0x42c8, lsl #16 (100.0f)
    0x00B42148: 0xB9011268,  # str w8, [x19, #0x110] (_lvupsrate = 100)
    0x00B4214C: 0xAA1303E0,  # mov x0, x19
    0x00B42174: 0x14000003,  # b 0xb42180 (tail-call person.lvup)
    0x00B42354: 0xBD411260,  # ldr s0, [x19, #0x110] in person.lvup
    0x00B44F2C: 0xBD011268,  # str s8, [x19, #0x110]
    0x00B44F84: 0xBD411268,  # ldr s8, [x19, #0x110]
    0x00B44FB4: 0xBD011268,  # str s8, [x19, #0x110]
    0x00B44FC8: 0xB9011268,  # str w8, [x19, #0x110] (100% upper clamp)
    0x00BCEBC4: 0x97FDC92B,  # bl person.cday
    0x00BCEBD0: 0x97FCF876,  # bl person.addday
    0x00BCEDE4: 0x97FDC8A3,  # bl person.cday
    0x00BCEE24: 0x97FCF7E1,  # bl person.addday
    0x00B21A7C: 0x52800B88,  # mov w8, #92 (failed forced-breakthrough event)
    0x00B21A80: 0xB90022A8,  # str w8, [x21, #0x20]
    0x00B21A90: 0xB90026C8,  # str w8, [x22, #0x24]
    0x00B21AA0: 0x94007588,  # bl person.set_live(false) on current person
    0x00B21AB0: 0x94008DFD,  # bl person.addhistory on current person
    0x00B21ADC: 0x94014425,  # bl root.addhistorya
    0x00B21AEC: 0x94008DEE,  # bl person.addhistory on partner
    0x00B21AFC: 0x94007571,  # bl person.set_live(false) on partner
    0x00B21B0C: 0x94008E5E,  # bl partner.dead(current.id)
    0x00B21B1C: 0x9400AA14,  # bl person.relasetenemy(current.id)
    0x00B21B2C: 0x7101711F,  # cmp event id, #92
    0x00B21B40: 0x94008E51,  # bl person.dead(-1) only for event 92
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def method_block(text: str, signature: str) -> str:
    header = f"Method: {signature}"
    start = text.find(header)
    if start < 0:
        raise ValueError(f"Cpp2IL method is missing: {signature}")
    end = text.find("\nMethod: ", start + len(header))
    return text[start:end if end >= 0 else len(text)]


def field_access_sites(block: str, instruction: str) -> list[str]:
    pattern = re.compile(
        rf"0x([0-9A-Fa-f]+)\s+{instruction}\w*\s+[^,]+,\s*\[X19 \+ 0x110\]"
    )
    return [f"0x{int(match.group(1), 16):x}" for match in pattern.finditer(block)]


def decode_bl_target(address: int, instruction: int) -> int:
    if instruction & 0xFC000000 != 0x94000000:
        raise ValueError(f"expected BL at {address:#x}, got {instruction:#010x}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def decode_b_cond_target(address: int, instruction: int) -> int:
    if instruction & 0xFF000010 != 0x54000000:
        raise ValueError(f"expected B.cond at {address:#x}, got {instruction:#010x}")
    immediate = (instruction >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return address + (immediate << 2)


def decode_b_target(address: int, instruction: int) -> int:
    if instruction & 0xFC000000 != 0x14000000:
        raise ValueError(f"expected B at {address:#x}, got {instruction:#010x}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def main() -> None:
    assert sha256(BINARY) == EXPECTED_BINARY_SHA256, "UnityFramework build/hash changed"
    assert sha256(METADATA) == EXPECTED_METADATA_SHA256, "global metadata hash changed"

    binary = BINARY.read_bytes()
    observed_words = {
        f"0x{address:08x}": f"0x{struct.unpack_from('<I', binary, address)[0]:08x}"
        for address in EXPECTED_WORDS
    }
    for address, expected in EXPECTED_WORDS.items():
        actual = struct.unpack_from("<I", binary, address)[0]
        assert actual == expected, f"ARM64 word changed at 0x{address:08x}: {actual:#010x}"

    isil_text = ISIL.read_text(encoding="utf-8")
    root_isil_text = ROOT_ISIL.read_text(encoding="utf-8")
    assert sha256(ROOT_ISIL) == EXPECTED_ROOT_ISIL_SHA256, "Cpp2IL root ISIL hash changed"
    required_isil = [
        "Method: System.Void addday()",
        "0x00B13C80 MOVZ W8, 0x11",
        "0x00B13CA0 MOVZ W8, 0x12",
        "0x00B13CC0 MOVZ W8, 0x4",
        "0x00B13CE0 MOVZ W8, 0xC",
        "0x00B13D00 MOVZ W8, 0xD",
        "0x00B13C68 LDR W8, [X19 + 0x90]",
        "0x00B13DF0 B.LE 0xB216C0",
        "0x00B13D14 LDR W8, [X19 + 0xA4]",
        "0x00B13D48 BL 0xB727B0",
        "0x00B216C8 BL 0xB3EF28",
        "0x00B216E4 BL 0xB3F434",
        "0x00B21710 STR W9, [X21 + 0x20]",
        "0x00B21720 STR W9, [X21 + 0x24]",
        "0x00B2172C STR W23, [X21 + 0x28]",
        "0x00B2173C STR W8, [X21 + 0x2C]",
        "0x00B21764 STR W9, [X22 + 0x24]",
        "0x00B21774 STR W9, [X22 + 0x28]",
        "0x00B21780 STR W23, [X22 + 0x2C]",
        "0x00B21790 STR W8, [X22 + 0x30]",
        "0x00B21798 BL 0x16E6848",
        "0x00B217B0 B.PL 0xB21A74",
        "0x00B217C4 BL 0xB42180",
        "0x00B21A7C MOVZ W8, 0x5C",
        "0x00B21AA0 BL 0xB3F0C0",
        "0x00B21AB0 BL 0xB452A4",
        "0x00B21ADC BL 0xB72B70",
        "0x00B21AEC BL 0xB452A4",
        "0x00B21AFC BL 0xB3F0C0",
        "0x00B21B0C BL 0xB45484",
        "0x00B21B1C BL 0xB4C36C",
        "0x00B21B40 BL 0xB45484",
        "0x00B3F108 STRB W20, [X19 + 0x60]",
        "0x00B3F110 STRB W8, [X19 + 0x10]",
    ]
    for item in required_isil:
        assert item in isil_text, f"Cpp2IL ISIL evidence changed: {item}"

    addday_block = method_block(isil_text, "System.Void addday()")
    lvup_block = method_block(isil_text, "System.Int32 lvup()")
    cday_block = method_block(isil_text, "System.Void cday()")
    getlvupsrate_block = method_block(isil_text, "System.Void getlvupsrate()")
    addday_rate_stores = field_access_sites(addday_block, "STR")
    lvup_rate_stores = field_access_sites(lvup_block, "STR")
    lvup_rate_reads = field_access_sites(lvup_block, "LDR")
    cday_rate_stores = field_access_sites(cday_block, "STR")
    getlvupsrate_stores = field_access_sites(getlvupsrate_block, "STR")
    getlvupsrate_reads = field_access_sites(getlvupsrate_block, "LDR")
    assert addday_rate_stores == ["0xb217b8"], f"person.adday direct _lvupsrate stores changed: {addday_rate_stores}"
    assert lvup_rate_stores == [], f"person.lvup gained a direct _lvupsrate store: {lvup_rate_stores}"
    assert lvup_rate_reads == ["0xb42354"], f"person.lvup _lvupsrate reads changed: {lvup_rate_reads}"
    assert cday_rate_stores == ["0xb42148"], f"person.cday direct _lvupsrate stores changed: {cday_rate_stores}"
    assert getlvupsrate_stores == ["0xb44f2c", "0xb44fb4", "0xb44fc8"], (
        f"person.getlvupsrate direct _lvupsrate stores changed: {getlvupsrate_stores}"
    )
    assert getlvupsrate_reads == ["0xb44f84"], f"person.getlvupsrate _lvupsrate reads changed: {getlvupsrate_reads}"

    root_ctoday = method_block(root_isil_text, "System.Void ctoday()")
    ctoday_cil_calls = [
        (int(match.group(1)), match.group(2))
        for line in root_ctoday.splitlines()
        if (match := re.search(r"\b(\d+) Call person\.(cday|addday), X0", line))
    ]
    expected_ctoday_cil_calls = [
        (1038, "cday"), (1041, "addday"),
        (1187, "cday"), (1201, "addday"),
    ]
    assert ctoday_cil_calls == expected_ctoday_cil_calls, (
        f"root.ctoday cday/addday call order changed: {ctoday_cil_calls}"
    )
    ctoday_native_calls = [
        (int(match.group(1), 16), int(match.group(2), 16))
        for line in root_ctoday.splitlines()
        if (match := re.search(r"0x([0-9A-Fa-f]+)\s+BL\s+0x([0-9A-Fa-f]+)", line))
        and int(match.group(2), 16) in (0x00B41070, 0x00B0CDA8)
    ]
    expected_ctoday_native_calls = [
        (0x00BCEBC4, 0x00B41070), (0x00BCEBD0, 0x00B0CDA8),
        (0x00BCEDE4, 0x00B41070), (0x00BCEE24, 0x00B0CDA8),
    ]
    assert ctoday_native_calls == expected_ctoday_native_calls, (
        f"root.ctoday native cday/addday call targets changed: {ctoday_native_calls}"
    )
    for site, target in ctoday_native_calls:
        word = struct.unpack_from("<I", binary, site)[0]
        assert decode_bl_target(site, word) == target, f"root.ctoday call target changed at {site:#x}"
    cday_getlvupsrate_calls = [
        (int(match.group(1), 16), int(match.group(2), 16))
        for line in cday_block.splitlines()
        if (match := re.search(r"0x([0-9A-Fa-f]+)\s+BL\s+0x([0-9A-Fa-f]+)", line))
        and int(match.group(2), 16) == 0x00B44CA8
    ]
    assert cday_getlvupsrate_calls == [(0x00B41F3C, 0x00B44CA8)], (
        f"person.cday rate refresh call changed: {cday_getlvupsrate_calls}"
    )
    cday_fallback_target = decode_b_cond_target(0x00B41A5C, struct.unpack_from("<I", binary, 0x00B41A5C)[0])
    cday_tail_lvup_target = decode_b_target(0x00B42174, struct.unpack_from("<I", binary, 0x00B42174)[0])
    assert cday_fallback_target == 0x00B4213C and cday_tail_lvup_target == 0x00B42180

    person_text = PERSON_SOURCE.read_text(encoding="utf-8")
    assert "public float _lvupsrate; //Field offset: 0x110" in person_text
    assert "public bool _live; //Field offset: 0x60" in person_text
    assert "public int _age; //Field offset: 0x6C" in person_text
    assert "public int partner; //Field offset: 0xA4" in person_text
    age_accessor = method_block(isil_text, "System.Int32 get_age()")
    assert "0x00B3F37C LDR W0, [X0 + 0x6C]" in age_accessor
    formatter = json.loads(FORMATTER_ANALYSIS.read_text(encoding="utf-8"))
    assert formatter.get("status") == "PASS_HASH_PINNED_NATIVE_ADDAY_EVENT_91_92_PERSONAL_FORMATTERS"
    assert formatter.get("target", {}).get("unityframework_sha256") == EXPECTED_BINARY_SHA256
    assert formatter.get("events", {}).get("91", {}).get("ordered_output_segments") == [
        "event0 + list[0].ToString() + event1",
        "name{list[2]}",
        "eventt910 + tag{list[3]} + eventt911",
        "name{list[4]}",
        "eventt912 + eventt913",
    ]
    assert formatter.get("events", {}).get("92", {}).get("ordered_output_segments", [])[-1:] == [
        "eventt912 + eventt920",
    ]
    relasetenemy = json.loads(RELASETENEMY_ANALYSIS.read_text(encoding="utf-8"))
    assert relasetenemy.get("status") == "MAPPED_DIRECT_RELATIVE_ENEMY_CLEANUP"
    assert relasetenemy.get("target", {}).get("unityframework_sha256") == EXPECTED_BINARY_SHA256
    assert relasetenemy.get("evidence", {}).get("person_adday_call_site", {}).get("decoded_target") == "0x00b4c36c"

    source_text = SOURCE.read_text(encoding="utf-8")
    for token in (
        "export function advanceNativeAddayPartnerBreakthrough(game, source, rng = Math.random)",
        "nativeAddaySpecialLvup: true",
        "applyNativePersonDeadMethod(game, partner, rng, source.id)",
        "applyNativeRelasetenemy(game, partner, source.id)",
        "const sourceDeathSideEffects = eventId === 92",
        "nativeAddayPartnerBreakthroughEvents.push(partnerBreakthrough)",
        "function appendNativeAddayPartnerBreakthroughHistory(game, source, partner, eventId, tagId)",
        "const payload = [eventId, source.id, tagId, partner.id]",
        "historyStatus: histories.displayStatus",
        "displayStatus: 'native-event-91-92-formatter-mapped'",
    ):
        assert token in source_text, f"Prototype integration anchor missing: {token}"
    assert FOCUSED_TEST.is_file(), "Focused event integration tests are missing"

    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    expected_strings = {
        "tag17": "殺妻證道",
        "tag18": "殺夫證道",
        "eventt910": "百年不得突破，心魔橫生，竟意圖",
        "eventt911": "，在殺死了自己的道侶",
        "eventt912": "後，",
        "eventt913": "強行突破了一個境界",
        "eventt920": "神志漸回，舉目而望，萬念俱灰，自斷心脈而死",
    }
    for key, expected in expected_strings.items():
        assert resources.get(key) == expected, f"Localized resource changed: {key}"

    disassembly_text = DISASSEMBLY.read_text(encoding="utf-8")
    for token in (
        "UnityFramework[0xb13df0]",
        "UnityFramework[0xb216c8]",
        "UnityFramework[0xb217b0]",
        "UnityFramework[0xb217c4]",
        "UnityFramework[0xb21a7c]",
        "UnityFramework[0xb21b40]",
    ):
        assert token in disassembly_text, f"LLDB slice missing {token}"

    report = {
        "status": "PASS_HASH_PINNED_SPECIAL_SECOND_LVUP_BRANCH_AND_AFTERMATH",
        "target": {
            "app_version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_BINARY_SHA256,
            "unityframework_bytes": BINARY.stat().st_size,
            "metadata_sha256": EXPECTED_METADATA_SHA256,
        },
        "analysis_method": {
            "sources": [
                "raw ARM64 words from the installed UnityFramework",
                "LLDB instruction slices",
                "Cpp2IL ARM64 ISIL method body",
                "Cpp2IL root.ctoday method body and call ordering",
                "Cpp2IL person field declaration",
                "shipped Traditional Chinese resource sample",
            ],
            "native_runtime_comparison": False,
            "rea_deep_analysis": "Not used to recover these history writers. The active REA MCP selected Ghidra 12.1.4; its first native query triggered a full 34,051,040-byte UnityFramework import/auto-analysis and was cancelled after about 4m28 without a function result. For this bounded payload question, hash-pinned Cpp2IL ISIL plus exact original ARM64 words provide the needed writer and field-order evidence.",
        },
        "evidence_sha256": {
            "cpp2il_isil": sha256(ISIL),
            "cpp2il_root_isil": sha256(ROOT_ISIL),
            "cpp2il_person_declaration": sha256(PERSON_SOURCE),
            "native_event_91_92_personal_formatter": sha256(FORMATTER_ANALYSIS),
            "localized_resources": sha256(RESOURCES),
            "lldb_disassembly": sha256(DISASSEMBLY),
        },
        "instruction_words": observed_words,
        "special_branch": {
            "method": "person.adday()",
            "second_lvup_callsite": "0x00B217C4",
            "confirmed_preconditions_in_this_path": [
                "current person's job ID is not 1",
                "current person has a partner ID other than -1",
                "root.checklive(partnerId) returns true",
                "current person lacks tag IDs 17, 18, 4, 12, and 13",
                "partner lacks tag IDs 4 and 12",
                "partner job is not 1",
                "partner native level is less than or equal to the current person's level",
            ],
            "tag_choice": "person.get_sex() == 4 selects tag 18; otherwise tag 17",
            "tag_names": {"17": resources["tag17"], "18": resources["tag18"]},
            "history": "Before the 0.3 Random.value gate, person.adday creates a sect Int32[4] [91, currentPerson.id, tagId, currentPerson.partner] and a person Int32[5] [0, 91, currentPerson.id, tagId, currentPerson.partner]. Both records change to event 92 when the roll is >= 0.3. After the roll/forced lvup, currentPerson.set_live(false) runs, currentPerson.addhistory writes the root.ints year into person input index 0, root.addhistorya appends the sect payload, and partner.addhistory writes the same year-prefixed person payload. The event-91/92 formatter's five ordered segments are separately hash-pinned.",
            "history_payloads": {
                "sect_input": [91, "currentPerson.id", "tagId(17|18)", "currentPerson.partner"],
                "personal_array_before_addhistory": [0, 91, "currentPerson.id", "tagId(17|18)", "currentPerson.partner"],
                "personal_payload_after_addhistory": ["root.ints['year']", 91, "currentPerson.id", "tagId(17|18)", "currentPerson.partner"],
                "partner_field_offset": "person.partner at +0xA4",
                "age_field_offset": "person._age at +0x6C; not stored in this payload",
                "personal_writers": ["currentPerson", "partner"],
                "call_order": [
                    "currentPerson.set_live(false)",
                    "currentPerson.addhistory(personalPayload)",
                    "root.addhistorya(sectPayload)",
                    "partner.addhistory(personalPayload)",
                    "partner.set_live(false)",
                ],
                "event_92_rewrites": ["sectPayload[0] = 92", "personalPayload[1] = 92"],
                "formatter_evidence": "research/evidence/native-adday-partner-history-formatter-analysis.json",
                "formatter_status": "hash-pinned-event-91-92-five-segment-output",
            },
            "roll": "Random.value >= 0.3 branches past the immediate level-up call; values below 0.3 continue.",
            "forced_rate": "The success path writes float32 100.0 to person._lvupsrate at +0x110, then calls person.lvup.",
            "aftermath": [
                "The >=0.3 branch changes both prepared event records from 91 to 92.",
                "Both branches set the current person and partner live flags to false and write histories for the current person, sect, and partner; partner.dead(currentPerson.id) and partner.relasetenemy(currentPerson.id) then run.",
                "Only the event-92 branch then calls currentPerson.dead(-1); event-91 skips that call and returns through the shared person.adday epilogue.",
            ],
            "relasetenemy_evidence": {
                "report": "research/evidence/native-person-relasetenemy-analysis.json",
                "report_sha256": sha256(RELASETENEMY_ANALYSIS),
                "status": relasetenemy["status"],
                "native_callsite": "0x00B21B1C -> person.relasetenemy(0x00B4C36C)",
                "effect": "partner.relasetenemy(currentPerson.id) clears currentPerson.id from each checklive master, father, mother, partner, apprentice and child enemy list, marking visited relatives changed.",
            },
            "event_text_fragments": {key: resources[key] for key in ("eventt910", "eventt911", "eventt912", "eventt913", "eventt920")},
            "live_setter": "person.set_live writes _live at +0x60 and a change marker at +0x10; the conditional root-side update remains outside the prototype.",
        },
        "rate_cache_lifecycle": {
            "field": "person._lvupsrate at +0x110",
            "special_adday_override": {
                "site": "0x00B217B8",
                "value": 100,
                "immediate_person_lvup_call_site": "0x00B217C4",
            },
            "direct_field_accesses": {
                "person_adday_store_sites": addday_rate_stores,
                "person_lvup_read_sites": lvup_rate_reads,
                "person_lvup_store_sites": lvup_rate_stores,
                "scope": "Complete Cpp2IL method instruction listings; the pinned original binary verifies the special override and lvup read words.",
            },
            "ctoday_call_order": [
                {"cil_index": 1038, "call": "person.cday", "native_site": "0x00BCEBC4", "target": "0x00B41070"},
                {"cil_index": 1041, "call": "person.adday", "native_site": "0x00BCEBD0", "target": "0x00B0CDA8"},
                {"cil_index": 1187, "call": "person.cday", "native_site": "0x00BCEDE4", "target": "0x00B41070"},
                {"cil_index": 1201, "call": "person.adday", "native_site": "0x00BCEE24", "target": "0x00B0CDA8"},
            ],
            "cday_rate_paths": {
                "normal_rate_refresh_call_site": "0x00B41F3C",
                "normal_rate_refresh_target": "0x00B44CA8",
                "getlvupsrate_store_sites": getlvupsrate_stores,
                "level_s_ge_10_path": {
                    "gate_site": "0x00B41A5C",
                    "gate_target": hex(cday_fallback_target),
                    "effect": "sets _level_s to 9 and _lvupsrate to 100, then tail-branches to person.lvup",
                    "rate_store_site": "0x00B42148",
                    "lvup_target": hex(cday_tail_lvup_target),
                },
                "cday_rate_store_sites": cday_rate_stores,
            },
            "conclusion": "person.adday and person.lvup contain no direct clear of _lvupsrate after the special 100 write. Later person.cday paths can recompute the rate through getlvupsrate or force it to 100 on the _level_s >= 10 path.",
            "limitations": [
                "Indirect or transitive writes through callees are not excluded by direct field-access scanning.",
                "Persistence across death, revival, serialization, and save reload has not been compared with the original app.",
                "The ctoday evidence pins two cday-before-adday sequences but does not establish every runtime branch reaching them.",
            ],
        },
        "prototype_status": {
            "status": "PARTIALLY_INTEGRATED",
            "details": [
                "advanceSeason now calls the mapped event branch after the locally modeled event-78 proposal pass, with the exact known job, partner, checklive, tag, and level gates.",
                "The prototype models tag 17/18 choice, the strict 0.3 split, event-91 forced lvup rate 100, both live-flag writes, partner.dead(currentPerson.id), the hash-pinned relasetenemy cleanup across known master/parent/partner/apprentice/child enemy lists, and event-92 currentPerson.dead(-1).",
                "The exact sect/current/partner history payloads, writer order, and five-segment event-91/92 personal formatter are integrated and save-validated; original UI wrapping and parity remain unverified.",
                "The relasetenemy projection stops with explicit partial status when a live relative's enemy list is unknown; the set_live conditional root-side update remains unmodeled.",
                "Exact adday predecessor order, _lvupsrate persistence across death/save/revival, full Unity RNG phase, and controlled original-app comparison remain unresolved; the direct adday/lvup path has no explicit clear, and later cday paths may recompute or force the cache.",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: pinned second person.adday lvup branch; report={OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
