#!/usr/bin/env python3
"""Pin root.creatperson's levelp reset, candidate order, and weighted lookup."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from analyze_native_person_name_generation import disassembly_instructions, method_body  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_UNITY_SHA256,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
    u32,
)

ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
LIST_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
LIST_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/mscorlib/System/Collections/Generic/List`1.cs"
IMPLEMENTATION = PROJECT / "src/game.mjs"
OUTPUT = PROJECT / "research/evidence/native-linggen-selection-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-linggen-selection-disassembly.txt"

EXPECTED_HASHES = {
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root.cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "List`1.txt": "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d",
}

ROOT_CLEAR = {
    0xB55C44: "LDR X23, [X21 + 0x130]",
    0xB55C48: "CBZ X23, 0xB561B0",
    0xB55C50: "LDR W9, [X23 + 0x1C]",
    0xB55C54: "ADD W9, W9, 0x1",
    0xB55C58: "STR W9, [X23 + 0x1C]",
    0xB55C68: "BL 0xA5564C",
    0xB55C6C: "CBZ W0, 0xB55C9C",
    0xB55C70: "LDR W2, [X23 + 0x18]",
    0xB55C74: "STR W31, [X23 + 0x18]",
    0xB55C78: "CMP W2, 0x1",
    0xB55C84: "B.LT 0xB55CA8",
    0xB55C88: "LDR X0, [X23 + 0x10]",
    0xB55C8C: "MOVZ W1, 0x0",
    0xB55C90: "MOVZ X3, 0x0",
    0xB55C94: "BL 0xF854E4",
    0xB55C9C: "STR W31, [X23 + 0x18]",
    0xB55CA8: "LDR X0, [X21 + 0x130]",
}

LIST_CLEAR = {
    0xD02894: "LDR W8, [X0 + 0x1C]",
    0xD02898: "ADD W8, W8, 0x1",
    0xD0289C: "STR W8, [X0 + 0x1C]",
    0xD028AC: "BL 0xA5564C",
    0xD028B0: "CBZ W0, 0xD028DC",
    0xD028B4: "LDR W2, [X19 + 0x18]",
    0xD028B8: "STR W31, [X19 + 0x18]",
    0xD028BC: "CMP W2, 0x1",
    0xD028C0: "B.LT 0xD028E0",
    0xD028C4: "LDR X0, [X19 + 0x10]",
    0xD028C8: "MOVZ W1, 0x0",
    0xD028CC: "MOVZ X3, 0x0",
    0xD028D8: "B 0xF854E4",
    0xD028DC: "STR W31, [X19 + 0x18]",
    0xD028E8: "RET",
}

EXPECTED_ROOT_CLEAR_WORDS = {
    0xB55C44: 0xF9409AB7, 0xB55C48: 0xB4002B57, 0xB55C50: 0xB9401EE9,
    0xB55C54: 0x11000529, 0xB55C58: 0xB9001EE9, 0xB55C68: 0x97FBFE79,
    0xB55C6C: 0x34000180, 0xB55C70: 0xB9401AE2, 0xB55C74: 0xB9001AFF,
    0xB55C78: 0x7100045F, 0xB55C84: 0x5400012B, 0xB55C88: 0xF9400AE0,
    0xB55C8C: 0x52800001, 0xB55C90: 0xD2800003, 0xB55C94: 0x9410BE14,
    0xB55C9C: 0xB9001AFF, 0xB55CA8: 0xF9409AA0,
}

EXPECTED_LIST_CLEAR_WORDS = {
    0xD02894: 0xB9401C08, 0xD02898: 0x11000508, 0xD0289C: 0xB9001C08,
    0xD028AC: 0x97F54B68, 0xD028B0: 0x34000160, 0xD028B4: 0xB9401A62,
    0xD028B8: 0xB9001A7F, 0xD028BC: 0x7100045F, 0xD028C0: 0x5400010B,
    0xD028C4: 0xF9400A60, 0xD028C8: 0x52800001, 0xD028CC: 0xD2800003,
    0xD028D8: 0x140A0B03, 0xD028DC: 0xB9001A7F, 0xD028E8: 0xD65F03C0,
}

LEVEL_ADD_CALLS = [
    0xB55CBC, 0xB55CE0, 0xB55D00, 0xB55D40, 0xB55DB4,
    0xB55DD0, 0xB55DF4, 0xB55E1C, 0xB55E38, 0xB55E5C,
    0xB55E7C, 0xB55EA0, 0xB55EC0, 0xB55EE4, 0xB55F04,
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def evidence_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT))
    except ValueError:
        return str(path)


def verify_instructions(actual: dict[int, str], expected: dict[int, str], label: str) -> None:
    for address, text in expected.items():
        found = actual.get(address)
        if found != text:
            raise ValueError(f"{label} instruction changed at 0x{address:X}: {found!r} != {text!r}")


def raw_words(binary: bytes, segments: list[tuple[int, int, int, str]], expected: dict[int, str]) -> dict[str, str]:
    return {f"0x{address:08X}": f"0x{u32(binary, file_offset_for_va(segments, address, 4)):08X}"
            for address in expected}


def verify_raw_words(binary: bytes, segments: list[tuple[int, int, int, str]], expected: dict[int, int], label: str) -> None:
    for address, expected_word in expected.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        if actual != expected_word:
            raise ValueError(f"{label} raw ARM64 word changed at 0x{address:X}: {actual:#010x} != {expected_word:#010x}")


def main() -> None:
    source_paths = {
        "UnityFramework": UNITY,
        "root.txt": ROOT_DUMP,
        "root.cs": ROOT_FIELDS,
        "List`1.txt": LIST_DUMP,
        "List`1.cs": LIST_FIELDS,
        "game.mjs": IMPLEMENTATION,
    }
    sources = {name: path.read_bytes() for name, path in source_paths.items()}
    hashes = {name: sha256(data) for name, data in sources.items()}
    if hashes["UnityFramework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework SHA-256 differs from the pinned app build")
    for name, expected_hash in EXPECTED_HASHES.items():
        if hashes[name] != expected_hash:
            raise ValueError(f"{name} SHA-256 changed: {hashes[name]} != {expected_hash}")

    root_fields = sources["root.cs"].decode("utf-8")
    if not re.search(r"private List<Int32> levelp; //Field offset: 0x130\b", root_fields):
        raise ValueError("root.levelp type or field offset changed")

    root_text = sources["root.txt"].decode("utf-8")
    list_text = sources["List`1.txt"].decode("utf-8")
    creator_body = method_body(root_text, "person creatperson(System.Int32 type, System.Int32 level)")
    clear_body = method_body(list_text, "System.Void Clear()")
    creator_ins = disassembly_instructions(creator_body)
    clear_ins = disassembly_instructions(clear_body)
    verify_instructions(creator_ins, ROOT_CLEAR, "root.creatperson levelp clear")
    verify_instructions(clear_ins, LIST_CLEAR, "List<T>.Clear reference implementation")

    binary = sources["UnityFramework"]
    segments = macho_segments(binary)
    verify_raw_words(binary, segments, EXPECTED_ROOT_CLEAR_WORDS, "root.levelp clear")
    verify_raw_words(binary, segments, EXPECTED_LIST_CLEAR_WORDS, "List<T>.Clear reference")
    if branch_target(binary, segments, 0xB55C68) != 0xA5564C:
        raise ValueError("root.levelp clear helper call target changed")
    if branch_target(binary, segments, 0xB55C94) != 0xF854E4:
        raise ValueError("root.levelp backing-array clear target changed")
    if branch_target(binary, segments, 0xD028AC) != 0xA5564C:
        raise ValueError("List<T>.Clear reference helper target changed")

    creator_adds = [address for address, text in sorted(creator_ins.items()) if text == "BL 0xB29F14"]
    if creator_adds != LEVEL_ADD_CALLS:
        raise ValueError(f"levelp candidate List<T>.Add call sequence changed: {creator_adds!r}")
    add_targets = {f"0x{address:08X}": f"0x{branch_target(binary, segments, address):08X}"
                   for address in LEVEL_ADD_CALLS}
    if any(int(target, 16) != 0xB29F14 for target in add_targets.values()):
        raise ValueError("a levelp candidate Add call target changed")
    if branch_target(binary, segments, 0xB56054) != 0xD0192C:
        raise ValueError("root.creatperson levelp indexed lookup target changed")
    if "Method: T get_Item(System.Int32 index)" not in list_text or "0x00D0192C" not in list_text:
        raise ValueError("0xD0192C no longer maps to List<T>.get_Item")

    implementation = sources["game.mjs"].decode("utf-8")
    helper_start = implementation.index("export function generateNativeLinggenId(")
    helper_end = implementation.index("\n}", helper_start) + 2
    helper = implementation[helper_start:helper_end]
    if "const levelOrder = [level];" not in helper or "for (let distance = 1; distance <= 7; distance += 1)" not in helper:
        raise ValueError("prototype no longer builds the per-call level-order vector")
    if "level + distance <= 7" not in helper or "level - distance >= 0" not in helper:
        raise ValueError("prototype level-order bounds changed")
    if "const weights = [39, 20, 20, 7, 7, 3, 3, 1];" not in helper or "if (roll < cumulative)" not in helper:
        raise ValueError("prototype weighted threshold behavior changed")

    clear_words = raw_words(binary, segments, ROOT_CLEAR)
    list_clear_words = raw_words(binary, segments, LIST_CLEAR)
    report = {
        "evidence_version": 1,
        "status": "PASS_HASH_PINNED_LEVELP_CLEAR_AND_LINGGEN_SELECTION",
        "target": {
            "app": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["UnityFramework"],
        },
        "method": {
            "name": "root.creatperson(System.Int32 type, System.Int32 level)",
            "range": ["0x00B55A30", "0x00B56330"],
            "root_dump_sha256": hashes["root.txt"],
            "field_declaration_sha256": hashes["root.cs"],
        },
        "fields": {
            "root.percent": {"type": "Int32[]", "offset": "0x128", "weights": [39, 20, 20, 7, 7, 3, 3, 1]},
            "root.levelp": {
                "type": "List<Int32>",
                "offset": "0x130",
                "construction": "cleared and rebuilt for every root.creatperson call before candidate additions",
                "clear": {
                    "semantics": "List<T>.Clear: increment version; set size to zero; call Array.Clear on occupied backing elements only when IsReferenceOrContainsReferences<T>() is true",
                    "inline_root_range": ["0x00B55C44", "0x00B55CA4"],
                    "generic_list_clear_entry": "0x00D02884",
                    "root_clear_helper_call": "0x00B55C68",
                    "root_array_clear_call": "0x00B55C94",
                    "root_array_clear_branch": "0x00B55C6C CBZ W0, 0xB55C9C",
                    "root_size_reset_both_branches": ["0x00B55C74", "0x00B55C9C"],
                    "root_clear_raw_instruction_words": clear_words,
                    "list_clear_raw_instruction_words": list_clear_words,
                    "list_dump_sha256": hashes["List`1.txt"],
                    "list_field_declaration_sha256": hashes["List`1.cs"],
                    "helper_call_target": "0x00A5564C",
                    "array_clear_target": "0x00F854E4",
                },
            },
        },
        "level_order": {
            "input": "level; valid input 0..7",
            "algorithm": "after clearing levelp, append level; for distance 1..7 append level+distance if <=7, then level-distance if >=0",
            "candidate_add_call_sites": [f"0x{address:08X}" for address in LEVEL_ADD_CALLS],
            "candidate_add_targets": add_targets,
            "examples": {
                "0": [0, 1, 2, 3, 4, 5, 6, 7],
                "3": [3, 4, 2, 5, 1, 6, 0, 7],
                "7": [7, 6, 5, 4, 3, 2, 1, 0],
            },
            "lookup": {"call_site": "0x00B56054", "target": "0x00D0192C", "method": "List<T>.get_Item(System.Int32 index)"},
        },
        "selection": {
            "weights": [39, 20, 20, 7, 7, 3, 3, 1],
            "cumulative_thresholds": [39, 59, 79, 86, 93, 96, 99, 100],
            "random_value_call_va": "0x00B55F1C",
            "multiply_by_100_va": ["0x00B55F3C", "0x00B55F40"],
            "comparison": "roll < cumulative prefix sum; equality falls through to the next bucket",
            "default_scalar": 6,
            "roll_100_behavior": "no bucket matches; initialized scalar 6 remains",
        },
        "prototype": {
            "source": "src/game.mjs: generateNativeLinggenId(level, rng)",
            "behavior": "reconstructs a fresh levelOrder per call, matching root.levelp.Clear() followed by candidate additions",
            "unity_global_rng_parity": "not reproduced",
            "seeded_people_scalar_ids": "unverified",
        },
        "evidence": {
            "sources": {name: {"path": evidence_path(path), "sha256": hashes[name]}
                        for name, path in source_paths.items()},
            "disassembly_excerpt": str(DISASSEMBLY_OUTPUT.relative_to(PROJECT)),
            "analyzer": str(Path(__file__).relative_to(PROJECT)),
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    excerpt = [
        "建立门派 1.368 build 4 — root.levelp 清空與數值靈根抽選（雜湊固定指令）",
        f"Target UnityFramework SHA-256: {hashes['UnityFramework']}",
        f"root.txt SHA-256: {hashes['root.txt']}",
        f"root.cs SHA-256: {hashes['root.cs']}",
        f"List<T>.Clear disassembly SHA-256: {hashes['List`1.txt']}",
        "Authority: raw ARM64 words cross-checked against the Cpp2IL instruction listings and field declaration.",
        "",
        "1. root.creatperson clears the existing root.levelp List<Int32> before rebuilding its candidates.",
        "The levelp object is loaded from root +0x130. The inlined clear sequence increments List._version at +0x1C,",
        "checks IsReferenceOrContainsReferences<T>(), and resets List._size at +0x18 on both branches.",
        "If occupied reference elements need clearing, the native path clears the backing array at +0x10.",
        "The corresponding List<T>.Clear implementation at 0x00D02884 has the same helper, size reset, and Array.Clear calls.",
        "",
        "root.creatperson clear sequence:",
        *[f"  0x{address:08X}  {text:<36} {clear_words[f'0x{address:08X}']}"
          for address, text in ROOT_CLEAR.items()],
        "",
        "List<T>.Clear reference sequence:",
        *[f"  0x{address:08X}  {text:<36} {list_clear_words[f'0x{address:08X}']}"
          for address, text in LIST_CLEAR.items()],
        "",
        "2. After clear, root.creatperson appends the input level and valid neighbors in ascending distance,",
        "preferring level + distance before level - distance. The 15 direct List<Int32>.Add call sites are:",
        "  " + ", ".join(f"0x{address:08X}" for address in LEVEL_ADD_CALLS),
        "The weighted loop reads these freshly rebuilt entries through List<T>.get_Item at 0x00D0192C.",
        "This confirms the prototype's per-call candidate reconstruction; the root-level list does not accumulate stale entries.",
        "",
        "3. The selection uses weights [39,20,20,7,7,3,3,1], strict roll < cumulative boundaries, and a default scalar of 6.",
        "A Random.value of exactly 1 yields 100, matches no strict boundary, and leaves scalar 6.",
        "The helper matches this local selection contract. Earlier draws and Unity's shared RNG state remain unresolved.",
        "",
        f"Analyzer: {Path(__file__).relative_to(PROJECT)}",
        f"Evidence JSON: {OUTPUT.relative_to(PROJECT)}",
    ]
    DISASSEMBLY_OUTPUT.write_text("\n".join(excerpt) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "analysis": str(OUTPUT.relative_to(PROJECT)),
                      "disassembly": str(DISASSEMBLY_OUTPUT.relative_to(PROJECT)),
                      "levelp_add_calls": len(LEVEL_ADD_CALLS),
                      "clear_instruction_sites": len(ROOT_CLEAR) + len(LIST_CLEAR)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
