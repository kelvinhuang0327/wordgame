#!/usr/bin/env python3
"""Pin root.showhouselv's direct reads and root-map setter call boundary."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from extract_static_game_data import EXPECTED_UNITY_SHA256, UNITY, file_offset_for_va, macho_segments

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/evidence"
ROOT_DUMP = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
REA_EVIDENCE = ROOT / ".research-cache/rea-focus/root.showhouselv-rea.json"
SLICE = ROOT / ".research-cache/rea-focus/root.showhouselv.bin"
OUTPUT = EVIDENCE / "native-workunlock-showhouselv-analysis.json"
REA_EVIDENCE_OUTPUT = EVIDENCE / "native-workunlock-showhouselv-rea-evidence.json"
START = 0x00BA24A8
NEXT_METHOD = 0x00BA2D98
DIRECT_MAP_SETTERS = {
    "mydicint.set_Item": 0x00B3C924,
    "mydicfloat.set_Item": 0x00B3C234,
    "mydicbool.set_Item": 0x00B3B9C0,
}


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def digest(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    unity = UNITY.read_bytes()
    unity_hash = digest_bytes(unity)
    require(unity_hash == EXPECTED_UNITY_SHA256, f"UnityFramework hash mismatch: {unity_hash}")
    dump = ROOT_DUMP.read_bytes()
    dump_hash = digest_bytes(dump)
    require(dump_hash == ROOT_DUMP_SHA256, f"Cpp2IL root.txt hash mismatch: {dump_hash}")
    text = dump.decode("utf-8", errors="strict")

    signature = "Method: System.Void showhouselv(System.Int32 num)"
    begin = text.find(signature)
    require(begin >= 0, "root.showhouselv method missing")
    end = text.find("\nMethod: ", begin + len(signature))
    require(end >= 0, "root.showhouselv end boundary missing")
    method = text[begin:end]
    instructions = [
        line for line in method.splitlines()
        if re.match(r"\s*0x[0-9A-Fa-f]{8}\s+[A-Z][A-Z0-9.]*\s", line)
    ]
    addresses = [int(re.match(r"\s*(0x[0-9A-Fa-f]+)", line).group(1), 16) for line in instructions]
    require(addresses and addresses[0] == START, "root.showhouselv start address changed")
    require(addresses[-1] + 4 == NEXT_METHOD, "root.showhouselv extent differs from the next method entry")

    direct_calls = [
        {"site": int(match.group(1), 16), "target": int(match.group(2), 16)}
        for line in instructions
        if (match := re.match(r"\s*(0x[0-9A-Fa-f]+)\s+BL\s+(0x[0-9A-Fa-f]+)", line))
    ]
    call_counts = {
        "mydicint.get_Item": sum(call["target"] == 0x00B2B388 for call in direct_calls),
        **{
            name: sum(call["target"] == address for call in direct_calls)
            for name, address in DIRECT_MAP_SETTERS.items()
        },
    }
    require(call_counts["mydicint.get_Item"] == 10, "mydicint.get_Item call inventory changed")
    require(not any(call_counts[name] for name in DIRECT_MAP_SETTERS), "a direct root-map setter call appeared")

    slice_offset = file_offset_for_va(macho_segments(unity), START, NEXT_METHOD - START)
    raw_slice = unity[slice_offset:slice_offset + NEXT_METHOD - START]
    require(len(raw_slice) == NEXT_METHOD - START, "incomplete root.showhouselv byte slice")
    SLICE.parent.mkdir(parents=True, exist_ok=True)
    SLICE.write_bytes(raw_slice)

    rea = json.loads(REA_EVIDENCE.read_text())
    require(rea["subject"]["digest"]["sha256"] == digest_bytes(raw_slice), "REA evidence does not match the native method slice")
    require(rea["provider"]["id"] == "ghidra" and rea["provider"]["version"] == "12.1.4",
            "unexpected REA provider identity")
    REA_EVIDENCE_OUTPUT.write_bytes(REA_EVIDENCE.read_bytes())

    report = {
        "status": "PASS_HASH_PINNED_SHOWHOUSELV_DIRECT_CALL_BOUNDARY",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": unity_hash,
        },
        "source_hashes": {
            "root_isil": dump_hash,
            "root_showhouselv_bytes": digest_bytes(raw_slice),
            "rea_result": digest(REA_EVIDENCE),
        },
        "method": {
            "signature": signature.removeprefix("Method: "),
            "entry_va": f"0x{START:08X}",
            "end_exclusive_va": f"0x{NEXT_METHOD:08X}",
            "file_offset": f"0x{slice_offset:X}",
            "native_instruction_count": len(instructions),
            "direct_call_count": len(direct_calls),
            "direct_call_target_counts": {
                name: count for name, count in call_counts.items()
            },
            "rea_evidence_id": rea["evidence_id"],
        },
        "conclusion": {
            "direct_int_map_reads": "The method calls mydicint.get_Item 10 times while refreshing the selected work page.",
            "direct_root_map_setters": "No direct mydicint, mydicfloat, or mydicbool set_Item call appears in the complete Cpp2IL method body.",
            "post_unlock_gameplay_effect": "not established by this refresh method; downstream consumers or indirect effects require separate analysis",
        },
        "limitations": [
            "This is static ARM64/Cpp2IL and focused REA/Ghidra evidence, not a runtime observation.",
            "Absence of direct dictionary setter calls does not exclude indirect calls, Unity callbacks, or other methods consuming workNbuild/workNlv.",
            "The focused Ghidra pseudocode reports bad instruction data at its tail; complete method extent and direct calls are taken from the hash-pinned Cpp2IL listing.",
            "This result does not establish disk persistence timing, facility identity, production effects, or original-app UI parity.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("PASS: showhouselv has 10 direct integer-map reads and no direct native save-map setter calls")
    print(f"PASS: wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
