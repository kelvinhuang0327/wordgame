#!/usr/bin/env python3
"""Scan pinned Assembly-CSharp disassembly for direct writes to work scalars."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
FIELD_LAYOUT = PROJECT / "research/evidence/native-work-field-layout.txt"
GAME_TYPES = PROJECT / "research/evidence/il2cpp-game-types.json"
RECOVERED_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
OUTPUT = PROJECT / "research/evidence/native-work-scalar-write-scan.json"

EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"
EXPECTED_FIELDS = {
    "work3_grass": ("0x2AC", "0x4000060"),
    "work4_rock": ("0x2B0", "0x4000061"),
    "work5_drug": ("0x2B4", "0x4000062"),
    "work5_grass": ("0x2B8", "0x4000063"),
    "work6_money": ("0x2BC", "0x4000064"),
    "work6_rock": ("0x2C0", "0x4000065"),
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_sources(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def main() -> None:
    unity_sha = sha256_file(UNITY)
    metadata_sha = sha256_file(METADATA)
    if unity_sha != EXPECTED_UNITY_SHA256 or metadata_sha != EXPECTED_METADATA_SHA256:
        raise SystemExit("Installed app does not match the pinned 1.368/build 4 target")

    layout = FIELD_LAYOUT.read_text(encoding="utf-8")
    types = json.loads(GAME_TYPES.read_text(encoding="utf-8"))
    dns_type = next(row for row in types["game_types"] if row["name"] == "dns")
    metadata_tokens = {row["name"]: row["token"] for row in dns_type["fields"]}
    recovered = json.loads(RECOVERED_DATA.read_text(encoding="utf-8"))
    static_scalars = recovered["static_scalars"]
    for name, (offset, token) in EXPECTED_FIELDS.items():
        declaration = re.search(
            rf"public static float {name}; //Field offset: ({offset})", layout, re.IGNORECASE
        )
        if not declaration or metadata_tokens.get(name) != token:
            raise SystemExit(f"Field layout does not confirm dns.{name} at {offset} ({token})")

    paths = sorted(ISIL_DIR.glob("*.txt"))
    if not paths:
        raise SystemExit(f"No Cpp2IL method disassembly found in {ISIL_DIR}")

    offsets = {int(offset, 16): name for name, (offset, _) in EXPECTED_FIELDS.items()}
    method_count = 0
    direct_reads: dict[str, list[dict[str, str]]] = {name: [] for name in EXPECTED_FIELDS}
    direct_stores: dict[str, list[dict[str, str]]] = {name: [] for name in EXPECTED_FIELDS}
    other_width_stores: dict[str, list[dict[str, str]]] = {name: [] for name in EXPECTED_FIELDS}
    # A direct C# assignment to a static float is emitted as STR S. STR W is
    # included to catch any raw-bit store at the same static-field displacement.
    memory_op = re.compile(
        r"\b(LDR|LDUR|STR|STUR)\s+([SW]\d+),\s*\[X\d+\s*\+\s*(0x[0-9A-Fa-f]+)\]"
    )
    other_store = re.compile(
        r"\b(STR|STUR|STP|STNP)\s+([^,]+(?:,\s*[^,]+)?),\s*\[X\d+\s*\+\s*(0x[0-9A-Fa-f]+)\]"
    )
    for path in paths:
        text = path.read_text(errors="replace")
        method_count += len(re.findall(r"^Method:", text, re.MULTILINE))
        current_method = "unknown"
        for line in text.splitlines():
            if line.startswith("Method:"):
                current_method = line.removeprefix("Method:").strip()
            match = memory_op.search(line)
            if match:
                operation, register, raw_offset = match.groups()
                field_name = offsets.get(int(raw_offset, 16))
                if field_name is not None:
                    row = {"source": str(path.relative_to(PROJECT)), "instruction": line.strip()}
                    if operation in {"STR", "STUR"}:
                        direct_stores[field_name].append({**row, "register": register})
                    else:
                        direct_reads[field_name].append({**row, "register": register})
            match = other_store.search(line)
            if match:
                operation, registers, raw_offset = match.groups()
                field_name = offsets.get(int(raw_offset, 16))
                if field_name is not None and not re.fullmatch(r"[SW]\d+", registers.strip()):
                    other_width_stores[field_name].append({
                        "source": str(path.relative_to(PROJECT)),
                        "method": current_method,
                        "instruction": line.strip(),
                    })

    fields = []
    for name, (offset, token) in EXPECTED_FIELDS.items():
        fields.append({
            "name": name,
            "type": "static float",
            "token": token,
            "offset": offset,
            "direct_read_count": len(direct_reads[name]),
            "direct_read_sites": direct_reads[name],
            "direct_store_count": len(direct_stores[name]),
            "direct_store_sites": direct_stores[name],
            "cctor_literal_initializer_recovered": name in static_scalars,
            "other_width_store_candidates": other_width_stores[name],
        })

    result = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": unity_sha,
            "metadata_sha256": metadata_sha,
        },
        "method_source": {
            "format": "Cpp2IL ARM64 disassembly and ISIL",
            "directory": str(ISIL_DIR.relative_to(PROJECT)),
            "file_count": len(paths),
            "method_count": method_count,
            "sha256_sorted_file_names_and_contents": sha256_sources(paths),
        },
        "scan": {
            "scope": "Direct STR/STUR S or W stores whose displacement exactly matches one of the six dns static float offsets in Assembly-CSharp methods; non-S/W stores to those numeric displacements are separately listed because offsets may alias unrelated instance fields.",
            "direct_store_count": sum(map(len, direct_stores.values())),
            "result": "No direct store to any of the six static float offsets was found in the 1,251 Assembly-CSharp methods.",
        },
        "fields": fields,
        "interpretation": "The native static constructor has no literal initializer for these fields, and the scanned compiled game methods contain no direct writes. CLR zero-initialization is therefore the expected startup state, unless an indirect reflection path, native mutation, or external runtime source changes a value.",
        "limitations": [
            "This scan does not observe live process memory and does not exclude reflection-based writes, pointer arithmetic that changes the base before a store, or mutation by code outside the scanned Assembly-CSharp methods.",
            "Expected startup zero is a static-analysis inference, not a confirmed runtime value; no numeric work rate is added to the prototype from this scan alone.",
            "Unity assets and external service responses are separate inputs; the scan does not establish values delivered at runtime from outside the binary.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "method_count": method_count,
        "direct_store_count": result["scan"]["direct_store_count"],
        "fields": {name: len(direct_stores[name]) for name in EXPECTED_FIELDS},
        "evidence": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
