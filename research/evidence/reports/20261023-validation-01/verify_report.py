import csv
import hashlib
import json
import pathlib
import sys

report_root = pathlib.Path(__file__).resolve().parent
project_root = report_root.parents[3]
failures = []
components = list(csv.DictReader((report_root / "test-matrix.csv").open(newline="", encoding="utf-8")))
features = list(csv.DictReader((report_root / "feature-matrix.csv").open(newline="", encoding="utf-8")))
counts = {name: sum(row["classification"] == name for row in components) for name in ["PURE_UNIT", "UNIT_WITH_MOCK", "INTEGRATION", "BROWSER_E2E", "HTTP_API"]}
if len(components) != 80 or any(row["result"] != "PASS" for row in components):
    failures.append("component matrix does not contain 80 passing rows")
if counts["PURE_UNIT"] + counts["UNIT_WITH_MOCK"] != 16:
    failures.append("unit-testable component count differs from the report")
if counts["INTEGRATION"] != 60 or counts["BROWSER_E2E"] != 3 or counts["HTTP_API"] != 1:
    failures.append(f"matrix class counts differ from the report: {counts}")
if len(features) != 12 or any(row["result"] != "PASS_WITH_LIMITATIONS" for row in features):
    failures.append("feature matrix does not contain 12 validated rows")

npm_log = (report_root / "artifacts/npm-test-final.log").read_text(encoding="utf-8")
if "# tests 300" not in npm_log or "# pass 300" not in npm_log or "# fail 0" not in npm_log:
    failures.append("final npm test log does not prove 300/300")
for relative in ["analyzers/summary.json", "direct-scripts/summary.json", "probes/summary.json"]:
    summary = json.loads((report_root / "artifacts" / relative).read_text(encoding="utf-8"))
    if summary["failed"] != 0 or summary["passed"] != summary["executed"]:
        failures.append(f"summary is not all-pass: {relative}")
if json.loads((report_root / "artifacts/browser-e2e.json").read_text(encoding="utf-8"))["status"] != "PASS_REAL_BROWSER_FUNCTIONAL":
    failures.append("browser evidence is not a passing real-browser run")
if json.loads((report_root / "artifacts/http-check-final.json").read_text(encoding="utf-8"))["status"] != "PASS_HTTP_API":
    failures.append("HTTP evidence is not passing")
if json.loads((report_root / "artifacts/syntax-check-final.json").read_text(encoding="utf-8"))["failures"]:
    failures.append("syntax evidence contains failures")
# validation.json is the single source; the old research/evidence/replica-unknowns.md
# byte-for-byte mirror was removed and its citations resolve to validation.json.
if not isinstance(json.loads((project_root / "research/evidence/validation.json").read_text(encoding="utf-8")), dict):
    failures.append("research/evidence/validation.json is not a JSON object")
if (project_root / "research/evidence/replica-unknowns.md").exists():
    failures.append("research/evidence/replica-unknowns.md duplicates validation.json; keep validation.json as the single source")
if len(json.loads((report_root / "bugs.json").read_text(encoding="utf-8"))["resolved_validation_issues"]) != 7:
    failures.append("resolved validation issue triage is incomplete")

source = json.loads((report_root / "source-final.json").read_text(encoding="utf-8"))
actual_rows = []
excluded_dirs = set(source["source_exclusions"][:8])
excluded_roots = tuple(source["source_exclusions"][8:10])
for path in project_root.rglob("*"):
    if not path.is_file():
        continue
    relative = path.relative_to(project_root).as_posix()
    if set(path.relative_to(project_root).parts) & excluded_dirs or relative.endswith(".pyc"):
        continue
    if any(relative == root or relative.startswith(root + "/") for root in excluded_roots):
        continue
    data = path.read_bytes()
    actual_rows.append({"path": relative, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
actual_rows.sort(key=lambda row: row["path"])
if actual_rows != source["files"]:
    failures.append("current source tree differs from source-final.json")
digest_input = "".join(f"{row['path']}\0{row['size']}\0{row['sha256']}\n" for row in actual_rows)
if hashlib.sha256(digest_input.encode("utf-8")).hexdigest() != source["source_final_digest"]:
    failures.append("source final digest does not match its manifest")

print(json.dumps({"status": "PASS" if not failures else "FAIL", "components": len(components), "class_counts": counts, "features": len(features), "failures": failures}))
sys.exit(bool(failures))
