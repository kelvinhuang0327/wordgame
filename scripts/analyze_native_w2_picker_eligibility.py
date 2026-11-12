#!/usr/bin/env python3
"""Pin the observed W2 picker branch separately from assigned-row gates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ISIL_DIR = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
ROOT_ISIL = ISIL_DIR / "root.txt"
PICKER_CLOSURE = ISIL_DIR / "root_NestedType___c__DisplayClass224_0.txt"
ASSIGNED_ROW_CLOSURE = ISIL_DIR / "root_NestedType___c__DisplayClass229_0.txt"
PERSON_LAYOUT = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
ROLE_PATHS = ROOT / "research/evidence/native-work-role-paths.json"
ROLE_MAPPING = ROOT / "research/evidence/native-w2-team-slot-mapping-analysis.json"
OUTPUT = ROOT / "research/evidence/native-w2-picker-eligibility-analysis.json"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "picker_closure_isil": "323de99e1a088ed114b6685227aebf7835edecd8c8949599f0e01415260a61fc",
    "assigned_row_closure_isil": "c0670498de79721911393e6c04c43c1774fc56cbff162e3da282d3feeb15a378",
}
EXPECTED_PERSON_LAYOUT_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def method_body(text: str, signature: str) -> str:
    start = text.find(signature)
    if start < 0:
        raise ValueError(f"missing expected ISIL method: {signature}")
    end = text.find("\nMethod:", start + len(signature))
    return text[start:] if end < 0 else text[start:end]


def require_fragments(text: str, fragments: tuple[str, ...], label: str) -> None:
    missing = [fragment for fragment in fragments if fragment not in text]
    if missing:
        raise ValueError(f"{label} ISIL evidence changed; missing: {missing}")


def main() -> None:
    paths = {
        "root_isil": ROOT_ISIL,
        "picker_closure_isil": PICKER_CLOSURE,
        "assigned_row_closure_isil": ASSIGNED_ROW_CLOSURE,
    }
    hashes = {name: sha256(path) for name, path in paths.items()}
    if hashes != EXPECTED_HASHES:
        raise ValueError(f"Cpp2IL ISIL hash mismatch: {hashes}")
    person_layout_hash = sha256(PERSON_LAYOUT)
    if person_layout_hash != EXPECTED_PERSON_LAYOUT_SHA256:
        raise ValueError(f"Cpp2IL person layout hash mismatch: {person_layout_hash}")
    person_layout = PERSON_LAYOUT.read_text(encoding="utf-8", errors="replace")
    for declaration in (
        "public int _age; //Field offset: 0x6C",
        "public int _job; //Field offset: 0x90",
        "public bool dojob1; //Field offset: 0x135",
    ):
        if declaration not in person_layout:
            raise ValueError(f"Cpp2IL person layout is missing {declaration!r}")

    role_paths = json.loads(ROLE_PATHS.read_text(encoding="utf-8"))
    role_mapping = json.loads(ROLE_MAPPING.read_text(encoding="utf-8"))
    if role_paths["target"]["unityframework_sha256"] != EXPECTED_UNITY_SHA256:
        raise ValueError("role-path evidence belongs to a different UnityFramework")
    if role_paths["target"]["global_metadata_sha256"] != EXPECTED_METADATA_SHA256:
        raise ValueError("role-path evidence belongs to different metadata")
    if role_paths["target"]["root_isil_sha256"] != hashes["root_isil"]:
        raise ValueError("role-path evidence does not bind the inspected root ISIL")
    if role_mapping["evidence_inputs"]["root_isil_sha256"] != hashes["root_isil"]:
        raise ValueError("W2 role-callback evidence does not bind the inspected root ISIL")
    expected_picker = "root.showchoosejob(System.Int32 num, System.Int32 sort = 0)"
    if role_mapping["captain_picker"]["managed_picker"] != expected_picker:
        raise ValueError("captain callback no longer routes to showchoosejob")
    if role_mapping["deputy_picker"]["managed_picker"] != expected_picker:
        raise ValueError("deputy callback no longer routes to showchoosejob")

    root_text = ROOT_ISIL.read_text(encoding="utf-8", errors="replace")
    picker = method_body(
        root_text,
        "Method: System.Void showchoosejob(System.Int32 num, System.Int32 sort = 0)",
    )
    assigned_rows = method_body(root_text, "Method: System.Void show10job(System.Int32 type0)")

    picker_fragments = (
        "0x00BB3D64 LDR W8, [X8 + 0x90]",
        "0x00BB3D68 CMP W8, 0x1",
        "0x00BB3D6C B.LT 0xBB3C38",
    )
    require_fragments(picker, picker_fragments, "showchoosejob")
    picker_loop_fragments = (
        "0x00BB3C38 LDR X1, [X19]",
        "0x00BB3D6C B.LT 0xBB3C38",
        "0x00BB3DE4 LDR W8, [X31 + 0x20]",
        "0x00BB3DF0 SUB X1, X29, 0x68",
        "0x00BB3DF8 BL 0xCC3B18",
        "0x00BB3DFC B 0xBB3C38",
    )
    require_fragments(picker, picker_loop_fragments, "showchoosejob loop")
    dojob1_fragments = (
        "0x00BB3C50 ADD X8, X0, 0x135",
        "0x00BB3C54 LDRH W9, [X8]",
        "0x00BB3C58 TBNZ X9, 0x0, 0xBB3C84",
        "0x00BB3C7C TBZ X9, 0x0, 0xBB3C94",
        "0x00BB3C80 B 0xBB3C98",
        "0x00BB3C90 TBNZ X9, 0x0, 0xBB3C98",
        "0x00BB3C94 BL 0xA85078",
        "0x00BB3C98 LDR X8, [X0 + 0xC0]",
        "0x00BB3CC8 LDR X22, [X24]",
        "0x00BB3CD0 ADD X8, X0, 0x135",
        "0x00BB3CD4 LDRH W9, [X8]",
        "0x00BB3CD8 TBNZ X9, 0x0, 0xBB3D04",
        "0x00BB3CFC TBZ X9, 0x0, 0xBB3D14",
        "0x00BB3D00 B 0xBB3D18",
        "0x00BB3D10 TBNZ X9, 0x0, 0xBB3D18",
        "0x00BB3D14 BL 0xA85078",
        "0x00BB3D18 LDR X8, [X0 + 0xC0]",
        "0x00BB3D78 ADD X8, X0, 0x135",
        "0x00BB3D7C LDRH W9, [X8]",
        "0x00BB3D80 TBNZ X9, 0x0, 0xBB3DAC",
        "0x00BB3DA4 TBZ X9, 0x0, 0xBB3DBC",
        "0x00BB3DA8 B 0xBB3DC0",
        "0x00BB3DB8 TBNZ X9, 0x0, 0xBB3DC0",
        "0x00BB3DBC BL 0xA85078",
        "0x00BB3DC0 LDR X8, [X0 + 0xC0]",
        "0x00BB3DF8 BL 0xCC3B18",
    )
    require_fragments(picker, dojob1_fragments, "showchoosejob dojob1 branch")

    assigned_row_fragments = (
        "0x00BB4E44 BL 0xB7A388",
        "0x00BB4E48 CBZ W0, 0xBB5B0C",
        "0x00BB4E50 CMP W8, 0x2",
        "0x00BB4E54 B.LT 0xBB4E64",
        "0x00BB4E58 LDR W8, [X22 + 0x90]",
        "0x00BB4E5C CMP W8, 0x1",
        "0x00BB4E60 B.EQ 0xBB5B0C",
        "0x00BB4E64 LDR W8, [X22 + 0x6C]",
        "0x00BB4E68 CMP W8, 0xF",
        "0x00BB4E6C B.LT 0xBB5B0C",
    )
    require_fragments(assigned_rows, assigned_row_fragments, "show10job")

    # This exact direct call is absent in the picker body. That does not rule
    # out eligibility work inside a helper reached by the picker.
    direct_checklive_calls = sum("BL 0xB7A388" in line for line in picker.splitlines())
    if direct_checklive_calls != 0:
        raise ValueError("showchoosejob gained a direct checklive call; reassess the picker gate")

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
            "picker_closure_isil_sha256": hashes["picker_closure_isil"],
            "assigned_row_closure_isil_sha256": hashes["assigned_row_closure_isil"],
            "person_layout_sha256": person_layout_hash,
            "native_work_role_paths": "research/evidence/native-work-role-paths.json",
            "w2_role_callback_analysis": "research/evidence/native-w2-team-slot-mapping-analysis.json",
        },
        "picker": {
            "managed_method": "root.showchoosejob(System.Int32 num, System.Int32 sort = 0)",
            "observed_person_field_offset": "0x90",
            "observed_comparison": "person._job < 1 branches to loop header 0x00BB3C38",
            "instruction_addresses": ["0x00BB3D64", "0x00BB3D68", "0x00BB3D6C"],
            "direct_checklive_calls_to_0xB7A388": 0,
            "minimum_job_value_for_processing": 1,
            "direct_filter_status": "PERSON_LOOKUP_MUST_SUCCEED_AND_PERSON_MUST_BE_NON_NULL; nativeJob >= 1 IS THE ONLY DIRECT PERSON-FIELD EXCLUSION IN THE RECOVERED ITERATION",
            "loop_control_flow": {
                "loop_header": "0x00BB3C38",
                "below_threshold_branch": "0x00BB3D6C -> 0x00BB3C38",
                "post_threshold_person_id_load": "0x00BB3DE4",
                "post_threshold_collection_call": "0x00BB3DF8 BL 0xCC3B18",
                "processed_path_returns_to_header": "0x00BB3DFC -> 0x00BB3C38",
            },
            "dojob1_branch": {
                "field": "person.dojob1",
                "offset": "0x135",
                "layout_sha256": person_layout_hash,
                "sites": [
                    {"true_branch": "0x00BB3C58 -> 0x00BB3C84", "false_branch": "0x00BB3C7C -> 0x00BB3C94", "common_continuation": "0x00BB3C98"},
                    {"true_branch": "0x00BB3CD8 -> 0x00BB3D04", "false_branch": "0x00BB3CFC -> 0x00BB3D14", "common_continuation": "0x00BB3D18"},
                    {"true_branch": "0x00BB3D80 -> 0x00BB3DAC", "false_branch": "0x00BB3DA4 -> 0x00BB3DBC", "common_continuation": "0x00BB3DC0"},
                ],
                "common_collection_call": "0x00BB3DF8",
                "interpretation": "All three recovered dojob1 splits rejoin their row-construction paths before the shared collection call; the field selects a row-construction path but is not a candidate exclusion in this loop.",
            },
            "w2_callers": {
                "captain": role_mapping["captain_picker"]["managed_callback"],
                "deputy": role_mapping["deputy_picker"]["managed_callback"],
                "shared_picker": expected_picker,
            },
            "interpretation": "The shared W2 captain/deputy chooser resolves a person entry, skips null entries, and sends person._job values below 1 directly to the loop header. Values at least 1 enter row construction and the shared collection call. The dojob1 field selects between two row-construction paths that rejoin before collection; it does not add another direct eligibility exclusion. Opaque helper behavior and controlled runtime row visibility remain unverified.",
        },
        "assigned_role_rows": {
            "managed_method": "root.show10job(System.Int32 type0)",
            "checklive_call": "root.checklive at 0x00BB4E44; false branches to 0x00BB5B0C",
            "role_one_gate": "When type0 >= 2, field +0x90 equal to 1 branches to 0x00BB5B0C.",
            "age_gate": "person._age at +0x6C is compared with 15; values below 15 branch to 0x00BB5B0C.",
            "age_field_layout": {
                "field": "person._age",
                "offset": "0x6C",
                "accessors_in_metadata": ["get_age", "set_age"],
                "layout_sha256": person_layout_hash,
            },
            "instruction_addresses": ["0x00BB4E44", "0x00BB4E48", "0x00BB4E50", "0x00BB4E54", "0x00BB4E58", "0x00BB4E5C", "0x00BB4E60", "0x00BB4E64", "0x00BB4E68", "0x00BB4E6C"],
            "scope": "This is the existing assigned-role row builder, not the showchoosejob candidate picker. Its gates must not be copied into the picker without additional call-path evidence.",
        },
        "confidence": "derived-static",
        "limitations": [
            "The direct person-field filter in the recovered showchoosejob iteration is person._job >= 1 after a successful non-null person lookup; indirect helper behavior and filters outside this iteration remain unresolved.",
            "showchoosejob has no direct call to root.checklive at 0xB7A388 in its pinned method body; this static result does not exclude indirect helper behavior or establish runtime row visibility.",
            "The assigned-row +0x6C comparison is confirmed as person._age from the hash-pinned Cpp2IL class layout. This gate is scoped to show10job; it is not evidence of the candidate picker's eligibility rule.",
            "Cpp2IL ISIL is hash-pinned static intermediate representation, not original source code or a controlled runtime trace.",
            "Original-app candidate visibility, selection interaction, and refresh timing remain unobserved.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"W2 picker and assigned-row gates verified; wrote {OUTPUT}")


if __name__ == "__main__":
    main()
