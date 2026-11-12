#!/usr/bin/env python3
"""Inventory hash-pinned direct calls to person.itemtohome and event cases."""

from __future__ import annotations

import json
import sys
import hashlib
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from analyze_native_person_book_effects import (  # noqa: E402
    CALLER_FILES,
    TARGET,
    decode_bl_target,
    read_instruction,
    sha256,
    verify_direct_callers,
)
from extract_static_game_data import UNITY, add_target, adrp_target, macho_segments  # noqa: E402
from analyze_native_person_history_formatter import decode_halfword  # noqa: E402

OUTPUT = PROJECT / "research/evidence/native-itemtohome-callers-analysis.json"
RESOURCE_ASSET = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/resources.assets")
RESOURCE_EXPORT = PROJECT / "research/private/samples/resources.assets-40-af.json"

EXPECTED_CALLERS = {
    0x00B47678: "System.Void leaveevent()",
    0x00B47704: "System.Void leaveevent()",
    0x00B47D60: "System.Void leaveevent()",
    0x00B47E48: "System.Void leaveevent()",
    0x00B48260: "System.Void leaveevent()",
    0x00B83ED4: "System.Void dischampion()",
    0x00BD68D8: "System.Void doevent(System.Int32[] temp)",
    0x00BD691C: "System.Void doevent(System.Int32[] temp)",
    0x00BD709C: "System.Void doevent(System.Int32[] temp)",
    0x00BD7580: "System.Void doevent(System.Int32[] temp)",
    0x00BD7C10: "System.Void doevent(System.Int32[] temp)",
    0x00BD9974: "System.Void doevent(System.Int32[] temp)",
}

# Exact instructions in root.doevent's event-code decision tree. The calls are
# attributed only to case bodies reached by these hash-pinned comparisons.
EVENT_DISPATCH_WORDS = {
    0x00BD65CC: 0x71011D3F,  # CMP W9, 71
    0x00BD65D0: 0x5400248C,  # B.GT 0xBD6A60
    0x00BD65D4: 0x7100CD3F,  # CMP W9, 51
    0x00BD65D8: 0x5400382D,  # B.LE 0xBD6CDC
    0x00BD65DC: 0x7100D13F,  # CMP W9, 52
    0x00BD65E0: 0x5400A5A0,  # B.EQ 0xBD7A94
    0x00BD65E4: 0x7100D53F,  # CMP W9, 53
    0x00BD65E8: 0x5400D320,  # B.EQ 0xBD804C
    0x00BD65EC: 0x71011D3F,  # CMP W9, 71
    0x00BD65F0: 0x540125E1,  # B.NE 0xBD8AAC
    0x00BD6A60: 0x7101393F,  # CMP W9, 78
    0x00BD6A64: 0x540024ED,  # B.LE 0xBD6F00
    0x00BD6A68: 0x71013D3F,  # CMP W9, 79
    0x00BD6A6C: 0x540099E0,  # B.EQ 0xBD7DA8
    0x00BD6F08: 0x7101393F,  # CMP W9, 78
    0x00BD6F0C: 0x5400DD01,  # B.NE 0xBD8AAC
    0x00BD6CDC: 0x71008D3F,  # CMP W9, 35
    0x00BD6CE0: 0x540038A0,  # B.EQ 0xBD73F4
    0x00BD6CE4: 0x7100913F,  # CMP W9, 36
    0x00BD6CE8: 0x5400EE21,  # B.NE 0xBD8AAC
    0x00BD9098: 0x7102953F,  # CMP W9, 165
    0x00BD909C: 0x54003AE0,  # B.EQ 0xBD97F8
}

