#!/usr/bin/env python3
"""Recover and verify the native rgbma material and its bundled Metal shader."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import UnityPy
from UnityPy.helpers import CompressionHelper

from decode_native_retarspeed_literals import read_literal
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    ldr_base,
    macho_segments,
)

PROJECT = Path(__file__).resolve().parents[1]
APP_DATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/faceCamera_NestedType__creatface_d__46.txt"
MATERIAL_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Material.txt"
OUTPUT = PROJECT / "research/evidence/native-person-rgbma-shader-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-rgbma-shader-disassembly.txt"
METAL_OUTPUT = PROJECT / "research/evidence/native-person-rgbma-shader.metal"

EXPECTED_ASSET_HASHES = {
    "resources.assets": "7f1a7d0ca5c7cece4df9bd116ca9ebe7668a031f88049bfb3efb98299d29e47f",
    "sharedassets0.assets": "26597fa3d95024b5c34678b6b82285058e95e60c7b5fd739533ddeeea281d916",
}
EXPECTED_ISIL_SHA256 = "041c7b38b213f924e75afe7128a16667443407b5d0ce267691a545599014e47a"
EXPECTED_MATERIAL_ISIL_SHA256 = "37b856bca29287d828399a869367f6d5a642b6d3ffb54f62fd51d45336aa3223"
EXPECTED_SETFLOAT_STRING_ENTRY = 0x016D0BA0
EXPECTED_SHADER_NAME = "Sprites/HSV Default"
EXPECTED_VECTOR_BASE_OFFSET = 0x20
EXPECTED_SHADER_FLOATS = {
    "0.0174532942", "0.298999995", "0.587000012", "0.114", "0.700999975",
    "0.412999988", "0.300000012", "0.588", "0.885999978", "0.167999998",
    "0.330000013", "0.497000009", "0.328000009", "0.0350000001", "0.291999996",
    "1.25", "1.04999995", "0.202999994",
}
EXPECTED_IMPLEMENTATION_CONSTANTS = {
    "degreesToRadians": 0.0174532942,
    "redLuma": 0.298999995,
    "greenLuma": 0.587000012,
    "blueLuma": 0.114,
    "cosRed": 0.700999975,
    "cosGreen": 0.412999988,
    "cosBlueRed": 0.300000012,
    "cosBlueGreen": 0.588,
    "cosBlue": 0.885999978,
    "sinRed": 0.167999998,
    "sinGreen": 0.330000013,
    "sinBlueRed": 0.497000009,
    "sinGreenRed": 0.328000009,
    "sinGreenGreen": 0.0350000001,
    "sinGreenBlue": 0.291999996,
    "sinBlueRedChannel": 1.25,
    "sinBlueGreenChannel": 1.04999995,
    "sinBlueBlueChannel": 0.202999994,
}
MATERIAL_BINDINGS = {
    "body": {
        "material_field_offset": "0x20",
        "hue": (0x48, 0x00B39998), "saturation": (0x4C, 0x00B39960), "value": (0x50, 0x00B3991C),
    },
    "eye": {
        "material_field_offset": "0x28",
        "hue": (0x54, 0x00B39A40), "saturation": (0x58, 0x00B39A10), "value": (0x5C, 0x00B399D4),
    },
    "hair": {
        "material_field_offset": "0x30",
        "hue": (0x60, 0x00B39AE8), "saturation": (0x64, 0x00B39AB8), "value": (0x68, 0x00B39A7C),
    },
    "cloth": {
        "material_field_offset": "0x38",
        "hue": (0x6C, 0x00B39BA4), "saturation": (0x70, 0x00B39B74), "value": (0x74, 0x00B39B38),
    },
}
UNIFORM_BY_CHANNEL = {"hue": "_Hue", "saturation": "_Sat", "value": "_Val"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def one(value):
    return value[0] if isinstance(value, list) else value


def find_rgbma_material(environment):
    materials = []
    for obj in environment.objects:
        if obj.type.name != "Material":
            continue
        material = obj.parse_as_object()
        if material.m_Name == "rgbma":
            materials.append((obj, material))
    if len(materials) != 1:
        raise ValueError(f"expected exactly one rgbma material, found {len(materials)}")
    return materials[0]


def extract_fragment(shader) -> tuple[str, int]:
    compressed_blob = bytes(shader.compressedBlob)
    fragments = []
    for index in range(len(shader.platforms)):
        compressed_size = one(shader.compressedLengths[index])
        decompressed_size = one(shader.decompressedLengths[index])
        offset = one(shader.offsets[index])
        compressed = compressed_blob[offset:offset + compressed_size]
        decompressed = CompressionHelper.decompress_lz4(compressed, decompressed_size)
        cursor = 0
        while True:
            start = decompressed.find(b"fragment Mtl_FragmentOut xlatMtlMain(", cursor)
            if start < 0:
                break
            end = decompressed.find(b"\x00", start)
            if end < 0:
                raise ValueError("Metal fragment program lacks its terminating NUL")
            fragments.append(decompressed[start:end].decode("utf-8"))
            cursor = end + 1
    unique_fragments = list(dict.fromkeys(fragments))
    if len(fragments) != 2 or len(unique_fragments) != 1:
        raise ValueError(f"expected two identical compiled shader variants, got {len(fragments)} programs/{len(unique_fragments)} unique")
    return unique_fragments[0], len(fragments)


def verify_shader_source(shader, fragment: str) -> dict:
    shader_name = shader.m_ParsedForm.m_Name
    if shader_name != EXPECTED_SHADER_NAME:
        raise ValueError(f"rgbma shader changed: expected {EXPECTED_SHADER_NAME!r}, got {shader_name!r}")
    props = {prop.m_Name: prop for prop in shader.m_ParsedForm.m_PropInfo.m_Props}
    required_props = {"_Hue", "_Sat", "_Val"}
    if not required_props <= set(props):
        raise ValueError(f"shader properties missing: {sorted(required_props - set(props))}")
    prop_defaults = {name: float(props[name].m_DefValue_0_) for name in sorted(required_props)}
    if prop_defaults != {"_Hue": 0.0, "_Sat": 1.0, "_Val": 1.0}:
        raise ValueError(f"unexpected rgbma property defaults: {prop_defaults}")

    shader_floats = set(re.findall(r"(?<![A-Za-z0-9_])(?:0?\.\d+|\d+\.\d+)(?![A-Za-z0-9_])", fragment))
    missing = EXPECTED_SHADER_FLOATS - shader_floats
    if missing:
        raise ValueError(f"compiled Metal fragment lost expected HSV constants: {sorted(missing)}")
    required_expressions = (
        "u_xlat16_1.xyz = half3(u_xlat0.www * u_xlat0.xyz);",
        "FGlobals._Hue * half(0.0174532942)",
        "FGlobals._Sat * FGlobals._Val",
        "output.SV_Target0 = half4(u_xlat0);",
    )
    missing_expressions = [expression for expression in required_expressions if expression not in fragment]
    if missing_expressions:
        raise ValueError(f"compiled Metal fragment changed required HSV operations: {missing_expressions}")
    return {
        "shader_name": shader_name,
        "shader_property_defaults": prop_defaults,
        "metal_fragment_variant_count": 2,
        "metal_fragment_unique_variant_count": 1,
        "metal_fragment_sha256": sha256(fragment.encode()),
        "metal_fragment_bytes": len(fragment.encode()),
        "shader_numeric_constants": sorted(shader_floats & EXPECTED_SHADER_FLOATS),
        "input_rgb_is_multiplied_by_alpha_before_transform": True,
        "hue_is_multiplied_by_radians_constant": True,
        "saturation_is_multiplied_by_value": True,
        "output_alpha_path": "sampled texture alpha × vertex alpha, passed through unchanged by the HSV transform",
        "compiled_intermediate_precision": "mixed half and float operations in the shipped Metal program",
    }


def parse_isil(instructions: bytes) -> dict[int, str]:
    parsed = {}
    for line in instructions.decode("utf-8").splitlines():
        match = re.match(r"\s*0x([0-9a-fA-F]+)\s+(.+?)\s*$", line)
        if match:
            parsed[int(match.group(1), 16)] = match.group(2)
    return parsed


def native_uniform_string(binary: bytes, metadata: bytes, segments, instruction_map: dict[int, str], callsite: int) -> dict:
    load_sites = [
        address for address in sorted(instruction_map)
        if callsite - 0x20 <= address < callsite
        and re.fullmatch(r"LDR X1, \[X\d+\]", instruction_map[address], re.IGNORECASE)
    ]
    if not load_sites:
        raise ValueError(f"could not find SetFloat(string) argument load before {callsite:#x}")
    load_site = load_sites[-1]
    load_register = re.fullmatch(r"LDR X1, \[(X\d+)\]", instruction_map[load_site], re.IGNORECASE).group(1).upper()
    if ldr_base(binary, segments, load_site, expected_rt=1) != int(load_register[1:]):
        raise ValueError(f"raw ARM64 argument load disagrees with ISIL at {load_site:#x}")

    add_sites = [
        address for address in sorted(instruction_map)
        if address < load_site
        and re.fullmatch(rf"ADD {load_register}, {load_register}, 0x[0-9a-fA-F]+", instruction_map[address], re.IGNORECASE)
    ]
    if not add_sites:
        raise ValueError(f"could not find the string-literal ADD for {load_register} before {load_site:#x}")
    add_site = add_sites[-1]
    adrp_sites = [
        address for address in sorted(instruction_map)
        if address < add_site
        and re.fullmatch(rf"ADRP {load_register}, 0x[0-9a-fA-F]+", instruction_map[address], re.IGNORECASE)
    ]
    if not adrp_sites:
        raise ValueError(f"could not find the string-literal ADRP for {load_register} before {add_site:#x}")
    adrp_site = adrp_sites[-1]
    if add_site != adrp_site + 4:
        raise ValueError(f"expected adjacent ADRP/ADD literal address calculation at {adrp_site:#x}/{add_site:#x}")

    page = adrp_target(binary, adrp_site, int(load_register[1:]))
    storage = add_target(binary, add_site, int(load_register[1:]), page)
    literal = read_literal(binary, metadata, storage, segments)
    return {
        "string": literal["value"],
        "storage_address": literal["storage_address"],
        "encoded_usage": literal["encoded_usage"],
        "literal_index": literal["literal_index"],
        "arm64_adrp_va": hex(adrp_site),
        "arm64_add_va": hex(add_site),
        "arm64_load_va": hex(load_site),
        "resolution": "raw ARM64 ADRP/ADD plus hash-matched IL2CPP StringLiteral usage handle",
    }


def verify_bindings(binary: bytes, metadata: bytes, isil: bytes) -> list[dict]:
    instruction_map = parse_isil(isil)
    segments = macho_segments(binary)
    records = []
    for material, channels in MATERIAL_BINDINGS.items():
        for channel in UNIFORM_BY_CHANNEL:
            data_offset, callsite = channels[channel]
            expected_load = f"ldr s0, [x8 + 0x{data_offset:x}]"
            load_sites = [
                address for address in sorted(instruction_map)
                if callsite - 0x20 <= address < callsite
                and instruction_map[address].casefold() == expected_load
            ]
            if not load_sites:
                raise ValueError(f"{material}.{channel} vector load changed near {callsite:#x}")
            load_site = load_sites[-1]
            expected_slot = (data_offset - EXPECTED_VECTOR_BASE_OFFSET) // 4
            if data_offset < EXPECTED_VECTOR_BASE_OFFSET or expected_slot not in range(10, 22):
                raise ValueError(f"{material}.{channel} does not address a material vector slot")
            window = " ".join(instruction_map.get(address, "") for address in range(load_site, callsite + 1, 4))
            divides_by_100 = "FDIV S0, S0, S1" in window
            if divides_by_100 != (channel != "hue"):
                raise ValueError(f"unexpected native /100 scaling for {material}.{channel}: {window}")
            setfloat_target = branch_target(binary, segments, callsite)
            if setfloat_target != EXPECTED_SETFLOAT_STRING_ENTRY:
                raise ValueError(f"SetFloat call at {callsite:#x} targets {setfloat_target:#x}, not its string overload")
            property_reference = native_uniform_string(binary, metadata, segments, instruction_map, callsite)
            property_name = property_reference["string"]
            if property_name != UNIFORM_BY_CHANNEL[channel]:
                raise ValueError(f"{material}.{channel} resolves to {property_name!r}, expected {UNIFORM_BY_CHANNEL[channel]}")
            records.append({
                "material_group": material,
                "material_field_offset": channels["material_field_offset"],
                "channel": channel,
                "shader_property": property_name,
                "property_string_reference": property_reference,
                "appearance_vector_slot": expected_slot,
                "array_data_byte_offset": hex(data_offset),
                "native_setfloat_call_va": hex(callsite),
                "native_setfloat_overload_entry_va": hex(setfloat_target),
                "native_integer_divisor": 100 if divides_by_100 else 1,
                "confidence": "raw ARM64 literal reference resolves to the shader uniform; value slot and native integer scaling are hash-pinned",
            })
    return records


def verify_setfloat_string_overload(material_isil: bytes) -> int:
    source = material_isil.decode("utf-8")
    pattern = (
        r"Method: System\.Void SetFloat\(System\.String name, System\.Single value\)"
        r"\s*\n\s*\nDisassembly:\s*\n\s*0x([0-9A-Fa-f]+)"
    )
    matches = re.findall(pattern, source)
    if len(matches) != 1:
        raise ValueError(f"expected one Material.SetFloat(string,float) disassembly, found {len(matches)}")
    entry = int(matches[0], 16)
    if entry != EXPECTED_SETFLOAT_STRING_ENTRY:
        raise ValueError(
            f"Material.SetFloat(string,float) entry changed: expected {EXPECTED_SETFLOAT_STRING_ENTRY:#x}, got {entry:#x}"
        )
    return entry


def main() -> None:
    asset_bytes = {name: (APP_DATA / name).read_bytes() for name in EXPECTED_ASSET_HASHES}
    asset_hashes = {name: sha256(payload) for name, payload in asset_bytes.items()}
    for name, expected in EXPECTED_ASSET_HASHES.items():
        if asset_hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 mismatch: expected {expected}, got {asset_hashes[name]}")
    unity_hash = sha256(UNITY.read_bytes())
    metadata_hash = sha256(METADATA.read_bytes())
    isil = ISIL.read_bytes()
    material_isil = MATERIAL_ISIL.read_bytes()
    isil_hash = sha256(isil)
    material_isil_hash = sha256(material_isil)
    if unity_hash != EXPECTED_UNITY_SHA256 or metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError("UnityFramework or global-metadata.dat hash mismatch")
    if isil_hash != EXPECTED_ISIL_SHA256:
        raise ValueError(f"faceCamera ISIL SHA-256 mismatch: {isil_hash}")
    if material_isil_hash != EXPECTED_MATERIAL_ISIL_SHA256:
        raise ValueError(f"UnityEngine Material ISIL SHA-256 mismatch: {material_isil_hash}")
    setfloat_string_entry = verify_setfloat_string_overload(material_isil)

    environment = UnityPy.load(str(APP_DATA / "resources.assets"), str(APP_DATA / "sharedassets0.assets"))
    material_object, material = find_rgbma_material(environment)
    shader = material.m_Shader.read()
    if material_object.path_id != 4 or shader.object_reader.path_id != 40:
        raise ValueError(f"unexpected native rgbma material/shader object IDs: {material_object.path_id}/{shader.object_reader.path_id}")
    fragment, _ = extract_fragment(shader)
    shader_facts = verify_shader_source(shader, fragment)
    bindings = verify_bindings(UNITY.read_bytes(), METADATA.read_bytes(), isil)

    implementation = (PROJECT / "src/native-person-face-renderer.mjs").read_text()
    for name, value in EXPECTED_IMPLEMENTATION_CONSTANTS.items():
        if not re.search(rf"\b{re.escape(name)}:\s*{re.escape(str(value))}(?:,|\s)", implementation):
            raise ValueError(f"browser port does not contain pinned shader constant {name}={value}")
    if not re.search(r"value \* c\.blueLuma \+ cosine \* c\.cosBlue - sine \* c\.sinBlueBlueChannel", implementation):
        raise ValueError("browser port blue-channel hue term does not match the recovered Metal expression")

    header = (
        "// Compiled Metal fragment extracted from the installed app's rgbma Shader compressedBlob.\n"
        "// Generated shader program, not original HLSL/ShaderLab source.\n"
        f"// Source Unity asset SHA-256: {asset_hashes['sharedassets0.assets']}\n\n"
    )
    metal = header + fragment + "\n"
    METAL_OUTPUT.write_text(metal)

    result = {
        "schema_version": 1,
        "target": {
            "application": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "unity_version": "2022.3.62f3",
            "architecture": "arm64",
        },
        "sources": {
            "UnityFramework_sha256": unity_hash,
            "global_metadata_sha256": metadata_hash,
            "resources_assets_sha256": asset_hashes["resources.assets"],
            "sharedassets0_assets_sha256": asset_hashes["sharedassets0.assets"],
            "faceCamera_creatface_ISIL_sha256": isil_hash,
            "UnityEngine_Material_ISIL_sha256": material_isil_hash,
            "metal_source_evidence": str(METAL_OUTPUT.relative_to(PROJECT)),
        },
        "native_material": {
            "name": material.m_Name,
            "source_assets_file": material_object.assets_file.name,
            "path_id": material_object.path_id,
            "shader_assets_file": shader.object_reader.assets_file.name,
            "shader_path_id": shader.object_reader.path_id,
            "shader": shader_facts,
        },
        "native_material_setfloat_bindings": bindings,
        "native_setfloat_overload": {
            "signature": "System.Void UnityEngine.Material.SetFloat(System.String name, System.Single value)",
            "entry_va": hex(setfloat_string_entry),
            "material_ISIL_sha256": material_isil_hash,
            "verified_callsite_count": len(bindings),
        },
        "browser_port": {
            "implementation": "src/native-person-face-renderer.mjs",
            "transform": "algebraic 4x5 RGB matrix derived from the compiled Metal fragment's HSV expressions",
            "hue_units": "all four native hue slots (10, 13, 16, 19) resolve through raw ARM64 StringLiteral references to Material.SetFloat(\"_Hue\", value) and are passed directly as degrees; compiled shader multiplies by 0.0174532942",
            "saturation_and_value_units": "all four saturation slots (11, 14, 17, 20) resolve to Material.SetFloat(\"_Sat\", value), and all four value slots (12, 15, 18, 21) resolve to Material.SetFloat(\"_Val\", value); both channels divide native integers by 100",
            "known_difference": "Matrix algebra preserves the compiled transform, but does not emulate each intermediate half-float rounding operation.",
        },
        "limitations": [
            "No controlled original-app rendered-pixel capture is available for pixel-by-pixel comparison.",
            "Unity color-space transfer and GPU half-float rounding can differ from the browser SVG filter path.",
            "The save facekey/facevalue to native palette selectors, tattoos, and face cache behavior remain unmapped.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")

    lines = [
        "Target: installed 建立门派 1.368, arm64.",
        f"sharedassets0.assets SHA-256: {asset_hashes['sharedassets0.assets']}",
        f"UnityFramework SHA-256: {unity_hash}",
        f"Cpp2IL faceCamera.creatface ISIL SHA-256: {isil_hash}",
        f"UnityEngine Material ISIL SHA-256: {material_isil_hash}",
        f"Material rgbma: sharedassets0.assets path ID {material_object.path_id}",
        f"Shader: {EXPECTED_SHADER_NAME}, sharedassets0.assets path ID {shader.object_reader.path_id}",
        f"Compiled Metal fragment SHA-256: {shader_facts['metal_fragment_sha256']}",
        "",
        "Compiled Metal fragment (deduplicated from two identical variants):",
        fragment,
        "",
        "Hash-pinned faceCamera.creatface Material.SetFloat bindings:",
        *[
            f"  {record['material_group']}.{record['channel']} -> {record['shader_property']}; vector[{record['appearance_vector_slot']}], integer divisor {record['native_integer_divisor']}; call {record['native_setfloat_call_va']}; literal {record['property_string_reference']['storage_address']}"
            for record in bindings
        ],
        "",
        "Native H/S/V uniform labels are resolved from raw ARM64 ADRP/ADD references to IL2CPP string-literal usage handles.",
        "The browser matrix is algebraically derived from the compiled transform; intermediate half precision and Unity/browser color handling remain device/runtime differences.",
    ]
    DISASSEMBLY_OUTPUT.write_text("\n".join(lines) + "\n")
    print(json.dumps({
        "material": "rgbma",
        "shader": EXPECTED_SHADER_NAME,
        "compiled_fragments": shader_facts["metal_fragment_variant_count"],
        "verified_native_bindings": len(bindings),
        "metal_evidence": str(METAL_OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
