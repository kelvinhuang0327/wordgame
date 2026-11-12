#!/usr/bin/env python3
"""Validate localized labels for native W3–W6 per-slot work targets."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references  # noqa: E402
from extract_static_game_data import METADATA, UNITY, file_offset_for_va, macho_segments, sign_extend, u32  # noqa: E402


ISIL_PATH = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LOCALIZATION_PATH = ROOT / "research/private/samples/resources.assets-40-af.json"
STATIC_PATH = ROOT / "research/evidence/recovered-static-game-data.json"
HANDLER_PATH = ROOT / "research/evidence/native-work-target-handler-analysis.json"
UNLOCK_PATH = ROOT / "research/evidence/native-work-target-unlock-analysis.json"
OUTPUT_PATH = ROOT / "research/evidence/native-work-target-catalog-analysis.json"

EXPECTED_HASHES = {
    "unity_framework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "static_data": "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    "target_unlock": "0dce5d380457a7989b92d13d96a02e7459c50a2379b2448f2b424e1e2c90b0bc",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_hash(name: str, path: Path) -> str:
    observed = sha256(path)
    expected = EXPECTED_HASHES[name]
    if observed != expected:
        raise ValueError(f"{name} hash mismatch: {observed} != {expected}")
    return observed


def static_rows(data: dict, table: str) -> list[list[object]]:
    rows = data["nested_tables"][table]["rows"]
    return [row["values"] for row in rows]


def conditional_branch(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> tuple[int, int]:
    """Decode an ARM64 B.cond target and condition code from the pinned image."""
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not an ARM64 B.cond instruction: {word:#010x}")
    immediate = sign_extend((word >> 5) & 0x7FFFF, 19)
    return pc + immediate * 4, word & 0xF


def main() -> None:
    hashes = {
        "unity_framework": check_hash("unity_framework", UNITY),
        "metadata": check_hash("metadata", METADATA),
        "root_isil": check_hash("root_isil", ISIL_PATH),
        "localization": check_hash("localization", LOCALIZATION_PATH),
        "static_data": check_hash("static_data", STATIC_PATH),
        # The handler analyzer records a fresh checked_at timestamp, so pin its
        # underlying semantic assertions below instead of hashing that report.
        "target_handler": sha256(HANDLER_PATH),
        "target_unlock": check_hash("target_unlock", UNLOCK_PATH),
    }

    localization = json.loads(LOCALIZATION_PATH.read_text(encoding="utf-8"))
    static_data = json.loads(STATIC_PATH.read_text(encoding="utf-8"))
    handler = json.loads(HANDLER_PATH.read_text(encoding="utf-8"))
    unlock = json.loads(UNLOCK_PATH.read_text(encoding="utf-8"))

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    root_isil = ISIL_PATH.read_text(encoding="utf-8", errors="replace")
    method = "System.Void changeworktar(System.Int32 num, System.Int32 tar)"
    instructions = parse_isil_method(root_isil, method)
    references = scan_literal_references(
        binary, metadata, segments, instructions
    )
    native_literals: dict[str, list[dict[str, object]]] = {}
    for reference in references:
        if reference["value"] in {"g", "r", "dan", "mlevel", "equip", "grass", "rock"}:
            native_literals.setdefault(reference["value"], []).append({
                "reference_instructions": reference["reference_instructions"],
                "literal_index": reference["literal_index"],
                "storage_address": reference["storage_address"],
            })
    for required in ("g", "r", "dan", "mlevel"):
        if required not in native_literals:
            raise ValueError(f"changeworktar no longer references the {required!r} localization prefix")

    instruction_by_pc = dict(instructions)
    # The W3 and W4 category branches select g and r respectively, then join
    # the shared target-name lookup. Pin the branch comparisons, destinations,
    # and prefix-reference sites instead of inferring from key shape alone.
    expected_category_flow = {
        0x00BB0A20: "CMP W8, 0x3",
        0x00BB0A24: "B.LE 0xBB0B24",
        0x00BB0A28: "CMP W8, 0x4",
        0x00BB0A2C: "B.EQ 0xBB0BA8",
        0x00BB0B24: "CMP W8, 0x2",
        0x00BB0B28: "B.EQ 0xBB0C90",
        0x00BB0B2C: "CMP W8, 0x3",
        0x00BB0B30: "B.NE 0xBB12B8",
        0x00BB0B9C: "ADRP X8, 0x12BC000",
        0x00BB0BA0: "ADD X8, X8, 0x1B0",
        0x00BB0C10: "ADRP X8, 0x12BF000",
        0x00BB0C14: "ADD X8, X8, 0x280",
    }
    for address, expected in expected_category_flow.items():
        observed = instruction_by_pc.get(address, "")
        if observed.lower() != expected.lower():
            raise ValueError(f"changeworktar target-label category flow changed at {address:#x}: {observed!r}")

    expected_conditional_branches = {
        0x00BB0A24: (0x00BB0B24, 0xD),  # B.LE: W3 and lower routes
        0x00BB0A2C: (0x00BB0BA8, 0x0),  # B.EQ: W4 route
        0x00BB0B28: (0x00BB0C90, 0x0),  # B.EQ: W2 route
        0x00BB0B30: (0x00BB12B8, 0x1),  # B.NE: leave the W3 route
    }
    observed_conditional_branches = {}
    for address, expected in expected_conditional_branches.items():
        observed = conditional_branch(binary, segments, address)
        if observed != expected:
            raise ValueError(f"raw ARM64 target category branch changed at {address:#x}: {observed!r} != {expected!r}")
        observed_conditional_branches[hex(address)] = {"target": hex(observed[0]), "condition_code": observed[1]}

    def require_literal_site(value: str, first: int, second: int) -> None:
        sites = {
            tuple(int(address, 16) for address in item["reference_instructions"])
            for item in native_literals[value]
        }
        if (first, second) not in sites:
            raise ValueError(f"changeworktar no longer loads {value!r} at {first:#x}/{second:#x}")

    require_literal_site("g", 0x00BB0B9C, 0x00BB0BA0)
    require_literal_site("r", 0x00BB0C10, 0x00BB0C14)

    worklock = static_rows(static_data, "worklock")
    worktime = static_rows(static_data, "worktime")
    dancost = static_rows(static_data, "dancost")
    equipcost = static_rows(static_data, "equipcost")

    catalogs = {}
    for work_type, prefix, cost_table in (
        (3, "g", None),
        (4, "r", None),
        (5, "dan", dancost),
        (6, "mlevel", equipcost),
    ):
        count = len(worklock[work_type])
        time_count = len(worktime[work_type])
        cost_count = len(cost_table) if cost_table is not None else None
        labels = []
        for index in range(count):
            key = f"{prefix}{index}"
            value = localization.get(key)
            if not isinstance(value, str) or not value:
                raise ValueError(f"missing localized {key}")
            labels.append({"index": index, "localization_key": key, "name": value})
        if count != time_count or (cost_count is not None and count != cost_count) or count != len(labels):
            raise ValueError(
                f"work{work_type} catalog/table length mismatch: "
                f"worklock={count}, worktime={time_count}, costs={cost_count}, labels={len(labels)}"
            )
        mapping_basis = [
            f"The shipped changeworktar category-{work_type} branch selects the {prefix!r} target-name prefix at a pinned native instruction site.",
            f"The localization contains {count} sequential {prefix}N labels, and the saved per-slot integer is read as the target-table index.",
            f"The recovered worklock[{work_type}] and worktime[{work_type}] tables both have {count} entries.",
        ]
        if cost_table is not None:
            mapping_basis.append(f"The matching {prefix} cost table also has {count} entries.")
        catalogs[str(work_type)] = {
            "name_prefix": prefix,
            "mapping_confidence": "derived",
            "mapping_basis": mapping_basis,
            "native_indices": list(range(count)),
            "localized_options": labels,
            "table_lengths": {
                f"worklock[{work_type}]": count,
                f"worktime[{work_type}]": time_count,
                **({"dancost": cost_count} if work_type == 5 else {}),
                **({"equipcost": cost_count} if work_type == 6 else {}),
            },
        }

    if worklock[5] != unlock["thresholds"]["pill_targets"]["values"]:
        raise ValueError("W5 static row conflicts with the independent unlock analysis")
    if worklock[6] != unlock["thresholds"]["equipment_tiers"]["values"]:
        raise ValueError("W6 static row conflicts with the independent unlock analysis")

    if not any(
        "per-slot integer" in fact and "target-data index" in fact
        for fact in handler["scope"]["confirmed"]
    ):
        raise ValueError("target handler evidence no longer establishes per-slot target indexing")

    result = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unity_framework_sha256": hashes["unity_framework"],
            "global_metadata_sha256": hashes["metadata"],
        },
        "question": "Which localized labels can be attached to the native W3–W6 target-table indices?",
        "evidence_inputs": {
            "root_isil_sha256": hashes["root_isil"],
            "localization_sha256": hashes["localization"],
            "recovered_static_data_sha256": hashes["static_data"],
            "target_handler_analysis_sha256": hashes["target_handler"],
            "target_unlock_analysis_sha256": hashes["target_unlock"],
        },
        "native_changeworktar_literals": native_literals,
        "target_catalogs": catalogs,
        "w3_w4": {
            "status": "derived",
            "category_prefixes": {"3": "g", "4": "r"},
            "label_reference_sites": {"3": ["0xbb0b9c", "0xbb0ba0"], "4": ["0xbb0c10", "0xbb0c14"]},
            "raw_branch_targets": observed_conditional_branches,
            "worklock_lengths": {"3": len(worklock[3]), "4": len(worklock[4])},
            "worktime_lengths": {"3": len(worktime[3]), "4": len(worktime[4])},
            "localized_option_counts": {"3": len(catalogs["3"]["localized_options"]), "4": len(catalogs["4"]["localized_options"])},
        },
        "prototype_behavior": {
            "work3": "Per-slot values 0–7 display localized g0–g7 herb names.",
            "work4": "Per-slot values 0–7 display localized r0–r7 ore names.",
            "work5": "Per-slot values 0–10 display localized dan0–dan10 labels.",
            "work6": "Per-slot values 0–7 display localized mlevel0–mlevel7 labels.",
            "out_of_range_imports": "Preserved as legacy values and excluded from new selectable options.",
        },
        "limitations": [
            "W3/W4 names are derived from the pinned category branches, target-name prefixes, localization keys, and matching worklock/worktime table lengths; controlled original-app menu output is unavailable.",
            "The W5/W6 name-to-index relationship is derived from target-index flow, native prefix use, matching localized key sequences, and matching native table lengths; controlled original-app menu output is unavailable.",
            "Exact per-slot menu order/visibility and role-gate presentation remain unresolved. The normalized retarspeed-to-cwtime speed-key linkage is verified; reward/output behavior beyond the covered branches and original-runtime parity remain incomplete.",
        ],
        "verification": {
            "status": "PASS",
            "analyzer": "npm run analyze:work-target-catalogs",
            "hash_pins_verified": {key: value for key, value in hashes.items() if key != "target_handler"},
            "target_handler_report_sha256": hashes["target_handler"],
            "changeworktar_instruction_count": len(instructions),
            "localized_option_counts": {key: len(value["localized_options"]) for key, value in catalogs.items()},
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        },
    }
    OUTPUT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["verification"], ensure_ascii=False))


if __name__ == "__main__":
    main()
