#!/usr/bin/env python3
"""Reconcile exact per-person W2-rate certainty with pinned cday evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/evidence"
OUTPUT = EVIDENCE / "native-w2-work2-certainty-analysis.json"
UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
INPUTS = {
    "person_effect_vectors": EVIDENCE / "native-person-effect-vectors-analysis.json",
    "fresh_founder_work_rates": EVIDENCE / "native-fresh-founder-work-rates-analysis.json",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    effects = json.loads(INPUTS["person_effect_vectors"].read_text())
    founder = json.loads(INPUTS["fresh_founder_work_rates"].read_text())
    require(effects["target"]["unityframework_sha256"] == UNITY_SHA256,
            "person-effect evidence target mismatch")
    require(founder["target"]["unityframework_sha256"] == UNITY_SHA256,
            "fresh-founder evidence target mismatch")
    require(founder["status"] == "PASS_HASH_PINNED_FRESH_FOUNDER_PERSONAL_WORK_RATES",
            "fresh-founder work-rate evidence is not pinned")

    work2 = effects["equipment_effect_consumers"]["effect_10"]
    expected_formula = (
        "float32(100 + person._effect0[10] + person._effect1[10] + "
        "person._effect2[10] + (guest ? 0 : root.rooteffect[10]))"
    )
    require(work2["formula"] == expected_formula, "native cday effect-10 formula changed")
    require(work2["destination"] == "person._work[2] @ +0x120, array element store +0x28",
            "native cday _work[2] destination changed")

    source = (ROOT / "src/game.mjs").read_text()
    require("nativeRootEffectKnown: hasNativeInitialTraits" in source,
            "root-effect certainty is not restricted to the native fresh-start path")
    require("person.nativeEffectsRefreshComplete = (book.status === 'applied' || book.status === 'preserved-from-creator')" in source
            and "&& book.complete !== false" in source
            and "equipment.complete === true" in source
            and "&& legacyComplete;" in source,
            "person effects are not gated by complete book/equipment/legacy refreshes")
    require("game?.nativeRootEffectKnown === true" in source,
            "non-guest W2 projection does not require proven root-effect values")
    require("estimated: !nativePersonEffectVectorsKnown(person) || !vectorsComplete || !rootEffectComplete"
            in source,
            "W2 estimated status does not match the complete cday inputs")
    require("person.nativeWorkProjectionEstimates = workProjectionEstimates" in source
            and "nativeWorkProjectionEstimated(person, 2)" in source,
            "saved _work[2] rate does not retain its own cday certainty")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_W2_PERSON_RATE_CERTAINTY",
        "target": effects["target"],
        "evidence_inputs": [
            {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)}
            for path in INPUTS.values()
        ],
        "projection_source": {
            "path": "src/game.mjs",
            "sha256": sha256(ROOT / "src/game.mjs"),
        },
        "native_formula": {
            "method": work2["method"],
            "destination": work2["destination"],
            "formula": work2["formula"],
            "certainty_basis": "The native method reads its three cached person effect vectors and, for non-guests, root.rooteffect[10].",
        },
        "prototype_certainty": {
            "person_vectors": "nativeEffectsRefreshComplete is true only after book, equipment, and legacy effect rebuilds all complete; it remains separate from nativeEffectsKnown, which controls the imported source snapshot and equipment de-duplication.",
            "root_vector": "nativeRootEffectKnown is true only for the hash-pinned fresh-start zero-filled root vector; imported/demo zero fallbacks are not treated as native values.",
            "guest_rule": "Guests exclude root.rooteffect[10], so they can have an exact rate when their person vectors are complete.",
            "equipment_cache": "When the three vectors are known, equipment is already included in _effect1 and is not separately required as a live record for the cday formula.",
            "saved_work_rate": "cday persists one estimated flag per work index, so an exact _work[2] calculation is not downgraded by unrelated partial cday outputs.",
        },
        "scenarios": {
            "clean_fresh_start_founder": {
                "work2_percent": founder["clean_fresh_founder"]["exploration_work_type_2_percent"],
                "estimated": founder["clean_fresh_founder"]["exploration_estimated"],
            },
            "fully_refreshed_guest": "Exact when book, equipment, and legacy vectors are complete.",
            "unknown_book_or_effect_source": "Estimated.",
            "non_guest_without_proven_root_vector": "Estimated, even when a finite zero fallback exists.",
        },
        "limitations": [
            "The formula and field layout are hash-pinned shipped ARM64 evidence; certainty gating is source-derived and covered by regression tests, not a new original-app runtime observation.",
            "Imported root.rooteffect reconstruction remains unresolved, so non-guest projections after cday stay estimated unless a native source is added.",
            "Unity RNG, secret-realm settlement cadence, rewards, and original-app UI output are outside this per-person rate result.",
        ],
        "original_app_runtime_comparison": "NOT RUN",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"PASS: wrote {OUTPUT.relative_to(ROOT)}")
    print("PASS: native _work[2] formula is hash-pinned and estimate flags follow known effect/root inputs")


if __name__ == "__main__":
    main()
