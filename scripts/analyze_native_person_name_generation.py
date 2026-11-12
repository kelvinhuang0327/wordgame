#!/usr/bin/env python3
"""Verify root.creatname's native name pools, selector, and assignment order."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from decode_native_calendar import decode_global_string
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    u32,
)

PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
IMPLEMENTATION = PROJECT / "src/native-person-names.mjs"
OUTPUT = PROJECT / "research/evidence/native-person-name-generation-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-name-generation-disassembly.txt"

EXPECTED_HASHES = {
    "UnityFramework": EXPECTED_UNITY_SHA256,
    "global-metadata.dat": EXPECTED_METADATA_SHA256,
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "dns.txt": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "resources.assets-40-af.json": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

NAME_STRING_SITES = {
    "allnamel": (0x00B558AC, 0x00B558B0, 8, 0x01E68AB0, "allnamel"),
    "allnamef": (0x00B55968, 0x00B5596C, 8, 0x01E68AA0, "allnamef"),
    "allnamef1": (0x00B5598C, 0x00B55990, 8, 0x01E68AA8, "allnamef1"),
    "split_delimiter": (0x00B558C4, 0x00B558C8, 22, 0x01E595F0, ","),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def disassembly_instructions(body: str) -> dict[int, str]:
    disassembly = body.split("\nISIL:", 1)[0]
    found: dict[int, str] = {}
    for line in disassembly.splitlines():
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line)
        if match:
            found[int(match.group(1), 16)] = match.group(2)
    return found


def isil_random_calls(body: str) -> list[dict[str, str]]:
    isil = body.split("\nISIL:\n", 1)[1]
    calls = []
    for line in isil.splitlines():
        match = re.match(r"\s*(\d+)\s+Call (Random\.(?:Range|get_value))(?:, (.*))?$", line)
        if match:
            calls.append({"isil_index": int(match.group(1)), "method": match.group(2),
                          "arguments": match.group(3) or ""})
    return calls


def evidence_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT))
    except ValueError:
        return str(path)


def main() -> None:
    paths = {
        "UnityFramework": UNITY,
        "global-metadata.dat": METADATA,
        "root.txt": ROOT_DUMP,
        "dns.txt": DNS_DUMP,
        "person.cs": PERSON_FIELDS,
        "resources.assets-40-af.json": LOCALIZATION,
    }
    sources = {name: path.read_bytes() for name, path in paths.items()}
    hashes = {name: sha256(data) for name, data in sources.items()}
    for name, expected in EXPECTED_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    root_text = sources["root.txt"].decode("utf-8")
    dns_text = sources["dns.txt"].decode("utf-8")
    person_fields = sources["person.cs"].decode("utf-8")
    localization = json.loads(sources["resources.assets-40-af.json"])
    creator = method_body(root_text, "person creatperson(System.Int32 type, System.Int32 level)")
    name_method = method_body(root_text, "System.Void creatname(person p0, System.Int32 type)")
    face_method = method_body(dns_text, "System.Int32[] randomface(System.Int32 type, System.Int32 pid)")
    creator_ins = disassembly_instructions(creator)
    name_ins = disassembly_instructions(name_method)
    face_ins = disassembly_instructions(face_method)

    binary = sources["UnityFramework"]
    metadata = sources["global-metadata.dat"]
    segments = macho_segments(binary)
    call_edges = [
        (0x00B55C10, 0x00B2BB2C, "root.creatperson → dns.randomface"),
        (0x00B55C40, 0x00B557DC, "root.creatperson → root.creatname"),
        (0x00B55900, 0x0148D1A0, "root.creatname first Regex.Split"),
        (0x00B55918, 0x016E6780, "root.creatname first Random.Range"),
        (0x00B559D0, 0x0148D1A0, "root.creatname second Regex.Split"),
        (0x00B559E8, 0x016E6780, "root.creatname second Random.Range"),
    ]
    for pc, expected, label in call_edges:
        actual = branch_target(binary, segments, pc)
        if actual != expected:
            raise ValueError(f"{label} target changed: expected {expected:#x}, got {actual:#x}")

    if creator_ins.get(0x00B55C10) != "BL 0xB2BB2C" or creator_ins.get(0x00B55C40) != "BL 0xB557DC":
        raise ValueError("root.creatperson no longer calls randomface before creatname at the pinned sites")
    if name_ins.get(0x00B55948) != "CMP W20, 0x3" or name_ins.get(0x00B5594C) != "B.NE 0xB55974":
        raise ValueError("root.creatname type==3 name-pool branch changed")
    if name_ins.get(0x00B55938) != "STR X1, [X0 + 0x18]!":
        raise ValueError("root.creatname no longer stores namel at person +0x18")
    if name_ins.get(0x00B55A00) != "STR X1, [X19 + 0x20]!":
        raise ValueError("root.creatname no longer stores namef at person +0x20")
    for field_name, offset in (("namel", "0x18"), ("namef", "0x20")):
        if not re.search(rf"public string {field_name}; //Field offset: {offset}\b", person_fields):
            raise ValueError(f"person.{field_name} field declaration or offset changed")

    decoded_strings = {
        name: decode_global_string(binary, metadata, segments, name, site)
        for name, site in NAME_STRING_SITES.items()
    }
    table_stats = {}
    for key in ("allnamel", "allnamef", "allnamef1"):
        value = localization.get(key)
        if not isinstance(value, str) or not value:
            raise ValueError(f"Traditional Chinese asset is missing name list {key}")
        entries = value.split(",")
        if any(not entry or entry != entry.strip() for entry in entries):
            raise ValueError(f"{key} contains an empty or padded entry; native comma-split semantics need review")
        table_stats[key] = {
            "entries": len(entries),
            "unique_entries": len(set(entries)),
            "duplicates_preserved": len(entries) - len(set(entries)),
            "value_sha256": sha256(value.encode("utf-8")),
        }

    implementation_text = IMPLEMENTATION.read_text(encoding="utf-8")
    for key in ("allnamel", "allnamef", "allnamef1"):
        match = re.search(rf"^  {key}: Object\.freeze\((\[[^\n]*\])\),$", implementation_text, re.M)
        if not match or json.loads(match.group(1)) != localization[key].split(","):
            raise ValueError(f"Prototype name pool {key} differs from the source localization list")

    name_random_calls = isil_random_calls(name_method)
    face_random_calls = isil_random_calls(face_method)
    creator_random_calls = isil_random_calls(creator)
    if len(name_random_calls) != 2 or [call["method"] for call in name_random_calls] != ["Random.Range", "Random.Range"]:
        raise ValueError(f"Expected exactly two ordered Random.Range calls in root.creatname, got {name_random_calls}")

    report = {
        "schema_version": 1,
        "target": {
            "bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": 4,
            "architecture": "arm64", "unityframework_sha256": hashes["UnityFramework"],
            "metadata_sha256": hashes["global-metadata.dat"],
        },
        "analysis": {
            "call_order": [
                {"caller": "root.creatperson", "callee": "dns.randomface", "call_va": "0x00B55C10"},
                {"caller": "root.creatperson", "callee": "root.creatname", "call_va": "0x00B55C40"},
            ],
            "name_generation": {
                "method": "root.creatname(person p0, Int32 type)",
                "type_selector": {"comparison": "type == 3", "true_pool": "allnamef", "false_pool": "allnamef1"},
                "separator": decoded_strings["split_delimiter"],
                "name_fields": {"namel": {"person_field_offset": "0x18", "source_key": "allnamel"},
                                 "namef": {"person_field_offset": "0x20", "source_key": "type == 3 ? allnamef : allnamef1"}},
                "draws_in_order": [
                    {"method": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)",
                     "site_va": "0x00B55918", "arguments": [0, "allnamel entry count"], "result": "namel"},
                    {"method": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)",
                     "site_va": "0x00B559E8", "arguments": [0, "selected given-name entry count"], "result": "namef"},
                ],
                "source_tables": table_stats,
            },
            "preceding_face_generation": {
                "method": "dns.randomface(Int32 type, Int32 pid)",
                "direct_random_call_site_count": len(face_random_calls),
                "call_site_semantics": "the companion native-person-face-generation analysis verifies the 18 valid-path draws for types 3 and 4",
            },
            "other_direct_creator_random_calls": creator_random_calls,
            "raw_instruction_words": {
                hex(pc): hex(u32(binary, file_offset_for_va(segments, pc, 4)))
                for pc, _, _ in call_edges
            },
        },
        "evidence": {
            "sources": {name: {"path": evidence_path(path), "sha256": hashes[name]}
                        for name, path in paths.items()},
            "decoded_string_literals": decoded_strings,
            "prototype_helper": str(IMPLEMENTATION.relative_to(PROJECT)),
        },
        "limitations": [
            "This report focuses on the name pools and selector; dns.randomface's face tables, 22-slot vector, and valid-path draw count are covered by native-person-face-generation-analysis.json.",
            "root.creatperson contains additional branch-dependent random calls; Unity's global RNG state/call-order parity is not established.",
            "The helper reproduces name-pool selection and field assignment when given bounded integer draws, but it is not wired to a native-equivalent recruitment trigger or seeded roster.",
            "No original-app runtime comparison was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    disassembly = f"""Native person name generation — static evidence
