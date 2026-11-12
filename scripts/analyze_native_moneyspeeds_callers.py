#!/usr/bin/env python3
"""Pin moneyspeeds marker semantics and bound direct-call evidence."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
ISIL_ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump"
OUTPUT = PROJECT / "research/evidence/native-moneyspeeds-callsite-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
}
METHOD = "System.String moneyspeeds()"
ENTRY = 0x00B66248
EXPECTED_REFERENCES = {
    "moneyspeed": [0x00B66270, 0x00B662A4],
    "  ▲▲": [0x00B6627C, 0x00B662C4],
    "  ▼▼": [0x00B66264, 0x00B662E0],
    "": [0x00B66288, 0x00B662F8],
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    for name, path in {
        "unityframework": UNITY,
        "metadata": METADATA,
        "root_isil": ISIL_ROOT,
    }.items():
        actual = sha256(path)
        if actual != EXPECTED_SHA256[name]:
            raise ValueError(f"{name} digest changed: {actual}")

    sys.path.insert(0, str(PROJECT / "scripts"))
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from decode_native_retarspeed_xrefs import find_direct_bl, parse_instruction_sections
    from extract_static_game_data import macho_segments

    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_text = ISIL_ROOT.read_text(encoding="utf-8")
    method = parse_isil_method(root_text, METHOD)
    if not method or method[0][0] != ENTRY:
        raise ValueError("moneyspeeds method entry changed")

    references = scan_literal_references(binary, metadata, macho_segments(binary), method)
    references_by_name: dict[str, list[int]] = {}
    for reference in references:
        references_by_name.setdefault(reference["value"], []).append(
            int(reference["reference_instructions"][0], 16)
        )
    actual_references = {
        name: sorted(references_by_name.get(name, []))
        for name in EXPECTED_REFERENCES
    }
    if actual_references != {name: sorted(sites) for name, sites in EXPECTED_REFERENCES.items()}:
        raise ValueError(f"moneyspeeds literal references changed: {actual_references!r}")

    sections = parse_instruction_sections(binary)
    executable_sections = [
        section for section in sections
        if int(section["flags"]) & 0x80000400 and int(section["size"])
    ]
    direct_callers = find_direct_bl(binary, executable_sections, ENTRY)
    if direct_callers:
        raise ValueError(f"new direct BL caller(s) found: {[hex(site) for site in direct_callers]}")

    text_files = sorted(ISIL_DIR.rglob("*.txt"))
    isil_matches = []
    for path in text_files:
        for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if "moneyspeeds" in line:
                isil_matches.append({
                    "path": str(path.relative_to(PROJECT)),
                    "line": line_number,
                    "text": line.strip(),
                })
    if isil_matches != [{
        "path": str(ISIL_ROOT.relative_to(PROJECT)),
        "line": next(i for i, line in enumerate(root_text.splitlines(), 1) if line == f"Method: {METHOD}"),
        "text": f"Method: {METHOD}",
    }]:
        raise ValueError(f"unexpected moneyspeeds ISIL matches: {isil_matches[:5]!r}")

    result = {
        "status": "PASS_HASH_PINNED_MONEYSPEED_MARKER_SEMANTICS_NO_DIRECT_CALLER",
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
        },
        "authority": "shipped-artifact",
        "confidence": "derived for method semantics and absence of direct BL; runtime UI binding remains unknown",
        "sources": {
            "unityframework": {"path": str(UNITY), "sha256": EXPECTED_SHA256["unityframework"]},
            "metadata": {"path": str(METADATA), "sha256": EXPECTED_SHA256["metadata"]},
            "root_isil": {"path": str(ISIL_ROOT.relative_to(PROJECT)), "sha256": EXPECTED_SHA256["root_isil"]},
        },
        "method": {
            "signature": "root.moneyspeeds()",
            "entry": hex(ENTRY),
            "input_key": "moneyspeed",
            "marker_rule": {"positive": "  ▲▲", "negative": "  ▼▼", "zero": ""},
            "literal_reference_sites": {
                name: [hex(site) for site in sites]
                for name, sites in actual_references.items()
            },
            "sign_branch": "Compare the retrieved float with zero; positive returns up markers, negative returns down markers, and zero returns an empty string.",
        },
        "callers": {
            "direct_bl_scan": {
                "architecture": "arm64",
                "executable_sections_scanned": len(executable_sections),
                "direct_bl_callers": [],
                "scope": "all file-backed Mach-O sections marked as containing instructions",
            },
            "managed_isil_search": {
                "text_files_scanned": len(text_files),
                "matches": isil_matches,
                "direct_call_site_found": False,
            },
            "status": "NO_DIRECT_CALLER_FOUND",
        },
        "conclusion": "moneyspeeds marker semantics are pinned, but no direct caller is present in the scanned native code sections or managed ISIL text corpus. The screenshot's money markers cannot yet be bound to this method or moneyspeed at runtime.",
        "limitations": [
            "The direct BL scan does not find indirect calls, delegate construction, reflection, or calls from code outside the scanned UnityFramework.",
            "The ISIL text search only covers the available Cpp2IL text dumps.",
            "No controlled original-app capture pairs visible money markers with the saved moneyspeed value.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "direct_bl_callers": len(direct_callers),
        "executable_sections_scanned": len(executable_sections),
        "isil_text_files_scanned": len(text_files),
        "isil_matches": len(isil_matches),
        "output": str(OUTPUT.relative_to(PROJECT)),
        "sha256": sha256(OUTPUT),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
