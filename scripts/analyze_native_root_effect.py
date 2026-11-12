#!/usr/bin/env python3
"""Pin root.ctoday's indexed root-effect cache formula to the shipped app."""
from __future__ import annotations

import hashlib
import json
import re
import struct
from datetime import date
from pathlib import Path

from decode_native_retarspeed_literals import parse_isil_method, read_literal
from extract_static_game_data import add_target, adrp_target, branch_target, file_offset_for_va, macho_segments

PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
MYDICINT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYDICINT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicint.cs"
STATIC_CANDIDATES = PROJECT / "research/evidence/native-static-data-candidates.json"
OUTPUT = PROJECT / "research/evidence/native-root-effect-import-certainty-analysis.json"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "mydicint_isil": "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989",
    "root_fields": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "dns_fields": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "mydicint_fields": "a4e634940a922d008af6be45808ab5335312e18289358de65d0b63607c6b03b7",
    "static_candidates": "37d7d88de4e060909f5823f0d364879d19c5cde0a0bb6fcbfe3441c535aca5d6",
}

CTODAY_ENTRY = 0x00BCD9CC
PREFIX_REFERENCE = (0x00BD0014, 0x00BD0018)
PREFIX_STORAGE = 0x01E6C258
EXPECTED_PREFIX = "gd"
EXPECTED_EFFECTS = [5.0, 0.0, 3.0, 0.0, 4.0, 4.0, 4.0, 4.0, 1.0, -0.25, 4.0, 6.0]

