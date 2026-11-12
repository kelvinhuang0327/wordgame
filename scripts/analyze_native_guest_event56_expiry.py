#!/usr/bin/env python3
"""Pin event 56 expiry branches and the effects model to the shipped ARM64 binary."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
DISPATCH_EVIDENCE = PROJECT / "research/evidence/native-guest-event57-expiry-disassembly.txt"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-guest-event56-expiry-disassembly.txt"
OUTPUT = PROJECT / "research/evidence/native-guest-event56-expiry-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
}

DISASSEMBLY_RANGES = (
    ("event56-handler", "0x00b0fbd0", "0x00b0febc"),
    ("family-compensation-and-event172", "0x00b12510", "0x00b12758"),
    ("event56-history-and-shared-tail", "0x00b12cf0", "0x00b12e50"),
    ("person-clearenemy", "0x00b46958", "0x00b46b68"),
    ("person-setenemy", "0x00b4066c", "0x00b407fc"),
    ("person-set-atk", "0x00b40234", "0x00b40240"),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def capture_disassembly() -> str:
    lldb = shutil.which("lldb")
    require(lldb is not None, "lldb is required to capture the static ARM64 slices")
    commands = [f"target create '{UNITY}'"]
    commands.extend(f"disassemble -s {start} -e {end}" for _, start, end in DISASSEMBLY_RANGES)
    commands.append("quit")
    args = [lldb, "-b"]
    for command in commands:
        args.extend(["-o", command])
    result = subprocess.run(args, check=False, capture_output=True, text=True)
    require(result.returncode == 0, f"lldb failed ({result.returncode}): {result.stderr.strip()}")
    return result.stdout


def family_gate_accepts_compensation(fami: int) -> bool:
    subtracted = (fami - 7) & 0xFFFFFFFF
    carry, _ = divmod(subtracted + 3, 0x100000000)
    return carry == 1


def main() -> None:
    hashes = {str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): sha256(path)
              for path in EXPECTED_HASHES}
    expected = {str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path): value
                for path, value in EXPECTED_HASHES.items()}
    require(hashes == expected, f"hash-pinned inputs changed: {hashes}")

    dispatch_text = DISPATCH_EVIDENCE.read_text(encoding="utf-8")
    require("index `56 - 34 = 22`" in dispatch_text, "event-56 switch-table mapping changed")
    require("handler `0x00B0FBD0`" in dispatch_text, "event-56 handler address changed")
    dispatch_sha = sha256(DISPATCH_EVIDENCE)

    body = capture_disassembly()
    anchors = (
        r"0x0*b0fbd8\].*bl\s+0xb46958",
        r"0x0*b0fbf4\].*mov\s+w8, #0xd70a",
        r"0x0*b0fc1c\].*mov\s+w9, #0x7f800000",
        r"0x0*b0fcac\].*ldr\s+w8, \[x21, #0xd8\]",
        r"0x0*b0fd60\].*cmp\s+w8, #0x5",
        r"0x0*b0fd78\].*b\.pl\s+0xb0fce4",
        r"0x0*b0fde8\].*mov\s+w9, #0x89\s*; =137",
        r"0x0*b1251c\].*b\.lo\s+0xb12cf0",
        r"0x0*b12538\].*b\.pl\s+0xb12cf0",
        r"0x0*b1255c\].*ldrsw\s+x9, \[x19, #0xd8\]",
        r"0x0*b12680\].*mov\s+w9, #0xac\s*; =172",
        r"0x0*b12d30\].*mov\s+w9, #0x38\s*; =56",
        r"0x0*b12de0\].*bl\s+0xb40234",
        r"0x0*b12df0\].*bl\s+0xb4066c",
        r"0x0*b46a9c\].*cmp\s+w8, #0x1",
        r"0x0*b46ad4\].*ldr\s+x2, \[x25\]",
        r"0x0*b46b20\].*tbz\s+w0, #0x0, 0xb46a20",
        r"0x0*b407d8\].*bl\s+0xb29f14",
        r"0x0*b40234\].*str\s+w1, \[x0, #0xec\]",
    )
    for pattern in anchors:
        require(re.search(pattern, body, re.IGNORECASE) is not None,
                f"event-56 disassembly anchor changed or missing: {pattern}")

    eligible_families = [fami for fami in range(16) if family_gate_accepts_compensation(fami)]
    require(eligible_families == [4, 5, 6], f"decoded family-gate truth table changed: {eligible_families}")

    header = (
        "# Native guest event 56 expiry: pinned ARM64 static slices\n\n"
        f"UnityFramework SHA-256: `{hashes[str(UNITY)]}`\n"
        f"global-metadata.dat SHA-256: `{hashes[str(METADATA)]}`\n"
        f"Event-table evidence SHA-256: `{dispatch_sha}`\n"
        "Analysis: static LLDB disassembly only; the application was not launched.\n\n"
    )
    DISASSEMBLY_OUTPUT.write_text(header + body, encoding="utf-8")

    report = {
        "status": "PASS_HASH_PINNED_EVENT56_STATIC_EXPIRY_EFFECTS",
        "target_sha256": hashes[str(UNITY)],
        "metadata_sha256": hashes[str(METADATA)],
        "dispatch": {
            "evidence": str(DISPATCH_EVIDENCE.relative_to(PROJECT)),
            "evidence_sha256": dispatch_sha,
            "switch_index": 22,
            "event_num": 56,
            "handler": "0x00B0FBD0",
            "managed_method": {
                "name": "person.addday",
                "method_index": 31569,
                "declaring_type": "person",
                "declaring_type_index": 4158,
                "rea_metadata_evidence_id": "ev_98dc0ae100ef68758a93287c7f38b2b10066d18f19e461ee4cb7eba3e2f3e192",
                "rea_method_view_evidence_id": "ev_60f9fc82c1fd0ef64505457eb3efeec9755e6d6617a2755eed9b3da1ee5127c8",
            },
        },
        "static_behavior": {
            "clear_enemy": {
                "method": "person.clearenemy",
                "method_index": 31560,
                "enemy_list_offset": "0x150",
                "friend_list_offset": "0x140",
                "candidate_is_live_field_offset": "0x60",
                "remove_if": ["candidate is not live", "candidate id equals source id", "candidate has tag 19", "source friends contains candidate id"],
                "iteration": "The loop increments the forward index after RemoveAt, so the element shifted into the removed slot is skipped for that pass.",
            },
            "target_selection": {
                "enemy_list_offset": "0x150",
                "random_range": "[0, enemyCount - 0.01f]",
                "index_conversion": "FCVTZS truncation toward zero",
                "target_resolution": "root dictionary lookup, root.checklive, and target level <= source level + 1; failing a target gate enters the shared guest-event tail.",
            },
            "rescue": {
                "list": "selected target.refriends (+0x148)",
                "candidate_gate": "candidate family code at +0x94 equals 5",
                "draw": "UnityEngine.Random.value; strict value < 0.2",
                "source_id": "A passing family-5 candidate equal to the expiring source is skipped after consuming its draw.",
                "effects": "Writes event 137 history for the selected enemy and returns through the shared guest-event tail before attack or setenemy effects.",
            },
            "no_rescuer": {
                "compensation_family_codes": eligible_families,
                "compensation_gate": "For family codes 4, 5, or 6 only, draw Random.value and award compensation on strict value < 0.1. Codes below 4 and codes 7 or higher skip the draw and use event 56.",
                "amount": "trunc(Random.Range(0.8f, 1.2f) * trunc(lv_money[source.level] * 100))",
                "history": "Writes event 172 with the selected target id, source family/id, and scaled amount/overflow flag when compensation is awarded; otherwise writes event 56 with target id and source family/id.",
                "target_effect": "Sets the selected target atk field (+0xEC) to 1, then calls person.setenemy(source, targetId).",
                "setenemy_method_index": 31543,
            },
            "shared_tail": "The rescued and injured routes converge on the previously pinned root.guestevent expiry tail.",
        },
        "prototype_correction": {
            "file": "src/game.mjs",
            "field": "advanceNativeGuestEvent56Expiry compensation family gate",
            "before": "person.fami >= 4",
            "after": "person.fami >= 4 && person.fami <= 6",
        },
        "disassembly": {
            "file": str(DISASSEMBLY_OUTPUT.relative_to(PROJECT)),
            "sha256": sha256(DISASSEMBLY_OUTPUT),
            "ranges": [{"name": name, "start": start, "end_exclusive": end} for name, start, end in DISASSEMBLY_RANGES],
            "lldb_version": subprocess.run([shutil.which("lldb"), "--version"], check=True, capture_output=True, text=True).stdout.strip().splitlines()[0],
        },
        "binary_linking_limit": "REA IL2CPP metadata decoded the method table; linking method addresses through binary_path is unsupported for this Mach-O because its chained fixups are not decoded. LLDB static slices are used for native addresses.",
        "runtime_replay_performed": False,
        "remaining_unknowns": [
            "Unity global RNG state and cross-system call-order parity",
            "Per-save dictionary enumeration order versus the prototype array projection",
            "Controlled original-app input/output and rendered-history parity",
        ],
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
