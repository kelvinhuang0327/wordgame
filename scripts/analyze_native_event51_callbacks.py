#!/usr/bin/env python3
"""Pin the person.adday event51 producer, root.dayevent prompt, and callbacks."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from extract_static_game_data import file_offset_for_va, macho_segments

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
RESOURCES = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event51-callback-analysis.json"
TOKEN_RESOLUTION = PROJECT / "research/evidence/native-history-token-resolution-analysis.json"
EXPECTED_TOKEN_RESOLUTION_SHA256 = "3492368dbd67c24f7a0907f722e61fe5591fcd176e3ca24c20769d56cf3804b2"

EXPECTED_HASHES = {
    "unityframework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "metadata": "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
}

WORDS = {
    0x00B1580C: 0xB0009AA8, 0x00B15810: 0x913DA108, 0x00B15814: 0xF9400102,
    0x00B15820: 0x97F8C367, 0x00B1583C: 0x97F8C360, 0x00B15858: 0x97F8C359,
    0x00B1586C: 0x94030025,
    0x00B9381C: 0xF9401100, 0x00B93820: 0xF00096A8, 0x00B93824: 0x913DA108,
    0x00B93828: 0xF9400101, 0x00B93830: 0x9409B32D, 0x00B93838: 0xF9406A60,
    0x00B9383C: 0x340014A8, 0x00B93868: 0xF9401500, 0x00B938A4: 0xF9401900,
    0x00B93A64: 0x52800689, 0x00B93A74: 0xB94047E9, 0x00B93A84: 0xB94043E8,
    0x00B93AA8: 0x528006A9, 0x00B93AB8: 0xB94047E9, 0x00B93AC8: 0xB94043E8,
    0x00B93D4C: 0x94010824, 0x00B93D60: 0x9405C2F6,
    0x00BD65DC: 0x7100D13F, 0x00BD65E0: 0x5400A5A0,
    0x00BD65E4: 0x7100D53F, 0x00BD65E8: 0x5400D320,
    0x00BD7B78: 0x97FD9D52, 0x00BD7BCC: 0x97FDD0BF,
    0x00BD7C10: 0x97FDC26D, 0x00BD7C1C: 0x97FE6BD5,
    0x00BD80F0: 0x942C39D6, 0x00BD8208: 0xB200E7E8, 0x00BD820C: 0xF2E7FA68,
    0x00BD8210: 0x9E670101, 0x00BD8214: 0x1E612000, 0x00BD8218: 0x54003065,
    0x00BD82B0: 0x97FD9B84, 0x00BD82F8: 0x97FD9FED, 0x00BD8334: 0x5295C288,
    0x00BD8370: 0x97FD9C2D, 0x00BD882C: 0xB200E7E9, 0x00BD8830: 0xF2E7FC69,
    0x00BD8834: 0x9E670121, 0x00BD8838: 0x1E612000, 0x00BD883C: 0x5400AAE5,
    0x00BD88CC: 0x97FD99FD, 0x00BD8914: 0x97FD9AC4, 0x00BD895C: 0x97FD9E54,
    0x00BD89A4: 0x97FD9AA4, 0x00BD89E0: 0x97FEB452, 0x00BD89EC: 0x97FE6861,
    0x00BD9D98: 0x35000068, 0x00BD9DE4: 0x97FD94B7, 0x00BD9E2C: 0x97FD9920,
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def decode_slot(binary: bytes, metadata: bytes, segments, adrp_pc: int, add_pc: int) -> dict:
    adrp = read_word(binary, segments, adrp_pc)
    add = read_word(binary, segments, add_pc)
    if adrp & 0x9F000000 != 0x90000000:
        raise ValueError(f"expected ADRP at {adrp_pc:#x}: {adrp:#010x}")
    reg = adrp & 31
    if add & 0xFFC00000 != 0x91000000 or (add & 31) != reg or ((add >> 5) & 31) != reg:
        raise ValueError(f"expected ADD X{reg}, X{reg}, imm at {add_pc:#x}: {add:#010x}")
    immediate = (((adrp >> 5) & 0x7FFFF) << 2) | ((adrp >> 29) & 3)
    if immediate & (1 << 20):
        immediate -= 1 << 21
    page = (adrp_pc & ~0xFFF) + (immediate << 12)
    slot = page + (((add >> 10) & 0xFFF) << (12 if (add >> 22) & 1 else 0))
    encoded = struct.unpack_from("<Q", binary, file_offset_for_va(segments, slot, 8))[0]
    kind = (encoded & 0xE0000000) >> 29
    index = (encoded & 0x1FFFFFFF) >> 1
    if kind != 5:
        raise ValueError(f"expected StringLiteral usage at {slot:#x}, got kind {kind}")
    table, _ = struct.unpack_from("<II", metadata, 8)
    data, _ = struct.unpack_from("<II", metadata, 16)
    length, data_index = struct.unpack_from("<II", metadata, table + index * 8)
    value = metadata[data + data_index:data + data_index + length].decode("utf-8")
    return {"slot": slot, "encoded": encoded, "index": index, "text": value}


def main() -> None:
    inputs = {
        "unityframework": UNITY.read_bytes(), "metadata": METADATA.read_bytes(),
        "person.txt": PERSON_DUMP.read_bytes(), "root.txt": ROOT_DUMP.read_bytes(),
        "resources": RESOURCES.read_bytes(),
    }
    hashes = {name: sha(data) for name, data in inputs.items()}
    if hashes != EXPECTED_HASHES:
        raise ValueError(f"hash-pinned source changed: {hashes}")
    binary = inputs["unityframework"]
    segments = macho_segments(binary)
    observed = {hex(address): read_word(binary, segments, address) for address in WORDS}
    if observed != {hex(address): value for address, value in WORDS.items()}:
        changed = {key: (hex(WORDS[int(key, 16)]), hex(value)) for key, value in observed.items()
                   if value != WORDS[int(key, 16)]}
        raise ValueError(f"ARM64 anchors changed: {changed}")

    producer = decode_slot(binary, inputs["metadata"], segments, 0x00B1580C, 0x00B15810)
    consumer = decode_slot(binary, inputs["metadata"], segments, 0x00B93820, 0x00B93824)
    if producer["text"] != "event51" or consumer != producer:
        raise ValueError(f"event51 producer/consumer mismatch: producer={producer}, consumer={consumer}")

    resources = json.loads(inputs["resources"].decode("utf-8"))
    prompt_resources = {key: resources.get(key) for key in ("eventt510", "eventt511", "eventt512")}
    expected_prompt_resources = {
        "eventt510": "名叫",
        "eventt511": "的年輕人聲稱自己曾受",
        "eventt512": "的恩惠，希望拜入他的門下，是否同意呢",
    }
    if prompt_resources != expected_prompt_resources:
        raise ValueError(f"event51 prompt resources changed: {prompt_resources}")

    token_resolution_bytes = TOKEN_RESOLUTION.read_bytes()
    token_resolution_sha256 = sha(token_resolution_bytes)
    if token_resolution_sha256 != EXPECTED_TOKEN_RESOLUTION_SHA256:
        raise ValueError(f"native person-token evidence changed: {token_resolution_sha256}")
    token_resolution = json.loads(token_resolution_bytes)
    if token_resolution.get("status") != "PASS_HASH_PINNED_NATIVE_HISTORY_INFO_NAME_BOOK_AND_LEGACY_TOKEN_RESOLUTION":
        raise ValueError("native person-token evidence no longer has its hash-pinned passing status")
    resolvers = token_resolution.get("token_resolvers", {})
    info_behavior = resolvers.get("info", {}).get("behavior", [])
    name_behavior = resolvers.get("name", {}).get("behavior", [])
    if not all(any(fragment in behavior for behavior in info_behavior) for fragment in (
        "Reads person.namel", "does not call root.censor", "String.Empty fallback"
    )) or not all(any(fragment in behavior for behavior in name_behavior) for fragment in (
        "Reads person.namel", "root.censor", "person.get_onstar", "native star literal"
    )):
        raise ValueError("native info/name token semantics no longer match the event51 prompt inputs")

    # The .3 and .6 IEEE-754 binary64 thresholds are assembled from the
    # anchored ORR/MOVK words immediately before their FCMP instructions.
    threshold_03 = struct.unpack("<d", bytes.fromhex("333333333333d33f"))[0]
    threshold_06 = struct.unpack("<d", bytes.fromhex("333333333333e33f"))[0]
    if (threshold_03, threshold_06) != (0.3, 0.6):
        raise ValueError("event53 decline thresholds changed")

    report = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_EVENT51_TO_52_53_FLOW",
        "target": {
            "application": "/Applications/建立门派.app",
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "architecture": "arm64",
            "unityframework_sha256": hashes["unityframework"],
        },
        "source_hashes": hashes,
        "producer": {
            "method": "person.adday()",
            "branch": "Random.value < 0.5 at 0x00B157D8",
            "queue_method": "root.addevent(String[]) at 0x00B1586C",
            "payload": ["event51", "callerPersonId.ToString()", "createdPersonId.ToString()"],
            "literal": {**producer, "slot": hex(producer["slot"]), "encoded": hex(producer["encoded"])},
            "person_adday_and_root_addevent_evidence": {
                "root_add_event_list_field": "root.events at +0xD0",
                "append_path": "root.addevent -> List<String[]>.Add",
                "source_hashes": {"person.txt": hashes["person.txt"], "root.txt": hashes["root.txt"]},
            },
        },
        "consumer": {
            "method": "root.dayevent()",
            "entry": "0x00B93298",
            "queue_head": "root.events[0]",
            "key_comparison": {
                "entry_string_load": "0x00B9381C",
                "event51_string_slot": hex(consumer["slot"]),
                "string_equals_call": "0x00B93830",
                "matched_branch": "event51 path reaches prompt construction; mismatch goes to 0x00B93AD0",
            },
            "payload_roles": {
                "slot_0": "event51",
                "slot_1": "person.adday caller ID (the person who received/helped the newcomer)",
                "slot_2": "created person ID (the young person asking to join)",
            },
            "prompt_array": [
                prompt_resources["eventt510"],
                "resource key info + createdPersonId",
                prompt_resources["eventt511"],
                "resource key name + callerPersonId",
                prompt_resources["eventt512"],
            ],
            "dynamic_person_tokens": {
                "newcomer": {
                    "token_format": "info{createdPersonId}",
                    "resolver_evidence": "root.showtextwithbt info resolver reads namel + namef; no censor/onstar; missing IDs resolve to String.Empty",
                    "display_index": 1,
                },
                "benefactor": {
                    "token_format": "name{callerPersonId}",
                    "resolver_evidence": "root.showtextwithbt name resolver reads namel + namef, calls root.censor and appends ★ when get_onstar is true",
                    "display_index": 3,
                },
                "evidence": {
                    "path": str(TOKEN_RESOLUTION.relative_to(PROJECT)),
                    "sha256": token_resolution_sha256,
                },
            },
            "callbacks": {
                "yes": {"payload": [52, "callerPersonId", "createdPersonId"], "array_id_write": "0x00B93A64"},
                "no": {"payload": [53, "callerPersonId", "createdPersonId"], "array_id_write": "0x00B93AA8"},
                "handler": "root.doevent(Int32[]) via showaskwhitname at 0x00B93D4C",
                "queue_lifecycle": "root.dayevent removes events[0] immediately after opening the prompt at 0x00B93D60; callback arrays are passed separately",
            },
        },
        "event52_accept": {
            "known_effects": [
                "clear onevent on caller and created person",
                "set created person live=true",
                "set created person masterId=callerId",
                "call person.itemtohome on the created person",
                "call root.addhistorya with the original event52 payload",
            ],
            "call_sites": {
                "set_live": "0x00BD7B78 -> 0x00B3F0C0",
                "setmaster": "0x00BD7BCC -> 0x00B4BEC8",
                "itemtohome": "0x00BD7C10 -> 0x00B485C4",
                "addhistorya": "0x00BD7C1C -> 0x00B72B70",
            },
            "additional_personal_history_tail": "event52 continues with additional history writes after root.addhistorya; their UI rendering is not included in this report",
        },
        "event53_decline": {
            "known_effects": [
                "clear onevent on caller and created person",
                "consume one Random.value and compare it with 0.3 and 0.6",
                "for Random.value < 0.3, set created person live=true, guest=true, family=truncate(Random.Range(4.0, 6.99)), add tag 15, call root.guestevent, and add event53 history",
                "for 0.3 <= Random.value < 0.6, set created person live=true, family=7, guest=true, add tag 15, call root.guestevent, and add event53 history",
                "for Random.value >= 0.6, set created person live=false and guest=true, then add event53 history",
            ],
            "thresholds": {"first": 0.3, "second": 0.6, "representation": "binary64 comparisons after Unity Random.value"},
            "call_sites": {
                "random_value": "0x00BD80F0 -> UnityEngine.Random.value",
                "first_compare_and_guest_branch": ["0x00BD8214", "0x00BD8218"],
                "second_compare_and_departure_branch": ["0x00BD8838", "0x00BD883C"],
                "live_true": "0x00BD82B0 -> 0x00B3F0C0",
                "guest_true": "0x00BD82F8 -> 0x00B402AC",
                "family_random": "0x00BD8334 -> UnityEngine.Random.Range(4.0, 6.99); truncate then 0x00BD8370 person.set_fami",
                "family_seven": "0x00BD8914 -> person.set_fami",
                "tag_15": "0x00BD89A4 -> person.addtag",
                "guestevent": "0x00BD89E0 -> root.guestevent",
                "live_false": "0x00BD9DE4 -> person.set_live",
                "guest_true_on_departure": "0x00BD9E2C -> person.set_guest",
                "addhistorya_guest_paths": "0x00BD89EC -> root.addhistorya",
                "addhistorya_live_false_path": "0x00BD9E38 -> root.addhistorya",
            },
            "native_leave_flag": "No set_leave call is present in the mapped event53 paths; the >=0.6 path writes live=false and guest=true.",
        },
        "limitations": [
            "The prototype maps the event51 info token to a clickable local person-details link that pauses and can resume the prompt; native clickable styling and profile-view parity have not been compared.",
            "Unity Random stream parity, additional personal-history formatting, older root.events ordering, and controlled original-app interaction remain unverified.",
            "The separate root.dayevent event71 key builds event71/event72 callbacks and remains outside the person.adday event51 route.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "output": str(OUTPUT.relative_to(PROJECT)),
                      "event51_slot": hex(producer["slot"]), "prompt_keys": len(report["consumer"]["prompt_array"]),
                      "callback_ids": [52, 53], "decline_thresholds": [threshold_03, threshold_06]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
