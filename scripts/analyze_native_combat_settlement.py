#!/usr/bin/env python3
"""Pin native combat settlement and the linked event-1 history formatter."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
HISTORY_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/history.txt"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
TIME_LOOP = PROJECT / "research/evidence/native-time-loop-analysis.json"
PERSON_DEATH = PROJECT / "research/evidence/native-person-death-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-combat-settlement-analysis.json"
POPULATION_CAPACITY = PROJECT / "research/evidence/native-population-capacity-analysis.json"
REWARD_RESOURCE_IDS = PROJECT / "research/evidence/native-reward-resource-ids-analysis.json"
HISTORY_TEXT_ASSET = PROJECT / "research/private/samples/resources.assets-40-af.json"
REA_SLICE = PROJECT / ".research-cache/rea-focus/root-ccrect0.bin"
REA_SNAPSHOT = PROJECT / ".research-cache/rea-focus/root-ccrect0-rea-snapshot.json"

sys.path.insert(0, str(PROJECT / "scripts"))
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
    u32,
)
from decode_native_retarspeed_literals import (  # noqa: E402
    parse_isil_method,
    read_literal,
    scan_literal_references,
)

EXPECTED_ROOT_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_HISTORY_DUMP_SHA256 = "a6b2dca6c581d1bd2e6dc3f5b6a2672a0b2fbd7db6e9d6ad26837ea941d26cdc"
EXPECTED_HISTORY_TEXT_ASSET_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
EXPECTED_PERSON_DUMP_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
EXPECTED_PERSON_FIELDS_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
EXPECTED_STATIC_DATA_SHA256 = "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246"
EXPECTED_TIME_LOOP_SHA256 = "6892b9aa77d3f2ae0465c2e1415ff1ab7c93cc5b6d7fb6d4fd0940b7b64b1925"
EXPECTED_PERSON_DEATH_SHA256 = "f596006056773893dd847575fe18a88f52943e39ec5a25f37aeee073891527b8"
EXPECTED_REWARD_RESOURCE_IDS_SHA256 = "6035d5c6cfbede8271e6c0666ccd0a5814bc978c4cc554c8e2e637cb319ac9dd"
EXPECTED_POPULATION_CAPACITY_SHA256 = "1682720183a7e43d4de6d791375507a2205e197bd9e84d558e9f54cc656dde6b"
EXPECTED_REA_SLICE_SHA256 = "8c25d0e8bfba407648fb2f41915fd1f782df65b6b2e2d98525f01df164c05a84"
EXPECTED_REA_SNAPSHOT_SHA256 = "1446647b2711a1e8fc73eab2bac38fdd6b437e30832050bb79e04b1176d22b59"
REA_EVIDENCE_ID = "ev_938a056d8a2fd79f5c122e2610553c2844b9c65cecee727dbc2cd03d04b6dfa8"
REA_ENTRY = 0x00BD1224
REA_END_EXCLUSIVE = 0x00BD2298
NATIVE_HISTORY_DISPATCH_BASE = 0x00AD1D1C
NATIVE_HISTORY_DISPATCH_TABLE = 0x001A99F40
NATIVE_HISTORY_EVENT1_TABLE_HALFWORD = 0x0D04
NATIVE_HISTORY_EVENT1_BRANCH_TARGET = 0x00AD512C
NATIVE_HISTORY_EVENT1_RESOURCE_SEPARATOR = {
    "adrp_pc": 0x00AD5340,
    "add_pc": 0x00AD5344,
    "register": 28,
    "va": 0x001E67998,
    "literal_index": 7905,
    "text": "X",
}
NATIVE_HISTORY_EVENT1_REWARD_SUFFIX = {
    "adrp_pc": 0x00AD5348,
    "add_pc": 0x00AD534C,
    "register": 19,
    "va": 0x001E58588,
    "literal_index": 91,
    "text": " ",
}

DEFEAT_SCAN_BACK_EDGES = {
    "0x00BD1A1C": "TBZ X0, 0x0, 0xBD1894",
    "0x00BD1A34": "B.NE 0xBD1894",
    "0x00BD1A68": "B.GT 0xBD1894",
    "0x00BD1A9C": "CBNZ W8, 0xBD1894",
    "0x00BD1B14": "B 0xBD1894",
    "0x00BD1C34": "B 0xBD1894",
}

EXPECTED_LITERAL_REFERENCE_SITES = {
    "job1": ["0xbd12bc", "0xbd1e7c"],
    "makeworktime5": ["0xbd12c8", "0xbd1c54"],
    "people": ["0xbd12d4", "0xbd1f54"],
    "atk": ["0xbd12e0", "0xbd151c"],
    "rock": ["0xbd12ec", "0xbd20ec"],
    "grass": ["0xbd12f8", "0xbd2110"],
    "makeequip": ["0xbd1304", "0xbd1e5c"],
    "crect0/content/block2/text0/ftre2": ["0xbd1310", "0xbd156c"],
    "dan": ["0xbd131c", "0xbd1d08"],
    "fighttar": ["0xbd1328", "0xbd14e8"],
    "fightbar": ["0xbd1334", "0xbd1458"],
    "waimen": ["0xbd1340", "0xbd13ac"],
    "championtime": ["0xbd134c", "0xbd13b4"],
    "makedan": ["0xbd1358", "0xbd1ce0"],
    "makeworktime6": ["0xbd1364", "0xbd1dd4"],
    "money": ["0xbd1fe0"],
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


def require_lines(body: str, anchors: dict[str, str], method: str) -> None:
    for address, fragment in anchors.items():
        expected = f"{address} {fragment}"
        if expected not in body:
            raise ValueError(f"{method}: expected instruction missing: {expected}")


def main() -> None:
    root_bytes = ROOT_DUMP.read_bytes()
    history_bytes = HISTORY_DUMP.read_bytes()
    person_bytes = PERSON_DUMP.read_bytes()
    person_fields_bytes = PERSON_FIELDS.read_bytes()
    data_bytes = STATIC_DATA.read_bytes()
    time_loop_bytes = TIME_LOOP.read_bytes()
    person_death_bytes = PERSON_DEATH.read_bytes()
    reward_resource_ids_bytes = REWARD_RESOURCE_IDS.read_bytes()
    population_capacity_bytes = POPULATION_CAPACITY.read_bytes()
    history_text_asset_bytes = HISTORY_TEXT_ASSET.read_bytes()
    rea_slice_bytes = REA_SLICE.read_bytes()
    rea_snapshot_bytes = REA_SNAPSHOT.read_bytes()
    unity_bytes = UNITY.read_bytes()
    metadata_bytes = METADATA.read_bytes()
    root_hash = sha256(root_bytes)
    history_hash = sha256(history_bytes)
    person_hash = sha256(person_bytes)
    person_fields_hash = sha256(person_fields_bytes)
    static_hash = sha256(data_bytes)
    time_loop_hash = sha256(time_loop_bytes)
    person_death_hash = sha256(person_death_bytes)
    reward_resource_ids_hash = sha256(reward_resource_ids_bytes)
    population_capacity_hash = sha256(population_capacity_bytes)
    history_text_asset_hash = sha256(history_text_asset_bytes)
    rea_slice_hash = sha256(rea_slice_bytes)
    rea_snapshot_hash = sha256(rea_snapshot_bytes)
    unity_hash = sha256(unity_bytes)
    metadata_hash = sha256(metadata_bytes)
    if root_hash != EXPECTED_ROOT_SHA256:
        raise ValueError(f"root.txt SHA-256 changed: expected {EXPECTED_ROOT_SHA256}, got {root_hash}")
    if history_hash != EXPECTED_HISTORY_DUMP_SHA256:
        raise ValueError(f"history.txt SHA-256 changed: expected {EXPECTED_HISTORY_DUMP_SHA256}, got {history_hash}")
    if history_text_asset_hash != EXPECTED_HISTORY_TEXT_ASSET_SHA256:
        raise ValueError(
            f"resources.assets TextAsset export SHA-256 changed: expected {EXPECTED_HISTORY_TEXT_ASSET_SHA256}, got {history_text_asset_hash}"
        )
    if person_hash != EXPECTED_PERSON_DUMP_SHA256:
        raise ValueError(f"person.txt SHA-256 changed: expected {EXPECTED_PERSON_DUMP_SHA256}, got {person_hash}")
    if person_fields_hash != EXPECTED_PERSON_FIELDS_SHA256:
        raise ValueError(
            f"person.cs SHA-256 changed: expected {EXPECTED_PERSON_FIELDS_SHA256}, got {person_fields_hash}"
        )
    if static_hash != EXPECTED_STATIC_DATA_SHA256:
        raise ValueError(
            f"recovered static data SHA-256 changed: expected {EXPECTED_STATIC_DATA_SHA256}, got {static_hash}"
        )
    if time_loop_hash != EXPECTED_TIME_LOOP_SHA256:
        raise ValueError(
            f"native-time-loop-analysis.json SHA-256 changed: expected {EXPECTED_TIME_LOOP_SHA256}, got {time_loop_hash}"
        )
    if person_death_hash != EXPECTED_PERSON_DEATH_SHA256:
        raise ValueError(
            f"native-person-death-analysis.json SHA-256 changed: expected {EXPECTED_PERSON_DEATH_SHA256}, got {person_death_hash}"
        )
    if reward_resource_ids_hash != EXPECTED_REWARD_RESOURCE_IDS_SHA256:
        raise ValueError(
            "native-reward-resource-ids-analysis.json SHA-256 changed: "
            f"expected {EXPECTED_REWARD_RESOURCE_IDS_SHA256}, got {reward_resource_ids_hash}"
        )
    if population_capacity_hash != EXPECTED_POPULATION_CAPACITY_SHA256:
        raise ValueError(
            "native-population-capacity-analysis.json SHA-256 changed: "
            f"expected {EXPECTED_POPULATION_CAPACITY_SHA256}, got {population_capacity_hash}"
        )
    if rea_slice_hash != EXPECTED_REA_SLICE_SHA256:
        raise ValueError(f"REA ccrect0 slice SHA-256 changed: expected {EXPECTED_REA_SLICE_SHA256}, got {rea_slice_hash}")
    if rea_snapshot_hash != EXPECTED_REA_SNAPSHOT_SHA256:
        raise ValueError(
            f"REA ccrect0 snapshot SHA-256 changed: expected {EXPECTED_REA_SNAPSHOT_SHA256}, got {rea_snapshot_hash}"
        )
    if unity_hash != EXPECTED_UNITY_SHA256:
        raise ValueError(f"UnityFramework SHA-256 changed: expected {EXPECTED_UNITY_SHA256}, got {unity_hash}")
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError(f"global-metadata SHA-256 changed: expected {EXPECTED_METADATA_SHA256}, got {metadata_hash}")

    root_text = root_bytes.decode("utf-8")
    history_text = history_bytes.decode("utf-8")
    person_text = person_bytes.decode("utf-8")
    person_fields = person_fields_bytes.decode("utf-8")
    static_data = json.loads(data_bytes)
    time_loop = json.loads(time_loop_bytes)
    person_death = json.loads(person_death_bytes)
    reward_resource_ids = json.loads(reward_resource_ids_bytes)
    population_capacity = json.loads(population_capacity_bytes)
    if population_capacity.get("status") != "PASS_HASH_PINNED_NATIVE_PEOPLES_SIDEBAR_SHOWNUM_AND_INT64_XUN_UPDATE":
        raise ValueError("pinned native population-capacity analysis no longer passes")
    if population_capacity.get("native_aggregate_path", {}).get("method") != "root.ctoday()":
        raise ValueError("native ints.peoples aggregate method changed")
    if "multiplies each cap by ctl[i]" not in population_capacity["native_aggregate_path"].get("semantics", ""):
        raise ValueError("native ints.peoples cap-times-roster aggregate semantics changed")
    history_resources = json.loads(history_text_asset_bytes)
    history_re = method_body(history_text, "System.String[] re(System.Int32[] list)")
    require_lines(history_re, {
        "0x00AD1CF8": "LDR W8, [X23 + 0x20]!",
        "0x00AD1CFC": "CMP W8, 0x42",
        "0x00AD1D18": "BR X10",
        "0x00AD1D1C": "ADRP X19, 0x1363000",
    }, "history.re event-1 dispatch vicinity")
    if history_resources.get("eventt10") != "前往" or history_resources.get("eventt11") != "討伐的隊伍成功了，帶回了":
        raise ValueError("localized eventt10/eventt11 resource values changed")
    segments = macho_segments(unity_bytes)
    event1_table_halfword = u32(
        unity_bytes,
        file_offset_for_va(segments, NATIVE_HISTORY_DISPATCH_TABLE + 2, 2),
    ) & 0xFFFF
    event1_branch_target = NATIVE_HISTORY_DISPATCH_BASE + (event1_table_halfword << 2)
    if (event1_table_halfword != NATIVE_HISTORY_EVENT1_TABLE_HALFWORD
        or event1_branch_target != NATIVE_HISTORY_EVENT1_BRANCH_TARGET):
        raise ValueError(
            "history.re event-1 dispatch target changed: "
            f"halfword={event1_table_halfword:#06x}, target={event1_branch_target:#x}"
        )
    event1_separator_literals = {}
    for role, site in (
        ("resource_amount_separator", NATIVE_HISTORY_EVENT1_RESOURCE_SEPARATOR),
        ("reward_pair_suffix", NATIVE_HISTORY_EVENT1_REWARD_SUFFIX),
    ):
        page = adrp_target(unity_bytes, site["adrp_pc"], site["register"])
        slot = add_target(unity_bytes, site["add_pc"], site["register"], page)
        if slot != site["va"]:
            raise ValueError(
                f"history.re event-1 {role} address changed: expected {site['va']:#x}, got {slot:#x}"
            )
        literal = read_literal(unity_bytes, metadata_bytes, slot, segments)
        if literal.get("literal_index") != site["literal_index"] or literal.get("value") != site["text"]:
            raise ValueError(
                f"history.re event-1 {role} changed: expected {site['text']!r} "
                f"[{site['literal_index']}], got {literal.get('value')!r} [{literal.get('literal_index')}]"
            )
        event1_separator_literals[role] = {
            "adrp_instruction": hex(site["adrp_pc"]),
            "add_instruction": hex(site["add_pc"]),
            "storage_address": hex(slot),
            "encoded_usage": literal["encoded_usage"],
            "literal_index": literal["literal_index"],
            "text": literal["value"],
        }
    require_lines(history_re, {
        "0x00AD512C": "STR X24, [X31 + 0x10]",
        "0x00AD517C": "ADRP X8, 0x1395000",
        "0x00AD5180": "ADD X8, X8, 0xF30",
        "0x00AD51F0": "ADRP X8, 0x1395000",
        "0x00AD51F4": "ADD X8, X8, 0xF40",
        "0x00AD5234": "ADRP X8, 0x1395000",
        "0x00AD5238": "ADD X8, X8, 0xFB8",
        "0x00AD5284": "ADD X0, X8, 0x24",
        "0x00AD5294": "ADRP X8, 0x1396000",
        "0x00AD5298": "ADD X8, X8, 0xE38",
        "0x00AD52EC": "ADRP X8, 0x1396000",
        "0x00AD52F0": "ADD X8, X8, 0x10",
        "0x00AD533C": "MOVZ W27, 0x3",
        "0x00AD53AC": "LDR W1, [X23, W22, SXTW]",
        "0x00AD53B8": "BL 0xBB3400",
        "0x00AD53E4": "LDR X1, [X28]",
        "0x00AD5404": "ADD X0, X23, W27, 0x2, SXTW",
        "0x00AD5438": "LDR X1, [X19]",
        "0x00AD5450": "BL 0xE00EB4",
    }, "history.re event-1 formatter")
    rea_file_offset = file_offset_for_va(segments, REA_ENTRY, REA_END_EXCLUSIVE - REA_ENTRY)
    expected_rea_slice = unity_bytes[rea_file_offset:rea_file_offset + REA_END_EXCLUSIVE - REA_ENTRY]
    rea_snapshot = json.loads(rea_snapshot_bytes)
    rea_record = next((row for row in rea_snapshot.get("evidence_bundle", {}).get("records", [])
                       if row.get("evidence_id") == REA_EVIDENCE_ID), None)
    if (expected_rea_slice != rea_slice_bytes
        or rea_snapshot.get("target", {}).get("sha256") != EXPECTED_REA_SLICE_SHA256
        or rea_snapshot.get("target", {}).get("entry_point") != hex(REA_ENTRY)
        or rea_snapshot.get("target", {}).get("architecture") != "arm64"
        or rea_record is None
        or rea_record.get("operation") != "analyze_function"
        or rea_record.get("provider", {}).get("id") != "ghidra"
        or rea_record.get("provider", {}).get("version") != "12.1.4"):
        raise ValueError("REA evidence is not bound to the expected ARM64 ccrect0 slice and Ghidra provider")
    rea_body = rea_record.get("normalized_result", {}).get("procedure", {}).get("body", {})
    expected_rea_ranges = [{"start": "0xbd1224", "end": "0xbd21e3"}]
    if rea_body.get("ranges") != expected_rea_ranges or rea_body.get("total_bytes") != 4032:
        raise ValueError(f"REA ccrect0 function body changed: {rea_body}")
    rea_pseudocode = rea_record.get("raw_result", {}).get("value", {}).get("pseudocode", "")
    required_rea_fragments = (
        "while (uVar16 = func_0x00cd65b0(",
        "func_0x00b727b0(uVar8,local_100)",
        "(*(int *)(lVar7 + 0x90) == -1) || (*(int *)(lVar7 + 0x90) == 1)",
        "func_0x00b40234(lVar7,iVar5,0);",
        "SoftwareBreakpoint(1,0xbd21e4)",
    )
    if not all(fragment in rea_pseudocode for fragment in required_rea_fragments):
        raise ValueError("REA ccrect0 pseudocode no longer corroborates the defeat-scan flow and slice boundary")
    literal_references = scan_literal_references(
        unity_bytes,
        metadata_bytes,
        segments,
        parse_isil_method(root_text, "System.Void ccrect0()"),
    )
    quotient_rounding_word = u32(unity_bytes, file_offset_for_va(segments, 0x00BD15A4, 4))
    if quotient_rounding_word != 0x1E624000:  # FCVT S0, D0
        raise ValueError(
            "root.ccrect0 division result no longer converts double D0 to float32 S0 "
            f"at 0x00BD15A4: {quotient_rounding_word:#010x}"
        )
    attack_update_words = {
        "0x00BD1A38": 0xBD40EE80,
        "0x00BD1A3C": 0x5E21D800,
        "0x00BD1A40": 0x1E200900,
        "0x00BD1A44": 0x1E380008,
        "0x00BD1A48": 0x1E270321,
        "0x00BD1A4C": 0x1E212000,
        "0x00BD1A50": 0x1A880361,
        "0x00BD1A54": 0xAA1403E0,
        "0x00BD1A5C": 0x97FDB9F6,
        "0x00BD1A60": 0xB940EE88,
        "0x00BD1A64": 0x7100011F,
        "0x00BD1A68": 0x54FFF16C,
    }
    observed_attack_update_words = {
        address: u32(unity_bytes, file_offset_for_va(segments, int(address, 16), 4))
        for address in attack_update_words
    }
    if observed_attack_update_words != attack_update_words:
        raise ValueError(
            "root.ccrect0 signed defeat attack update ARM64 words changed: "
            f"expected {attack_update_words}, got {observed_attack_update_words}"
        )
    observed_literal_sites: dict[str, list[str]] = {}
    for reference in literal_references:
        site = reference["reference_instructions"][0]
        observed_literal_sites.setdefault(reference["name"], []).append(site)
    if observed_literal_sites != EXPECTED_LITERAL_REFERENCE_SITES:
        raise ValueError(
            "root.ccrect0 StringLiteral references changed: "
            f"expected {EXPECTED_LITERAL_REFERENCE_SITES}, got {observed_literal_sites}"
        )
    if "peoples" in observed_literal_sites:
        raise ValueError("root.ccrect0 now directly references the separate population key 'peoples'")
    ccrect0 = method_body(root_text, "System.Void ccrect0()")
    person_dead = method_body(person_text, "System.Void dead(System.Int32 num = -1)")
    require_lines(ccrect0, {
        "0x00BD1868": "FSUB S8, S0, S9",
        "0x00BD1A38": "LDR S0, [X20 + 0xEC]",
        "0x00BD1A3C": "SCVTF S0, S0",
        "0x00BD1A40": "FMUL S0, S8, S0",
        "0x00BD1A44": "FCVTZS W8, S0",
        "0x00BD1A4C": "FCMP S0, S1",
        "0x00BD1A50": "CSEL W1, W27, W8, EQ",
        "0x00BD1A5C": "BL 0xB40234",
        "0x00BD1A60": "LDR W8, [X20 + 0xEC]",
        "0x00BD1A64": "CMP W8, 0x0",
        "0x00BD1A68": "B.GT 0xBD1894",
        "0x00BD1C30": "BL 0xB45484",
    }, "root.ccrect0 signed defeat attack update")
    if "public int _atk; //Field offset: 0xEC" not in person_fields:
        raise ValueError("person._atk field declaration at +0xEC changed")
    if re.search(r"\bSTR W\d+, \[X\d+ \+ 0xEC\]", person_dead):
        raise ValueError("person.dead now directly rewrites _atk; re-evaluate signed death value retention")
    observed_defeat_scan_back_edges = {}
    for line in ccrect0.splitlines():
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.+)\s*$", line)
        if match and "0xBD1894" in match.group(2):
            observed_defeat_scan_back_edges[match.group(1).lower()] = match.group(2)
    expected_defeat_scan_back_edges = {
        address.lower(): instruction for address, instruction in DEFEAT_SCAN_BACK_EDGES.items()
    }
    if observed_defeat_scan_back_edges != expected_defeat_scan_back_edges:
        raise ValueError(
            "ccrect0 defeat scan back edges changed: "
            f"expected {expected_defeat_scan_back_edges}, got {observed_defeat_scan_back_edges}"
        )
    ctoday = method_body(root_text, "System.Void ctoday()")
    require_lines(ccrect0, {
        "0x00BD146C": "CMP X0, 0x1",
        "0x00BD1470": "B.LT 0xBD1C4C",
        "0x00BD14A0": "BL 0xB3C924",
        "0x00BD14B8": "CBNZ X0, 0xBD1C4C",
        "0x00BD1528": "LDR S10, [X9 + 0x20]",
        "0x00BD1534": "BL 0xB3C18C",
        "0x00BD1548": "BL 0x16E6780",
        "0x00BD1554": "BL 0x16E6848",
        "0x00BD1590": "SCVTF S0, S10",
        "0x00BD1594": "FMOV S1, 0.25",
        "0x00BD1598": "FMUL S0, S0, S1",
        "0x00BD159C": "FCVT S0, S0",
        "0x00BD15A0": "FDIV D0, D0, D9",
        "0x00BD15A8": "SCVTF S1, W20",
        "0x00BD15AC": "MOVZ W8, 0x42C80000",
        "0x00BD15B0": "FMOV S2, W8",
        "0x00BD15B4": "FDIV S1, S1, S2",
        "0x00BD15B8": "FMUL S9, S1, S0",
        "0x00BD15C0": "BL 0x16ECCE8",
        "0x00BD15CC": "FCSEL S10, S0, S8, NE",
        "0x00BD15D4": "B.MI 0xBD17CC",
        "0x00BD189C": "BL 0xCD65B0",
        "0x00BD18A0": "TBZ X0, 0x0, 0xBD1C38",
        "0x00BD1A18": "BL 0xB727B0",
        "0x00BD1A1C": DEFEAT_SCAN_BACK_EDGES["0x00BD1A1C"],
        "0x00BD1A24": "LDR W8, [X20 + 0x90]",
        "0x00BD1A28": "ADDS W31, W8, 0x1",
        "0x00BD1A2C": "B.EQ 0xBD1A38",
        "0x00BD1A30": "CMP W8, 0x1",
        "0x00BD1A34": DEFEAT_SCAN_BACK_EDGES["0x00BD1A34"],
        "0x00BD1A40": "FMUL S0, S8, S0",
        "0x00BD1A44": "FCVTZS W8, S0",
        "0x00BD1A68": DEFEAT_SCAN_BACK_EDGES["0x00BD1A68"],
        "0x00BD1A9C": DEFEAT_SCAN_BACK_EDGES["0x00BD1A9C"],
        "0x00BD1B14": DEFEAT_SCAN_BACK_EDGES["0x00BD1B14"],
        "0x00BD1AB4": "MOVZ W8, 0xC",
        "0x00BD1B00": "MOVZ W8, 0x66",
        "0x00BD1B10": "BL 0xB452A4",
        "0x00BD1B24": "BL 0xB3F0C0",
        "0x00BD1B4C": "MOVZ W8, 0x2",
        "0x00BD1C28": "MOVN W1, 0x0",
        "0x00BD1C30": "BL 0xB45484",
        "0x00BD1C34": DEFEAT_SCAN_BACK_EDGES["0x00BD1C34"],
        "0x00BD1F8C": "FMOV S1, 2",
        "0x00BD1F94": "BL 0x16E6724",
        "0x00BD1FAC": "FMUL S0, S0, S1",
        "0x00BD1FB0": "FCVTZS W8, S0",
        "0x00BD1FC4": "STR W8, [X25, X27, LSL #2]",
        "0x00BD1FC8": "LDR W8, [X25, W26, SXTW]",
        "0x00BD1FCC": "CMP W8, 0x1",
        "0x00BD1FD0": "B.EQ 0xBD2074",
        "0x00BD1FD4": "CBNZ W8, 0xBD20B8",
        "0x00BD2074": "LDR X22, [X19 + 0xC8]",
        "0x00BD208C": "BL 0xB3C18C",
        "0x00BD20B4": "B 0xBD1F60",
        "0x00BD1F64": "BL 0xB3C234",
        "0x00BD20B8": "SUBS W9, W8, 0x2",
        "0x00BD20C0": "CMP W8, 0x9",
        "0x00BD20D0": "SUB W8, W8, 0xA",
        "0x00BD2138": "BL 0xB3C18C",
        "0x00BD2164": "BL 0xB3C234",
        "0x00BD2178": "BL 0xB72B70",
    }, "root.ccrect0")
    reward_flow = [
        "0x00BD1FB0 FCVTZS W8, S0",
        "0x00BD1FC4 STR W8, [X25, X27, LSL #2]",
        "0x00BD1FC8 LDR W8, [X25, W26, SXTW]",
        "0x00BD1FCC CMP W8, 0x1",
        "0x00BD1FD0 B.EQ 0xBD2074",
        "0x00BD1FD4 CBNZ W8, 0xBD20B8",
        "0x00BD20B8 SUBS W9, W8, 0x2",
        "0x00BD20C0 CMP W8, 0x9",
        "0x00BD20D0 SUB W8, W8, 0xA",
        "0x00BD2138 BL 0xB3C18C",
        "0x00BD2164 BL 0xB3C234",
    ]
    reward_positions = [ccrect0.find(instruction) for instruction in reward_flow]
    if any(position < 0 for position in reward_positions) or reward_positions != sorted(reward_positions):
        raise ValueError("fightreward amount storage and resource-ID dispatch order changed")
    require_lines(ctoday, {"0x00BCDCE8": "BL 0xBD1224"}, "root.ctoday")

    loop = time_loop["mainloop"]
    mainloop_call_order = loop["mainloop0_body_order"]["call_order"]
    if not loop.get("tick_is_single_step") or not loop.get("input_callback_toggles_pending_flag"):
        raise ValueError("native main loop no longer establishes one processed xun update per input request")
    if not any(item.get("method") == "System.Void mainloop0()"
               and item.get("calls") == "System.Void ctoday()"
               and item.get("call_address") == "0x00BCD284" for item in mainloop_call_order):
        raise ValueError("native mainloop0 -> ctoday call is missing or changed")
    if not any(item.get("method") == "System.Void mainloop0()" and item.get("calls") == "root.addday"
               for item in mainloop_call_order):
        raise ValueError("native mainloop0 calendar-advance call is missing")
    ordered_death_effects = person_death["person_dead"]["ordered_effects"]
    if "call person.deadfly" not in ordered_death_effects or not ordered_death_effects[-1].startswith("process partner"):
        raise ValueError("pinned person.dead ordered effects no longer include the deadfly and relationship tail")
    if person_death["person_deadfly"]["history"]["no_heir_event_id"] != 20:
        raise ValueError("pinned person.deadfly no-heir event changed")

    fighttime = static_data["static_scalars"]["fighttime"]
    if fighttime.get("value") != 6 or fighttime.get("native_field_offset") != "0x1e8":
        raise ValueError("dns.fighttime must remain 6 at native field offset 0x1e8")
    fightreward = static_data["nested_tables"]["fightreward"]
    rows = fightreward["rows"]
    if len(rows) != 8 or any(len(row["values"]) % 2 for row in rows):
        raise ValueError("fightreward must contain eight rows of resource-id/amount pairs")
    resource_one = reward_resource_ids["root_rereward"]["resource_labels"]["1"]
    if resource_one["key"] != "people" or resource_one["localized"] != "庇護民眾":
        raise ValueError("fightreward resource ID 1 must remain the localized people-balance ledger")
    if any(1 not in row["values"][::2] for row in rows):
        raise ValueError("each fightreward row must retain its resource-ID-1 people-balance pair")

    evidence = {
        "schema_version": 1,
        "target": static_data["target"],
        "source_hashes": {
            "root.txt": root_hash,
            "history.txt": history_hash,
            "resources.assets-40-af.json": history_text_asset_hash,
            "person.txt": person_hash,
            "person.cs": person_fields_hash,
            "recovered-static-game-data.json": static_hash,
            "native-time-loop-analysis.json": time_loop_hash,
            "native-person-death-analysis.json": person_death_hash,
            "native-reward-resource-ids-analysis.json": reward_resource_ids_hash,
                "native-population-capacity-analysis.json": population_capacity_hash,
            ".research-cache/rea-focus/root-ccrect0.bin": rea_slice_hash,
            ".research-cache/rea-focus/root-ccrect0-rea-snapshot.json": rea_snapshot_hash,
            "UnityFramework": unity_hash,
            "global-metadata.dat": metadata_hash,
        },
        "hash_scope_notes": [
            "The pinned-source/**/__pycache__ created 2026-10-30 11:29 is recorded as generated cache and excluded from source hashes; this analyzer is run with Python -B so it creates no new bytecode cache.",
        ],
        "method": {
            "settlement": "root.ccrect0 @ 0x00BD1224",
            "rea_cross_check": {
                "provider": "Ghidra 12.1.4 via REA analyze_function",
                "evidence_id": REA_EVIDENCE_ID,
                "input": {
                    "format": "headerless raw-binary ARM64 slice extracted from the hash-pinned UnityFramework",
                    "virtual_address_range": {"start": hex(REA_ENTRY), "end_exclusive": hex(REA_END_EXCLUSIVE)},
                    "unityframework_file_offset": hex(rea_file_offset),
                    "slice_sha256": rea_slice_hash,
                    "snapshot_sha256": rea_snapshot_hash,
                },
                "ghidra_function_body": {
                    "ranges": rea_body["ranges"],
                    "total_bytes": rea_body["total_bytes"],
                },
                "corroborated_flow": [
                    "the enumerator loop calls 0x00CD65B0 and continues while its returned low bit is set",
                    "the candidate path calls 0x00B727B0 before checking the native job field at person +0x90",
                    "the accepted -1/1 role path updates attack through 0x00B40234",
                ],
                "limitations": [
                    "the Ghidra function body ends at 0x00BD21E3 although the extracted slice ends at 0x00BD2298; the decompiler reaches SoftwareBreakpoint at 0x00BD21E4, so this cross-check is not treated as a complete Ghidra reconstruction of the settlement method",
                    "Ghidra pseudocode and synthetic local names are provider-specific; hash-pinned ARM64 instructions and Cpp2IL ISIL remain the primary evidence for exact control-flow addresses",
                    "this decompilation does not resolve the enumerated collection to a managed source-level type",
                ],
            },
            "caller": "root.ctoday @ 0x00BCDCE8",
            "timer": {
                "native_key": "ints[fightbar]",
                "settles_when_decremented_value_is_zero": True,
                "initial_value": fighttime["value"],
                "time_unit": "one processed mainloop0 step is one xun update",
                "calls_per_processed_xun": 1,
                "scheduler_phase": "mainloop0 clears the pending request before one calendar update; exact wait phase remains unresolved",
                "evidence": [
                    "0x00BD146C CMP X0, 0x1",
                    "0x00BD1494 SUB X2, X0, 0x1",
                    "0x00BD14B8 CBNZ X0, 0xBD1C4C",
                    "0x00BCDCE8 BL 0xBD1224",
                    "0x00BCD284 mainloop0 -> ctoday (native-time-loop-analysis.json)",
                ],
            },
            "outcome": {
                "enemy_attack_source": "dns.fightatk[targetIndex]",
                "team_attack_source": "root.floats[atk]",
                "random_integer_range": {"min_inclusive": 80, "max_exclusive": 120},
                "sampled_roll": "UnityEngine.Random.value",
                "comparison_threshold": "float32(float32(rangeInt) / 100f) * float32(float64(float32(float32(enemyAttack) * 0.25f)) / float64(root.floats[atk]))",
                "comparison_precision": "The target quarter-attack and rangeInt/100 factor are computed in float32; ccrect0 divides the target by the double atk ledger in float64, executes FCVT S0,D0 to round the quotient to float32, then multiplies the two float32 factors.",
                "quotient_conversion_instruction": {"address": "0x00BD15A4", "word": "0x1E624000", "instruction": "FCVT S0, D0"},
                "easy_preview_override": "active ftre2 replaces the sampled roll with 1 after the Unity random calls",
                "unity_rng_parity": "unverified",
            },
            "native_save_key_references": {
                "decoded_from": "UnityFramework StringLiteral usage handles resolved against global-metadata.dat and correlated with the hash-pinned root.ccrect0 ISIL body",
                "literal_reference_sites": {
                    name: sites for name, sites in EXPECTED_LITERAL_REFERENCE_SITES.items()
                },
                "people_balance_reward": {
                    "resource_id": 1,
                    "native_float_key": "people",
                    "localized_label": "庇護民眾",
                    "key_reference_in_ccrect0": "0x00BD1F54",
                    "id_dispatch": "0x00BD1FC8 loads the stored pair ID; 0x00BD1FCC compares it with 1",
                    "ledger_path": "root.floats at +0xC8; the ID-1 branch reads people and joins the shared add-and-write path",
                    "reward_amounts": "fightreward resource-ID-1 base amounts in fightreward_rows; each pair samples Random.Range(0f, 2f), multiplies, then truncates toward zero",
                    "scope_note": "This is the protected-people balance reward. It does not establish the separate population cap (dns.peoples) or outer-capacity value (root.ints[waimen]).",
                },
                "population_and_capacity_separation": {
                    "ccrect0_people_key_literal_references": len(observed_literal_sites.get("people", [])),
                    "ccrect0_population_key_literal_references": len(observed_literal_sites.get("peoples", [])),
                    "ccrect0_outer_capacity_key_literal_references": len(observed_literal_sites.get("waimen", [])),
                    "population_evidence": "native-population-capacity-analysis.json",
                    "population_formula_status": population_capacity["status"],
                    "population_formula_method": population_capacity["native_aggregate_path"]["method"],
                    "verified_boundary": "The separate dns.peoples table and root.ctoday ints[peoples] aggregate are independently hash-pinned. The fightreward ID-1 dispatch uses float key 'people'; the complete pinned ccrect0 literal inventory contains no 'peoples' key. Controlled original-app evidence for any indirect/runtime-only interaction remains unavailable.",
                },
                "outer_capacity": {
                    "native_int_key": "waimen",
                    "root_ints_field_offset": "0xA8",
                    "literal_reference_sites": ["0x00BD1340", "0x00BD13AC"],
                    "scope_note": "waimen is read from root.ints for the challenge/cooldown branch; it is not the people reward balance.",
                },
            },
            "defeat": {
                "candidate_gate": "root.checklive(person) and native _job in {-1, 1}",
                "population_scan": {
                    "enumerator_advance": "0x00BD189C BL 0xCD65B0",
                    "enumerator_end_branch": "0x00BD18A0 TBZ X0, 0x0, 0xBD1C38",
                    "checklive": "0x00BD1A18 BL root.checklive @ 0x00B727B0",
                    "role_filter": {
                        "role_minus_one": "0x00BD1A2C B.EQ 0xBD1A38 after ADDS W31, W8, 1",
                        "role_one": "0x00BD1A30 CMP W8, 0x1; 0x00BD1A34 skips to enumerator advance otherwise",
                        "included_native_job_codes": [-1, 1],
                    },
                    "enumerator_back_edges": [
                        {"address": address, "instruction": instruction}
                        for address, instruction in DEFEAT_SCAN_BACK_EDGES.items()
                    ],
                    "explicit_count_limit": False,
                    "interpretation": "The hash-pinned defeat scan advances the enumerator until MoveNext returns false and sends each nonterminal path back to the same advance. No 30-person counter exists in this defeat-processing loop; every checklive-eligible native role -1/1 person in its source collection is processed. This does not establish which actors a separate battle-animation coroutine uses or whether that coroutine applies another limit.",
                },
                "attack_update": "multiply native attack by the remaining fraction and truncate to signed Int32",
                "signed_attack_update": {
                    "remaining_fraction": "float32(1 - settlement_ratio)",
                    "sequence": [
                        "0x00BD1868 FSUB S8, S0, S9",
                        "0x00BD1A38 LDR S0, [X20 + 0xEC]",
                        "0x00BD1A40 FMUL S0, S8, S0",
                        "0x00BD1A44 FCVTZS W8, S0",
                        "0x00BD1A5C BL person.set_atk",
                        "0x00BD1A60 LDR W8, [X20 + 0xEC]",
                        "0x00BD1A64 CMP W8, 0",
                        "0x00BD1A68 B.GT skip nonpositive handling",
                    ],
                    "field": "person._atk @ +0xEC",
                    "conversion": "FCVTZS signed Int32, round toward zero",
                    "negative_values": "preserved by the write; no clamp-to-zero occurs before the nonpositive branch",
                    "nonpositive_gate": "reload person._atk; values <= 0 enter tag-12 protection or death",
                    "tag12_followup": "write _atk=1 before survivor event 102",
                    "death_followup": "write caller event 2, clear job, then call person.dead(-1)",
                    "person_dead_direct_attack_write": False,
                    "person_dead_scope": "The hash-pinned person.dead body contains no direct store to _atk +0xEC; indirect callee behavior is not globally excluded.",
                    "clamps_negative_to_zero": False,
                    "int32_conversion_edges": "AArch64 FPToFixed used by scalar FCVTZS truncates toward zero, saturates finite overflow to signed Int32 bounds, and maps NaN to 0; FPSR exception flags are not modeled.",
                    "verified_arm64_words": {
                        address: f"0x{word:08x}" for address, word in observed_attack_update_words.items()
                    },
                },
                "tag_12": "restore attack to 1 and write personal history event 102",
                "other_zero_attack": "clear native job, write event 2 history, and call person.dead(-1)",
                "death_cleanup": {
                    "entry": "person.dead(-1) after the caller writes event 2 and clears role -1 to 0",
                    "known_input_effects": ordered_death_effects,
                    "known_empty_apprentice_roster": "person.deadfly clears five equipment slots, returns owned gear to stock, and writes personal/sect event 20 after caller event 2",
                    "full_effects": "the local person.dead helper runs known gear, legacy, job, and relation paths and retains unresolved source data as unknown",
                },
            },
            "victory": {
                "target_flag": "flags[fighttar{targetIndex}] = true",
                "reward_draw": "each fightreward pair draws Random.Range(0f, 2f), multiplies the base amount, then truncates",
                "resource_ids": "0 money; 1 people; 2-9 grass0-grass7; 10-17 rock0-rock7",
                "success_history_event_1": {
                    "writer_call": "root.ccrect0 0x00BD2178 -> root.addhistorya(int[])",
                    "payload_schema": "[1, targetIndex, resourceId, rolledAmount, ...]",
                    "formatter_dispatch": {
                        "switch_load": "history.re 0x00AD1CF8",
                        "jump_table_entry_va": hex(NATIVE_HISTORY_DISPATCH_TABLE + 2),
                        "table_halfword": hex(event1_table_halfword),
                        "branch_base_va": hex(NATIVE_HISTORY_DISPATCH_BASE),
                        "branch_target_va": hex(event1_branch_target),
                    },
                    "localized_resource_candidates": {
                        "eventt10": history_resources["eventt10"],
                        "eventt11": history_resources["eventt11"],
                    },
                    "native_output_layout": {
                        "base_slots": [
                            "event0",
                            "native year.ToString()",
                            "event1",
                            "eventt10",
                            "name + targetIndex.ToString() resolved through the root string dictionary",
                            "eventt11",
                        ],
                        "reward_pair_loop": [
                            "append resource label from root.re(resourceId)",
                            f"append separator {event1_separator_literals['resource_amount_separator']['text']!r}",
                            "append rolledAmount.ToString()",
                            f"append suffix {event1_separator_literals['reward_pair_suffix']['text']!r}",
                            "concatenate and continue with the next resource/amount pair",
                        ],
                        "static_separator_literals": event1_separator_literals,
                        "complete_text_formula": "event0 + native year + event1 + eventt10 + name{targetIndex} + eventt11 + each (resourceLabel + 'X' + rolledAmount + ' ') in payload order",
                    },
                    "formatter_status": "event-1 dispatch, six base slots, reward pair order, and both StringLiteral separator values are verified against the hash-pinned UnityFramework and global-metadata.dat",
                },
                "zero_amount_write": {
                    "amount_truncation": "0x00BD1FB0 FCVTZS W8, S0",
                    "amount_pair_store": "0x00BD1FC4 STR W8, [X25, X27, LSL #2]",
                    "resource_id_dispatch": [
                        "0x00BD1FC8 LDR W8, [X25, W26, SXTW]",
                        "0x00BD1FCC CMP W8, 0x1",
                        "0x00BD1FD4 CBNZ W8, 0xBD20B8",
                    ],
                    "float_ledger_update": [
                        "0x00BD2138 BL 0xB3C18C (read current resource value)",
                        "0x00BD2164 BL 0xB3C234 (write updated resource value)",
                    ],
                    "verified_rule": "The truncated reward amount is stored before dispatch, and the dispatch conditions inspect the resource ID. The resource update path adds the amount and writes the float-ledger key without an amount-zero skip; an exact-zero reward therefore materializes an absent key with value 0.",
                },
                "fightreward_rows": [
                    {"target_index": row["slot"], "pairs": [row["values"][i:i + 2] for i in range(0, len(row["values"]), 2)]}
                    for row in rows
                ],
            },
        },
        "prototype_boundary": {
            "modeled_and_tested": [
                "saved six-step fightbar lifecycle, progress UI, and pending-fight reload",
                "static victory/defeat threshold and easy-preview branch",
                "reward pair sampling and resource ledger projection, including zero-amount key materialization",
                "victory event-1 target and full rolled reward payload capture, including zero-amount pairs",
                "role -1/1 defeat scan, tag-12 event-102 survival, and event-2 death path",
                "person.dead cascade for complete known inputs, including person.deadfly event 20 after combat event 2",
                "signed combat _atk FCVTZS result, Int32 overflow saturation, and negative-value retention through the nonpositive death path",
            ],
            "not_verified": [
                "Unity RNG state and cross-system call-order parity",
                "exact phase offset between a queued xun request and its processed mainloop0 update",
                "native chronicle page layout and whether any indirect/runtime-only interaction exists between fightreward ID 1 and the separately mapped ints[peoples] aggregate",
                "whether the separate battle-animation coroutine uses this entire defeat-scan population or applies an independent party-size limit; person.dead effects when apprentice, legacy, or relationship inputs are incomplete",
                "preview refresh timing and imported easy-preview state",
                "controlled original-app input/output comparison",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: wrote {OUTPUT.relative_to(PROJECT)}; root.txt={root_hash}; static-data={static_hash}")


if __name__ == "__main__":
    main()
