#!/usr/bin/env python3
"""Check that the installed app still matches the pinned static-analysis build."""

from __future__ import annotations

import argparse
import hashlib
import json
import plistlib
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_APP = Path("/Applications/建立门派.app")
DEFAULT_EVIDENCE = PROJECT_ROOT / "research/evidence/native-secret-realm-workflow-analysis.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, default=DEFAULT_APP, help="Installed outer .app path")
    parser.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE, help="Pinned build evidence JSON")
    args = parser.parse_args()

    app_path = args.app.expanduser().resolve()
    evidence_path = args.evidence.expanduser().resolve()
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    expected = evidence["target"]

    inner_apps = sorted(app_path.glob("Wrapper/*.app"))
    if len(inner_apps) != 1:
        raise SystemExit(f"Expected exactly one Wrapper/*.app under {app_path}; found {len(inner_apps)}")
    inner_app = inner_apps[0]
    plist_path = inner_app / "Info.plist"
    with plist_path.open("rb") as stream:
        info = plistlib.load(stream)

    framework = inner_app / "Frameworks/UnityFramework.framework/UnityFramework"
    metadata = inner_app / "Data/Managed/Metadata/global-metadata.dat"
    actual = {
        "bundle_id": info.get("CFBundleIdentifier"),
        "version": info.get("CFBundleShortVersionString"),
        "build": str(info.get("CFBundleVersion")),
        "unityframework_sha256": sha256(framework),
        "metadata_sha256": sha256(metadata),
    }
    matches = {key: actual.get(key) == expected.get(key) for key in expected}
    result = {
        "status": "MATCH" if all(matches.values()) else "MISMATCH",
        "app_path": str(app_path),
        "inner_app_path": str(inner_app),
        "evidence_path": str(evidence_path),
        "matches": matches,
        "expected": expected,
        "actual": actual,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
