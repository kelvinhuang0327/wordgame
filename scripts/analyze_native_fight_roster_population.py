#!/usr/bin/env python3
"""Verify native combat roster paging, row consumption, and per-call limit."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from analyze_native_combat_team_selection import (
    EXPECTED_FRAMEWORK_SHA256,
    EXPECTED_METADATA_SHA256,
    FRAMEWORK_PATH,
    METADATA_PATH,
)
from decode_native_retarspeed_literals import scan_literal_references
from extract_static_game_data import macho_segments


ROOT = Path(__file__).resolve().parents[1]
ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
OUTPUT = ROOT / "research/evidence/native-fight-roster-population-analysis.json"
SOURCES = {
    "root.txt": {
        "path": ISIL / "root.txt",
        "sha256": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    },
    "resizec6.txt": {
        "path": ISIL / "resizec6.txt",
        "sha256": "6a75cefedb0841058261942c1870fd34d0d226667661c77aa044c254b1e14368",
    },
    "Dictionary`2.txt": {
        "path": ROOT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt",
        "sha256": "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb",
    },
    "Enumerable.txt": {
        "path": ROOT / ".research-cache/cpp2il-isil/IsilDump/System.Core/System/Linq/Enumerable.txt",
        "sha256": "db73d7bc79049f8074eedfffc047f1ecd7c3ef5132da1761f0bd901d15551de0",
    },
    "root.cs": {
        "path": ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs",
        "sha256": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    },
    "Object.txt": {
        "path": ROOT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Object.txt",
        "sha256": "1de72e276fc504d77f4556ffc27f525095b5dcdbe270e890b40bf5b11720beb6",
    },
    "Transform.txt": {
        "path": ROOT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Transform.txt",
        "sha256": "81d9a4f3374450752309766a17fd60eb0fadffcccda76938afe338ddd9c29d35",
    },
}


def pinned_text(name: str) -> tuple[str, str]:
    spec = SOURCES[name]
    data = spec["path"].read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != spec["sha256"]:
        raise SystemExit(f"{name}: expected SHA-256 {spec['sha256']}, got {digest}")
    return data.decode("utf-8"), digest


def method_section(source: str, signature: str) -> str:
    matches = list(re.finditer(r"^Method: (.*)$", source, re.M))
    positions = [m.start() for m in matches if m.group(1) == signature]
    if len(positions) != 1:
        raise SystemExit(f"expected one method {signature!r}, found {len(positions)}")
    start = positions[0]
    end = source.find("\nMethod: ", start + 1)
    return source[start:] if end < 0 else source[start:end]


def require(section: str, instruction: str, label: str) -> None:
    if instruction not in section:
        raise SystemExit(f"missing {label}: {instruction}")


def instructions_for(section: str) -> list[tuple[int, str]]:
    instructions = []
    for line in section.splitlines():
        match = re.match(r"\s*0x([0-9A-Fa-f]+)\s+(.*)$", line)
        if match:
            instructions.append((int(match.group(1), 16), match.group(2)))
    return instructions


def main() -> None:
    root_text, root_hash = pinned_text("root.txt")
    resize_text, resize_hash = pinned_text("resizec6.txt")
    dictionary_text, dictionary_hash = pinned_text("Dictionary`2.txt")
    enumerable_text, enumerable_hash = pinned_text("Enumerable.txt")
    root_cs_text, root_cs_hash = pinned_text("root.cs")
    object_text, object_hash = pinned_text("Object.txt")
    transform_text, transform_hash = pinned_text("Transform.txt")
    team_page = method_section(root_text, "System.Void showfightteam()")
    set_teams = method_section(root_text, "System.Void setfightteams(UnityEngine.Transform t1, System.Collections.Generic.Dictionary`2<System.Int32, person> dd)")
    populate = method_section(root_text, "System.Void show10fightteam()")
    scroll = method_section(resize_text, "System.Void CheckForMoreContent()")
    dictionary_count = method_section(dictionary_text, "System.Int32 get_Count()")
    dictionary_remove = method_section(dictionary_text, "System.Boolean Remove(TKey key)")
    enumerable_first = method_section(
        enumerable_text,
        "TSource First(System.Collections.Generic.IEnumerable`1<TSource> source)",
    )
    object_destroy = method_section(object_text, "System.Void Destroy(UnityEngine.Object obj)")
    transform_set_parent = method_section(transform_text, "System.Void SetParent(UnityEngine.Transform p)")
    transform_detach_children = method_section(transform_text, "System.Void DetachChildren()")
    if "private Dictionary<Int32, person> teamlist; //Field offset: 0x1A8" not in root_cs_text:
        raise SystemExit("root.cs no longer maps field +0x1A8 to teamlist")
    if "private Transform teamlistpa; //Field offset: 0x1B0" not in root_cs_text:
        raise SystemExit("root.cs no longer maps field +0x1B0 to teamlistpa")

    framework = FRAMEWORK_PATH.read_bytes()
    metadata = METADATA_PATH.read_bytes()
    framework_hash = hashlib.sha256(framework).hexdigest()
    metadata_hash = hashlib.sha256(metadata).hexdigest()
    if framework_hash != EXPECTED_FRAMEWORK_SHA256:
        raise SystemExit(f"UnityFramework hash changed: {framework_hash}")
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise SystemExit(f"global-metadata hash changed: {metadata_hash}")
    segments = macho_segments(framework)

    def page_key_references(section: str) -> list[dict]:
        return [
            reference
            for reference in scan_literal_references(
                framework, metadata, segments, instructions_for(section)
            )
            if reference["name"] == "multpagenum"
        ]

    page_refs = page_key_references(team_page)
    page_ref_sites = sorted(tuple(reference["reference_instructions"]) for reference in page_refs)
    expected_page_ref_sites = [("0xb7a848", "0xb7a84c"), ("0xb7a8c0", "0xb7a8c4")]
    if page_ref_sites != expected_page_ref_sites:
        raise SystemExit(f"unexpected showfightteam multpagenum refs: {page_ref_sites}")
    if page_key_references(populate):
        raise SystemExit("show10fightteam now directly references multpagenum")
    if page_key_references(scroll):
        raise SystemExit("CheckForMoreContent now directly references multpagenum")
    direct_teardown_targets = {0x016F225C, 0x016F8E88}
    populate_calls = instructions_for(populate)
    scroll_calls = instructions_for(scroll)
    teardown_calls = [
        (hex(pc), instruction)
        for pc, instruction in populate_calls + scroll_calls
        if re.fullmatch(r"BL 0x[0-9A-Fa-f]+", instruction)
        and int(instruction.split()[-1], 16) in direct_teardown_targets
    ]
    if teardown_calls:
        raise SystemExit(f"unexpected direct row teardown calls in scroll path: {teardown_calls}")

    checks = {
        "initial_roster_setup": (team_page, "0x00B7C1B8 BL 0xB7C640", "showfightteam calls setfightteams"),
        "initial_roster_population": (set_teams, "0x00B7C750 BL 0xB7C76C", "setfightteams calls show10fightteam"),
        "counter_initialization": (populate, "0x00B7C988 MOVZ W28, 0x0", "zeroed local row counter"),
        "teamlist_count_check": (populate, "0x00B7C9B8 BL 0xCBFF0C", "teamlist count check inside the row loop"),
        "teamlist_first_entry": (populate, "0x00B7C9DC BL 0xC27F28", "Enumerable.First obtains the next teamlist pair"),
        "teamlist_current_entry_remove": (populate, "0x00B7D29C BL 0xCC3B18", "Dictionary.Remove consumes the processed pair"),
        "teamlist_reload_for_remove": (populate, "0x00B7D1FC LDR X21, [X19 + 0x1A8]", "reload root.teamlist before removal"),
        "loop_back_after_remove": (populate, "0x00B7D2A4 CBNZ X0, 0xB7C9AC", "continue with the remaining teamlist"),
        "batch_limit_compare": (populate, "0x00B7C9C0 CCMP W28, 0x1E, 0x0, GE", "counter compared with 30"),
        "batch_limit_exit": (populate, "0x00B7C9C4 B.GE 0xB7D2AC", "loop exits at the batch limit"),
        "counter_increment": (populate, "0x00B7D1F8 ADD W28, W28, 0x1", "row counter increment"),
        "initial_page_marker_value": (team_page, "0x00B7A8FC MOVZ W2, 0x1", "initial multpagenum value of 1"),
        "initial_page_marker_write": (team_page, "0x00B7A904 BL 0xB3C924", "mydicint.set_Item for initial page marker"),
        "new_row_instantiation": (populate, "0x00B7CB8C BL 0x16F1950", "instantiate a new roster row prefab"),
        "row_parent_transform": (populate, "0x00B7CC44 LDR X1, [X19 + 0x1B0]", "load shared teamlistpa parent"),
        "row_parenting": (populate, "0x00B7CC4C BL 0x16F8A64", "parent instantiated row under teamlistpa"),
        "dictionary_count_method": (dictionary_count, "0x00CBFF0C LDR W8, [X0 + 0x20]", "Dictionary.get_Count method target"),
        "dictionary_remove_method": (dictionary_remove, "0x00CC3B18 STP X28, X27, [X31 - 0x60]!", "Dictionary.Remove method target"),
        "enumerable_first_method": (enumerable_first, "0x00C27F28 STP X26, X25, [X31 - 0x50]!", "Enumerable.First method target"),
        "object_destroy_method": (object_destroy, "0x016F225C STP X22, X21, [X31 - 0x30]!", "Object.Destroy method target"),
        "transform_set_parent_method": (transform_set_parent, "0x016F8A64 STP X22, X21, [X31 - 0x30]!", "Transform.SetParent method target"),
        "transform_detach_children_method": (transform_detach_children, "0x016F8E88 STP X20, X19, [X31 - 0x20]!", "Transform.DetachChildren method target"),
        "scroll_end_test": (scroll, "0x00BE6384 BL 0xBE5D90", "IsScrolledToEnd predicate"),
        "scroll_repopulation_call": (scroll, "0x00BE63C8 B 0xB7C76C", "scroll-end path calls show10fightteam"),
    }
    for label, (section, instruction, description) in checks.items():
        require(section, instruction, description)

    report = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "framework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
        },
        "analysis_method": {
            "tool": "scripts/analyze_native_fight_roster_population.py",
            "evidence": "hash-pinned Cpp2IL ARM64 instruction dump",
            "source_sha256": {
                "root.txt": root_hash,
                "resizec6.txt": resize_hash,
                "Dictionary`2.txt": dictionary_hash,
                "Enumerable.txt": enumerable_hash,
                "root.cs": root_cs_hash,
                "Object.txt": object_hash,
                "Transform.txt": transform_hash,
            },
            "framework_sha256": framework_hash,
            "metadata_sha256": metadata_hash,
            "native_runtime_comparison": False,
        },
        "population": {
            "method": "root.show10fightteam",
            "address_range": ["0x00B7C76C", "0x00B7D3B0"],
            "counter_register": "W28",
            "counter_initialization": "0x00B7C988: MOVZ W28, 0",
            "teamlist_count": "0x00B7C9B8 calls Dictionary`2.get_Count at 0x00CBFF0C",
            "next_pair": "0x00B7C9DC calls Enumerable.First at 0x00C27F28 on root.teamlist",
            "consumed_key": "0x00B7D1FC reloads root.teamlist; 0x00B7D29C calls Dictionary`2.Remove at 0x00CC3B18 with the processed pair key",
            "continuation": "0x00B7D2A4 branches back to 0x00B7C9AC while root.teamlist remains non-null; the next loop checks its remaining count",
            "limit": 30,
            "limit_compare": "0x00B7C9C0: CCMP W28, 0x1E, 0, GE",
            "limit_exit": "0x00B7C9C4: B.GE 0xB7D2AC",
            "counter_increment": "0x00B7D1F8: ADD W28, W28, 1",
            "interpretation": "Each invocation processes up to 30 dictionary entries. It obtains the first pair, creates its row, removes that pair from root.teamlist, and loops while entries remain. A later scroll call therefore continues from the remaining dictionary entries.",
        },
        "entry_points": {
            "initial": "root.showfightteam at 0x00B7C1B8 calls root.setfightteams at 0x00B7C640, which calls root.show10fightteam at 0x00B7C76C",
            "scroll_end": "resizec6.CheckForMoreContent checks IsScrolledToEnd at 0x00BE6384 and branches to root.show10fightteam at 0x00BE63C8",
        },
        "page_marker_and_scroll_inference": {
            "key": "root.ints['multpagenum']",
            "initial_value": 1,
            "initial_write": "root.showfightteam loads the multpagenum literal at 0x00B7A8C0 and calls mydicint.set_Item at 0x00B7A904 with value 1",
            "page_key_reference_sites": [
                {
                    "method": "root.showfightteam",
                    "instructions": list(site),
                    "literal_storage_address": "0x1e6e408",
                    "literal_index": 11311,
                    "value": "multpagenum",
                }
                for site in page_ref_sites
            ],
            "consumers": {
                "root.show10fightteam": [],
                "resizec6.CheckForMoreContent": [],
            },
            "pagination_state": "Progress is carried by destructive consumption of root.teamlist entries, not by multpagenum.",
            "row_creation": {
                "instantiate": "0x00B7CB8C calls UnityEngine.Object.Instantiate",
                "parent_field": "root.teamlistpa at field offset 0x1B0, loaded at 0x00B7CC44",
                "set_parent": "0x00B7CC4C calls UnityEngine.Transform.SetParent",
                "first_entry": "0x00B7C9DC calls Enumerable.First on root.teamlist",
                "remove_processed_entry": "0x00B7D1FC reloads root.teamlist and 0x00B7D29C calls Dictionary.Remove for the processed key",
                "continue_with_remaining": "0x00B7D2A4 returns to the count check when root.teamlist remains non-null",
                "direct_teardown_calls": [],
            },
            "interpretation": "Each scroll-end callback re-enters the same no-argument method. Its local counter resets to zero, but each loop takes the first remaining teamlist entry and removes it after making a row. At 30 entries the method exits with unconsumed entries; a later call continues from them and parents newly instantiated rows under the same teamlistpa. The static control flow confirms continuation; the visible native scroll presentation has not been observed.",
            "runtime_scroll_observed": False,
        },
        "prototype_mapping": {
            "batch_size": 30,
            "scroll_behavior": "The replica renders up to 30 remaining roster rows per invocation and preserves prior rows when the scroll-end callback requests the next batch.",
            "evidence_boundary": "The row limit, First/Remove progression, repeated call path, prefab instantiation, and shared parent are statically verified. The original runtime scroll presentation has not been observed.",
        },
        "not_established": [
            "Original runtime scroll presentation and row visibility/interactability under controlled scrolling input.",
            "Whether 30 is a combat-party size limit; this is a per-invocation roster-processing bound only.",
            "The maximum roster size and exact row visibility/interactability behavior.",
            "Original runtime behavior under controlled scrolling input.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"Verified native fight roster population evidence: {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
