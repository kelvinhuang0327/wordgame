#!/usr/bin/env python3
"""Pin the native showfloats number format and zero-on-missing float lookup."""
from __future__ import annotations

import hashlib
import json
import struct
import sys
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
SHOWFLOATS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/showfloats.txt"
MYDICFLOAT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicfloat.txt"
SHOWFLOATS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/showfloats.cs"
MYDICFLOAT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mydicfloat.cs"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
WORK_KEYS = PROJECT / "research/evidence/native-work-resource-keys.json"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
RUNTIME_SCREEN = PROJECT / "research/private/runtime/native-window-20261025.png"
OUTPUT = PROJECT / "research/evidence/native-float-number-format-analysis.json"

EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "showfloats_isil": "57b7d7bafdc1092b0f944fc1210561b210ccd60b116be3e3e7060b1d6b909f2f",
    "mydicfloat_isil": "f3a98d77741970620da5bcd547fdafd1a08b1925b5b04494dc9ae9f8203c03cd",
    "showfloats_cs": "1c66915b7f74e239074725c49ed0efe7e5b71ff704affe1ff3305986de5462df",
    "mydicfloat_cs": "1872de23db6eb3ead197d89707a2f72aac918c68fd60bf6c3a2b3d6aeaf89743",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "native_resource_keys": "17374fa4964aa6b8f06cb9ff58fd39dbabaaa5f1f4dc6ea5d726fd4709a08065",
    "localization": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "runtime_screen": "dfb7302ff9b7199940e4a7005d9d9abaa7337cf1775051553d4881344dd2514f",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pinned(path: Path, name: str) -> bytes:
    data = path.read_bytes()
    actual = sha256(data)
    if actual != EXPECTED_SHA256[name]:
        raise ValueError(f"{path} SHA-256 changed: {actual}")
    return data


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    for path, name in (
        (UNITY, "unityframework"), (METADATA, "metadata"),
        (SHOWFLOATS_ISIL, "showfloats_isil"), (MYDICFLOAT_ISIL, "mydicfloat_isil"),
        (SHOWFLOATS_CS, "showfloats_cs"), (MYDICFLOAT_CS, "mydicfloat_cs"),
        (ROOT_ISIL, "root_isil"),
        (WORK_KEYS, "native_resource_keys"), (LOCALIZATION, "localization"),
        (RUNTIME_SCREEN, "runtime_screen"),
    ):
        pinned(path, name)

    sys.path.insert(0, str(PROJECT / "scripts"))
    from analyze_native_population_capacity import method_instructions
    from decode_native_retarspeed_literals import parse_isil_method, scan_literal_references
    from extract_static_game_data import file_offset_for_va, macho_segments, u32

    showfloats_text = SHOWFLOATS_ISIL.read_text(encoding="utf-8")
    mydicfloat_text = MYDICFLOAT_ISIL.read_text(encoding="utf-8")
    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    shownumf = method_instructions(showfloats_text, "System.String shownumf(System.Double num0)")
    update = method_instructions(showfloats_text, "System.Void Update()")
    getter = method_instructions(mydicfloat_text, "System.Double get_Item(System.String i)")
    people_speeds = method_instructions(root_text, "System.String peoplespeeds()")
    showlrect0 = method_instructions(root_text, "System.Void showlrect0()")
    require(shownumf.get("0x00c0fe48") == "FCMP D8, D0", "showfloats.shownumf threshold comparison changed")
    require(shownumf.get("0x00c0fe4c") == "B.PL 0xC0FE74", "showfloats.shownumf threshold branch changed")
    require(shownumf.get("0x00c0fe80") == "FDIV D0, D8, D0", "showfloats.shownumf scaling changed")
    require(shownumf.get("0x00c0fe5c") == "BL 0xF3E114" and shownumf.get("0x00c0fe94") == "BL 0xF3E114",
            "showfloats.shownumf Double.ToString(format) calls changed")
    require(update.get("0x00c0ffd0") == "BL 0xB3C18C" and update.get("0x00c0ffd4") == "BL 0xC0FDD4",
            "showfloats.Update no longer reads mydicfloat then formats the value")
    require(people_speeds.get("0x00b667a0") == "BL 0xB3C18C"
            and people_speeds.get("0x00b667b4") == "BL 0xF3E114"
            and people_speeds.get("0x00b66820") == "BL 0xE00DC8",
            "root.peoplespeeds ledger read, f2 formatter, or string concatenation changed")
    require(showlrect0.get("0x00b65ce0") == "BL 0xB666F8",
            "root.showlrect0 no longer writes the native people speed string")
    require(getter.get("0x00b3c1f4") == "CBZ W0, 0xB3C21C"
            and getter.get("0x00b3c1f0") == "FMOV D0, X31"
            and getter.get("0x00b3c21c") == "LDP X29, X30, [X31 + 0x30]",
            "mydicfloat.get_Item missing-key zero path changed")
    require("private string id; //Field offset: 0x28" in SHOWFLOATS_CS.read_text(encoding="utf-8"),
            "showfloats id field changed")
    require("public Dictionary<String, Double> re; //Field offset: 0x10" in MYDICFLOAT_CS.read_text(encoding="utf-8"),
            "mydicfloat no longer stores Double balances")

    binary = UNITY.read_bytes()
    segments = macho_segments(binary)
    raw_sites = {
        0xC0FE3C: 0xD2D10009, 0xC0FE40: 0xF2E81869, 0xC0FE44: 0x9E670120,
        0xC0FE48: 0x1E602100, 0xC0FE4C: 0x54000145, 0xC0FE5C: 0x940CB8AE,
        0xC0FE80: 0x1E601900, 0xC0FE94: 0x940CB8A0, 0xC0FFD0: 0x97FCB06F,
        0xC0FFD4: 0x97FFFF80, 0xB3C1F0: 0x9E6703E0, 0xB3C1F4: 0x34000140,
        0xB65CE0: 0x94000286, 0xB667A0: 0x97FF567B, 0xB667B4: 0x940F5E58, 0xB66820: 0x940A696A,
    }
    actual_words = {hex(address): u32(binary, file_offset_for_va(segments, address, 4)) for address in raw_sites}
    for address, expected in raw_sites.items():
        require(actual_words[hex(address)] == expected, f"raw ARM64 word changed at {address:#x}")
    threshold_bits = (0x40C3 << 48) | (0x8800 << 32)
    require(struct.unpack(">d", threshold_bits.to_bytes(8, "big"))[0] == 10_000,
            "showfloats.shownumf threshold no longer decodes to 10,000")

    references = scan_literal_references(
        binary, METADATA.read_bytes(), segments,
        parse_isil_method(showfloats_text, "System.String shownumf(System.Double num0)"),
    )

    def require_literal(value: str, site: str) -> dict:
        row = next((item for item in references if item["value"] == value
                    and item["reference_instructions"][0] == site.lower()), None)
        require(row is not None, f"showfloats.shownumf literal {value!r} missing at {site}")
        return row

    f2_init = require_literal("f2", "0xc0fe08")
    f2_use = require_literal("f2", "0xc0fe34")
    wan_init = require_literal("wan", "0xc0fe14")
    wan_use = require_literal("wan", "0xc0febc")
    rate_references = scan_literal_references(
        binary, METADATA.read_bytes(), segments,
        parse_isil_method(root_text, "System.String peoplespeeds()"),
    )

    def require_rate_literal(value: str, site: str) -> dict:
        row = next((item for item in rate_references if item["value"] == value
                    and item["reference_instructions"][0] == site.lower()), None)
        require(row is not None, f"root.peoplespeeds literal {value!r} missing at {site}")
        return row

    people_speed_key = require_rate_literal("peoplespeed", "0xb6674c")
    rate_f2 = require_rate_literal("f2", "0xb66734")
    rate_plus = require_rate_literal("+", "0xb66728")
    rate_slash = require_rate_literal("/", "0xb66740")
    rate_seconds = require_rate_literal("s", "0xb66758")
    work_keys = json.loads(WORK_KEYS.read_text(encoding="utf-8"))
    localization = json.loads(LOCALIZATION.read_text(encoding="utf-8"))
    require(work_keys["localization"]["labels"].get("money") == "靈石"
            and work_keys["localization"]["labels"].get("people") == "庇護民眾",
            "native money/people key labels changed")
    require(localization.get("wan") == "萬", "localized wan suffix changed")
    require(any(row.get("money_resource_key") == "money" for row in work_keys["observed_flows"])
            and any(row.get("people_resource_key") == "people" for row in work_keys["observed_flows"]),
            "native money/people resource keys changed")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_FLOAT_FORMAT_WITH_RUNTIME_RATE_OBSERVATION",
        "target": {
            "bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4",
            "architecture": "arm64", "unityframework_sha256": EXPECTED_SHA256["unityframework"],
            "metadata_sha256": EXPECTED_SHA256["metadata"],
        },
        "sources": {
            name: {"path": str(path.relative_to(PROJECT)), "sha256": EXPECTED_SHA256[name]}
            for name, path in (
                ("showfloats_isil", SHOWFLOATS_ISIL), ("mydicfloat_isil", MYDICFLOAT_ISIL),
                ("showfloats_cs", SHOWFLOATS_CS), ("mydicfloat_cs", MYDICFLOAT_CS),
                ("root_isil", ROOT_ISIL),
                ("native_resource_keys", WORK_KEYS), ("localization", LOCALIZATION),
                ("runtime_screen", RUNTIME_SCREEN),
            )
        },
        "display_path": {
            "component": "showfloats",
            "update_method": "System.Void Update()",
            "value_source": "root.floats[id] via mydicfloat.get_Item(System.String)",
            "formatter": "showfloats.shownumf(System.Double)",
            "update_calls": {"float_getter": "0x00C0FFD0 -> 0x00B3C18C", "formatter": "0x00C0FFD4 -> 0x00C0FDD4"},
        },
        "format": {
            "threshold": 10000,
            "threshold_raw_words": {hex(address): hex(value) for address, value in raw_sites.items() if address in (0xC0FE3C, 0xC0FE40, 0xC0FE44)},
            "comparison_branch": "B.PL to the compact branch when the input is >= 10,000",
            "below_threshold": "Double.ToString(\"f2\"): fixed-point with two decimal places; no grouping or suffix",
            "at_or_above_threshold": "divide by 10,000, format with f2, append the localized wan string",
            "format_semantics_reference": "https://learn.microsoft.com/en-us/dotnet/standard/base-types/standard-numeric-format-strings",
            "format_literal_references": {"f2_static_initialization": f2_init, "f2_format_use": f2_use},
            "suffix_literal_references": {"wan_static_initialization": wan_init, "wan_compact_concatenation": wan_use},
            "suffix": localization["wan"],
        },
        "resource_keys": {
            "stones": {"float_key": "money", "native_label": work_keys["localization"]["labels"]["money"]},
            "protectedPeople": {"float_key": "people", "native_label": work_keys["localization"]["labels"]["people"]},
        },
        "missing_key_behavior": {
            "method": "mydicfloat.get_Item(System.String)",
            "return_value": 0.0,
            "verified_instructions": {"lookup_missing": "0x00B3C1F4 CBZ W0, 0xB3C21C", "zero_return_register": "0x00B3C1F0 FMOV D0, X31"},
        },
        "people_rate_display": {
            "method": "root.peoplespeeds()",
            "showlrect0_call": "0x00B65CE0 -> 0x00B666F8",
            "source": "root.floats[peoplespeed] via mydicfloat.get_Item; missing key is 0.0",
            "static_format": "prefix +, Double.ToString(\"f2\"), then /s; no threshold, scaling, or grouping",
            "literal_references": {"key": people_speed_key, "f2": rate_f2, "plus": rate_plus, "slash": rate_slash, "seconds": rate_seconds},
            "static_output_shape": "+{peoplespeed formatted to two decimals}/s",
            "runtime_observation": {
                "authority": "controlled-replay",
                "confidence": "observed",
                "rea_evidence_id": "ev_6bb3e11187cdd90052a2b50b2c509916388edda0450401396ae73038728a3b62",
                "capture_target_sha256": "4b8d7973de58af1ac45519615d8318fa7407e50d439464b4de9967bf2cb992f7",
                "screenshot_sha256": "abb9b889ec582c425bb56343adb41fa4c39519fac6165de6d10f5f905c3aea00",
                "app_version": "1.368",
                "app_build": "4",
                "unityframework_sha256": EXPECTED_SHA256["unityframework"],
                "local_reference_screenshot": {
                    "path": str(RUNTIME_SCREEN.relative_to(PROJECT)),
                    "sha256": EXPECTED_SHA256["runtime_screen"],
                    "observed_text": "庇護民眾 439.55萬 +32.40/旬"
                },
                "observed_output_shape": "+{peoplespeed displayed to two decimals}/旬",
                "reconciliation": "Runtime UI output conflicts with the root.peoplespeeds static string literal /s. The screen output is observed; the transformation or alternate binding that produces /旬 is unresolved."
            },
        },
        "raw_instruction_words": actual_words,
        "prototype": "Native floats.money and floats.people use showfloats formatting in the status resource list when an imported float map exists; missing keys display 0.00. The people row follows the observed native UI and shows +{f2}/旬; a missing speed key displays +0.00/旬. The static root.peoplespeeds literal still resolves to /s, so its route to the observed UI string remains unresolved. Local-only saves keep prototype values and omit the native rate.",
        "limitations": [
            "The generic showfloats id-to-ledger behavior is verified; exact serialized scene bindings for each visible resource row were not recovered in this increment.",
            "The root.peoplespeeds static /s literal conflicts with the controlled native UI /旬 observation; the conversion or alternate binding remains unresolved.",
            "Native runtime midpoint formatting and unusual non-finite values are not independently compared against controlled original-app output.",
        ],
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status']}: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
