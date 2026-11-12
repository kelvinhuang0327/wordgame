#!/usr/bin/env python3
"""Verify source-backed year-cache capture for selected native history events.

This checks the saved native-analysis reports and the prototype's projection
points. It does not claim that static reports observed the original app run.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/evidence"
REPORT_PATH = EVIDENCE / "prototype-native-history-year-capture-analysis.json"
EVENT_IDS = (19, 20, 74, 97, 105, 106)


def load_json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def sha256(relative: str) -> str:
    return hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()


def function_block(source: str, marker: str) -> str:
    start = source.index(marker)
    candidates = [
        position for needle in ("\nfunction ", "\nexport function ")
        if (position := source.find(needle, start + len(marker))) >= 0
    ]
    end = min(candidates) if candidates else len(source)
    return source[start:end]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")


text = load_json("research/evidence/native-history-text-resources-analysis.json")
personal_death = load_json("research/evidence/native-personal-death-history-analysis.json")
person_year = load_json("research/evidence/native-person-history-year-analysis.json")
person_death = load_json("research/evidence/native-person-death-analysis.json")
exile = load_json("research/evidence/native-exile-outcome-analysis.json")
time_loop = load_json("research/evidence/native-time-loop-analysis.json")
checkprot = load_json("research/evidence/native-checkprot-analysis.json")

require("PASS" in text.get("status", ""), "history formatter/resource evidence is not passing")
require(person_year.get("method", {}).get("name") == "person.addhistory(System.Int32[] list)",
        "personal history year-prefix writer identity changed")
require(person_year.get("method", {}).get("lookup_key") == "year",
        "personal history writer no longer reads the year key")

personal_layouts = personal_death["personal_writer_layouts"]
require(personal_layouts["19"]["personal_payload"] == "[year, 19, heirPersonId]",
        "event 19 personal history layout changed")
require(personal_layouts["20"]["personal_payload"] == "[year, 20]",
        "event 20 personal history layout changed")

sect_death = text["native_death_fly_history_events_19_20"]["events"]
for event_id in (19, 20):
    require("root.ints['year']" in sect_death[str(event_id)]["ordered_output_segments"][0],
            f"sect event {event_id} formatter year read is missing")

vacancy = text["native_job_vacancy_history_event74"]
require(any("root.ints['year']" in item["composition"]
            for item in vacancy["return_shape"]["inner_segments"]),
        "event 74 formatter year read is missing")
survival = text["native_sect_tag12_survival_history_event97"]
require("root.ints['year']" in survival["return_shape"]["ordered_output_segments"][0],
        "event 97 formatter year read is missing")
exile_events = text["native_sect_exile_outcome_history_events105_106"]["events"]
for event_id in (105, 106):
    require("root.ints['year']" in exile_events[str(event_id)]["return_shape"]["ordered_output_segments"][0],
            f"sect event {event_id} formatter year read is missing")

game_source = (ROOT / "src/game.mjs").read_text(encoding="utf-8")
display_source = (ROOT / "src/native-history-display.mjs").read_text(encoding="utf-8")
root_isil = (ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt").read_text(encoding="utf-8")
person_isil = (ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt").read_text(encoding="utf-8")
capture_functions = {
    "appendNativeDeathFlyHistory": (19, 20),
    "appendNativeDeathJobVacancyHistory": (74,),
    "appendNativeTag12SurvivalHistory": (97,),
    "appendNativeExileOutcomeHistory": (105, 106),
}
for name, event_ids in capture_functions.items():
    block = function_block(game_source, f"function {name}(")
    require("captureNativeHistoryYear(game)" in block and "...yearCapture" in block,
            f"prototype {name} no longer captures the year cache")

for name in (
    "nativeSectDeathFlyDisplay", "nativeSectJobVacancyDisplay",
    "nativeSectBreakthroughSurvivalDisplay", "nativeSectExileOutcomeDisplay",
):
    block = function_block(display_source, f"export function {name}(")
    require("capturedYearSegments" in block and "date.yearSource" in block,
            f"{name} does not use the captured year/source")
personal_display = function_block(display_source, "export function nativePersonHistoryDisplay(")
require("if (record?.eventId === 19 || record?.eventId === 20)" in personal_display
        and "yearSource: date.yearSource" in personal_display,
        "personal death-fly rendering does not report captured year provenance")

# Event 74's timestamp is read synchronously by history.re from root.ints[year]
# when root.addhistorya receives the payload. Pin the enclosing native loop so
# the prototype can reproduce the year-cache value at the writer callsite.
loop_order = time_loop["mainloop"]["mainloop0_body_order"]["call_order"]
loop_methods = [entry["calls"] for entry in loop_order if entry["method"] == "System.Void mainloop0()"]
require(loop_methods == [
    "System.Void ctoday()", "System.Void showlrect0()",
    "root.addday", "root.dayevent",
], "mainloop0 no longer orders ctoday -> showlrect0/redate -> addday -> dayevent")
require(any(entry["method"] == "System.Void showlrect0()" and entry["calls"] == "root.redate"
            for entry in loop_order), "showlrect0 no longer refreshes the native year via root.redate")

ctoday_block = function_block(root_isil, "Method: System.Void ctoday()")
require(ctoday_block.index("Call root.ccrect0") < ctoday_block.index("Call root.ccrect1")
        < ctoday_block.index("Call person.addday"),
        "ctoday ccrect0/ccrect1/person.addday order changed")
root_addday_block = function_block(root_isil, "Method: System.Void addday()")
person_addday_block = function_block(person_isil, "Method: System.Void addday()")
require("Call root.checkprot" in root_addday_block and "Call root.checkprot" in person_addday_block,
        "type-0/type-1 checkprot callers are no longer present in the recovered addday methods")
addhistorya_block = function_block(root_isil, "Method: System.Void addhistorya(System.Int32[] list)")
require("Call history.re" in addhistorya_block,
        "root.addhistorya no longer calls history.re while receiving the event payload")
native_schedule = checkprot["root_addday_type0_schedule"]
require(native_schedule["counter"]["increment"] == "time = time + 1 before the schedule check"
        and checkprot["checkprot_call_contexts"]["type0"]["caller"] == "root.addday"
        and checkprot["checkprot_call_contexts"]["type1"]["caller"] == "person.addday",
        "native type-0/type-1 death-producing checkprot callsites changed")
advance_season_block = function_block(game_source, "export function advanceSeason(")
type0_checkprot = advance_season_block.index("advanceNativeType0CheckprotEvent(game, rng)")
unmodeled_dayevent_boundary = advance_season_block.index("const event = null;")
require(advance_season_block.index("refreshNativeYearCacheBeforeAdday(game);")
        < advance_season_block.index("game.seasonCount += 1;")
        < type0_checkprot
        < unmodeled_dayevent_boundary
        < advance_season_block.index("const exploration = advanceExplorationForXun(game, rng, nativeW2Cwtime);"),
        "prototype cache-refresh/adday/type-0/unmodeled-dayevent boundary order changed")
require("Do not inject synthetic seasonal incidents" in advance_season_block
        and "Unrecovered native day-event routes remain explicit unknowns" in advance_season_block,
        "prototype now synthesizes behavior for an unrecovered native day-event route")
require(advance_season_block.rfind("syncChangedNativeFloatResource('stones', 'money');", 0, type0_checkprot) >= 0,
        "prototype does not sync the completed ctoday float ledger before type-0 checkprot")
require("captureNativeHistoryYear(game)" in function_block(
    game_source, "function appendNativeDeathJobVacancyHistory("
), "event-74 prototype writer no longer captures root.ints['year'] at the append point")

evidence_paths = (
    "research/evidence/native-history-text-resources-analysis.json",
    "research/evidence/native-personal-death-history-analysis.json",
    "research/evidence/native-person-history-year-analysis.json",
    "research/evidence/native-person-death-analysis.json",
    "research/evidence/native-exile-outcome-analysis.json",
    "research/evidence/native-time-loop-analysis.json",
    "research/evidence/native-checkprot-analysis.json",
)
source_paths = (
    "src/game.mjs",
    "src/native-history-display.mjs",
    "src/main.mjs",
    "scripts/analyze_native_history_year_capture.py",
    "package.json",
    "test/game.test.mjs",
    "test/native-history-display.test.mjs",
)
report = {
    "schema_version": 1,
    "checked_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
    "status": "PASS_EVENT74_NATIVE_LOOP_YEAR_ORDER_AND_PROTOTYPE_CAPTURE; OTHER_EVENT_TIMING_AND_RUNTIME_RENDER_UNVERIFIED",
    "scope": list(EVENT_IDS),
    "native_basis": {
        "personal_events_19_20": "person.addhistory reads root.ints['year'] and prefixes the personal records; the personal formatter consumes the stored year.",
        "sect_events_19_20_74_97_105_106": "The hash-pinned history.re formatter branches read root.ints['year'] at formatting time.",
        "evidence_files": {path: sha256(path) for path in evidence_paths},
        "event_ids": list(EVENT_IDS),
        "event74_loop_order": {
            "mainloop0": ["ctoday", "showlrect0 -> root.redate", "root.addday", "root.dayevent"],
            "ctoday_death_paths": ["ccrect0", "ccrect1", "person.addday"],
            "formatter_call": "root.addhistorya calls history.re before returning from the event writer path; history.re reads root.ints['year'] for event 74.",
            "time0_checkprot": "root.addday increments root.ints['time'] before its annual gate and type-0 checkprot; person.addday type-1 checkprot occurs inside ctoday before showlrect0 refreshes the year.",
            "evidence_scope": "Hash-pinned shipped-build call order; this establishes the root year value is read at the event writer callsite, but does not replace controlled original-app output observation.",
        },
    },
    "prototype_projection": {
        "capture": "Capture the model's current nativeYearCache/root.ints year snapshot when each modeled event record is appended.",
        "display": "Prefer the captured year over the local season label and expose date.yearSource; old records without a year still use their saved season.",
        "save_validation": "Optional year fields remain backward compatible; when present, they must be valid signed Int32 values.",
        "source_files": {path: sha256(path) for path in source_paths},
        "event74_order": [
            "capture current nativeYearCache/root.ints year for ctoday/deadfly writers",
            "refresh year before increment, mirroring showlrect0 -> root.redate",
            "increment seasonCount and apply annual waimen update",
            "sync completed ctoday float ledgers for root.floats readers",
            "run type-0 checkprot before the explicit unresolved dayevent boundary; do not synthesize an unrecovered dayevent",
        ],
    },
    "verification": {
        "analyzer": "PASS: required native writer/formatter fields, year reads, prototype capture sites, and display provenance are present.",
        "focused_cases": [
            "death-fly events 19/20 retain year 10 while the modeled cache advances to 11",
            "event 74 and related event 48 retain the same death-time year capture",
            "event 97 personal and sect records capture the same year",
            "events 105/106 capture the expulsion-time year",
            "personal and sect display prefer a captured year over conflicting season labels",
            "personal event year survives save/reload; the sect chronicle remains session-only",
            "malformed signed-year values are rejected by save validation",
            "the native Cpp2IL order and prototype source order both place type-0 checkprot after the time increment and before dayevent",
            "history.re's event-74 year is read inside root.addhistorya at the event writer callsite",
        ],
    },
    "limitations": [
        "Static evidence proves the native writer/formatter read locations, not the live root year value at each controlled event.",
        "Static event-74 call order now pins the modeled per-xun cache value; manual or externally invoked deaths outside the mapped loop are not runtime-observed.",
        "Native year-cache refresh timing for events 19/20, 97, and 105/106, plus controlled original-app history output, remains unverified.",
        "Controlled original-app text/layout and save/reload comparison remains unavailable; sect history persistence is still unresolved.",
    ],
}
REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("PASS: native year-cache capture/formatter evidence checked for events 19/20/74/97/105/106")
print("PASS: event-74 cache refresh, xun increment, and type-0 order verified before the unresolved dayevent boundary")
print(f"PASS: report written to {REPORT_PATH.relative_to(ROOT)}")
