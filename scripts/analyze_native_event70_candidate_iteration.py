#!/usr/bin/env python3
"""Pin event-70's dns.persons0 dictionary enumerator and slot scan order."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    METADATA,
    UNITY,
    file_offset_for_va,
    macho_segments,
    sign_extend,
    u32,
)

PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LOADGAME_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt"
QSAVEGAME_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__qsavegame0_d__61.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
DICTIONARY_ENUMERATOR_ISIL = (
    PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2_NestedType_Enumerator.txt"
)
DICTIONARY_ISIL = (
    PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
)
DICTIONARY_CS = (
    PROJECT / ".research-cache/cpp2il-output/DiffableCs/mscorlib/System/Collections/Generic/Dictionary`2.cs"
)
OUTPUT = PROJECT / "research/evidence/native-event70-candidate-iteration-analysis.json"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "loadgame_isil": "be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292",
    "qsavegame_isil": "69518f55b129b6042d2bab07b081a598fa8cf533861d69170ac6f9c3ecb85bee",
    "dictionary_enumerator_isil": "0e88b69c280e737109877723d950c86c74a7bbdba79bf48b17425218bd6234f2",
    "dictionary_isil": "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb",
    "dictionary_cs": "e85902dfde5902ad5ad1ddf314d93f3bae3763d0cd326831f800cf7d6384eca7",
}

RAW_WORDS = {
    0x00B47980: 0xF9401D00,  # load dns.persons0
    0x00B47998: 0x9405E763,  # Dictionary.GetEnumerator()
    0x00B479E4: 0x94063AF3,  # Dictionary<,>.Enumerator.MoveNext()
    0x00CD650C: 0xB900001F,  # Enumerator._index = 0
    0x00CD6758: 0x9B195755,  # entries + index * entrySize
    0x00CD6770: 0xB9400008,  # load Entry.hashCode
    0x00CD6774: 0x36F81048,  # branch on hashCode sign bit
    0x00CD6844: 0xB9800019,  # load current enumerator index
    0x00CD6868: 0x1100073B,  # next index = index + 1
    0x00CD6888: 0xB900001B,  # store next enumerator index
    0x00CD6910: 0x110006B5,  # advance over an unused entry
    0x00CD6930: 0xB9000015,  # store advanced index
    0x00CC0560: 0x52800023,  # set_Item passes OverwriteExisting = 1
    0x00CC0564: 0x940007A4,  # Dictionary.set_Item -> TryInsert
    0x00CC2860: 0x54003220,  # existing key branch into overwrite policy
    0x00CC2EA4: 0xB85543A8,  # TryInsert existing-key overwrite policy
    0x00CC2EA8: 0x7100091F,  # compare behavior with ThrowOnExisting = 2
    0x00CC2EAC: 0x54000A80,  # duplicate-throw behavior branch
    0x00CC2EB0: 0x7100051F,  # compare behavior with OverwriteExisting = 1
    0x00CC2EB4: 0x54000C61,  # other behavior returns without overwrite
    0x00CC2F0C: 0x91018101,  # address existing Entry.value field
    0x00CC2F18: 0x97F64687,  # write existing Entry.value
    0x00CC2F1C: 0x17FFFFD3,  # return success; bypass new-entry count update
    0x00CC2E60: 0x11000668,  # new-entry path increments count
    0x00CC2E64: 0xB9000348,  # store new-entry count
    0x00CC2E68: 0x52800020,  # shared successful return
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def method_body(lines: list[str], signature: str) -> list[str]:
    start = next(
        (i for i, line in enumerate(lines) if line.startswith("Method: ") and signature in line),
        None,
    )
    if start is None:
        raise ValueError(f"method not found: {signature}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return lines[start:end]


def instruction_at(lines: list[str], address: int) -> str:
    prefix = f"\t0x{address:08X} "
    line = next((line for line in lines if line.startswith(prefix)), None)
    if line is None:
        raise ValueError(f"instruction not found: {address:#x}")
    return line[len(prefix):].strip()


def branch_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> int:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"{pc:#x} is not ARM64 BL: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def main() -> None:
    sources = {
        "unityframework": UNITY,
        "metadata": METADATA,
        "person_isil": PERSON_ISIL,
        "root_isil": ROOT_ISIL,
        "loadgame_isil": LOADGAME_ISIL,
        "qsavegame_isil": QSAVEGAME_ISIL,
        "dns_cs": DNS_CS,
        "dictionary_enumerator_isil": DICTIONARY_ENUMERATOR_ISIL,
        "dictionary_isil": DICTIONARY_ISIL,
        "dictionary_cs": DICTIONARY_CS,
    }
    observed_hashes = {name: sha256(path) for name, path in sources.items()}
    mismatches = {
        name: {"expected": EXPECTED_HASHES[name], "observed": digest}
        for name, digest in observed_hashes.items()
        if digest != EXPECTED_HASHES[name]
    }
    if mismatches:
        raise ValueError(f"source digest mismatch: {mismatches}")

    root_lines = ROOT_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    cutperson = method_body(root_lines, "cutperson(")
    qsavegame = method_body(root_lines, "System.Boolean qsavegame()")
    ctoday = method_body(root_lines, "System.Void ctoday()")
    creatperson = method_body(root_lines, "person creatperson(System.Int32 type, System.Int32 level)")
    loadgame_lines = LOADGAME_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    loadgame_move_next = method_body(loadgame_lines, "System.Boolean MoveNext()")
    load_order_instructions = {
        "cutperson_live_rows": {
            0x00B500A0: "TBZ X9, 0x0, 0xB500C4",
            0x00B500E4: "BL 0xCC0444",
        },
        "qsavegame_person_rows": {
            0x00B54460: "LDR X8, [X0 + 0xB8]",
            0x00B54464: "LDR X0, [X8 + 0x30]",
            0x00B5447C: "BL 0xCC1724",
            0x00B544B8: "BL 0xCD65B0",
            0x00B54548: "BL 0xCC0444",
        },
        "loadgame_live_rows_and_sparse_repair": {
            0x00C06AC4: "BL 0xCC1724",
            0x00C06B00: "BL 0xCD65B0",
            0x00C06F38: "BL 0xCC0444",
            0x00C070BC: "BL 0xCC0DE4",
            0x00C070C8: "MOVZ W1, 0x3",
            0x00C070CC: "MOVZ W2, 0x1",
            0x00C070D4: "BL 0xB55A30",
            0x00C070E0: "LDR W26, [X20 + 0x28]",
            0x00C07114: "BL 0xCC0444",
            0x00C07118: "STR W19, [X20 + 0x28]",
            0x00C07138: "BL 0xCC3B18",
        },
        "creatperson_generated_id_insert": {
            0x00B55BBC: "BL 0xCC0DE4",
            0x00B55BC4: "ADD W20, W20, 0x1",
            0x00B55BD8: "STR W20, [X19 + 0x28]",
            0x00B55C34: "BL 0xCC0444",
        },
        "ctoday_persons0_rebuild": {
            0x00BCE718: "BL 0xCC0D74",
            0x00BCE764: "BL 0xCC1724",
            0x00BCE788: "BL 0xCD65B0",
            0x00BCE9CC: "BL 0xCC05A4",
        },
    }
    load_order_methods = {
        "cutperson_live_rows": cutperson,
        "qsavegame_person_rows": qsavegame,
        "loadgame_live_rows_and_sparse_repair": loadgame_move_next,
        "creatperson_generated_id_insert": creatperson,
        "ctoday_persons0_rebuild": ctoday,
    }
    for method_name, expected_instructions in load_order_instructions.items():
        body = load_order_methods[method_name]
        if any(instruction_at(body, address) != expected
               for address, expected in expected_instructions.items()):
            raise ValueError(f"native persons row/load/order anchors changed: {method_name}")

    person_lines = PERSON_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    person_leaveevent = method_body(person_lines, "leaveevent()")
    person_instructions = {
        0x00B47148: "CMP W8, 0x46",
        0x00B4714C: "B.EQ 0xB47968",
        0x00B47980: "LDR X0, [X8 + 0x38]",
        0x00B47998: "BL 0xCC1724",
        0x00B479E4: "BL 0xCD65B0",
    }
    if any(instruction_at(person_leaveevent, address) != expected
           for address, expected in person_instructions.items()):
        raise ValueError("person.leaveevent event-70 branch or persons0 enumerator calls changed")

    dns_source = DNS_CS.read_text(encoding="utf-8", errors="replace")
    dns_field = "public static Dictionary<Int32, person> persons0; //Field offset: 0x38"
    if dns_field not in dns_source:
        raise ValueError("dns.persons0 no longer maps to Dictionary<Int32, person> at offset 0x38")

    dictionary_lines = DICTIONARY_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    dictionary_get_enumerator = method_body(dictionary_lines, "GetEnumerator()")
    if not instruction_at(dictionary_get_enumerator, 0x00CC1724).startswith("STP "):
        raise ValueError("pinned Dictionary.GetEnumerator entry point changed")
    dictionary_set_item = method_body(dictionary_lines, "set_Item(TKey key, TValue value)")
    dictionary_try_insert = method_body(
        dictionary_lines,
        "TryInsert(TKey key, TValue value, System.Collections.Generic.InsertionBehavior behavior)",
    )
    expected_overwrite_instructions = {
        "set_Item": {
            0x00CC0560: "MOVZ W3, 0x1",
            0x00CC0564: "BL 0xCC23F4",
        },
        "existing_key_match": {
            0x00CC2860: "B.EQ 0xCC2EA4",
            0x00CC2A08: "B.EQ 0xCC2F20",
            0x00CC2B8C: "B.EQ 0xCC2F80",
        },
        "overwrite_policy_and_entry_value_write": {
            0x00CC2EA4: "LDUR W8, [X29 - 0xAC]",
            0x00CC2EA8: "CMP W8, 0x2",
            0x00CC2EAC: "B.EQ 0xCC2FFC",
            0x00CC2EB0: "CMP W8, 0x1",
            0x00CC2EB4: "B.NE 0xCC3040",
            0x00CC2F0C: "ADD X1, X8, 0x60",
            0x00CC2F18: "BL 0xA54934",
            0x00CC2F1C: "B 0xCC2E68",
            0x00CC2F20: "LDUR W8, [X29 - 0xAC]",
            0x00CC2F24: "CMP W8, 0x2",
            0x00CC2F28: "B.EQ 0xCC2FFC",
            0x00CC2F2C: "CMP W8, 0x1",
            0x00CC2F30: "B.NE 0xCC3040",
            0x00CC2F80: "LDUR W8, [X29 - 0xAC]",
            0x00CC2F84: "CMP W8, 0x2",
            0x00CC2F88: "B.EQ 0xCC2FFC",
            0x00CC2F8C: "CMP W8, 0x1",
            0x00CC2F90: "B.NE 0xCC3040",
            0x00CC2FE8: "ADD X1, X8, 0x60",
            0x00CC2FF4: "BL 0xA54934",
            0x00CC2FF8: "B 0xCC2E68",
            0x00CC2E60: "ADD W8, W19, 0x1",
            0x00CC2E64: "STR W8, [X26]",
            0x00CC2E68: "MOVZ W0, 0x1",
        },
    }
    overwrite_methods = {
        "set_Item": dictionary_set_item,
        "existing_key_match": dictionary_try_insert,
        "overwrite_policy_and_entry_value_write": dictionary_try_insert,
    }
    for method_name, expected_instructions in expected_overwrite_instructions.items():
        body = overwrite_methods[method_name]
        if any(instruction_at(body, address) != expected
               for address, expected in expected_instructions.items()):
            raise ValueError(f"Dictionary existing-key overwrite anchors changed: {method_name}")

    enumerator_lines = DICTIONARY_ENUMERATOR_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    enumerator_ctor = method_body(enumerator_lines, ".ctor(System.Collections.Generic.Dictionary`2<TKey, TValue> dictionary")
    move_next = method_body(enumerator_lines, "System.Boolean MoveNext()")
    expected_enum_instructions = {
        0x00CD6758: "MADD X21, X26, X25, X21",
        0x00CD6770: "LDR W8, [X0]",
        0x00CD6774: "TBZ X8, 0x1F, 0xCD697C",
        0x00CD6844: "LDRSW X25, [X0]",
        0x00CD6868: "ADD W27, W25, 0x1",
        0x00CD6888: "STR W27, [X0]",
        0x00CD6910: "ADD W21, W21, 0x1",
        0x00CD6930: "STR W21, [X0]",
    }
    if instruction_at(enumerator_ctor, 0x00CD650C) != "STR W31, [X0]":
        raise ValueError("Dictionary enumerator no longer initializes its index to zero")
    if any(instruction_at(move_next, address) != expected
           for address, expected in expected_enum_instructions.items()):
        raise ValueError("Dictionary enumerator no longer scans and advances the pinned entry index")

    dictionary_cs = DICTIONARY_CS.read_text(encoding="utf-8", errors="replace")
    expected_types = (
        "private struct Entry",
        "public int hashCode;",
        "private int _index;",
    )
    if any(token not in dictionary_cs for token in expected_types):
        raise ValueError("Dictionary Entry/Enumerator field declarations changed")

    binary = UNITY.read_bytes()
    segments = macho_segments(binary)
    observed_words = {
        hex(address): f"0x{u32(binary, file_offset_for_va(segments, address, 4)):08x}"
        for address in RAW_WORDS
    }
    raw_mismatches = {
        hex(address): {
            "expected": f"0x{expected:08x}",
            "observed": observed_words[hex(address)],
        }
        for address, expected in RAW_WORDS.items()
        if observed_words[hex(address)] != f"0x{expected:08x}"
    }
    if raw_mismatches:
        raise ValueError(f"ARM64 instruction mismatch: {raw_mismatches}")

    calls = {
        hex(pc): hex(branch_target(binary, segments, pc))
        for pc in (0x00B47998, 0x00B479E4, 0x00C070D4)
    }
    if calls != {
        "0xb47998": "0xcc1724",
        "0xb479e4": "0xcd65b0",
        "0xc070d4": "0xb55a30",
    }:
        raise ValueError(f"event-70/loadgame call targets changed: {calls}")

    report = {
        "status": "PASS_HASH_PINNED_EVENT70_PERSONS0_ORDER_SPARSE_REPAIR_AND_DUPLICATE_OVERWRITE",
        "target": "person.leaveevent event 70 candidate enumeration",
        "native_collection": {
            "owner": "dns",
            "field": "persons0",
            "type": "Dictionary<Int32, person>",
            "field_offset": "0x38",
            "event70_branch_va": "0xB47968",
            "dictionary_receiver_load_va": "0xB47980",
            "get_enumerator_call_va": "0xB47998",
            "get_enumerator_target_va": "0xCC1724",
            "move_next_call_va": "0xB479E4",
            "move_next_target_va": "0xCD65B0",
        },
        "enumeration": {
            "entry_fields": ["hashCode", "next", "key", "value"],
            "enumerator_fields": ["_dictionary", "_version", "_index", "_current", "_getEnumeratorRetType"],
            "initial_index": 0,
            "scan_order": "backing Entry[] index ascending, bounded by dictionary count",
            "slot_addressing": "entries_base + index * entry_size",
            "live_entry_gate": "Entry.hashCode sign bit clear",
            "removed_or_unused_slot_behavior": "negative hashCode entries are skipped while index advances by one",
            "key_sorting": False,
            "runtime_observation": "The pinned shipped ARM64 and same-build Cpp2IL output establish the enumerator algorithm; the active dictionary slot layout is save-state-dependent.",
        },
        "prototype_contract": {
            "event70_candidate_source": "caller-supplied persons0 array",
            "order_used": "provided array order; marked equivalent to native Entry[] slot order for dense live IDs 0..N-1 or an exact applied sparse-load-repair plan, with imported non-live IDs retained only in the local roster when they do not collide with repair targets or temporary creator IDs; repeated live rows overwrite values in their first key slot",
            "missing_snapshot": "returns event70-expiry-unresolved without drawing RNG",
            "proof_guard": "importer projects only _live rows into the native live dictionary order, keeps non-live source IDs separately, rejects live/dead duplicate IDs and sparse-repair ID collisions, and game consumers recheck exact source-roster membership, repair chronology, later insertion history, and persons0 eligibility projection",
            "otherwise": "cross-boundary duplicate IDs, sparse repairs colliding with local-only non-live IDs, deleted/reused IDs, arbitrary dictionary mutation, reordered roster state, or mismatching persons0 projection keep native slot parity unknown",
        },
        "conditional_reconstruction": {
            "save_writer": "root.qsavegame enumerates dns.persons, filters live rows, and inserts the serialized rows into a dictionary; the native Dictionary enumerator walks backing Entry[] indexes ascending",
            "load_parser": "root.cutperson inserts decoded live rows into livepersonstring in table order; root.loadgame enumerates that dictionary and assigns live people into dns.persons",
            "duplicate_live_rows": "Dictionary.set_Item passes InsertionBehavior.OverwriteExisting (1) to TryInsert. When an existing key matches, the native branch writes the existing Entry.value and returns through the success path without running the new-entry count update. Duplicate rows therefore retain the first key slot and leave the last row's value, matching the importer's Map.set projection.",
            "sparse_repair": "For each missing zero-based key i in the loadgame repair loop, root.loadgame calls root.creatperson(type=3, level=1), captures the creator-assigned ID, writes the same person at key i, changes person.id to i, then removes the old generated key. root.creatperson itself finds an unused ID and inserts the generated person into dns.persons. Sparse repair therefore creates/rekeys actual generated people and can consume creator RNG; decoded row order alone cannot reconstruct the resulting roster or persons0 state.",
            "persons0": "root.ctoday clears dns.persons0, enumerates dns.persons, applies the live-person gate, and inserts each eligible person into persons0 in the same traversal order",
            "scope": "conditional static inference for an import/rebuild with no intervening dictionary removal or ID reuse; not a reconstruction of arbitrary historical Dictionary slots",
        },
        "limitations": [
            "The dense live-key inference, including repeated rows with overwrite-in-place semantics, and exact sparse repair plans with non-colliding local-only non-live IDs do not cover arbitrary in-session Remove/reinsert history. Sparse-ID load repair invokes root.creatperson and rekeys generated people; the local model reconstructs only mapped fields and the supported Entry chronology, while generated secondary fields and full RNG consumption remain partial.",
            "Unity global random-stream parity and original-app event-70 replay remain unverified.",
            "The separate event-70 personal-history year/text path remains partial.",
        ],
        "instruction_evidence": {
            "person_leaveevent_instructions": {hex(address): text for address, text in person_instructions.items()},
            "save_load_order_instructions": {
                name: {hex(address): instruction_at(load_order_methods[name], address)
                       for address in expected}
                for name, expected in load_order_instructions.items()
            },
            "dictionary_enumerator_instructions": {hex(address): text for address, text in expected_enum_instructions.items()},
            "dictionary_overwrite_instructions": {
                method_name: {hex(address): instruction_at(overwrite_methods[method_name], address)
                              for address in expected}
                for method_name, expected in expected_overwrite_instructions.items()
            },
            "raw_arm64_words": observed_words,
            "raw_call_targets": calls,
        },
        "source_hashes": observed_hashes,
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {report['status']}: Entry[] scan and sparse-load creator/rekey path pinned ({len(sources)} sources, {len(RAW_WORDS)} raw words)")


if __name__ == "__main__":
    main()
