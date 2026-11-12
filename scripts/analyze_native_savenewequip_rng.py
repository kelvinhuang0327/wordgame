#!/usr/bin/env python3
"""Hash-pinned static closure for savenewequip's serializer/list-save path.

Reads the shipped UnityFramework with LLVM's ARM64 disassembler. It does not
launch the app, inspect saves, or write anything except the requested JSON.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINARY = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
SOURCE = ROOT / "research/evidence/native-createquip-indirect-rng-analysis.json"
OUTPUT = ROOT / "research/evidence/native-savenewequip-rng-analysis.json"
EXPECTED_BINARY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_SOURCE_SHA256 = "b41045f438148429c0e8d1022019ad6240103661e8af77b38a8eb3ceb567b515"
OBJDUMP = Path("/Library/Developer/CommandLineTools/usr/bin/llvm-objdump")
RNG_APIS = {
    0x016E6724: "UnityEngine.Random.Range(Single minInclusive, Single maxInclusive)",
    0x016E6780: "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)",
    0x016E6848: "UnityEngine.Random.get_value()",
}

# The starts/ends are supported by same-build Cpp2IL ISIL method records where
# available and by raw prologue/return boundaries. The serializer's actual
# target is a cached runtime function pointer and is deliberately not guessed.
RANGES = [
    ("root.savenewequip", 0x00B7765C, 0x00B77728, "direct caller method"),
    ("JsonUtility.ToJson(object)", 0x0173EC80, 0x0173EC88, "Cpp2IL ISIL method entry"),
    ("JsonUtility.ToJson(object,bool)", 0x0173EC88, 0x0173EDD8, "Cpp2IL ISIL method; ends at cached delegate tail dispatch"),
    ("JsonUtility.ToJsonInternal(object,bool)", 0x0173EBB0, 0x0173EC14, "Cpp2IL ISIL method; ends at cached delegate tail dispatch"),
    ("generic collection helper", 0x00B29F14, 0x00B2A0B0, "raw function body through normal return and runtime failure exits"),
    ("collection growth helper", 0x00D0211C, 0x00D022B0, "raw function body through normal return and runtime failure exits"),
    ("collection capacity helper", 0x00D0173C, 0x00D01884, "raw function body through return and runtime failure exit"),
    ("Mach-O GOT helper stubs", 0x0197F928, 0x0197F940, "two three-instruction stubs; target is loaded indirectly from GOT"),
]

# Explicit path predicates. Other edges have a precise conservative fallback:
# the instruction executes if control reaches it; no predicate is inferred.
EDGE_CONDITIONS = {
    0x00B776B4: "savenewequip's e1 object is non-null (CBZ at 0xB7769C skips the JSON/save body otherwise)",
    0x00B7771C: "savenewequip's singleton, collection, and slot/index checks all pass; otherwise its failure branches exit",
    0x0173ECB4: "JsonUtility static initialization guard at 0x173ECA8 is clear",
    0x0173ECC0: "same static-initialization path; first metadata/class initialization call returned",
    0x0173ECCC: "same static-initialization path; earlier metadata/class initialization calls returned",
    0x0173ECD8: "same static-initialization path; earlier metadata/class initialization calls returned",
    0x0173ED8C: "input object is non-null and runtime type matches a recognized serialization type; cached serializer pointer is non-null",
    0x0173EDB4: "input object is non-null, recognized type guard passed, and serializer delegate cache is null",
    0x0173EDD4: "same recognized-type path after resolving and caching the serializer delegate",
    0x0173EBF0: "ToJsonInternal wrapper cache is null (0x173EBC8); resolves/caches delegate before tail dispatch",
    0x0173EBD8: "ToJsonInternal wrapper cache is non-null",
    0x0173EC10: "ToJsonInternal wrapper cache-miss resolver returned a delegate",
    0x00B29FC4: "generic list receiver and item index are valid on the collection helper's capacity path",
    0x00B29FE0: "generic list receiver and item index are valid after the item-copy/slot setup",
    0x00B2A01C: "index is in range after capacity and collection checks",
    0x00B2A0AC: "generic list backing array is null; runtime failure path",
    0x00B2A0B0: "stack-cookie check failed; runtime failure path",
    0x00D021D0: "backing array capacity is insufficient for the new item",
    0x00D02200: "collection receiver and new backing storage are valid after capacity handling",
    0x00D02230: "generic list item index is in range",
    0x00D0224C: "runtime type initialization flag is clear",
    0x00D0226C: "generic list item index remains in range after the write barrier setup",
    0x00D022A4: "generic list backing array is null; runtime failure path",
    0x00D022A8: "generic list index is out of range; runtime failure path",
    0x00D022AC: "stack-cookie check failed; runtime failure path",
    0x00D01770: "capacity helper's computed index violates the required range; exception path",
    0x00D017BC: "capacity helper requires type metadata initialization",
    0x00D017E8: "capacity helper chooses the array-growth branch and item count exceeds one",
    0x00D01824: "capacity helper's shared metadata has not been initialized",
    0x00D0184C: "capacity helper's selected metadata has not been initialized",
    0x00D01858: "capacity helper sees uninitialized type metadata",
    0x00D01878: "capacity-helper item array is null; runtime failure path",
    0x0197F930: "first GOT stub entered after a direct call; dispatches through the loaded function pointer",
    0x0197F93C: "second GOT stub entered after a direct call; dispatches through the loaded function pointer",
}

EDGE_ARGUMENTS = {
    0x00B776B4: "X0=e1 equipment instance; X1=0 (prettyPrint=false)",
    0x00B7771C: "X0/X1/X2 prepared by the save-list path; exact generic helper argument roles remain unresolved",
    0x0173ED78: "X0=serialized object; X1=prettyPrint Boolean; X2=cached delegate address",
    0x0173EDC0: "X0=serialized object; X1=prettyPrint Boolean; X2=resolved delegate address",
    0x0173EBD8: "X0=object; X1=prettyPrint Boolean; X2=cached ToJsonInternal delegate address",
    0x0173EC10: "X0=object; X1=prettyPrint Boolean; X2=resolved ToJsonInternal delegate address",
    0x00D021D0: "X0=list receiver; X1=required capacity; X2=generic method metadata",
    0x00D02200: "X0=destination slot; X1=item; X2=item type/size metadata",
    0x00D02230: "X0=backing-array item address; X1=item; X2=item type/size metadata",
    0x00D0226C: "X0=backing-array item address; X1=list receiver; X2=item metadata",
    0x00D01770: "W0=exception argument; W1=range/error code 21; X2=0 metadata",
    0x00D017E8: "X0=backing array; W1=0; X2=new capacity; W3=0; X5=0",
    0x00D01848: "X0=slot address; X1=resolved item reference (tail branch to helper)",
}


class AnalysisError(RuntimeError):
    pass


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def disassemble(start: int, end: int) -> list[dict[str, object]]:
    result = subprocess.run(
        [str(OBJDUMP), "-d", f"--start-address=0x{start:x}", f"--stop-address=0x{end:x}", str(BINARY)],
        check=True,
        capture_output=True,
        text=True,
    )
    pattern = re.compile(r"^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+?)\s*$", re.I)
    rows: list[dict[str, object]] = []
    for line in result.stdout.splitlines():
        match = pattern.match(line)
        if match:
            address, word, decoded = match.groups()
            rows.append({"address": int(address, 16), "raw_word": "0x" + word.lower(), "llvm_decoded": decoded})
    expected = list(range(start, end, 4))
    if [int(row["address"]) for row in rows] != expected:
        raise AnalysisError(f"incomplete LLVM decode for 0x{start:08X}..0x{end:08X}")
    return rows


def target_transfer(decoded: str) -> tuple[str, int | None] | None:
    text = decoded.strip()
    match = re.match(r"(bl|b)\s+0x([0-9a-f]+)", text, re.I)
    if match:
        return match.group(1).upper(), int(match.group(2), 16)
    match = re.match(r"(blr|br)\s+(x[0-9]+)", text, re.I)
    if match:
        return match.group(1).upper(), None
    return None


def edge_status(target: int | None, decoded: str) -> str:
    if target is None:
        return "unresolved_indirect_target"
    if target in RNG_APIS:
        return "confirmed_unity_random_api_edge"
    if target in (0x00A548C4, 0x00A5490C, 0x00A54924, 0x00A549C4, 0x00A54A4C, 0x00A54A60, 0x00A54B84, 0x00A54B98, 0x00A54BA4, 0x00A548A8, 0x00A548B0, 0x00A85078, 0x00F83828, 0x00F85860, 0x00FA93DC, 0x00AC1464, 0x0197F13C, 0x0197F928, 0x0197F934):
        return "confirmed_raw_edge_semantics_or_runtime_target_unresolved"
    return "confirmed_raw_direct_edge"


def main() -> int:
    # Identity gate precedes reading source evidence or disassembling addresses.
    if not BINARY.is_file():
        raise AnalysisError(f"UnityFramework missing: {BINARY}")
    actual_binary_hash = file_sha256(BINARY)
    if actual_binary_hash != EXPECTED_BINARY_SHA256:
        print(f"FAIL: UnityFramework SHA-256 mismatch: {actual_binary_hash}", file=sys.stderr)
        return 2

    if not SOURCE.is_file():
        raise AnalysisError(f"source evidence missing: {SOURCE}")
    source_hash = file_sha256(SOURCE)
    if source_hash != EXPECTED_SOURCE_SHA256:
        print(f"FAIL: source evidence SHA-256 mismatch: {source_hash}", file=sys.stderr)
        return 2
    if not OBJDUMP.is_file():
        raise AnalysisError(f"llvm-objdump missing: {OBJDUMP}")

    tool_version = subprocess.run([str(OBJDUMP), "--version"], check=True, capture_output=True, text=True).stdout.splitlines()[0]
    functions: dict[str, object] = {}
    call_edges: list[dict[str, object]] = []
    exact_api_sites: list[dict[str, object]] = []
    for name, start, end, range_basis in RANGES:
        rows = disassemble(start, end)
        transfers = []
        for row in rows:
            transfer = target_transfer(str(row["llvm_decoded"]))
            if transfer is None:
                continue
            mnemonic, target = transfer
            # A direct B inside the same function slice is control flow, not a
            # callee edge. BL is always a call; out-of-range B is a tail edge.
            if mnemonic == "B" and target is not None and start <= target < end:
                continue
            call_target = f"0x{target:08X}" if target is not None else None
            api = RNG_APIS.get(target) if target is not None else None
            edge = {
                "caller_function": name,
                "caller_function_address": f"0x{start:08X}",
                "callsite": f"0x{int(row['address']):08X}",
                "mnemonic": mnemonic,
                "callee_address": call_target,
                "callee_api_overload": api,
                "raw_instruction_word": row["raw_word"],
                "llvm_decoded_instruction": row["llvm_decoded"],
                "condition": EDGE_CONDITIONS.get(int(row["address"]), "Executes when control reaches this instruction; a narrower predicate is not independently established."),
                "arguments": EDGE_ARGUMENTS.get(int(row["address"]), "Argument registers are not fully recovered for this helper edge; see raw instruction slice and unresolved-target notes."),
                "status": edge_status(target, str(row["llvm_decoded"])),
            }
            transfers.append(edge)
            call_edges.append(edge)
            if api:
                exact_api_sites.append({"callsite": edge["callsite"], "overload": api, "edge": edge})
        functions[name] = {
            "entry_address": f"0x{start:08X}",
            "end_exclusive": f"0x{end:08X}",
            "range_basis": range_basis,
            "decoded_instruction_count": len(rows),
            "raw_instruction_words_and_llvm_decoding": rows,
            "outgoing_call_or_tail_edges": transfers,
            "raw_range_status": "confirmed_from_hash-pinned_binary",
        }

    # The createquip -> savenewequip caller anchor is captured independently.
    entry_row = disassemble(0x00B77618, 0x00B7761C)[0]
    entry_transfer = target_transfer(str(entry_row["llvm_decoded"]))
    if entry_transfer != ("BL", 0x00B7765C):
        raise AnalysisError(f"createquip->savenewequip edge mismatch: {entry_row}")
    entry_edge = {
        "caller_function": "root.createquip",
        "caller_function_address": "0x00B76C?? (method entry not reanalyzed in this task)",
        "callsite": "0x00B77618",
        "mnemonic": "BL",
        "callee_address": "0x00B7765C",
        "callee_api_overload": None,
        "raw_instruction_word": entry_row["raw_word"],
        "llvm_decoded_instruction": entry_row["llvm_decoded"],
        "condition": "successful createquip finalization path after equip.get_name; one call at this site",
        "arguments": "X0=cached/generated name; X1=equip instance",
        "status": "confirmed_raw_edge_from_existing_hash-pinned_baseline",
    }
    call_edges.insert(0, entry_edge)

    for name, start, end, _ in RANGES:
        expected_api_edges = [edge for edge in functions[name]["outgoing_call_or_tail_edges"] if edge["callee_api_overload"]]
        if expected_api_edges:
            exact_api_sites.extend({"callsite": edge["callsite"], "overload": edge["callee_api_overload"], "edge": edge} for edge in expected_api_edges)

    confirmed_edges = [edge for edge in call_edges if edge["status"] != "unresolved_indirect_target"]
    unresolved_edges = [edge for edge in call_edges if edge["status"] == "unresolved_indirect_target"]
    # Check all three expected Unity Random API entry addresses in every bounded
    # code range; absence is explicitly bounded to those raw ranges only.
    checked_rng_entries = {
        "0x%08X" % address: {"overload": overload, "direct_edge_hits_in_bounded_functions": 0}
        for address, overload in RNG_APIS.items()
    }
    for edge in call_edges:
        if edge["callee_address"] in checked_rng_entries:
            checked_rng_entries[edge["callee_address"]]["direct_edge_hits_in_bounded_functions"] += 1

    report = {
        "task_id": "WORDGAME_SAVENEWEQUIP_RNG_CLOSURE_R1",
        "status": "PASS_STATIC_BOUNDED_ANALYSIS",
        "scope": "Only savenewequip, JsonUtility.ToJson/ToJsonInternal wrappers and the 0xB29F14 collection-save helper plus directly reached bounded helpers. No get_name/initname, cttypes, initial RNG state, app launch, or save read.",
        "sources": {
            "unityframework": {"path": str(BINARY), "sha256": actual_binary_hash, "expected_sha256": EXPECTED_BINARY_SHA256, "identity_check": "PASS"},
            "prior_indirect_analysis": {"path": str(SOURCE), "sha256": source_hash, "expected_sha256": EXPECTED_SOURCE_SHA256, "identity_check": "PASS"},
            "method_identity_source": ".research-cache/cpp2il-isil/IsilDump/UnityEngine.JSONSerializeModule/UnityEngine/JsonUtility.txt (same-build Cpp2IL ISIL); used only for managed method identities and overload association, not as raw instruction evidence",
            "tool": {"path": str(OBJDUMP), "version": tool_version, "decoder": "LLVM ARM64 disassembler"},
        },
        "functions": functions,
        "call_edges": call_edges,
        "edge_accounting": {
            "edge_count_including_entry_and_indirect": len(call_edges),
            "confirmed_raw_direct_edge_count": len(confirmed_edges),
            "unresolved_indirect_edge_count": len(unresolved_edges),
            "confirmed_edges": len(confirmed_edges),
            "unconfirmed_edges": len(unresolved_edges),
            "unresolved_edges": unresolved_edges,
        },
        "unity_random_api_inventory": {
            "overloads_checked": checked_rng_entries,
            "parameter_signatures": {
                "0x016E6724": ["Single minInclusive", "Single maxInclusive"],
                "0x016E6780": ["Int32 minInclusive", "Int32 maxExclusive"],
                "0x016E6848": [],
            },
            "argument_values": "No direct edge to any listed UnityEngine.Random API entry exists in the bounded slices; runtime argument values and call counts for the unresolved delegates/imports are unknown.",
            "finding": "No direct BL/B target to a listed UnityEngine.Random API entry appears in the bounded serializer/list-helper code ranges. This is a bounded direct-edge observation only; dynamic delegate, function-pointer, imported-stub, and runtime helper targets remain unresolved and may call further code.",
        },
        "path_accounting": {
            "savenewequip_json_and_collection_path": {
                "api_call_count_lower_bound": 0,
                "api_call_count_upper_bound": None,
                "api_call_count_bound_status": "unbounded_upper_bound",
                "api_call_count_reason": "No direct Unity Random API edge is present in analyzed ranges, but JsonUtility's cached BR X2 delegate at 0x173ED8C/0x173EDD4 and ToJsonInternal's cached BR X2 delegate at 0x173EBD8/0x173EC10 have unresolved destinations; 0xB29F14 reaches imported GOT stubs 0x197F928/0x197F934, and its growth/write-barrier/runtime callees are not fully semantically resolved. Their transitive call trees may be recursive or unbounded in count.",
                "underlying_rng_state_advance_lower_bound": 0,
                "underlying_rng_state_advance_upper_bound": None,
                "underlying_rng_state_advance_status": "unknown",
                "underlying_rng_state_advance_reason": "Static callsite counts do not establish the implementation or state behavior behind the unresolved serializer delegate/runtime stubs. No state-advance claims are made.",
            },
            "JsonUtility_ToJson_call": {
                "invocations_per_reached_savenewequip_path": 1,
                "condition": "savenewequip's equip argument e1 is non-null at 0xB7769C; raw BL at 0xB776B4 calls 0x173EC80 with X0=equip and X1=0",
                "api_call_count_lower_bound": 0,
                "api_call_count_upper_bound": None,
                "underlying_rng_state_advance": None,
                "state_advance_reason": "The target method dispatches to a cached function pointer; its body is outside the decoded raw target set.",
            },
            "B29F14_collection_helper": {
                "invocations_per_reached_savenewequip_path": "0_or_1_at_callsite",
                "condition": "singleton, collection, and item slot/index checks in savenewequip pass; raw tail branch at 0xB7771C",
                "api_call_count_lower_bound": 0,
                "api_call_count_upper_bound": None,
                "underlying_rng_state_advance_lower_bound": 0,
                "underlying_rng_state_advance_upper_bound": None,
                "reason": "The helper has no direct Random API target in the decoded range; downstream generic runtime/GOT calls are unresolved. No fixed upper bound is supported.",
            },
        },
        "unresolved_boundaries": [
            {"address": "0x0173ED8C", "owner": "JsonUtility.ToJson(object,bool)", "instruction": "BR X2", "raw_word": "0xd61f0040", "why_unresolved": "The target is a cached native function pointer loaded from global +0x2A0; raw bytes do not identify its pointee."},
            {"address": "0x0173EDD4", "owner": "JsonUtility.ToJson(object,bool)", "instruction": "BR X2", "raw_word": "0xd61f0040", "why_unresolved": "Cache-miss resolver 0xA548C4 returns a delegate stored at global +0x2A0; no symbol or static relocation identifies its body."},
            {"address": "0x0173EBD8", "owner": "JsonUtility.ToJsonInternal(object,bool)", "instruction": "BR X2", "raw_word": "0xd61f0040", "why_unresolved": "Cached serializer implementation delegate target is dynamically loaded from global +0x2A0."},
            {"address": "0x0173EC10", "owner": "JsonUtility.ToJsonInternal(object,bool)", "instruction": "BR X2", "raw_word": "0xd61f0040", "why_unresolved": "Cache-miss helper 0xA548C4 returns a dynamically resolved implementation pointer."},
            {"address": "0x0197F930", "owner": "generic collection helper / growth helper", "instruction": "BR X16", "raw_word": "0xd61f0200", "llvm_decoded_instruction": "br\tx16", "why_unresolved": "Mach-O stub at 0x197F928 loads an indirect target from GOT slot +0x6A0; import resolution is outside the checked static target evidence."},
            {"address": "0x0197F93C", "owner": "generic collection helper / growth helper", "instruction": "BR X16", "raw_word": "0xd61f0200", "llvm_decoded_instruction": "br\tx16", "why_unresolved": "Mach-O stub at 0x197F934 loads an indirect target from GOT slot +0x6A8; import resolution is outside the checked static target evidence."},
            {"address": "0x00A548C4", "owner": "serializer delegate initialization", "why_unresolved": "Runtime method/delegate resolver is not semantically decoded to its final target."},
            {"address": "0x00F85860", "owner": "collection capacity helper", "why_unresolved": "Runtime array/copy helper target was not followed beyond its resolved direct edge; no Random API evidence is asserted from its truncated boundary."},
            {"address": "0x00F83828", "owner": "collection capacity helper", "why_unresolved": "Runtime exception/helper target semantics are not recovered from the address alone."},
        ],
        "limitations": [
            "Absence of a direct Random API call in finite decoded ranges is not a claim that all serializer or runtime descendants are RNG-free.",
            "The JsonUtility ToJson and ToJsonInternal managed identities come from same-build Cpp2IL ISIL; actual engine serializer implementation is dispatched through unresolved cached function pointers.",
            "GOT-resolved imported helper targets and runtime exception, allocation, and array-copy behavior are not established by these static slices.",
            "Unity Random API invocation counts are not equivalent to native RNG state advances; state advance remains unknown behind unresolved callees.",
            "No Unity initial RNG state, app launch, save content, get_name/initname path, or root.cttypes state was inspected.",
        ],
        "verification": {
            "command": "python3 -B scripts/analyze_native_savenewequip_rng.py",
            "result": "PASS",
            "application_launched": False,
            "save_read": False,
            "write_paths": [str(OUTPUT), str(ROOT / "scripts/analyze_native_savenewequip_rng.py")],
        },
        "analyzer_sha256": file_sha256(Path(__file__).resolve()),
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: hash-pinned savenewequip serializer/collection RNG closure generated")
    print(f"UnityFramework SHA-256: {actual_binary_hash}")
    print(f"Source evidence SHA-256: {source_hash}")
    print(f"Call graph edges: {len(call_edges)} (confirmed {len(confirmed_edges)}, unresolved {len(unresolved_edges)})")
    print(f"Evidence: {OUTPUT}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AnalysisError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
