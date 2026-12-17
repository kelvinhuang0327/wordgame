#!/usr/bin/env python3
"""Seal, verify, or inventory hash-sealed evidence report directories.

A sealed report directory contains MANIFEST.txt (sorted payload paths,
excluding the two seal files) and SHA256SUMS.txt (SHA-256 of every payload
file plus MANIFEST.txt). This generalizes the per-report seal_report.py
scripts that previously existed only inside individual report directories.

Usage:
  python3 -B scripts/seal_report.py seal <report-dir>     # (re)write seal
  python3 -B scripts/seal_report.py verify <report-dir>   # check hashes
  python3 -B scripts/seal_report.py coverage [reports-dir]

Exit codes: 0 = ok, 1 = verification/coverage problem, 2 = usage error.
Resealing overwrites MANIFEST.txt/SHA256SUMS.txt only; it never modifies
payload files. Verify before resealing: a mismatch means payload drifted
after sealing and should be explained, not silently resealed over.

Verify is fail-closed about the seal's own structure, not just payload
hashes: malformed or duplicate SHA256SUMS.txt lines, paths escaping the
report directory, a missing/unlisted MANIFEST.txt, a MANIFEST.txt whose
listing disagrees with the payload on disk, symlinked payload, and a
vacuous seal (no payload) all fail. The seal is tamper-evidence against
the committed SHA256SUMS.txt; it is not a signature, so rewriting payload
and seal together is only caught by reviewing the diff.
"""
import hashlib
import pathlib
import posixpath
import re
import sys

SEAL_FILES = {"MANIFEST.txt", "SHA256SUMS.txt"}
SUM_LINE = re.compile(r"^([0-9a-f]{64}) ([ *])(.+)$")


def payload_files(root: pathlib.Path):
    return sorted(
        rel
        for p in root.rglob("*")
        if p.is_file() or p.is_symlink()
        for rel in [p.relative_to(root).as_posix()]
        if rel not in SEAL_FILES
    )


def digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seal(root: pathlib.Path) -> int:
    if not root.is_dir():
        print(f"not a directory: {root}")
        return 2
    files = payload_files(root)
    if not files:
        print(f"refusing to seal empty report directory: {root}")
        return 1
    symlinks = [rel for rel in files if (root / rel).is_symlink()]
    if symlinks:
        for rel in symlinks:
            print(f"SYMLINK {rel}")
        print(f"refusing to seal symlinked payload in {root}")
        return 1
    (root / "MANIFEST.txt").write_text("\n".join(files) + "\n", encoding="utf-8")
    lines = [f"{digest(root / rel)}  {rel}" for rel in sorted([*files, "MANIFEST.txt"])]
    (root / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"sealed {len(files)} payload files in {root}")
    return 0


def _valid_rel(rel: str) -> bool:
    # Listed paths must stay inside the report directory and already be in
    # the normalized POSIX form seal() writes.
    return (
        rel not in SEAL_FILES - {"MANIFEST.txt"}
        and not rel.startswith("/")
        and "\\" not in rel
        and posixpath.normpath(rel) == rel
        and rel != ".."
        and not rel.startswith("../")
    )


def verify(root: pathlib.Path) -> int:
    sums = root / "SHA256SUMS.txt"
    if not sums.is_file() or sums.is_symlink():
        print(f"unsealed: {root} (no SHA256SUMS.txt)")
        return 1
    ok = bad = missing = 0
    listed = set()
    for line in sums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = SUM_LINE.match(line)
        if not match:
            bad += 1
            print(f"MALFORMED {line!r}")
            continue
        expected, _mode, rel = match.groups()
        if not _valid_rel(rel):
            bad += 1
            print(f"INVALID-PATH {rel}")
            continue
        if rel in listed:
            bad += 1
            print(f"DUPLICATE {rel}")
            continue
        listed.add(rel)
        target = root / rel
        if target.is_symlink():
            bad += 1
            print(f"SYMLINK {rel}")
        elif not target.is_file():
            missing += 1
            print(f"MISSING {rel}")
        elif digest(target) == expected:
            ok += 1
        else:
            bad += 1
            print(f"MISMATCH {rel}")
    payload = payload_files(root)
    unlisted = [f for f in payload if f not in listed]
    if "MANIFEST.txt" not in listed:
        if (root / "MANIFEST.txt").is_file():
            unlisted.append("MANIFEST.txt")
        else:
            missing += 1
            print("MISSING MANIFEST.txt")
    for rel in unlisted:
        print(f"UNLISTED {rel}")
    if not payload:
        bad += 1
        print("EMPTY no payload files (vacuous seal)")
    elif (root / "MANIFEST.txt").is_file() and not (root / "MANIFEST.txt").is_symlink():
        lines = (root / "MANIFEST.txt").read_text(encoding="utf-8").splitlines()
        # Per-report seals may carry one heading line ending in ":".
        listed_payload = lines[1:] if lines and lines[0].endswith(":") else lines
        if listed_payload != payload:
            bad += 1
            print("MANIFEST-DRIFT MANIFEST.txt listing != payload on disk")
    print(f"{root}: {ok} ok, {bad} mismatch, {missing} missing, {len(unlisted)} unlisted")
    return 0 if bad == missing == len(unlisted) == 0 else 1


def coverage(reports: pathlib.Path) -> int:
    if not reports.is_dir():
        print(f"not a directory: {reports}")
        return 2
    entries = sorted(reports.iterdir())
    dirs = [e for e in entries if e.is_dir()]
    files = [e for e in entries if e.is_file()]
    sealed = [d for d in dirs if (d / "SHA256SUMS.txt").is_file()]
    print(f"report entries: {len(entries)} ({len(dirs)} directories, {len(files)} files)")
    print(f"sealed directories: {len(sealed)}/{len(dirs)}")
    rc = 0
    for d in dirs:
        if verify(d) != 0:
            rc = 1
    return rc


def main(argv):
    if len(argv) < 2 or argv[1] not in {"seal", "verify", "coverage"}:
        print(__doc__)
        return 2
    cmd = argv[1]
    default = "research/evidence/reports" if cmd == "coverage" else None
    target = pathlib.Path(argv[2]) if len(argv) > 2 else (pathlib.Path(default) if default else None)
    if target is None:
        print(f"{cmd} requires a directory argument")
        return 2
    return {"seal": seal, "verify": verify, "coverage": coverage}[cmd](target)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