Target: 建立门派 1.368 build 4, ARM64
UnityFramework SHA-256: {hashes['UnityFramework']}
Static analysis only; no original-app runtime comparison.

Call order:
  root.creatperson @ 0x00B55A30 calls dns.randomface @ 0x00B2BB2C at 0x00B55C10,
  then root.creatname @ 0x00B557DC at 0x00B55C40.

root.creatname:
  - reads the `allnamel` comma-separated list and selects one entry with
    Random.Range(0, entryCount), storing it in person.namel at +0x18;
  - if type == 3, reads `allnamef`; otherwise it reads `allnamef1`;
  - selects one given-name entry with a second Random.Range(0, entryCount),
    storing it in person.namef at +0x20.
  - the split delimiter resolves from the raw ARM64 IL2CPP string-literal
    handle to a comma.

Traditional Chinese source-list sizes:
  allnamel: {table_stats['allnamel']['entries']} entries
  allnamef: {table_stats['allnamef']['entries']} entries
  allnamef1: {table_stats['allnamef1']['entries']} entries
  Duplicate values are preserved because they contribute to native index weight.

The corresponding prototype helper is src/native-person-names.mjs. The helper
accepts an injected bounded-int range provider; its default Math.random source
does not claim Unity global RNG parity. dns.randomface's face vector and its 18
valid-path draws are separately modeled; other root.creatperson RNG draws and
the global Unity random state remain unresolved.

Reproduce with: python3 scripts/analyze_native_person_name_generation.py
"""
    DISASSEMBLY_OUTPUT.write_text(disassembly, encoding="utf-8")
    print(json.dumps({
        "status": "PASS_STATIC_NAME_TABLE_AND_SELECTOR_MAPPING",
        "name_pool_entries": {key: stats["entries"] for key, stats in table_stats.items()},
        "root_creatname_random_range_calls": len(name_random_calls),
        "preceding_dns_randomface_call_sites": len(face_random_calls),
        "evidence": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
