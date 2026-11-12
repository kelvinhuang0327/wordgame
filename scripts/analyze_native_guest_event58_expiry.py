#!/usr/bin/env python3
"""Pin the native person.addday event-58 expiry route and its known effects."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import struct
import subprocess
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
RESOURCE_SAMPLE = PROJECT / "research/private/samples/resources.assets-40-af.json"
DISPATCH_EVIDENCE = PROJECT / "research/evidence/native-guest-event57-expiry-disassembly.txt"
OUTPUT_DISASSEMBLY = PROJECT / "research/evidence/native-guest-event58-expiry-disassembly.txt"
OUTPUT_REPORT = PROJECT / "research/evidence/native-guest-event58-expiry-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    PERSON_CS: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    RESOURCE_SAMPLE: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

DISASSEMBLY_RANGES = (
    ("event58-handler", "0x00b1034c", "0x00b10588"),
    ("shared-refriend-removal-and-tail", "0x00b11a6c", "0x00b11ad0"),
    ("person-clearrefriends", "0x00b46da0", "0x00b46f20"),
    ("person-addhistory", "0x00b452a4", "0x00b45484"),
    ("person-set-feel", "0x00b4028c", "0x00b402a0"),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def capture_disassembly() -> str:
    lldb = shutil.which("lldb")
    require(lldb is not None, "lldb is required to capture the pinned ARM64 slices")
    commands = [f"target create '{UNITY}'"]
    commands.extend(f"disassemble -s {start} -e {end}" for _, start, end in DISASSEMBLY_RANGES)
    commands.append("quit")
    args = [lldb]
    for command in commands:
        args.extend(["-o", command])
    result = subprocess.run(args, check=False, capture_output=True, text=True)
    require(result.returncode == 0, f"lldb failed ({result.returncode}): {result.stderr.strip()}")
    return result.stdout


def main() -> None:
    hashes = {path.relative_to(PROJECT).as_posix() if path.is_relative_to(PROJECT) else str(path): sha256(path)
              for path in EXPECTED_HASHES}
    expected = {path.relative_to(PROJECT).as_posix() if path.is_relative_to(PROJECT) else str(path): value
                for path, value in EXPECTED_HASHES.items()}
    require(hashes == expected, f"hash-pinned inputs changed: {hashes}")

    person_isil = PERSON_ISIL.read_text(encoding="utf-8")
    root_isil = ROOT_ISIL.read_text(encoding="utf-8")
    person_cs = PERSON_CS.read_text(encoding="utf-8")
    dispatch_text = DISPATCH_EVIDENCE.read_text(encoding="utf-8")
    require("Method: System.Void addday()" in person_isil, "person.addday ISIL method is missing")
    require("Method: System.Void clearrefriends()" in person_isil, "clearrefriends ISIL method is missing")
    require("Method: System.Boolean checklive(System.Int32 p0n)" in root_isil, "root.checklive ISIL method is missing")
    require("person.addday" in dispatch_text and "0x00B0D37C" in dispatch_text,
            "hash-pinned event switch evidence is missing")
    for field in ("int _feel; //Field offset: 0x138", "List<Int32> friends; //Field offset: 0x140",
                  "List<Int32> refriends; //Field offset: 0x148", "int _age; //Field offset: 0x6C",
                  "int _fami; //Field offset: 0x94"):
        require(field in person_cs, f"person field layout changed: {field}")

    table_entry_va = 0x001A9A570 + (58 - 0x22) * 2
    signed_offset = struct.unpack_from("<h", UNITY.read_bytes(), table_entry_va)[0]
    handler_va = 0x00B0D37C + signed_offset * 4
    require(signed_offset == 0x0BF4 and handler_va == 0x00B1034C,
            f"event-58 switch entry changed: offset={signed_offset:#x}, handler={handler_va:#x}")

    body = capture_disassembly()
    anchors = (
        r"0x0*b10354\].*bl\s+0xb46da0",
        r"0x0*b10388\].*bl\s+0x16e6724",
        r"0x0*b1038c\].*fcvtzs\s+w8, s0",
        r"0x0*b103a4\].*ldr\s+x0, \[x19, #0x148\]",
        r"0x0*b103c0\].*bl\s+0xd0192c",
        r"0x0*b1042c\].*bl\s+0xd028ec",
        r"0x0*b10430\].*tbz\s+w0, #0x0, 0xb11a6c",
        r"0x0*b10438\].*cmp\s+w8, #0xf",
        r"0x0*b10454\].*bl\s+0xd028ec",
        r"0x0*b10458\].*tbnz\s+w0, #0x0, 0xb11a8c",
        r"0x0*b10484\].*bl\s+0xb727b0",
        r"0x0*b10490\].*sub\s+w1, w8, #0x5",
        r"0x0*b1049c\].*bl\s+0xb40294",
        r"0x0*b104b0\].*bl\s+0xa549c4",
        r"0x0*b10504\].*bl\s+0xb452a4",
        r"0x0*b10580\].*bl\s+0xb72b70",
        r"0x0*b10584\].*b\s+0xb11a8c",
        r"0x0*b11a88\].*bl\s+0xd04348",
        r"0x0*b11a8c\].*ldr\s+x0, \[x25\]",
        r"0x0*b46da0\].*",
        r"0x0*b46e24\].*mov\s+w20, #0x0",
        r"0x0*b46e50\].*add\s+w20, w20, #0x1",
        r"0x0*b46ef0\].*bl\s+0xd04938",
        r"0x0*b46efc\].*ldr\s+w8, \[x0, #0x18\]",
        r"0x0*b40294\].*str\s+w1, \[x0, #0x138\]",
    )
    for pattern in anchors:
        require(re.search(pattern, body, re.IGNORECASE) is not None,
                f"event-58 disassembly anchor changed or missing: {pattern}")

    resources = json.loads(RESOURCE_SAMPLE.read_text(encoding="utf-8"))
    expected_resources = {
        "eventt580": "對",
        "eventt581": "一往情深，奈何落花有意流水無情，",
        "eventt582": "黯然神傷，突破率降低5%",
    }
    require(all(resources.get(key) == value for key, value in expected_resources.items()),
            "event-58 localized resource literals changed")

    header = (
        "# Native guest event 58 expiry: pinned ARM64 static slices\n\n"
        f"UnityFramework SHA-256: `{hashes[str(UNITY)]}`\n"
        f"global-metadata.dat SHA-256: `{hashes[str(METADATA)]}`\n"
        f"person ISIL SHA-256: `{hashes[PERSON_ISIL.relative_to(PROJECT).as_posix()]}`\n"
        f"Event switch evidence SHA-256: `{sha256(DISPATCH_EVIDENCE)}`\n"
        "Analysis: static LLDB disassembly only; the original application was not launched.\n\n"
    )
    OUTPUT_DISASSEMBLY.write_text(header + body, encoding="utf-8")
    report = {
        "status": "PASS_HASH_PINNED_EVENT58_EXPIRY_EFFECTS",
        "target": {
            "application_version": "1.368",
            "unityframework_sha256": hashes[str(UNITY)],
            "metadata_sha256": hashes[str(METADATA)],
            "architecture": "arm64",
        },
        "source_hashes": hashes,
        "dispatch": {
            "managed_method": "person.addday()",
            "method_index": 31569,
            "rea_metadata_evidence_id": "ev_98dc0ae100ef68758a93287c7f38b2b10066d18f19e461ee4cb7eba3e2f3e192",
            "switch_base_va": "0x001A9A570",
            "switch_index_expression": "eventNum - 0x22",
            "event_num": 58,
            "index": 24,
            "entry_va": "0x001A9A5A0",
            "signed_halfword_offset": "0x0BF4",
            "branch_base_va": "0x00B0D37C",
            "handler_va": "0x00B1034C",
        },
        "static_behavior": {
            "cleanup": {
                "method": "person.clearrefriends",
                "list_offset": "0x148",
                "remove_if": ["referenced person is not live", "referenced person is self"],
                "iteration": "RemoveAt revisits the shifted entry at the same index; unlike clearenemy, this loop does not increment after removal.",
            },
            "selection": {
                "random_range": "UnityEngine.Random.Range(0.0f, refriends.Count - 0.01f)",
                "index_conversion": "FCVTZS truncation toward zero",
                "lookup": "Selected refriends ID resolves through the native person dictionary before root.checklive.",
            },
            "gates": {
                "reciprocal_friend": "Selected person's friends list must contain the expiring person's ID; otherwise the selected refriends entry is removed by index and the shared tail runs.",
                "age": "Selected person age must be at least 15.",
                "expiring_person_friend_list": "The native handler tests actor.friends.Contains(selectedIndex), where selectedIndex is the random list index held in W22. This exact operand is retained as a native quirk.",
                "live": "root.checklive(selectedPersonId) must pass.",
            },
            "effects": {
                "feel": "Selected person's feel at +0x138 is decremented by 5 via person.set_feel.",
                "personal_history_input": [0, 58, "selectedPersonId", "expiringPersonFami", "expiringPersonId"],
                "personal_history_writer": "person.addhistory replaces the leading zero with the native year and appends to the selected person's personal history.",
                "sect_history_payload": [58, "selectedPersonId", "expiringPersonFami", "expiringPersonId"],
                "sect_history_writer": "root.addhistorya",
            },
            "shared_tail": "The event-58 handler branches to the root.guestevent expiry tail at 0x00B11A8C after either a resolved effect or a known gate miss.",
        },
        "localized_resources": expected_resources,
        "prototype": {
            "implementation": "src/game.mjs advanceNativeGuestEvent58Expiry",
            "history_renderer": "Event-58 display formatter still requires an independently pinned infohistory.re/history.re mapping.",
        },
        "limitations": [
            "This is static shipped-artifact analysis; no controlled original-app event-58 replay or rendered-history comparison was performed.",
            "Unity global RNG state and per-save dictionary/list enumeration parity remain unverified.",
            "Event-58 personal/sect history formatter output order is not claimed by this expiry-handler analysis.",
        ],
        "disassembly": {
            "file": OUTPUT_DISASSEMBLY.relative_to(PROJECT).as_posix(),
            "sha256": sha256(OUTPUT_DISASSEMBLY),
            "ranges": [{"name": name, "start": start, "end_exclusive": end} for name, start, end in DISASSEMBLY_RANGES],
            "lldb_version": subprocess.run([shutil.which("lldb"), "--version"], check=True,
                                            capture_output=True, text=True).stdout.strip().splitlines()[0],
        },
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    OUTPUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "handler": report["dispatch"]["handler_va"],
                      "disassembly_sha256": report["disassembly"]["sha256"],
                      "report": OUTPUT_REPORT.relative_to(PROJECT).as_posix()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
