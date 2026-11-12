#!/usr/bin/env python3
"""Resolve the shipped no-stock lifespan-pill prompt callbacks."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from decode_native_calendar import metadata_literal
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
    sha256,
)


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
IAP_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/MyIAPManager.txt"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-useitemv-callback-analysis.json"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "iap_isil": "891ad50ff056d94893b0f56443ed4b70e678df6284a1a47f2a3486efc8e5bb02",
    "localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

# Code sites are ARM64 file virtual addresses. The corresponding raw ADRP/ADD
# pair is decoded before reading its IL2CPP metadata usage handle.
STRING_SITES = {
    "useitemv_yes_callback": {
        "adrp": 0x00B95424,
        "add": 0x00B95428,
        "register": 8,
        "global_va": 0x01E6FC10,
        "literal": "showbuyfish",
    },
    "useitemv_no_callback": {
        "adrp": 0x00B95430,
        "add": 0x00B95434,
        "register": 8,
        "global_va": 0x01E6EA90,
        "literal": "ondayevent",
    },
    "useitemv_no_stock_prompt_prefix": {
        "adrp": 0x00B953EC,
        "add": 0x00B953F0,
        "register": 8,
        "global_va": 0x01E68DA0,
        "literal": "asknodrug",
    },
    "ondayevent_flag_key": {
        "adrp": 0x00B93260,
        "add": 0x00B93264,
        "register": 8,
        "global_va": 0x01E6EA90,
        "literal": "ondayevent",
    },
    "showbuyfish_offline_tip_key": {
        "adrp": 0x00B963F4,
        "add": 0x00B963F8,
        "register": 8,
        "global_va": 0x01E6C828,
        "literal": "helpnonet1",
    },
}


def read_pinned(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    actual = sha256(raw)
    if actual != expected:
        raise ValueError(f"{path.relative_to(PROJECT)} SHA-256 changed: {actual}")
    return raw


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL body missing: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:] if end < 0 else text[start:end]


def method_instructions(body: str) -> dict[int, str]:
    import re

    return {
        int(address, 16): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$", body, flags=re.MULTILINE
        )
    }


def decode_string_site(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]], name: str, site: dict) -> dict:
    va = add_target(
        binary,
        site["add"],
        site["register"],
        adrp_target(binary, site["adrp"], site["register"]),
    )
    if va != site["global_va"]:
        raise ValueError(f"{name}: reference resolves to {va:#x}, expected {site['global_va']:#x}")
    offset = file_offset_for_va(segments, va, 8)
    usage = struct.unpack_from("<Q", binary, offset)[0]
    kind = (usage & 0xE0000000) >> 29
    if kind != 5:
        raise ValueError(f"{name}: expected IL2CPP StringLiteral usage kind 5, got {kind}")
    literal_index = (usage & 0x1FFFFFFF) >> 1
    literal, byte_length, data_index = metadata_literal(metadata, literal_index)
    if literal != site["literal"]:
        raise ValueError(f"{name}: expected {site['literal']!r}, got {literal!r}")
    return {
        "global_va": hex(va),
        "file_offset": hex(offset),
        "usage_handle": hex(usage),
        "usage_kind": "StringLiteral",
        "literal_index": literal_index,
        "literal": literal,
        "utf8_bytes": byte_length,
        "metadata_data_index": data_index,
        "reference_instructions": [hex(site["adrp"]), hex(site["add"])],
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_raw = read_pinned(ROOT_ISIL, EXPECTED_HASHES["root_isil"])
    iap_raw = read_pinned(IAP_ISIL, EXPECTED_HASHES["iap_isil"])
    localization_raw = read_pinned(LOCALIZATION, EXPECTED_HASHES["localization"])
    for label, actual, expected in (
        ("UnityFramework", sha256(binary), EXPECTED_UNITY_SHA256),
        ("global-metadata.dat", sha256(metadata), EXPECTED_METADATA_SHA256),
    ):
        if actual != expected:
            raise ValueError(f"{label} SHA-256 changed: {actual}")

    root = root_raw.decode("utf-8")
    iap = iap_raw.decode("utf-8")
    localization = json.loads(localization_raw)
    useitemv_body = method_body(root, "System.Void useitemv(System.Int32 p0n, System.Int32 num)")
    ondayevent_body = method_body(root, "System.Void ondayevent()")
    dayevent_body = method_body(root, "System.Void dayevent()")
    showbuyfish_body = method_body(root, "System.Void showbuyfish()")
    iap_showitems_body = method_body(iap, "System.Void showitems()")
    useitemv = method_instructions(useitemv_body)
    ondayevent = method_instructions(ondayevent_body)
    dayevent = method_instructions(dayevent_body)
    showbuyfish = method_instructions(showbuyfish_body)

    expected_instructions = [
        (useitemv, 0x00B953EC, "ADRP X8, 0x12D3000"),
        (useitemv, 0x00B953F0, "ADD X8, X8, 0xDA0"),
        (useitemv, 0x00B95424, "ADRP X8, 0x12DA000"),
        (useitemv, 0x00B95428, "ADD X8, X8, 0xC10"),
        (useitemv, 0x00B95430, "ADRP X8, 0x12D9000"),
        (useitemv, 0x00B95434, "ADD X8, X8, 0xA90"),
        (useitemv, 0x00B95448, "BL 0xB92B70"),
        (ondayevent, 0x00B93260, "ADRP X8, 0x12DB000"),
        (ondayevent, 0x00B93264, "ADD X8, X8, 0xA90"),
        (showbuyfish, 0x00B963F4, "ADRP X8, 0x12D6000"),
        (showbuyfish, 0x00B963F8, "ADD X8, X8, 0x828"),
    ]
    for instructions, address, expected in expected_instructions:
        actual = instructions.get(address)
        if actual != expected:
            raise ValueError(f"{address:#x}: expected {expected!r}, got {actual!r}")

    if ("Call root.showask" not in useitemv_body
            or ondayevent.get(0x00B93284) != "B 0xB93298"
            or dayevent.get(0x00B93298) != "SUB X31, X31, 0xC0"):
        raise ValueError("The item confirmation or ondayevent callback path changed")
    if ("Move [X31+12], W2" not in useitemv_body
            or "Call Int32.ToString" not in useitemv_body
            or "Call String.Concat" not in useitemv_body
            or "Call mydicbool.get_Item" not in ondayevent_body):
        raise ValueError("The no-stock prompt index or ondayevent flag gate changed")
    if "Call MyIAPManager.showitems" not in showbuyfish_body:
        raise ValueError("root.showbuyfish no longer reaches MyIAPManager.showitems")
    if "Call root.showtip" not in showbuyfish_body:
        raise ValueError("root.showbuyfish no longer has its offline tip path")
    if localization.get("asknodrug1") != "當前未持有仙靈延寿丹，要前往商店購買嗎？":
        raise ValueError("The localized no-stock lifespan-pill prompt changed")
    if localization.get("noshop") != "測試版暫不開放這個功能":
        raise ValueError("The localized no-shop notice changed")

    segments = macho_segments(binary)
    decoded = {
        name: decode_string_site(binary, metadata, segments, name, site)
        for name, site in STRING_SITES.items()
    }
    report = {
        "status": "PASS_HASH_PINNED_NO_STOCK_CALLBACKS_RESOLVED",
        "target": {
            "application": "/Applications/建立門派.app/Wrapper/ProductName.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "global_metadata_sha256": EXPECTED_METADATA_SHA256,
        },
        "sources": {
            "root_isil": {"path": str(ROOT_ISIL.relative_to(PROJECT)), "sha256": sha256(root_raw)},
            "iap_isil": {"path": str(IAP_ISIL.relative_to(PROJECT)), "sha256": sha256(iap_raw)},
            "localization": {"path": str(LOCALIZATION.relative_to(PROJECT)), "sha256": sha256(localization_raw)},
            "analyzer": {"path": str(Path(__file__).relative_to(PROJECT)), "sha256": sha256(Path(__file__).read_bytes())},
        },
        "no_stock_prompt": {
            "slot": 1,
            "localized_key": "asknodrug1",
            "localized_text": localization["asknodrug1"],
            "native_key_construction": "asknodrug + num; useitemv converts its num argument to text before dictionary lookup",
            "native_useitemv_calls": "root.showask(text, yesfunc, null, nofunc, null)",
            "yes_callback": decoded["useitemv_yes_callback"],
            "no_callback": decoded["useitemv_no_callback"],
        },
        "yes_callback_chain": {
            "callback": "root.showbuyfish()",
            "next_call": "MyIAPManager.showitems()",
            "offline_tip_key": "helpnonet1",
            "offline_tip": localization.get("helpnonet1"),
            "platform_store_or_transaction": "UNRESOLVED_EXTERNAL_IAP_BEHAVIOR",
        },
        "no_callback_chain": {
            "callback": "root.ondayevent()",
            "gate_key": "ondayevent",
            "gate_literal": decoded["ondayevent_flag_key"],
            "when_gate_true": "root.dayevent()",
            "pending_event_queue_order_and_dispatch": "UNRESOLVED",
        },
        "local_no_shop_resource": {
            "key": "noshop",
            "text": localization["noshop"],
            "native_showbuyfish_binding": "NOT_PROVEN_BY_THIS_ANALYSIS",
        },
        "limitations": [
            "The callback names and immediate direct callees are statically resolved from hash-pinned ARM64 and metadata; no original-app click was replayed.",
            "The callback reaches the Unity IAP/store interface, but product availability, receipts, transaction results, and server effects remain unobserved.",
            "The no callback invokes ondayevent; effects when flags['ondayevent'] is true depend on the pending root.events queue, whose full runtime order is not modeled in the replica.",
            "The localized noshop string exists in the shipped resources, but this analysis does not prove which IAP runtime branch displays it.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"{report['status']}; yes={decoded['useitemv_yes_callback']['literal']}; no={decoded['useitemv_no_callback']['literal']}; evidence={OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
