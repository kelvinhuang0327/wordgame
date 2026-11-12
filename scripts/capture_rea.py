#!/usr/bin/env python3
"""Capture complete REA CLI evidence without printing large symbol inventories."""

import json
import subprocess
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
BUNDLE = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
OUTPUT = PROJECT / "research/evidence"


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    probes = [
        ("rea-artifact.json", "inspect-artifact", BUNDLE),
        ("rea-main-macho.json", "inspect-macho", BUNDLE / "ProductName"),
        ("rea-unity-macho.json", "inspect-macho", BUNDLE / "Frameworks/UnityFramework.framework/UnityFramework"),
    ]
    for filename, command, path in probes:
        result = subprocess.run([str(PROJECT / "scripts/rea"), command, str(path), "--format", "json"],
                                cwd=PROJECT, capture_output=True, text=True, timeout=120)
        destination = OUTPUT / filename
        if result.returncode:
            raise RuntimeError(f"{command} failed ({result.returncode}): {result.stderr[:2000]} {result.stdout[:2000]}")
        value = json.loads(result.stdout)
        if value.get("isError") or value.get("success") is False or value.get("error"):
            raise RuntimeError(f"{command} returned an error: {str(value)[:2000]}")
        destination.write_text(result.stdout)
        print(json.dumps({"file": str(destination.relative_to(PROJECT)), "bytes": destination.stat().st_size,
                          "keys": list(value)[:12]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
