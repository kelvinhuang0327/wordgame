#!/usr/bin/env python3
"""Derive initial time for new-game paths that reach root.startgame."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

from decode_native_calendar import STRING_REFERENCE_SITES, decode_global_string
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sha256,
    sign_extend,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
MYDICINT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt"
LOADGAME_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt"
ANALYSIS_OUTPUT = PROJECT / "research/evidence/native-time-initial-state-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-time-initial-state-disassembly.txt"

EXPECTED_ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_MYDICINT_DUMP_SHA256 = "3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989"
EXPECTED_LOADGAME_DUMP_SHA256 = "be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292"
TIME_KEY_GLOBAL_VA = 0x01E70D58

RAW_WORDS = {
    0x00B4F508: 0x97FFB676,  # varinit constructs mydicint
    0x00B4F510: 0xF80A8C14,  # stores it at root+0xA8
    0x00B59524: 0x97FFD64B,  # startgame9 calls varinit
    0x00B595B0: 0x17FFF448,  # startgame9 branches to startgame
    0x00B5700C: 0x97FFDF91,  # startgame also calls varinit
    0x00B2B3EC: 0x340001E0,  # missing-key branch in mydicint.get_Item
    0x00B2B428: 0xD2800000,  # missing-key result is integer zero
}


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def method_block(source: str, signature: str) -> str:
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines) if line == f"Method: {signature}"), None)
    if start is None:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def require_instruction(block: str, address: int, expected: str) -> None:
    match = re.search(rf"^\s*{address:#010x}\s+(.+)$", block, re.M | re.I)
    if not match or match.group(1).strip() != expected:
        actual = match.group(1).strip() if match else "missing"
        raise ValueError(f"Expected {address:#010x} {expected}, found {actual}")


def method_range(block: str) -> tuple[int, int]:
    disassembly = block.split("Disassembly:", 1)[1].split("ISIL:", 1)[0]
    addresses = [int(value, 16) for value in re.findall(r"^\s*(0x[0-9A-Fa-f]+)\s", disassembly, re.M)]
    if not addresses:
        raise ValueError("Method has no disassembly addresses")
    return min(addresses), max(addresses) + 4


def scan_time_handle_references(binary: bytes, segments: list[tuple[int, int, int, str]]) -> list[int]:
    """Find file-backed ADRP/ADD pairs that resolve directly to the time key handle."""
    hits = []
    for vmaddr, filesize, fileoff, name in segments:
        if name != "__TEXT":
            continue
        for relative_offset in range(0, filesize - 7, 4):
            word = struct.unpack_from("<I", binary, fileoff + relative_offset)[0]
            if word & 0x9F000000 != 0x90000000:
                continue
            register = word & 31
            immediate = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
            page = ((vmaddr + relative_offset) & ~0xFFF) + (sign_extend(immediate, 21) << 12)
            next_word = struct.unpack_from("<I", binary, fileoff + relative_offset + 4)[0]
            if (next_word & 0xFFC00000 != 0x91000000
                    or next_word & 31 != register
                    or (next_word >> 5) & 31 != register):
                continue
            add_immediate = (next_word >> 10) & 0xFFF
            shift = (next_word >> 22) & 1
            if page + (add_immediate << (12 if shift else 0)) == TIME_KEY_GLOBAL_VA:
                hits.append(vmaddr + relative_offset)
    return sorted(hits)


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_text = ROOT_DUMP.read_text()
    mydicint_text = MYDICINT_DUMP.read_text()
    loadgame_text = LOADGAME_DUMP.read_text()
    source_hashes = {
        "unity_framework": (sha256(binary), EXPECTED_UNITY_SHA256),
        "global_metadata": (sha256(metadata), EXPECTED_METADATA_SHA256),
        "cpp2il_root_dump": (sha256(root_text.encode()), EXPECTED_ROOT_DUMP_SHA256),
        "cpp2il_mydicint_dump": (sha256(mydicint_text.encode()), EXPECTED_MYDICINT_DUMP_SHA256),
        "cpp2il_loadgame_dump": (sha256(loadgame_text.encode()), EXPECTED_LOADGAME_DUMP_SHA256),
    }
    for source, (actual, expected) in source_hashes.items():
        if actual != expected:
            raise ValueError(f"{source} SHA-256 changed: expected {expected}, got {actual}")

    segments = macho_segments(binary)
    raw_words = {}
    for address, expected in RAW_WORDS.items():
        actual = read_word(binary, segments, address)
        if actual != expected:
            raise ValueError(f"ARM64 instruction changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        raw_words[address] = actual

    # Resolve the actual `time` string-literal handle from the shipped bytes and metadata.
    time_ref = (0x00BD0A04, 0x00BD0A08, 0, TIME_KEY_GLOBAL_VA, "time")
    decoded_time = decode_global_string(binary, metadata, segments, "time_addday", time_ref)
    if decoded_time["global_va"] != hex(TIME_KEY_GLOBAL_VA):
        raise ValueError("Resolved time handle changed")

    addday_site = STRING_REFERENCE_SITES["time_addday"]
    if decode_global_string(binary, metadata, segments, "time_addday", addday_site)["literal"] != "time":
        raise ValueError("root.addday time literal did not resolve")
    redate_site = STRING_REFERENCE_SITES["time_redate"]
    if decode_global_string(binary, metadata, segments, "time_redate", redate_site)["literal"] != "time":
        raise ValueError("root.redate time literal did not resolve")

    root_methods = {
        "varinit": method_block(root_text, "System.Void varinit()"),
        "startgame9": method_block(root_text, "System.Void startgame9()"),
        "startgame": method_block(root_text, "System.Void startgame()"),
        "newgame": method_block(root_text, "System.Void newgame()"),
    }
    varinit_isil = root_methods["varinit"].split("ISIL:", 1)[1]
    startgame9_isil = root_methods["startgame9"].split("ISIL:", 1)[1]
    startgame_isil = root_methods["startgame"].split("ISIL:", 1)[1]
    if "Call mydicint..ctor" not in varinit_isil or "Move [X0+168], X20" not in varinit_isil:
        raise ValueError("root.varinit no longer constructs mydicint into root+0xA8")
    if not (startgame9_isil.index("Call root.varinit") < startgame9_isil.index("Call root.startgame")):
        raise ValueError("root.startgame9 call order changed")
    if "Call root.startgame" not in root_methods["newgame"]:
        raise ValueError("root.newgame no longer calls root.startgame")
    if "Call root.varinit" not in startgame_isil:
        raise ValueError("root.startgame no longer calls root.varinit")

    # Both ways into an active game refresh the date before a processed xun:
    # fresh-game confirmation goes through disstartgame -> startgame1, while
    # loading a save goes through the loadgame coroutine -> preloopgame.
    startup_methods = {
        "disstartgame": method_block(root_text, "System.Void disstartgame()"),
        "startgame1": method_block(root_text, "System.Void startgame1()"),
        "preloopgame": method_block(root_text, "System.Void preloopgame()"),
        "showlrect": method_block(root_text, "System.Void showlrect()"),
        "showlrect0": method_block(root_text, "System.Void showlrect0()"),
        "mainloop0": method_block(root_text, "System.Void mainloop0()"),
    }
    loadgame_move_next = method_block(loadgame_text, "System.Boolean MoveNext()")
    required_startup_edges = {
        "disstartgame": (0x00B61CE4, "BL 0xB61DE8"),
        "startgame1": (0x00B61F30, "BL 0xB6386C"),
        "preloopgame": (0x00BCCC40, "BL 0xB6386C"),
        "showlrect": (0x00B64CDC, "BL 0xB64D08"),
        "showlrect0": (0x00B65404, "BL 0xB65F6C"),
    }
    for name, (address, instruction) in required_startup_edges.items():
        require_instruction(startup_methods[name], address, instruction)
    require_instruction(loadgame_move_next, 0x00C07CE0, "BL 0xBCCC08")
    # New-game setup holds the native onloop flag low. mainloop0 returns before
    # ccrect1 while it is low, so the first processed event follows the UI's
    # showlrect -> showlrect0 -> redate refresh.
    require_instruction(root_methods["newgame"], 0x00B56584, "MOVZ W1, 0x0")
    require_instruction(root_methods["newgame"], 0x00B56588, "BL 0xB4D9DC")
    require_instruction(root_methods["startgame9"], 0x00B59510, "MOVZ W1, 0x0")
    require_instruction(root_methods["startgame9"], 0x00B59514, "BL 0xB4D9DC")
    require_instruction(root_methods["startgame"], 0x00B57014, "MOVZ W1, 0x0")
    require_instruction(root_methods["startgame"], 0x00B57018, "BL 0xB4D9DC")
    require_instruction(startup_methods["mainloop0"], 0x00BCD268, "LDRB W8, [X19 + 0x288]")
    require_instruction(startup_methods["mainloop0"], 0x00BCD26C, "CMP W8, 0x1")
    require_instruction(startup_methods["mainloop0"], 0x00BCD270, "B.NE 0xBCD450")

    ranges = {name: method_range(block) for name, block in root_methods.items()}
    time_references = scan_time_handle_references(binary, segments)
    references_in_methods = {
        name: [hex(address) for address in time_references if start <= address < end]
        for name, (start, end) in ranges.items()
    }
    if any(references_in_methods.values()):
        raise ValueError(f"A tracked startup method now references the time key directly: {references_in_methods}")

    # mydicint.get_Item returns zero on its missing-key branch.
    cbz_word = raw_words[0x00B2B3EC]
    cbz_target = 0x00B2B3EC + (sign_extend((cbz_word >> 5) & 0x7FFFF, 19) << 2)
    if cbz_target != 0x00B2B428 or raw_words[0x00B2B428] != 0xD2800000:
        raise ValueError("mydicint missing-key return path changed")
    ctor_target = branch_target(binary, segments, 0x00B4F508)
    if ctor_target != 0x00B3CEE0:
        raise ValueError(f"varinit constructor target changed: {ctor_target:#x}")
    varinit_target = branch_target(binary, segments, 0x00B59524)
    if varinit_target != 0x00B4EE50:
        raise ValueError(f"startgame9 varinit target changed: {varinit_target:#x}")
    branch_word = raw_words[0x00B595B0]
    startgame_target = 0x00B595B0 + (sign_extend(branch_word & 0x03FFFFFF, 26) << 2)
    if startgame_target != 0x00B566D0:
        raise ValueError(f"startgame9 startgame target changed: {startgame_target:#x}")
    nested_varinit_target = branch_target(binary, segments, 0x00B5700C)
    if nested_varinit_target != 0x00B4EE50:
        raise ValueError(f"root.startgame varinit target changed: {nested_varinit_target:#x}")

    methods = {}
    for name, block in root_methods.items():
        start, end = ranges[name]
        methods[name] = {
            "address_range": [hex(start), hex(end - 4)],
            "time_key_direct_references": references_in_methods[name],
        }
    analysis = {
        "status": "DERIVED_ZERO_TIME_AND_FIRST_EVENT_YEAR_FOR_FRESH_AND_LOAD_PATHS; UI_ENTRYPOINT_UNRESOLVED",
        "target": {
            "path": "/Applications/建立门派.app/Wrapper/ProductName.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
        },
        "sources": [
            {"path": "Frameworks/UnityFramework.framework/UnityFramework", "sha256": source_hashes["unity_framework"][0], "authority": "shipped-artifact"},
            {"path": "Data/Managed/Metadata/global-metadata.dat", "sha256": source_hashes["global_metadata"][0], "authority": "shipped-artifact"},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt", "sha256": source_hashes["cpp2il_root_dump"][0], "authority": "derived-static-dump"},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt", "sha256": source_hashes["cpp2il_mydicint_dump"][0], "authority": "derived-static-dump"},
            {"path": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt", "sha256": source_hashes["cpp2il_loadgame_dump"][0], "authority": "derived-static-dump"},
        ],
        "time_key": {
            "literal": decoded_time["literal"],
            "usage_handle_va": decoded_time["global_va"],
            "mydicint_field_offset": "0xA8",
            "initial_value": 0,
            "confidence": "derived-for-startgame9-and-newgame-paths-through-startgame",
            "derivation": [
                "root.startgame9 calls root.varinit before root.startgame.",
                "root.startgame also calls root.varinit at 0x00B5700C; root.newgame calls root.startgame, so both candidate new-game routes reach this dictionary reset.",
                "root.varinit constructs a new mydicint and assigns it to root+0xA8.",
                "root.startgame9 and root.startgame contain no direct ADRP/ADD reference to the time-key handle.",
                "mydicint.get_Item returns zero when the backing dictionary does not contain the requested key.",
                "Therefore, time is zero before the first root.addday call on either candidate route through root.startgame, absent an intervening dynamic key write outside the analyzed path.",
            ],
            "first_increment": "root.addday reads time, adds one, then writes the result.",
            "prototype_assumption": 0,
        },
        "first_processed_event12_year_cache": {
            "status": "DERIVED_FOR_FRESH_AND_LOAD_INITIALIZATION_PATHS",
            "fresh_game_time": 0,
            "fresh_game_native_year_cache": 1,
            "loaded_game_native_year_cache_formula": "floor(loaded_time / 36) + 1",
            "refresh_path": {
                "fresh_game": [
                    "root.disstartgame -> root.startgame1",
                    "root.startgame1 -> root.showlrect",
                    "root.showlrect -> root.showlrect0",
                    "root.showlrect0 -> root.redate writes ints['year']",
                ],
                "loaded_game": [
                    "root+<loadgame>d__46.MoveNext -> root.preloopgame",
                    "root.preloopgame -> root.showlrect",
                    "root.showlrect -> root.showlrect0",
                    "root.showlrect0 -> root.redate writes ints['year']",
                ],
            },
            "processed_event_gate": {
                "set_onloop_false_call_sites": ["0x00B56588", "0x00B59514", "0x00B57018"],
                "mainloop0_tests_onloop_before_ctoday": True,
                "guard_instructions": ["0x00BCD268", "0x00BCD26C", "0x00BCD270"],
                "interpretation": "mainloop0 returns while onloop is false; the first processed event follows the startup redate refresh",
            },
            "evidence_source": "hash-pinned root.txt and root_NestedType__loadgame_d__46.txt call paths",
            "ui_entrypoint_selection": "unresolved; this derives behavior once the observed start/load handler paths are entered",
        },
        "startup_paths": {
            "startgame9": {"method": "root.startgame9", "calls_varinit_before_startgame": True, "calls_varinit_inside_startgame": True, "time_key_references_in_path_methods": 0},
            "newgame": {"method": "root.newgame", "calls_startgame": True, "calls_varinit_directly": False, "startgame_calls_varinit": True, "time_key_references_in_path_methods": 0},
            "ui_entrypoint_to_startgame9_or_newgame": "unresolved; the scene callback route is not mapped",
        },
        "tracked_methods": methods,
        "raw_time_handle_reference_scan": {
            "segment": "__TEXT",
            "algorithm": "Scan shipped ARM64 words for ADRP/ADD pairs resolving exactly to the IL2CPP time string-literal usage handle.",
            "reference_count": len(time_references),
            "addresses": [hex(address) for address in time_references],
            "note": "This is a direct-handle scan; dynamically constructed strings and indirect runtime writes are outside its claim.",
        },
        "raw_arm64_instruction_words": [
            {"address": hex(address), "word": hex(word)} for address, word in sorted(raw_words.items())
        ],
        "controlled_runtime_comparison": "NOT_AVAILABLE",
        "limitations": [
            "The scene callback selecting root.startgame9 versus root.newgame and automatic load selection remain unmapped; the derived year cache covers the observed startgame1 and preloopgame paths once entered.",
            "The direct string-handle scan does not exclude dynamically constructed keys or unrelated runtime mutation.",
            "No controlled original-app input/output comparison was performed.",
        ],
    }
    ANALYSIS_OUTPUT.write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + "\n")

    excerpt = f"""Native initial time analysis
