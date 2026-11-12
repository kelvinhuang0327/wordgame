import ast
import json
import pathlib
import subprocess
import sys

report_root = pathlib.Path(__file__).resolve().parent
project_root = report_root.parents[3]
excluded = {"node_modules", ".venv", ".research-cache", ".git", "__pycache__", "coverage", "dist", "build"}
excluded_roots = ("research/evidence/", "research/private/")
files = []
for path in project_root.rglob("*"):
    if not path.is_file():
        continue
    relative = path.relative_to(project_root).as_posix()
    if set(path.relative_to(project_root).parts) & excluded or relative.endswith(".pyc"):
        continue
    if relative.startswith(excluded_roots[0]) or relative.startswith(excluded_roots[1]):
        continue
    files.append((relative, path))

javascript = sorted((relative, path) for relative, path in files if relative.endswith(".mjs"))
python_files = sorted((relative, path) for relative, path in files if relative.endswith(".py"))
failures = []
for relative, _ in javascript:
    check = subprocess.run(["node", "--check", relative], cwd=project_root, capture_output=True, text=True)
    if check.returncode:
        failures.append({"file": relative, "error": check.stderr.strip()})
for relative, path in python_files:
    try:
        ast.parse(path.read_text(encoding="utf-8"), filename=relative)
    except (SyntaxError, UnicodeDecodeError) as error:
        failures.append({"file": relative, "error": str(error)})

result = {
    "status": "PASS" if not failures else "FAIL",
    "javascript_files": len(javascript),
    "python_files": len(python_files),
    "failures": failures,
}
(report_root / "artifacts/syntax-check-final.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result))
sys.exit(bool(failures))
