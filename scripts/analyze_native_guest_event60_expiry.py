#!/usr/bin/env python3
"""Verify the hash-pinned person.addday guest event-60 expiry branch."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
INPUTS = {
    "unityframework": APP / "Frameworks/UnityFramework.framework/UnityFramework",
    "metadata": APP / "Data/Managed/Metadata/global-metadata.dat",
    "person_isil": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt",
    "root_isil": PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
    "person_cs": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs",
    "root_cs": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs",
    "dns_cs": PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs",
    "guest_dispatch": PROJECT / "research/evidence/native-legacy-creation-analysis.json",
}
EXPECTED_SHA256 = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "person_isil": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    "root_cs": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "guest_dispatch": "89212ac8848a8234f502f4917474b058579c0e2698cac7c75064038c3de86922",
}
OUTPUT = PROJECT / "research/evidence/native-guest-event60-expiry-analysis.json"
PROTOTYPE_FILES = {
    "game": PROJECT / "src/game.mjs",
    "ui": PROJECT / "src/main.mjs",
    "engine_tests": PROJECT / "test/game.test.mjs",
    "package": PROJECT / "package.json",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_pinned(name: str) -> bytes:
    data = INPUTS[name].read_bytes()
    actual = digest(data)
    if actual != EXPECTED_SHA256[name]:
        raise ValueError(f"{name} SHA-256 changed: {actual}")
    return data


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method {signature} is missing")
    end = text.find("\nMethod: ", start + 1)
    return text[start:] if end < 0 else text[start:end]


def instructions(text: str, signature: str) -> dict[str, str]:
    return {
        address.lower(): instruction.strip()
        for address, instruction in re.findall(
            r"^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$",
            method_body(text, signature),
            re.MULTILINE,
        )
    }


def method_entry(text: str, signature: str) -> str:
    body = method_body(text, signature)
    match = re.search(r"^\s*(0x[0-9A-Fa-f]+)\s+", body, re.MULTILINE)
    if not match:
        raise ValueError(f"Cpp2IL method {signature} has no native entry")
    return match.group(1).lower()


def verify_instructions(actual: dict[str, str], expected: dict[str, str]) -> dict[str, str]:
    verified = {}
    for address, instruction in expected.items():
        found = actual.get(address.lower())
        if found != instruction:
            raise ValueError(f"person.addday {address}: expected {instruction!r}, found {found!r}")
        verified[address.lower()] = found
    return verified


def require_field(text: str, name: str, offset: str) -> str:
    pattern = rf"(?m)^\s*(?:public|private|protected)\s+(?:static\s+)?[^;]+?\s+{re.escape(name)};\s*//Field offset: {re.escape(offset)}\b"
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"field {name} at {offset} is missing")
    return match.group(0)


def main() -> None:
    source_hashes = {name: digest(read_pinned(name)) for name in INPUTS}
    person_text = INPUTS["person_isil"].read_text(encoding="utf-8")
    root_text = INPUTS["root_isil"].read_text(encoding="utf-8")
    person_cs = INPUTS["person_cs"].read_text(encoding="utf-8")
    root_cs = INPUTS["root_cs"].read_text(encoding="utf-8")
    dns_cs = INPUTS["dns_cs"].read_text(encoding="utf-8")

    event60_instructions = verify_instructions(instructions(person_text, "System.Void addday()"), {
        "0x00B101B0": "LDR W8, [X19 + 0x40]",
        "0x00B101B4": "ADDS W31, W8, 0x1",
        "0x00B101B8": "B.NE 0xB0D37C",
        "0x00B101C0": "MOVZ W1, 0xF",
        "0x00B101C8": "BL 0xB3F434",
        "0x00B101F4": "MOVZ W1, 0x3",
        "0x00B101F8": "BL 0xA549C4",
        "0x00B1020C": "MOVZ W9, 0x3C",
        "0x00B10210": "STR W9, [X1 + 0x20]",
        "0x00B1021C": "LDR W9, [X19 + 0x94]",
        "0x00B10220": "STR W9, [X1 + 0x24]",
        "0x00B1022C": "LDUR W8, [X19 + 0x28]",
        "0x00B10230": "STR W8, [X1 + 0x28]",
        "0x00B10240": "BL 0xB72B70",
        "0x00B10248": "MOVZ W1, 0x7",
        "0x00B10250": "BL 0xB3F424",
        "0x00B10254": "LDR W8, [X19 + 0x90]",
        "0x00B1025C": "B.LT 0xB102F0",
        "0x00B10280": "MOVZ W1, 0x2",
        "0x00B10284": "BL 0xA549C4",
        "0x00B10298": "MOVZ W9, 0x4A",
        "0x00B1029C": "STR W9, [X1 + 0x20]",
        "0x00B102A8": "LDR W8, [X19 + 0x90]",
        "0x00B102AC": "STR W8, [X1 + 0x24]",
        "0x00B102BC": "BL 0xB72B70",
        "0x00B102D0": "LDR W1, [X19 + 0x90]",
        "0x00B102D4": "MOVN W2, 0x0",
        "0x00B102DC": "BL 0xB9E28C",
        "0x00B102E4": "MOVZ W1, 0x0",
        "0x00B102EC": "BL 0xB3F40C",
        "0x00B10344": "BL 0xB85B28",
        "0x00B10348": "B 0xB0D37C",
    })

    method_entries = {
        "person.addtag(System.Int32 n)": method_entry(person_text, "System.Void addtag(System.Int32 n)"),
        "person.set_fami(System.Int32 value)": method_entry(person_text, "System.Void set_fami(System.Int32 value)"),
        "person.set_job(System.Int32 value)": method_entry(person_text, "System.Void set_job(System.Int32 value)"),
        "root.addhistorya(System.Int32[] list)": method_entry(root_text, "System.Void addhistorya(System.Int32[] list)"),
        "root.setjob(System.Int32 num, System.Int32 p0n)": method_entry(root_text, "System.Void setjob(System.Int32 num, System.Int32 p0n)"),
        "root.guestevent(person p0)": method_entry(root_text, "System.Void guestevent(person p0)"),
    }
    expected_entries = {
        "person.addtag(System.Int32 n)": "0x00b3f434",
        "person.set_fami(System.Int32 value)": "0x00b3f424",
        "person.set_job(System.Int32 value)": "0x00b3f40c",
        "root.addhistorya(System.Int32[] list)": "0x00b72b70",
        "root.setjob(System.Int32 num, System.Int32 p0n)": "0x00b9e28c",
        "root.guestevent(person p0)": "0x00b85b28",
    }
    if method_entries != expected_entries:
        raise ValueError(f"native helper method entries changed: {method_entries}")

    field_offsets = {
        "person.enemy0": require_field(person_cs, "enemy0", "0x40"),
        "person.id": require_field(person_cs, "id", "0x28"),
        "person.tags": require_field(person_cs, "tags", "0xC0"),
        "person._job": require_field(person_cs, "_job", "0x90"),
        "person._fami": require_field(person_cs, "_fami", "0x94"),
        "root.ints": require_field(root_cs, "ints", "0xA8"),
        "dns.root0": require_field(dns_cs, "root0", "0x28"),
    }

    dispatch = json.loads(INPUTS["guest_dispatch"].read_text(encoding="utf-8"))
    schedule = dispatch["person_id_allocation"]["direct_callers"]["person_addday_guest_creation_path"][
        "event_567_resolution"]["guest_event_followup"]["scheduled_guest_event_dispatch"]
    event60 = schedule["events"]["60"]
    if (event60.get("handler") != "0x00B101B0"
        or not str(event60.get("handler_semantics", "")).startswith("event-60 expiry transition mapped by")):
        raise ValueError(f"scheduled event 60 dispatch mapping changed: {event60}")
    if schedule.get("target_sha256") != EXPECTED_SHA256["unityframework"]:
        raise ValueError("root.guestevent dispatch target no longer matches the pinned UnityFramework")

    report = {
        "status": "PASS_HASH_PINNED_EVENT60_EXPIRY_PATH",
        "subject": "person.addday scheduled guest event 60 expiry",
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "app_version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": EXPECTED_SHA256["unityframework"],
            "metadata_sha256": EXPECTED_SHA256["metadata"],
        },
        "expiry_gates_and_effects": {
            "initial_gate": "person.enemy0 == -1; otherwise branches directly to the addday guest return",
            "tag_effect": "person.addtag(15)",
            "sect_history_payload": [60, "person._fami before mutation", "person.id"],
            "family_effect": "person.set_fami(7)",
            "job_effect": {
                "gate": "person._job >= 2",
                "sect_history_payload": [74, "person._job"],
                "root_setjob_arguments": ["person._job", -1],
                "person_job_after": 0,
            },
            "followup": "root.guestevent(person) runs after the family and conditional job effects",
            "scheduled_dispatch": {
                "event60_handler": event60["handler"],
                "handler_entry_verified": True,
                "family7_root_guestevent_selection": "uses the separately hash-pinned family-seven selector; Unity RNG stream parity remains unresolved",
            },
        },
        "verified_instruction_sites": event60_instructions,
        "verified_helper_entries": method_entries,
        "verified_field_layout": field_offsets,
        "prototype_transition": {
            "implementation": "src/game.mjs advanceNativeGuestEvent60Expiry",
            "focused_regressions": "test/game.test.mjs guest event 60 cases",
            "scope": "Exact event-60 branch effects and supplied-draw scheduling; native Unity RNG stream, root history visual rendering, and incomplete input states remain outside equivalence.",
        },
        "source_hashes": source_hashes,
        "prototype_hashes": {
            name: digest(path.read_bytes()) for name, path in PROTOTYPE_FILES.items()
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: event 60 expiry path verified; wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
