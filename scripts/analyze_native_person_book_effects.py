#!/usr/bin/env python3
"""Validate the hash-pinned person.addabookeff book-effect slice."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

from extract_static_game_data import EXPECTED_UNITY_SHA256, UNITY, file_offset_for_va, macho_segments


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-person-book-effects-analysis.json"
ISIL_ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
TARGET = {
    "bundle_id": "com.hydrozoa.bac",
    "version": "1.368",
    "build": "4",
    "architecture": "arm64",
    "unityframework_sha256": EXPECTED_UNITY_SHA256,
}

LAYOUT_FILES = {
    "person": {
        "path": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs",
        "sha256": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
        "fields": {
            "lgs": "0x88",
            "books": "0xB8",
            "_effect0": "0xF8",
        },
    },
    "book": {
        "path": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/book.cs",
        "sha256": "19908993326e5b1f0362ed46268bea57d934b4485e9f915075c5acb9f253bd7b",
        "fields": {
            "author": "0x28",
            "_name": "0x30",
        },
    },
    "myobj": {
        "path": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/myobj.cs",
        "sha256": "d1b11d9e19aab7bbf03ba6cafbd7e8f497d34ba99425480ab85aaac02b8a2be7",
        "fields": {
            "cond": "0x18",
            "effect": "0x20",
        },
    },
    "cond": {
        "path": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/cond.cs",
        "sha256": "2da1bdd706a3ed26491792b244bf40a5c511ace8a742de062da61b6a041e5d05",
        "fields": {
            "c0": "0x10",
            "c1": "0x18",
            "c2": "0x20",
            "c3": "0x28",
            "c4": "0x30",
        },
    },
    "dns": {
        "path": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs",
        "sha256": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
        "fields": {
            "books": "0x60",
            "bookeffectbase": "0x360",
            "bookeffectbasem": "0x368",
            "effectlength": "0x380",
        },
    },
}

INSTRUCTIONS = {
    "lvup_book_refresh_call": (0x00B447FC, 0x97FFF0E8),
    "itemtohome_book_refresh_call": (0x00B4879C, 0x97FFE100),
    "addday_book_refresh_call_1": (0x00B0E098, 0x9400CAC1),
    "addday_book_refresh_call_2": (0x00B0E47C, 0x9400C9C8),
    "addday_book_refresh_call_3": (0x00B0E764, 0x9400C90E),
    "creatperson_book_refresh_call": (0x00B562CC, 0x97FFAA34),
    "showinfo_book_refresh_call": (0x00B885D8, 0x97FEE171),
    "usedanlist_book_refresh_call": (0x00BCAFE0, 0x97FDD6EF),
    "loadgame_book_refresh_call": (0x00C07744, 0x97FCE516),
    "collection_effect0_pointer_load": (0x00B40C30, 0xF9407E68),
    "collection_effect0_null_guard": (0x00B40C34, 0xB4000FA8),
    "collection_effect0_length_load": (0x00B40C40, 0xF9400D09),
    "collection_effect0_length_test": (0x00B40C44, 0x7100053F),
    "collection_effect0_length_branch": (0x00B40C48, 0x5400008B),
    "collection_effect0_clear_byte_count": (0x00B40C4C, 0xD37E7921),
    "collection_effect0_clear_data_pointer": (0x00B40C50, 0x91008100),
    "collection_effect0_clear_call": (0x00B40C54, 0x9438F99A),
    "collection_dns_typeinfo_adrp": (0x00B40C38, 0xD00097D4),
    "collection_dns_typeinfo_add": (0x00B40C3C, 0x9132C294),
    "collection_dns_typeinfo_load": (0x00B40C58, 0xF9400280),
    "collection_dns_init_state_read": (0x00B40C5C, 0xB940E008),
    "collection_dns_init_state_branch": (0x00B40C60, 0x35000068),
    "collection_dns_init_call": (0x00B40C64, 0x97FC4F7F),
    "collection_dns_typeinfo_reload": (0x00B40C68, 0xF9400280),
    "collection_dns_static_fields_load": (0x00B40C6C, 0xF9405C08),
    "collection_dns_books_load": (0x00B40C70, 0xF9403100),
    "collection_per_book_call": (0x00B40DFC, 0x94000022),
    "collection_loop_backedge": (0x00B40E00, 0x17FFFFBB),
    "collection_to_book_helper_call": (0x00B40DFC, 0x94000022),
    "method_entry": (0x00B40E84, 0x6DBC23E9),
    "condition_call": (0x00B40ED4, 0x97FFFB40),
    "active_linggen_count_increment": (0x00B40F0C, 0x11000508),
    "matching_c1_value_load": (0x00B40F14, 0xB94021AD),
    "matching_c1_test": (0x00B40F18, 0x710009BF),
    "matching_linggen_count_increment": (0x00B40F1C, 0x1A891529),
    "factor_default_test": (0x00B40F58, 0x7100053F),
    "active_count_to_float": (0x00B40F60, 0x1E220100),
    "matched_count_to_float": (0x00B40F64, 0x1E230121),
    "matched_fraction_divide": (0x00B40F68, 0x1E201828),
    "per_book_dns_typeinfo_adrp": (0x00B40F6C, 0xD00097D5),
    "per_book_dns_typeinfo_add": (0x00B40F70, 0x9132C2B5),
    "per_book_dns_typeinfo_load": (0x00B40F74, 0xF94002A0),
    "per_book_dns_init_state_read": (0x00B40F78, 0xB940E008),
    "per_book_dns_uninitialized_branch": (0x00B40F7C, 0x34000408),
    "dns_effectlength_load": (0x00B40F84, 0xB9438108),
    "effect0_pointer_load": (0x00B40F90, 0xF9407E8B),
    "book_effect_pointer_load": (0x00B40FAC, 0xF940126C),
    "effect_multiply_default_range": (0x00B40FD0, 0x1E210901),
    "effect_add_default_range": (0x00B40FD4, 0x1E212800),
    "effect_store_default_range": (0x00B40FD8, 0xBC2D6940),
    "cold_range_start_index_eight": (0x00B40FFC, 0x52800116),
    "cold_range_initialized_branch": (0x00B41000, 0x35000068),
    "cold_range_dns_init_call": (0x00B41004, 0x97FC4E97),
    "cold_range_dns_typeinfo_reload": (0x00B41008, 0xF94002A0),
    "cold_range_index_minus_eight": (0x00B4100C, 0xD10022C9),
    "cold_range_dns_static_fields_load": (0x00B41010, 0xF9405C08),
    "cold_range_dns_effectlength_load": (0x00B41014, 0xB9838108),
    "effect0_pointer_load_tail_range": (0x00B41020, 0xF9407E88),
    "effect_multiply_tail_range": (0x00B41050, 0x1E210901),
    "effect_add_tail_range": (0x00B41054, 0x1E212800),
    "effect_store_tail_range": (0x00B41058, 0xBC367900),
    "runtime_class_init_stub_branch": (0x00A54A60, 0x1401675E),
    "runtime_class_init_state_read": (0x00AAE7F4, 0xB84E0EA8),
    "runtime_class_init_state_zero_branch": (0x00AAE7F8, 0x340000E8),
    "dns_effectlength_initializer": (0x00B33064, 0x52800169),
    "dns_effectlength_store": (0x00B33068, 0xB9038109),
    "creatbook_dns_typeinfo_adrp": (0x00BB7C68, 0xF0009417),
    "creatbook_dns_typeinfo_add": (0x00BB7C6C, 0x9132C2F7),
    "creatbook_dns_typeinfo_load": (0x00BB7D48, 0xF94002E0),
    "creatbook_dns_init_state_read": (0x00BB7D4C, 0xB940E008),
    "creatbook_dns_init_state_branch": (0x00BB7D50, 0x35000068),
    "creatbook_dns_init_call": (0x00BB7D54, 0x97FA7343),
    "creatbook_dns_typeinfo_reload": (0x00BB7D58, 0xF94002E0),
    "creatbook_dns_static_fields_load": (0x00BB7D5C, 0xF9405C08),
    "creatbook_dns_persons_load": (0x00BB7D60, 0xF9401900),
    "creatbook_per_book_call": (0x00BB825C, 0x97FE230A),
}

EXPECTED_CALLERS = {
    0x00B447FC: "System.Int32 lvup()",
    0x00B4879C: "System.Void itemtohome()",
    0x00B0E098: "System.Void addday()",
    0x00B0E47C: "System.Void addday()",
    0x00B0E764: "System.Void addday()",
    0x00B562CC: "person creatperson(System.Int32 type, System.Int32 level)",
    0x00B885D8: "System.Void showinfo(System.Int32 num, System.Int32 type = 0)",
    0x00BCAFE0: "System.Void usedanlist(System.Int32 p0n, System.Int32 num)",
    0x00C07744: "System.Boolean MoveNext()",
}

CALLER_FILES = {
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root_NestedType__loadgame_d__46.txt": "be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292",
}

EXPECTED_PER_BOOK_CALLERS = {
    0x00B40DFC: "System.Void addbookeff()",
    0x00BB825C: "System.Int32 creatbook(System.Int32 p0n)",
}

PER_BOOK_CALLER_FILES = {
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_instruction(binary: bytes, segments: list[dict], address: int) -> int:
    offset = file_offset_for_va(segments, address, 4)
    return struct.unpack_from("<I", binary, offset)[0]


def decode_bl_target(address: int, word: int) -> int:
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"expected BL at {address:#x}, got {word:#010x}")
    immediate = word & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def decode_cbz_target(address: int, word: int) -> int:
    if word & 0x7E000000 != 0x34000000:
        raise ValueError(f"expected CBZ/CBNZ at {address:#x}, got {word:#010x}")
    immediate = (word >> 5) & 0x7FFFF
    if immediate & (1 << 18):
        immediate -= 1 << 19
    return address + (immediate << 2)


def decode_b_target(address: int, word: int) -> int:
    if word & 0x7C000000 != 0x14000000:
        raise ValueError(f"expected B at {address:#x}, got {word:#010x}")
    immediate = word & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def decode_movz_w_value(word: int) -> int:
    if word & 0x7F800000 != 0x52800000:
        raise ValueError(f"expected MOVZ W immediate, got {word:#010x}")
    immediate = (word >> 5) & 0xFFFF
    shift = ((word >> 21) & 0x3) * 16
    return immediate << shift


def read_external_symbol_stubs() -> dict[int, str]:
    output = subprocess.run(
        ["otool", "-Iv", str(UNITY)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    symbols: dict[int, str] = {}
    for line in output.splitlines():
        match = re.match(r"^\s*(0x[0-9a-fA-F]+)\s+\d+\s+(_[^\s]+)\s*$", line)
        if match:
            symbols[int(match.group(1), 16)] = match.group(2)
    return symbols


def verify_direct_callers(target: int, expected: dict[int, str], expected_files: dict[str, str], label: str) -> dict[int, str]:
    observed: dict[int, str] = {}
    caller_files: dict[str, str] = {}
    for path in sorted(ISIL_ROOT.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        matches = []
        for match in re.finditer(r"^\s*(0x[0-9A-Fa-f]+)\s+BL\s+(0x[0-9A-Fa-f]+)\s*$", text, re.MULTILINE | re.IGNORECASE):
            if int(match.group(2), 16) == target:
                matches.append(match)
        if not matches:
            continue
        relative = path.name
        digest = sha256(path.read_bytes())
        expected_digest = expected_files.get(relative)
        if expected_digest is None or digest != expected_digest:
            raise ValueError(f"Cpp2IL ISIL caller file changed or is new: {relative} ({digest})")
        caller_files[relative] = digest
        lines = text.splitlines()
        for match in matches:
            line_number = text.count("\n", 0, match.start())
            address = int(match.group(1), 16)
            method_line = next((line.strip() for line in reversed(lines[:line_number]) if line.startswith("Method: ")), None)
            method = method_line.removeprefix("Method: ") if method_line else None
            if method is None or address in observed:
                raise ValueError(f"Cpp2IL caller address is missing a method or duplicated: {address:#x}")
            observed[address] = method

    if caller_files != expected_files:
        raise ValueError(f"Cpp2IL caller-file inventory changed: {caller_files}")
    if observed != expected:
        raise ValueError(f"{label} caller inventory changed: {observed}")
    return observed


def verify_isil_callers() -> dict[int, str]:
    return verify_direct_callers(0x00B40B9C, EXPECTED_CALLERS, CALLER_FILES, "person.addbookeff")


def verify_layout(name: str, spec: dict) -> dict:
    path: Path = spec["path"]
    raw = path.read_bytes()
    digest = sha256(raw)
    if spec["sha256"] and digest != spec["sha256"]:
        raise ValueError(f"{path.name} SHA-256 changed: expected {spec['sha256']}, got {digest}")

    text = raw.decode("utf-8")
    fields: dict[str, str] = {}
    for field_name, expected_offset in spec["fields"].items():
        match = re.search(rf"^\s*(?:public|private)\s+[^;{{}}]+?\s+{re.escape(field_name)}; //Field offset: (0x[0-9A-Fa-f]+)$", text, re.MULTILINE)
        if not match or match.group(1).upper() != expected_offset.upper():
            raise ValueError(f"{name}.{field_name} field offset differs from {expected_offset}")
        fields[field_name] = match.group(1)

    return {
        "path": str(path.relative_to(PROJECT)),
        "sha256": digest,
        "fields": fields,
    }


def main() -> None:
    layouts = {name: verify_layout(name, spec) for name, spec in LAYOUT_FILES.items()}
    callers = verify_isil_callers()
    per_book_callers = verify_direct_callers(
        0x00B40E84,
        EXPECTED_PER_BOOK_CALLERS,
        PER_BOOK_CALLER_FILES,
        "person.addabookeff",
    )
    binary = UNITY.read_bytes()
    unity_hash = sha256(binary)
    if unity_hash != EXPECTED_UNITY_SHA256:
        raise ValueError(f"UnityFramework SHA-256 differs from pinned target: {unity_hash}")
    segments = macho_segments(binary)

    actual_words = {
        name: read_instruction(binary, segments, address)
        for name, (address, _) in INSTRUCTIONS.items()
    }
    expected_words = {name: word for name, (_, word) in INSTRUCTIONS.items()}
    if actual_words != expected_words:
        changed = {
            name: {"expected": hex(expected_words[name]), "actual": hex(actual_words[name])}
            for name in expected_words
            if actual_words[name] != expected_words[name]
        }
        raise ValueError(f"person.addabookeff ARM64 instruction words changed: {changed}")

    condition_target = decode_bl_target(*INSTRUCTIONS["condition_call"])
    helper_target = decode_bl_target(*INSTRUCTIONS["collection_to_book_helper_call"])
    clear_target = decode_bl_target(*INSTRUCTIONS["collection_effect0_clear_call"])
    external_symbols = read_external_symbol_stubs()
    lvup_target = decode_bl_target(*INSTRUCTIONS["lvup_book_refresh_call"])
    if condition_target != 0x00B3FBD4:
        raise ValueError(f"person.addabookeff no longer calls person.ccond: {condition_target:#x}")
    if helper_target != 0x00B40E84 or lvup_target != 0x00B40B9C:
        raise ValueError("person.lvup/addbookeff call chain changed from the pinned methods")
    if clear_target != 0x00197F2BC:
        raise ValueError(f"person.addbookeff effect0 clear target changed: {clear_target:#x}")
    if external_symbols.get(clear_target) != "_bzero":
        raise ValueError(f"effect0 clear call no longer resolves to _bzero: {external_symbols.get(clear_target)!r}")
    if decode_bl_target(*INSTRUCTIONS["collection_dns_init_call"]) != 0x00A54A60:
        raise ValueError("person.addbookeff dns class-initialization call changed")
    if decode_bl_target(*INSTRUCTIONS["creatbook_dns_init_call"]) != 0x00A54A60:
        raise ValueError("root.creatbook dns class-initialization call changed")
    if decode_cbz_target(*INSTRUCTIONS["creatbook_dns_init_state_branch"]) != 0x00BB7D5C:
        raise ValueError("root.creatbook dns initialization-state branch changed")
    if decode_bl_target(*INSTRUCTIONS["creatbook_per_book_call"]) != 0x00B40E84:
        raise ValueError("root.creatbook no longer calls person.addabookeff")
    if decode_bl_target(*INSTRUCTIONS["cold_range_dns_init_call"]) != 0x00A54A60:
        raise ValueError("person.addabookeff dns class-initialization call changed")
    if decode_b_target(*INSTRUCTIONS["runtime_class_init_stub_branch"]) != 0x00AAE7D8:
        raise ValueError("IL2CPP class-initialization helper target changed")
    if decode_cbz_target(*INSTRUCTIONS["runtime_class_init_state_zero_branch"]) != 0x00AAE814:
        raise ValueError("IL2CPP class-initialization state guard changed")
    effect_length = decode_movz_w_value(actual_words["dns_effectlength_initializer"])
    if effect_length != 11:
        raise ValueError(f"dns.effectlength initializer changed: {effect_length}")
    if decode_cbz_target(*INSTRUCTIONS["collection_dns_init_state_branch"]) != 0x00B40C6C:
        raise ValueError("person.addbookeff dns initialization-state branch changed")
    if not (INSTRUCTIONS["collection_dns_init_state_read"][0]
            < INSTRUCTIONS["collection_dns_init_call"][0]
            < INSTRUCTIONS["collection_dns_books_load"][0]
            < INSTRUCTIONS["collection_per_book_call"][0]):
        raise ValueError("person.addbookeff no longer initializes dns before enumerating or applying book effects")
    if decode_b_target(*INSTRUCTIONS["collection_loop_backedge"]) != 0x00B40CEC:
        raise ValueError("person.addbookeff collection-loop backedge changed")
    for address, method in callers.items():
        word = next((word for name, (site, _) in INSTRUCTIONS.items()
                     if site == address for word in [actual_words[name]]), None)
        if word is None or decode_bl_target(address, word) != 0x00B40B9C:
            raise ValueError(f"{method} no longer calls person.addbookeff at {address:#x}")
    for address, method in per_book_callers.items():
        instruction_name = "collection_per_book_call" if address == 0x00B40DFC else "creatbook_per_book_call"
        if decode_bl_target(address, actual_words[instruction_name]) != 0x00B40E84:
            raise ValueError(f"{method} no longer calls person.addabookeff at {address:#x}")
    if not (INSTRUCTIONS["creatbook_dns_init_call"][0] < INSTRUCTIONS["creatbook_per_book_call"][0]):
        raise ValueError("root.creatbook DNS initialization guard no longer precedes its direct addabookeff call")
    zero_range_target = decode_cbz_target(*INSTRUCTIONS["per_book_dns_uninitialized_branch"])
    if zero_range_target != 0x00B40FFC:
        raise ValueError(f"dns cold-initialization branch target changed: {zero_range_target:#x}")

    result = {
        "evidence_version": 1,
        "target": TARGET,
        "authority": "Hash-pinned ARM64 instructions and IL2CPP field declarations; static analysis only",
        "source_layouts": layouts,
        "caller_sources": {
            name: {
                "path": str((ISIL_ROOT / name).relative_to(PROJECT)),
                "sha256": digest,
                "call_sites": [
                    {"address": hex(address), "method": method}
                    for address, method in callers.items()
                    if name == "person.txt" and address in {0x00B447FC, 0x00B4879C, 0x00B0E098, 0x00B0E47C, 0x00B0E764}
                    or name == "root.txt" and address in {0x00B562CC, 0x00B885D8, 0x00BCAFE0}
                    or name == "root_NestedType__loadgame_d__46.txt" and address == 0x00C07744
                ],
            }
            for name, digest in CALLER_FILES.items()
        },
        "replica_integration": {
            "native_save_load": "convertNativeSaveToGame applies the confirmed loadgame collection refresh after importing live people, native books, and equipment; it enumerates every imported dns.books record without filtering by person.books membership.",
            "known_empty_collection": "The importer marks books_n_value as a complete native book collection even when it contains zero rows. A refresh then runs the native clear-first path and zeros all 11 _effect0 entries; an absent completeness flag still preserves effects because the collection may be unknown.",
            "condition_inputs": "The fifth equipped slot uses its saved native ID. An explicit -1 is the confirmed no-item sentinel; an available category-4 item contributes nativeType1 as the inferred Int32 at offset +0x30. The product-level meaning remains unconfirmed.",
            "unknown_policy": "When a constrained ccond input needs an item row that could not be resolved, that person's saved _effect0 is preserved; known inputs run the full clear-and-rebuild path over 11 slots.",
            "remaining_runtime_work": "Breakthrough, fifth-slot equipment changes, marrow washing, the verified adday new-person creation route, and the showinfo-equivalent selected-person detail route refresh effects when source inputs are complete. The complete hash-pinned direct-call inventory contains exactly three person.addday addbookeff sites, all mapped to rare-awakening events 98–100 and integrated in the prototype; no other direct person.addday collection-refresh site is present in the scanned Assembly-CSharp ISIL files. The pinned root.exile -> person.exile -> person.leavec0 path and event-64 person.leavec(-1) path change equipment ownership to -2 while retaining slot references; neither path invokes itemtohome or rebuilds effects. The hash-pinned inventory identifies all 12 direct itemtohome calls in person.leaveevent, root.dischampion, and root.doevent. Prototype callbacks apply and focused tests cover the root.doevent event 35, 52, 71 (both source and child), 78, and 165 itemtohome ownership/effect-refresh paths. Native person.leaveevent and root.dischampion scenario conditions, indirect callers outside the scanned direct-call inventory, external native book-collection changes, and original-app callback timing remain incomplete.",
            "itemtohome_call_inventory": "research/evidence/native-itemtohome-callers-analysis.json",
            "tests": "Native-save tests cover global-book enumeration, c1 scaling, fifth-slot c4 match/mismatch, unresolved-item preservation, and import-preview disclosure. New adday people with complete native condition fields refresh at root.creatperson; selecting a disciple refreshes and persists known global-book effects for root.showinfo. Focused callback regressions cover itemtohome ownership/equipment-effect refresh for event 35, event 52, both event-71 participants, event 78, and event 165. Expulsion and event-64 regressions verify leavec0 ownership changes preserve equipment-slot references and effect vectors; npm run analyze:itemtohome-callers pins all 12 direct calls in the scanned ISIL files and their root.doevent branches.",
        },
        "method": {
            "name": "person.addabookeff(book)",
            "entry": "0x00B40E84",
            "arm64_words": {
                name: {"address": hex(INSTRUCTIONS[name][0]), "word": hex(actual_words[name])}
                for name in INSTRUCTIONS
            },
            "condition_gate": {
                "call_site": hex(INSTRUCTIONS["condition_call"][0]),
                "target": hex(condition_target),
                "behavior": "person.ccond(book.cond); a false result skips book-effect accumulation",
            },
            "caller_chain": {
                "person_lvup_call_site": hex(INSTRUCTIONS["lvup_book_refresh_call"][0]),
                "person_lvup_target": hex(lvup_target),
                "collection_helper_entry": hex(lvup_target),
                "collection_per_book_call_site": hex(INSTRUCTIONS["collection_to_book_helper_call"][0]),
                "per_book_helper_target": hex(helper_target),
                "direct_call_sites": [
                    {"address": hex(address), "caller": method, "target": hex(0x00B40B9C)}
                    for address, method in callers.items()
                ],
                "coverage": "nine direct calls in the pinned Cpp2IL ISIL inventory: lvup, itemtohome, three addday paths, creatperson, showinfo, usedanlist, and loadgame MoveNext; this is not a whole-binary call graph",
            },
            "per_book_callers": {
                "direct_call_sites": [
                    {
                        "address": hex(address),
                        "caller": method,
                        "target": hex(0x00B40E84),
                        "initialization": "dns TypeInfo class-initialization guard occurs earlier in this caller",
                    }
                    for address, method in per_book_callers.items()
                ],
                "root_creatbook_initialization": {
                    "typeinfo_state_read": hex(INSTRUCTIONS["creatbook_dns_init_state_read"][0]),
                    "state_branch": hex(INSTRUCTIONS["creatbook_dns_init_state_branch"][0]),
                    "class_init_call": hex(INSTRUCTIONS["creatbook_dns_init_call"][0]),
                    "class_init_target": hex(decode_bl_target(*INSTRUCTIONS["creatbook_dns_init_call"])),
                    "static_fields_load": hex(INSTRUCTIONS["creatbook_dns_static_fields_load"][0]),
                    "persons_load": hex(INSTRUCTIONS["creatbook_dns_persons_load"][0]),
                    "per_book_call": hex(INSTRUCTIONS["creatbook_per_book_call"][0]),
                },
                "coverage": "exact direct BL inventory in the hash-pinned Cpp2IL ISIL dump; indirect, reflective, or omitted methods are not ruled out",
            },
            "collection_refresh": {
                "effect0_clear": {
                    "pointer_load": hex(INSTRUCTIONS["collection_effect0_pointer_load"][0]),
                    "array_length_field_offset": "0x18",
                    "array_data_field_offset": "0x20",
                    "guard": "effect0 array is non-null and its length is at least one",
                    "byte_count": "array length multiplied by four",
                    "call_site": hex(INSTRUCTIONS["collection_effect0_clear_call"][0]),
                    "target": hex(clear_target),
                    "callee": external_symbols[clear_target],
                    "callee_evidence": "otool -Iv indirect symbol table",
                    "ordering": "the full _effect0 vector is cleared before the collection iteration",
                },
                "collection_iteration": {
                    "per_book_call_site": hex(INSTRUCTIONS["collection_per_book_call"][0]),
                    "per_book_target": hex(helper_target),
                    "loop_backedge": hex(INSTRUCTIONS["collection_loop_backedge"][0]),
                    "loop_backedge_target": hex(decode_b_target(*INSTRUCTIONS["collection_loop_backedge"])),
                    "dns_typeinfo_initialized_state_read": hex(INSTRUCTIONS["collection_dns_init_state_read"][0]),
                    "dns_initialization_call_target": hex(decode_bl_target(*INSTRUCTIONS["collection_dns_init_call"])),
                    "dns_static_fields_pointer_offset": "0xB8",
                    "dns_books_field_offset": layouts["dns"]["fields"]["books"],
                    "collection_resolution": "the method initializes dns TypeInfo before loading dns.books, checks its count, enumerates its dictionary entries, and passes each book value to addabookeff; no person.books membership lookup is present in this pinned body",
                },
            },
            "static_initialization": {
                "type": "dns",
                "typeinfo_state_offset": "0xE0",
                "runtime_helper_call_target": hex(decode_bl_target(*INSTRUCTIONS["collection_dns_init_call"])),
                "runtime_helper_stub_target": hex(decode_b_target(*INSTRUCTIONS["runtime_class_init_stub_branch"])),
                "runtime_helper_state_read": hex(INSTRUCTIONS["runtime_class_init_state_read"][0]),
                "runtime_helper_state_zero_branch_target": hex(decode_cbz_target(*INSTRUCTIONS["runtime_class_init_state_zero_branch"])),
                "effectlength_field_offset": layouts["dns"]["fields"]["effectlength"],
                "effectlength": effect_length,
                "effectlength_initializer": {
                    "address": hex(INSTRUCTIONS["dns_effectlength_initializer"][0]),
                    "raw_word": hex(actual_words["dns_effectlength_initializer"]),
                    "store_address": hex(INSTRUCTIONS["dns_effectlength_store"][0]),
                    "store_raw_word": hex(actual_words["dns_effectlength_store"]),
                },
            },
            "linggen_factor": {
                "person_lgs_field": layouts["person"]["fields"]["lgs"],
                "condition_c1_field": layouts["cond"]["fields"]["c1"],
                "numerator": "active person.lgs entries whose book.cond.c1 value equals 2",
                "denominator": "all active person.lgs entries",
                "factor": "matched/active when matched > 0; otherwise the initialized factor remains 1",
                "float_operations": "float32 conversion and division before each float32 multiply/add",
            },
            "effect_accumulation": {
                "destination": "person._effect0",
                "destination_field_offset": layouts["person"]["fields"]["_effect0"],
                "source": "book.effect",
                "source_field_offset": layouts["myobj"]["fields"]["effect"],
                "operation": "float32(effect0[i] + float32(book.effect[i] * factor))",
                "range_source": "dns.effectlength",
                "range_source_field_offset": layouts["dns"]["fields"]["effectlength"],
                "range_count": effect_length,
                "initialized_path": "when dns TypeInfo is initialized, accumulates indices 0 through dns.effectlength - 1 (0–10)",
                "cold_initialization_path": "when dns TypeInfo is uninitialized, initializes the effect index to 8, then loops while (index - 8) < dns.effectlength; with effectlength 11 this addresses indices 8–18, beyond the known 11-slot person._effect0 vector, so the replica leaves this path unknown",
            },
            "limitations": [
                "A standalone direct addabookeff call with cold dns TypeInfo follows an index range that exceeds the known person._effect0 vector length; both direct callers in the pinned Cpp2IL inventory initialize dns before calling it, while indirect or omitted callers remain unverified.",
                "The native-save loadgame collection refresh and follow-up refresh after breakthrough, fifth-slot equipment changes, marrow washing, and all three direct person.addday event 98–100 sites are implemented; the complete scanned Assembly-CSharp ISIL inventory contains no additional direct person.addday addbookeff call. Standalone cold dns initialization remains unknown because its mapped index range extends beyond the known 11-slot vector.",
                "The pinned root.exile/person.exile and event-64 leavec paths retain equipment slots after changing owners and do not call itemtohome. The pinned root.doevent itemtohome paths for events 35, 52, 71, 78, and 165 are integrated and covered by callback tests; event trigger/callback timing is still static-only. Native person.leaveevent/root.dischampion scenario conditions, indirect callers outside the scanned direct-call inventory, native generated-book allocation, unresolved slot-4 selector meaning, external book-collection changes, and controlled original-app behavior remain unresolved. The currently modeled breakthrough, heal, longevity, and wash-root pill paths do not all change the ccond inputs; wash-root is the represented pill route that changes linggen conditions and triggers the confirmed refresh.",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT.relative_to(PROJECT)), "status": "PASS"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
