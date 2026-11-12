#!/usr/bin/env python3
"""Pin the W2 target-slot captain/deputy role-code mapping."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ISIL_DIR = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
ROOT_ISIL = ISIL_DIR / "root.txt"
CAPTAIN_CALLBACK = ISIL_DIR / "root_NestedType___c__DisplayClass216_0.txt"
DEPUTY_CALLBACK = ISIL_DIR / "root_NestedType___c__DisplayClass218_0.txt"
ROLE_PATHS = ROOT / "research/evidence/native-work-role-paths.json"
OUTPUT = ROOT / "research/evidence/native-w2-team-slot-mapping-analysis.json"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "captain_callback_isil": "e7e57bd90e62438c9fc160479c12a6df463a7edda50b3e82da261b55e0b38043",
    "deputy_callback_isil": "c14f8493a573b7cc27b889b17b206294a17dc4002c91bbed7660159570d1631a",
}
EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def require_fragment(text: str, fragment: str) -> None:
    if fragment not in text:
        raise ValueError(f"expected hash-pinned ISIL fragment is missing: {fragment}")


def method_body(text: str, signature: str) -> str:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"hash-pinned root ISIL method is missing: {signature}")
    end = text.find("\nMethod:", start + 1)
    return text[start:] if end < 0 else text[start:end]


def main() -> None:
    inputs = {
        "root_isil": ROOT_ISIL,
        "captain_callback_isil": CAPTAIN_CALLBACK,
        "deputy_callback_isil": DEPUTY_CALLBACK,
    }
    hashes = {name: sha256(path) for name, path in inputs.items()}
    if hashes != EXPECTED_HASHES:
        raise ValueError(f"Cpp2IL ISIL hash mismatch: {hashes}")

    root_text = ROOT_ISIL.read_text(encoding="utf-8", errors="replace")
    captain_text = CAPTAIN_CALLBACK.read_text(encoding="utf-8", errors="replace")
    deputy_text = DEPUTY_CALLBACK.read_text(encoding="utf-8", errors="replace")
    role_paths = json.loads(ROLE_PATHS.read_text(encoding="utf-8"))
    if role_paths["target"]["unityframework_sha256"] != EXPECTED_UNITY_SHA256:
        raise ValueError("role-path evidence belongs to a different UnityFramework")
    if role_paths["target"]["global_metadata_sha256"] != EXPECTED_METADATA_SHA256:
        raise ValueError("role-path evidence belongs to different metadata")
    if role_paths["target"]["root_isil_sha256"] != hashes["root_isil"]:
        raise ValueError("role-path evidence does not bind the inspected root ISIL")

    # showworktar's captain button passes num * 10 + tar into showchoosejob.
    for fragment in (
        "Method: System.Void <showworktar>b__0()",
        "0x00BEF58C LDP W9, W8, [X19 + 0x18]",
        "0x00BEF590 MOVZ W10, 0xA",
        "0x00BEF594 MADD W1, W9, W10, W8",
        "0x00BEF5A8 B 0xBB3770",
    ):
        require_fragment(captain_text, fragment)

    # shown00p's deputy button passes num * 100 + tar * 10 + p to showchoosejob.
    for fragment in (
        "Method: System.Void <shown00p>b__0()",
        "0x00BF0968 LDP W9, W8, [X19 + 0x1C]",
        "0x00BF096C LDR W10, [X19 + 0x18]",
        "0x00BF0970 MOVZ W11, 0x64",
        "0x00BF0974 MOVZ W12, 0xA",
        "0x00BF0978 MADD W8, W9, W12, W8",
        "0x00BF097C MADD W1, W10, W11, W8",
        "0x00BF0990 B 0xBB3770",
    ):
        require_fragment(deputy_text, fragment)

    role_builder_ranges = role_paths["method"]["range_dispatch"]
    if [(item["range"], item.get("builder")) for item in role_builder_ranges[:3]] != [
        ("2-9", "work{code}boss"),
        ("10-99", "work{workType}tar{target}boss"),
        ("100-999", "work{workType}tar{target}p{member}"),
    ]:
        raise ValueError("root.setjob role builders changed")
    if "Method: System.Void showworktar(System.Int32 num, System.Int32 tar)" not in root_text:
        raise ValueError("root.showworktar signature is missing")
    if "Method: System.Void shown00p(System.Int32 num, System.Int32 tar, System.Int32 p)" not in root_text:
        raise ValueError("root.shown00p signature is missing")

    dischoosejob = method_body(root_text, "System.Void dischoosejob(System.Int32 num, System.Int32 p0n)")
    disjob = method_body(root_text, "System.Void disjob(System.Int32 num)")
    dischoose_fragments = (
        "0x00BB62EC MOV X1, X21\n\t0x00BB62F0 BL 0xBB63C4",
        "0x00BB6348 LDR W1, [X8 + 0x90]",
        "0x00BB6354 BL 0xB9E28C",
        "0x00BB638C BL 0xB3F40C",
        "0x00BB639C BL 0xB9E28C",
        "0x00BB63A4 BL 0xBB60CC",
    )
    for fragment in dischoose_fragments:
        require_fragment(dischoosejob, fragment)
    if not (dischoosejob.index("0x00BB62F0 BL 0xBB63C4")
            < dischoosejob.index("0x00BB6354 BL 0xB9E28C")
            < dischoosejob.index("0x00BB638C BL 0xB3F40C")
            < dischoosejob.index("0x00BB639C BL 0xB9E28C")):
        raise ValueError("root.dischoosejob role-transition call order changed")
    for fragment in (
        "0x00BB67A0 LDR X3, [X9]",
        "0x00BB67B4 BL 0xCC027C",
        "0x00BB67C0 MOVZ W1, 0x0\n\t0x00BB67C4 MOVZ X2, 0x0\n\t0x00BB67C8 BL 0xB3F40C",
    ):
        require_fragment(disjob, fragment)

    result = {
        "evidence_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "global_metadata_sha256": EXPECTED_METADATA_SHA256,
        },
        "evidence_inputs": {
            "cpp2il_version": "2022.1.0-pre-release.21",
            "root_isil_sha256": hashes["root_isil"],
            "captain_callback_isil_sha256": hashes["captain_callback_isil"],
            "deputy_callback_isil_sha256": hashes["deputy_callback_isil"],
            "root_setjob_role_paths": "research/evidence/native-work-role-paths.json",
            "dischoosejob_isil_sha256": hashlib.sha256(dischoosejob.encode("utf-8")).hexdigest(),
            "disjob_isil_sha256": hashlib.sha256(disjob.encode("utf-8")).hexdigest(),
        },
        "captain_picker": {
            "managed_callback": "root.<showworktar>b__0()",
            "managed_picker": "root.showchoosejob(System.Int32 num, System.Int32 sort = 0)",
            "role_code_formula": "workType * 10 + rosterSlot",
            "w2_role_code_formula": "20 + rosterSlot",
            "destination": "root.setjob decodes 10-99 as work{workType}tar{rosterSlot}boss",
            "instruction_addresses": ["0x00BEF58C", "0x00BEF594", "0x00BEF5A8"],
        },
        "deputy_picker": {
            "managed_callback": "root.<shown00p>b__0()",
            "managed_picker": "root.showchoosejob(System.Int32 num, System.Int32 sort = 0)",
            "role_code_formula": "workType * 100 + rosterSlot * 10 + deputySlot",
            "w2_role_code_formula": "200 + rosterSlot * 10 + deputySlot",
            "destination": "root.setjob decodes 100-999 as work{workType}tar{rosterSlot}p{deputySlot}",
            "instruction_addresses": ["0x00BF0968", "0x00BF0978", "0x00BF097C", "0x00BF0990"],
        },
        "index_semantics": {
            "roster_slot": "The decimal target digit selects work2tar{slot}boss/p{deputySlot} role keys.",
            "exploration_option": "The selected option is stored separately in work2tar{slot}; it is not the role-code target digit.",
            "deputy_bound": "work2tar{slot}lv controls how many p slots retarspeed visits; departed members leave holes.",
        },
        "role_change_transaction": {
            "managed_methods": [
                "root.dischoosejob(System.Int32 num, System.Int32 p0n)",
                "root.disjob(System.Int32 num)",
                "root.setjob(System.Int32 num, System.Int32 p0n)",
            ],
            "observed_assignment_order": [
                "disjob(newRoleCode) clears the mapped occupant's person._job to 0 when the role key resolves to a person",
                "setjob(previousPerson._job, -1) clears the selected person's prior role key",
                "person.set_job(newRoleCode) updates the selected person's native role",
                "setjob(newRoleCode, personId) stores the selected person under the destination role key",
                "dischoosejob0 refreshes the chooser view",
            ],
            "clear_path": [
                "p0n == -1 skips selected-person mutation",
                "setjob(newRoleCode, -1) clears the destination role key",
                "dischoosejob0 refreshes the chooser view",
            ],
            "instruction_addresses": {
                "vacate_destination": "0x00BB62F0",
                "release_previous_role": "0x00BB6354",
                "set_selected_person_role": "0x00BB638C",
                "write_destination_role": "0x00BB639C",
                "refresh": "0x00BB63A4",
                "clear_vacated_person_role": "0x00BB67C8",
            },
        },
        "confidence": "derived-static",
        "limitations": [
            "The evidence establishes role-code routing and slot/option index separation, not every native picker eligibility rule or its runtime refresh timing.",
            "The role-change transaction is static control-flow evidence; stale IDs, indirect helper mutations, and runtime visual refresh behavior are not covered.",
            "Cpp2IL ISIL is hash-pinned static intermediate representation, not original source code.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"W2 captain/deputy role-slot mapping verified; wrote {OUTPUT}")


if __name__ == "__main__":
    main()
