#!/usr/bin/env python3
"""Verify the native showfightteam roster gate and selection callback."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from decode_native_retarspeed_literals import resolve_literal_handle
from extract_static_game_data import add_target, adrp_target, macho_segments


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
EVIDENCE_PATH = ROOT / "research/evidence/native-combat-team-selection-analysis.json"
SETTLEMENT_EVIDENCE_PATH = ROOT / "research/evidence/native-combat-settlement-analysis.json"
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
FRAMEWORK_PATH = APP_DATA / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA_PATH = APP_DATA / "Data/Managed/Metadata/global-metadata.dat"
ROOT_CS_PATH = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
MYDICSTRING_CS_PATH = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicstring.cs"
MYDICINT_CS_PATH = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicint.cs"
EXPECTED_FRAMEWORK_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"
EXPECTED_TYPE_SOURCE_HASHES = {
    ROOT_CS_PATH: "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    MYDICSTRING_CS_PATH: "7c3968ff8af6dd874cdd60b6dcecfb83f8b60da344f68deb81e1948e6a2d912e",
    MYDICINT_CS_PATH: "a4e634940a922d008af6be45808ab5335312e18289358de65d0b63607c6b03b7",
}
SOURCES = {
    "root.txt": {
        "path": SOURCE_DIR / "root.txt",
        "sha256": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    },
    "root_NestedType___c__DisplayClass136_1.txt": {
        "path": SOURCE_DIR / "root_NestedType___c__DisplayClass136_1.txt",
        "sha256": "227a44f7164ff439a7252cd508433d62e0054f6c7eef9f4646e7d86503cdf83a",
    },
    "root_NestedType___c__DisplayClass136_0.txt": {
        "path": SOURCE_DIR / "root_NestedType___c__DisplayClass136_0.txt",
        "sha256": "0c963ac014793c0b90fa2c34953b831bd59c642ca572cf1318b52344d3a7ade0",
    },
    "root_NestedType___c__DisplayClass140_0.txt": {
        "path": SOURCE_DIR / "root_NestedType___c__DisplayClass140_0.txt",
        "sha256": "1d8fb6557511811eddddb16b1cd61f34ff101c7e411438c94c3da1688178f7a9",
    },
}


def pinned_source(name: str) -> tuple[str, str]:
    spec = SOURCES[name]
    data = spec["path"].read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != spec["sha256"]:
        raise SystemExit(f"{name}: expected SHA-256 {spec['sha256']}, got {digest}")
    return data.decode("utf-8"), digest


def method_section(source: str, signature: str) -> str:
    start = source.index(signature)
    end = source.find("\nMethod: ", start + len(signature))
    return source[start:] if end < 0 else source[start:end]


def require(section: str, instruction: str, label: str) -> None:
    if instruction not in section:
        raise SystemExit(f"missing {label}: {instruction}")


def pinned_literal(binary: bytes, metadata: bytes, segments, adrp_pc: int, register: int) -> dict:
    target = add_target(binary, adrp_pc + 4, register, adrp_target(binary, adrp_pc, register))
    literal = resolve_literal_handle(binary, metadata, target, segments)
    if literal is None:
        raise SystemExit(f"expected a string-literal usage at {target:#x}")
    return literal


def main() -> None:
    root_text, root_hash = pinned_source("root.txt")
    callback_text, callback_hash = pinned_source("root_NestedType___c__DisplayClass136_1.txt")
    footer_callback_text, footer_callback_hash = pinned_source("root_NestedType___c__DisplayClass136_0.txt")
    row_callback_text, row_callback_hash = pinned_source("root_NestedType___c__DisplayClass140_0.txt")
    binary = FRAMEWORK_PATH.read_bytes()
    metadata = METADATA_PATH.read_bytes()
    framework_hash = hashlib.sha256(binary).hexdigest()
    metadata_hash = hashlib.sha256(metadata).hexdigest()
    if framework_hash != EXPECTED_FRAMEWORK_SHA256:
        raise SystemExit(f"UnityFramework hash changed: {framework_hash}")
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise SystemExit(f"global-metadata hash changed: {metadata_hash}")
    segments = macho_segments(binary)
    leader_literal = pinned_literal(binary, metadata, segments, 0x00B7B594, 8)
    master_id_literal = pinned_literal(binary, metadata, segments, 0x00B7B0E8, 28)
    roster_page_literal = pinned_literal(binary, metadata, segments, 0x00BE8C14, 8)
    type_sources = {}
    type_text = {}
    for source_path, expected_hash in EXPECTED_TYPE_SOURCE_HASHES.items():
        source_data = source_path.read_bytes()
        source_hash = hashlib.sha256(source_data).hexdigest()
        if source_hash != expected_hash:
            raise SystemExit(f"{source_path.name}: expected SHA-256 {expected_hash}, got {source_hash}")
        type_sources[source_path.name] = source_hash
        type_text[source_path.name] = source_data.decode("utf-8")
    for declaration, source_name in [
        ("public mydicint ints; //Field offset: 0xA8", "root.cs"),
        ("public mydicstring helps; //Field offset: 0xB8", "root.cs"),
        ("public Dictionary<String, String> re; //Field offset: 0x10", "mydicstring.cs"),
        ("public Dictionary<String, Int64> re; //Field offset: 0x10", "mydicint.cs"),
    ]:
        if declaration not in type_text[source_name]:
            raise SystemExit(f"missing type declaration {declaration!r} in {source_name}")

    roster = method_section(root_text, "Method: System.Void showfightteam()")
    preview = method_section(root_text, "Method: System.Void showfightatk()")
    checklive = method_section(root_text, "Method: System.Boolean checklive(System.Int32 p0n)")
    main_page_heal_callback = method_section(root_text, "Method: System.Void <showcrect0>b__106_10()")
    callback = method_section(callback_text, "Method: System.Void <showfightteam>b__9()")
    route_callback = method_section(root_text, "Method: System.Void <showcrect0>b__106_8()")
    confirm_callback = method_section(footer_callback_text, "Method: System.Void <showfightteam>b__5()")
    heal_all_callback = method_section(footer_callback_text, "Method: System.Void <showfightteam>b__6()")
    heal_one_callback = method_section(callback_text, "Method: System.Void <showfightteam>b__8()")
    roster_heal_callback = method_section(row_callback_text, "Method: System.Void <show10fightteam>b__1()")

    for instruction, label in [
        ("0x00B7B584 LDR X8, [X8 + 0xB8]", "root.helps field read for the leader label"),
        ("0x00B7B588 LDR X0, [X8 + 0x18]", "mydicstring.re field read for the leader label"),
        ("0x00B7B594 ADRP X8, 0x12F2000", "leader label literal handle"),
        ("0x00B7B188 LDR X0, [X8 + 0xA8]", "root.ints field read for the sect-master ID"),
        ("0x00B7B190 LDR X1, [X28]", "job1 key passed to root.ints"),
        ("0x00B7B198 BL 0xB2B388", "mydicint.get_Item for the sect-master ID"),
    ]:
        require(roster, instruction, label)
    if (leader_literal["value"] != "leader" or master_id_literal["value"] != "job1"
            or roster_page_literal["value"] != "multpagenum"):
        raise SystemExit("native row label, sect-master key, or roster-page key string changed")

    preview_role_checks = [
        ("0x00B721EC LDR W8, [X28 + 0x90]", "combat preview reads native job"),
        ("0x00B721F0 ADDS W31, W8, 0x1", "combat preview accepts the -1 role branch"),
        ("0x00B721F4 B.EQ 0xB72200", "job -1 continues to combatant eligibility"),
        ("0x00B721F8 CMP W8, 0x1", "combat preview compares the sect-master role"),
        ("0x00B721FC B.NE 0xB720DC", "other native roles are skipped"),
        ("0x00B72278 BL 0xB7A388", "combat preview applies checklive after its role gate"),
        ("0x00B72280 LDR S0, [X28 + 0xEC]", "combat preview sums current attack"),
        ("0x00B72290 LDR S0, [X28 + 0x11C]", "combat preview sums maximum attack"),
    ]
    for instruction, label in preview_role_checks:
        require(preview, instruction, label)
    age_field_pattern = re.compile(r"\[(?:X|W)\d+ \+ 0x6C\]", re.IGNORECASE)
    preview_reads_age = bool(age_field_pattern.search(preview))
    checklive_reads_age = bool(age_field_pattern.search(checklive))
    if preview_reads_age or checklive_reads_age:
        raise SystemExit("native expected-force eligibility unexpectedly reads person age")

    roster_checks = [
        ("0x00B7AD54 BL 0xB7A388", "live eligibility call"),
        ("0x00B7AD58 TBZ X0, 0x0, 0xB7ABCC", "ineligible-member selected-set bypass"),
        ("0x00B7AD60 LDR W8, [X23 + 0x6C]", "person age field read"),
        ("0x00B7AD64 CMP W8, 0xF", "inclusive age-15 boundary"),
        ("0x00B7AD68 B.LT 0xB7ABCC", "underage roster rejection"),
        ("0x00B7AD6C LDR W8, [X23 + 0x90]", "native job field read"),
        ("0x00B7AD70 CBZ W8, 0xB7ADA4", "unassigned job branch"),
        ("0x00B7AD74 ADDS W31, W8, 0x1", "job-minus-one comparison"),
        ("0x00B7AD78 B.NE 0xB7ABCC", "other role rejection"),
        ("0x00B7AD9C BL 0xCEEA74", "selected native ID set insertion"),
    ]
    callback_checks = [
        ("0x00BE8E60 LDR W8, [X0 + 0x90]", "current native job read"),
        ("0x00BE8E64 CBZ W8, 0xBE8EC0", "job-zero toggle branch"),
        ("0x00BE8E68 MOVZ W1, 0x0", "job-zero write argument"),
        ("0x00BE8E70 BL 0xB3F40C", "person.set_job(0) call"),
        ("0x00BE8EC0 MOVN W1, 0x0", "job-minus-one write argument"),
        ("0x00BE8EC8 BL 0xB3F40C", "person.set_job(-1) call"),
    ]
    route_callback_checks = [
        ("0x00BE2508 B 0xB7A4D4", "showfightteam route callback tail-branch"),
    ]
    main_page_heal_callback_checks = [
        ("0x00BE2530 SUB X31, X31, 0xE0", "main combat-page heal callback entry"),
        ("Call root.healall, X0, X1", "main combat-page team-heal call"),
        ("Move X1, X20", "captured team selection passed as the heal set"),
    ]
    confirm_callback_checks = [
        ("Call GameObject.SetActive, X0, X1", "confirmation callback deactivates its captured panel object"),
        ("Call mydicint.set_Item, X0, X1, X2", "confirmation callback updates a native integer state"),
        ("0x00BE8C14 ADRP X8, 0x1286000", "confirmation callback loads the roster-page key literal"),
        ("0x00BE8C18 ADD X8, X8, 0x408", "confirmation callback resolves the roster-page key literal"),
        ("0x00BE8C20 MOVN X2, 0x0", "confirmation callback resets the roster-page marker to -1"),
        ("0x00BE8C28 BL 0xB3C924", "confirmation callback writes the roster-page marker"),
        ("Call root.showfightatk, X0", "confirmation callback enters fight setup"),
    ]
    heal_all_callback_checks = [
        ("Call root.healall, X0, X1", "team heal callback invokes root.healall"),
    ]
    heal_one_callback_checks = [
        ("Call root.heal, X0, X1", "individual heal callback invokes root.heal"),
    ]
    roster_heal_callback_checks = [
        ("0x00BE8FB0 BL 0xB7DB9C", "roster row invokes root.heal"),
        ("0x00BE8FCC B 0x19396FC", "roster row disables its captured heal control after treatment"),
    ]
    for instruction, label in roster_checks:
        require(roster, instruction, label)
    for instruction, label in callback_checks:
        require(callback, instruction, label)
    for instruction, label in route_callback_checks:
        require(route_callback, instruction, label)
    for instruction, label in main_page_heal_callback_checks:
        require(main_page_heal_callback, instruction, label)
    for instruction, label in confirm_callback_checks:
        require(confirm_callback, instruction, label)
    for instruction, label in heal_all_callback_checks:
        require(heal_all_callback, instruction, label)
    for instruction, label in heal_one_callback_checks:
        require(heal_one_callback, instruction, label)
    for instruction, label in roster_heal_callback_checks:
        require(roster_heal_callback, instruction, label)

    gate_start = roster.index("0x00B7AD58 TBZ X0, 0x0, 0xB7ABCC")
    gate_end = roster.index("0x00B7ADA0 B 0xB7ABCC", gate_start)
    preselection_gate_block = roster[gate_start:gate_end]
    if "BL 0xB3F40C" in preselection_gate_block:
        raise SystemExit("preselection gates unexpectedly write person._job")

    settlement_bytes = SETTLEMENT_EVIDENCE_PATH.read_bytes()
    settlement_hash = hashlib.sha256(settlement_bytes).hexdigest()
    settlement = json.loads(settlement_bytes)
    settlement_population = settlement["method"]["defeat"]["population_scan"]
    if (settlement["target"]["unityframework_sha256"] != framework_hash
            or settlement["target"]["metadata_sha256"] != metadata_hash
            or settlement["source_hashes"]["root.txt"] != root_hash):
        raise SystemExit("combat settlement evidence does not match this framework, metadata, and root.txt")
    if (settlement["method"]["settlement"] != "root.ccrect0 @ 0x00BD1224"
            or settlement_population["explicit_count_limit"] is not False
            or settlement_population["role_filter"]["included_native_job_codes"] != [-1, 1]):
        raise SystemExit("combat settlement population evidence changed or no longer proves the expected scope")

    report = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "framework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
            "metadata_sha256": metadata_hash,
        },
        "analysis_method": {
            "tool": "scripts/analyze_native_combat_team_selection.py",
            "source_sha256": {
                "root.txt": root_hash,
                "root_NestedType___c__DisplayClass136_1.txt": callback_hash,
                "root_NestedType___c__DisplayClass136_0.txt": footer_callback_hash,
                "root_NestedType___c__DisplayClass140_0.txt": row_callback_hash,
                **type_sources,
            },
            "verified_literal_handles": {
                "leader": leader_literal,
                "job1": master_id_literal,
                "multpagenum": roster_page_literal,
            },
            "native_runtime_comparison": False,
        },
        "settlement_cross_reference": {
            "evidence": str(SETTLEMENT_EVIDENCE_PATH.relative_to(ROOT)),
            "evidence_sha256": settlement_hash,
            "method": settlement["method"]["settlement"],
            "framework_sha256": framework_hash,
            "metadata_sha256": metadata_hash,
            "root_txt_sha256": root_hash,
            "defeat_scan_explicit_count_limit": settlement_population["explicit_count_limit"],
            "defeat_scan_native_job_codes": settlement_population["role_filter"]["included_native_job_codes"],
            "scope_boundary": "The ccrect0 defeat scan has no explicit 30-person counter; this does not establish the separate battle-animation coroutine actor set or any independent party-size limit.",
        },
        "roster": {
            "method": "root.showfightteam",
            "address": "0x00B7A4D4",
            "live_check_call": "0x00B7AD54 -> 0x00B7A388",
            "age_field_offset": "0x6C",
            "age_min_inclusive": 15,
            "job_field_offset": "0x90",
            "preselection_job_codes": [0, -1],
            "selected_job_code": -1,
            "selection_id_set_call": "0x00B7AD9C -> 0x00CEEA74",
            "preselection_gates": {
                "checklive_false_branch": "0x00B7AD58 -> 0x00B7ABCC",
                "under_age_15_branch": "0x00B7AD68 -> 0x00B7ABCC",
                "unsupported_role_branch": "0x00B7AD78 -> 0x00B7ABCC",
                "job_zero_branch": "0x00B7AD70 -> 0x00B7ADA4",
                "minus_one_add_call": "0x00B7AD9C -> 0x00CEEA74",
                "route_entry_gate_block_writes_job": False,
                "behavior": "Only checklive-eligible people aged at least 15 with native job -1 enter the route-local selected-ID set. A failed preselection gate leaves the saved native job unchanged; a later route entry can select that -1 role once the gate passes.",
            },
        },
        "manual_callback": {
            "method": "root.<showfightteam>b__9",
            "address": "0x00BE8E04",
            "job_zero_branch_writes": 0,
            "nonzero_branch_writes": 0,
            "job_minus_one_argument": "MOVN W1, 0x0",
            "set_job_call": "0x00B3F40C",
            "interpretation": "The generated callback writes native job -1 when the current job is 0, and writes 0 for any nonzero current job. This establishes the state transition, but not the callback's exact UI binding or the row visibility/interactability policy.",
        },
        "route_entry": {
            "callback": "root.<showcrect0>b__106_8",
            "address": "0x00BE24E8",
            "tail_branch": "0x00BE2508 -> 0x00B7A4D4",
            "destination": "root.showfightteam",
            "interpretation": "A generated callback in showcrect0 routes into showfightteam. A read-only capture of the running combat screen shows a separate 編隊 control; the exact control-to-callback binding has not been tested by clicking the original app.",
        },
        "main_combat_page": {
            "team_heal_callback": {
                "method": "root.<showcrect0>b__106_10",
                "address": "0x00BE2530",
                "target": "root.healall",
                "captured_argument": "System.Collections.Generic.HashSet<int> selected member IDs",
                "label_key": "healbt",
                "localized_label": "治癒全隊",
                "prototype_mapping": "The combat page exposes 治癒全隊 and forwards the persisted role--1 roster to the existing team-heal action.",
                "limitations": [
                    "The callback method and target are statically verified; the serialized combat-page control-to-delegate binding was not exercised.",
                    "A read-only screenshot showed the control label, but did not test its click behavior in the original app.",
                ],
            },
        },
        "sect_master_row": {
            "master_id": {
                "lookup": "root.ints.get_Item(\"job1\")",
                "receiver_field_offset": "0xA8",
                "literal_reference": "0x00B7B0E8",
                "native_getter": "mydicint.get_Item @ 0x00B2B388",
                "meaning": "The team UI reads the current sect-master person ID from job1.",
            },
            "leader_label": {
                "lookup": "root.helps.re[\"leader\"]",
                "receiver_field_offsets": {"root.helps": "0xB8", "mydicstring.re": "0x10"},
                "literal_reference": "0x00B7B594",
                "literal_index": leader_literal["literal_index"],
                "meaning": "The literal leader in showfightteam is a localized UI label lookup, not an observed root.ints selection key.",
            },
            "selection_boundary": "The special Unity row template has no root Button; its name and treatment controls are separate. The role-1 master passes the native showfightatk team-attack role filter when checklive succeeds, so the master is automatically counted in the expected-outcome preview. Separately, hash-pinned root.ccrect0 defeat settlement scans its enumerated source collection to exhaustion and has no explicit 30-person counter for checklive-eligible roles -1/1. That does not prove the separate battle-animation coroutine's actor set or whether it applies an independent limit.",
        },
        "native_preview_roles": {
            "method": "root.showfightatk",
            "address": "0x00B71F10",
            "job_field_offset": "0x90",
            "included_native_job_codes": [-1, 1],
            "role_filter": {
                "minus_one_branch": "0x00B721F0 ADDS W31, W8, 1; 0x00B721F4 B.EQ 0xB72200",
                "sect_master_branch": "0x00B721F8 CMP W8, 1; 0x00B721FC B.NE 0xB720DC",
                "other_roles": "skip before the checklive and attack accumulation block",
            },
            "live_check_call": "0x00B72278 -> root.checklive @ 0x00B7A388",
            "current_attack_field_offset": "0xEC",
            "maximum_attack_field_offset": "0x11C",
            "interpretation": "The expected-outcome attack preview includes role-1 and role--1 members if they pass checklive; it skips other native roles. Its complete method body and root.checklive contain no person-age field read, unlike the roster's age-15 preselection gate.",
            "age_gate": {
                "person_age_field_offset": "0x6C",
                "showfightatk_reads_age": preview_reads_age,
                "checklive_reads_age": checklive_reads_age,
                "evidence": "Both complete hash-pinned method bodies contain no person-age field read; the preview applies job-code and checklive gates before summing attack.",
                "interpretation": "The age-15 rule only gates route-local roster preselection. A saved role--1 person who remains checklive-eligible can still contribute to expected-force totals below age 15.",
            },
            "boundary": "This verifies preview totals only. It does not establish the battle coroutine's fighter collection, win/loss, damage, death, or rewards.",
        },
        "team_modal_callbacks": {
            "confirmation_and_fight_setup": {
                "method": "root.<showfightteam>b__5",
                "address": "0x00BE8B84",
                "verified_operations": [
                    "deactivates a captured GameObject",
                    "resets root.ints['multpagenum'] to -1",
                    "rebuilds/clears captured child content",
                    "starts a coroutine",
                    "calls root.showfightatk",
                ],
                "roster_page_reset": {
                    "key": "root.ints['multpagenum']",
                    "value": -1,
                    "literal": roster_page_literal,
                    "write_call": "0x00BE8C28 -> mydicint.set_Item",
                },
                "interpretation": "The callback closes the modal, resets the roster-page marker, starts root.ur, then calls showfightatk. Individual row callbacks persist role -1 / 0 on each person; this callback does not store a separate party ID list. The exact serialized control-to-callback association is not recovered.",
            },
            "heal_all": {
                "method": "root.<showfightteam>b__6",
                "address": "0x00BE8D18",
                "target": "root.healall",
                "captured_argument": "selected-member HashSet",
                "interpretation": "The callback forwards its captured selected-member set to the native team-heal method. The exact UI control binding is not recovered.",
            },
            "heal_one": {
                "method": "root.<showfightteam>b__8",
                "address": "0x00BE8DB4",
                "target": "root.heal",
                "interpretation": "A separate row callback invokes the native individual-heal method; its precise row visibility/interactability rule remains unresolved.",
            },
            "roster_row_heal": {
                "method": "root.<show10fightteam>b__1",
                "address": "0x00BE8F80",
                "target": "root.heal @ 0x00B7DB9C",
                "post_treatment": "Calls Selectable.set_interactable(false) on its captured heal control at 0x00BE8FCC.",
                "localization": "heal = 治療; helper text says the action consumes 還春丹 and restores force.",
                "prototype_mapping": "The modal renders an individual heal button for each person; the button disables after a successful treatment because the row becomes fully healed.",
                "limitations": [
                    "The generated row callback and target are statically verified; exact serialized prefab-to-delegate binding and original runtime click were not exercised.",
                    "Healing amount and stock use are sourced from the separate root.heal treatment analysis.",
                ],
            },
        },
        "prototype_mapping": {
            "persistent_selection_source": "person.nativeJob == -1",
            "manual_selection": "Writes nativeJob -1 / local job guard; deselection writes nativeJob 0 / local job cultivate.",
            "route_reentry": "Rebuilds selected IDs from checklive-eligible, age-15-plus -1 role members. Underage or otherwise checklive-ineligible saved -1 roles stay unchanged but are omitted from the active team; they are selected again after a later route entry when eligible.",
            "sect_master": "The native row reads the sect-master ID from root.ints['job1']; its separate 'leader' literal is resolved through root.helps.re. The native preview and ccrect0 defeat scan include role 1 after checklive, while the special row has no root Button. The prototype includes the current sect master automatically in preview and defeat processing when native role 1 and checklive hold; its membership in the separate animated battle coroutine remains unknown.",
            "age_gate_split": "Editable route selection requires checklive, age >= 15, and role -1; showfightatk and checklive have no person-age field read, so a live saved role -1 below age 15 can remain in expected-force totals even though it is omitted from the editable HashSet.",
        },
        "limitations": [
            "The route-local selected ID collection is a HashSet; manual row callbacks persist role -1 / 0 on each person, while the confirmation callback resets only the multpagenum roster-page key. No separate persistent party ID list was found in this path.",
            "The route callback reaches root.showfightteam, but the exact native control binding and original interaction were not exercised.",
            "The checklive, age, and role gates only establish membership in the route-local preselection set; they do not establish which rows are rendered, disabled, or clickable.",
            "The 'leader' key used in root.showfightteam is a root.helps localization lookup, not evidence of an ints['leader'] selection key. The role-1 master is confirmed in the expected-outcome preview and ccrect0 defeat scan; the battle-animation coroutine's exact actor collection and any independent party-size limit remain unresolved.",
            "Generated confirmation and team-heal callback semantics are statically verified, but their exact scene controls are not mapped to those delegates. The generated show10fightteam row callback directly calls root.heal and disables its captured heal control, although the original prefab-to-delegate binding was not exercised.",
            "The main-page root.<showcrect0>b__106_10 callback calls root.healall with its captured HashSet; the read-only visible page includes 治癒全隊, but the exact scene Button-to-callback binding remains untested.",
            "The expected-force preview's age-15 gate is absent. ccrect0's defeat scan has no explicit count cap, but the battle-animation coroutine's actor collection and any independent party-size limit remain unresolved.",
            "No controlled original-app runtime comparison was available.",
        ],
    }
    EVIDENCE_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"Verified native combat team selection evidence: {EVIDENCE_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