RELATIONSHIP_OUTCOME_WORDS = {
    # Event 35 normalizes temp[2], calls itemtohome, updates _feel for both,
    # clears onevent, and writes shared/personal history plus the wedding tail.
    0x00BD7464: 0x97FDD2E9,
    0x00BD74AC: 0x97FD9F05,
    0x00BD74F4: 0x97FDA36E,
    0x00BD753C: 0x97FDA350,
    0x00BD7580: 0x97FDC411,
    0x00BD75C0: 0xB9413808,
    0x00BD75C4: 0x11002901,
    0x00BD75CC: 0x97FDA332,
    0x00BD760C: 0xB9413808,
    0x00BD7610: 0x11002901,
    0x00BD7618: 0x97FDA31F,
    0x00BD76A4: 0x97FE6D33,
    0x00BD7738: 0x97FDB6DB,
    0x00BD7818: 0x97FDB6A3,
    0x00BD785C: 0x97FDCA96,
    # Event 36: one participant loses 5 _feel; the branch also processes a
    # separate person through root.guestevent and writes personal/sect history.
    0x00BD6D20: 0xB9402A88,  # load temp[2] person ID
    0x00BD6D3C: 0x9403A550,  # resolve temp[2] person
    0x00BD6D40: 0xF94003E0,  # resolved person
    0x00BD6D48: 0x52800021,  # live=true
    0x00BD6D50: 0x97FDA0DC,  # person.set_live
    0x00BD6D70: 0xB9402688,  # load temp[1] person ID
    0x00BD6D84: 0x9403A53E,  # resolve temp[1] person
    0x00BD6D88: 0xF94003E8,
    0x00BD6D90: 0x3904F11F,  # clear temp[1].onevent (+0x13C)
    0x00BD6DB0: 0xB9402A88,  # load temp[2] person ID
    0x00BD6DC4: 0x9403A52E,  # resolve temp[2] person
    0x00BD6DC8: 0xF94003E8,
    0x00BD6DD0: 0x3904F11F,  # clear temp[2].onevent (+0x13C)
    0x00BD6DDC: 0x97FE6F65,
    0x00BD6EB0: 0xB9413808,
    0x00BD6EB4: 0x51001501,
    0x00BD6EBC: 0x97FDA4F6,
    # Event 36 resolves temp[1] as the personal-history recipient, constructs
    # [0, 36, temp[2]], and calls person.addhistory with that array.
    0x00BD6DFC: 0xB9402688,
    0x00BD6E14: 0xF94003F5,
    0x00BD6E24: 0x52800061,
    0x00BD6E40: 0x52800489,
    0x00BD6E44: 0xB9002429,
    0x00BD6E5C: 0xB9402A88,
    0x00BD6E60: 0xB9002828,
    0x00BD6E68: 0xAA1503E0,
    0x00BD6E6C: 0xD2800002,
    0x00BD6E70: 0x97FDB90D,
    0x00BD6EF8: 0x97FEBB0C,
    # Event 78: accept the proposal, set the pair, normalize the temp[3]
    # person's state, transfer their equipment, add 10 _feel to both, and write
    # shared/personal histories (78 for one person, 80 for the other).
    0x00BD6F80: 0x97FDD422,
    0x00BD6FC8: 0x97FDA03E,
    0x00BD7010: 0x97FDA4A7,
    0x00BD7058: 0x97FDA489,
    0x00BD709C: 0x97FDC54A,
    0x00BD70E8: 0x97FDA46B,
    0x00BD7134: 0x97FDA458,
    0x00BD71C0: 0x97FE6E6C,
    0x00BD7224: 0x528009C9,
    0x00BD726C: 0x97FDB80E,
    0x00BD72F0: 0x52800A08,
    0x00BD7374: 0x97FDB7CC,
    # Event 79: reject the proposal and reduce both participants' _feel by 5.
    0x00BD7E04: 0xB9413808,
    0x00BD7E08: 0x51001501,
    0x00BD7E10: 0x97FDA121,
    0x00BD7E50: 0xB9413808,
    0x00BD7E54: 0x51001501,
    0x00BD7E5C: 0x97FDA10E,
}

RELATIONSHIP_HELPER_WORDS = {
    # person.setpartner stores the partner ID and, when the reciprocal person
    # resolves, writes the other side as well.
    0x00B4C038: 0xB900A674,
    0x00B4C0C4: 0xB900A509,
    # person.set_feel writes _feel and marks the object changed.
    0x00B40294: 0xB9013801,
    0x00B40298: 0x52800028,
    0x00B4029C: 0x39004008,
    # person.get_live/set_live access the native live byte at +0x60; the
    # setter also marks the object dirty at +0x10.
    0x00B3F0B8: 0x39418000,
    0x00B3F108: 0x39018274,
    0x00B3F10C: 0x52800028,
    0x00B3F110: 0x39004268,
}

EXPECTED_OUTCOME_CALL_TARGETS = {
    0x00BD7464: 0x00B4C008,  # person.setpartner (event 35)
    0x00BD74AC: 0x00B3F0C0,  # person.set_live(true) (event 35)
    0x00BD74F4: 0x00B402AC,  # person.set_guest(false) (event 35)
    0x00BD753C: 0x00B4027C,  # person.set_leave(false) (event 35)
    0x00BD7580: 0x00B485C4,  # person.itemtohome (event 35)
    0x00BD75CC: 0x00B40294,  # person.set_feel (event 35)
    0x00BD7618: 0x00B40294,  # person.set_feel (event 35)
    0x00BD76A4: 0x00B72B70,  # root.addhistorya (event 35)
    0x00BD7738: 0x00B452A4,  # person.addhistory, event 35
    0x00BD7818: 0x00B452A4,  # person.addhistory, event 37
    0x00BD785C: 0x00B4A2B4,  # person.wedding (event 35 tail)
    0x00BD6D3C: 0x00CC027C,  # resolve temp[2] for event-36 live=true
    0x00BD6D50: 0x00B3F0C0,  # person.set_live(true) (event 36)
    0x00BD6D84: 0x00CC027C,  # resolve temp[1] before clearing onevent
    0x00BD6DC4: 0x00CC027C,  # resolve temp[2] before clearing onevent
    0x00BD6DDC: 0x00B72B70,  # root.addhistorya (event 36)
    0x00BD6EBC: 0x00B40294,  # person.set_feel (event 36)
    0x00BD6E10: 0x00CC027C,  # resolve temp[1] for event-36 personal history
    0x00BD6E28: 0x00A549C4,  # Int32[3] allocation (event 36)
    0x00BD6E70: 0x00B452A4,  # person.addhistory on temp[1] (event 36)
    0x00BD6EF8: 0x00B85B28,  # root.guestevent (event 36)
    0x00BD6F80: 0x00B4C008,  # person.setpartner (event 78)
    0x00BD6FC8: 0x00B3F0C0,  # person.set_live (event 78)
    0x00BD7010: 0x00B402AC,  # person.set_guest (event 78)
    0x00BD7058: 0x00B4027C,  # person.set_leave (event 78)
    0x00BD709C: 0x00B485C4,  # person.itemtohome (event 78)
    0x00BD70E8: 0x00B40294,  # person.set_feel (event 78)
    0x00BD7134: 0x00B40294,  # person.set_feel (event 78)
    0x00BD71C0: 0x00B72B70,  # root.addhistorya (event 78)
    0x00BD726C: 0x00B452A4,  # person.addhistory (event 78)
    0x00BD7374: 0x00B452A4,  # person.addhistory (event 78)
    0x00BD7E10: 0x00B40294,  # person.set_feel (event 79)
    0x00BD7E5C: 0x00B40294,  # person.set_feel (event 79)
    0x00BD7EE8: 0x00B72B70,  # root.addhistorya (event 79)
    0x00BD7F94: 0x00B452A4,  # person.addhistory (event 79)
}

