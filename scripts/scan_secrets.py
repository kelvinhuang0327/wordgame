#!/usr/bin/env python3
"""Scan tracked files for likely secrets in this public repository.

Reports only ``path:line: type`` for each finding -- never the matched
content itself, so the output is safe to paste into issues and PRs.

Usage:
    python3 scripts/scan_secrets.py [--root DIR] [PATH ...]

Without PATH arguments, scans files listed by ``git ls-files`` under the
root (default: repository root relative to this script). With PATH
arguments, scans exactly those files (relative to the root).

Exit codes: 0 = no findings, 1 = findings, 2 = usage/environment error.
Standard library only; no network access.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# Files that necessarily describe secret patterns (this scanner and its
# tests) are excluded by path so they cannot flag themselves.
SELF_EXCLUDED = {
    "scripts/scan_secrets.py",
    "test/secret-scan.test.mjs",
}

BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip",
    ".gz", ".woff", ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".bin",
    ".exe", ".dll", ".so", ".dylib", ".pyc",
}

MAX_FILE_BYTES = 16 * 1024 * 1024

# Pattern strings are assembled so this file does not itself contain a
# literal credential-shaped string.
_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private-key",
     re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE" r" KEY-----")),
    ("aws-access-key-id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token",
     re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b"
                r"|\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("jwt",
     re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}"
                r"\.[A-Za-z0-9_-]{10,}\b")),
]

_GENERIC_ASSIGNMENT = re.compile(
    r"(?i)\b(?:api[_-]?key|secret|password|passwd|access[_-]?token|"
    r"auth[_-]?token)\b\s*[:=]\s*[\"']([^\"'\s]{16,})[\"']"
)
_PLACEHOLDER = re.compile(
    r"(?i)^(example|placeholder|dummy|test|sample|changeme|your[-_]|"
    r"x{3,}|\*{3,}|\.{3,}|null|none|undefined|redacted)"
)


# Cheap substring guards so multi-megabyte evidence JSON lines do not run
# every regex: a pattern is only tried when its marker appears in the line.
_GUARDS = {
    "private-key": ("PRIVATE",),
    "aws-access-key-id": ("AKIA",),
    "github-token": ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_"),
    "slack-token": ("xox",),
    "google-api-key": ("AIza",),
    "jwt": ("eyJ",),
}
_GENERIC_GUARDS = ("api", "secret", "password", "passwd", "token")


def scan_text(text: str) -> list[tuple[int, str]]:
    """Return (line_number, finding_type) pairs; never returns content."""
    findings: list[tuple[int, str]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for kind, pattern in _PATTERNS:
            if any(marker in line for marker in _GUARDS[kind]) and pattern.search(line):
                findings.append((lineno, kind))
        lowered = line.lower()
        if any(marker in lowered for marker in _GENERIC_GUARDS):
            match = _GENERIC_ASSIGNMENT.search(line)
            if match and not _PLACEHOLDER.search(match.group(1)):
                findings.append((lineno, "generic-credential-assignment"))
    return findings


def tracked_files(root: Path) -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        capture_output=True, timeout=60, check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("git ls-files failed; is --root a git checkout?")
    return [p for p in result.stdout.decode("utf-8", "surrogateescape").split("\0") if p]


def scan_paths(root: Path, rel_paths: list[str]) -> list[tuple[str, int, str]]:
    findings: list[tuple[str, int, str]] = []
    for rel in rel_paths:
        if rel in SELF_EXCLUDED:
            continue
        path = root / rel
        if path.suffix.lower() in BINARY_SUFFIXES or not path.is_file():
            continue
        if path.stat().st_size > MAX_FILE_BYTES:
            continue
        data = path.read_bytes()
        if b"\0" in data[:8192]:
            continue  # binary content
        text = data.decode("utf-8", "ignore")
        for lineno, kind in scan_text(text):
            findings.append((rel, lineno, kind))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path,
                        default=Path(__file__).resolve().parent.parent,
                        help="repository root (default: parent of scripts/)")
    parser.add_argument("paths", nargs="*", help="files to scan (default: git tracked files)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if not root.is_dir():
        print(f"error: root not found: {root}", file=sys.stderr)
        return 2
    try:
        rel_paths = args.paths if args.paths else tracked_files(root)
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    findings = scan_paths(root, rel_paths)
    for rel, lineno, kind in findings:
        print(f"{rel}:{lineno}: {kind}")
    print(f"scanned {len(rel_paths)} path(s); {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
