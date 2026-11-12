#!/usr/bin/env python3
"""Pin event-21/22/23 personal-history schemas from one archived build."""

from __future__ import annotations

import hashlib
import json
import struct
from collections import Counter
from pathlib import Path

from analyze_native_person_history_formatter import (
    decode_halfword,
    read_word,
)
from decode_native_calendar import metadata_literal
from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
)


PROJECT = Path(__file__).resolve().parents[1]
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
INFOHISTORY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/infohistory.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
PERSONS_LOG_SAMPLE = PROJECT / ".research-cache/original-app-sandbox-documents-20261021/persons_log.sa"
TEXT_ASSET_SAMPLE = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event21-history-schema-analysis.json"

EXPECTED_HASHES = {
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    INFOHISTORY_ISIL: "afb1b52de3b67ceffb8133932588dbd4b6dfd7e6e90ea24df2854bfc4069ad14",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    PERSONS_LOG_SAMPLE: "f27cd90e9c7d8fcee3edf2e19d1b095ca361a7e863589e42f863cc6ce60fcff3",
    TEXT_ASSET_SAMPLE: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    header = f"Method: {signature}"
    starts = [index for index, line in enumerate(lines) if line == header]
    if len(starts) != 1:
        raise ValueError(f"expected exactly one {header!r}, got {len(starts)}")
    start = starts[0]
    end = next((index for index in range(start + 1, len(lines))
                if lines[index].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def require_lines(body: str, addresses: tuple[str, ...], label: str) -> None:
    missing = [address for address in addresses if address not in body]
    if missing:
        raise ValueError(f"{label} source is missing expected instructions: {missing}")


def parse_persons_log(text: str) -> list[dict]:
    sequence = text.strip().rstrip(",")
    rows = json.loads(f"[{sequence}]")
    decoded = []
    for row in rows:
        value = json.loads(row) if isinstance(row, str) else row
        if isinstance(value, dict) and isinstance(value.get("re"), list):
            decoded.append(value)
    return decoded


def native_relevel(level: int, stage: int, resources: dict[str, str]) -> dict | None:
    if any(not isinstance(value, int) or isinstance(value, bool)
           or value < -0x80000000 or value > 0x7FFFFFFF for value in (level, stage)):
        return None
    level_key = f"level_l{level}"
    level_text = resources.get(level_key)
    if not isinstance(level_text, str):
        return None
    if level == 9:
        return {"text": level_text, "level_key": level_key, "stage_key": None}
    if level <= 1:
        stage_value = 9 if stage >= 10 else stage
        stage_key = f"level_s0{stage_value}"
    else:
        stage_key = f"level_s1{stage}"
    stage_text = resources.get(stage_key)
    if not isinstance(stage_text, str):
        return None
    return {
        "text": f"{level_text}{stage_text}",
        "level_key": level_key,
        "stage_key": stage_key,
    }


def main() -> None:
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path.read_bytes())
        if actual != expected:
            raise ValueError(f"pinned source changed for {path}: {actual}")

    binary = UNITY.read_bytes()
    binary_sha256 = sha256(binary)
    if binary_sha256 != EXPECTED_UNITY_SHA256:
        raise ValueError(f"UnityFramework hash changed: {binary_sha256}")
    segments = macho_segments(binary)
    metadata = METADATA.read_bytes()
    metadata_sha256 = sha256(metadata)
    if metadata_sha256 != EXPECTED_METADATA_SHA256:
        raise ValueError(f"global-metadata.dat hash changed: {metadata_sha256}")

    person_text = PERSON_ISIL.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    lvup = method_body(person_text, "System.Int32 lvup()")
    require_lines(lvup, (
        "0x00B438BC MOVZ W1, 0x4",
        "0x00B438D8 MOVZ W9, 0x15",
        "0x00B438DC STR W9, [X1 + 0x24]",
        "0x00B438F0 LDR W10, [X20 + 0x20]",
        "0x00B438F4 STR W10, [X1 + 0x28]",
        "0x00B43908 LDR W8, [X20 + 0x24]",
        "0x00B4390C STR W8, [X1 + 0x2C]",
        "0x00B43914 BL 0xB452A4",
        "0x00B424C8 MOVZ W9, 0x16",
        "0x00B424D8 LDR W9, [X19 + 0xD8]",
        "0x00B424DC STR W9, [X1 + 0x28]",
        "0x00B424E0 LDR W9, [X19 + 0xE8]",
        "0x00B424FC STR W9, [X1 + 0x2C]",
        "0x00B42504 BL 0xB452A4",
    ), "person.lvup")
    if ("public int _level_l; //Field offset: 0xD8" not in person_cs
            or "public int _level_s; //Field offset: 0xE8" not in person_cs):
        raise ValueError("person level/stage field offsets changed")

    infohistory_text = INFOHISTORY_ISIL.read_text(encoding="utf-8")
    formatter = method_body(infohistory_text, "System.String[] re(System.Int32[] list)")
    require_lines(formatter, (
        "0x00AF170C LDR W8, [X19 + 0x24]",
        "0x00AF1720 ADD X10, X10, 0x3BA",
        "0x00AF5300 LDP W1, W2, [X19 + 0x28]",
        "0x00AF5308 BL 0xB5CC0C",
    ), "infohistory.re")
    require_lines(formatter, (
        "0x00AF5214 ADRP X8, 0x1375000",
        "0x00AF5250 ADD X0, X19, 0x20",
        "0x00AF527C ADRP X8, 0x1375000",
        "0x00AF52B4 ADRP X8, 0x1376000",
        "0x00AF52D4 MOVZ W1, 0x3",
        "0x00AF5300 LDP W1, W2, [X19 + 0x28]",
        "0x00AF5314 MOVZ W1, 0x4",
        "0x00AF532C ADRP X8, 0x1376000",
        "0x00AF534C MOVZ W1, 0x5",
        "0x00AF6800 ADRP X8, 0x1374000",
        "0x00AF683C ADD X0, X19, 0x20",
        "0x00AF6868 ADRP X8, 0x1374000",
        "0x00AF68A0 ADRP X8, 0x1375000",
        "0x00AF68C0 MOVZ W1, 0x3",
        "0x00AF68EC LDP W1, W2, [X19 + 0x28]",
        "0x00AF6900 MOVZ W1, 0x4",
    ), "event-21/22 formatter output arrays")

    root_text = ROOT_ISIL.read_text(encoding="utf-8")
    relevel = method_body(root_text, "System.String relevel(System.Int32 l, System.Int32 s)")
    require_lines(relevel, (
        "0x00B5CC20 MOV X20, X2",
        "0x00B5CC24 MOV X19, X1",
        "0x00B5CC98 CMP W19, 0x1",
        "0x00B5CC9C B.LE 0xB5CD00",
        "0x00B5CCA8 CMP W19, 0x9",
        "0x00B5CCAC B.NE 0xB5CDA4",
        "0x00B5CD00 CMP W20, 0xA",
        "0x00B5CD08 MOVZ W8, 0x9",
        "0x00B5CD8C ADD X8, X8, 0xA80",
        "0x00B5CE18 ADD X8, X8, 0xA88",
    ), "root.relevel")

    _literal_table_offset, literal_table_size = struct.unpack_from("<II", metadata, 8)
    metadata_literal_count = literal_table_size // 8
    metadata_literals = set()
    for index in range(metadata_literal_count):
        literal = metadata_literal(metadata, index)[0]
        if "level_l" in literal or "level_s" in literal:
            metadata_literals.add(literal)
    expected_native_level_literals = {"level_l", "level_l-1", "level_l9", "level_s0", "level_s1"}
    if not expected_native_level_literals.issubset(metadata_literals):
        raise ValueError(f"native level/stage metadata literals changed: {metadata_literals!r}")

    # infohistory.re dispatches on list[1]; verify the three related arms.
    dispatch_table_va = 0x01A9A3BA
    dispatch_base_va = 0x00AF1734
    event_dispatch = {}
    for event_id, expected_target in ((21, 0x00AF51C4), (22, 0x00AF67B0), (23, 0x00AF645C)):
        entry_va = dispatch_table_va + (event_id - 2) * 2
        halfword = decode_halfword(binary, segments, entry_va)
        target_va = dispatch_base_va + (halfword << 2)
        if target_va != expected_target:
            raise ValueError(f"event-{event_id} formatter target changed: {target_va:#x}")
        event_dispatch[event_id] = {
            "entry_va": entry_va,
            "halfword": halfword,
            "target_va": target_va,
        }
    event_id = 21
    dispatch_entry_va = event_dispatch[event_id]["entry_va"]
    dispatch_halfword = event_dispatch[event_id]["halfword"]
    dispatch_target_va = event_dispatch[event_id]["target_va"]
    event22_dispatch_entry_va = event_dispatch[22]["entry_va"]
    event22_dispatch_halfword = event_dispatch[22]["halfword"]
    event22_dispatch_target_va = event_dispatch[22]["target_va"]
    event23_dispatch_entry_va = event_dispatch[23]["entry_va"]
    event23_dispatch_halfword = event_dispatch[23]["halfword"]
    event23_dispatch_target_va = event_dispatch[23]["target_va"]
    require_lines(formatter, (
        "0x00AF6468 MOVZ W1, 0x1",
        "0x00AF649C ADRP X8, 0x1374000",
        "0x00AF64A0 ADD X8, X8, 0xF30",
        "0x00AF64E8 ADRP X8, 0x1374000",
        "0x00AF64EC ADD X8, X8, 0xF40",
        "0x00AF6514 ADRP X8, 0x1375000",
        "0x00AF6518 ADD X8, X8, 0x538",
        "0x00AF64C8 ADD X0, X19, 0x20",
        "0x00AF64CC MOVZ X1, 0x0",
        "0x00AF6540 BL 0xE00DC8",
        "0x00AF6550 MOVZ X1, 0x0",
        "0x00AF6554 BL 0x9465BC",
    ), "event-23 formatter")
    if read_word(binary, segments, 0x00B438D8) != 0x528002A9:
        raise ValueError("person.lvup no longer writes event ID 21 at its pinned site")
    if read_word(binary, segments, 0x00B424C8) != 0x528002C9:
        raise ValueError("person.lvup no longer writes event ID 22 at its pinned site")
    if branch_target(binary, segments, 0x00B43914) != 0x00B452A4:
        raise ValueError("event-21 history writer call target changed")
    if branch_target(binary, segments, 0x00B42504) != 0x00B452A4:
        raise ValueError("event-22 history writer call target changed")

    rows = parse_persons_log(PERSONS_LOG_SAMPLE.read_text(encoding="utf-8"))
    event_rows = {event_id: [] for event_id in (21, 22, 23)}
    for record in rows:
        payload = record["re"]
        if len(payload) < 3 or payload[2] not in event_rows:
            continue
        current_event = payload[2]
        expected_length = 3 if current_event == 23 else 5
        if len(payload) != expected_length or not all(
            isinstance(value, int) and not isinstance(value, bool) for value in payload
        ):
            raise ValueError(f"event-{current_event} row has an unexpected shape: {payload!r}")
        event_rows[current_event].append(payload)
    for event_id, samples in event_rows.items():
        if not samples:
            raise ValueError(f"pinned persons_log sample contains no event-{event_id} rows")

    text_resources = json.loads(TEXT_ASSET_SAMPLE.read_text(encoding="utf-8"))
    expected_event_resources = {
        "event0": "第", "event1": "年 ",
        "eventt210": "衝擊", "eventt211": "失敗",
        "eventt220": "成功突破到", "eventt230": "成功飛升到了上界",
    }
    event_resources = {key: text_resources.get(key) for key in expected_event_resources}
    if event_resources != expected_event_resources:
        raise ValueError(f"localized event resources changed: {event_resources!r}")
    event23_resources = {key: event_resources[key] for key in ("event0", "event1", "eventt230")}

    level_resources = {
        key: text_resources.get(key)
        for key in [*(f"level_l{level}" for level in range(-1, 10)),
                    *(f"level_s{stage:02d}" for stage in range(14))]
    }
    missing_level_resources = [key for key, value in level_resources.items() if not isinstance(value, str)]
    if missing_level_resources:
        raise ValueError(f"native level/stage resources are missing: {missing_level_resources}")
    relevel_samples = {}
    for event_id in (21, 22):
        unresolved = []
        distinct_level_stage = set()
        for row in event_rows[event_id]:
            resolved = native_relevel(row[3], row[4], text_resources)
            if not resolved:
                unresolved.append([row[3], row[4]])
            else:
                distinct_level_stage.add((row[3], row[4], resolved["level_key"], resolved["stage_key"]))
        if unresolved:
            raise ValueError(f"event-{event_id} sample contains unmapped level/stage pairs: {unresolved[:5]}")
        relevel_samples[str(event_id)] = {
            "rows_resolved": len(event_rows[event_id]),
            "distinct_level_stage_pairs": len(distinct_level_stage),
            "sample_pairs": [
                {"native_level": level, "native_stage": stage,
                 "level_key": level_key, "stage_key": stage_key}
                for level, stage, level_key, stage_key in sorted(distinct_level_stage)[:8]
            ],
        }

    event21_pairs = Counter((row[3], row[4]) for row in event_rows[21])
    event22_pairs = Counter((row[3], row[4]) for row in event_rows[22])
    event23_rows = event_rows[23]
    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT21_EVENT22_EVENT23_PAYLOADS_AND_FORMATTERS; CONTROLLED_RUNTIME_COMPARISON_UNRESOLVED",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": binary_sha256,
        },
        "source_hashes": {
            "person_lvup_isil": EXPECTED_HASHES[PERSON_ISIL],
            "person_class_fields": EXPECTED_HASHES[PERSON_CS],
            "infohistory_re_isil": EXPECTED_HASHES[INFOHISTORY_ISIL],
            "root_relevel_isil": EXPECTED_HASHES[ROOT_ISIL],
            "persons_log_sample": EXPECTED_HASHES[PERSONS_LOG_SAMPLE],
            "localized_text_asset_sample": EXPECTED_HASHES[TEXT_ASSET_SAMPLE],
            "global_metadata": metadata_sha256,
        },
        "native_record_shape": ["person_id", "year", "event_id", "native_level", "native_stage"],
        "formatter_input_shape": ["year", "event_id", "native_level", "native_stage"],
        "writer": {
            "method": "person.lvup()",
            "event_id": 21,
            "event_id_store_va": "0x00B438DC",
            "tail_stores": {
                "native_level": "0x00B438F4 (native level result at X20 + 0x20)",
                "native_stage": "0x00B4390C (native stage result at X20 + 0x24)",
            },
            "person_addhistory_call_va": "0x00B43914",
            "person_addhistory_target_va": "0x00B452A4",
        },
        "formatter": {
            "method": "infohistory.re(System.Int32[] list)",
            "dispatch_event_index": 1,
            "dispatch_entry_va": hex(dispatch_entry_va),
            "dispatch_halfword": hex(dispatch_halfword),
            "branch_target_va": hex(dispatch_target_va),
            "tail_read": "list[2] and list[3] are passed as l and s to root.relevel(Int32 l, Int32 s) at 0x00B5CC0C",
            "ordered_output_segments": [
                "event0", "list[0].ToString()", "event1", "eventt210",
                "root.relevel(list[2], list[3])", "eventt211",
            ],
            "localized_output": "第{year}年 衝擊{境界}{階段}失敗",
            "note": "Output slots and helper arguments are pinned from infohistory.re; native text layout was not compared against a controlled original-app screen.",
        },
        "event22": {
            "native_record_shape": ["person_id", "year", 22, "native_level", "native_stage"],
            "formatter_input_shape": ["year", 22, "native_level", "native_stage"],
            "writer": {
                "method": "person.lvup()",
                "event_id": 22,
                "event_id_store_va": "0x00B424C8",
                "tail_stores": {
                    "native_level": "0x00B424DC (person._level_l at +0xD8)",
                    "native_stage": "0x00B424FC (person._level_s at +0xE8, clamped at 9 for level <= 1)",
                },
                "person_addhistory_call_va": "0x00B42504",
                "person_addhistory_target_va": "0x00B452A4",
            },
            "formatter": {
                "method": "infohistory.re(System.Int32[] list)",
                "dispatch_event_index": 1,
                "dispatch_entry_va": hex(event22_dispatch_entry_va),
                "dispatch_halfword": hex(event22_dispatch_halfword),
                "branch_target_va": hex(event22_dispatch_target_va),
                "tail_read": "list[2] and list[3] are passed as l and s to root.relevel(Int32 l, Int32 s) at 0x00B5CC0C",
                "ordered_output_segments": [
                    "event0", "list[0].ToString()", "event1", "eventt220",
                    "root.relevel(list[2], list[3])",
                ],
                "localized_output": "第{year}年 成功突破到{境界}{階段}",
                "note": "Output slots and helper arguments are pinned from infohistory.re; native text layout was not compared against a controlled original-app screen.",
            },
        },
        "root_relevel": {
            "method": "root.relevel(System.Int32 l, System.Int32 s)",
            "entry_va": "0x00B5CC0C",
            "native_level_argument": "l (X1/W19)",
            "native_stage_argument": "s (X2/W20)",
            "level_rule": "level_l{l}; level 9 returns level_l9 without a stage suffix",
            "stage_rule": {
                "level_l_at_most_1": "stage >= 10 is clamped to 9, then uses level_s0{stage}",
                "level_l_above_1_and_below_9": "uses level_s1{stage}",
            },
            "metadata_string_literals": sorted(expected_native_level_literals),
            "localized_level_resources": level_resources,
            "event21_and_event22_sample_pairs_resolved": relevel_samples,
            "note": "The two root.relevel branches, their inputs, metadata prefixes, and localized resource keys are pinned; sample pair coverage does not define every runtime input.",
        },
        "event23": {
            "native_record_shape": ["person_id", "year", 23],
            "formatter_input_shape": ["year", 23],
            "formatter": "infohistory.re(System.Int32[] list)",
            "dispatch_event_index": 1,
            "dispatch_entry_va": hex(event23_dispatch_entry_va),
            "dispatch_halfword": hex(event23_dispatch_halfword),
            "branch_target_va": hex(event23_dispatch_target_va),
            "output_array_index": 0,
            "ordered_output_segments": [
                "event0",
                "list[0].ToString()",
                "event1",
                "eventt230",
            ],
            "localized_output": f"{event23_resources['event0']}{{year}}{event23_resources['event1']}{event23_resources['eventt230']}",
            "localized_resource_slots": {
                "event0": "0x01374F30",
                "event1": "0x01374F40",
                "eventt230": "0x01375538",
            },
            "note": "Static formatter and pinned TextAsset keys establish the assembled phrase; controlled original-app output comparison was not performed.",
        },
        "event23_archived_sample": {
            "event23_rows": len(event23_rows),
            "event23_rows_with_three_ints": len(event23_rows),
            "event23_record_length_counts": {"3": len(event23_rows)},
        },
        "archived_sample": {
            "path": str(PERSONS_LOG_SAMPLE.relative_to(PROJECT)),
            "row_count": len(rows),
            "event21_rows": len(event_rows[21]),
            "event21_rows_with_five_ints": len(event_rows[21]),
            "event21_distinct_level_stage_pairs": len(event21_pairs),
            "event21_observed_level_stage_range": [
                [min(row[index] for row in event_rows[21]) for index in (3, 4)],
                [max(row[index] for row in event_rows[21]) for index in (3, 4)],
            ],
            "event21_record_length_counts": {"5": len(event_rows[21])},
            "event22_rows": len(event_rows[22]),
            "event22_rows_with_five_ints": len(event_rows[22]),
            "event22_distinct_level_stage_pairs": len(event22_pairs),
            "event22_observed_level_stage_range": [
                [min(row[index] for row in event_rows[22]) for index in (3, 4)],
                [max(row[index] for row in event_rows[22]) for index in (3, 4)],
            ],
            "event22_record_length_counts": {"5": len(event_rows[22])},
            "event23_rows": len(event23_rows),
            "event23_record_length_counts": {"3": len(event23_rows)},
            "note": "Historical sample coverage only; it does not establish the full runtime value domain.",
        },
        "open_questions": [
            "Controlled original-app screen comparison for event 21 and event 22 output formatting.",
            "Whole-gameplay equivalence remains outside this formatter and archive sample.",
        ],
        "limitations": [
            "Event 21, 22, and 23 wording is statically reconstructed from the pinned formatter and localized TextAsset; controlled app output comparison was not performed.",
            "Archived sample value ranges are evidence for that sample only, not the complete runtime domain.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "event21_rows": len(event_rows[21]),
        "event22_rows": len(event_rows[22]),
        "event23_rows": len(event23_rows),
        "event21_distinct_level_stage_pairs": len(event21_pairs),
        "event22_distinct_level_stage_pairs": len(event22_pairs),
        "event21_range": report["archived_sample"]["event21_observed_level_stage_range"],
        "event22_range": report["archived_sample"]["event22_observed_level_stage_range"],
        "output": str(OUTPUT.relative_to(PROJECT)),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