# All direct person.setpartner calls inside the pinned root.doevent body. The
# event IDs come from the branch cases mapped in the same hash-pinned body and
# the event 81/113/145 callback analysis; only these callback cases change the
# native person.partner field through this setter.
EXPECTED_DOEVENT_SETPARTNER_CALL_TARGETS = {
    0x00BD6F80: 78,
    0x00BD7464: 35,
    0x00BD83F4: 81,
    0x00BD8B38: 113,
    0x00BD9494: 145,
}

EXPECTED_DOEVENT_WEDDING_CALLS = {
    0x00BD73C8: {"event_id": 78, "participant_index": 1},
    0x00BD785C: {"event_id": 35, "participant_index": 1},
    0x00BD867C: {"event_id": 81, "participant_index": 1},
    0x00BD86C0: {"event_id": 81, "participant_index": 2},
    0x00BD97AC: {"event_id": 145, "participant_index": 1},
    0x00BD97F0: {"event_id": 145, "participant_index": 2},
}

EXPECTED_ITEMTOHOME_METHOD_CALL_TARGETS = {
    0x00B48780: 0x00B342DC,  # equip.set_owner
    0x00B48794: 0x00B3F500,  # person.addequipeff
    0x00B4879C: 0x00B40B9C,  # person.addbookeff
    0x00B487A4: 0x00B3F8A8,  # person.addlegacyeff
}

EXPECTED_PRIMARY_HISTORY_DISPATCH = {
    35: 0x00AD6F68, 36: 0x00AD86C4, 78: 0x00AD5DF4, 79: 0x00AD53A0, 80: 0x00ADA48C,
}
EXPECTED_PERSONAL_HISTORY_DISPATCH = {
    35: 0x00AF303C, 36: 0x00AF45D4, 37: 0x00AF2E20,
    78: 0x00AF89E4, 79: 0x00AFCAD0, 80: 0x00AFBFA8,
}
PRIMARY_HISTORY_TABLE_ADDRESS = 0x001A99F40
PRIMARY_HISTORY_BRANCH_BASE = 0x00AD1D1C
PERSONAL_HISTORY_TABLE_ADDRESS = 0x001A9A3BA
PERSONAL_HISTORY_BRANCH_BASE = 0x00AF1734
PERSONAL_HISTORY_SECOND_TABLE_ADDRESS = 0x001A9A452
PERSONAL_HISTORY_SECOND_BRANCH_BASE = 0x00AF89E4
EXPECTED_RESOURCE_HASHES = {
    RESOURCE_ASSET: "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
    RESOURCE_EXPORT: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}
EXPECTED_RESOURCE_TEXTS = {
    "eventt350": "互通心意，結為了道侣，兩人胸中欣悅，突破機率雙雙增加10%",
    "eventt360": "互通心意，意欲結為道侶，卻因掌門的阻止黯然分離，胸中鬱壘，突破機率減少5%",
    "eventt780": "和",
    "eventt781": "日久生情，意欲結為道侶，是否同意？",
    "eventt782": "日久生情，結為了道侶，雙方突破機率增加10%",
    "ieventt782": "日久生情，結為了道侶，突破機率增加10%",
    "eventt790": "日久生情，意欲結為道侶，卻為掌門所阻，兩人心中鬱結，突破機率減少5%",
    "ieventt790": "日久生情，意欲結為道侶，卻為掌門所阻，心中鬱結，突破機率減少5%",
    "ieventt800": "歲與",
    "ieventt801": "結為了道侣，並以客卿身份搬入了",
}


