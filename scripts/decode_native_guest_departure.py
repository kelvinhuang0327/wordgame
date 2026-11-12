#!/usr/bin/env python3
"""Verify native guest-event histories and person.leavec relationship effects."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import (
    UNITY,
    EXPECTED_UNITY_SHA256,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)


PROJECT = Path(__file__).resolve().parents[1]
CACHE = PROJECT / ".research-cache"
PERSON_DUMP = CACHE / "cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_FIELDS = CACHE / "cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
OUTPUT = PROJECT / "research/evidence/native-guest-departure-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-guest-departure-disassembly.txt"

EXPECTED_HASHES = {
    "cpp2il_person_dump": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "cpp2il_person_fields": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
}

RAW_WORDS = {
    0x00B49268: 0x97FFFDAA,  # leavec0
    0x00B49284: 0x11000529,  # ac list version increment
    0x00B49288: 0xB9001EA9,  # store ac list version
    0x00B492A4: 0xB9001ABF,  # clear ac list count
    0x00B492FC: 0x97FF8306,  # seed ac list with p0n
    0x00B49320: 0x9406E573,  # List<T>.Contains partner ID
    0x00B4936C: 0x9400014D,  # relaleave partner
    0x00B49414: 0x9406E895,  # master apprentices.IndexOf
    0x00B4942C: 0x942E7507,  # UnityEngine.Random.value
    0x00B49430: 0x1E282000,  # strict master probability comparison
    0x00B49434: 0x54000185,  # skip when random >= probability
    0x00B49444: 0x94000117,  # relaleave master
    0x00B49460: 0x97FF82AD,  # add processed master ID
    0x00B4967C: 0x94000089,  # relaleave child
    0x00B49774: 0x9400004B,  # relaleave apprentice
    0x00B4986C: 0x9400000D,  # relaleave reciprocal friend
    0x00B498F0: 0x39418268,  # related person live gate
    0x00B498FC: 0x3944DA68,  # related person leave gate
    0x00B49904: 0x39456268,  # related person guest gate
    0x00B4990C: 0x3941E268,  # related person pet gate
    0x00B4992C: 0x51002908,  # _feel -= 10
    0x00B49930: 0xB9013A68,  # store _feel
    0x00B49938: 0x39004268,  # onchange = true
    0x00B49964: 0x52800889,  # personal history event 68
    0x00B49974: 0xB9002834,  # personal history relation code
    0x00B49980: 0xB9402AA8,  # personal history source person ID
    0x00B49988: 0xAA1303E0,  # person.addhistory
    0x00B499D0: 0x52800889,  # root history event 68
    0x00B499D4: 0xB9002029,  # root payload event ID
    0x00B499E0: 0xB9402AA9,  # root payload source ID
    0x00B499F0: 0xB9002834,  # root payload relation code
    0x00B499FC: 0xB9402A68,  # root payload related person ID
    0x00B49A20: 0x1400A454,  # root.addhistorya
    0x00B106F0: 0x528007E9,  # event 63 personal record ID
    0x00B1071C: 0x9400D2E2,  # event 63 person.addhistory
    0x00B10758: 0x528007E9,  # event 63 root record ID
    0x00B10788: 0x940188FA,  # event 63 root.addhistorya
    0x00B132A8: 0x52800809,  # event 64 personal record ID
    0x00B132D4: 0x9400C7F4,  # event 64 person.addhistory
    0x00B13300: 0x52800809,  # event 64 root record ID
    0x00B13330: 0x94017E10,  # event 64 root.addhistorya
    0x00B13340: 0x9400D7A1,  # person.leavec(-1)
}

CALL_TARGETS = {
    0x00B49268: 0x00B48910,
    0x00B49320: 0x00D028EC,
    0x00B4936C: 0x00B498A0,
    0x00B49414: 0x00D03668,
    0x00B4942C: 0x016E6848,
    0x00B49444: 0x00B498A0,
    0x00B1071C: 0x00B452A4,
    0x00B10788: 0x00B72B70,
    0x00B132D4: 0x00B452A4,
    0x00B13330: 0x00B72B70,
    0x00B13340: 0x00B491C4,
}
BRANCH_TARGETS = {0x00B49A20: 0x00B72B70}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def direct_call_target(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    word = read_word(binary, segments, address)
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"{address:#x} is not an ARM64 BL instruction: {word:#010x}")
    return address + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def direct_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    word = read_word(binary, segments, address)
    if word & 0xFC000000 != 0x14000000:
        raise ValueError(f"{address:#x} is not an ARM64 B instruction: {word:#010x}")
    return address + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def method_body(text: str, signature: str) -> str:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"method not found: {signature}")
    end = text.find("\nMethod: ", start + 1)
    return text[start:end if end >= 0 else None].split("\nISIL:", 1)[0]


def require_lines(body: str, expected_lines: list[str], method: str) -> None:
    for line in expected_lines:
        if line not in body:
            raise ValueError(f"expected instruction missing in {method}: {line}")


def select_address_ranges(body: str, ranges: list[tuple[int, int]]) -> str:
    selected = []
    for line in body.splitlines():
        parts = line.split()
        if not parts or not parts[0].startswith("0x"):
            continue
        address = int(parts[0], 16)
        if any(start <= address <= end for start, end in ranges):
            selected.append(line)
    return "\n".join(selected)


def main() -> None:
    paths = {
        "unityframework": UNITY,
        "cpp2il_person_dump": PERSON_DUMP,
        "cpp2il_person_fields": PERSON_FIELDS,
    }
    contents = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(data) for name, data in contents.items()}
    if hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned target build")
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    person_text = contents["cpp2il_person_dump"].decode("utf-8")
    person_fields = contents["cpp2il_person_fields"].decode("utf-8")
    addday = method_body(person_text, "System.Void addday()")
    leavec = method_body(person_text, "System.Void leavec(System.Int32 p0n = -1)")
    relaleave = method_body(person_text, "System.Void relaleave(person p9, System.Int32 rela)")

    for declaration in (
        "public int master; //Field offset: 0x98",
        "public int father; //Field offset: 0x9C",
        "public int mother; //Field offset: 0xA0",
        "public int partner; //Field offset: 0xA4",
        "public List<Int32> children; //Field offset: 0xA8",
        "public List<Int32> apprentices; //Field offset: 0xB0",
        "public bool _leave; //Field offset: 0x136",
        "public int _feel; //Field offset: 0x138",
        "public List<Int32> refriends; //Field offset: 0x148",
        "public bool _guest; //Field offset: 0x158",
        "public int _partner0; //Field offset: 0x164",
        "private List<Int32> ac; //Field offset: 0x188",
    ):
        if declaration not in person_fields:
            raise ValueError(f"person field layout changed: {declaration}")

    require_lines(leavec, [
        "0x00B49264 MOV X0, X19",
        "0x00B49268 BL 0xB48910",
        "0x00B4926C LDR X21, [X19 + 0x188]",
        "0x00B492A4 STR W31, [X21 + 0x18]",
        "0x00B492FC BL 0xB29F14",
        "0x00B49320 BL 0xD028EC",
        "0x00B4936C BL 0xB498A0",
        "0x00B49414 BL 0xD03668",
        "0x00B4942C BL 0x16E6848",
        "0x00B49434 B.PL 0xB49464",
        "0x00B49444 BL 0xB498A0",
        "0x00B49460 BL 0xB29F14",
        "0x00B4967C BL 0xB498A0",
        "0x00B49774 BL 0xB498A0",
        "0x00B4986C BL 0xB498A0",
    ], "person.leavec")
    require_lines(relaleave, [
        "0x00B498F0 LDRB W8, [X19 + 0x60]",
        "0x00B498FC LDRB W8, [X19 + 0x136]",
        "0x00B49904 LDRB W8, [X19 + 0x158]",
        "0x00B4990C LDRB W8, [X19 + 0x78]",
        "0x00B4992C SUB W8, W8, 0xA",
        "0x00B49930 STR W8, [X19 + 0x138]",
        "0x00B49938 STRB W8, [X19 + 0x10]",
        "0x00B49968 STR W9, [X1 + 0x24]",
        "0x00B49974 STR W20, [X1 + 0x28]",
        "0x00B49980 LDR W8, [X21 + 0x28]",
        "0x00B4998C BL 0xB452A4",
        "0x00B499D4 STR W9, [X1 + 0x20]",
        "0x00B499E4 STR W9, [X1 + 0x24]",
        "0x00B499F0 STR W20, [X1 + 0x28]",
        "0x00B49A20 B 0xB72B70",
    ], "person.relaleave")
    require_lines(addday, [
        "0x00B106F0 MOVZ W9, 0x3F",
        "0x00B10700 LDUR W9, [X19 + 0x28]",
        "0x00B10710 STR W20, [X1 + 0x2C]",
        "0x00B1071C BL 0xB452A4",
        "0x00B10758 MOVZ W9, 0x3F",
        "0x00B10768 LDUR W9, [X19 + 0x28]",
        "0x00B10778 STR W20, [X1 + 0x28]",
        "0x00B10788 BL 0xB72B70",
        "0x00B132A8 MOVZ W9, 0x40",
        "0x00B132B8 LDUR W9, [X19 + 0x28]",
        "0x00B132C8 STR W20, [X1 + 0x2C]",
        "0x00B132D4 BL 0xB452A4",
        "0x00B13300 MOVZ W9, 0x40",
        "0x00B13310 LDUR W9, [X19 + 0x28]",
        "0x00B13320 STR W20, [X1 + 0x28]",
        "0x00B13330 BL 0xB72B70",
        "0x00B13340 BL 0xB491C4",
    ], "person.addday")

    binary = contents["unityframework"]
    segments = macho_segments(binary)
    instruction_words = {}
    for address, expected in RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        instruction_words[hex(address)] = hex(actual)
    call_targets = {}
    for address, expected in CALL_TARGETS.items():
        actual = direct_call_target(binary, segments, address)
        if actual != expected:
            raise ValueError(f"call target changed at {address:#x}: expected {expected:#x}, got {actual:#x}")
        call_targets[hex(address)] = hex(actual)
    branch_targets = {}
    for address, expected in BRANCH_TARGETS.items():
        actual = direct_branch_target(binary, segments, address)
        if actual != expected:
            raise ValueError(f"branch target changed at {address:#x}: expected {expected:#x}, got {actual:#x}")
        branch_targets[hex(address)] = hex(actual)

    disassembly = "\n".join((
        "Native event 63/64 histories and person.leavec relationship effects",
        f"UnityFramework SHA-256: {hashes['unityframework']}",
        f"Cpp2IL person.txt SHA-256: {hashes['cpp2il_person_dump']}",
        f"Cpp2IL person.cs SHA-256: {hashes['cpp2il_person_fields']}",
        "\n[person.addday event 63 / event 64 history records and leavec(-1)]",
        select_address_ranges(addday, [(0x00B106C4, 0x00B10788), (0x00B13220, 0x00B13340)]),
        "\n[person.leavec(System.Int32 p0n = -1)]",
        select_address_ranges(leavec, [(0x00B491C4, 0x00B4989C)]),
        "\n[person.relaleave(person p9, System.Int32 rela)]",
        select_address_ranges(relaleave, [(0x00B498A0, 0x00B49A28)]),
        "",
    ))
    DISASSEMBLY_OUTPUT.write_text(disassembly, encoding="utf-8")

    result = {
        "evidence_version": 1,
        "target": {
            "application": "/Applications/建立門派.app/Wrapper/ProductName.app",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["unityframework"],
        },
        "authority": "Hash-pinned shipped ARM64 UnityFramework and Cpp2IL person method/field listings.",
        "event_records": {
            "event_63": {
                "personal_record": "[native-time, 63, source-person-id, target-person-id]",
                "root_payload": [63, "source-person-id", "target-person-id"],
                "history_order": "Target person.addhistory precedes root.addhistorya.",
            },
            "event_64": {
                "personal_record": "[native-time, 64, source-person-id, target-person-id]",
                "root_payload": [64, "source-person-id", "target-person-id"],
                "history_order": "Target person.addhistory precedes root.addhistorya; person.leavec(-1) follows the root event record.",
                "capture_setters": {"live": False, "leave": True, "partner0": "source-person-id"},
            },
            "personal_time": "person.addhistory obtains its first item from native helper 0x00B2B388; this decoder does not resolve its displayed time semantics.",
        },
        "leavec_relationships": {
            "temporary_dedup_list": "person.ac, private List<Int32> at +0x188; leavec clears it, seeds p0n (normally -1), checks Contains before relation processing, and records processed IDs.",
            "visit_order": ["partner", "master", "father", "mother", "children", "apprentices", "refriends"],
            "relation_codes": {"partner": 3, "master": 4, "father": 5, "mother": 5, "child_father_matches_source": 1, "other_child": 2, "apprentice": 0, "refriend": -1},
            "master_probability": "master.apprentices.IndexOf(source.id); UnityEngine.Random.value < Single(1) / Single(index + 1), with a strict comparison and no draw when this master ID is already in ac.",
        },
        "relaleave_effects": {
            "eligibility": ["related person exists", "live is true", "leave is false", "guest is false", "ispet is false"],
            "feel": "related person._feel -= 10; person.onchange = true",
            "personal_record": "[native-time, 68, relation-code, source-person-id]",
            "root_payload": [68, "source-person-id", "relation-code", "related-person-id"],
        },
        "prototype_status": {
            "modeled": [
                "Events 63 and 64 now write both target-person and root histories with unknown native time preserved explicitly.",
                "Event 64 models known-record leavec relationship order, relation-code payloads, eligibility, event-68 feel penalties, and duplicate suppression.",
                "Event-64 Traditional Chinese log text uses eventt640/eventt641 wording from the extracted resource evidence.",
            ],
            "unresolved": [
                "root.checkprot type-1 patrol injury and secondary resource fallout before event 64.",
                "Unity global random-stream parity, including any draws consumed by unresolved checkprot fallout.",
                "Personal history time display and original-app runtime comparison.",
            ],
        },
        "checked_instruction_words": instruction_words,
        "checked_call_targets": call_targets,
        "checked_branch_targets": branch_targets,
        "source_hashes": hashes,
        "disassembly_file": DISASSEMBLY_OUTPUT.relative_to(PROJECT).as_posix(),
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": OUTPUT.relative_to(PROJECT).as_posix(),
        "disassembly": DISASSEMBLY_OUTPUT.relative_to(PROJECT).as_posix(),
        "event_history_paths": 2,
        "leavec_relation_helpers": 7,
        "checked_instruction_words": len(instruction_words),
        "checked_call_targets": len(call_targets),
        "checked_branch_targets": len(branch_targets),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
