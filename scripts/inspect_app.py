#!/usr/bin/env python3
"""Read-only inventory and bounded IL2CPP v31 declaration inspection.

Record layouts: Perfare/Il2CppDumper, Il2Cpp/MetadataClass.cs.
This does not recover native method bodies, native addresses, or C# source.
"""

import argparse
import hashlib
import json
import plistlib
import struct
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_APP = Path("/Applications/建立门派.app")


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def macho_facts(path):
    data = path.read_bytes()
    if data[:4] != b"\xcf\xfa\xed\xfe":
        raise ValueError(f"Expected a little-endian thin 64-bit Mach-O: {path}")
    _, cpu, subtype, kind, ncmds, command_size, flags, _ = struct.unpack_from("<8I", data)
    cursor, encryptions, dependencies = 32, [], []
    for _ in range(ncmds):
        command, size = struct.unpack_from("<II", data, cursor)
        if size < 8 or cursor + size > 32 + command_size:
            raise ValueError("Invalid Mach-O load command range")
        if command in (0x21, 0x2C):
            offset, length, cryptid = struct.unpack_from("<3I", data, cursor + 8)
            encryptions.append({"offset": offset, "size": length, "cryptid": cryptid})
        if command in (0xC, 0x18 | 0x80000000, 0x1F | 0x80000000):
            name_offset = struct.unpack_from("<I", data, cursor + 8)[0]
            start = cursor + name_offset
            end = data.index(b"\0", start, cursor + size)
            dependencies.append(data[start:end].decode("utf-8"))
        cursor += size
    return {
        "path": str(path), "sha256": digest(path), "size": len(data),
        "cpu_type": cpu, "cpu_subtype": subtype, "file_type": kind,
        "encryption_commands": encryptions, "dependencies": dependencies,
    }


