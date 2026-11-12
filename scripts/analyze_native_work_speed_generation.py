#!/usr/bin/env python3
"""Pin the flashworknum -> retarspeed -> cwtime per-slot speed data path."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    branch_target,
    file_offset_for_va,
    macho_segments,
    u32,
)


UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
OUTPUT = ROOT / "research/evidence/native-work-speed-generation.json"
EXPECTED_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
FLASHWORKNUM = "System.Void flashworknum(System.Int32 num)"
CWTIME = "System.Void cwtime(System.Int32 type)"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def instruction_map(instructions: list[tuple[int, str]]) -> dict[int, str]:
    return {address: instruction for address, instruction in instructions}


def require_instruction(instructions: dict[int, str], address: int, expected: str) -> None:
    observed = instructions.get(address)
    if observed is None or observed.lower() != expected.lower():
        raise ValueError(f"ISIL instruction changed at {address:#x}: {observed!r} != {expected!r}")


def require_literal_reference(references: list[dict], value: str, address: int) -> dict:
    match = next((item for item in references
                  if item["value"] == value
                  and int(item["reference_instructions"][0], 16) == address), None)
    if match is None:
        raise ValueError(f"expected {value!r} literal reference at {address:#x}")
    return match


def main() -> None:
    hashes = {
        "unity_framework": sha256(UNITY),
        "global_metadata": sha256(METADATA),
        "root_isil": sha256(ISIL),
    }
    if hashes["unity_framework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework hash mismatch")
    if hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata hash mismatch")
    if hashes["root_isil"] != EXPECTED_ISIL_SHA256:
        raise ValueError("Cpp2IL root ISIL hash mismatch")

    binary = UNITY.read_bytes()
    segments = macho_segments(binary)
    isil_text = ISIL.read_text(encoding="utf-8", errors="replace")
    flash = parse_isil_method(isil_text, FLASHWORKNUM)
    cwtime = parse_isil_method(isil_text, CWTIME)
    flash_map = instruction_map(flash)
    cwtime_map = instruction_map(cwtime)

    for address, expected in {
        0x00BA0894: "LDP W2, W1, [X31 + 0x40]",
        0x00BA089C: "BL 0xBAFACC",
        0x00BA08D8: "BL 0xE00DC8",
        0x00BA09CC: "BL 0xE00EB4",
        0x00BA09D8: "LDR S0, [X31 + 0x38]",
        0x00BA09DC: "SCVTF S0, S0",
        0x00BA09E0: "MOVZ W8, 0x42C80000",
        0x00BA09E8: "FDIV S0, S0, S1",
        0x00BA09F8: "BL 0xB3C234",
    }.items():
        require_instruction(flash_map, address, expected)

    call_targets = {
        "retarspeed": (0x00BA089C, 0x00BAFACC),
        "prefix_and_slot_concat": (0x00BA08D8, 0x00E00DC8),
        "append_speed_suffix": (0x00BA09CC, 0x00E00EB4),
        "write_float_ledger": (0x00BA09F8, 0x00B3C234),
        "cwtime_speed_read": (0x00BDB1FC, 0x00B3C18C),
        "cwtime_progress_key_concat": (0x00BDB2E4, 0x00E00EB4),
    }
    for name, (site, expected_target) in call_targets.items():
        observed_target = branch_target(binary, segments, site)
        if observed_target != expected_target:
            raise ValueError(f"raw ARM64 {name} call target changed: {observed_target:#x}")

    flash_refs = scan_literal_references(binary, METADATA.read_bytes(), segments, flash)
    cwtime_refs = scan_literal_references(binary, METADATA.read_bytes(), segments, cwtime)
    flash_literals = {
        "work_prefix": require_literal_reference(flash_refs, "work", 0x00B9FD94),
        "tar_component": require_literal_reference(flash_refs, "tar", 0x00B9FF20),
        "speed_suffix": require_literal_reference(flash_refs, "speed", 0x00BA09AC),
    }
    cwtime_literals = {
        "work_prefix": require_literal_reference(cwtime_refs, "work", 0x00BDAE4C),
        "tar_component": require_literal_reference(cwtime_refs, "tar", 0x00BDAF8C),
        "speed_suffix": require_literal_reference(cwtime_refs, "speed", 0x00BDB1C8),
        "time_suffix": require_literal_reference(cwtime_refs, "time", 0x00BDAF08),
    }
    for address, expected in {
        0x00BDB1FC: "BL 0xB3C18C",
        0x00BDB2F8: "BL 0xB3B8FC",
        # cwtime reads work{type}1lv, initializes a zero-based index, then
        # compares that index against the saved count before each slot body.
        0x00BDB024: "BL 0xE00B40",
        0x00BDB030: "MOVZ W20, 0x0",
        0x00BDB0A4: "BL 0xB2B388",
        0x00BDB0A8: "CMP X0, W20, SXTW",
        0x00BDB0AC: "B.LE 0xBDC97C",
    }.items():
        require_instruction(cwtime_map, address, expected)
    require_literal_reference(cwtime_refs, "1lv", 0x00BDB014)

    result = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unity_framework_sha256": hashes["unity_framework"],
            "global_metadata_sha256": hashes["global_metadata"],
        },
        "question": "How does root.flashworknum turn a work-roster slot's retarspeed score into the value used by root.cwtime?",
        "evidence_inputs": {
            "root_isil_sha256": hashes["root_isil"],
            "cpp2il_version": "2022.1.0-pre-release.21",
        },
        "flashworknum": {
            "managed_method": FLASHWORKNUM,
            "entry_address": "0x00B9FD10",
            "slot_argument": "The loop index is loaded into W2; the method's work type num is loaded into W1 before the call.",
            "retarspeed_call": {
                "address": "0x00BA089C",
                "target": "root.retarspeed(System.Int32 num, System.Int32 tar)",
                "arguments": ["work type num", "zero-based roster slot"],
            },
            "rate_key": "work{num}tar{slot}speed",
            "rate_key_components": ["work", "num string", "tar", "slot string", "speed"],
            "rate_key_concat_sites": ["0x00BA08D8", "0x00BA09CC"],
            "stored_value": "float32(retarspeed(num, slot) / 100.0f)",
            "division_and_write": {
                "divide_by_100_instruction": "0x00BA09E8",
                "float_ledger_setter_call": "0x00BA09F8",
            },
            "decoded_literals": flash_literals,
        },
        "cwtime": {
            "managed_method": CWTIME,
            "entry_address": "0x00BDAE18",
            "speed_key": "work{type}tar{slot}speed",
            "progress_key": "work{type}tar{slot}time{selectedTarget}",
            "slot_count_key": "work{type}1lv",
            "slot_iteration": "cwtime reads the saved slot count, starts at slot 0, and processes while slot < count",
            "missing_speed_key": "root.mydicfloat.get_Item returns initialized zero when the requested key is absent; cwtime does not recalculate the rate in this path",
            "missing_speed_key_evidence": "research/evidence/native-work-resource-keys.json#native_indexed_inventory_display.missing_key_evidence",
            "speed_read_call": "0x00BDB1FC",
            "progress_key_concat_site": "0x00BDB2E4",
            "decoded_literals": cwtime_literals,
        },
        "conclusion": "The shipped static call/data flow connects retarspeed directly to the cwtime speed input through the per-type, per-roster-slot float key. The slot digit is distinct from the selected output target stored in work{type}tar{slot}.",
        "confidence": "derived-static",
        "limitations": [
            "Cpp2IL ISIL is hash-pinned static intermediate representation, not original source.",
            "This proves key/value linkage in the shipped binary, not controlled runtime parity or the real-time interval between calls.",
            "W6 equipment object creation side effects and Unity RNG parity remain separate unknowns.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT}")
    print(f"flashworknum rate key: {result['flashworknum']['rate_key']}")
    print(f"cwtime input key: {result['cwtime']['speed_key']}")
    print(f"confidence: {result['confidence']}")


if __name__ == "__main__":
    main()
