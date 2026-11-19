#!/usr/bin/env python3
"""Cross-check native and prototype year-cache timing for sect event 70."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
EVENT70_SECT = PROJECT / "research/evidence/native-event70-history-analysis.json"
LEAVE_EVENTS = PROJECT / "research/evidence/native-doevent-71-72-analysis.json"
SECT_LIFECYCLE = PROJECT / "research/evidence/native-sect-history-lifecycle-analysis.json"
TIME_LOOP = PROJECT / "research/evidence/native-time-loop-analysis.json"
GAME_SOURCE = PROJECT / "src/game.mjs"
DISPLAY_SOURCE = PROJECT / "src/native-history-display.mjs"
DISPLAY_TEST = PROJECT / "test/native-history-display.test.mjs"
INTEGRATION_TEST = PROJECT / "test/game-event71.test.mjs"
OUTPUT = PROJECT / "research/evidence/native-event70-year-cache-order-analysis.json"

EXPECTED_SHA256 = {
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    EVENT70_SECT: "c0754a4a7c163704158fbca29cfb86e48bef423a330fdf7438d03d1341863f93",
    LEAVE_EVENTS: "2c8b83d0e9534c27505d65e4a3ac7cae442e4e4f41de6a3d44b17bae151b3f87",
    SECT_LIFECYCLE: "6cc68397bb2edf6c3440f2eeefa044a47dc2b19fd3e07cf9ddd1dbb7b48a5895",
    TIME_LOOP: "6892b9aa77d3f2ae0465c2e1415ff1ab7c93cc5b6d7fb6d4fd0940b7b64b1925",
    GAME_SOURCE: "bb325c15f23084464b0cabf9d135cb0fcad3349c707f0f9380f0a625ab8c2e8c",
    DISPLAY_SOURCE: "3743ad85787d08379ec627dfb4e55058add726702671d4740d2b7c7adaa2f470",
    DISPLAY_TEST: "b87077eba1a4d03a80d3935d97468ea031264f423f901230defc1159ae2c6c7b",
    INTEGRATION_TEST: "b7ff38763fe7ef35a7c84096df468aa6eeec733bd8af9ed573a957a30df815c2",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def method_body(source: str, header: str) -> str:
    start = source.find(header)
    require(start >= 0, f"method is missing: {header}")
    end = source.find("\nMethod: ", start + len(header))
    return source[start:end if end >= 0 else None]


def source_function(source: str, header: str, next_header: str) -> str:
    start = source.find(header)
    require(start >= 0, f"source function is missing: {header}")
    end = source.find(next_header, start + len(header))
    require(end >= 0, f"next source function is missing: {next_header}")
    return source[start:end]


def analyze() -> dict[str, object]:
    for path, expected in EXPECTED_SHA256.items():
        require(sha256(path) == expected, f"pinned source changed: {path.relative_to(PROJECT)}")

    root_isil = ROOT_ISIL.read_text(encoding="utf-8")
    ctoday_body = method_body(root_isil, "Method: System.Void ctoday()")
    require("0x00BCEC9C BL 0xB46F24" in ctoday_body,
            "root.ctoday no longer calls person.leaveevent at the pinned event-processing callsite")

    leave = json.loads(LEAVE_EVENTS.read_text(encoding="utf-8"))
    season_dispatch = leave["leave_event_lifecycle"]["observed_entry"]["season_dispatch"]
    require(season_dispatch.get("method") == "root.ctoday()"
            and season_dispatch.get("person_leaveevent_call") == "0x00BCEC9C -> 0x00B46F24",
            "leave-event evidence no longer links root.ctoday to person.leaveevent")
    event70_writer = leave["leave_event_lifecycle"]["person_leaveevent"]["event_70_expiry"]["history"]
    require(event70_writer.get("sect_payload") == [70, "candidateId", "sourceId"]
            and event70_writer.get("sect_root_addhistorya_call") == "0x00B4853C",
            "event-70 sect-history writer call or payload changed")

    event70_sect = json.loads(EVENT70_SECT.read_text(encoding="utf-8"))
    formatter = event70_sect["formatter"]
    segments = formatter["ordered_output_segments"]
    require(event70_sect["dispatch"]["method"] == "history.re(System.Int32[] list)"
            and event70_sect["dispatch"]["event_id"] == 70
            and segments[0] == "event0 + root.ints['year'].ToString() + event1",
            "event-70 sect formatter no longer reads the live root year cache")

    lifecycle = json.loads(SECT_LIFECYCLE.read_text(encoding="utf-8"))["sect_history"]
    require(lifecycle["writer"] == "root.addhistorya(System.Int32[] list)"
            and "history.re(list)" in lifecycle["formatter_calls"],
            "root.addhistorya no longer synchronously invokes history.re(list)")

    time_loop = json.loads(TIME_LOOP.read_text(encoding="utf-8"))
    call_order = time_loop["mainloop"]["mainloop0_body_order"]["call_order"]

    def index_of(method: str, calls: str) -> int | None:
        return next((index for index, row in enumerate(call_order)
                     if row.get("method") == method and row.get("calls") == calls), None)

    ctoday = index_of("System.Void mainloop0()", "System.Void ctoday()")
    redraw = index_of("System.Void mainloop0()", "System.Void showlrect0()")
    redate = index_of("System.Void showlrect0()", "root.redate")
    require(ctoday is not None and redraw is not None and redate is not None
            and ctoday < redraw < redate,
            "mainloop no longer completes ctoday before showlrect0 refreshes the year cache")

    game_source = GAME_SOURCE.read_text(encoding="utf-8")
    advance_season = source_function(
        game_source, "export function advanceSeason(", "\nexport function ",
    )
    leave_call = advance_season.find("advanceNativeLeaveEvent(")
    year_refresh = advance_season.find("refreshNativeYearCacheBeforeAdday(game)")
    require(leave_call >= 0 and year_refresh > leave_call,
            "prototype year-cache refresh no longer follows leave-event processing")

    event70_impl = source_function(
        game_source, "function resolveNativeEvent70Expiry(", "\n/** Advance a non-guest person.leaveevent timer",
    )
    require("appendNativeRelationshipEventHistory(game, 70, [70, candidate.id, source.id])" in event70_impl,
            "prototype event-70 return no longer appends the sect-history event")
    relationship_writer = source_function(
        game_source, "function appendNativeRelationshipEventHistory(",
        "\nfunction appendNativeRelationshipPersonalHistory(",
    )
    require("67, 69, 70" in relationship_writer and "captureNativeHistoryYear(game)" in relationship_writer,
            "prototype sect event-70 row no longer captures the current native year")

    display_source = DISPLAY_SOURCE.read_text(encoding="utf-8")
    event70_display = source_function(
        display_source, "export function nativeSectLostDiscipleReturnDisplay(",
        "\n/**\n * Reconstruct the native guest-partner incident history.",
    )
    require("capturedYearSegments(record, 70)" in event70_display,
            "event-70 sect display no longer renders the captured year")
    display_test = DISPLAY_TEST.read_text(encoding="utf-8")
    require("reconstructs native event-70 sect history with its captured year" in display_test
            and "native-root-ints-year-cache" in display_test,
            "the existing event-70 captured-year display regression is missing")
    integration_test = INTEGRATION_TEST.read_text(encoding="utf-8")
    require("advanceSeason captures event-70 histories before the annual root year-cache refresh" in integration_test
            and "game.nativeSaveMaps = { ints: { time: 360, year: 10 } };" in integration_test
            and "assert.equal(personal?.nativeYear, 10);" in integration_test
            and "assert.equal(sect?.nativeYear, 10);" in integration_test
            and "assert.equal(game.nativeYearCache, 11" in integration_test
            and "assert.equal(game.nativeSaveMaps.ints.time, 361);" in integration_test,
            "the event-70 annual-boundary integration regression is missing or changed")

    return {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT70_PRE_REDATE_YEAR_CACHE_ORDER",
        "target": {
            "application": "建立門派",
            "version": "1.368",
            "build": "4",
            "architecture": "ARM64",
        },
        "native_order": {
            "ctoday_call": "mainloop0 calls root.ctoday before showlrect0",
            "event70_dispatch": "root.ctoday calls person.leaveevent at 0x00BCEC9C -> 0x00B46F24",
            "sect_writer": "event-70 success calls root.addhistorya([70,candidateId,sourceId]) at 0x00B4853C",
            "formatter": "root.addhistorya synchronously calls history.re(list); event 70 reads root.ints['year'] at formatter call time",
            "refresh_order": "mainloop0 calls showlrect0 -> root.redate only after root.ctoday returns",
            "conclusion": "Event-70 sect history formats during ctoday before this mainloop cycle refreshes root.ints['year']; the preceding cached year is authoritative.",
        },
        "prototype_order": {
            "event_processing": "advanceSeason invokes advanceNativeLeaveEvent while processing people",
            "year_refresh": "refreshNativeYearCacheBeforeAdday runs after person processing",
            "record_capture": "the event-70 sect-history writer captures the current native year",
            "display": "nativeSectLostDiscipleReturnDisplay renders the captured year",
            "renderer_regression": "test/native-history-display.test.mjs checks the event-70 captured-year segments and year source",
            "year_boundary_regression": "test/game-event71.test.mjs exercises advanceSeason at time 360 and asserts both history records keep year 10 before the cache advances to 11",
            "conclusion": "The prototype's static event order and captured-year projection match the native pre-redate cache order.",
        },
        "source_sha256": {
            str(path.relative_to(PROJECT)): sha256(path) for path in EXPECTED_SHA256
        },
        "remaining_runtime_boundary": [
            "Controlled original-app event-70 annual-boundary output remains unobserved.",
            "Per-save dns.persons0 slot order and Unity global RNG parity remain unverified.",
            "Sect-history persistence and native chronicle layout remain outside this timing analysis.",
            "The prototype year-boundary regression does not establish original-app runtime output.",
        ],
    }


def main() -> None:
    report = analyze()
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status']}: {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