def inspect_metadata(path):
    data = path.read_bytes()
    magic, version = struct.unpack_from("<II", data)
    if magic != 0xFAB11BAF or version != 31:
        raise ValueError(f"Only standard IL2CPP metadata v31 is supported; found {magic:x}, {version}")

    def table(index, width=None):
        offset, size = struct.unpack_from("<II", data, 8 + index * 8)
        if offset + size > len(data) or (width and size % width):
            raise ValueError(f"Invalid metadata table {index}")
        return offset, size

    string_offset, string_size = table(2)
    strings = data[string_offset:string_offset + string_size]

    def text(index):
        if not 0 <= index < len(strings):
            raise ValueError(f"Invalid metadata string index: {index}")
        end = strings.index(0, index)
        return strings[index:end].decode("utf-8")

    type_offset, type_size = table(19, 88)
    image_offset, image_size = table(20, 40)
    method_offset, method_size = table(5, 36)
    field_offset, field_size = table(11, 12)
    images = []
    game_types = []
    for offset in range(image_offset, image_offset + image_size, 40):
        image = struct.unpack_from("<10i", data, offset)
        name, start, count = text(image[0]), image[2], image[3]
        if start < 0 or start + count > type_size // 88:
            raise ValueError(f"Invalid image type range: {name}")
        images.append({"name": name, "type_start": start, "type_count": count})
        if name != "Assembly-CSharp.dll":
            continue
        for index in range(start, start + count):
            row = struct.unpack_from("<16i8H2I", data, type_offset + index * 88)
            if row[25] >> 24 != 2:
                raise ValueError("Unexpected TypeDef token")
            field_start, method_start = row[8:10]
            method_count, field_count = row[16], row[18]
            if method_count and (method_start < 0 or method_start + method_count > method_size // 36):
                raise ValueError("Invalid declared method range")
            if field_count and (field_start < 0 or field_start + field_count > field_size // 12):
                raise ValueError("Invalid declared field range")
            methods, fields = [], []
            for mi in range(method_start, method_start + method_count):
                m = struct.unpack_from("<7i4H", data, method_offset + mi * 36)
                if m[1] != index or (m[6] & 0xFFFFFFFF) >> 24 != 6:
                    raise ValueError("Method declaration ownership/token mismatch")
                methods.append({"metadata_index": mi, "name": text(m[0]),
                                "parameter_count": m[10], "token": hex(m[6])})
            for fi in range(field_start, field_start + field_count):
                f = struct.unpack_from("<3I", data, field_offset + fi * 12)
                if f[2] >> 24 != 4:
                    raise ValueError("Unexpected FieldDef token")
                fields.append({"metadata_index": fi, "name": text(f[0]),
                               "type_index": f[1], "token": hex(f[2])})
            game_types.append({"metadata_index": index, "name": text(row[0]),
                               "namespace": text(row[1]), "token": hex(row[25]),
                               "methods": methods, "fields": fields})

    literal_offset, literal_size = table(0, 8)
    literal_data_offset, literal_data_size = table(1)
    literal_examples = []
    for offset in range(literal_offset, literal_offset + literal_size, 8):
        length, start = struct.unpack_from("<II", data, offset)
        if start + length > literal_data_size:
            raise ValueError("Invalid string literal range")
        value = data[literal_data_offset + start:literal_data_offset + start + length].decode("utf-8")
        if any(word in value for word in ("门派", "弟子", "修炼", "突破", "战斗", "功法", "存档")):
            literal_examples.append(value)
    return {
        "path": str(path), "sha256": digest(path), "version": version,
        "total_types": type_size // 88, "total_methods": method_size // 36,
        "total_fields": field_size // 12, "literal_count": literal_size // 8,
        "images": images, "game_type_count": len(game_types),
        "game_method_count": sum(len(x["methods"]) for x in game_types),
        "game_field_count": sum(len(x["fields"]) for x in game_types),
        "game_types": game_types, "gameplay_literal_examples": literal_examples,
        "limitations": ["Declarations only; no recovered native addresses or method bodies.",
                        "Generic and compiler-generated declarations are included in counts.",
                        "Names and literals do not establish runtime behavior."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", nargs="?", type=Path, default=DEFAULT_APP)
    parser.add_argument("--output", type=Path, default=PROJECT / "research/evidence")
    args = parser.parse_args()
    bundle = (args.app / "WrappedBundle").resolve() if (args.app / "WrappedBundle").exists() else args.app.resolve()
    info = plistlib.loads((bundle / "Info.plist").read_bytes())
    keys = ("CFBundleIdentifier", "CFBundleExecutable", "CFBundleDisplayName",
            "CFBundleShortVersionString", "CFBundleVersion", "MinimumOSVersion",
            "DTPlatformName", "DTSDKName", "LSRequiresIPhoneOS", "UIDeviceFamily")
    files = [p for p in sorted(bundle.rglob("*")) if p.is_file() and not p.is_symlink()]
    manifest = [{"path": str(p.relative_to(bundle)), "size": p.stat().st_size,
                 "sha256": digest(p)} for p in files]
    binaries = [bundle / info["CFBundleExecutable"],
                bundle / "Frameworks/UnityFramework.framework/UnityFramework"]
    metadata = inspect_metadata(bundle / "Data/Managed/Metadata/global-metadata.dat")
    summary = {
        "inspected_at": datetime.now(ZoneInfo("Asia/Taipei")).isoformat(),
        "requested_app": str(args.app), "resolved_bundle": str(bundle),
        "plist": {k: info[k] for k in keys if k in info},
        "file_count": len(manifest), "total_bytes": sum(x["size"] for x in manifest),
        "suffix_counts": dict(Counter(p.suffix.lower() or "(none)" for p in files)),
        "binaries": [macho_facts(p) for p in binaries],
        "metadata": {k: v for k, v in metadata.items() if k not in ("game_types", "images", "gameplay_literal_examples")},
        "execution": "NOT RUN: static analysis does not launch the target",
    }
    write_json(args.output / "app-inventory.json", summary)
    write_json(args.output / "file-manifest.json", manifest)
    write_json(args.output / "il2cpp-game-types.json", metadata)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
