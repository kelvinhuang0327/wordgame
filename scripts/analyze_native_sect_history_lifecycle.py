#!/usr/bin/env python3
"""Pin the distinct sect-history UI and personal-history save paths."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_HISTORY = PROJECT / "research/evidence/native-person-history-year-analysis.json"
HISTORY_TEXT = PROJECT / "research/evidence/native-history-text-resources-analysis.json"
OUTPUT = PROJECT / "research/evidence/native-sect-history-lifecycle-analysis.json"

EXPECTED_SHA256 = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "person_history": "9cabcc57fe341e829ce2523e6e1627bedbc05a924cd3a73a79c6922807b7a029",
    "history_text": "6dd51bf60ed962e5afd02ae3df7ea4929615f674e3f0c57a654f031f5ec0e9b6",
}


def read_pinned(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        raise ValueError(f"{path.relative_to(PROJECT)} SHA-256 changed: {actual}")
    return raw


def method_body(disassembly: str, signature: str) -> str:
    start = disassembly.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method {signature} was not found")
    end = disassembly.find("\nMethod: ", start + 1)
    return disassembly[start:] if end < 0 else disassembly[start:end]


def require_line(body: str, expected: str) -> None:
    if expected not in body:
        raise ValueError(f"Expected pinned method instruction not found: {expected}")


def main() -> None:
    root_raw = read_pinned(ROOT_ISIL, EXPECTED_SHA256["root_isil"])
    root_cs_raw = read_pinned(ROOT_CS, EXPECTED_SHA256["root_cs"])
    person_raw = read_pinned(PERSON_HISTORY, EXPECTED_SHA256["person_history"])
    history_text_raw = read_pinned(HISTORY_TEXT, EXPECTED_SHA256["history_text"])
    root = root_raw.decode("utf-8")
    root_cs = root_cs_raw.decode("utf-8")
    person_history = json.loads(person_raw)
    history_text = json.loads(history_text_raw)

    addhistorya = method_body(root, "System.Void addhistorya(System.Int32[] list)")
    qsavegame = method_body(root, "System.Boolean qsavegame()")
    show10history = method_body(root, "System.Void show10history(System.Int32 type0)")
    addinfohistory = method_body(root, "System.Void addinfohistory(System.Int32[] list, System.Int32 type = 0)")

    require_line(addhistorya, "0x00B73CC4 LDR X0, [X19 + 0x178]")
    require_line(addhistorya, "0x00B73CD0 LDR X0, [X19 + 0x180]")
    require_line(addhistorya, "093 Call history.re, X0")
    require_line(addhistorya, "099 Call root.gethistoty1, X0, X1, X2")
    require_line(show10history, "0x00B77B70 LDR X8, [X19 + 0x190]")
    require_line(show10history, "085 Call root.addinfohistory, X0, X1, X2")
    require_line(addinfohistory, "046 Call root.gethistoty1, X0, X1, X2")

    fields = {
        "historylist0": "private List<GameObject> historylist0; //Field offset: 0x178",
        "historylist1": "private List<GameObject> historylist1; //Field offset: 0x180",
        "hislist": "public List<Int32[]> hislist; //Field offset: 0x190",
    }
    if any(declaration not in root_cs for declaration in fields.values()):
        raise ValueError("Pinned root history-list declarations changed")

    field_offsets = {"historylist0": "178", "historylist1": "180", "hislist": "190"}
    expected_root_access_methods = {
        "historylist0": ["System.Void varinit()", "System.Void addhistorya(System.Int32[] list)", "System.Void .ctor()"],
        "historylist1": ["System.Void varinit()", "System.Void addhistorya(System.Int32[] list)", "System.Void .ctor()"],
        "hislist": [
            "System.Void sethisbts(UnityEngine.Transform t1, System.Collections.Generic.List`1<System.Int32[]> dd)",
            "System.Void show10history(System.Int32 type0)",
            "System.Void .ctor()",
        ],
    }
    root_instance_field_accesses = {field: [] for field in fields}
    root_methods = re.split(r"(?=^Method: )", root, flags=re.MULTILINE)
    for method in root_methods:
        if not method.startswith("Method: "):
            continue
        method_name = method.splitlines()[0].removeprefix("Method: ")
        for field, offset in field_offsets.items():
            pattern = re.compile(rf"\[X19 \+ 0x{offset}\]")
            for line in method.splitlines():
                if pattern.search(line):
                    operation = re.search(r"\b(LDR|STR|LDP|STP)\b", line)
                    root_instance_field_accesses[field].append({
                        "method": method_name,
                        "operation": operation.group(1) if operation else "UNKNOWN",
                        "instruction": line.strip(),
                    })

    for field, accesses in root_instance_field_accesses.items():
        observed_methods = list(dict.fromkeys(access["method"] for access in accesses))
        if observed_methods != expected_root_access_methods[field]:
            raise ValueError(
                f"Direct root-instance access inventory for {field} changed: {observed_methods}"
            )

    direct_root_field_reads = {}
    for offset in ("178", "180", "190"):
        direct_root_field_reads[offset] = re.findall(
            rf"^\s*0x[0-9A-Fa-f]+\s+[^\n]*\[X19 \+ 0x{offset}\][^\n]*$",
            qsavegame,
            flags=re.MULTILINE,
        )
    if any(direct_root_field_reads.values()):
        raise ValueError("qsavegame directly reads a root history-list field")

    save_sink_count = len(re.findall(r"\bCall File\.WriteAllText\b", qsavegame))
    if save_sink_count != 15:
        raise ValueError(f"Expected 15 qsavegame file-write calls, observed {save_sink_count}")
    if history_text.get("history_formatter", {}).get("direct_call_site") != "root.addhistorya(System.Int32[] list)":
        raise ValueError("Sect history formatter is no longer bound to root.addhistorya")
    death_history = history_text.get("native_sect_related_death_history_events47_49", {})
    if death_history.get("writer_method") != "person.reladead -> root.addhistorya(System.Int32[])":
        raise ValueError("Related-death event writer is no longer bound to person.reladead/root.addhistorya")
    death_year_segments = {}
    for event_id in ("47", "48", "49"):
        event = death_history.get("events", {}).get(event_id, {})
        segments = event.get("return_shape", {}).get("segments", [])
        if not segments or "root.ints['year'].ToString()" not in segments[0]:
            raise ValueError(f"Sect relation event {event_id} no longer formats root.ints['year']")
        death_year_segments[event_id] = segments[0]

    binding = person_history.get("save_serialization_binding", {})
    if (person_history.get("status") != "PERSON_HISTORY_AND_PERSONS_LOG_SERIALIZATION_BINDING_CONFIRMED"
            or binding.get("writer_method") != "root.qsavegame()"
            or binding.get("static_field_source") != "dns.saveinfolog at static field offset +0xB0"
            or binding.get("output_file") != "persons_log.sa"):
        raise ValueError("Confirmed personal-history save binding changed")

    report = {
        "schema_version": 1,
        "status": "PASS_ROOT_SECT_HISTORY_FIELD_ACCESS_INVENTORY; PASS_SECT_RELATION_YEAR_SOURCE_AND_DERIVED_SESSION_HISTORY; PASS_PERSON_HISTORY_SAVE_PATH",
        "target": {
            "application": "建立门派",
            "version": "1.368",
            "build": "4",
            "unityframework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
        },
        "sect_history": {
            "writer": "root.addhistorya(System.Int32[] list)",
            "ui_list_fields": fields,
            "formatter_calls": ["history.re(list)", "root.gethistoty1(...)"],
            "qsavegame_direct_reads_of_ui_lists": direct_root_field_reads,
            "qsavegame_file_write_call_count": save_sink_count,
            "root_instance_field_access_inventory": {
                "scope": "All methods in the hash-pinned root ISIL dump, limited to direct X19-based accesses at the three declared field offsets.",
                "fields": {
                    field: {
                        "offset": f"0x{field_offsets[field]}",
                        "accesses": root_instance_field_accesses[field],
                    }
                    for field in fields
                },
            },
            "conclusion": "Across the full hash-pinned root ISIL dump, the three history-list fields are directly accessed only by root.varinit/.ctor, root.addhistorya, root.sethisbts, and root.show10history. qsavegame contains no direct root-instance access to them, despite 15 file-write calls. This strengthens the inference that sect UI history is session-scoped, but does not exclude cross-type helpers, reflection, alternate stores, or reconstruction paths.",
            "confidence": "inferred",
            "related_death_event_year": {
                "writer": death_history["writer_method"],
                "formatter_call": "root.addhistorya synchronously calls history.re(list)",
                "formatter_year_source": "root.ints['year'].ToString() at history.re call time",
                "events_47_48_49_first_segments": death_year_segments,
                "prototype_projection": "Capture the same current root year at the death-relationship event and use it for both personal and sect display records.",
                "runtime_boundary": "The code path and field read are static-confirmed; controlled original-app event output remains unobserved.",
            },
        },
        "personal_history": {
            "browser_path": "root.show10history -> root.addinfohistory -> root.gethistoty1",
            "list_field": "root.hislist : List<Int32[]> at +0x190",
            "save_binding": "person.addhistory -> dns.saveinfolog -> root.qsavegame -> persons_log.sa",
            "status": "confirmed by hash-pinned shipped ARM64, metadata and parser evidence",
        },
        "prototype_projection": {
            "sect_event_records": "Keep game.nativeHistoryEvents in memory during a session; newly written saves and exports contain an empty array. This matches the static session-scope inference; controlled original-app save/reload parity remains unverified. Legacy prototype saves with prior event arrays remain readable until rewritten.",
            "sect_related_death_year": "Events 47/48/49 capture root.ints['year'] at event time, matching the synchronous history.re formatter read.",
            "person_event_records": "Keep person.nativeHistoryEvents in save snapshots.",
            "status": "source-backed approximation pending controlled original-app reload comparison",
        },
        "limitations": [
            "No controlled original-app save/reload trace inspected the sect-history UI.",
            "The full root ISIL inventory covers direct X19-based accesses in root methods; cross-type helpers, reflection, alternate stores, coroutine paths, or UI reconstruction remain possible.",
            "The person.addhistory to persons_log.sa destination is confirmed; semantic mapping of every archived row and complete localized rendering remain partial.",
            "Related-death event-year projection has no controlled original-app output comparison; the qsavegame check excludes direct reads only and does not prove all possible sect-history persistence paths.",
        ],
        "source_hashes": {
            "root_isil": EXPECTED_SHA256["root_isil"],
            "root_cs": EXPECTED_SHA256["root_cs"],
            "native_person_history_year_analysis": EXPECTED_SHA256["person_history"],
            "native_history_text_resources_analysis": EXPECTED_SHA256["history_text"],
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: events 47/48/49 format root.ints['year'] synchronously from root.addhistorya")
    print("PASS: sect event writer uses root UI GameObject lists; qsavegame has no direct reads of those fields")
    print("PASS: personal person.addhistory rows have a separate confirmed persons_log.sa save path")
    print(f"Wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