def decode_conditional_target(address: int, word: int) -> int:
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"expected AArch64 B.cond at {address:#x}, got {word:#010x}")
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return address + (immediate << 2)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    binary = UNITY.read_bytes()
    if sha256(binary) != TARGET["unityframework_sha256"]:
        raise ValueError("UnityFramework hash differs from the pinned app build")
    segments = macho_segments(binary)

    callers = verify_direct_callers(
        0x00B485C4, EXPECTED_CALLERS,
        {name: digest for name, digest in CALLER_FILES.items() if name in {"person.txt", "root.txt"}},
        "person.itemtohome"
    )
    call_targets = {
        address: decode_bl_target(address, read_instruction(binary, segments, address))
        for address in callers
    }
    if set(call_targets.values()) != {0x00B485C4}:
        raise ValueError("a verified itemtohome call site no longer targets its method entry")

    words = {
        address: read_instruction(binary, segments, address)
        for address in EVENT_DISPATCH_WORDS
    }
    if words != EVENT_DISPATCH_WORDS:
        raise ValueError("root.doevent event-dispatch instruction anchors changed")

    relationship_words = {
        address: read_instruction(binary, segments, address)
        for address in RELATIONSHIP_OUTCOME_WORDS
    }
    if relationship_words != RELATIONSHIP_OUTCOME_WORDS:
        raise ValueError("root.doevent relationship outcome instruction anchors changed")
    outcome_call_targets = {
        address: decode_bl_target(address, read_instruction(binary, segments, address))
        for address in EXPECTED_OUTCOME_CALL_TARGETS
    }
    if outcome_call_targets != EXPECTED_OUTCOME_CALL_TARGETS:
        raise ValueError("root.doevent relationship outcome call targets changed")
    itemtohome_method_call_targets = {
        address: decode_bl_target(address, read_instruction(binary, segments, address))
        for address in EXPECTED_ITEMTOHOME_METHOD_CALL_TARGETS
    }
    if itemtohome_method_call_targets != EXPECTED_ITEMTOHOME_METHOD_CALL_TARGETS:
        raise ValueError("person.itemtohome ownership/effect refresh call targets changed")
    helper_words = {
        address: read_instruction(binary, segments, address)
        for address in RELATIONSHIP_HELPER_WORDS
    }
    if helper_words != RELATIONSHIP_HELPER_WORDS:
        raise ValueError("person.setpartner/set_feel instruction anchors changed")

    doevent_partner_call_targets = {}
    for address in range(0x00BD6540, 0x00BD9E50, 4):
        instruction = read_instruction(binary, segments, address)
        if (instruction & 0xFC000000) == 0x94000000:
            target = decode_bl_target(address, instruction)
            if target == 0x00B4C008:
                doevent_partner_call_targets[address] = target
    if set(doevent_partner_call_targets) != set(EXPECTED_DOEVENT_SETPARTNER_CALL_TARGETS):
        raise ValueError("root.doevent person.setpartner direct-call inventory changed")

    doevent_wedding_call_targets = {}
    for address in range(0x00BD6540, 0x00BD9E50, 4):
        instruction = read_instruction(binary, segments, address)
        if (instruction & 0xFC000000) == 0x94000000:
            target = decode_bl_target(address, instruction)
            if target == 0x00B4A2B4:
                doevent_wedding_call_targets[address] = target
    if set(doevent_wedding_call_targets) != set(EXPECTED_DOEVENT_WEDDING_CALLS):
        raise ValueError("root.doevent person.wedding direct-call inventory changed")

    person_text = (PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt").read_text(encoding="utf-8")
    root_text = (PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt").read_text(encoding="utf-8")
    setter_header = "Method: System.Void setpartner(System.Int32 p0n)"
    setter_start = person_text.index(setter_header)
    setter_end = person_text.find("\nMethod: ", setter_start + len(setter_header))
    setter_text = person_text[setter_start:setter_end if setter_end >= 0 else None]
    setter_disassembly = setter_text.split("ISIL:", 1)[0]
    setter_stores = [line.strip() for line in setter_disassembly.splitlines() if "STR " in line]
    expected_partner_stores = [
        "0x00B4C038 STR W20, [X19 + 0xA4]",
        "0x00B4C078 STR W20, [X19 + 0xA4]",
        "0x00B4C0A8 STR W20, [X31 + 0xC]",
        "0x00B4C0C4 STR W9, [X8 + 0xA4]",
    ]
    if setter_stores != expected_partner_stores:
        raise ValueError("person.setpartner field stores changed")
    if "+ 0x164" in setter_disassembly or "+0x164" in setter_disassembly:
        raise ValueError("person.setpartner unexpectedly writes the separate _partner0 field")
    root_header = "Method: System.Void doevent(System.Int32[] temp)"
    root_start = root_text.index(root_header)
    root_end = root_text.find("\nMethod: ", root_start + len(root_header))
    root_doevent_text = root_text[root_start:root_end if root_end >= 0 else None]
    if root_doevent_text.count("Call person.setpartner,") != len(EXPECTED_DOEVENT_SETPARTNER_CALL_TARGETS):
        raise ValueError("Cpp2IL root.doevent person.setpartner call count changed")
    if root_doevent_text.count("Call person.wedding,") != len(EXPECTED_DOEVENT_WEDDING_CALLS):
        raise ValueError("Cpp2IL root.doevent person.wedding call count changed")

    primary_table = add_target(binary, 0x00AD1D08, 9, adrp_target(binary, 0x00AD1D04, 9))
    personal_table = add_target(binary, 0x00AF1720, 10, adrp_target(binary, 0x00AF171C, 10))
    if primary_table != PRIMARY_HISTORY_TABLE_ADDRESS or personal_table != PERSONAL_HISTORY_TABLE_ADDRESS:
        raise ValueError("primary or personal history dispatch table changed")
    personal_second_table = add_target(binary, 0x00AF89D0, 10, adrp_target(binary, 0x00AF89CC, 10))
    if personal_second_table != PERSONAL_HISTORY_SECOND_TABLE_ADDRESS:
        raise ValueError("second personal-history dispatch table changed")
    history_dispatches = {"sect": {}, "personal": {}}
    for event_id in EXPECTED_PRIMARY_HISTORY_DISPATCH:
        halfword = decode_halfword(binary, segments, primary_table + event_id * 2)
        target = PRIMARY_HISTORY_BRANCH_BASE + (halfword << 2)
        if target != EXPECTED_PRIMARY_HISTORY_DISPATCH[event_id]:
            raise ValueError(f"sect history event {event_id} dispatch target changed: {target:#x}")
        history_dispatches["sect"][event_id] = {"table_entry": hex(primary_table + event_id * 2),
                                                  "halfword": hex(halfword), "target": hex(target)}
    for event_id in EXPECTED_PERSONAL_HISTORY_DISPATCH:
        if event_id < 78:
            table = personal_table
            first_event = 2
            branch_base = PERSONAL_HISTORY_BRANCH_BASE
        else:
            table = personal_second_table
            first_event = 78
            branch_base = PERSONAL_HISTORY_SECOND_BRANCH_BASE
        entry = table + (event_id - first_event) * 2
        halfword = decode_halfword(binary, segments, entry)
        target = branch_base + (halfword << 2)
        if target != EXPECTED_PERSONAL_HISTORY_DISPATCH[event_id]:
            raise ValueError(f"personal history event {event_id} dispatch target changed: {target:#x}")
        history_dispatches["personal"][event_id] = {"table_entry": hex(entry),
                                                     "halfword": hex(halfword), "target": hex(target)}

    resource_hashes = {}
    for path, digest in EXPECTED_RESOURCE_HASHES.items():
        content = path.read_bytes()
        if sha256(content) != digest:
            raise ValueError(f"pinned resource source changed: {path}")
        resource_hashes[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)] = digest
    resource_data = json.loads(RESOURCE_EXPORT.read_text(encoding="utf-8"))
    resource_texts = {key: resource_data.get(key) for key in EXPECTED_RESOURCE_TEXTS}
    if resource_texts != EXPECTED_RESOURCE_TEXTS:
        raise ValueError("relationship event resource candidate text changed")

    def event_calls(event_id: int, start: int, end: int) -> list[int]:
        return sorted(address for address, method in callers.items()
                      if method == "System.Void doevent(System.Int32[] temp)"
                      and start <= address < end)

    cases = [
        {"event_id": 35, "entry": "0x00BD73F4", "next_case_entry": "0x00BD7A94",
         "itemtohome_calls": event_calls(35, 0x00BD73F4, 0x00BD7A94),
         "dispatch": "CMP W9, 35; B.EQ 0xBD73F4"},
        {"event_id": 36, "entry": "0x00BD6CEC", "next_case_entry": "0x00BD6F00",
         "itemtohome_calls": event_calls(36, 0x00BD6CEC, 0x00BD6F00),
         "dispatch": "CMP W9, 36; B.NE default; event 36 falls through"},
        {"event_id": 78, "entry": "0x00BD6F00", "next_case_entry": "0x00BD7DA8",
         "itemtohome_calls": event_calls(78, 0x00BD6F00, 0x00BD73F4),
         "dispatch": "CMP W9, 78; B.LE 0xBD6F00; local CMP W9, 78"},
        {"event_id": 79, "entry": "0x00BD7DA8", "next_case_entry": "0x00BD8384",
         "itemtohome_calls": event_calls(79, 0x00BD7DA8, 0x00BD8384),
         "dispatch": "CMP W9, 79; B.EQ 0xBD7DA8"},
        {"event_id": 52, "entry": "0x00BD7A94", "next_case_entry": "0x00BD804C",
         "itemtohome_calls": event_calls(52, 0x00BD7A94, 0x00BD804C),
         "dispatch": "CMP W9, 52; B.EQ 0xBD7A94"},
        {"event_id": 71, "entry": "0x00BD65F4", "next_case_entry": "0x00BD6CDC",
         "itemtohome_calls": event_calls(71, 0x00BD65F4, 0x00BD6CDC),
         "dispatch": "CMP W9, 71; B.NE default; event 71 falls through"},
        {"event_id": 165, "entry": "0x00BD97F8", "next_case_entry": "0x00BD9CBC",
         "itemtohome_calls": event_calls(165, 0x00BD97F8, 0x00BD9CBC),
         "dispatch": "CMP W9, 165; B.EQ 0xBD97F8"},
    ]
    expected_event_calls = {
        35: [0x00BD7580],
        36: [],
        78: [0x00BD709C],
        79: [],
        52: [0x00BD7C10],
        71: [0x00BD68D8, 0x00BD691C],
        165: [0x00BD9974],
    }
    for case in cases:
        event_id = case["event_id"]
        if case["itemtohome_calls"] != expected_event_calls[event_id]:
            raise ValueError(f"event {event_id} callsite-to-case attribution changed")

    branch_targets = {
        "event_35": decode_conditional_target(0x00BD6CE0, words[0x00BD6CE0]),
        "event_52": decode_conditional_target(0x00BD65E0, words[0x00BD65E0]),
        "event_53": decode_conditional_target(0x00BD65E8, words[0x00BD65E8]),
        "event_71_default": decode_conditional_target(0x00BD65F0, words[0x00BD65F0]),
        "event_36_default": decode_conditional_target(0x00BD6CE8, words[0x00BD6CE8]),
        "event_78_range": decode_conditional_target(0x00BD6A64, words[0x00BD6A64]),
        "event_79": decode_conditional_target(0x00BD6A6C, words[0x00BD6A6C]),
        "event_78_default": decode_conditional_target(0x00BD6F0C, words[0x00BD6F0C]),
        "event_165": decode_conditional_target(0x00BD909C, words[0x00BD909C]),
    }
    expected_targets = {
        "event_35": 0x00BD73F4,
        "event_52": 0x00BD7A94,
        "event_53": 0x00BD804C,
        "event_71_default": 0x00BD8AAC,
        "event_36_default": 0x00BD8AAC,
        "event_78_range": 0x00BD6F00,
        "event_79": 0x00BD7DA8,
        "event_78_default": 0x00BD8AAC,
        "event_165": 0x00BD97F8,
    }
    if branch_targets != expected_targets:
        raise ValueError("root.doevent branch targets changed")

    output = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_DIRECT_CALL_INVENTORY_AND_CORRECTED_EVENT_CASES",
        "target": TARGET,
        "authority": "Shipped ARM64 instruction bytes plus hash-pinned Cpp2IL ISIL; static only",
        "method": {
            "name": "person.itemtohome()",
            "entry": "0x00B485C4",
            "verified_side_effect_calls": [
                {"address": hex(address), "target": hex(target), "method": name}
                for address, target, name in [
                    (0x00B48780, itemtohome_method_call_targets[0x00B48780], "equip.set_owner"),
                    (0x00B48794, itemtohome_method_call_targets[0x00B48794], "person.addequipeff"),
                    (0x00B4879C, itemtohome_method_call_targets[0x00B4879C], "person.addbookeff"),
                    (0x00B487A4, itemtohome_method_call_targets[0x00B487A4], "person.addlegacyeff"),
                ]
            ],
        },
        "direct_call_inventory": {
            "status": "complete_within_pinned_cpp2il_isil_files",
            "call_count": len(callers),
            "call_sites": [
                {"address": hex(address), "caller": callers[address], "target": hex(call_targets[address])}
                for address in sorted(callers)
            ],
            "source_files": [
                {"path": f".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/{name}",
                 "sha256": digest}
                for name, digest in sorted(CALLER_FILES.items()) if name in {"person.txt", "root.txt"}
            ],
        },
        "root_doevent_case_mapping": {
            "dispatch_instruction_words": {hex(address): hex(word) for address, word in words.items()},
            "cases": cases,
            "other_callers": [
                {"caller": "System.Void leaveevent()", "count": 5,
                 "call_sites": [hex(a) for a, method in sorted(callers.items()) if method == "System.Void leaveevent()"]},
                {"caller": "System.Void dischampion()", "count": 1,
                 "call_sites": [hex(a) for a, method in sorted(callers.items()) if method == "System.Void dischampion()"]},
            ],
        },
        "relationship_outcome_rules": {
            "authority": "Hash-pinned ARM64 and Cpp2IL evidence; static branch effects only",
            "person_setpartner_field_effect": {
                "method": "person.setpartner(System.Int32)",
                "entry": "0x00B4C008",
                "primary_field": "person.partner (+0xA4)",
                "stores": expected_partner_stores,
                "does_not_write": "person._partner0 (+0x164)",
                "root_doevent_direct_callers": [
                    {"address": hex(address), "event_id": event_id, "target": hex(doevent_partner_call_targets[address])}
                    for address, event_id in sorted(EXPECTED_DOEVENT_SETPARTNER_CALL_TARGETS.items())
                ],
            },
            "person_wedding_call_inventory": {
                "method": "person.wedding()",
                "entry": "0x00B4A2B4",
                "direct_call_count": len(doevent_wedding_call_targets),
                "calls": [
                    {
                        "address": hex(address),
                        "event_id": rule["event_id"],
                        "participant_index": rule["participant_index"],
                        "target": hex(doevent_wedding_call_targets[address]),
                    }
                    for address, rule in sorted(EXPECTED_DOEVENT_WEDDING_CALLS.items())
                ],
                "event_wedding_participant_indexes": {
                    "52": [],
                    "53": [],
                    "35": [1],
                    "78": [1],
                    "81": [1, 2],
                    "113": [],
                    "145": [1, 2],
                },
            },
            "events": {
                "35": {
                    "dispatch_entry": "0x00BD73F4",
                    "known_effects": [
                        "person.setpartner is called with person ID from temp[1] and partner ID from temp[2]; the setter writes reciprocal partner IDs when the second person resolves",
                        "the person resolved from temp[2] is set live=true, guest=false, and leave=false, then receives person.itemtohome",
                        "each participant's current _feel at person offset +0x138 is incremented by 10 and written through person.set_feel",
                        "onevent is cleared for both participants, root.addhistorya receives the original event array, and personal events 35 and 37 are written",
                        "after event-37 personal history, person.wedding is called on the person resolved from temp[1]",
                    ],
                    "execution_order": [
                        "resolve temp[1], setpartner(temp[2])",
                        "resolve temp[2], set live=true, guest=false, leave=false",
                        "resolve temp[2], call person.itemtohome",
                        "add 10 _feel to temp[1], then temp[2]",
                        "clear onevent on temp[1], then temp[2]",
                        "root.addhistorya(original event array)",
                        "write personal event 35 [0,35,temp[2]] to temp[1]",
                        "write personal event 37 [0,37,age(temp[2]),temp[1]] to temp[2]",
                        "call person.wedding() on temp[1]",
                    ],
                    "setpartner_call": "0x00BD7464 -> 0x00B4C008",
                    "source_person_state_calls": {
                        "set_live": "0x00BD74AC -> 0x00B3F0C0",
                        "set_guest": "0x00BD74F4 -> 0x00B402AC",
                        "set_leave": "0x00BD753C -> 0x00B4027C",
                        "itemtohome": "0x00BD7580 -> 0x00B485C4",
                    },
                    "itemtohome_method": "sets each resolved equipped item's owner to the temp[2] person ID without clearing slots, then calls addequipeff, addbookeff, and addlegacyeff",
                    "feel_updates": [
                        {"read_pc": "0x00BD75C0", "add_pc": "0x00BD75C4", "set_feel_call_pc": "0x00BD75CC"},
                        {"read_pc": "0x00BD760C", "add_pc": "0x00BD7610", "set_feel_call_pc": "0x00BD7618"},
                    ],
                    "sect_history_call": "0x00BD76A4 -> root.addhistorya",
                    "sect_history_dispatch": history_dispatches["sect"][35],
                    "personal_history_dispatch": history_dispatches["personal"][35],
                    "personal_history_calls": [
                        {"event_id": 35, "call": "0x00BD7738 -> person.addhistory", "dispatch": history_dispatches["personal"][35]},
                        {"event_id": 37, "call": "0x00BD7818 -> person.addhistory", "dispatch": history_dispatches["personal"][37]},
                    ],
                    "wedding_tail_call": "0x00BD785C -> person.wedding()",
                    "resource_candidate": {"key": "eventt350", "text": resource_texts["eventt350"],
                                            "selection_status": "candidate_only; formatter key selection is not yet pinned"},
                },
                "36": {
                    "dispatch_entry": "0x00BD6CEC",
                    "known_effects": [
                        "the person resolved from temp[2] is set live=true through person.set_live",
                        "onevent is cleared for the persons resolved from temp[1] and temp[2] (native byte offset +0x13C)",
                        "root.addhistorya receives the original event array; person.addhistory writes [0,36,temp[2]] to the person resolved from temp[1]",
                        "the person resolved from temp[1] has _feel at offset +0x138 reduced by 5 through person.set_feel",
                        "the branch then calls root.guestevent for a person resolved from temp[2]",
                    ],
                    "execution_order": [
                        "resolve temp[2] and person.set_live(true)",
                        "resolve temp[1] and clear onevent",
                        "resolve temp[2] and clear onevent",
                        "root.addhistorya(original event array)",
                        "resolve temp[1] and person.addhistory([0,36,temp[2]])",
                        "resolve temp[1] and person.set_feel(current feel - 5)",
                        "resolve temp[2] and root.guestevent(temp[2])",
                    ],
                    "live_byte_helper": {"getter": "0x00B3F0B8 -> person +0x60", "setter": "0x00B3F108 -> person +0x60", "dirty_byte": "0x00B3F110 -> person +0x10"},
                    "onevent_clear_write_pcs": ["0x00BD6D90", "0x00BD6DD0"],
                    "live_set_call": "0x00BD6D50 -> person.set_live(true)",
                    "feel_updates": [
                        {"read_pc": "0x00BD6EB0", "subtract_pc": "0x00BD6EB4", "set_feel_call_pc": "0x00BD6EBC"},
                    ],
                    "sect_history_call": "0x00BD6DDC -> root.addhistorya",
                    "sect_history_dispatch": history_dispatches["sect"][36],
                    "personal_history_dispatch": history_dispatches["personal"][36],
                    "resource_candidate": {"key": "eventt360", "text": resource_texts["eventt360"],
                                            "selection_status": "candidate_only; formatter key selection is not yet pinned"},
                    "temp2_semantics": "temp[2] is the related source-person ID: it is written into the temp[1] person's personal event-36 payload and passed to root.guestevent",
                },
                "78": {
                    "dispatch_entry": "0x00BD6F00",
                    "known_effects": [
                        "person.setpartner is called for the person resolved from temp[1] with temp[3] as partner ID; the setter writes the reciprocal ID when that person resolves",
                        "the person resolved from temp[3] is set live=true, guest=false, and leave=false, then receives person.itemtohome",
                        "both resolved participants' current _feel values at offset +0x138 are incremented by 10 through person.set_feel",
                        "onevent is cleared for both participants, root.addhistorya receives the event array, and personal history records 78 and 80 are written",
                    ],
                    "partner_call": "0x00BD6F80 -> 0x00B4C008",
                    "second_person_state_calls": {
                        "set_live": "0x00BD6FC8 -> 0x00B3F0C0",
                        "set_guest": "0x00BD7010 -> 0x00B402AC",
                        "set_leave": "0x00BD7058 -> 0x00B4027C",
                        "itemtohome": "0x00BD709C -> 0x00B485C4",
                    },
                    "feel_updates": [
                        {"read_pc": "0x00BD70DC", "add_pc": "0x00BD70E0", "set_feel_call_pc": "0x00BD70E8"},
                        {"read_pc": "0x00BD7128", "add_pc": "0x00BD712C", "set_feel_call_pc": "0x00BD7134"},
                    ],
                    "sect_history_call": "0x00BD71C0 -> root.addhistorya",
                    "personal_history_calls": [
                        {"event_id": 78, "call": "0x00BD726C -> person.addhistory", "dispatch": history_dispatches["personal"][78]},
                        {"event_id": 80, "call": "0x00BD7374 -> person.addhistory", "dispatch": history_dispatches["personal"][80]},
                    ],
                    "sect_history_dispatch": history_dispatches["sect"][78],
                    "resource_candidates": {
                        "prompt": {"key": "eventt781", "text": resource_texts["eventt781"]},
                        "accepted_outcome": {"key": "eventt782", "text": resource_texts["eventt782"]},
                        "personal_accepted_outcome": {"key": "ieventt782", "text": resource_texts["ieventt782"]},
                        "moved_person_history": {"key": "ieventt801", "text": resource_texts["ieventt801"]},
                    },
                    "choice_interpretation": "acceptance is inferred from the localized prompt/outcome and the branch's partner, +10 _feel, and intake-related writes",
                },
                "79": {
                    "dispatch_entry": "0x00BD7DA8",
                    "known_effects": [
                        "both resolved participants' current _feel values at offset +0x138 are reduced by 5 through person.set_feel",
                        "onevent is cleared for both participants, root.addhistorya receives the event array, and a personal event-79 record is written",
                    ],
                    "feel_updates": [
                        {"read_pc": "0x00BD7E04", "subtract_pc": "0x00BD7E08", "set_feel_call_pc": "0x00BD7E10"},
                        {"read_pc": "0x00BD7E50", "subtract_pc": "0x00BD7E54", "set_feel_call_pc": "0x00BD7E5C"},
                    ],
                    "sect_history_call": "0x00BD7EE8 -> root.addhistorya",
                    "personal_history_call": "0x00BD7F94 -> person.addhistory",
                    "sect_history_dispatch": history_dispatches["sect"][79],
                    "personal_history_dispatch": history_dispatches["personal"][79],
                    "resource_candidates": {
                        "outcome": {"key": "eventt790", "text": resource_texts["eventt790"]},
                        "personal_outcome": {"key": "ieventt790", "text": resource_texts["ieventt790"]},
                    },
                    "choice_interpretation": "refusal is inferred from the localized outcome and the branch's lack of partner assignment plus -5 _feel writes",
                },
            },
            "helper_instruction_words": {hex(address): hex(word) for address, word in helper_words.items()},
            "outcome_instruction_words": {hex(address): hex(word) for address, word in relationship_words.items()},
            "resource_source_hashes": resource_hashes,
            "limitations": [
                "Event 35/36/78/79 dispatch, relationship/feel writes, and formatter jump targets are static only; event trigger selection, UI callback context, and runtime timing remain unresolved.",
                "eventt350/eventt360 and eventt781/eventt782/eventt790/ieventt790/eventt801 are hash-pinned TextAsset candidates; exact formatter selection and output assembly are not verified for this interaction.",
                "Events 35 and 78 call person.itemtohome; the detailed gear/effect consequences and any other branch side effects are outside this focused rule map.",
                "Event 36 is not the two-person refusal path: its mapped branch subtracts 5 _feel once and calls root.guestevent. The separate two-person -5 branch is event 79.",
                "No local gameplay event trigger or result callback is integrated from this static mapping.",
            ],
        },
        "limitations": [
            "The inventory is complete only within the two hash-pinned Assembly-CSharp ISIL files; it does not exclude indirect, reflective, or omitted binary call paths.",
            "Event IDs identify root.doevent dispatch cases, not localized narrative labels or all conditional side effects.",
            "person.leaveevent and root.dischampion trigger conditions and complete gameplay consequences remain unresolved.",
            "The presence of a direct itemtohome call does not prove the corresponding local prototype path is integrated.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT.relative_to(PROJECT)), "status": output["status"],
                      "direct_calls": len(callers), "root_event_cases": len(cases)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
