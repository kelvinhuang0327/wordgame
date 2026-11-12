#!/usr/bin/env python3
"""Verify expulsion relationship/history writes against the shipped ARM64 image."""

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
ROOT_DUMP = CACHE / "cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_FIELDS = CACHE / "cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
ROOT_FIELDS = CACHE / "cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_HISTORY_YEAR_ANALYSIS = PROJECT / "research/evidence/native-person-history-year-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-exile-history-analysis.json"

EXPECTED_PERSON_HISTORY_YEAR_ANALYSIS_SHA256 = "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029"

EXPECTED_HASHES = {
    "cpp2il_person_dump": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "cpp2il_root_dump": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "cpp2il_person_fields": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "cpp2il_root_fields": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
}

RAW_WORDS = {
    0x00B49AD0: 0xF940C674,  # private relation-ID cache at person +0x188
    0x00B49AE4: 0xB9401E89,  # load cache list version
    0x00B49AE8: 0x11000529,  # increment cache list version
    0x00B49AEC: 0xB9001E89,  # store cache list version
    0x00B49B04: 0xB9401A82,  # load old cache count
    0x00B49B08: 0xB9001A9F,  # clear cache count
    0x00B49B14: 0xF9400A80,  # load cache backing array
    0x00B49B20: 0x9410EE71,  # Array.Clear(cache.items, 0, oldCount)
    0x00B49B6C: 0x9406E360,  # partner-ID List<Int32>.Contains
    0x00B49BD4: 0x97FF80D0,  # append partner ID after relaleave0
    0x00B49BF8: 0x9406E33D,  # master-ID List<Int32>.Contains before chance
    0x00B49E88: 0x9400A24A,  # root.checklive(child ID)
    0x00B49EA8: 0x9406E291,  # child-ID List<Int32>.Contains
    0x00B49F8C: 0x9400A209,  # root.checklive(apprentice ID)
    0x00B49FAC: 0x9406E250,  # apprentice-ID List<Int32>.Contains
    0x00B4A084: 0x9400A1CB,  # root.checklive(refriend ID)
    0x00B4A0A4: 0x9406E212,  # reciprocal-friend-ID List<Int32>.Contains
    0x00B49BB4: 0x52800062,  # relation code 3
    0x00B49BB8: 0x9400014D,  # relaleave0
    0x00B49C64: 0x11000408,  # IndexOf + 1
    0x00B49C68: 0x1E220100,  # signed int -> Single
    0x00B49C70: 0x1E201828,  # 1.0 / (index + 1)
    0x00B49C78: 0x942E72F4,  # UnityEngine.Random.value
    0x00B49C7C: 0x1E282000,  # compare random value with probability
    0x00B49C80: 0x54000185,  # skip relation helper when random >= probability
    0x00B49C8C: 0x52800082,  # relation code 4
    0x00B49C90: 0x94000117,  # relaleave0
    0x00B49D18: 0x528000A2,  # father relation code 5
    0x00B49DA4: 0x528000A2,  # mother relation code 5
    0x00B49EBC: 0x1A9B0762,  # child relation: 1 when father matches, else 2
    0x00B49EC8: 0x94000089,  # relaleave0
    0x00B49FBC: 0x52800002,  # apprentice relation code 0
    0x00B49FC0: 0x9400004B,  # relaleave0
    0x00B4A0B4: 0x12800002,  # reciprocal-friend relation code -1
    0x00B4A0B8: 0x9400000D,  # relaleave0
    0x00B4A178: 0x51001508,  # _feel -= 5
    0x00B4A17C: 0xB9013A68,  # store _feel
    0x00B4A184: 0x39004268,  # onchange = true
    0x00B4A1B4: 0xB9002429,  # personal history [1] = 125
    0x00B4A1C0: 0xB9002834,  # personal history [2] = relation code
    0x00B4A1D0: 0xB9002C28,  # personal history [3] = source ID
    0x00B4A1D8: 0x97FFEC33,  # person.addhistory
    0x00B4A220: 0xB9002029,  # root history [0] = 125
    0x00B4A22C: 0xB9402AA9,  # load source ID
    0x00B4A23C: 0xB9002834,  # root history [2] = relation code
    0x00B4A248: 0xB9402A68,  # load related-person ID
    0x00B4A26C: 0x1400A241,  # root.addhistorya
    0x00B45384: 0x97FF9801,  # root.ints.get_Item("year") via mydicint.get_Item
    0x00B4539C: 0xB9002260,  # personal history [0] = cached year lookup result
    0x00B453A4: 0x11000501,  # allocate one extra int for the person ID prefix
    0x00B453C0: 0xB90022A8,  # stored row [0] = person.id
    0x00B453CC: 0x52800022,  # copy the original event payload at destination index 1
    0x00B453D4: 0x941100E3,  # copy original payload into the prefixed row
    0x00B453D8: 0xF9402A80,  # person.history field at +0x50
    0x00B85934: 0x97FF103E,  # root.exile calls person.exile before its outcome event
    0x00BCD28C: 0x97FE5E9F,  # root.mainloop0 calls root.showlrect0
    0x00B65404: 0x940002DA,  # root.showlrect0 calls root.redate
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def direct_branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = read_word(binary, segments, pc)
    opcode = word & 0xFC000000
    if opcode not in (0x14000000, 0x94000000):
        raise ValueError(f"{pc:#x} is not a direct B/BL: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def method_body(text: str, signature: str) -> str:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"method not found: {signature}")
    end = text.find("\nMethod: ", start + 1)
    return text[start:end if end >= 0 else None]


def require_lines(body: str, lines: list[str], method: str) -> None:
    for line in lines:
        if line not in body:
            raise ValueError(f"expected instruction missing in {method}: {line}")


def require_field(text: str, declaration: str, source: str) -> None:
    if declaration not in text:
        raise ValueError(f"expected field layout missing in {source}: {declaration}")


def main() -> None:
    paths = {
        "unityframework": UNITY,
        "cpp2il_person_dump": PERSON_DUMP,
        "cpp2il_root_dump": ROOT_DUMP,
        "cpp2il_person_fields": PERSON_FIELDS,
        "cpp2il_root_fields": ROOT_FIELDS,
        "person_history_year_analysis": PERSON_HISTORY_YEAR_ANALYSIS,
    }
    contents = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(data) for name, data in contents.items()}
    if hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned target build")
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")
    if hashes["person_history_year_analysis"] != EXPECTED_PERSON_HISTORY_YEAR_ANALYSIS_SHA256:
        raise ValueError(
            "person history year analysis SHA-256 changed: "
            f"expected {EXPECTED_PERSON_HISTORY_YEAR_ANALYSIS_SHA256}, "
            f"got {hashes['person_history_year_analysis']}"
        )
    year_analysis = json.loads(contents["person_history_year_analysis"])
    if year_analysis.get("method", {}).get("lookup_key") != "year":
        raise ValueError("the pinned person-history year analysis no longer identifies root.ints['year']")
    if "payload array element 0" not in year_analysis.get("method", {}).get("writes_lookup_result_to", ""):
        raise ValueError("the pinned person-history year analysis no longer writes the year lookup to payload[0]")

    person_text = contents["cpp2il_person_dump"].decode("utf-8")
    root_text = contents["cpp2il_root_dump"].decode("utf-8")
    person_fields = contents["cpp2il_person_fields"].decode("utf-8")
    root_fields = contents["cpp2il_root_fields"].decode("utf-8")
    exile = method_body(person_text, "System.Void exile()")
    leavec0 = method_body(person_text, "System.Void leavec0()")
    relaleave = method_body(person_text, "System.Void relaleave0(person p9, System.Int32 rela)")
    addhistory = method_body(person_text, "System.Void addhistory(System.Int32[] list)")
    root_addhistory = method_body(root_text, "System.Void addhistorya(System.Int32[] list)")
    root_exile = method_body(root_text, "System.Void exile(System.Int32 num)")
    mainloop = method_body(root_text, "System.Void mainloop0()")
    showlrect = method_body(root_text, "System.Void showlrect0()")

    require_lines(exile, [
        "0x00B49AD0 LDR X20, [X19 + 0x188]",
        "0x00B49AE4 LDR W9, [X20 + 0x1C]",
        "0x00B49AE8 ADD W9, W9, 0x1",
        "0x00B49AEC STR W9, [X20 + 0x1C]",
        "0x00B49B04 LDR W2, [X20 + 0x18]",
        "0x00B49B08 STR W31, [X20 + 0x18]",
        "0x00B49B14 LDR X0, [X20 + 0x10]",
        "0x00B49B20 BL 0xF854E4",
        "0x00B49B6C BL 0xD028EC",
        "0x00B49BD4 BL 0xB29F14",
        "0x00B49BF8 BL 0xD028EC",
        "0x00B49C78 BL 0x16E6848",
        "0x00B49E88 BL 0xB727B0",
        "0x00B49EA8 BL 0xD028EC",
        "0x00B49F8C BL 0xB727B0",
        "0x00B49FAC BL 0xD028EC",
        "0x00B4A084 BL 0xB727B0",
        "0x00B4A0A4 BL 0xD028EC",
        "0x00B49BB4 MOVZ W2, 0x3",
        "0x00B49BB8 BL 0xB4A0EC",
        "0x00B49C64 ADD W8, W0, 0x1",
        "0x00B49C6C FMOV S1, 1",
        "0x00B49C70 FDIV S8, S1, S0",
        "0x00B49C78 BL 0x16E6848",
        "0x00B49C7C FCMP S0, S8",
        "0x00B49C80 B.PL 0xB49CB0",
        "0x00B49C8C MOVZ W2, 0x4",
        "0x00B49D18 MOVZ W2, 0x5",
        "0x00B49DA4 MOVZ W2, 0x5",
        "0x00B49EBC CINC W2, W27, NE",
        "0x00B49FBC MOVZ W2, 0x0",
        "0x00B4A0B4 MOVN W2, 0x0",
    ], "person.exile")
    require_field(person_fields, "private List<Int32> ac; //Field offset: 0x188", "person.cs")
    relation_offsets = ("0x98", "0x9C", "0xA0", "0xA4", "0xA8", "0xB0", "0x140", "0x148")
    for method_name, body in (("person.exile", exile), ("person.leavec0", leavec0)):
        for line in body.splitlines():
            stripped = line.strip()
            if stripped.startswith(("STR ", "STRB ", "STRH ", "STUR ")) and any(
                f"[X19 + {offset}]" in stripped for offset in relation_offsets
            ):
                raise ValueError(f"{method_name} writes a serialized relationship field: {stripped}")
    require_lines(relaleave, [
        "0x00B4A138 CBZ X19, 0xB4A270",
        "0x00B4A13C LDRB W8, [X19 + 0x60]",
        "0x00B4A148 LDRB W8, [X19 + 0x136]",
        "0x00B4A150 LDRB W8, [X19 + 0x158]",
        "0x00B4A158 LDRB W8, [X19 + 0x78]",
        "0x00B4A178 SUB W8, W8, 0x5",
        "0x00B4A184 STRB W8, [X19 + 0x10]",
        "0x00B4A1B4 STR W9, [X1 + 0x24]",
        "0x00B4A1C0 STR W20, [X1 + 0x28]",
        "0x00B4A1D0 STR W8, [X1 + 0x2C]",
        "0x00B4A1D8 BL 0xB452A4",
        "0x00B4A220 STR W9, [X1 + 0x20]",
        "0x00B4A22C LDR W9, [X21 + 0x28]",
        "0x00B4A230 STR W9, [X1 + 0x24]",
        "0x00B4A23C STR W20, [X1 + 0x28]",
        "0x00B4A248 LDR W8, [X19 + 0x28]",
        "0x00B4A24C STR W8, [X1 + 0x2C]",
        "0x00B4A26C B 0xB72B70",
    ], "person.relaleave0")
    require_lines(addhistory, [
        "0x00B45384 BL 0xB2B388",
        "0x00B4539C STR W0, [X19 + 0x20]",
        "0x00B453A4 ADD W1, W8, 0x1",
        "0x00B453A8 BL 0xA549C4",
        "0x00B453BC LDR W8, [X20 + 0x28]",
        "0x00B453C0 STR W8, [X21 + 0x20]",
        "0x00B453C4 MOV X0, X19",
        "0x00B453C8 MOV X1, X21",
        "0x00B453CC MOVZ W2, 0x1",
        "0x00B453D4 BL 0xF85760",
        "0x00B453D8 LDR X0, [X20 + 0x50]",
    ], "person.addhistory")
    require_lines(root_addhistory, [
        "Method: System.Void addhistorya(System.Int32[] list)",
    ], "root.addhistorya")
    require_lines(root_exile, ["0x00B85934 BL 0xB49A2C"], "root.exile")
    if "BL 0xB65F6C" in root_exile:
        raise ValueError("root.exile directly calls root.redate; the cached-year boundary must be re-evaluated")
    require_lines(mainloop, ["0x00BCD28C BL 0xB64D08"], "root.mainloop0")
    require_lines(showlrect, ["0x00B65404 BL 0xB65F6C"], "root.showlrect0")
    require_field(person_fields, "public List<Int32[]> history; //Field offset: 0x50", "person.cs")
    require_field(person_fields, "public int id; //Field offset: 0x28", "person.cs")
    require_field(root_fields, "public List<Int32[]> hislist; //Field offset: 0x190", "root.cs")

    binary = contents["unityframework"]
    segments = macho_segments(binary)
    raw_words = {}
    for address, expected in RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        raw_words[hex(address)] = hex(actual)

    call_targets = {
        "partner_id_duplicate_check": (0x00B49B6C, 0x00D028EC),
        "partner_id_cache_append": (0x00B49BD4, 0x00B29F14),
        "master_id_duplicate_check_before_random": (0x00B49BF8, 0x00D028EC),
        "child_root_checklive": (0x00B49E88, 0x00B727B0),
        "apprentice_root_checklive": (0x00B49F8C, 0x00B727B0),
        "reciprocal_friend_root_checklive": (0x00B4A084, 0x00B727B0),
        "partner_relaleave0": (0x00B49BB8, 0x00B4A0EC),
        "master_relaleave0": (0x00B49C90, 0x00B4A0EC),
        "father_relaleave0": (0x00B49D1C, 0x00B4A0EC),
        "mother_relaleave0": (0x00B49DA8, 0x00B4A0EC),
        "child_relaleave0": (0x00B49EC8, 0x00B4A0EC),
        "apprentice_relaleave0": (0x00B49FC0, 0x00B4A0EC),
        "reciprocal_friend_relaleave0": (0x00B4A0B8, 0x00B4A0EC),
        "personal_addhistory": (0x00B4A1D8, 0x00B452A4),
        "root_addhistorya": (0x00B4A26C, 0x00B72B70),
        "personal_time_source": (0x00B45384, 0x00B2B388),
        "root_exile_person_exile": (0x00B85934, 0x00B49A2C),
        "mainloop0_showlrect0": (0x00BCD28C, 0x00B64D08),
        "showlrect0_redate": (0x00B65404, 0x00B65F6C),
    }
    for name, (site, expected_target) in call_targets.items():
        actual_target = direct_branch_target(binary, segments, site)
        if actual_target != expected_target:
            raise ValueError(f"{name} target changed: expected {expected_target:#x}, got {actual_target:#x}")

    result = {
        "evidence_version": 1,
        "target": {"app": "/Applications/建立门派.app", "version": "1.368 build 4",
                   "unityframework_sha256": hashes["unityframework"]},
        "authority": "Hash-pinned shipped ARM64 instructions and Cpp2IL-generated field/method listings",
        "relation_effects": {
            "method": "person.exile() at 0x00B49A2C",
            "helper": "person.relaleave0(person p9, int rela) at 0x00B4A0EC",
            "relation_codes": {
                "partner": 3,
                "master": 4,
                "father": 5,
                "mother": 5,
                "child_when_source_is_father": 1,
                "child_when_source_is_not_father": 2,
                "apprentice": 0,
                "reciprocal_friend": -1,
            },
            "master_probability": "Single(1.0) / Single(IndexOf(source.id) + 1); apply only when UnityEngine.Random.value < probability",
            "master_missing_index_edge": "IndexOf=-1 gives denominator zero; ARM64 floating-point 1/0 is +Infinity, so every finite Random.value passes.",
            "ordinary_friends_list": "person.exile does not enumerate person.friends (+0x140) for relaleave0; it enumerates refriends (+0x148).",
            "deduplication_cache": {
                "field": "person.ac at +0x188 (private List<Int32>)",
                "reset": "person.exile increments the list version, sets its count to zero, and clears the occupied backing-array range before relation traversal",
                "visit_rule": "List<Int32>.Contains(id) gates the relation call; after relaleave0 the candidate ID is appended, even when the helper eligibility gate suppresses its effect",
                "master_draw_gate": "The master ID is checked against ac before IndexOf and Random.value; a duplicate master consumes no chance draw, while a failed probability branch is not appended",
                "traversal_order": ["partner", "master", "father", "mother", "children", "apprentices", "refriends"],
                "checklive_paths": ["children", "apprentices", "refriends"],
                "serialized_relationship_cleanup": "No stores to the relationship fields or relation-list removals occur in person.exile or its leavec0 cleanup helper; ac is a temporary deduplication cache.",
            },
            "helper_gate": "related person exists, live=true, leave=false, guest=false, ispet=false",
            "feel_change": "person._feel (+0x138) -= 5; onchange (+0x10) = true",
        },
        "personal_history": {
            "storage_field": "person.history at +0x50",
            "input_event_payload_shape": ["root.ints['year']", 125, "relation-code", "source-person-id"],
            "input_array_length": 4,
            "record_shape": ["person.id", "root.ints['year']", 125, "relation-code", "source-person-id"],
            "stored_array_length": 5,
            "stored_record_layout": "person.addhistory overwrites input element 0 with root.ints['year'], allocates input length + 1, writes this.id to stored element 0, copies the input array at stored element 1, and adds the new array to person.history.",
            "time_value": "The value is the integer returned by root.ints.get_Item('year') through mydicint.get_Item at 0x00B2B388; the exact cache value and refresh order at expulsion time remain unknown.",
            "event_id": 125,
        },
        "expulsion_year_cache_flow": {
            "root_exile_entry": "0x00B857F0",
            "person_exile_call": "root.exile calls person.exile at 0x00B85934 before the event-105/106 outcome path",
            "direct_redate_calls_in_root_exile": 0,
            "normal_update_refresh": "root.mainloop0 calls root.showlrect0 at 0x00BCD28C; root.showlrect0 calls root.redate at 0x00B65404",
            "interpretation": "The writer reads the existing root.ints['year'] cache through person.addhistory; root.exile does not explicitly refresh it on this action path.",
            "unresolved": "The native UI Button-to-root.exile callback binding and its event-system ordering relative to mainloop0/Update are unverified, so the exact year captured for a user-triggered expulsion cannot yet be proven.",
        },
        "root_history": {
            "storage_field": "root.hislist at +0x190",
            "payload_shape": [125, "source-person-id", "relation-code", "related-person-id"],
            "array_allocation_length": 4,
            "append_call": "root.addhistorya(System.Int32[] list) at 0x00B72B70",
            "field_order_basis": "relaleave0 writes source.id from X21 to element 1, rela from W20 to element 2, and p9.id from X19 to element 3.",
        },
        "prototype_boundary": {
            "modeled": "Relation codes, master index chance and draw order, unique-ID traversal through the temporary ac cache, checklive gates for children/apprentices/refriends, helper eligibility, feel -5, personal event-125 payload and recovered relation/name/fixed-tail text segments, and exact root payload ordering.",
            "unresolved": [
                "Exact root.ints['year'] cache value/refresh order at expulsion time, original visual wrapping/typography, and controlled original-app comparison.",
                "root.guestevent downstream scheduling/state effects; root.exile event 105/106 selection is documented separately.",
                "UnityEngine.Random global-state parity beyond the recovered master draw position.",
            ],
        },
        "instruction_words": raw_words,
        "call_targets": {name: hex(target) for name, (_site, target) in call_targets.items()},
        "source_hashes": hashes,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"output": str(OUTPUT.relative_to(PROJECT)),
                      "relation_codes": len(result["relation_effects"]["relation_codes"]),
                      "personal_record": result["personal_history"]["record_shape"],
                      "root_payload": result["root_history"]["payload_shape"],
                      "checked_instruction_words": len(raw_words),
                      "checked_call_targets": len(call_targets)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
