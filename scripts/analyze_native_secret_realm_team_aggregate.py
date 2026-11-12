#!/usr/bin/env python3
"""Validate the recovered secret-realm retarspeed role-score model."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"
RETARSPEED_EVIDENCE_ID = "ev_2b28319787809316de235636f2b4e8315743d023a2db7f4a5ef96d60b3412d65"

REA_EVIDENCE = PROJECT / "research/evidence/native-work-retarspeed-rea-evidence.json"
ROLE_PATHS = PROJECT / "research/evidence/native-work-role-paths.json"
CALLERS = PROJECT / "research/evidence/native-work-retarspeed-callers.json"
SPEED_GENERATION = PROJECT / "research/evidence/native-work-speed-generation.json"
OUTPUT = PROJECT / "research/evidence/native-secret-realm-team-aggregate-analysis.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"secret-realm team aggregate check failed: {message}")


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def main() -> None:
    require(UNITY.is_file() and METADATA.is_file(), "expected installed app artifacts are unavailable")
    unity_hash = sha256(UNITY)
    metadata_hash = sha256(METADATA)
    require(unity_hash == EXPECTED_UNITY_SHA256, "UnityFramework hash does not match the pinned build")
    require(metadata_hash == EXPECTED_METADATA_SHA256, "global metadata hash does not match the pinned build")

    rea = read_json(REA_EVIDENCE)
    record = next((item for item in rea.get("records", [])
                   if item.get("evidence_id") == RETARSPEED_EVIDENCE_ID), None)
    require(record is not None, "REA Ghidra retarspeed evidence record is missing")
    pseudocode = record.get("normalized_result")
    require(isinstance(pseudocode, str), "REA retarspeed pseudocode is missing")
    for anchor in (
        "iVar4 = 100;",
        "iVar4 = (int)fVar8;",
        "iVar4 = iVar4 + iVar2 + -100;",
        "+ 0x120",
        "+ 0x20",
    ):
        require(anchor in pseudocode, f"retarspeed pseudocode anchor is missing: {anchor}")

    role_paths = read_json(ROLE_PATHS)
    slot_iteration = role_paths.get("retarspeed_slot_iteration", {})
    lifecycle = role_paths.get("member_slot_lifecycle", {})
    require(slot_iteration.get("count_key") == "work{workType}tar{target}lv", "native member count key changed")
    require(slot_iteration.get("member_key") == "work{workType}tar{target}p{index}", "native member key changed")
    callbacks = lifecycle.get("slot_add_callbacks", [])
    require(len(callbacks) == 2 and all(
        callback.get("slot_limit_check", {}).get("maximum") == 10 for callback in callbacks
    ), "both covered native add callbacks must retain the ten-slot limit")
    require(lifecycle.get("slot_departure", {}).get("old_role_value_set_to") == -1,
            "native departure must clear the old slot to -1")

    callers = read_json(CALLERS)
    caller_conclusion = callers.get("conclusion", {})
    require(caller_conclusion.get("direct_calls_from_confirmed_work_update_bodies") == 0,
            "unexpected direct retarspeed edge was found in covered work-update bodies")
    update_names = {item.get("method") for item in callers.get("work_update_body_checks", [])}
    require("root.cwtime" in update_names, "cwtime direct-call coverage is missing")

    speed_generation = read_json(SPEED_GENERATION)
    require(speed_generation.get("flashworknum", {}).get("rate_key") == "work{num}tar{slot}speed",
            "flashworknum per-slot rate key changed")
    require(speed_generation.get("cwtime", {}).get("speed_key") == "work{type}tar{slot}speed",
            "cwtime per-slot rate key changed")
    require(speed_generation.get("cwtime", {}).get("slot_count_key") == "work{type}1lv",
            "cwtime per-type slot count key is missing")

    input_paths = (UNITY, METADATA, REA_EVIDENCE, ROLE_PATHS, CALLERS, SPEED_GENERATION)
    result = {
        "evidence_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": unity_hash,
            "metadata_sha256": metadata_hash,
        },
        "method": {
            "managed_signature": "System.Int32 root.retarspeed(System.Int32 num, System.Int32 tar)",
            "entry_address": "0x00BAFACC",
            "rea_evidence_id": RETARSPEED_EVIDENCE_ID,
            "work_type": 2,
            "base_role_key": "work2boss",
            "target_captain_key": "work2tar{target}boss",
            "deputy_count_key": "work2tar{target}lv",
            "deputy_slot_key": "work2tar{target}p{index}",
            "formula": "base = trunc(peak._work[2]) if work2boss is assigned, otherwise 100; score = base + sum(trunc(member._work[2]) - 100) for the target captain and each assigned deputy slot",
            "conversion": "Each _work[2] float is converted to Int32 toward zero before its delta is added.",
            "role_score_recovered": True,
            "cwtime_settlement_link": "static-shared-speed-key",
            "cwtime_speed_key": speed_generation["cwtime"]["speed_key"],
            "cwtime_slot_count_key": speed_generation["cwtime"]["slot_count_key"],
        },
        "slot_lifecycle": {
            "maximum_deputy_slots": 10,
            "append_policy": "append at current lv; do not compact or reuse a hole",
            "departure_sentinel": -1,
            "retarspeed_iteration": "visit p0 through p(lv-1), skipping sentinel slots",
            "evidence": "research/evidence/native-work-role-paths.json",
        },
        "settlement_link_check": {
            "covered_update_bodies": sorted(update_names),
            "direct_retarspeed_calls_from_covered_update_bodies": 0,
            "conclusion": "There is no direct retarspeed call in the covered cwtime update body, but the static data path is established: flashworknum stores retarspeed(type, slot) / 100 in work{type}tar{slot}speed, and cwtime reads that same per-slot key. cwtime iterates the saved work{type}1lv slot count. Runtime refresh timing and native parity remain open.",
        },
        "source_sha256": {
            str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): sha256(path)
            for path in input_paths
        },
        "limitations": [
            "REA pseudocode is derived Ghidra output, not original source code.",
            "The per-person _work[2] input remains estimated when effect vectors or equipment condition data are absent.",
            "The shared-key linkage is static evidence; original-runtime refresh timing, Unity timing, RNG state and controlled I/O parity remain unresolved.",
            "Native worktime units, elapsed time per update, Unity RNG state and controlled original-app I/O remain unresolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
