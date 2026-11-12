import hashlib
import pathlib

report_root = pathlib.Path(__file__).resolve().parent
manifest_path = report_root / "MANIFEST.txt"
checksums_path = report_root / "SHA256SUMS.txt"
files = sorted(
    path.relative_to(report_root).as_posix()
    for path in report_root.rglob("*")
    if path.is_file() and path not in {manifest_path, checksums_path}
)
manifest_path.write_text("\n".join(files) + "\n", encoding="utf-8")
checksum_targets = sorted([*files, "MANIFEST.txt"])
lines = []
for relative in checksum_targets:
    digest = hashlib.sha256((report_root / relative).read_bytes()).hexdigest()
    lines.append(f"{digest}  {relative}")
checksums_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"sealed {len(files)} payload files; MANIFEST.txt and SHA256SUMS.txt are excluded from the payload manifest")
