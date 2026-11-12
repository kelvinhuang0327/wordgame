#!/usr/bin/env python3
"""Pin root.showcrect1title's native page-title/help bindings."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_calendar import metadata_literal  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-home-page-guides-analysis.json"
EXPECTED_ROOT_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_LOCALIZATION_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
EXPECTED_METHOD_SHA256 = "d19dae61eddd48119733914d53ab6efaec9539346ffe631f8e4bdc36466741d5"
METHOD = "Method: System.Void showcrect1title()"

# Each site is the ADRP/ADD pair used to obtain an IL2CPP StringLiteral slot.
LITERAL_SITES = {
    "w": (0x00B68074, 0x00B68078, 23, 0x01E71818),
    "title/titlebt/Text": (0x00B68020, 0x00B68024, 22, 0x01E70DE0),
    "helpw": (0x00B6846C, 0x00B68470, 8, 0x01E6C860),
    "helpw00": (0x00B684DC, 0x00B684E0, 8, 0x01E6C868),
    "helpw01": (0x00B685C4, 0x00B685C8, 8, 0x01E6C870),
    "helpw02": (0x00B686A4, 0x00B686A8, 8, 0x01E6C878),
    "helpw03": (0x00B6871C, 0x00B68720, 8, 0x01E6C880),
    "helpw20": (0x00B68144, 0x00B68148, 8, 0x01E6C888),
    "helpw21": (0x00B681BC, 0x00B681C0, 8, 0x01E6C890),
    "helpw22": (0x00B68234, 0x00B68238, 8, 0x01E6C898),
    "helpw50": (0x00B6879C, 0x00B687A0, 8, 0x01E6C8A0),
    "helpw51": (0x00B68858, 0x00B6885C, 8, 0x01E6C8A8),
    "helpw52": (0x00B68914, 0x00B68918, 8, 0x01E6C8B0),
    "helpw60": (0x00B682C4, 0x00B682C8, 8, 0x01E6C8B8),
    "helpw61": (0x00B68380, 0x00B68384, 8, 0x01E6C8C0),
    "helpw62": (0x00B683F8, 0x00B683FC, 8, 0x01E6C8C8),
}

EXPECTED_ISIL = (
    "0x00B68044 LDR W8, [X19 + 0x1F0]",
    "0x00B680F8 CMP W8, 0x4",
    "0x00B68104 CMP W8, 0x2",
    "0x00B6827C CMP W8, 0x5",
    "0x00B68284 CMP W8, 0x6",
    "0x00B68990 CMP W21, 0x7",
    "0x00B684DC ADRP X8, 0x1304000",
    "0x00B685C4 ADRP X8, 0x1304000",
    "0x00B686A4 ADRP X8, 0x1304000",
    "0x00B6871C ADRP X8, 0x1304000",
    "0x00B68144 ADRP X8, 0x1304000",
    "0x00B681BC ADRP X8, 0x1304000",
    "0x00B68234 ADRP X8, 0x1304000",
    "0x00B6879C ADRP X8, 0x1304000",
    "0x00B68858 ADRP X8, 0x1304000",
    "0x00B68914 ADRP X8, 0x1304000",
    "0x00B682C4 ADRP X8, 0x1304000",
    "0x00B68380 ADRP X8, 0x1304000",
    "0x00B683F8 ADRP X8, 0x1304000",
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str) -> str:
    start = text.find(METHOD)
    if start < 0:
        raise ValueError("Cpp2IL method root.showcrect1title was not found")
    end = text.find("\nMethod: ", start + len(METHOD))
    return text[start:end if end >= 0 else None]


def decode_literal(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                   key: str, site: tuple[int, int, int, int]) -> dict:
    adrp_pc, add_pc, register, expected_va = site
    actual_va = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    if actual_va != expected_va:
        raise ValueError(f"{key}: StringLiteral slot changed: {actual_va:#x}")
    encoded_usage = struct.unpack_from("<Q", binary, file_offset_for_va(segments, actual_va, 8))[0]
    usage_kind = (encoded_usage & 0xE0000000) >> 29
    literal_index = (encoded_usage & 0x1FFFFFFF) >> 1
    if usage_kind != 5:
        raise ValueError(f"{key}: expected StringLiteral usage kind 5, got {usage_kind}")
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    if literal != key:
        raise ValueError(f"literal at {actual_va:#x}: expected {key!r}, got {literal!r}")
    return {
        "global_slot_va": hex(actual_va),
        "encoded_usage": hex(encoded_usage),
        "literal_index": literal_index,
        "literal": literal,
        "utf8_byte_length": byte_length,
        "metadata_data_index": data_index,
        "instruction_addresses": [hex(adrp_pc), hex(add_pc)],
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_isil_bytes = ROOT_ISIL.read_bytes()
    localization_bytes = LOCALIZATION.read_bytes()
    hashes = {
        "unityframework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil": sha256(root_isil_bytes),
        "localization": sha256(localization_bytes),
    }
    expected_hashes = {
        "unityframework": EXPECTED_UNITY_SHA256,
        "global_metadata": EXPECTED_METADATA_SHA256,
        "root_isil": EXPECTED_ROOT_ISIL_SHA256,
        "localization": EXPECTED_LOCALIZATION_SHA256,
    }
    for name, expected in expected_hashes.items():
        if hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {hashes[name]}")

    body = method_body(root_isil_bytes.decode("utf-8"))
    method_hash = sha256(body.encode())
    if method_hash != EXPECTED_METHOD_SHA256:
        raise ValueError(f"showcrect1title ISIL changed: expected {EXPECTED_METHOD_SHA256}, got {method_hash}")
    isil = body.split("ISIL:", 1)
    if len(isil) != 2:
        raise ValueError("showcrect1title has no ISIL section")
    isil_lines = [line.strip() for line in isil[1].splitlines() if line.strip()]
    method_lines = [line.strip() for line in body.splitlines() if line.strip()]
    for anchor in EXPECTED_ISIL:
        if anchor not in method_lines:
            raise ValueError(f"showcrect1title instruction anchor missing: {anchor}")

    segments = macho_segments(binary)
    literal_evidence = {
        key: decode_literal(binary, metadata, segments, key, site)
        for key, site in LITERAL_SITES.items()
    }
    localized = json.loads(localization_bytes)
    page_titles = {str(index): localized[f"w{index}"] for index in range(8)}
    help_groups = {
        "0": ["helpw00", "helpw01", "helpw02", "helpw03"],
        "1": ["helpw"],
        "2": ["helpw20", "helpw21", "helpw22"],
        "3": ["helpw"],
        "4": ["helpw"],
        "5": ["helpw50", "helpw51", "helpw52"],
        "6": ["helpw60", "helpw61", "helpw62"],
        "7": ["helpw"],
    }
    help_texts = {}
    for page_index, keys in help_groups.items():
        if keys == ["helpw"]:
            key = f"helpw{page_index}"
            if key not in localized:
                raise ValueError(f"localized dynamic help key is missing: {key}")
            help_texts[page_index] = [{"key": key, "text": localized[key], "lookup": "helpw + page index"}]
        else:
            help_texts[page_index] = []
            for key in keys:
                if key not in literal_evidence or key not in localized:
                    raise ValueError(f"help key is not bound to verified source data: {key}")
                help_texts[page_index].append({
                    "key": key,
                    "text": localized[key],
                    "lookup": "static StringLiteral key in selected page branch",
                })

    result = {
        "status": "PASS_HASH_PINNED_NATIVE_TEXT_BINDING",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4"},
        "method": {
            "name": "root.showcrect1title",
            "entry": "0x00B67DFC",
            "body_end": "0x00B68B48",
            "instruction_source": str(ROOT_ISIL.relative_to(PROJECT)),
            "body_sha256": method_hash,
            "active_page_index_field_offset": "0x1F0",
            "title_component_path": "title/titlebt/Text",
            "title_lookup": "localized key w + Int32.ToString(active page index)",
            "help_lookup": "indices 0/2/5/6 use ordered literal fragments; indices 1/3/4/7 use helpw + page index",
            "instruction_anchors": list(EXPECTED_ISIL),
        },
        "pages": {
            index: {
                "index": int(index),
                "title_key": f"w{index}",
                "title": title,
                "help_fragments": help_texts[index],
                "dynamic_value_insertions": len(help_texts[index]) - 1 if index in {"0", "2", "5", "6"} else 0,
            }
            for index, title in page_titles.items()
        },
        "literal_evidence": literal_evidence,
        "source_hashes": hashes,
        "limitations": [
            "The title and help resource keys are bound to root.showcrect1title and the shipped Traditional Chinese localization, but this is static analysis rather than a controlled original-app interaction capture.",
            "The method's dynamic numeric insertions are not all mapped to native runtime values; the prototype marks those positions instead of guessing.",
            "This page-index title mapping does not by itself prove physical workunlock row names or downstream unlock effects.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(PROJECT)),
        "status": result["status"],
        "pages": {key: value["title"] for key, value in result["pages"].items()},
        "title_component_path": result["method"]["title_component_path"],
        "help_binding": result["method"]["help_lookup"],
        "body_sha256": method_hash,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
