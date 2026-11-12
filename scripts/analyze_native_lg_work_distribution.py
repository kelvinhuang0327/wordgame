#!/usr/bin/env python3
"""Verify person.cday's dns.lg_work6 allocation against pinned native evidence."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-lg-work-distribution-analysis.json"
UNITYFRAMEWORK = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
PERSON_EFFECTS = PROJECT / "research/evidence/native-person-effect-vectors-analysis.json"
GAME_SOURCE = PROJECT / "src/game.mjs"
DATA_SOURCE = PROJECT / "src/data.mjs"

EXPECTED = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "static_data": "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    "person_effects": "dd7c10bc48c683e6954790ad539a38f0d82b2c27f3f001ce9effb0a9f1ee5417",
}


def read_pinned(path: Path, key: str) -> bytes:
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != EXPECTED[key]:
        try:
            display_path = path.relative_to(PROJECT)
        except ValueError:
            display_path = path
        raise ValueError(f"{display_path} SHA-256 changed: {actual}")
    return data


def method_instructions(text: str, signature: str) -> dict[str, str]:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method {signature} is missing")
    end = text.find("\nMethod: ", start + 1)
    body = text[start:] if end < 0 else text[start:end]
    return {
        address.lower(): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", body, re.MULTILINE
        )
    }


def require_instruction(instructions: dict[str, str], address: str, expected: str) -> None:
    actual = instructions.get(address.lower())
    if actual != expected:
        raise ValueError(f"Expected {address} {expected!r}; found {actual!r}")


def main() -> None:
    sources = {
        "unityframework": read_pinned(UNITYFRAMEWORK, "unityframework"),
        "person_isil": read_pinned(PERSON_ISIL, "person_isil"),
        "dns_isil": read_pinned(DNS_ISIL, "dns_isil"),
        "root_isil": read_pinned(ROOT_ISIL, "root_isil"),
        "person_cs": read_pinned(PERSON_CS, "person_cs"),
        "dns_cs": read_pinned(DNS_CS, "dns_cs"),
        "static_data": read_pinned(STATIC_DATA, "static_data"),
        "person_effects": read_pinned(PERSON_EFFECTS, "person_effects"),
        "game_source": GAME_SOURCE.read_bytes(),
        "data_source": DATA_SOURCE.read_bytes(),
    }
    person_text = sources["person_isil"].decode("utf-8")
    dns_text = sources["dns_isil"].decode("utf-8")
    root_text = sources["root_isil"].decode("utf-8")
    person_cs = sources["person_cs"].decode("utf-8")
    dns_cs = sources["dns_cs"].decode("utf-8")
    static = json.loads(sources["static_data"])
    game_source = sources["game_source"].decode("utf-8")
    data_source = sources["data_source"].decode("utf-8")
    cday = method_instructions(person_text, "System.Void cday()")
    person_ctor = method_instructions(person_text, "System.Void .ctor()")
    addage = method_instructions(person_text, "System.Void addage()")
    dns_ctor = method_instructions(dns_text, "System.Void .cctor()")
    ctoday = method_instructions(root_text, "System.Void ctoday()")

    field = static["static_scalars"]["lg_work6"]
    if (field.get("value") != 30.0 or field.get("native_field_offset") != "0x248"
            or field.get("native", {}).get("store_va") != "0xb30ca4"):
        raise ValueError("dns.lg_work6 static value/initializer mapping changed")
    for declaration in (
        "public Single[] _work; //Field offset: 0x120",
        "public Int32[] _lg_work; //Field offset: 0x128",
        "public Boolean[] lgs; //Field offset: 0x88",
    ):
        if declaration not in person_cs:
            raise ValueError(f"Pinned person field declaration changed: {declaration}")
    if "public static float lg_work6; //Field offset: 0x248" not in dns_cs:
        raise ValueError("Pinned dns.lg_work6 declaration changed")
    for source_fragment in (
        "export function refreshNativeLinggenWork(person)",
        "const activeLinggenCount = flags.filter(Boolean).length",
        "Math.trunc(share)",
        "NATIVE_STATIC_FIELD_CANDIDATES.scalars.lg_work6.value",
        "nativeLinggenWork: Array(8).fill(0)",
        "person.nativeOnChange = true;",
    ):
        if source_fragment not in game_source:
            raise ValueError(f"Prototype cday model wiring is missing: {source_fragment}")
    advance_start = game_source.find("export function advanceSeason(")
    season_end = game_source.find("\n}\n", advance_start)
    season_body = game_source[advance_start:season_end]
    people_loop = season_body.find("for (const person of xunStartPeople) {")
    pet_gate = season_body.find("if (person.isPet === true)", people_loop)
    pet_age = season_body.find("advanceNativeAgeForXun(person, { includeDead: true });", pet_gate)
    cday_refresh = season_body.find("refreshNativeLinggenWork(person);", people_loop)
    relationship_gate = season_body.find("nativeRelationshipProposalParticipantIds.has(person.id)", cday_refresh)
    adday_processing = season_body.find(
        "advanceNativeUnresolvedGuestFollowupEvent(game, person, nativePersons0, rng)",
        cday_refresh,
    )
    pet_branch = re.search(
        r"if \(person\.isPet === true\) \{\s*"
        r"advanceNativeAgeForXun\(person, \{ includeDead: true \}\);\s*continue;\s*\}",
        season_body,
    )
    season_order = [people_loop, pet_gate, pet_age, cday_refresh, relationship_gate, adday_processing]
    if (advance_start < 0 or season_end < advance_start or any(value < 0 for value in season_order)
            or season_order != sorted(season_order) or pet_branch is None):
        raise ValueError("Native per-person order must age-and-skip pets, then cday before adday")
    if "person.cday._lg_work[6].linggen_share" not in data_source:
        raise ValueError("The static candidate does not declare its recovered cday consumer")

    for address, instruction in {
        "0x00bcea7c": "BL 0xB4A278",
        "0x00bcea80": "LDR X1, [X22]",
        "0x00bceba0": "LDRB W8, [X21 + 0x78]",
        "0x00bceba4": "TBNZ X8, 0x0, 0xBCEA74",
        "0x00bceba8": "LDRB W8, [X21 + 0x158]",
        "0x00bcebac": "TBZ X8, 0x0, 0xBCEBD8",
        "0x00bcebb0": "LDRB W8, [X21 + 0x60]",
        "0x00bcebb4": "CMP W8, 0x1",
        "0x00bcebb8": "B.NE 0xBCEA80",
        "0x00bcebc4": "BL 0xB41070",
        "0x00bcebd0": "BL 0xB0CDA8",
        "0x00bcebd4": "B 0xBCEA80",
        "0x00bcebd8": "LDRB W8, [X21 + 0x68]",
        "0x00bcebdc": "TBNZ X8, 0x0, 0xBCEA80",
        "0x00bcebe0": "LDRB W9, [X21 + 0x60]",
        "0x00bcebe4": "LDRB W8, [X21 + 0x136]",
        "0x00bcebe8": "TBZ X9, 0x0, 0xBCEC90",
        "0x00bcebec": "TBNZ X8, 0x0, 0xBCEC94",
        "0x00bcede4": "BL 0xB41070",
        "0x00bcee24": "BL 0xB0CDA8",
        "0x00bcee28": "B 0xBCEA80",
    }.items():
        require_instruction(ctoday, address.replace(" ", ""), instruction)

    for address, instruction in {
        "0x00b4a278": "LDR W8, [X0 + 0x74]",
        "0x00b4a27c": "SUB W9, W8, 0x1",
        "0x00b4a280": "STR W9, [X0 + 0x74]",
        "0x00b4a284": "MOVZ W8, 0x1",
        "0x00b4a288": "STRB W8, [X0 + 0x10]",
        "0x00b4a28c": "CMP W9, 0x0",
        "0x00b4a290": "B.LE 0xB4A298",
        "0x00b4a294": "RET",
        "0x00b4a298": "MOVZ W9, 0x24",
        "0x00b4a29c": "STR W9, [X0 + 0x74]",
        "0x00b4a2a0": "LDR W9, [X0 + 0x6C]",
        "0x00b4a2a4": "ADD W9, W9, 0x1",
        "0x00b4a2a8": "STR W9, [X0 + 0x6C]",
        "0x00b4a2ac": "STRB W8, [X0 + 0x10]",
        "0x00b4a2b0": "RET",
    }.items():
        require_instruction(addage, address, instruction)

    cday_gate = (
        "person.isPet !== true && person.alive === true && "
        "(person.guest === true || (person.fly !== true && person.leave !== true))"
    )
    if not re.search(
        r"person\.isPet !== true\s*&& person\.alive === true\s*&&\s*"
        r"\(person\.guest === true \|\| \(person\.fly !== true && person\.leave !== true\)\)",
        game_source,
    ):
        raise ValueError("Prototype root.ctoday person.cday call gate changed")

    for address, instruction in {
        "0x00b30c94": "ADD X9, X8, 0x238",
        "0x00b30c98": "FMOV V0.4S, 0x0",
        "0x00b30c9c": "STR V0, [X9]",
        "0x00b30ca0": "MOVZ W9, 0x41F00000",
        "0x00b30ca4": "STR W9, [X8 + 0x248]",
    }.items():
        require_instruction(dns_ctor, address, instruction)
    for address, instruction in {
        "0x00b4cd80": "LDR X0, [X23]",
        "0x00b4cd84": "MOVZ W1, 0x8",
        "0x00b4cd88": "BL 0xA549C4",
        "0x00b4cd90": "STR X0, [X19 + 0x128]",
    }.items():
        require_instruction(person_ctor, address, instruction)
    for address, instruction in {
        "0x00b41a0c": "LDR X8, [X19 + 0x88]",
        "0x00b41b88": "LDRB W12, [X11], #0x1",
        "0x00b41b8c": "ADD W13, W13, W12",
        "0x00b41b98": "SCVTF S8, W13",
        "0x00b41e90": "LDRB W8, [X8 + 0x20]",
        "0x00b41e94": "CMP W8, 0x1",
        "0x00b41e98": "B.NE 0xB41F38",
        "0x00b41e9c": "LDR X22, [X19 + 0x128]",
        "0x00b41ec8": "LDR S0, [X8 + 0x248]",
        "0x00b41ecc": "FDIV S0, S0, S8",
        "0x00b41ed0": "FCVTZS W8, S0",
        "0x00b41ee8": "STR W8, [X22 + 0x38]",
    }.items():
        require_instruction(cday, address, instruction)

    evidence = {
        "subject": "Native dns.lg_work6 allocation in person.cday",
        "status": "PASS_HASH_PINNED_STATIC_RECOVERY_AND_MODEL_WIRING",
        "target": {
            "application": "/Applications/建立门派.app/Wrapper/ProductName.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED["unityframework"],
        },
        "person_cday_lg_work_distribution": {
            "field": "dns.lg_work6",
            "declared_type": "Single",
            "native_field_offset": "0x248",
            "static_value": field["value"],
            "static_initializer": {
                "0x00B30C94": dns_ctor["0x00b30c94"],
                "0x00B30C98": dns_ctor["0x00b30c98"],
                "0x00B30C9C": dns_ctor["0x00b30c9c"],
                "0x00B30CA0": dns_ctor["0x00b30ca0"],
                "0x00B30CA4": dns_ctor["0x00b30ca4"],
            },
            "consumer": "person.cday()",
            "flag_gate": "person.lgs[0] == true",
            "divisor": "count(person.lgs == true)",
            "operation": "trunc(float32(float32(dns.lg_work6) / float32(active_lgs_count)))",
            "target_vector": "person._lg_work",
            "target_index": 6,
            "target_data_offset": "0x38",
            "constructor_vector_length": 8,
            "constructor_vector_initial_value": 0,
            "other_lg_work_bases": {
                "dns.lg_work2_to_lg_work5": "zero-initialized by one 16-byte vector store at offsets 0x238-0x247",
                "person.cday_write_indexes_when_matching_lgs_flags": {
                    "lgs[1]": "_lg_work[2]",
                    "lgs[2]": "_lg_work[3]",
                    "lgs[4]": "_lg_work[4]",
                    "lgs[3]": "_lg_work[5]",
                    "lgs[0]": "_lg_work[6]",
                },
            },
            "verified_instructions": {address: cday[address.lower()] for address in (
                "0x00b41a0c", "0x00b41b88", "0x00b41b8c", "0x00b41b98",
                "0x00b41e90", "0x00b41e94", "0x00b41e98", "0x00b41e9c",
                "0x00b41ec8", "0x00b41ecc", "0x00b41ed0", "0x00b41ee8",
            )},
            "root_ctoday_call_gates": {
                "pets": "root.ctoday checks ispet at +0x78; true calls person.addage at 0x00BCEA74 then returns to the iterator head, bypassing cday and addday",
                "person_addage": {
                    "decrements_agecount": "person.addage decrements +0x74 and sets onchange +0x10",
                    "year_boundary": "when agecount <= 0, resets +0x74 to 36 and increments age +0x6C",
                    "live_gate": "the complete pinned method body has no read of the live field at +0x60",
                    "verified_instructions": {address: addage[address.lower()] for address in addage},
                },
                "iteration_order": "Each root.ctoday iterator item routes pets through addage only; eligible non-pets call cday immediately before addday, then return to the iterator head",
                "guest_branch": "guest at +0x158; live at +0x60; then cday @ 0x00BCEBC4 before adday @ 0x00BCEBD0; this branch does not test fly or leave",
                "non_guest_branch": "fly at +0x68 skips; alive at +0x60 and leave at +0x136 gate the path to cday @ 0x00BCEDE4 before adday @ 0x00BCEE24",
                "prototype_gate": cday_gate,
                "verified_instructions": {address: ctoday[address.lower()] for address in (
                    "0x00bceba0", "0x00bceba4", "0x00bceba8", "0x00bcebac",
                    "0x00bcebb0", "0x00bcebb4", "0x00bcebb8", "0x00bcebc4",
                    "0x00bcebd0", "0x00bcebd8", "0x00bcebdc", "0x00bcebe0",
                    "0x00bcebe4", "0x00bcebe8", "0x00bcebec", "0x00bcede4",
                    "0x00bcee24",
                )},
            },
        },
        "prototype": {
            "function": "refreshNativeLinggenWork",
            "time_update_call": "advanceSeason processes the roster in native iterator order: pets receive age-only progress and continue; eligible non-pets refresh cday state immediately before their adday work",
            "behavior": "Preserves saved nativeLinggenWork; writes only indexes gated by active nativeLinggenFlags; index 6 uses the recovered 30.0 divided by active-flag count and truncation rule.",
        },
        "sources": [
            {"path": "Frameworks/UnityFramework.framework/UnityFramework", "sha256": EXPECTED["unityframework"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt", "sha256": EXPECTED["person_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt", "sha256": EXPECTED["dns_isil"]},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt", "sha256": EXPECTED["root_isil"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs", "sha256": EXPECTED["person_cs"]},
            {"path": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs", "sha256": EXPECTED["dns_cs"]},
            {"path": "research/evidence/recovered-static-game-data.json", "sha256": EXPECTED["static_data"]},
            {"path": "research/evidence/native-person-effect-vectors-analysis.json", "sha256": EXPECTED["person_effects"]},
            {"path": "src/game.mjs", "sha256": hashlib.sha256(sources["game_source"]).hexdigest()},
            {"path": "src/data.mjs", "sha256": hashlib.sha256(sources["data_source"]).hexdigest()},
        ],
        "known_limits": [
            "The internal _lg_work[6] assignment is statically mapped; its downstream gameplay and UI consumers are not established by this analysis.",
            "No controlled original-app runtime comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"verified dns.lg_work6={field['value']} -> person._lg_work[6] via person.cday; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
