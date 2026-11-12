#!/usr/bin/env python3
"""Verify the lazy native legacy-name path and its localized lookup keys."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import UnityPy


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-legacy-name-analysis.json"
PRIVATE_SAMPLE = PROJECT / "research/private/samples/resources.assets-40-af.json"
LEGACY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/legacy.txt"
DICTIONARY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
DNS_LAYOUT = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(source: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = source.find(marker)
    if start < 0:
        raise RuntimeError(f"Missing method: {signature}")
    end = source.find("\nMethod: ", start + len(marker))
    return source[start:] if end < 0 else source[start:end]


def verify(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def extract_traditional_chinese_af(asset_path: Path) -> tuple[dict, dict]:
    environment = UnityPy.load(str(asset_path))
    matches = []
    for obj in environment.objects:
        if obj.type.name != "TextAsset" or obj.path_id != 40:
            continue
        text_asset = obj.read()
        if text_asset.m_Name != "af":
            continue
        raw = text_asset.m_Script.encode("utf-8") if isinstance(text_asset.m_Script, str) else bytes(text_asset.m_Script)
        matches.append((raw, json.loads(raw.decode("utf-8"))))
    verify(len(matches) == 1, f"Expected one resources.assets TextAsset af at path ID 40, found {len(matches)}")
    return matches[0]


def main() -> None:
    app_inventory = json.loads((PROJECT / "research/evidence/app-inventory.json").read_text(encoding="utf-8"))
    creation_analysis = json.loads((PROJECT / "research/evidence/native-legacy-creation-analysis.json").read_text(encoding="utf-8"))
    unity_assets = json.loads((PROJECT / "research/evidence/unity-assets.json").read_text(encoding="utf-8"))

    bundle = Path(app_inventory["resolved_bundle"])
    framework = bundle / "Frameworks/UnityFramework.framework/UnityFramework"
    resources = bundle / "Data/resources.assets"
    native_bytes = framework.read_bytes()
    native_sha = sha256(native_bytes)
    expected_native_sha = creation_analysis["target"]["unityframework_sha256"]
    verify(native_sha == expected_native_sha, "Installed UnityFramework hash differs from the pinned legacy-creation target")

    af_asset = next(
        item for item in unity_assets["text_assets"]
        if item.get("file") == "resources.assets" and item.get("path_id") == 40 and item.get("name") == "af"
    )
    af_bytes, af_text = extract_traditional_chinese_af(resources)
    verify(sha256(af_bytes) == af_asset["sha256"], "Extracted Traditional Chinese af TextAsset hash differs from the pinned inventory")
    private_text = json.loads(PRIVATE_SAMPLE.read_text(encoding="utf-8"))
    verify(af_text == private_text, "The private af sample no longer matches the installed TextAsset")

    localized_keys = [
        *(f"lg{index}" for index in range(8)),
        *(f"equip4{index}" for index in range(6)),
        "legacyname",
        "legacyname0",
    ]
    localized_terms = {key: af_text[key] for key in localized_keys}

    legacy_text = LEGACY_ISIL.read_text(encoding="utf-8")
    getter = method_body(legacy_text, "System.String get_name()")
    initname = method_body(legacy_text, "System.String initname()")
    dictionary_text = DICTIONARY_ISIL.read_text(encoding="utf-8")
    dictionary_item_getter = method_body(dictionary_text, "TValue get_Item(TKey key)")
    dns_layout_text = DNS_LAYOUT.read_text(encoding="utf-8")

    verify("Call String.op_Equality" in getter and "Call legacy.initname, X0" in getter,
           "legacy.get_name no longer shows the empty-name lazy-init path")
    verify("0x00B34754 STR X0, [X19 + 0x28]" in getter,
           "legacy.get_name no longer caches its result in _name at +0x28")
    verify("0x00B34848 LDR X10, [X8 + 0x18]" in initname
           and "0x00B34868 CMP W10, 0x2" in initname
           and "0x00B34958 LDR X11, [X8 + 0x30]" in initname
           and "0x00B34978 CMP W11, 0x2" in initname,
           "legacy.initname c1/c4 loops or active-condition value changed")
    verify("Call String.Concat" in initname and "Call 0xCC027C" in initname,
           "legacy.initname no longer builds lookup keys and appends localized terms")
    verify("Method: TValue get_Item(TKey key)" in dictionary_item_getter
           and "0x00CC027C STP" in dictionary_item_getter,
           "legacy-name dictionary call target no longer resolves to Dictionary.get_Item")
    verify("public static Dictionary<String, String> af; //Field offset: 0x18" in dns_layout_text,
           "dns.af localized dictionary field layout changed")
    verify("0x00B3499C LDR W8, [X0 + 0xE0]" in initname
           and "0x00B349A0 TBZ X9, 0x0, 0xB349C8" in initname
           and "0x00B349C0 ADD X8, X8, 0xA00" in initname
           and "0x00B349E4 ADD X8, X8, 0x9F8" in initname,
           "legacy.initname c4-dependent suffix lookup branch changed")

    verify(all(key in af_text for key in localized_keys), "One or more verified name keys are absent from af")
    verify(all(f'"{key}"' in PRIVATE_SAMPLE.read_text(encoding="utf-8") for key in localized_keys),
           "The extracted af sample is missing a required localized key")

    inputs = {
        "unityframework": {
            "path": str(framework),
            "sha256": native_sha,
            "authority": "installed-shipped-artifact",
        },
        "resources_assets_af": {
            "path": str(resources),
            "text_asset_name": "af",
            "path_id": 40,
            "bytes": len(af_bytes),
            "sha256": sha256(af_bytes),
        },
        "legacy_isil": {
            "path": str(LEGACY_ISIL.relative_to(PROJECT)),
            "sha256": sha256(LEGACY_ISIL.read_bytes()),
        },
        "dictionary_isil": {
            "path": str(DICTIONARY_ISIL.relative_to(PROJECT)),
            "sha256": sha256(DICTIONARY_ISIL.read_bytes()),
            "method": "Dictionary<TKey,TValue>.get_Item",
            "entry": "0x00CC027C",
        },
        "dns_layout": {
            "path": str(DNS_LAYOUT.relative_to(PROJECT)),
            "sha256": sha256(DNS_LAYOUT.read_bytes()),
        },
        "extracted_af_sample": {
            "path": str(PRIVATE_SAMPLE.relative_to(PROJECT)),
            "sha256": sha256(PRIVATE_SAMPLE.read_bytes()),
            "matches_installed_text_asset": True,
        },
    }

    evidence = {
        "target": {
            "bundle_id": app_inventory["plist"]["CFBundleIdentifier"],
            "version": f"{app_inventory['plist']['CFBundleShortVersionString']} build {app_inventory['plist']['CFBundleVersion']}",
            "unityframework_sha256": native_sha,
        },
        "procedure": {
            "getter": {
                "name": "legacy.get_name()",
                "entry": "0x00B346C8",
                "behavior": "Compares _name with the constructor's empty string, calls initname when empty, stores the result at legacy +0x28, and otherwise returns the cached name.",
            },
            "generator": {
                "name": "legacy.initname()",
                "entry": "0x00B34774",
                "behavior": "Appends localized lg{index} terms for c1[index] == 2 in index order, then localized equip4{index} terms for c4[index] == 2 in index order, and finally selects legacyname0 when any c4 value is 2 or legacyname otherwise.",
                "lookup": "Keys are resolved through dns.af (Dictionary<String,String>) with Dictionary.get_Item; missing localized keys are not treated as empty strings.",
                "limitations": [
                    "No controlled original-runtime output comparison was collected for generated names.",
                    "The prototype ships the Traditional Chinese af terms; alternate-language runtime parity is not modeled.",
                ],
            },
        },
        "localized_terms": localized_terms,
        "examples": {
            "all_roots_except_water_ice_wind_thunder": {
                "conditions": {"c1_active": [0, 2, 3, 4], "c4_active": []},
                "generated_name": "金木火土神通",
                "confidence": "derived-from-hash-pinned-method-and-installed-resource",
            },
            "water_root_and_dust_whisk": {
                "conditions": {"c1_active": [1], "c4_active": [5]},
                "generated_name": "水拂塵法",
                "confidence": "derived-from-hash-pinned-method-and-installed-resource",
            },
        },
        "inputs": inputs,
        "coverage": {
            "c1_indices": 8,
            "c4_indices": 6,
            "required_localized_keys_present": True,
            "name_is_lazy_and_cached": True,
            "saved_nonempty_name_precedence": True,
        },
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Verified lazy legacy name getter/generator, all {len(localized_keys)} Traditional Chinese lookup keys, and installed source hashes; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
