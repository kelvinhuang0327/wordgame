#!/usr/bin/env python3
"""Hash-pin event 55's person.addday friend-selection branches."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
PERSON_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
OUTPUT = PROJECT / "research/evidence/native-guest-event55-expiry-analysis.json"

EXPECTED_HASHES = {
    UNITY: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    PERSON_ISIL: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    ROOT_ISIL: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
}

CHECKLIVE_ANCHORS = (
    "0x00B7288C LDRB W8, [X19 + 0x68]",
    "0x00B728A4 BL 0xB3F0C0",
    "0x00B728A8 LDRB W8, [X19 + 0x78]",
    "0x00B728B0 LDRB W8, [X19 + 0x60]",
    "0x00B728BC LDRB W8, [X19 + 0x136]",
    "0x00B728C4 LDRB W8, [X19 + 0x13C]",
    "0x00B728CC LDRB W8, [X19 + 0x158]",
)

ISIL_ANCHORS = (
    "0x00B0F8E8 MOV X0, X19",
    "0x00B0F8F0 BL 0xB46B6C",
    "0x00B0F904 B.LT 0xB0F93C",
    "0x00B0F928 BL 0xD028EC",
    "0x00B0F934 TBZ X8, 0x0, 0xB1193C",
    "0x00B0F948 FADD S0, S0, S1",
    "0x00B0F950 MOVK W8, 0xBC230000",
    "0x00B0F964 BL 0x16E6724",
    "0x00B0F968 FCVTZS W8, S0",
    "0x00B0F990 B.LT 0xB118F0",
    "0x00B0F994 LDR X0, [X25]",
    "0x00B0F9AC LDR X0, [X8 + 0x38]",
    "0x00B0F9C4 BL 0xCC1724",
    "0x00B0FA10 BL 0xCD65B0",
    "0x00B0FA20 BL 0x9465E4",
    "0x00B0FA40 LDR X21, [X8 + 0x30]",
    "0x00B0FA4C BL 0x946724",
    "0x00B0FA98 BL 0xB727B0",
    "0x00B0FAC4 BL 0xD028EC",
    "0x00B0FAD8 BL 0xB3EF28",
    "0x00B0FAE8 BL 0xB3EF28",
    "0x00B0FAF0 B.EQ 0xB0FA08",
    "0x00B0FB18 BL 0xD028EC",
    "0x00B0FB4C BL 0xD028EC",
    "0x00B0FB50 FMOV S8, 0.5",
    "0x00B0FB54 TBNZ X0, 0x0, 0xB0FBAC",
    "0x00B0FB88 BL 0xD028EC",
    "0x00B0FB90 MOVZ W8, 0xCCCD",
    "0x00B0FB94 MOVK W8, 0x3DCC0000",
    "0x00B0FB9C MOVZ W8, 0xD70A",
    "0x00B0FBA0 MOVK W8, 0x3C230000",
    "0x00B0FBA8 FCSEL S8, S1, S0, NE",
    "0x00B0FBB0 BL 0x16E6848",
    "0x00B0FBB4 FCMP S0, S8",
    "0x00B0FBB8 B.PL 0xB0FA08",
    "0x00B0FBC4 BL 0x946724",
    "0x00B0FBCC B 0xB118D0",
    "0x00B118CC MOVN W21, 0x0",
    "0x00B11990 ADDS W31, W21, 0x1",
    "0x00B11994 B.EQ 0xB11F44",
    "0x00B11F98 BL 0xB85B28",
    "Method: System.Int32 get_sex()",
    "0x00B3EF78 LDR W0, [X19 + 0x64]",
    "0x00B118FC ADD X2, X31, 0x10",
    "0x00B11900 MOV X1, X20",
    "0x00B1193C CBZ X0, 0xB22CA0",
    "0x00B11950 MOVZ W1, 0x0",
    "0x00B11988 CMP W0, 0x0",
    "0x00B119A4 MOV X0, X19",
    "0x00B119B0 BL 0xB402EC",
    "0x00B119F4 MOVZ X0, 0x0",
    "0x00B11D30 MOVZ X0, 0x0",
    "0x00B11D60 LDR W22, [X19 + 0xD8]",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def label(path: Path) -> str:
    return str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    hashes = {label(path): sha256(path) for path in EXPECTED_HASHES}
    expected = {label(path): value for path, value in EXPECTED_HASHES.items()}
    require(hashes == expected, f"hash-pinned inputs changed: {hashes}")

    isil = PERSON_ISIL.read_text(encoding="utf-8")
    for anchor in ISIL_ANCHORS:
        require(anchor in isil, f"event-55 IL anchor changed or missing: {anchor}")
    root_isil = ROOT_ISIL.read_text(encoding="utf-8")
    for anchor in CHECKLIVE_ANCHORS:
        require(anchor in root_isil, f"root.checklive field-order anchor changed or missing: {anchor}")

    report = {
        "status": "PASS_HASH_PINNED_EVENT55_FRIEND_AND_PERSONS0_CANDIDATE_SEARCH",
        "target_sha256": hashes[label(UNITY)],
        "metadata_sha256": hashes[label(METADATA)],
        "person_isil_sha256": hashes[label(PERSON_ISIL)],
        "root_isil_sha256": hashes[label(ROOT_ISIL)],
        "handler": {
            "method": "person.addday",
            "entry_block": "0x00B0F8E8",
            "clearfriends_call": "0x00B46B6C",
            "control_flow": [
                "friend count < 1 branches to the fallback candidate-search block before tag 13 is checked",
                "with existing friends and no tag 13, item index 0 is selected directly",
                "with tag 13, Unity Random.Range receives [0, friendCount + 1.0f - 0.01f]; FCVTZS truncates the result",
                "selected index < friendCount reads that friend; selected index >= friendCount enters a separate candidate enumeration at 0x00B0F994",
                "the selected friend is checked live; a live non-self candidate enters person.setfriends at 0x00B119A4",
                "the shared path applies the reciprocal-friend roll, the 0.01 replacement route, and equipment-level selection",
            ],
            "selection_constant": {
                "friend_count_increment": 1.0,
                "float_adjustment": -0.01,
                "conversion": "FCVTZS (truncate toward zero)",
            },
            "candidate_search": {
                "collection": "dns.persons0 (static offset 0x38), enumerated with Dictionary<Int32, person>.GetEnumerator/MoveNext; keys resolve through dns.persons (static offset 0x30)",
                "cross_analysis": "research/evidence/native-legacy-creation-analysis.json maps both dns dictionaries and these generic enumerator/get_Item calls; person.get_sex at 0x00B3EF28 returns the +0x64 sex field at 0x00B3EF78",
                "enumeration_calls": {
                    "get_enumerator": "0x00CC1724",
                    "move_next": "0x00CD65B0",
                    "current": "0x009465E4",
                    "key": "0x00946724",
                    "persons_get_item": "0x00CC027C",
                },
                "filters_in_order": [
                    "root.checklive(candidateId) must pass",
                    "source.refriends must not contain candidateId",
                    "candidate.get_sex() must differ from source.get_sex()",
                    "source.friends must not contain candidateId",
                ],
                "root_checklive_field_order": [
                    "read _fly (+0x68); if true call person.set_live(false) and return ineligible",
                    "read ispet (+0x78); if true return ineligible",
                    "read _live (+0x60); require true",
                    "read _leave (+0x136); require false",
                    "read onevent (+0x13C); require false",
                    "read _guest (+0x158); require false",
                ],
                "acceptance": {
                    "tag_0": 0.5,
                    "otherwise_tag_9": 0.01,
                    "otherwise": 0.1,
                    "tag_0_precedence": True,
                    "rng": "UnityEngine.Random.value",
                    "comparison": "strict roll < threshold; roll >= threshold advances to the next dictionary entry",
                    "first_accepted_candidate": "selected and joined to the shared gift path",
                },
                "exhaustion": "Enumeration exhaustion initializes candidate ID to -1 at 0x00B118CC; the -1 gate reaches 0x00B11F44, resolves the source through dns.persons, then calls root.guestevent at 0x00B11F98.",
                "ordering_limit": "The native order is Dictionary entry-slot enumeration. The prototype consumes the supplied persons0 array order; current xun integration provides an xun-start live-eligible projection, and per-save slot-order parity is not established.",
            },
        },
        "prototype_coverage": {
            "modeled": [
                "tag-13 random selection of an existing cleaned friend",
                "non-tag-13 first-friend route",
                "empty-friend and tag-13 extra-index persons0 scanning with live/refriends/opposite-sex/friends filters and tag-dependent strict acceptance rolls",
                "candidate lifecycle reads follow root.checklive's ordered short-circuit prefix, including its flying-person set_live(false) side effect",
                "candidate-scan exhaustion and the source guestevent follow-up when its inputs are known",
                "shared live-check, relationship, equipment gift, and event-55 history path when required state is known",
            ],
            "explicit_unknowns": [
                "per-save dns.persons0 dictionary slot order versus the supplied xun-start array order",
                "Unity global RNG state and cross-system call-order parity",
                "controlled original-app input/output and rendered-history comparison",
            ],
        },
        "runtime_replay_performed": False,
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
