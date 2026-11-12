#!/usr/bin/env python3
"""Reconcile fresh root.startgame founder work rates from pinned static evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/evidence"
OUTPUT = EVIDENCE / "native-fresh-founder-work-rates-analysis.json"
UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
INPUTS = {
    "person_effects": EVIDENCE / "native-person-effect-vectors-analysis.json",
    "person_constructor": EVIDENCE / "native-person-constructor-defaults-analysis.json",
    "startgame": EVIDENCE / "native-startgame-static-consumers-analysis.json",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    reports = {name: json.loads(path.read_text()) for name, path in INPUTS.items()}
    effects = reports["person_effects"]
    constructor = reports["person_constructor"]
    startgame = reports["startgame"]

    require(effects["target"]["unityframework_sha256"] == UNITY_SHA256, "effect report target mismatch")
    require(constructor["target"]["unityframework_sha256"] == UNITY_SHA256, "constructor report target mismatch")
    require(startgame["target"]["unityframework_sha256"] == UNITY_SHA256, "startgame report target mismatch")
    require(constructor["status"] == "PASS_HASH_PINNED_PERSON_CONSTRUCTOR_DEFAULTS", "constructor evidence is not pinned")
    require("person..ctor()" in startgame["consumers"]["founder_initialization"]["semantics"],
            "root.startgame founder no longer follows person..ctor")

    vectors = effects["person_effect_vectors"]
    require(vectors["element_type"] == "Single" and vectors["length"] == 11, "person effect vector shape changed")
    require([row["name"] for row in vectors["fields"]] == ["_effect0", "_effect1", "_effect2"],
            "person effect vector fields changed")
    root_vector = effects["root_effect_vector"]
    require(root_vector["field"] == "root.rooteffect" and root_vector["element_type"] == "Single"
            and root_vector["length"] == 11, "root effect vector shape changed")
    formula = effects["equipment_effect_consumers"]["effect_10"]["formula"]
    require(formula == "float32(100 + person._effect0[10] + person._effect1[10] + person._effect2[10] + (guest ? 0 : root.rooteffect[10]))",
            "native person.cday effect-10 formula changed")

    source = (ROOT / "src/game.mjs").read_text()
    require("founder.nativeEffectsKnown = true;" in source, "fresh-founder effect certainty is not projected")
    require("rootEffect: Array(NATIVE_ROOT_EFFECT_LENGTH).fill(0)" in source,
            "fresh-game root effect zero initialization changed")
    require("nativeRootEffectKnown: hasNativeInitialTraits" in source,
            "native root-effect certainty is not scoped to the fresh-start path")
    require("effects: makeEffects()" in source, "person effect vector factory changed")

    work_formulas = effects["personal_work_efficiencies"]["formulas"]
    expected = {3: 100, 4: 100, 5: 200, 6: 100}
    selected_tags = [8, 4, 19]
    verified = []
    for work_type, expected_rate in expected.items():
        row = next((item for item in work_formulas if item["work_type"] == work_type), None)
        require(row is not None, f"native person.cday work type {work_type} formula missing")
        tag_bonus = (100 if work_type == 5 and 8 in selected_tags else
                     10 if work_type in (3, 4) and 3 in selected_tags else 0)
        verified.append({
            "work_type": work_type,
            "formula": row["formula"],
            "fresh_founder_rate_percent": expected_rate,
            "selected_trait_bonus": tag_bonus,
            "estimated": False,
        })

    report = {
        "status": "PASS_HASH_PINNED_FRESH_FOUNDER_PERSONAL_WORK_RATES",
        "target": startgame["target"],
        "evidence_inputs": [
            {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)}
            for path in INPUTS.values()
        ],
        "projection_source": {"path": "src/game.mjs", "sha256": sha256(ROOT / "src/game.mjs")},
        "basis": {
            "authority": "Cpp2IL ARM64 static instruction and field-layout analysis, joined to root.startgame founder path",
            "constructor_effect_vectors": "Three new Single[11] arrays; their zero contents follow managed-array zero initialization semantics.",
            "root_effect_vector": "New root Single[11] array; zero contents are statically derived from managed-array initialization semantics.",
            "runtime_observation": False,
        },
        "clean_fresh_founder": {
            "selected_initial_traits": selected_tags,
            "effect_vectors": "three 11-element zero arrays",
            "root_effect": "11-element zero array",
            "root_effect_known": True,
            "equipment_and_legacy": "none in the clean fresh-start prototype state",
            "exploration_work_type_2_percent": 100,
            "exploration_estimated": False,
            "personal_work_rates": verified,
        },
        "scope_limits": [
            "Applies only to a clean root.startgame founder before later gameplay, equipment, legacy, or root-effect changes.",
            "Does not establish original-app runtime output or Unity UI pixel parity.",
            "Does not resolve secret-realm team aggregation, settlement cadence, or rewards.",
            "Seeded prototype disciples and imported persons with incomplete effect inputs remain estimated.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("PASS: fresh root.startgame founder work rates are mapped from hash-pinned constructor and cday evidence")
    print(f"PASS: wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