EXPECTED_RAW_WORDS = {
    0x00BCFFE8: 0xF9405275,  # load root.rooteffect (+0xA0)
    0x00BCFFF0: 0x52800016,  # initialize i = 0
    0x00BCFFF4: 0xB9401AA8,  # load rootEffect.Length
    0x00BCFFFC: 0x5400428A,  # loop-end comparison
    0x00BD0000: 0xF9405A74,  # load root.sf (+0xB0)
    0x00BD000C: 0x940E2554,  # Int32.ToString
    0x00BD0014: 0x900094E8,  # literal-slot ADRP
    0x00BD0018: 0x91096108,  # literal-slot ADD -> +0x258
    0x00BD0024: 0x94089192,  # String.Concat
    0x00BD0038: 0x97FD6CD4,  # mydicint.get_Item
    0x00BD0058: 0xF941A909,  # load dns.gongdeeffect (+0x350)
    0x00BD007C: 0x9E220280,  # convert Int64 to Single
    0x00BD0084: 0xBD402121,  # load coefficient[i]
    0x00BD0088: 0x1E200820,  # Single multiply
    0x00BD0090: 0xBD002120,  # store root.rooteffect[i]
    0x00BD0094: 0x11000516,  # increment loop index
    0x00BD00A0: 0xB5FFFAB5,  # loop back
    0x00BE0504: 0x52800161,  # allocate length 11
    0x00BE0508: 0x97F9D12F,  # newarr Single
    0x00BE0514: 0xF80A0C01,  # assign root.rooteffect (+0xA0)
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_word(binary: bytes, address: int, segments: list[tuple[int, int, int, str]]) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def require_fields(text: str, patterns: list[str], description: str) -> None:
    missing = [pattern for pattern in patterns if not re.search(pattern, text)]
    if missing:
        raise ValueError(f"{description} field evidence changed: {missing!r}")


def main() -> None:
    sources = {
        "unityframework": UNITY,
        "metadata": METADATA,
        "root_isil": ROOT_ISIL,
        "mydicint_isil": MYDICINT_ISIL,
        "root_fields": ROOT_FIELDS,
        "dns_fields": DNS_FIELDS,
        "mydicint_fields": MYDICINT_FIELDS,
        "static_candidates": STATIC_CANDIDATES,
    }
    digests = {name: sha256(path) for name, path in sources.items()}
    for name, expected in EXPECTED_HASHES.items():
        if digests[name] != expected:
            raise ValueError(f"{name} digest does not match the inspected 1.368 build: {digests[name]}")

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    mydicint_text = MYDICINT_ISIL.read_text(encoding="utf-8")
    root_fields = ROOT_FIELDS.read_text(encoding="utf-8")
    dns_fields = DNS_FIELDS.read_text(encoding="utf-8")
    mydicint_fields = MYDICINT_FIELDS.read_text(encoding="utf-8")
    segments = macho_segments(binary)

    ctoday = parse_isil_method(root_text, "System.Void ctoday()")
    constructor = parse_isil_method(root_text, "System.Void .ctor()")
    ctoday_ops = dict(ctoday)
    constructor_ops = dict(constructor)
    expected_ctoday_ops = {
        0x00BCFFE8: "LDR X21, [X19 + 0xA0]",
        0x00BCFFF0: "MOVZ W22, 0x0",
        0x00BCFFF4: "LDR W8, [X21 + 0x18]",
        0x00BD0000: "LDR X20, [X19 + 0xB0]",
        0x00BD000C: "BL 0xF5955C",
        0x00BD0014: "ADRP X8, 0x129C000",
        0x00BD0018: "ADD X8, X8, 0x258",
        0x00BD0024: "BL 0xDF466C",
        0x00BD0038: "BL 0xB2B388",
        0x00BD0058: "LDR X9, [X8 + 0x350]",
        0x00BD007C: "SCVTF S0, X20",
        0x00BD0088: "FMUL S0, S1, S0",
        0x00BD0090: "STR S0, [X9 + 0x20]",
        0x00BD0094: "ADD W22, W8, 0x1",
        0x00BD00A0: "CBNZ X21, 0xBCFFF4",
    }
    for address, expected in expected_ctoday_ops.items():
        if ctoday_ops.get(address) != expected:
            raise ValueError(f"root.ctoday ISIL changed at {address:#x}: {ctoday_ops.get(address)!r}")
    expected_constructor_ops = {
        0x00BE0504: "MOVZ W1, 0xB",
        0x00BE0508: "BL 0xA549C4",
        0x00BE0514: "STR X1, [X0 + 0xA0]!",
    }
    for address, expected in expected_constructor_ops.items():
        if constructor_ops.get(address) != expected:
            raise ValueError(f"root constructor ISIL changed at {address:#x}: {constructor_ops.get(address)!r}")

    observed_words = {address: read_word(binary, address, segments) for address in EXPECTED_RAW_WORDS}
    if observed_words != EXPECTED_RAW_WORDS:
        raise ValueError("root.ctoday/root constructor ARM64 instruction words changed")
    call_targets = {
        "int32_to_string": branch_target(binary, segments, 0x00BD000C),
        "string_concat": branch_target(binary, segments, 0x00BD0024),
        "mydicint_get_item": branch_target(binary, segments, 0x00BD0038),
        "new_single_array": branch_target(binary, segments, 0x00BE0508),
    }
    expected_targets = {
        "int32_to_string": 0x00F5955C,
        "string_concat": 0x00DF466C,
        "mydicint_get_item": 0x00B2B388,
        "new_single_array": 0x00A549C4,
    }
    if call_targets != expected_targets:
        raise ValueError(f"root.ctoday call targets changed: {call_targets!r}")

    prefix_storage = add_target(
        binary,
        PREFIX_REFERENCE[1],
        8,
        adrp_target(binary, PREFIX_REFERENCE[0], 8),
    )
    if prefix_storage != PREFIX_STORAGE:
        raise ValueError(f"root.ctoday prefix storage address changed: {prefix_storage:#x}")
    prefix = read_literal(binary, metadata, prefix_storage, segments)
    if prefix["value"] != EXPECTED_PREFIX:
        raise ValueError(f"root.ctoday indexed prefix changed: {prefix['value']!r}")
    require_fields(root_fields, [
        r"Single\[\] rooteffect; //Field offset: 0xA0",
        r"mydicint sf; //Field offset: 0xB0",
    ], "root")
    require_fields(dns_fields, [r"Single\[\] gongdeeffect; //Field offset: 0x350"], "dns")
    require_fields(mydicint_fields, [r"Dictionary<String, Int64> re; //Field offset: 0x10"], "mydicint")

    get_item = parse_isil_method(mydicint_text, "System.Int64 get_Item(System.String i)")
    get_item_ops = dict(get_item)
    if get_item_ops.get(0x00B2B428) != "MOVZ X0, 0x0" or get_item_ops.get(0x00B2B43C) != "RET":
        raise ValueError("mydicint.get_Item missing-key zero return changed")

    candidates = json.loads(STATIC_CANDIDATES.read_text(encoding="utf-8"))
    effect = next((row for row in candidates["direct_field_candidates"] if row["name"] == "gongdeeffect"), None)
    if effect is None or effect["native_field_offset"] != "0x350" or effect["native_array_length"] != 12:
        raise ValueError("dns.gongdeeffect static-field/array evidence changed")
    if effect["typed_values"] != EXPECTED_EFFECTS:
        raise ValueError("dns.gongdeeffect coefficient values changed")

    result = {
        "schema_version": 1,
        "checked_at": date.today().isoformat(),
        "status": "PASS_HASH_PINNED_ROOT_CTODAY_GD_PREFIX_AND_CACHE_TIMING",
        "target": {
            "application": "/Applications/建立门派.app",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": digests["unityframework"],
            "metadata_sha256": digests["metadata"],
        },
        "sources": {
            name: {"path": path.relative_to(PROJECT).as_posix() if path.is_relative_to(PROJECT) else str(path), "sha256": digests[name]}
            for name, path in sources.items()
        },
        "native_rule": {
            "method": "root.ctoday",
            "method_address": hex(CTODAY_ENTRY),
            "formula": "root.rooteffect[i] = float32(dns.gongdeeffect[i] * float32(root.sf[\"gd\" + i.ToString()]))",
            "loop_bound": "root.rooteffect.Length; root constructor allocates Single[11], so indexes are 0 through 10",
            "missing_sf_key": "mydicint.get_Item returns Int64 zero when the key is absent",
            "fields": {
                "root.rooteffect": "+0xA0",
                "root.sf": "+0xB0",
                "dns.gongdeeffect": "static +0x350",
            },
            "prefix": {
                "value": prefix["value"],
                "literal_index": prefix["literal_index"],
                "usage_handle": prefix["encoded_usage"],
                "reference_instructions": [hex(address) for address in PREFIX_REFERENCE],
                "storage_address": hex(PREFIX_STORAGE),
            },
            "coefficient_values": EXPECTED_EFFECTS,
            "instruction_words": {hex(address): hex(word) for address, word in observed_words.items()},
            "call_targets": {name: hex(address) for name, address in call_targets.items()},
        },
        "cache_timing": {
            "constructor": "root..ctor allocates a new Single[11] and stores it at root+0xA0; CLR array elements begin at zero",
            "load": "loadgame restores dictionaries and reaches preloopgame/showlrect, with no root.ctoday call before the first processed xun",
            "first_processed_xun": "root.ctoday writes gd0..gd10 effects near its end, after person processing; mainloop0 then calls showlrect0 and root.addday",
            "prototype": "Native import begins with an exact zero cache, then refreshes the full vector after xun processing and before addday/dayevent behavior",
        },
        "implementation": {
            "module": "src/native-save-import.mjs and src/game.mjs",
            "behavior": "Imported saves start with a known constructor-zero vector. After each processed xun, the prototype reads only gd0 through gd10, defaults absent keys to zero, applies Single conversions and multiplication, and marks the cache unknown if map completeness or integer precision is unavailable.",
            "prototype_merit_board": "The local breakthrough merit action remains an explicit formula override until its native sf writer is mapped.",
        },
        "limitations": [
            "This confirms the static cache formula and scheduling from the pinned 1.368 build; it does not prove pixel parity or controlled runtime equality against the original app.",
            "Unsafe Int64 values outside JavaScript's safe-integer range remain unknown rather than being rounded.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS_HASH_PINNED_ROOT_CTODAY_GD_PREFIX_AND_CACHE_TIMING")


if __name__ == "__main__":
    main()
