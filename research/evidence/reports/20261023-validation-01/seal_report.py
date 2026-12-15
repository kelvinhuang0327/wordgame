import hashlib
import pathlib
import sys

# Usage: python3 -B seal_report.py [REPORT_DIR]  (default: this report)
# Rewrites MANIFEST.txt and SHA256SUMS.txt for every file in the report.
# test/evidence-seals.test.mjs checks every sealed report in CI.
report_root = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
manifest_path = report_root / "MANIFEST.txt"
checksums_path = report_root / "SHA256SUMS.txt"
files = sorted(
    path.relative_to(report_root).as_posix()
    for path in report_root.rglob("*")
    if path.is_file() and path not in {manifest_path, checksums_path}
)
# Keep an existing manifest's heading line (one ending in ":").
heading = []
if manifest_path.exists():
    first = manifest_path.read_text(encoding="utf-8").split("\n", 1)[0]
    if first.endswith(":"):
        heading = [first]
manifest_path.write_text("\n".join([*heading, *files]) + "\n", encoding="utf-8")
checksum_targets = sorted([*files, "MANIFEST.txt"])
lines = []
for relative in checksum_targets:
    digest = hashlib.sha256((report_root / relative).read_bytes()).hexdigest()
    lines.append(f"{digest}  {relative}")
checksums_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"sealed {len(files)} payload files; MANIFEST.txt and SHA256SUMS.txt are excluded from the payload manifest")
