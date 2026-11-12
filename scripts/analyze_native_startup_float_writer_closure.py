#!/usr/bin/env python3
"""Trace direct managed calls reachable from fresh-game startup.

This is a bounded static call-graph audit. It proves only that no method in the
resolved direct-call closure contains a direct call to mydicfloat.get_Item or
mydicfloat.set_Item. Indirect calls and addresses absent from the Cpp2IL ISIL
corpus remain unresolved.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import deque
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump"
UNITY = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
OUTPUT = PROJECT / "research/evidence/native-startup-float-writer-closure-analysis.json"

EXPECTED_UNITY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
EXPECTED_METADATA_SHA256 = "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e"
EXPECTED_ISIL_MANIFEST_SHA256 = "583a4a5a0a2b6ccabd23c30bcc9a779fd5f44b9348cdae2c781eb52e41f28867"
FLOAT_SETTER_ENTRY = 0x00B3C234
FLOAT_GETTER_ENTRY = 0x00B3C18C


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def corpus_manifest() -> tuple[list[dict[str, str]], str]:
    rows = []
    for path in sorted(ISIL_DIR.rglob("*.txt")):
        relative = path.relative_to(ISIL_DIR).as_posix()
        rows.append({"path": relative, "sha256": sha256(path.read_bytes())})
    material = "\n".join(f"{row['path']}  {row['sha256']}" for row in rows).encode()
    return rows, sha256(material)


def methods_from_corpus() -> list[dict]:
    methods = []
    method_header = re.compile(r"^Method: (.+)$", re.MULTILINE)
    instruction = re.compile(r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", re.MULTILINE)
    for path in sorted(ISIL_DIR.rglob("*.txt")):
        source = path.read_text(encoding="utf-8")
        headers = list(method_header.finditer(source))
        for index, header in enumerate(headers):
            end = headers[index + 1].start() if index + 1 < len(headers) else len(source)
            body = source[header.end():end]
            instructions = [(int(address, 16), op) for address, op in instruction.findall(body)]
            if not instructions or instructions[0][0] == 0:
                continue
            direct_calls = []
            indirect_calls = []
            for address, op in instructions:
                direct = re.fullmatch(r"BL\s+0x([0-9A-Fa-f]+)", op)
                if direct:
                    direct_calls.append({"site": address, "target": int(direct.group(1), 16)})
                elif re.match(r"BLR(?:A|AB|AA)?\b", op):
                    indirect_calls.append({"site": address, "instruction": op})
            methods.append({
                "file": path.relative_to(ISIL_DIR).as_posix(),
                "signature": header.group(1).strip(),
                "entry": instructions[0][0],
                "instructions": instructions,
                "direct_calls": direct_calls,
                "indirect_calls": indirect_calls,
            })
    return methods


def main() -> None:
    unity_hash = sha256(UNITY.read_bytes())
    metadata_hash = sha256(METADATA.read_bytes())
    if unity_hash != EXPECTED_UNITY_SHA256 or metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError("Installed app UnityFramework or metadata hash changed")

    manifest, manifest_hash = corpus_manifest()
    if manifest_hash != EXPECTED_ISIL_MANIFEST_SHA256:
        raise ValueError(f"Cpp2IL ISIL manifest hash changed: {manifest_hash}")

    methods = methods_from_corpus()
    by_entry = {method["entry"]: method for method in methods}
    if len(by_entry) != len(methods):
        raise ValueError("Cpp2IL method entry addresses are no longer unique")
    roots = [method for method in methods
             if method["file"] == "Assembly-CSharp/root.txt" and method["signature"] == "System.Void startgame()"]
    if len(roots) != 1 or roots[0]["entry"] != 0x00B566D0:
        raise ValueError("root.startgame entry changed")
    start = roots[0]

    reached_entries = set()
    pending = deque([start["entry"]])
    reached_calls = []
    unresolved_direct = []
    indirect_calls = []
    while pending:
        entry = pending.popleft()
        if entry in reached_entries:
            continue
        reached_entries.add(entry)
        method = by_entry[entry]
        for call in method["direct_calls"]:
            edge = {
                "caller": method["signature"],
                "caller_entry": hex(entry),
                "site": hex(call["site"]),
                "target": hex(call["target"]),
            }
            if call["target"] in by_entry:
                reached_calls.append(edge)
                pending.append(call["target"])
            else:
                unresolved_direct.append(edge)
        indirect_calls.extend({
            "caller": method["signature"],
            "caller_entry": hex(entry),
            "site": hex(call["site"]),
            "instruction": call["instruction"],
        } for call in method["indirect_calls"])

    reached = [by_entry[entry] for entry in sorted(reached_entries)]
    setter_sites = [
        {"caller": method["signature"], "caller_entry": hex(method["entry"]), "site": hex(call["site"])}
        for method in reached for call in method["direct_calls"]
        if call["target"] == FLOAT_SETTER_ENTRY
    ]
    getter_sites = [
        {"caller": method["signature"], "caller_entry": hex(method["entry"]), "site": hex(call["site"])}
        for method in reached for call in method["direct_calls"]
        if call["target"] == FLOAT_GETTER_ENTRY
    ]
    float_methods = [method for method in reached if method["file"] == "Assembly-CSharp/mydicfloat.txt"]
    if setter_sites or getter_sites or [method["signature"] for method in float_methods] != ["System.Void .ctor()"]:
        raise ValueError("Resolved startup closure now reaches a mydicfloat getter/setter or extra method")

    report = {
        "status": "PASS_HASH_PINNED_DIRECT_STARTUP_FLOAT_WRITER_CLOSURE",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
            "unityframework_sha256": unity_hash,
            "metadata_sha256": metadata_hash,
        },
        "method_corpus": {
            "directory": ".research-cache/cpp2il-isil/IsilDump",
            "total_bytes": sum((ISIL_DIR / row["path"]).stat().st_size for row in manifest),
            "file_count": len(manifest),
            "method_count": len(methods),
            "manifest_sha256": manifest_hash,
            "per_file_sha256": manifest,
        },
        "entry": {"method": "root.startgame", "address": hex(start["entry"])},
        "direct_call_closure": {
            "resolved_method_count": len(reached),
            "resolved_internal_callsite_count": len(reached_calls),
            "unresolved_corpus_target_callsite_count": len(unresolved_direct),
            "unresolved_corpus_target_counts": _count_targets(unresolved_direct),
            "indirect_callsite_count": len(indirect_calls),
            "reachable_methods": [
                {"file": method["file"], "signature": method["signature"], "entry": hex(method["entry"])}
                for method in reached
            ],
            "mydicfloat_methods": [
                {"signature": method["signature"], "entry": hex(method["entry"])}
                for method in float_methods
            ],
            "mydicfloat_get_item_sites": getter_sites,
            "mydicfloat_set_item_sites": setter_sites,
            "interpretation": "Within the resolved direct-call closure rooted at root.startgame across the full retained Cpp2IL ISIL corpus, only mydicfloat..ctor is reachable; there are no direct calls to mydicfloat.get_Item or mydicfloat.set_Item.",
        },
        "limits": [
            "The 2,720 direct-call sites whose target addresses are absent from the retained Cpp2IL ISIL corpus are not followed; some may be Unity/IL2CPP runtime helpers or native code.",
            "The 96 BLR indirect-call sites are not resolved; virtual dispatch, delegates, Unity callbacks, and later UI/runtime events can mutate state outside this closure.",
            "This analysis does not prove that no other assembly, static initializer, native plugin, or post-start callback writes the float ledger.",
            "No controlled original-app fresh-game interaction was performed.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Verified direct startup closure: {len(reached)} managed methods across {len(manifest)} Cpp2IL ISIL files; no direct mydicfloat getter/setter calls")
    print(f"Boundary: {len(unresolved_direct)} target addresses absent from corpus, {len(indirect_calls)} indirect calls")


def _count_targets(edges: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for edge in edges:
        counts[edge["target"]] = counts.get(edge["target"], 0) + 1
    return dict(sorted(counts.items()))


if __name__ == "__main__":
    main()
