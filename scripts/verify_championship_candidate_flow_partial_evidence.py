#!/usr/bin/env python3
"""Verify registered evidence for championship candidate-flow PARTIAL.

Phase 18 slice of U-0003: of 24 genuine_partial items (13 registered
through Phase 17), this covers championship_candidate_flow
(PASS_HASH_PINNED_..._PARTIAL_CDAY_LVUPSRATE_INTEGRATION).

Read-only. Checks entry still genuine partial, report/analyzer exist
(current SHA-256 locked as registration pins by test), entry recorded
report_sha256 drift registered not rewritten, prize-selector
dependency pin inside report still matches that file, entry gaps /
corrected routes / REA append addresses intact, report prototype
not_modeled and analysis limits intact, focused tests present.
Report sources / REA snapshot are repo-external: registered, not
hard-checked. Does not change status; see
docs/replica-championship-candidate-flow-evidence.md.

Usage: python3 scripts/verify_championship_candidate_flow_partial_evidence.py [--json] [--root DIR]
Exit 0 pass, 1 otherwise. Stdlib only; no network; never writes.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path

KEY = "championship_candidate_flow"
EXPECTED_TOKEN = "PASS_HASH_PINNED_DISCHAMPION_ROUTES_MASTER_APPEND_AND_PARTIAL_CDAY_LVUPSRATE_INTEGRATION"
ANALYZER = "scripts/analyze_native_championship_candidate_flow.py"
FOCUSED_TESTS = (
    ("test/game.test.mjs", "championship master eligibility uses the strict candidate age and live apprentice cap gates"),
    ("test/game.test.mjs", "championship candidate uses the recovered creator, family, equipment, age, and level_s branches"),
    ("test/game.test.mjs", "championship decision callbacks apply verified prize writes and preserve unresolved outcomes"),
)

def sha256_of(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

def collect(root: Path) -> dict:
    problems = []
    try:
        data = json.loads((root / "replica-unknowns.md").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "problems": [f"cannot parse replica-unknowns.md: {exc}"]}
    entry = data.get(KEY)
    if not isinstance(entry, dict):
        return {"ok": False, "problems": [f"{KEY}: entry missing"]}
    status = str(entry.get("status", ""))
    partial_tokens = [t.strip() for t in status.split(";") if "PARTIAL" in t]
    if EXPECTED_TOKEN not in partial_tokens:
        problems.append(f"{KEY}: status no longer contains {EXPECTED_TOKEN}")
    if entry.get("command") != "npm run analyze:championship-candidate-flow":
        problems.append(f"{KEY}: command changed")
    references = []
    for label, rel in (("report", entry.get("report")), ("analyzer", ANALYZER)):
        current = sha256_of(root / rel) if isinstance(rel, str) else None
        if current is None:
            problems.append(f"{KEY}: {label} missing: {rel}")
        references.append({"field": label, "path": rel, "exists": current is not None, "sha256_current": current})
    recorded_pin = entry.get("report_sha256")
    if not isinstance(recorded_pin, str) or not recorded_pin:
        problems.append(f"{KEY}: report_sha256 pin missing")
    report_current = references[0]["sha256_current"]
    pin_matches_current = recorded_pin == report_current
    report = {}
    if isinstance(entry.get("report"), str):
        try:
            report = json.loads((root / entry["report"]).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{KEY}: cannot parse report: {exc}")
    if report.get("status") != "PASS_HASH_PINNED_CHAMPIONSHIP_CANDIDATE_DECISION_AND_MASTER_APPEND_STATIC_FLOW":
        problems.append("report status changed")
    dep = (report.get("evidence_dependencies") or {}).get("prize_selector") or {}
    dep_current = sha256_of(root / dep["path"]) if isinstance(dep.get("path"), str) else None
    dep_pin_matches = dep.get("sha256") is not None and dep.get("sha256") == dep_current
    if not dep_pin_matches:
        problems.append("prize_selector dependency pin no longer matches current file")
    gaps = " ".join(str(x) for x in entry.get("remaining_runtime_gaps") or [])
    for phrase in ("remaining candidate field completeness and Unity RNG parity",
                   "complete setjobbts roster enumeration",
                   "runtime mutation of dns.fueffect",
                   "controlled original-app flow/visual comparison"):
        if phrase not in gaps:
            problems.append(f"{KEY}: remaining_runtime_gaps no longer state {phrase!r}")
    routes = entry.get("corrected_history_routes") or {}
    if routes.get("selected_master") != "event 16 [16,masterId,candidateId] after selected prize settlement; person.cday follows":
        problems.append(f"{KEY}: corrected selected_master route changed")
    if routes.get("no_master") != "event 15 [15] before owner -2 prize settlement":
        problems.append(f"{KEY}: corrected no_master route changed")
    rea = entry.get("rea_master_apprentice_append") or {}
    if (rea.get("append_address"), rea.get("itemtohome_address"), rea.get("dedup_guard")) != ("0x00B83EC4", "0x00B83ED4", False):
        problems.append(f"{KEY}: REA append addresses/dedup_guard changed")
    not_modeled = " ".join(str(x) for x in (report.get("prototype_mapping") or {}).get("not_modeled") or [])
    for phrase in ("complete setjobbts row enumeration", "controlled original-app flow comparison"):
        if phrase not in not_modeled:
            problems.append(f"report not_modeled no longer states {phrase!r}")
    limits = " ".join(str(x) for x in report.get("analysis_limits") or [])
    if "No controlled original-app interaction or save mutation was performed." not in limits:
        problems.append("report analysis_limits no longer state no controlled original-app interaction")
    focused = []
    for rel, name in FOCUSED_TESTS:
        path = root / rel
        present = path.is_file() and name in path.read_text(encoding="utf-8")
        if not present:
            problems.append(f"focused test not found: {rel}: {name}")
        focused.append({"file": rel, "name": name, "present": present})
    return {"ok": not problems, "problems": problems, "key": KEY, "status": status,
            "partial_tokens": partial_tokens, "references": references,
            "recorded_pin": recorded_pin, "pin_matches_current": pin_matches_current,
            "prize_selector_dependency": {"path": dep.get("path"), "recorded_pin": dep.get("sha256"),
                                          "sha256_current": dep_current, "pin_matches_current": dep_pin_matches},
            "unresolved_present": "Unity RNG parity" in gaps,
            "source_hashes": {"recorded": report.get("sources") or {}, "pin": "external_not_in_repo"},
            "focused_tests": focused}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args()
    result = collect(Path(args.root))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for item in result.get("references", []):
            print(f"{item['field']}: exists={item['exists']} path={item['path']}")
        print(f"recorded pin matches current: {result.get('pin_matches_current')} (drift registered, not rewritten)")
        print("source_hashes pin: external_not_in_repo (registered, not hard-checked)")
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
