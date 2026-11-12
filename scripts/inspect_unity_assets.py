#!/usr/bin/env python3
"""Read Unity assets, inventory declarations, and export small private proof samples."""

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import UnityPy

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data")
OUTPUT = PROJECT / "research/evidence"
PRIVATE = PROJECT / "research/private/samples"
ASSETS = ["resources.assets", "sharedassets0.assets", "globalgamemanagers",
          "globalgamemanagers.assets", "level0"]


def main():
    environment = UnityPy.load(*[str(SOURCE / name) for name in ASSETS])
    selected_files = [{"file": str(name), "unity_version": asset.unity_version,
                       "object_count": len(asset.objects)} for name, asset in environment.files.items()
                      if hasattr(asset, "objects")]
    counts = Counter()
    records, text_assets, textures, samples, errors = [], [], [], [], []
    PRIVATE.mkdir(parents=True, exist_ok=True)
    exported_sprite = False
    for obj in environment.objects:
        kind = obj.type.name
        counts[kind] += 1
        row = {"file": obj.assets_file.name, "path_id": obj.path_id, "type": kind}
        try:
            if kind in ("GameObject", "Sprite", "Texture2D", "MonoScript", "TextAsset", "AudioClip", "AnimationClip"):
                value = obj.parse_as_object()
                row["name"] = value.m_Name
                if kind == "MonoScript":
                    row.update({"class": value.m_ClassName, "assembly": value.m_AssemblyName,
                                "namespace": value.m_Namespace})
                if kind == "TextAsset":
                    payload = value.m_Script.encode("utf-8", "surrogateescape")
                    item = {**row, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
                    try:
                        parsed = json.loads(payload.decode("utf-8-sig"))
                        item["json_entries"] = len(parsed) if isinstance(parsed, (dict, list)) else None
                        item["json_keys_sample"] = list(parsed)[:8] if isinstance(parsed, dict) else []
                        if value.m_Name == "af":
                            filename = f"{Path(obj.assets_file.name).name}-{obj.path_id}-af.json"
                            path = PRIVATE / filename
                            path.write_bytes(payload)
                            item["private_sample"] = str(path.relative_to(PROJECT))
                            samples.append(item["private_sample"])
                    except (ValueError, UnicodeDecodeError):
                        item["json_entries"] = None
                    text_assets.append(item)
                if kind == "Texture2D":
                    textures.append({**row, "width": value.m_Width, "height": value.m_Height})
                    if value.m_Name == "logo":
                        path = PRIVATE / "game-logo.png"
                        value.image.save(path)
                        samples.append(str(path.relative_to(PROJECT)))
                if kind == "Sprite" and value.m_Name == "c1_body0" and not exported_sprite:
                    safe_name = re.sub(r"[^\w.-]", "_", value.m_Name)[:80]
                    path = PRIVATE / f"sprite-{obj.path_id}-{safe_name}.png"
                    image = value.image
                    image.save(path)
                    samples.append(str(path.relative_to(PROJECT)))
                    exported_sprite = True
            records.append(row)
        except Exception as error:
            errors.append({**row, "error": f"{type(error).__name__}: {error}"})

    summary = {
        "source": str(SOURCE), "UnityPy_version": UnityPy.__version__,
        "files": selected_files,
        "object_count": sum(counts.values()), "type_counts": dict(counts),
        "text_assets": text_assets, "textures": textures, "private_samples": samples,
        "sprite_decode_passed": exported_sprite, "errors": errors,
        "limitations": ["Inventoried five selected Unity serialized files; built-in engine resource files were not included.",
                        "Counts establish object presence; only selected object types and one sprite image were decoded.",
                        "MonoBehaviour custom serialization and runtime behavior were not reconstructed."],
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "unity-assets.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    (OUTPUT / "unity-object-index.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"object_count": summary["object_count"], "type_counts": dict(counts),
                      "text_assets": [{"name": x["name"], "bytes": x["bytes"], "json_entries": x["json_entries"]} for x in text_assets],
                      "samples": samples, "error_count": len(errors)}, ensure_ascii=False, indent=2))
    if errors or not exported_sprite:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
