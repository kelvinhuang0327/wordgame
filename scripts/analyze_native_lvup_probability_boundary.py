#!/usr/bin/env python3
"""Pin person.lvup's probability, rejection tail, and death gate to ARM64 evidence."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
PERSON_LISTING = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_LISTING = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
OUTPUT = PROJECT / "research/evidence/native-lvup-probability-boundary-analysis.json"
EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
}
EXPECTED_INSTRUCTIONS = {
    0x00B42344: "BL 0x16E6848",
    0x00B42348: "MOVZ W8, 0x42C80000",
    0x00B42350: "FMUL S1, S0, S1",
    0x00B42354: "LDR S0, [X19 + 0x110]",
    0x00B4235C: "FCMP S1, S0",
    0x00B42360: "B.PL 0xB43728",
    0x00B42364: "FCMP S0, 0x0",
    0x00B42368: "B.LE 0xB43728",
    0x00B423A8: "STR W31, [X19 + 0x130]",
    0x00B423AC: "STR W31, [X19 + 0x138]",
    0x00B423B0: "STR W31, [X19 + 0x7C]",
    0x00B423B8: "STRB W8, [X19 + 0x10]",
    0x00B423CC: "STR W31, [X19 + 0x168]",
    0x00B43728: "CMP W8, 0x1",
    0x00B4372C: "B.NE 0xB43764",
    0x00B43760: "BL 0xB6A13C",
    0x00B43764: "MOVZ X0, 0x0",
    0x00B43768: "BL 0x16E6848",
    0x00B437A0: "CMP W21, 0x2",
    0x00B437B0: "CMP W8, 0x8",
    0x00B43800: "FMUL S0, S0, S1",
    0x00B43804: "LDR S1, [X19 + 0x114]",
    0x00B43808: "FCMP S0, S1",
    0x00B4380C: "B.MI 0xB43A10",
    0x00B43D90: "BL 0xB45484",
    0x00B43D98: "B 0xB4480C",
    0x00B439B0: "LDR W21, [X19 + 0xD8]",
    0x00B439B4: "LDR W8, [X19 + 0xE8]",
    0x00B439B8: "CMP W21, 0x1",
    0x00B439BC: "B.LE 0xB439D8",
    0x00B439C0: "CMP W8, 0x9",
    0x00B439C4: "B.GT 0xB43B34",
    0x00B439C8: "CMP W8, 0x2",
    0x00B439CC: "B.LT 0xB43B54",
    0x00B439D0: "MOVZ W8, 0x3",
    0x00B439D4: "B 0xB43B48",
    0x00B439D8: "CMP W8, 0x9",
    0x00B439DC: "B.GT 0xB43B3C",
    0x00B439E0: "CMP W8, 0x8",
    0x00B439E4: "B.LT 0xB43B54",
    0x00B439E8: "MOVZ W8, 0x9",
    0x00B439EC: "B 0xB43B48",
    0x00B43B34: "MOVZ W8, 0x3",
    0x00B43B38: "B 0xB43B40",
    0x00B43B3C: "MOVZ W8, 0x9",
    0x00B43B40: "MOVZ W9, 0x9",
    0x00B43B44: "STR W9, [X19 + 0xE8]",
    0x00B43B48: "STR W8, [X19 + 0xE8]",
    0x00B43B50: "STRB W8, [X19 + 0x10]",
    0x00B43B54: "MOVZ W0, 0x0",
    0x00B43B58: "STR W31, [X19 + 0xD4]",
    0x00B43B5C: "STR W31, [X19 + 0x138]",
    0x00B43B60: "STR W31, [X19 + 0x7C]",
    0x00B43B68: "STRB W8, [X19 + 0x10]",
    0x00B43B6C: "B 0xB4480C",
    0x00B44804: "STR W31, [X19 + 0xD4]",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    source_hashes = {
        "unityframework": sha256(UNITY),
        "person_isil": sha256(PERSON_LISTING),
        "root_isil": sha256(ROOT_LISTING),
    }
    for name, expected in EXPECTED_HASHES.items():
        if source_hashes[name] != expected:
            raise ValueError(f"source hash changed for {name}: {source_hashes[name]}")

    text = PERSON_LISTING.read_text(encoding="utf-8")
    header = "Method: System.Int32 lvup()"
    starts = [index for index, line in enumerate(text.splitlines()) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected one {header!r}, found {len(starts)}")
    lines = text.splitlines()
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines))
                if lines[index].startswith("Method: ")), len(lines))
    body = lines[start:end]
    instructions = {}
    for line in body:
        match = re.match(r"\s*0x([0-9A-Fa-f]+)\s+(.*)$", line)
        if match:
            instructions[int(match.group(1), 16)] = match.group(2)
    for address, expected in EXPECTED_INSTRUCTIONS.items():
        actual = instructions.get(address)
        if actual != expected:
            raise ValueError(f"instruction changed at {address:#x}: {actual!r} != {expected!r}")

    root_lines = ROOT_LISTING.read_text(encoding="utf-8").splitlines()
    root_header = "Method: System.Void lvupjob1(System.Int32 num)"
    root_starts = [index for index, line in enumerate(root_lines) if line == root_header]
    if len(root_starts) != 1:
        raise ValueError(f"expected one {root_header!r}, found {len(root_starts)}")
    root_start = root_starts[0]
    root_end = next((index for index in range(root_start + 1, len(root_lines))
                     if root_lines[index].startswith("Method: ")), len(root_lines))
    root_body = root_lines[root_start:root_end]
    root_random_calls = [line.strip() for line in root_body if re.search(r"\bRandom\.", line)]
    if root_random_calls:
        raise ValueError(f"root.lvupjob1 gained a direct Random call: {root_random_calls}")

    evidence = {
        "evidence_version": 1,
        "status": "PASS_HASH_PINNED_LVUP_FAILURE_DRAW_GATE_AND_COMMON_TAIL",
        "target": {"application": "/Applications/建立门派.app/Wrapper/ProductName.app", "version": "1.368", "build": "4", "architecture": "arm64"},
        "source_hashes": source_hashes,
        "method": "person.lvup()",
        "comparison": {
            "random_call": "0x00B42344 BL Random.get_value",
            "scale_100_literal": "0x00B42348 MOVZ W8, 0x42C80000",
            "scale_operation": "0x00B42350 FMUL S1, S0, S1",
            "cached_rate_field": "person._lvupsrate at +0x110, loaded at 0x00B42354",
            "compare": "0x00B4235C FCMP S1, S0",
            "failure_branch": "0x00B42360 B.PL 0xB43728",
            "rate_nonpositive_branch": "0x00B42364 FCMP S0, 0; 0x00B42368 B.LE 0xB43728",
            "semantics": "The ordinary success path requires Random.value * 100 < _lvupsrate and _lvupsrate > 0. Equality branches to failure.",
        },
        "rejection_path": {
            "job_branch": "0xB43728 CMP W8, 1; 0xB4372C B.NE 0xB43764; the job==1 path calls root.lvupjob1 at 0xB43760 and falls through to the same draw. Its hash-pinned ISIL body has no direct Random.* call.",
            "second_random_call": "0xB43764 MOVZ X0, 0; 0xB43768 BL Random.get_value. Both job paths reach this call after a rejected probability roll.",
            "death_gate": "The path checks realm/stage and compares Random.value * 100 against person._lvupdrate at +0x114 (0xB43808); B.MI at 0xB4380C enters the death handler.",
            "death_return": "The non-guest death handler calls person.dead(-1) at 0xB43D90 and branches to 0xB4480C at 0xB43D98, bypassing the rejected-rate common failure tail at 0xB439B4/0xB43B58.",
            "common_failure_tail": "Nonlethal failures and tag-12 survival rejoin 0xB439B4. _level_l > 1 with _level_s >= 2 normalizes stage to 3; _level_l <= 1 with _level_s >= 8 normalizes stage to 9. The tail clears _exp (+0xD4), _feel (+0x138), and _fu (+0x7C), then sets onchange (+0x10); it does not clear _dan or lvuptime.",
            "prototype_scope": "The prototype consumes the rejection-path sample, evaluates its mapped current death gate, mirrors the confirmed common failure tail, and preserves exp on the non-guest person.dead(-1) early return. Full native ordered history/relationship side effects remain partial.",
        },
        "success_prefix": {
            "reset_fields": "The accepted rate path clears _dan (+0x130), _feel (+0x138), and _fu (+0x7C), sets onchange (+0x10), and clears lvuptime (+0x168). The later ordinary success return clears _exp; the high-realm ascension return preserves it.",
        },
        "job_failure_handler": {
            "method": "root.lvupjob1(System.Int32 num)",
            "direct_random_calls": root_random_calls,
            "source_hash": source_hashes["root_isil"],
        },
        "prototype_regressions": [
            {
                "test": "native person.lvup fails on an equal 100 roll and applies mapped failure resets",
                "result": "PASS in focused run",
            },
            {
                "test": "native failed lvup consumes its post-roll sample and can trigger the current death gate",
                "result": "PASS in focused run",
            },
            {
                "test": "native failed lvup tag 12 survival rejoins the mapped stage and scalar reset tail",
                "result": "PASS in focused run",
            },
            {
                "test": "native failed lvup normalizes low native levels from stage 8 or higher to stage 9",
                "result": "PASS in focused run",
            },
            {
                "test": "native guest failed lvup death uses set_live and rejoins the common failure tail",
                "result": "PASS in focused run",
            },
            {
                "test": "native person.lvup stores tianti progress and gold gear with unconstrained constructor conditions",
                "result": "PASS in focused run",
            },
            {
                "test": "converts native people, roles, relations, equipment, books, legacies and maps losslessly where mapped",
                "result": "PASS in focused run",
            },
            {
                "test": "native _fu remains unknown when an older live-person record omits the optional field",
                "result": "PASS in focused run",
            },
            {
                "test": "native archive projects confirmed living-person scalars into a copied JSON row without requiring a death queue",
                "result": "PASS in focused run",
            },
            {
                "test": "native death rate follows danger/effect/tag/family terms and excludes sect effect for guests",
                "result": "PASS in focused run",
            },
        ],
        "focused_command": {
            "command": "node --test --test-reporter=dot --test-name-pattern='native person\\.lvup stores tianti|native person\\.lvup fails on an equal 100 roll|native failed lvup consumes its post-roll sample|native failed lvup tag 12 survival|native failed lvup normalizes low native levels|native guest failed lvup death|native death rate follows|converts native people, roles|native _fu remains unknown|native archive projects confirmed living-person scalars' test/game.test.mjs test/native-save-import.test.mjs test/native-archive-view.test.mjs",
            "result": "PASS: focused name-pattern checks completed with exit code 0",
        },
        "limitations": [
            "This pins the rejection draw, mapped failure scalar resets and stage normalization, and the non-guest exp early-return behavior; it does not complete all ordered death/history/combat side effects.",
            "No controlled original-app input/output replay was captured.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "output": str(OUTPUT.relative_to(PROJECT)),
                      "source_hashes": source_hashes}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
