#!/usr/bin/env python3
"""Pin native adday personal-history formatters and their writer payloads."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

from analyze_native_person_history_formatter import (
    SECOND_TABLE_BRANCH_BASE,
    decode_halfword,
    decode_string_literal_handle,
    read_word,
)
from extract_static_game_data import (
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    decode_movz_w,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
INFOHISTORY = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
PERSON = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-adday-companion-history-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    INFOHISTORY: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    PERSON: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    TEXT_ASSET: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

SECOND_TABLE_VA = 0x01A9A452

ADDAY_PARTNER_FIELD_GATES = {
    "event142_source_partner_minus_one_gate": (0x00B1EF28, 19),
    "event142_old_partner_lookup": (0x00B1EF68, 19),
    "event142_friend_unpartnered_gate": (0x00B1F180, 20),
    "event145_candidate_unpartnered_gate": (0x00B2157C, 8),
}

EVENTS = {
    103: {
        "target": 0x00AFB1B4,
        "array_length": 7,
        "stores": ((0x00AFB27C, 0), (0x00AFB2BC, 1), (0x00AFB2F4, 2),
                   (0x00AFB32C, 3), (0x00AFB344, 4), (0x00AFB37C, 5), (0x00AFB3B4, 6)),
        "reads": ((0x00AFB220, 0), (0x00AFB28C, 2), (0x00AFB304, 3), (0x00AFB354, 3)),
        "resources": (
            ("event0", 0x00AFB1F4, 0x00AFB1F8, 0x00AFB1FC, 0x00AFB210, 8, 1, 0x00CC027C, 0x001E6AF30),
            ("event1", 0x00AFB240, 0x00AFB244, 0x00AFB248, 0x00AFB254, 8, 1, 0x00CC027C, 0x001E6AF40),
            ("name", 0x00AFB29C, 0x00AFB2A0, 0x00AFB2A4, 0x00AFB2AC, 21, 0, 0x00DF466C, 0x001E6E478),
            ("eventt1030", 0x00AFB2D0, 0x00AFB2D4, 0x00AFB2D8, 0x00AFB2E4, 8, 1, 0x00CC027C, 0x001E6AFC8),
            ("，", 0x00AFB330, 0x00AFB334, 0x00AFB338, None, 8, 2, None, 0x001E73350),
            ("eventt1031", 0x00AFB390, 0x00AFB394, 0x00AFB398, 0x00AFB3A4, 8, 1, 0x00CC027C, 0x001E6AFD0),
        ),
    },
    104: {
        "target": 0x00AFFC0C,
        "array_length": 9,
        "stores": ((0x00AFFCD4, 0), (0x00AFFD14, 1), (0x00AFFD4C, 2),
                   (0x00AFFD84, 3), (0x00AFFD9C, 4), (0x00AFFDD4, 5),
                   (0x00AFFE0C, 6), (0x00AFFE44, 7), (0x00AFFE7C, 8)),
        "reads": ((0x00AFFC78, 0), (0x00AFFCE4, 2), (0x00AFFD5C, 3),
                  (0x00AFFDAC, 3), (0x00AFFE1C, 2)),
        "resources": (
            ("event0", 0x00AFFC4C, 0x00AFFC50, 0x00AFFC54, 0x00AFFC68, 8, 1, 0x00CC027C, 0x001E6AF30),
            ("event1", 0x00AFFC98, 0x00AFFC9C, 0x00AFFCA0, 0x00AFFCAC, 8, 1, 0x00CC027C, 0x001E6AF40),
            ("name", 0x00AFFCF4, 0x00AFFCF8, 0x00AFFCFC, 0x00AFFD04, 21, 0, 0x00DF466C, 0x001E6E478),
            ("eventt1030", 0x00AFFD28, 0x00AFFD2C, 0x00AFFD30, 0x00AFFD3C, 8, 1, 0x00CC027C, 0x001E6AFC8),
            ("，", 0x00AFFD88, 0x00AFFD8C, 0x00AFFD90, None, 8, 2, None, 0x001E73350),
            ("eventt1031", 0x00AFFDE8, 0x00AFFDEC, 0x00AFFDF0, 0x00AFFDFC, 8, 1, 0x00CC027C, 0x001E6AFD0),
            ("eventt1040", 0x00AFFE58, 0x00AFFE5C, 0x00AFFE60, 0x00AFFE6C, 8, 1, 0x00CC027C, 0x001E6AFD8),
        ),
    },
    107: {
        "target": 0x00AFC1C4,
        "array_length": 1,
        "stores": ((0x00AFC2BC, 0),),
        "reads": ((0x00AFC230, 0),),
        "resources": (
            ("event0", 0x00AFC204, 0x00AFC208, 0x00AFC20C, 0x00AFC220, 8, 1, 0x00CC027C, 0x001E6AF30),
            ("event1", 0x00AFC250, 0x00AFC254, 0x00AFC258, 0x00AFC264, 8, 1, 0x00CC027C, 0x001E6AF40),
            ("eventt1070", 0x00AFC27C, 0x00AFC280, 0x00AFC284, 0x00AFC290, 8, 1, 0x00CC027C, 0x001E6AFF0),
        ),
    },
    108: {
        "target": 0x00AFD918,
        "array_length": 5,
        "stores": ((0x00AFD9E0, 0), (0x00AFDA20, 1), (0x00AFDA58, 2),
                   (0x00AFDA90, 3), (0x00AFDAC8, 4)),
        "reads": ((0x00AFD984, 0), (0x00AFD9F0, 2), (0x00AFDA68, 2)),
        "resources": (
            ("event0", 0x00AFD958, 0x00AFD95C, 0x00AFD960, 0x00AFD974, 8, 1, 0x00CC027C, 0x001E6AF30),
            ("event1", 0x00AFD9A4, 0x00AFD9A8, 0x00AFD9AC, 0x00AFD9B8, 8, 1, 0x00CC027C, 0x001E6AF40),
            ("name", 0x00AFDA00, 0x00AFDA04, 0x00AFDA08, 0x00AFDA10, 21, 0, 0x00DF466C, 0x001E6E478),
            ("eventt1080", 0x00AFDA34, 0x00AFDA38, 0x00AFDA3C, 0x00AFDA48, 8, 1, 0x00CC027C, 0x001E6AFF8),
            ("eventt1081", 0x00AFDAA4, 0x00AFDAA8, 0x00AFDAAC, 0x00AFDAB8, 8, 1, 0x00CC027C, 0x001E6B000),
        ),
    },
    109: {
        "target": 0x00AFC2C4,
        "array_length": 5,
        "stores": ((0x00AFC2BC, 0), (0x00AFC3CC, 1), (0x00AFC404, 2),
                   (0x00AFC43C, 3), (0x00AFC474, 4)),
        "reads": ((0x00AFC330, 0), (0x00AFC39C, 2), (0x00AFC414, 2)),
        "resources": (
            ("event0", 0x00AFC304, 0x00AFC308, 0x00AFC30C, 0x00AFC320, 8, 1, 0x00CC027C, 0x001E6AF30),
            ("event1", 0x00AFC350, 0x00AFC354, 0x00AFC358, 0x00AFC364, 8, 1, 0x00CC027C, 0x001E6AF40),
            ("name", 0x00AFC3AC, 0x00AFC3B0, 0x00AFC3B4, 0x00AFC3BC, 21, 0, 0x00DF466C, 0x001E6E478),
            ("eventt1090", 0x00AFC3E0, 0x00AFC3E4, 0x00AFC3E8, 0x00AFC3F4, 8, 1, 0x00CC027C, 0x001E6B008),
            ("eventt1081", 0x00AFC450, 0x00AFC454, 0x00AFC458, 0x00AFC464, 8, 1, 0x00CC027C, 0x001E6B000),
        ),
    },
}


WRITER_EVIDENCE = {
    103: {"array_va": 0x00B1EABC, "length": 4, "event_store": 0x00B1EAD8,
          "source_id_store": 0x00B1EAE8, "partner_id_store": 0x00B1EAF8,
          "person_addhistory_calls": ((0x00B1EB08, 20), (0x00B1EBCC, 19)),
          "main_history": {"array_va": 0x00B1EB2C, "event_store": 0x00B1EB44,
                           "source_id_store": 0x00B1EB54, "partner_id_store": 0x00B1EB64,
                           "append_call": 0x00B1EB78}},
    104: {"array_va": 0x00B1BEBC, "length": 4, "event_store": 0x00B1BED8,
          "source_id_store": 0x00B1BEE8, "partner_id_store": 0x00B1BEF8,
          "person_addhistory_calls": ((0x00B1BF08, 20), (0x00B1BFCC, 19)),
          "main_history": {"array_va": 0x00B1BF2C, "event_store": 0x00B1BF44,
                           "source_id_store": 0x00B1BF54, "partner_id_store": 0x00B1BF64,
                           "append_call": 0x00B1BF78}},
    107: {"array_va": 0x00B1DE00, "length": 2, "event_store": 0x00B1DE1C,
          "person_addhistory_calls": ((0x00B1DE2C, 19),)},
    108: {"array_va": 0x00B1D020, "length": 3, "event_store": 0x00B1D03C,
          "source_id_store": 0x00B1D04C, "person_addhistory_calls": ((0x00B1D05C, 19),)},
    109: {"array_va": 0x00B1D178, "length": 3, "event_store": 0x00B1D194,
          "source_id_store": 0x00B1D1A4, "person_addhistory_calls": ((0x00B1D1B4, 19),)},
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_writer(binary: bytes, segments: list[dict[str, int]], event_id: int, spec: dict[str, int]) -> dict[str, object]:
    length = decode_movz_w(binary, segments, spec["array_va"], 1)
    if length != spec["length"]:
        raise ValueError(f"event {event_id} history input length changed: {length}")
    native_code = event_id
    event_register = 8 if event_id == 107 else 9
    if decode_movz_w(binary, segments, spec["event_store"], event_register) != native_code:
        raise ValueError(f"event {event_id} writer code changed")
    personal_writes = []
    for call, receiver_register in spec["person_addhistory_calls"]:
        receiver_line = f"0x{call - 8:08X} MOV X0, X{receiver_register}"
        if receiver_line not in PERSON.read_text(encoding="utf-8"):
            raise ValueError(f"event {event_id} person.addhistory recipient changed at {call:#x}")
        if branch_target(binary, segments, call) != 0x00B452A4:
            raise ValueError(f"event {event_id} no longer writes through person.addhistory at {call:#x}")
        recipient = {19: "sourcePerson", 20: "partnerPerson"}.get(receiver_register)
        if recipient is None:
            raise ValueError(f"event {event_id} has an unclassified addhistory receiver register")
        personal_writes.append({"recipient": recipient, "person_addhistory_call_va": hex(call)})
    result: dict[str, object] = {
        "input_int_array_length": length,
        "event_code": event_id,
        "event_code_store_va": hex(spec["event_store"]),
        "personal_history_writes": personal_writes,
    }
    if "main_history" in spec:
        main = spec["main_history"]
        main_length = decode_movz_w(binary, segments, main["array_va"], 1)
        if main_length != 3:
            raise ValueError(f"event {event_id} shared-history array length changed")
        if decode_movz_w(binary, segments, main["event_store"], 9) != event_id:
            raise ValueError(f"event {event_id} shared-history event code changed")
        source_line = f"0x{main['source_id_store']:08X} LDUR W9, [X19 + 0x28]"
        partner_line = f"0x{main['partner_id_store']:08X} LDR W8, [X20 + 0x28]"
        call = main["append_call"]
        receiver_line = f"0x{call - 8:08X} MOV X0, X21"
        person_text = PERSON.read_text(encoding="utf-8")
        if source_line not in person_text or partner_line not in person_text or receiver_line not in person_text:
            raise ValueError(f"event {event_id} shared-history inputs or receiver changed")
        if branch_target(binary, segments, call) != 0x00B72B70:
            raise ValueError(f"event {event_id} main-history append target changed")
        result["shared_history_append"] = {
            "input_int_array_length": main_length,
            "event_code": event_id,
            "input_tail": ["sourcePersonId", "partnerPersonId"],
            "receiver_register": "X21",
            "append_call_va": hex(call),
            "append_target_va": "0xb72b70",
        }
    if "source_id_store" in spec:
        if "partner_id_store" in spec:
            source_line = f"0x{spec['source_id_store']:08X} LDUR W9, [X19 + 0x28]"
            partner_line = f"0x{spec['partner_id_store']:08X} LDR W8, [X20 + 0x28]"
            if source_line not in PERSON.read_text(encoding="utf-8") or partner_line not in PERSON.read_text(encoding="utf-8"):
                raise ValueError(f"event {event_id} source/partner writer operands changed")
            result["input_tail"] = ["sourcePersonId", "partnerPersonId"]
        else:
            source_line = f"0x{spec['source_id_store']:08X} LDR W8, [X19 + 0x28]"
            if source_line not in PERSON.read_text(encoding="utf-8"):
                raise ValueError(f"event {event_id} source ID writer operand changed")
            result["input_tail"] = ["sourcePersonId"]
        result["source_id_store_va"] = hex(spec["source_id_store"])
    else:
        result["input_tail"] = []
    return result


def main() -> None:
    hashes = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"SHA-256 changed for {path}: expected {expected}, got {actual}")
        hashes[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else path.name] = actual

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    infohistory = INFOHISTORY.read_text(encoding="utf-8")
    person_text = PERSON.read_text(encoding="utf-8")
    resources = json.loads(TEXT_ASSET.read_text(encoding="utf-8"))
    raw_words = {}
    partner_field_gates = {}
    for role, (address, base_register) in ADDAY_PARTNER_FIELD_GATES.items():
        instruction = f"0x{address:08X} LDR W8, [X{base_register} + 0xA4]"
        if instruction not in person_text:
            raise ValueError(f"{role} no longer reads person.partner at +0xA4")
        word = read_word(binary, segments, address)
        expected_word = 0xB9400000 | (0x29 << 10) | (base_register << 5) | 8
        if word != expected_word:
            raise ValueError(f"{role} instruction changed: expected {expected_word:#010x}, got {word:#010x}")
        partner_field_gates[role] = {
            "address_va": hex(address),
            "field": "person.partner",
            "field_offset": "0xA4",
            "prototype_field": "partnerId",
            "arm64_instruction_word": hex(word),
        }
        raw_words[hex(address)] = hex(word)
    events = {}
    for event_id, spec in EVENTS.items():
        entry = SECOND_TABLE_VA + (event_id - 78) * 2
        halfword = decode_halfword(binary, segments, entry)
        target = SECOND_TABLE_BRANCH_BASE + (halfword << 2)
        if target != spec["target"] or f"0x{target:08X}" not in infohistory:
            raise ValueError(f"event {event_id} formatter dispatch changed: {target:#x}")
        if decode_movz_w(binary, segments, target + 0x0C, 1) != spec["array_length"]:
            raise ValueError(f"event {event_id} formatter output length changed")
        if branch_target(binary, segments, target + 0x10) != 0x00A549C4:
            raise ValueError(f"event {event_id} output array allocator changed")

        output_stores = []
        for call_pc, expected_index in spec["stores"]:
            if (decode_movz_w(binary, segments, call_pc - 4, 1) != expected_index
                    or branch_target(binary, segments, call_pc) != 0x009465BC):
                raise ValueError(f"event {event_id} output slot {expected_index} store changed")
            output_stores.append({"index": expected_index, "call_site_va": hex(call_pc)})
            raw_words[hex(call_pc - 4)] = hex(read_word(binary, segments, call_pc - 4))
            raw_words[hex(call_pc)] = hex(read_word(binary, segments, call_pc))

        payload_reads = []
        for address, payload_index in spec["reads"]:
            anchor = f"0x{address:08X} ADD X0, X19, 0x{0x20 + payload_index * 4:X}"
            if anchor not in infohistory:
                raise ValueError(f"event {event_id} payload index {payload_index} read changed")
            payload_reads.append({"payload_index": payload_index, "instruction_va": hex(address)})

        resource_bindings = []
        for key, adrp_pc, add_pc, load_pc, call_pc, base_reg, dest_reg, helper, expected_slot in spec["resources"]:
            slot = add_target(binary, add_pc, base_reg, adrp_target(binary, adrp_pc, base_reg))
            if slot != expected_slot:
                raise ValueError(f"event {event_id} {key} StringLiteral slot changed: {slot:#x}")
            if load_pc not in (adrp_pc + 8, adrp_pc + 4):
                # The LDR may follow an intervening instruction; the slot remains independently pinned above.
                if f"0x{load_pc:08X}" not in infohistory:
                    raise ValueError(f"event {event_id} {key} literal load is missing")
            handle = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
            literal_index, literal = decode_string_literal_handle(metadata, handle)
            if literal != key:
                raise ValueError(f"event {event_id} expected literal {key}, got {literal}")
            helper_target = None
            if call_pc is not None:
                helper_target = branch_target(binary, segments, call_pc)
                if helper_target != helper:
                    raise ValueError(f"event {event_id} {key} lookup target changed")
            binding = {
                "key": key,
                "global_string_literal_slot_va": hex(slot),
                "string_literal_index": literal_index,
                "resolved_literal": literal,
                "lookup_call_site_va": hex(call_pc) if call_pc is not None else None,
                "lookup_helper_target_va": hex(helper_target) if helper_target is not None else None,
            }
            if key not in ("name", "，"):
                text = resources.get(key)
                if not isinstance(text, str):
                    raise ValueError(f"event {event_id} resource {key} missing from pinned TextAsset")
                binding["localized_text"] = text
            resource_bindings.append(binding)
            for pc in (adrp_pc, add_pc, load_pc):
                raw_words[hex(pc)] = hex(read_word(binary, segments, pc))
            if call_pc is not None:
                raw_words[hex(call_pc)] = hex(read_word(binary, segments, call_pc))

        events[str(event_id)] = {
            "event_id": event_id,
            "dispatch_table_entry_va": hex(entry),
            "dispatch_halfword": hex(halfword),
            "formatter_target_va": hex(target),
            "output_array_length": spec["array_length"],
            "payload_reads": payload_reads,
            "ordered_output_store_indexes": [row["index"] for row in output_stores],
            "resource_bindings": resource_bindings,
            "writer": verify_writer(binary, segments, event_id, WRITER_EVIDENCE[event_id]),
        }

    events["103"]["ordered_output_segments"] = [
        "event0 + list[0].ToString() + event1", "name{list[2]}", "eventt1030",
        "name{list[3]}", "，", "name{list[3]} when list.Count > 3", "eventt1031 when list.Count > 3",
    ]
    events["104"]["ordered_output_segments"] = [
        "event0 + list[0].ToString() + event1", "name{list[2]}", "eventt1030", "name{list[3]}",
        "，", "name{list[3]} when list.Count > 3", "eventt1031 when list.Count > 3",
        "name{list[2]} when list.Count > 2", "eventt1040 when list.Count > 2",
    ]
    events["107"]["ordered_output_segments"] = ["event0 + list[0].ToString() + event1 + eventt1070"]
    events["108"]["ordered_output_segments"] = [
        "event0 + list[0].ToString() + event1", "name{list[2]}", "eventt1080", "name{list[2]}", "eventt1081",
    ]
    events["109"]["ordered_output_segments"] = [
        "event0 + list[0].ToString() + event1", "name{list[2]}", "eventt1090", "name{list[2]}", "eventt1081",
    ]

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_ADDAY_PERSONAL_HISTORY_EVENTS_103_104_107_108_109",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_HASHES[UNITY],
            "metadata_sha256": EXPECTED_HASHES[METADATA],
        },
        "events": events,
        "partner_field_gates": partner_field_gates,
        "partner_field_scope": "Hash-pinned person.adday event142/145 source, old-partner, friend, and candidate eligibility reads use person.partner (+0xA4), projected as partnerId; _partner0 (+0x164) is a separate field.",
        "writer_scope": "Events 103/104 write personal histories to the partner (X20) then source (X19); each stores event/source/partner after its year slot. Their shared-history append also stores event/source/partner. Events 107/108/109 write only to the source person in the confirmed routed branches. These are static target observations, not runtime screenshots or proof of every route.",
        "limitations": [
            "Native UI line wrapping and a controlled original-app screenshot comparison remain unverified.",
            "The separate root.addhistorya/main history consumer is not projected by the personal persons_log adapter.",
        ],
        "source_sha256": hashes,
        "raw_arm64_instruction_words": raw_words,
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: adday partner gates and event 103/104/107/108/109 writers, dispatch, output slots, and resources pinned; {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