============================

Target
------
  /Applications/建立门派.app/Wrapper/ProductName.app
  bundle com.hydrozoa.bac, version 1.368, build 4, ARM64

Reproduction
------------
  python3 scripts/decode_native_time_initial_state.py

Verified static path
--------------------
  root.startgame9 @ 0x00B594C8 calls root.varinit @ 0x00B4EE50, then
  root.startgame @ 0x00B566D0. In root.varinit, a new mydicint is constructed
  at 0x00B4F508 and stored at root+0xA8 at 0x00B4F510. The time key resolves
  to IL2CPP string-literal handle {decoded_time['global_va']}.

  mydicint.get_Item @ 0x00B2B388 branches to a zero return when the key is not
  present: CBZ at 0x00B2B3EC targets 0x00B2B428, which executes MOVZ X0, #0.
  root.startgame itself calls root.varinit at 0x00B5700C. A raw ADRP/ADD scan
  found no direct time-key handle references inside startgame9, varinit,
  startgame, or newgame. Both observed candidate routes reach startgame's
  dictionary reset, deriving time=0 before the first root.addday call.

First processed event year cache
--------------------------------
  New-game confirmation reaches root.startgame1 through root.disstartgame.
  startgame1 calls showlrect -> showlrect0 -> redate before mainloop0 can
  process an xun. Both root.newgame and root.startgame9 set onloop false; the
  mainloop0 guard returns while that flag is false. With fresh time=0, redate
  stores year=1.

  On a loaded game, root+<loadgame>d__46.MoveNext calls preloopgame, which
  follows the same showlrect -> showlrect0 -> redate path. The cache is thus
  floor(loaded_time / 36) + 1 before the first processed event 12.

Path boundary
-------------
  The scene callback choosing between startgame9 and newgame, and automatic
  load selection, remain unmapped. The conclusions apply to the verified
  startup handlers and are static derivations; controlled runtime comparison
  remains unavailable.

"""
    DISASSEMBLY_OUTPUT.write_text(excerpt)


if __name__ == "__main__":
    main()
