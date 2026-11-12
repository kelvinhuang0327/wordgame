#!/usr/bin/env python3
"""Verify raw UnityFramework evidence for createquip's indirect RNG paths.

This is a bounded static analyzer. It never launches the application and never
opens a save. UnityFramework identity is checked before any other input.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_PATH = ROOT / "research/evidence/native-createquip-rng-analysis.json"
OUTPUT_PATH = ROOT / "research/evidence/native-createquip-indirect-rng-analysis.json"
BINARY = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
EXPECTED_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
OBJDUMP = Path("/Library/Developer/CommandLineTools/usr/bin/llvm-objdump")
RNG_ENTRIES = {0x016E6724, 0x016E6780, 0x016E6848}

# Bounds are function ranges corroborated by same-build Cpp2IL ISIL. All
# instruction content and call targets below are obtained from raw objdump.
FUNCTIONS = [
    ("equip..ctor", "equip constructor", 0x00B2C898, 0x00B2C9B8),
    ("myobj..ctor", "equipment base object constructor", 0x00B34048, 0x00B340EC),
    ("cond..ctor", "condition constructor", 0x00B33C04, 0x00B33D90),
    ("equip.get_name", "equipment name getter", 0x00B34228, 0x00B342D4),
    ("equip.initname", "equipment name builder", 0x00B34434, 0x00B346C8),
    ("root.savenewequip", "equipment persistence method", 0x00B7765C, 0x00B77728),
]


class AnalysisError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def disassemble(start: int, end: int) -> list[dict[str, object]]:
    command = [
        str(OBJDUMP), "-d", f"--start-address=0x{start:x}",
        f"--stop-address=0x{end:x}", str(BINARY),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    rows: list[dict[str, object]] = []
    pattern = re.compile(r"^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+?)\s*$", re.I)
    for line in result.stdout.splitlines():
        match = pattern.match(line)
        if not match:
            continue
        address, word, assembly = match.groups()
        rows.append({"address": int(address, 16), "word": "0x" + word.lower(), "assembly": assembly})
    if not rows or rows[0]["address"] != start or rows[-1]["address"] + 4 != end:
        raise AnalysisError(f"raw function range incomplete: 0x{start:x}..0x{end:x}")
    return rows


def target_of_transfer(assembly: str) -> tuple[str, int] | None:
    if not (assembly.startswith("bl\t") or assembly.startswith("bl ") or assembly.startswith("b\t") or assembly.startswith("b ")):
        return None
    match = re.match(r"(bl|b)\s+0x([0-9a-f]+)", assembly)
    return (match.group(1), int(match.group(2), 16)) if match else None


def main() -> int:
    # Required first gate: do not read the baseline evidence or disassemble if
    # the live binary does not match the requested build.
    if not BINARY.is_file():
        raise AnalysisError(f"UnityFramework missing: {BINARY}")
    actual_sha256 = sha256(BINARY)
    if actual_sha256 != EXPECTED_SHA256:
        print(f"FAIL: UnityFramework SHA-256 mismatch: {actual_sha256}", file=sys.stderr)
        return 2

    if not OBJDUMP.is_file():
        raise AnalysisError(f"llvm-objdump missing: {OBJDUMP}")
    baseline = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
    if baseline.get("binary", {}).get("sha256") != EXPECTED_SHA256:
        raise AnalysisError("baseline direct-call evidence has a different binary SHA-256")

    functions: dict[str, dict[str, object]] = {}
    for name, label, start, end in FUNCTIONS:
        rows = disassemble(start, end)
        calls = []
        for row in rows:
            transfer = target_of_transfer(str(row["assembly"]))
            if transfer is not None:
                mnemonic, target = transfer
                calls.append({
                    "address": f"0x{int(row['address']):08X}",
                    "word": row["word"],
                    "mnemonic": mnemonic.upper(),
                    "target": f"0x{target:08X}",
                    "rng_api_entry": target in RNG_ENTRIES,
                    "raw_assembly": row["assembly"],
                })
        functions[name] = {
            "label": label,
            "start": f"0x{start:08X}",
            "end_exclusive": f"0x{end:08X}",
            "raw_instruction_count": len(rows),
            "raw_control_transfer_count": len(calls),
            "raw_control_transfers": calls,
            "direct_unity_random_api_calls": sum(c["rng_api_entry"] for c in calls),
            "raw_evidence_status": "confirmed",
        }

    # Verify only the already-known caller edges into the researched paths;
    # this intentionally does not inventory the other direct RNG callsites.
    main_edges_expected = {
        0x00B76E0C: 0x00B2C898,
        0x00B77610: 0x00B34228,
        0x00B77618: 0x00B7765C,
    }
    main_edges = []
    for callsite, expected_target in main_edges_expected.items():
        row = disassemble(callsite, callsite + 4)[0]
        transfer = target_of_transfer(str(row["assembly"]))
        if transfer != ("bl", expected_target):
            raise AnalysisError(f"createquip raw caller edge mismatch at 0x{callsite:x}: {row['assembly']}")
        main_edges.append({
            "caller": "root.createquip",
            "callsite": f"0x{callsite:08X}",
            "mnemonic": "BL",
            "word": row["word"],
            "callee": f"0x{expected_target:08X}",
            "raw_assembly": row["assembly"],
            "status": "confirmed",
        })

    # Gate the call edges that define the investigated paths. This catches
    # stale offsets, a changed build, or parser drift before writing evidence.
    expected_edges = {
        "equip..ctor": {0x00B2C9B4: 0x00B34048},
        "myobj..ctor": {0x00B340A4: 0x00B33C04},
        "equip.get_name": {0x00B342AC: 0x00B34434},
        "root.savenewequip": {
            0x00B776B4: 0x0173EC80,
            0x00B7771C: 0x00B29F14,
        },
    }
    for function, edges in expected_edges.items():
        observed = {int(c["address"], 16): int(c["target"], 16) for c in functions[function]["raw_control_transfers"]}
        for address, target in edges.items():
            if observed.get(address) != target:
                raise AnalysisError(
                    f"raw edge mismatch in {function}: 0x{address:x} -> "
                    f"{observed.get(address)!r}, expected 0x{target:x}"
                )

    # Explicitly keep cache and save branches separate from call counts.
    edges = [
        {
            "caller": "root.createquip",
            "callsite": "0x00B76E0C",
            "callee": "equip..ctor",
            "condition": "reached after equip allocation succeeds; constructor edge is unconditional within that path",
            "arguments": "X0 = allocated equip instance",
            "raw_anchor": "0x00B76E0C: BL 0xB2C898 (baseline raw report); callee begins 0xB2C898",
            "status": "confirmed",
        },
        {
            "caller": "equip..ctor",
            "callsite": "0x00B2C9B4",
            "callee": "myobj..ctor",
            "condition": "unconditional constructor tail call",
            "arguments": "X0 = same equip instance",
            "raw_anchor": "0x00B2C9B4: B 0xB34048 (tail branch; counted as a function edge, not a BL)",
            "status": "confirmed",
        },
        {
            "caller": "myobj..ctor",
            "callsite": "0x00B340A4",
            "callee": "cond..ctor",
            "condition": "unconditional after condition object allocation at 0xB3409C",
            "arguments": "X0 = allocated cond instance; constructor result attached at myobj + 0x18",
            "raw_anchor": "0x00B3409C: BL 0xA54B84; 0x00B340A4: BL 0xB33C04",
            "status": "confirmed",
        },
        {
            "caller": "root.createquip",
            "callsite": "0x00B77610",
            "callee": "equip.get_name",
            "condition": "success path reaching finalization",
            "arguments": "X0 = equip; X1 = null (0); X0 string result retained for next call",
            "raw_anchor": "0x00B77608..0x00B77610: MOV X0,X19; MOV X1,#0; BL 0xB34228 (baseline raw report)",
            "status": "confirmed",
        },
        {
            "caller": "equip.get_name",
            "callsite": "0x00B342AC",
            "callee": "equip.initname",
            "condition": "string cache is absent or cache comparison fails (0xB34264 branches to 0xB342A8); cached-equal path returns without initname",
            "arguments": "X0 = equip instance",
            "raw_anchor": "0x00B342A8: MOV X0,X19; 0x00B342AC: BL 0xB34434; 0x00B342B4 stores returned string at equip + 0x48",
            "status": "confirmed",
        },
        {
            "caller": "equip.initname",
            "callsite": "0x00B34620",
            "callee": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)",
            "condition": "initname entered; source list exists; this call precedes first index bounds check at 0xB3462C",
            "arguments": "W0=minInclusive=0; W1=maxExclusive=source-list length from [X21+0x18]; X2=0 metadata",
            "raw_anchor": "0x00B34614 LDR W1,[X0+0x18]; 0x00B34618 MOV W0,#0; 0x00B34620 BL 0x016E6780",
            "status": "confirmed",
        },
        {
            "caller": "equip.initname",
            "callsite": "0x00B34640",
            "callee": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)",
            "condition": "first returned index < source-list length (otherwise 0xB3462C exits); second call precedes its bounds check at 0xB3464C",
            "arguments": "W0=minInclusive=0; W1=maxExclusive=same source-list length; X2=0 metadata",
            "raw_anchor": "0x00B34638 MOV W0,#0; W1 retains list length loaded at 0xB34624; 0x00B34640 BL 0x016E6780",
            "status": "confirmed",
        },
        {
            "caller": "root.createquip",
            "callsite": "0x00B77618",
            "callee": "root.savenewequip",
            "condition": "success path after equip.get_name; one invocation from this callsite",
            "arguments": "X0 = cached/generated name (used by save path); X1 = equip instance",
            "raw_anchor": "0x00B77614: MOV X1,X19; 0x00B77618: BL 0xB7765C (baseline raw report)",
            "status": "confirmed",
        },
        {
            "caller": "root.savenewequip",
            "callsite": "0x00B776B4",
            "callee": "0x0173EC80 (Cpp2IL labels this JsonUtility.ToJson)",
            "condition": "e1 non-null (0xB7769C CBZ skips save body when null)",
            "arguments": "X0 = equip instance; X1 = 0",
            "raw_anchor": "0x00B776A8 clears e1 cache flag; 0x00B776AC X0=e1; 0x00B776B0 X1=0; 0x00B776B4 BL 0x173EC80",
            "status": "confirmed_raw_target_unresolved_semantics",
        },
        {
            "caller": "root.savenewequip",
            "callsite": "0x00B7771C",
            "callee": "0x00B29F14 (Cpp2IL does not identify the shared target here)",
            "condition": "only after singleton, collection, and item-slot checks pass; failure branches to 0xB77720/0xB77724",
            "arguments": "X0/X1/X2 are set from the list-save path; exact shared helper semantics remain unconfirmed",
            "raw_anchor": "0x00B77700..0x00B7771C: bounds/null checks and arg setup; 0x00B7771C B 0xB29F14 (tail branch)",
            "status": "confirmed_raw_edge_unconfirmed_semantics",
        },
    ]

    custom_names = ["equip..ctor", "myobj..ctor", "cond..ctor", "equip.get_name", "equip.initname", "root.savenewequip"]
    project_method_direct_calls = sum(
        int(functions[name]["direct_unity_random_api_calls"]) for name in custom_names
    )
    initname_rng_calls = [
        c for c in functions["equip.initname"]["raw_control_transfers"]
        if c["rng_api_entry"]
    ]
    expected_rng_sites = {
        0x00B34620: 0x016E6780,
        0x00B34640: 0x016E6780,
    }
    observed_rng_sites = {int(c["address"], 16): int(c["target"], 16) for c in initname_rng_calls}
    if observed_rng_sites != expected_rng_sites or project_method_direct_calls != 2:
        raise AnalysisError("equip.initname raw UnityEngine.Random call set differs from expected two int Range calls")

    baseline_sequence = baseline.get("sequence", {})
    report = {
        "task_id": "WORDGAME_CREATEQUIP_INDIRECT_RNG_R1",
        "status": "PASS_STATIC_BOUNDED_ANALYSIS",
        "scope": "Indirect call paths reached from createquip; does not repeat the eight-call direct inventory or inspect cttypes.",
        "binary": {"path": str(BINARY), "sha256": actual_sha256, "identity_check": "PASS"},
        "tool": {"path": str(OBJDUMP), "version": "Apple LLVM 21.0.0", "evidence_basis": "raw Mach-O arm64 instructions"},
        "method_ranges_source": "same-build Cpp2IL ISIL used only to identify function boundaries and names; raw words/BL targets verified by llvm-objdump",
        "functions": functions,
        "createquip_path_entry_edges": main_edges,
        "call_edges": edges,
        "rng_accounting": {
            "api_overloads_checked": [
                {"entry": "0x016E6724", "signature": "UnityEngine.Random.Range(Single minInclusive, Single maxInclusive)"},
                {"entry": "0x016E6780", "signature": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)"},
                {"entry": "0x016E6848", "signature": "UnityEngine.Random.get_value()"},
            ],
            "bounded_custom_method_direct_rng_calls": {
                "count": project_method_direct_calls,
                "status": "confirmed",
                "meaning": "Two raw API invocations occur in equip.initname on the valid two-index path. This counts Unity Random API calls, not asserted underlying generator state advances.",
                "by_function": {name: functions[name]["direct_unity_random_api_calls"] for name in custom_names},
            },
            "equip_initname_dynamic_api_invocation_bounds": {
                "min": 0,
                "max": 2,
                "paths": [
                    {"condition": "get_name cache hit", "api_invocations": 0},
                    {"condition": "initname source list absent", "api_invocations": 0},
                    {"condition": "first selected index fails bounds check", "api_invocations": 1, "outcome": "exception path"},
                    {"condition": "first selected index passes bounds check", "api_invocations": 2, "outcome": "second index followed by continuation or exception"},
                ],
                "underlying_rng_state_advance": {"min": 0, "max": None, "status": "unresolved", "reason": "Raw callers prove API overload and arguments, not native engine behavior for empty/equal bounds."},
            },
            "createquip_direct_draw_formula_from_baseline": baseline_sequence.get("successful_path_direct_draw_count"),
            "direct_rng_site_sequence_from_baseline": baseline_sequence.get("description"),
            "direct_rng_dynamic_upper_bound": {
                "value": None,
                "status": "unresolved",
                "reason": "The existing direct analysis expresses the loop using row[0]; its runtime bound is not inferred here, and cttypes is explicitly out of scope.",
            },
            "indirect_rng_bounds_per_path": {
                "constructor_path_equip_to_myobj_to_cond": {
                    "confirmed_direct_random_api_calls_in_named_methods": {"min": 0, "max": 0},
                    "transitive_rng_draws": {"min": 0, "max": None, "status": "unresolved"},
                    "reason": "Constructors contain no direct Random API calls. Allocation/runtime helpers and descendants beyond cond..ctor were not proven RNG-free.",
                },
                "name_path_get_name_to_initname": {
                    "confirmed_indirect_random_api_invocations": {"min": 0, "max": 2},
                    "transitive_rng_draws": {"min": 0, "max": None, "status": "unresolved"},
                    "reason": "initname is entered only on cache miss/comparison failure and contains two confirmed int Range calls. State advances for empty/equal bounds and opaque helper descendants are not exhaustively resolved.",
                },
                "save_path_savenewequip": {
                    "confirmed_direct_random_api_calls_in_named_methods": {"min": 0, "max": 0},
                    "transitive_rng_draws": {"min": 0, "max": None, "status": "unresolved"},
                    "reason": "The method directly calls a raw target identified as JsonUtility.ToJson only by ISIL and a shared helper at 0xB29F14; neither opaque callee was fully bounded transitively.",
                },
            },
            "function_calls_are_rng_draws": "No. BL counts are reported per method separately; only calls to the three Random API entries count as confirmed draws.",
            "mutually_exclusive_paths": [
                "equip.get_name returns the cached value on the cached-equal branch; equip.initname runs only after cache miss or inequality.",
                "savenewequip's 0xB29F14 shared helper call is conditional on singleton/collection/index checks; JSON serialization is gated by non-null e1.",
                "Condition-quality branches inside createquip remain mutually exclusive as recorded in the baseline direct report; this analysis does not recount them.",
            ],
        },
        "unresolved": [
            {"item": "Transitive behavior behind runtime allocation, generic/shared collection, and JsonUtility helpers", "status": "unconfirmed", "impact": "No finite upper bound can be claimed for total indirect RNG consumption from current bounded evidence."},
            {"item": "Deep call tree beyond cond..ctor and equip.initname's helper callees", "status": "unconfirmed", "impact": "Only evidence-supported next project method layer was followed; opaque callees remain open."},
            {"item": "Initial Unity RNG state or whole-game sequence equivalence", "status": "out_of_scope", "impact": "No claim made."},
        ],
        "verification": {
            "raw_function_ranges_disassembled": len(FUNCTIONS),
            "raw_call_edge_anchors_checked": sum(len(v) for v in expected_edges.values()) + len(main_edges),
            "all_three_random_overload_entry_points_checked": True,
            "result": "PASS",
            "application_launched": False,
            "save_read": False,
            "cttypes_studied": False,
        },
        "analyzer_sha256": sha256(Path(__file__).resolve()),
    }
    OUTPUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: UnityFramework identity and raw indirect-path anchors verified")
    print(f"UnityFramework SHA-256: {actual_sha256}")
    print(f"Evidence: {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AnalysisError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
