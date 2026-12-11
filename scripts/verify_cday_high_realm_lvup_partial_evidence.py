#!/usr/bin/env python3
"""Verify registered evidence for cday high-realm lvup PARTIAL.

Phase 19 slice of U-0003: of 24 genuine_partial items (14 registered
through Phase 18), this covers cday_high_realm_lvup
(NON_GUEST_HISTORY_RELATION_TAIL_PARTIAL).

Read-only. Checks entry still genuine partial, report / deadfly-gate
analysis / analyzer exist (current SHA-256 locked as registration
pins by test), entry external UnityFramework/metadata pins still
match report target pins, report source_pins drift registered not
rewritten, entry limitations / guest branch / lvuptime store intact,
report and deadfly statuses intact, focused tests present.
ISIL source pins are repo-external: registered, not hard-checked.
Does not change status; see
docs/replica-cday-high-realm-lvup-evidence.md.

Usage: python3 scripts/verify_cday_high_realm_lvup_partial_evidence.py [--json] [--root DIR]
Exit 0 pass, 1 otherwise. Stdlib only; no network; never writes.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path

KEY = "cday_high_realm_lvup"
EXPECTED_TOKEN = "NON_GUEST_HISTORY_RELATION_TAIL_PARTIAL"
DEADFLY = "research/evidence/native-cday-high-realm-deadfly-gate-analysis.json"
ANALYZER = "scripts/analyze_native_high_realm_deadfly_gate.py"
FOCUSED_TESTS = (
    ("test/game.test.mjs", "advanceSeason applies the native cday high-realm forced lvup and early-return gates"),
    ("test/native-archive-view.test.mjs", "native archive projects confirmed living-person scalars"),
    ("test/native-archive-view.test.mjs", "death projection keeps native table record encodings"),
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
    references = []
    for label, rel in (("report", entry.get("report")), ("deadfly_analysis", DEADFLY), ("analyzer", ANALYZER)):
        current = sha256_of(root / rel) if isinstance(rel, str) else None
        if current is None:
            problems.append(f"{KEY}: {label} missing: {rel}")
        references.append({"field": label, "path": rel, "exists": current is not None, "sha256_current": current})
    report = {}
    if isinstance(entry.get("report"), str):
        try:
            report = json.loads((root / entry["report"]).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{KEY}: cannot parse report: {exc}")
    if report.get("status") != "MAPPED_NATIVE_CDAY_HIGH_REALM_ASCENSION_TIANTI_AND_DEADFLY_GATE; NON_GUEST_HISTORY_RELATION_TAIL_PARTIAL":
        problems.append("report status changed")
    target = report.get("target") or {}
    external_pins_match = (
        entry.get("installed_unityframework_sha256") == target.get("unityframework_sha256")
        and entry.get("rea_metadata_sha256") == target.get("metadata_sha256")
        and bool(entry.get("installed_unityframework_sha256"))
    )
    if not external_pins_match:
        problems.append("entry external UnityFramework/metadata pins no longer match report target")
    pins = report.get("source_pins") or {}
    drift = {}
    for label, spec in (("deadfly_analysis", pins.get("native_high_realm_deadfly_gate_analysis") or {}),
                        ("person_death_analysis", pins.get("native_person_death_analysis") or {})):
        current = sha256_of(root / spec["path"]) if isinstance(spec.get("path"), str) else None
        drift[label] = {"path": spec.get("path"), "recorded_pin": spec.get("sha256"),
                        "sha256_current": current, "pin_matches_current": spec.get("sha256") == current}
    deadfly_spec = pins.get("native_high_realm_deadfly_gate_analysis") or {}
    analyzer_current = references[2]["sha256_current"]
    drift["analyzer"] = {"path": deadfly_spec.get("analyzer"), "recorded_pin": deadfly_spec.get("analyzer_sha256"),
                         "sha256_current": analyzer_current,
                         "pin_matches_current": deadfly_spec.get("analyzer_sha256") == analyzer_current}
    deadfly = {}
    try:
        deadfly = json.loads((root / DEADFLY).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        problems.append(f"{KEY}: cannot parse deadfly analysis: {exc}")
    if deadfly.get("status") != "PASS_HASH_PINNED_TIANTI_DEADFLY_GATE_AND_LVUPTIME_RESET":
        problems.append("deadfly analysis status changed")
    limitations = " ".join(str(x) for x in entry.get("limitations") or [])
    for phrase in ("Non-guest ascension history/relationship events remain partial",
                   "Controlled original-app gameplay comparison and regenerated .sa reload acceptance remain unverified"):
        if phrase not in limitations:
            problems.append(f"{KEY}: limitations no longer state {phrase!r}")
    stores = str(entry.get("ascension_stores", ""))
    for phrase in ("Random.Range(7,14)", "below 10", "0x00B43B0C"):
        if phrase not in stores:
            problems.append(f"{KEY}: ascension_stores no longer state {phrase!r}")
    if "Guest early return and tianti skip are mapped" not in str(entry.get("guest_branch", "")):
        problems.append(f"{KEY}: guest_branch changed")
    lvup = (entry.get("verification") or {}).get("lvuptime_reset") or {}
    if (lvup.get("native_store"), lvup.get("analysis"), lvup.get("analyzer")) != (
            "0x00B43B0C STR W31, [X19 + 0x168]", DEADFLY, ANALYZER):
        problems.append(f"{KEY}: lvuptime_reset store/analysis/analyzer changed")
    focused = []
    for rel, name in FOCUSED_TESTS:
        path = root / rel
        present = path.is_file() and name in path.read_text(encoding="utf-8")
        if not present:
            problems.append(f"focused test not found: {rel}: {name}")
        focused.append({"file": rel, "name": name, "present": present})
    return {"ok": not problems, "problems": problems, "key": KEY, "status": status,
            "partial_tokens": partial_tokens, "references": references,
            "external_pins_match": external_pins_match, "source_pin_drift": drift,
            "unresolved_present": "remain partial" in limitations,
            "source_hashes": {"recorded": {k: pins.get(k) for k in ("person_isil", "root_isil")},
                              "pin": "external_not_in_repo"},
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
        for label, item in (result.get("source_pin_drift") or {}).items():
            print(f"source pin {label}: matches_current={item['pin_matches_current']} (drift registered, not rewritten)")
        print("source_hashes pin: external_not_in_repo (registered, not hard-checked)")
        for problem in result["problems"]:
            print(f"PROBLEM: {problem}")
        print("OK" if result["ok"] else "FAILED")
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
