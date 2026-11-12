#!/usr/bin/env python3
"""Pin the native event81/event113 relationship prompt and response routes."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_calendar import decode_global_string  # noqa: E402
from decode_native_checkprot import resolve_method_ref  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    branch_target,
    file_offset_for_va,
    macho_segments,
    sha256,
)

ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
ROOT_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
LOADGAME_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt"
ISIL_DUMP_ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump"
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
EQUIP_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/equip.txt"
RANDOM_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
DNS_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYLIST_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mylist`1.cs"
DICTIONARY_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
LIST_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
LIST_ENUMERATOR_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1_NestedType_Enumerator.txt"
LOCALIZATION = PROJECT / "research/private/samples/resources.assets-40-af.json"
OUTPUT = PROJECT / "research/evidence/native-event81-113-prompt-analysis.json"
AUTO_RECRUITMENT_REPORT = PROJECT / "research/evidence/native-autorecruitment-analysis.json"
EXPECTED_ROOT_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_ROOT_FIELDS_SHA256 = "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15"
EXPECTED_PERSON_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
EXPECTED_LOADGAME_SHA256 = "be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292"
EXPECTED_DNS_DUMP_SHA256 = "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28"
EXPECTED_EQUIP_DUMP_SHA256 = "10a36808fc505cfc6f233fd7ad8f7ebb9ee1ceef9c21a2b0bacff30a21c81f75"
EXPECTED_RANDOM_DUMP_SHA256 = "31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b"
EXPECTED_PERSON_FIELDS_SHA256 = "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7"
EXPECTED_DNS_FIELDS_SHA256 = "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701"
EXPECTED_MYLIST_FIELDS_SHA256 = "384e1e48a2f9a05b1b085a9c5d6f58c21685bc0839331dffa088c4db05baabb5"
EXPECTED_DICTIONARY_SHA256 = "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb"
EXPECTED_LIST_SHA256 = "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d"
EXPECTED_LIST_ENUMERATOR_SHA256 = "4463713f9c683e622bf256d4dff5eb7c2bee44e49c3ae9853938c53efbda2303"
EXPECTED_LOCALIZATION_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"


def method_body(text: str, signature: str) -> str:
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == f"Method: {signature}"), None)
    if start is None:
        raise ValueError(f"Missing Cpp2IL method: {signature}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return "\n".join(lines[start:end])


def instruction(body: str, address: int) -> str:
    needle = f"0x{address:08X} "
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith(needle):
            return stripped[len(needle):]
    raise ValueError(f"Missing instruction at {needle.strip()}")


def require_instruction(body: str, address: int, expected: str) -> str:
    observed = instruction(body, address)
    if observed != expected:
        raise ValueError(f"Instruction changed at 0x{address:08X}: {observed!r} != {expected!r}")
    return observed


def read_c_string(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> str:
    offset = file_offset_for_va(segments, address)
    end = binary.find(b"\0", offset, min(len(binary), offset + 256))
    if end < 0:
        raise ValueError(f"Missing terminated C string at {address:#x}")
    return binary[offset:end].decode("ascii")


def source_function_slice(source: str, name: str) -> str:
    matches = list(re.finditer(r"^(?:export\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(", source, re.M))
    for index, match in enumerate(matches):
        if match.group(1) == name:
            end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
            return source[match.start():end]
    raise ValueError(f"Missing local creator helper: {name}")


def direct_unity_random_calls(body: str) -> list[dict[str, str]]:
    targets = {
        0x016E6724: "UnityEngine.Random.Range(float, float)",
        0x016E6780: "UnityEngine.Random.Range(int, int)",
        0x016E6848: "UnityEngine.Random.value",
    }
    calls = []
    for line in body.splitlines():
        stripped = line.strip()
        match = re.match(r"0x([0-9A-Fa-f]{8}) BL 0x([0-9A-Fa-f]+)$", stripped)
        if match and int(match.group(2), 16) in targets:
            calls.append({
                "address": f"0x{int(match.group(1), 16):08X}",
                "target": f"0x{int(match.group(2), 16):08X}",
                "api": targets[int(match.group(2), 16)],
                "instruction": stripped,
            })
    return calls


def direct_savenewface_census(dump_root: Path) -> list[dict[str, str]]:
    census = []
    for path in sorted(dump_root.rglob("*.txt")):
        method = ""
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("Method: "):
                method = line.removeprefix("Method: ").strip()
            match = re.match(r"\s*0x([0-9A-Fa-f]{8}) BL 0xB61CF4$", line)
            if match:
                census.append({
                    "dump": path.relative_to(PROJECT).as_posix(),
                    "method": method,
                    "callsite": f"0x{int(match.group(1), 16):08X}",
                })
    return sorted(census, key=lambda site: (site["dump"], site["method"], site["callsite"]))


def instruction_word(binary: bytes, segments: list[tuple[int, int, int, str]], address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_raw = ROOT_DUMP.read_bytes()
    root_fields_raw = ROOT_FIELDS.read_bytes()
    person_raw = PERSON_DUMP.read_bytes()
    loadgame_raw = LOADGAME_DUMP.read_bytes()
    dns_raw = DNS_DUMP.read_bytes()
    equip_raw = EQUIP_DUMP.read_bytes()
    random_raw = RANDOM_DUMP.read_bytes()
    person_fields_raw = PERSON_FIELDS.read_bytes()
    dns_fields_raw = DNS_FIELDS.read_bytes()
    mylist_fields_raw = MYLIST_FIELDS.read_bytes()
    dictionary_raw = DICTIONARY_DUMP.read_bytes()
    list_raw = LIST_DUMP.read_bytes()
    list_enumerator_raw = LIST_ENUMERATOR_DUMP.read_bytes()
    localization_raw = LOCALIZATION.read_bytes()
    hashes = {
        "unityframework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil": hashlib.sha256(root_raw).hexdigest(),
        "root_fields_cs": hashlib.sha256(root_fields_raw).hexdigest(),
        "person_isil": hashlib.sha256(person_raw).hexdigest(),
        "loadgame_isil": hashlib.sha256(loadgame_raw).hexdigest(),
        "dns_isil": hashlib.sha256(dns_raw).hexdigest(),
        "equip_isil": hashlib.sha256(equip_raw).hexdigest(),
        "unity_random_isil": hashlib.sha256(random_raw).hexdigest(),
        "person_fields_cs": hashlib.sha256(person_fields_raw).hexdigest(),
        "dns_fields_cs": hashlib.sha256(dns_fields_raw).hexdigest(),
        "mylist_fields_cs": hashlib.sha256(mylist_fields_raw).hexdigest(),
        "dictionary_isil": hashlib.sha256(dictionary_raw).hexdigest(),
        "list_isil": hashlib.sha256(list_raw).hexdigest(),
        "list_enumerator_isil": hashlib.sha256(list_enumerator_raw).hexdigest(),
        "localization_sample": hashlib.sha256(localization_raw).hexdigest(),
    }
    expected = {
        "unityframework": EXPECTED_UNITY_SHA256,
        "global_metadata": EXPECTED_METADATA_SHA256,
        "root_isil": EXPECTED_ROOT_SHA256,
        "root_fields_cs": EXPECTED_ROOT_FIELDS_SHA256,
        "person_isil": EXPECTED_PERSON_SHA256,
        "loadgame_isil": EXPECTED_LOADGAME_SHA256,
        "dns_isil": EXPECTED_DNS_DUMP_SHA256,
        "equip_isil": EXPECTED_EQUIP_DUMP_SHA256,
        "unity_random_isil": EXPECTED_RANDOM_DUMP_SHA256,
        "person_fields_cs": EXPECTED_PERSON_FIELDS_SHA256,
        "dns_fields_cs": EXPECTED_DNS_FIELDS_SHA256,
        "mylist_fields_cs": EXPECTED_MYLIST_FIELDS_SHA256,
        "dictionary_isil": EXPECTED_DICTIONARY_SHA256,
        "list_isil": EXPECTED_LIST_SHA256,
        "list_enumerator_isil": EXPECTED_LIST_ENUMERATOR_SHA256,
        "localization_sample": EXPECTED_LOCALIZATION_SHA256,
    }
    if hashes != expected:
        raise ValueError(f"Pinned source hashes changed: {hashes}")

    auto_recruitment_report = json.loads(AUTO_RECRUITMENT_REPORT.read_text(encoding="utf-8"))
    if auto_recruitment_report.get("target", {}).get("unityframework_sha256") != hashes["unityframework"]:
        raise ValueError("event81 producer selection evidence belongs to a different UnityFramework build")
    try:
        event81_candidate_search = auto_recruitment_report[
            "event164_interaction"
        ]["consumer"]["additional_direct_producer_payloads"]["event81"]["candidate_search"]
    except (KeyError, TypeError) as error:
        raise ValueError("event81 candidate-search evidence is missing") from error
    if not isinstance(event81_candidate_search.get("generated_person_branch"), dict) \
            or not isinstance(event81_candidate_search.get("event81_append_gate"), dict):
        raise ValueError("event81 producer selector or append-gate evidence is missing")

    game_source = (PROJECT / "src/game.mjs").read_text(encoding="utf-8")
    event81_runtime_markers = [
        "function createNativeEvent81GeneratedGuest",
        "generated-guest-event34-pending",
        "creatorCallSite: '0x00B18938'",
        "guestRouteCallSite: '0x00B20FCC'",
        "const nativeEvent81GeneratedGuests = [];",
        "game, person, nativePersons0, rng, nativeAddayCreatedPeople",
        "if (source.guest === candidate.guest)",
        "const joiningGuest = source.guest ? source : candidate;",
        "const payload = [35, resident.id, joiningGuest.id];",
    ]
    missing_runtime_markers = [marker for marker in event81_runtime_markers if marker not in game_source]
    if missing_runtime_markers:
        raise ValueError(f"event81 generated-guest route is not integrated: {missing_runtime_markers}")
    if "if (founderAppearance) founder.nativeFaceSaveQueued = true;" not in game_source:
        raise ValueError("fresh-start founder face is not marked for persistence")
    face_queue_route_checks = {
        "createNativeAddayGuestFromRolls": "nativeFaceSaveQueued: true",
        "advanceNativeLeaveEvent": "child.nativeFaceSaveQueued = true;",
        "createNativeAutoRecruitment": "nativeFaceSaveQueued: true",
        "createNativeAddayFallbackGuest": "nativeFaceSaveQueued: true",
        "createNativeEvent81GeneratedGuest": "nativeFaceSaveQueued: true",
    }
    missing_face_queue_routes = [
        helper for helper, marker in face_queue_route_checks.items()
        if marker not in source_function_slice(game_source, helper)
    ]
    adday_guest_wrapper = source_function_slice(game_source, "createNativeAddayGuest")
    if "return createNativeAddayGuestFromRolls(" not in adday_guest_wrapper:
        missing_face_queue_routes.append("createNativeAddayGuest -> createNativeAddayGuestFromRolls")
    if missing_face_queue_routes:
        raise ValueError(f"verified savenewface creator routes are not marked for face persistence: {missing_face_queue_routes}")
    partner_child_source = source_function_slice(game_source, "createNativeAddayPartnerChild")
    pet_creator_source = source_function_slice(game_source, "createNativeAddayPet")
    season_source = source_function_slice(game_source, "advanceSeason")
    if ("generateNativeBeanFace(" not in partner_child_source
            or "enqueueNativePersonFaceSave(game, child);" not in partner_child_source
            or "createNativeAddayPartnerChild(" not in season_source):
        raise ValueError("known-input adday beanface creator is not wired into the xun flow and face queue")
    if ("finalizeNativeAddayPetAppearance(baseAppearance, faceTagValue)" not in pet_creator_source
            or "enqueueNativePersonFaceSave(game, person);" not in pet_creator_source
            or "createNativeAddayPet(game, person, rng, nativeAddayCreatedPeople)" not in season_source):
        raise ValueError("known-input adday pet appearance route is not wired into the xun flow and face queue")
    championship_candidate_source = source_function_slice(game_source, "createNativeChampionshipCandidate")
    championship_decision_source = source_function_slice(game_source, "resolveNativeChampionshipDecision")
    if "nativeFaceSaveQueued: true" in championship_candidate_source:
        raise ValueError("championship candidate must not queue its face before dischampion is confirmed")
    if "enqueueNativePersonFaceSave(game, candidate);" not in championship_decision_source \
            or "event.faceSaveQueueCoverage = 'verified-root-dischampion-savenewface-callsite';" not in championship_decision_source:
        raise ValueError("championship dischampion confirmation must queue the candidate face")

    root = root_raw.decode("utf-8")
    dns_dump = dns_raw.decode("utf-8")
    equip_dump = equip_raw.decode("utf-8")
    random_dump = random_raw.decode("utf-8")
    native_save_import_source = (PROJECT / "src/native-save-import.mjs").read_text(encoding="utf-8")
    if "nativeFaceSaveQueued: true" not in native_save_import_source:
        raise ValueError("native import does not preserve valid loaded savenewface vectors")
    for native_error_name in ("NullReferenceException", "IndexOutOfRangeException"):
        if f"error.name = '{native_error_name}'" not in native_save_import_source:
            raise ValueError(f"native import no longer maps the {native_error_name} persons_face failure")
    body = method_body(root, "System.Void dayevent()")
    root_disstartgame_body = method_body(root, "System.Void disstartgame()")
    root_championship_body = method_body(root, "System.Void showchampion1()")
    root_dischampion_body = method_body(root, "System.Void dischampion()")
    root_creator_body = method_body(root, "person creatperson(System.Int32 type, System.Int32 level)")
    root_creatname_body = method_body(root, "System.Void creatname(person p0, System.Int32 type)")
    root_beauty_body = method_body(root, "System.Int32[] beauty(System.Int32[] p0face)")
    root_save_new_face_body = method_body(root, "System.Void savenewface(System.Int32[] face)")
    root_guestevent_body = method_body(root, "System.Void guestevent(person p0)")
    root_createquip_body = method_body(root, "equip createquip(System.Int32 lv, System.Int32 maker, System.Int32 type0 = -1)")
    dictionary_get_item_body = method_body(dictionary_raw.decode("utf-8"), "TValue get_Item(TKey key)")
    person_body = method_body(person_raw.decode("utf-8"), "System.Void addday()")
    person_leave_event_body = method_body(person_raw.decode("utf-8"), "System.Void leaveevent()")
    loadgame_body = method_body(loadgame_raw.decode("utf-8"), "System.Boolean MoveNext()")
    list_enumerator_body = method_body(list_enumerator_raw.decode("utf-8"), "System.Boolean MoveNext()")
    dictionary_set_item_body = method_body(dictionary_raw.decode("utf-8"), "System.Void set_Item(TKey key, TValue value)")
    root_qsavegame_body = method_body(root, "System.Boolean qsavegame()")
    dns_fields_text = dns_fields_raw.decode("utf-8")
    root_fields_text = root_fields_raw.decode("utf-8")
    if "public List<String[]> events; //Field offset: 0xD0" not in root_fields_text:
        raise ValueError("root.events field type or offset changed")
    for field in (
        "root root0; //Field offset: 0x28",
        "Dictionary<Int32, Int32[]> personsface; //Field offset: 0x40",
        "mylist<String> saveface; //Field offset: 0xA8",
    ):
        if field not in dns_fields_text:
            raise ValueError(f"Pinned dns field layout changed: missing {field!r}")
    face_queue_creator_routes = [
        {"replica_helper": "createNativeAutoRecruitment", "native_method": "person.addday()", "creator_callsite": "0x00B13844", "saveface_callsite": "0x00B13894"},
        {"replica_helper": "createNativeAddayFallbackGuest", "native_method": "person.addday()", "creator_callsite": "0x00B14344", "saveface_callsite": "0x00B14394"},
        {"replica_helper": "createNativeEvent71Child", "native_method": "person.leaveevent()", "creator_callsite": "0x00B47248", "saveface_callsite": "0x00B47524"},
        {"replica_helper": "createNativeEvent81GeneratedGuest", "native_method": "person.addday()", "creator_callsite": "0x00B18938", "saveface_callsite": "0x00B18988"},
        {"replica_helper": "createNativeAddayGuest", "native_method": "person.addday()", "creator_callsite": "0x00B20144", "saveface_callsite": "0x00B211F4"},
    ]
    for route in face_queue_creator_routes:
        native_method_body = person_leave_event_body if route["native_method"] == "person.leaveevent()" else person_body
        require_instruction(native_method_body, int(route["creator_callsite"], 16), "BL 0xB55A30")
        require_instruction(native_method_body, int(route["saveface_callsite"], 16), "BL 0xB61CF4")
    face_queue_partial_routes = [
        {
            "replica_helper": "initializeNativeAddayPersonFace",
            "native_method": "person.addday()",
            "saveface_callsite": "0x00B0D350",
            "coverage": "Missing-face path models beanface when both parent vectors exist in personsface, otherwise randomface when either key is absent; malformed vectors at present keys remain unresolved.",
        },
        {
            "replica_helper": "convertNativeSaveToGame",
            "native_method": "root.loadgame()",
            "saveface_callsite": "0x00C07640",
            "coverage": "Valid imported live-person vectors found by ID in dns.personsface are attached to the person and marked nativeFaceSaveQueued; a missing key now queues the pinned empty-string JsonUtility.ToJson(null) result, and archive projection preserves that value in source person order. See native-person-face-lookup-miss-analysis.json. Present malformed vectors remain unresolved.",
        },
        {
            "replica_helper": "createGame",
            "native_method": "root.disstartgame()",
            "saveface_callsite": "0x00B610E4",
            "coverage": "When the startup flow supplies a valid founder face vector, createGame retains it and marks nativeFaceSaveQueued; the full native startup face source remains partial.",
        },
    ]
    existing_adday_face_requeue_routes = []
    for lookup, root_load, person_id, try_get, saveface in [
        (0x00B14C60, 0x00B14C68, 0x00B14C6C, 0x00B14C88, 0x00B14C9C),
        (0x00B159FC, 0x00B15A04, 0x00B15A08, 0x00B15A24, 0x00B15A38),
        (0x00B160E4, 0x00B160EC, 0x00B160F0, 0x00B1610C, 0x00B16120),
        (0x00B17D30, 0x00B17D38, 0x00B17D3C, 0x00B17D58, 0x00B17D6C),
    ]:
        require_instruction(person_body, lookup, "LDR X0, [X8 + 0x40]")
        require_instruction(person_body, root_load, {
            0x00B14C68: "LDR X21, [X8 + 0x28]",
            0x00B15A04: "LDR X20, [X8 + 0x28]",
            0x00B160EC: "LDR X22, [X8 + 0x28]",
            0x00B17D38: "LDR X21, [X8 + 0x28]",
        }[root_load])
        require_instruction(person_body, person_id, {
            0x00B14C6C: "LDR W8, [X20 + 0x28]",
            0x00B15A08: "LDR W8, [X21 + 0x28]",
            0x00B160F0: "LDR W8, [X21 + 0x28]",
            0x00B17D3C: "LDR W8, [X20 + 0x28]",
        }[person_id])
        require_instruction(person_body, try_get, "BL 0xCC027C")
        require_instruction(person_body, saveface, "BL 0xB61CF4")
        existing_adday_face_requeue_routes.append({
            "replica_helper": "convertNativeSaveToGame",
            "native_method": "person.addday()",
            "face_lookup_callsite": f"0x{lookup:08X}",
            "person_id_load_callsite": f"0x{person_id:08X}",
            "try_get_value_callsite": f"0x{try_get:08X}",
            "saveface_callsite": f"0x{saveface:08X}",
            "coverage": "Valid dns.personsface vectors are retained and queued; when a live-person face lookup misses and root0 exists, savenewface receives null, whose pinned JsonUtility.ToJson result is the empty string. Import and archive projection preserve that ordered queue entry; present malformed vectors remain unresolved.",
        })
    face_queue_partial_routes.extend(existing_adday_face_requeue_routes)

    segments = macho_segments(binary)
    for address, expected in [
        (0x00B54690, "LDR X8, [X0 + 0xB8]"),
        (0x00B54694, "LDR X0, [X8 + 0xA8]"),
        (0x00B5469C, "BL 0x173EC80"),
        (0x00B546A8, "SUB W2, W8, 0x9"),
        (0x00B546AC, "MOVZ W1, 0x7"),
        (0x00B546CC, "ADD X8, X8, 0x5F0"),
        (0x00B546D8, "BL 0xDF466C"),
        (0x00B546FC, "ADD X8, X8, 0xE48"),
        (0x00B54728, "MOVZ W2, 0x1"),
        (0x00B54730, "BL 0xEA4974"),
        (0x00B54754, "MOV X1, X20"),
        (0x00B54758, "BLR X9"),
        (0x00B54774, "LDR X8, [X8 + 0xA8]"),
        (0x00B5477C, "LDR X0, [X8 + 0x10]"),
        (0x00B54788, "ADD X8, X8, 0xC88"),
        (0x00B54790, "BL 0x946800"),
    ]:
        require_instruction(root_qsavegame_body, address, expected)

    qsavegame_face_comma = decode_global_string(
        binary, metadata, segments, "qsavegame_saveface_comma",
        (0x00B546C8, 0x00B546CC, 8, 0x01E595F0, ","),
    )
    qsavegame_face_path = decode_global_string(
        binary, metadata, segments, "qsavegame_saveface_path",
        (0x00B546F8, 0x00B546FC, 8, 0x01E59E48, "/persons_face.sa"),
    )
    saveface_clear_ref_va = add_target(
        binary, 0x00B54788, 8, adrp_target(binary, 0x00B54784, 8),
    )
    if saveface_clear_ref_va != 0x01E43C88:
        raise ValueError(f"qsavegame saveface clear MethodRef changed: {saveface_clear_ref_va:#x}")
    saveface_clear_ref = resolve_method_ref(binary, metadata, segments, saveface_clear_ref_va)
    if (saveface_clear_ref.get("declaring_type"), saveface_clear_ref.get("method_name"),
            saveface_clear_ref.get("method_token")) != (
                "System.Collections.Generic.List`1", "Clear", "0x6002805"):
        raise ValueError(f"qsavegame does not resolve to List<String>.Clear: {saveface_clear_ref}")
    qsavegame_face_flush = {
        "method": "root.qsavegame()",
        "queue_field": "dns.saveface at static +0xA8; mylist<String>.re is List<String> at +0x0",
        "serialization": {
            "to_json_callsite": "0x00B5469C",
            "substring_callsite": "0x00B546B4",
            "substring_start": 7,
            "substring_length": "serialized length - 9",
        },
        "append_writer": {
            "comma": qsavegame_face_comma,
            "path": qsavegame_face_path,
            "stream_writer_constructor": "0x00B54730",
            "append_argument": True,
            "write_callsite": "0x00B54758",
        },
        "clear_after_write": {
            "method_reference_global_va": hex(saveface_clear_ref_va),
            "method_reference": saveface_clear_ref,
            "callsite": "0x00B54790",
            "ordering": "List<String>.Clear follows StreamWriter.Write in the qsavegame instruction stream.",
        },
        "conclusion": "The pinned native path appends queued face JSON rows to persons_face.sa and clears dns.saveface.re after Write; this writer does not merge or deduplicate queued IDs.",
        "limitations": [
            "The prototype now preserves append order and repeated-ID snapshots for routes that enqueue explicit nativeFaceSaveQueue entries; legacy boolean-only saves can only fall back to one current vector per marked person.",
            "Unwired or partial savenewface callers and original-app ZIP acceptance/reload remain unverified.",
        ],
    }
    for route in face_queue_partial_routes:
        if route["native_method"] == "root.loadgame()":
            route_body = loadgame_body
        elif route["native_method"] == "root.disstartgame()":
            route_body = root_disstartgame_body
        else:
            route_body = person_body
        require_instruction(route_body, int(route["saveface_callsite"], 16), "BL 0xB61CF4")
    adday_missing_face_route = {
        "entry_lookup": "person.id probes dns.personsface at 0x00B0D07C; an existing entry bypasses face creation.",
        "parent_gates": "father and mother IDs separately probe dns.personsface at +0x40 at 0x00B0D104 and 0x00B0D13C; either missing key branches to randomface. These gates do not query dns.persons0.",
        "parent_faces": "With both parent keys present, dns.personsface is queried for each face at 0x00B0D1CC and 0x00B0D1F8 before beanface.",
        "beanface_callsite": "0x00B0D214",
        "randomface_callsite": "0x00B0D2F0",
        "child_id_slot_write": "person.adday writes the current person ID to the returned vector's slot 0 at 0x00B0D278 on the beanface path.",
        "saveface_callsite": "0x00B0D350",
        "unmodeled_adjacent_behavior": "The existing-face path's live/fly mutation and malformed parent-face exception behavior are not included in this missing-face helper.",
    }
    for address, expected in [
        (0x00B0D07C, "BL 0xCC0DE4"),
        (0x00B0D08C, "CBZ W8, 0xB0D0DC"),
        (0x00B0D104, "BL 0xCC0DE4"),
        (0x00B0D108, "CBZ W0, 0xB0D2B8"),
        (0x00B0D13C, "BL 0xCC0DE4"),
        (0x00B0D140, "CBZ W0, 0xB0D2B8"),
        (0x00B0D1CC, "BL 0xCC027C"),
        (0x00B0D1F8, "BL 0xCC027C"),
        (0x00B0D214, "BL 0xBDA6EC"),
        (0x00B0D278, "STR W9, [X8 + 0x20]"),
        (0x00B0D2F0, "BL 0xB2BB2C"),
        (0x00B0D350, "BL 0xB61CF4"),
    ]:
        require_instruction(person_body, address, expected)
    for address, expected in [
        (0x00C0760C, "LDR X0, [X8 + 0x40]"),
        (0x00C07614, "LDR X21, [X8 + 0x28]"),
        (0x00C07618, "LDR W8, [X20 + 0x28]"),
        (0x00C0762C, "BL 0xCC027C"),
        (0x00C07630, "CBZ X21, 0xC07EEC"),
        (0x00C07634, "LDUR X1, [X29 - 0x98]"),
        (0x00C07638, "MOV X0, X21"),
        (0x00C0763C, "MOVZ X2, 0x0"),
        (0x00C07640, "BL 0xB61CF4"),
        (0x00C07644, "ADRP X8, 0x123A000"),
    ]:
        require_instruction(loadgame_body, address, expected)
    for address, expected in [
        (0x00B610BC, "LDR X0, [X8 + 0x40]"),
        (0x00B610DC, "BL 0xCC027C"),
        (0x00B610E4, "BL 0xB61CF4"),
    ]:
        require_instruction(root_disstartgame_body, address, expected)
    persons_face_load_path = decode_global_string(
        binary, metadata, segments, "loadgame_persons_face_path",
        (0x00C0038C, 0x00C00390, 8, 0x01E59E40, "/persons_face"),
    )
    null_reference_wrapper = branch_target(binary, segments, 0x00A54BA0)
    index_out_of_range_wrapper = branch_target(binary, segments, 0x00A54BAC)
    if null_reference_wrapper != 0x00A97BB8 or index_out_of_range_wrapper != 0x00A97C18:
        raise ValueError(
            "persons_face runtime error wrappers changed: "
            f"NullReference={null_reference_wrapper:#x}, IndexOutOfRange={index_out_of_range_wrapper:#x}"
        )
    if branch_target(binary, segments, 0x00A97BCC) != 0x00A97BD0 \
            or branch_target(binary, segments, 0x00A97BD8) != 0x00A97BE4 \
            or branch_target(binary, segments, 0x00A97C20) != 0x00A97C2C:
        raise ValueError("persons_face runtime error constructor paths changed")
    null_reference_type_address = add_target(
        binary, 0x00A97C04, 2, adrp_target(binary, 0x00A97C00, 2),
    )
    index_out_of_range_type_address = add_target(
        binary, 0x00A97C4C, 2, adrp_target(binary, 0x00A97C48, 2),
    )
    null_reference_type_name = read_c_string(binary, segments, null_reference_type_address)
    index_out_of_range_type_name = read_c_string(binary, segments, index_out_of_range_type_address)
    if (null_reference_type_name, index_out_of_range_type_name) != (
            "NullReferenceException", "IndexOutOfRangeException"):
        raise ValueError(
            "persons_face runtime error type names changed: "
            f"{null_reference_type_name!r}, {index_out_of_range_type_name!r}"
        )
    persons_face_load_errors = {
        "null_vector_reference": {
            "loadgame_branch": "0x00C00558 CBZ X20 -> 0x00C01C64",
            "runtime_wrapper_call": "0x00A54BA0 -> 0x00A97BB8",
            "managed_exception_type": f"System.{null_reference_type_name}",
            "exception_name_address": f"0x{null_reference_type_address:08X}",
        },
        "empty_vector": {
            "loadgame_branch": "0x00C00560 CBZ W8 -> 0x00C01C6C before slot-0 read",
            "runtime_wrapper_call": "0x00A54BAC -> 0x00A97C18",
            "managed_exception_type": f"System.{index_out_of_range_type_name}",
            "exception_name_address": f"0x{index_out_of_range_type_address:08X}",
        },
        "local_error_names": {
            "missing_or_null_decoded_vector": "NullReferenceException",
            "empty_vector": "IndexOutOfRangeException",
        },
    }
    for address, expected in [
        (0x00C004B0, "BL 0xCD3290"),
        (0x00C004B4, "TBZ X0, 0x0, 0xC0058C"),
        (0x00C00540, "LDR X20, [X31 + 0x40]"),
        (0x00C00558, "CBZ X20, 0xC01C64"),
        (0x00C0055C, "LDR W8, [X20 + 0x18]"),
        (0x00C00560, "CBZ W8, 0xC01C6C"),
        (0x00C00568, "LDR X0, [X8 + 0x40]"),
        (0x00C00570, "LDR W8, [X20 + 0x20]"),
        (0x00C00580, "MOV X2, X20"),
        (0x00C00584, "BL 0xCC0444"),
        (0x00C00588, "B 0xC004A8"),
    ]:
        require_instruction(loadgame_body, address, expected)
    if instruction(list_enumerator_body, 0x00CD3290) != "STP X24, X23, [X31 - 0x40]!":
        raise ValueError("Pinned List<T>.Enumerator.MoveNext entry changed")
    if instruction(dictionary_set_item_body, 0x00CC0444) != "STP X28, X27, [X31 - 0x60]!":
        raise ValueError("Pinned Dictionary<TKey,TValue>.set_Item entry changed")
    persons_face_load_semantics = {
        "archive_path": persons_face_load_path,
        "table_value_type": "dns.personsface is Dictionary<Int32, Int32[]> at static field +0x40",
        "iteration": {
            "list_enumerator_move_next_callsite": "0x00C004B0",
            "method_entry": "0x00CD3290",
            "loop_back_edge": "0x00C00588 -> 0x00C004A8",
        },
        "assignment": {
            "native_array": "Each non-null, non-empty deserialized Int32[] is held in X20; its slot 0 is loaded as the Int32 key.",
            "dictionary_field_load": "dns.personsface at +0x40, loaded at 0x00C00568",
            "set_item_callsite": "0x00C00584 -> Dictionary<TKey,TValue>.set_Item at 0x00CC0444",
            "set_item_method": "System.Void set_Item(TKey key, TValue value)",
        },
        "duplicate_row_precedence": "Rows are traversed in serialized list order and each non-empty vector is assigned with Dictionary.set_Item using vector[0]. Repeated IDs therefore leave the final assigned vector in dns.personsface; this matches nativeAppearanceByPersonId's last-write-wins map before renderer-vector validation.",
        "fail_fast_error_types": persons_face_load_errors,
        "limitations": [
            "Null array references raise System.NullReferenceException and empty vectors raise System.IndexOutOfRangeException before assignment; the local importer maps absent/null decoded vectors and empty vectors to those error.name values. Missing-field and malformed JSON deserialization behavior remains unverified, as do exact native messages/stack traces.",
            "A controlled generated .sa load/save/restart in the original app remains unverified.",
        ],
    }
    loadgame_face_restore_route = {
        "native_method": "root.loadgame() / <loadgame>d__46.MoveNext()",
        "face_dictionary": "dns.personsface at static +0x40",
        "dictionary_key": "current loaded person ID from person +0x28 at 0x00C07618",
        "root_receiver": "dns.root0 at static +0x28",
        "lookup": "Dictionary<Int32, Int32[]>.TryGetValue at 0x00C0762C",
        "lookup_result_use": "The TryGetValue bool in X0 is not tested. The 0x00C07630 guard checks X21 (dns.root0), then 0x00C07634 loads the out-vector, 0x00C07638 restores X0=X21, and 0x00C07640 calls savenewface; the next instruction continues without testing the call result.",
        "call_condition": "savenewface is called when dns.root0 is non-null, regardless of the TryGetValue bool result.",
        "saveface_callsite": "0x00C07640",
        "coverage": "The pinned loader assigns serialized persons_face rows in source order by vector[0], so duplicate IDs are last-write-wins. Valid imported vectors are attached by embedded ID and marked nativeFaceSaveQueued; when a lookup misses and root0 exists, the out-vector reaches savenewface regardless of TryGetValue's bool result. The pinned UnityEngine.JsonUtility.ToJson(null) result is the empty string, and savenewface appends that result to dns.saveface.re when its wrapper and List exist. The local importer and archive projection now preserve that ordered empty-string entry. See native-person-face-lookup-miss-analysis.json.",
        "unresolved": "Present malformed vectors and missing-field/malformed JSON deserialization behavior, exact native exception messages/stack traces, later runtime replacement/mutation of the statically initialized dns.saveface.re queue, and original-app ZIP acceptance/load-save-restart remain unresolved.",
    }
    disstartgame_founder_face_route = {
        "native_method": "root.disstartgame()",
        "face_dictionary": "dns.personsface at static +0x40",
        "lookup_callsite": "0x00B610DC",
        "saveface_callsite": "0x00B610E4",
        "coverage": "The local fresh-start constructor retains a validated supplied founder vector and marks it nativeFaceSaveQueued for archive projection.",
        "unresolved": "The exact source of the native initial founder vector and missing lookup behavior remain partial.",
    }
    championship_deferred_face_route = {
        "replica_helper": "createNativeChampionshipCandidate + resolveNativeChampionshipDecision",
        "creator_method": "root.showchampion1()",
        "creator_callsite": "0x00B82528",
        "save_method": "root.dischampion()",
        "saveface_callsite": "0x00B83EA0",
        "queue_timing": "only after the candidate's master-selection or no-master confirmation succeeds",
    }
    require_instruction(root_championship_body, 0x00B82528, "BL 0xB55A30")
    require_instruction(root_dischampion_body, 0x00B83EA0, "BL 0xB61CF4")
    adday_postprocessed_face_save_routes = [
        {
            "replica_helper": "createNativeAddayPartnerChild + generateNativeBeanFace + enqueueNativePersonFaceSave",
            "native_method": "person.addday()",
            "saveface_callsite": "0x00B19FE8",
            "creator_context": {
                "current_person": "X19 is person.addday's receiver; person.partner is +0xA4, person._level_l is +0xD8, person.tags is +0xC0, person.children is +0xA8, and person.friends is +0x140.",
                "known_eligibility_gates": [
                    "The route's level-scaled roll is Random.value < 1/(3600*(person._level_l+1)); it occurs before the apprentice-cap and partner gates.",
                    "person.apprenticescount() must be below the native cap table entry selected by person._level_l.",
                    "person.partner must not be -1; root.checklive(partnerId) must succeed, or the resolved partner must be marked ispet.",
                    "person.children.Count must be <= 4, and person.friends must contain the partner ID.",
                ],
                "partner": "The partner ID is resolved to X21 before root.creatperson; person.ispet is +0x78 and person.tags is +0xC0.",
                "created_person": "root.creatperson returns the new person in X22 at 0x00B15F08; its ID at +0x28 keys dns.personsface.",
                "appearance": "root.beanface(type, X20, X23) returns the new Int32[22] face in X20 at 0x00B15F30; the vector is inserted under X22.id at 0x00B15F7C and saved at 0x00B19FE8.",
                "local_rng_order": [
                    "A separate Random.value < 0.5 selects creatperson type 4 when true, otherwise type 3, at 0x00B15E70.",
                    "When partner.ispet is true, another Random.value < 0.5 may copy face slot 3 from the partner vector into the generated vector.",
                    "After partner-tag inheritance, tag 22 and tag 23 each have a separate conditional Random.value < 0.5 gate sourced from the current person's tags.",
                ],
                "limits": "This is the verified local route order; whole-xun Unity RNG state/order, all earlier eligibility branches, ID allocation, and complete creator side effects remain unresolved.",
            },
            "inherited_partner_tags": [
                {"tag_id": 22, "localized_name": "蒼龍血統", "source": "X21.tags.Contains(22)", "effect": "X22.addtag(22)", "contains": "0x00B15FD8", "add": "0x00B15FEC"},
                {"tag_id": 23, "localized_name": "赤鳳血統", "source": "X21.tags.Contains(23)", "effect": "X22.addtag(23)", "contains": "0x00B19E74", "add": "0x00B19E88"},
            ],
            "producer": "person.addday calls root.beanface(System.Int32 type, System.Int32[] face1, System.Int32[] face2) at 0x00B15F30; its Int32[22] result is held in X20 and assigned to dns.personsface[X22.id] at 0x00B15F7C.",
            "postprocessing": [
                {"face_index": 3, "source": "X23 partner face vector", "write": "0x00B15FBC", "gate": "X21.ispet and Unity random float < 0.5; both vectors must have slot 3"},
                {"face_index": 3, "value": 2, "write": "0x00B19F34", "gate": "X19.tags.Contains(22), !X22.tags.Contains(22), then Unity random float < 0.5 at 0x00B19F14", "success_effect": "X22.addtag(22) at 0x00B19F44"},
                {"face_index": 3, "value": 3, "write": "0x00B19FAC", "gate": "X19.tags.Contains(23), !X22.tags.Contains(23), then a separate Unity random float < 0.5 at 0x00B19F8C", "success_effect": "X22.addtag(23) at 0x00B19FBC"},
            ],
            "save_argument": "X20 is passed as the face argument at 0x00B19FE0; the direct root.savenewface call is 0x00B19FE8.",
            "coverage": "The known-input adday partner-child route is wired through createNativeAddayPartnerChild and advanceSeason: its level/chance and apprentice gates, partner/friend/children checks, ID allocation, beanface projection, partner/source tag selectors, child linkage, history writes, and ordered face enqueue are covered by prototype regressions. This does not cover unresolved upstream alternate routes or establish native runtime parity.",
            "unresolved": "Preceding alternate-route predicates/effects, incomplete partner and parent source records, exact person-ID allocation against the live native dictionary, whole-xun Unity RNG state/order, history timestamp/formatter parity, and controlled original-app output remain unresolved; malformed or missing parent face vectors stop as unknown.",
        },
        {
            "replica_helper": "createNativeAddayPet + generateNativePersonAppearance + finalizeNativeAddayPetAppearance + enqueueNativePersonFaceSave",
            "native_method": "person.addday()",
            "saveface_callsite": "0x00B1D2FC",
            "producer": "dns.randomface(type, newPet.id) returns the Int32[22] vector at 0x00B1CF94; person.addday inserts it into dns.personsface[newPet.id] at 0x00B1CFC8.",
            "postprocessing": [
                {"face_index": 3, "value": 3, "write": "0x00B1D298"},
                {"face_indices": [10, 11], "value_source": "pinned Float64 constant", "write": "0x00B1CFEC"},
                {"face_index": 12, "value": 110, "write": "0x00B1CFE0"},
                {"operation": "root.beauty", "call": "0x00B1D2E0", "result_passed_as_face": "0x00B1D2E4"},
            ],
            "save_argument": "The root.beauty result is passed as X1; root.savenewface is called at 0x00B1D2FC when dns.root0 is non-null.",
            "coverage": "The known-input pet route is wired through createNativeAddayPet and advanceSeason. It applies the modeled pet gates, raw randomface draws, slot overrides, root.beauty-equivalent face finalization, name generation, source/pet fields, and ordered face enqueue; focused adday pet tests cover success, misses, and malformed RNG.",
            "unresolved": "Full upstream candidate/branch eligibility and alternate side-route effects, the pinned Float64 semantic meaning in slots 10-11, whole-xun Unity RNG order, creator field parity beyond mapped inputs, and controlled original-app output remain unresolved.",
            "pet_generation_route_static_probe": {
                "status": "PARTIALLY_SCHEDULED_FOR_KNOWN_GATES_AND_FACE_PAYLOAD",
                "native_method": "person.addday()",
                "gate_entry": "0x00B1BFD4",
                "direct_predecessors": [
                    "0x00B1BD1C", "0x00B1BD28", "0x00B1BD78", "0x00B1BDA8",
                    "0x00B1BDC8", "0x00B1BDD4", "0x00B1BE20",
                ],
                "gates": [
                    {
                        "address_range": ["0x00B1BFD4", "0x00B1C074"],
                        "source_tag_test": "person.tags.Contains(4) at 0x00B1BFEC",
                        "first_random": "UnityEngine.Random.value at 0x00B1BFF8",
                        "threshold_selection": {
                            "when_tag_4_present": "1/36000",
                            "otherwise": "1/360000",
                            "compare": "Random.value < threshold continues the inner tag/flag checks; otherwise branches to 0xB1C074",
                        },
                        "secondary_checks": [
                            "person.tags.Contains(20) at 0x00B1C030",
                            "person.tags.Contains(21) at 0x00B1C050",
                            "person.flags.Contains(0) at 0x00B1C06C",
                        ],
                    },
                    {
                        "address_range": ["0x00B1C074", "0x00B1C0EC"],
                        "source_tag_test": "person.tags.Contains(4) at 0x00B1C08C",
                        "second_random": "UnityEngine.Random.value at 0x00B1C098",
                        "threshold_selection": {
                            "when_tag_4_present": "1/3600",
                            "otherwise": "1/36000",
                            "condition": "Random.value < threshold",
                        },
                        "flag_checks": [
                            "person.flags.Contains(0) at 0x00B1C0C4",
                            "person.flags.Remove(0) at 0x00B1C0E8 must return true to enter creation",
                        ],
                    },
                ],
                "decoded_threshold_literals": [
                    {"name": "D9", "value": 1 / 36000, "used_at": ["0x00B1C00C", "0x00B1C0A4"]},
                    {"name": "D10", "value": 1 / 3600, "used_at": ["0x00B1C0A4"]},
                    {"name": "D12", "value": 1 / 360000, "load": "0x00B1C008", "used_at": ["0x00B1C00C"]},
                ],
                "creation_entry": "On both routes, person.adday creates an ispet person, assigns its master to the source person, selects type 3/4, then calls dns.randomface; the face vector is beautified and saved through root.savenewface.",
                "limitations": [
                    "This probe maps the static selector and payload path only; it does not schedule or execute pet creation in the prototype.",
                    "The surrounding adday RNG order and controlled original-app pet creation output remain unresolved.",
                ],
                "gate_ingress_analysis": {
                    "friend_route_callgraph": {
                        "event_148_history_and_resources": {
                            "event_148_gate_fragment": {
                                "first_roll_gate_ingress": {
                                    "direct_predecessor_conditions": [
                                        {"address": "0x00B1EF24", "condition": "Random.value drawn at 0x00B1EF18 is compared with D11; route-specific reaching value unresolved."},
                                        {"address": "0x00B1EF30", "condition": "preceding Random.value < 1/36000"},
                                        {"address": "0x00B1EF44", "condition": "preceding Random.value < 1/36000"},
                                    ],
                                },
                            },
                        },
                    },
                },
            },
        },
    ]
    for address, expected in [
        (0x00B13A9C, "LDR W21, [X19 + 0xD8]"),
        (0x00B13AA8, "MOVZ W8, 0xE10"),
        (0x00B13AAC, "MOVZ W9, 0xE10"),
        (0x00B13AB4, "MADD W8, W21, W8, W9"),
        (0x00B13AC4, "FDIV D1, D2, D1"),
        (0x00B13ACC, "B.LE 0xB13BBC"),
        (0x00B13AD0, "MOV X0, X19"),
        (0x00B13AD8, "BL 0xB409B0"),
        (0x00B13B14, "LDR W9, [X9 + 0x20]"),
        (0x00B13B18, "CMP W21, W9"),
        (0x00B13B20, "LDR W9, [X19 + 0xA4]"),
        (0x00B13B50, "BL 0xB727B0"),
        (0x00B13B9C, "CBZ X8, 0xB23A48"),
        (0x00B13BA0, "LDRB W8, [X8 + 0x78]"),
        (0x00B13BA4, "TBZ X8, 0x0, 0xB13BBC"),
        (0x00B13BAC, "CBZ X8, 0xB235D8"),
        (0x00B13BB0, "LDR W8, [X8 + 0x18]"),
        (0x00B13BB4, "CMP W8, 0x4"),
        (0x00B13BB8, "B.LE 0xB15DBC"),
        (0x00B15E14, "LDR W8, [X19 + 0xA4]"),
        (0x00B15E24, "BL 0xD028EC"),
        (0x00B15E6C, "MOVZ X0, 0x0"),
        (0x00B15E70, "BL 0x16E6848"),
        (0x00B15F08, "BL 0xB55A30"),
        (0x00B15F30, "BL 0xBDA6EC"),
        (0x00B15F38, "MOV X20, X0"),
        (0x00B15F78, "MOV X2, X20"),
        (0x00B15F7C, "BL 0xCC0444"),
        (0x00B15F84, "TBZ X8, 0x0, 0xB19ED0"),
        (0x00B15F88, "MOVZ X0, 0x0"),
        (0x00B15F8C, "BL 0x16E6848"),
        (0x00B15FBC, "STR W8, [X20 + 0x2C]"),
        (0x00B15FD8, "BL 0xD028EC"),
        (0x00B15FEC, "BL 0xB3F434"),
        (0x00B19E74, "BL 0xD028EC"),
        (0x00B19E88, "BL 0xB3F434"),
        (0x00B19EE8, "BL 0xD028EC"),
        (0x00B19F08, "BL 0xD028EC"),
        (0x00B19F14, "BL 0x16E6848"),
        (0x00B19F18, "FMOV S1, 0.5"),
        (0x00B19F34, "STR W8, [X20 + 0x2C]"),
        (0x00B19F44, "BL 0xB3F434"),
        (0x00B19F60, "BL 0xD028EC"),
        (0x00B19F80, "BL 0xD028EC"),
        (0x00B19F8C, "BL 0x16E6848"),
        (0x00B19FAC, "STR W8, [X20 + 0x2C]"),
        (0x00B19FBC, "BL 0xB3F434"),
        (0x00B19FE0, "MOV X1, X20"),
        (0x00B19FE8, "BL 0xB61CF4"),
        (0x00B1BFD4, "LDR X0, [X19 + 0xC0]"),
        (0x00B1BFEC, "BL 0xD028EC"),
        (0x00B1BFF8, "BL 0x16E6848"),
        (0x00B1C00C, "FCSEL D1, D9, D12, NE"),
        (0x00B1C014, "B.LE 0xB1C074"),
        (0x00B1C030, "BL 0xD028EC"),
        (0x00B1C050, "BL 0xD028EC"),
        (0x00B1C06C, "BL 0xD028EC"),
        (0x00B1C08C, "BL 0xD028EC"),
        (0x00B1C098, "BL 0x16E6848"),
        (0x00B1C0A4, "FCSEL D1, D10, D9, NE"),
        (0x00B1C0C4, "BL 0xD028EC"),
        (0x00B1C0E8, "BL 0xD04348"),
        (0x00B1C1F0, "STRB W8, [X20 + 0x78]"),
        (0x00B1C208, "STR W8, [X20 + 0x98]"),
        (0x00B1C224, "B.NE 0xB1CF70"),
        (0x00B1CF94, "BL 0xB2BB2C"),
        (0x00B1CFC8, "BL 0xCC0444"),
        (0x00B1CFDC, "MOVZ W8, 0x6E"),
        (0x00B1CFE0, "STR W8, [X21 + 0x50]"),
        (0x00B1CFE8, "LDR D0, [X8 + 0x3C8]"),
        (0x00B1CFEC, "STR D0, [X21 + 0x48]"),
        (0x00B1D298, "STR W9, [X21 + 0x2C]"),
        (0x00B1D2E0, "BL 0xB56338"),
        (0x00B1D2E4, "MOV X1, X0"),
        (0x00B1D2FC, "BL 0xB61CF4"),
    ]:
        require_instruction(person_body, address, expected)
    face_queue_partial_routes.extend(adday_postprocessed_face_save_routes)
    expected_face_save_callers = []
    for address in (0x00B0D350, 0x00B13894, 0x00B14394, 0x00B14C9C, 0x00B15A38,
                    0x00B16120, 0x00B17D6C, 0x00B18988, 0x00B19FE8, 0x00B1D2FC,
                    0x00B211F4):
        expected_face_save_callers.append((
            "Assembly-CSharp/person.txt", "System.Void addday()", f"0x{address:08X}"
        ))
    expected_face_save_callers.extend([
        ("Assembly-CSharp/person.txt", "System.Void leaveevent()", "0x00B47524"),
        ("Assembly-CSharp/root.txt", "System.Void disstartgame()", "0x00B610E4"),
        ("Assembly-CSharp/root.txt", "System.Void dischampion()", "0x00B83EA0"),
        ("Assembly-CSharp/root_NestedType__loadgame_d__46.txt", "System.Boolean MoveNext()", "0x00C07640"),
    ])
    face_save_callsite_census = direct_savenewface_census(ISIL_DUMP_ROOT)
    observed_face_save_callers = {
        (site["dump"].removeprefix(".research-cache/cpp2il-isil/IsilDump/"), site["method"], site["callsite"])
        for site in face_save_callsite_census
    }
    if observed_face_save_callers != set(expected_face_save_callers):
        raise ValueError(
            "direct root.savenewface callsite census changed: "
            f"observed={sorted(observed_face_save_callers)}, expected={sorted(expected_face_save_callers)}"
        )
    covered_face_save_callers = set()
    for route in face_queue_creator_routes:
        method = "System.Void leaveevent()" if route["native_method"] == "person.leaveevent()" else "System.Void addday()"
        covered_face_save_callers.add(("Assembly-CSharp/person.txt", method, route["saveface_callsite"]))
    for route in face_queue_partial_routes:
        if route["native_method"] == "root.loadgame()":
            covered_face_save_callers.add((
                "Assembly-CSharp/root_NestedType__loadgame_d__46.txt",
                "System.Boolean MoveNext()",
                route["saveface_callsite"],
            ))
        elif route["native_method"] == "root.disstartgame()":
            covered_face_save_callers.add((
                "Assembly-CSharp/root.txt", "System.Void disstartgame()", route["saveface_callsite"]
            ))
        else:
            covered_face_save_callers.add((
                "Assembly-CSharp/person.txt", "System.Void addday()", route["saveface_callsite"]
            ))
    covered_face_save_callers.add(("Assembly-CSharp/root.txt", "System.Void dischampion()", "0x00B83EA0"))
    unmodeled_face_save_callers = [
        site for site in face_save_callsite_census
        if (site["dump"].removeprefix(".research-cache/cpp2il-isil/IsilDump/"), site["method"], site["callsite"])
        not in covered_face_save_callers
    ]
    person_sex_body = method_body(person_raw.decode("utf-8"), "System.Int32 get_sex()")
    person_set_linggen_body = method_body(person_raw.decode("utf-8"), "System.Void set_linggen(System.Int32 value)")
    person_ctor_body = method_body(person_raw.decode("utf-8"), "System.Void .ctor()")
    person_addtag_body = method_body(person_raw.decode("utf-8"), "System.Void addtag(System.Int32 n)")
    person_addbookeff_body = method_body(person_raw.decode("utf-8"), "System.Void addbookeff()")
    person_addabookeff_body = method_body(person_raw.decode("utf-8"), "System.Void addabookeff(book book1)")
    person_set_fami_body = method_body(person_raw.decode("utf-8"), "System.Void set_fami(System.Int32 value)")
    person_set_level_l_body = method_body(person_raw.decode("utf-8"), "System.Void set_level_l(System.Int32 value)")
    person_set_live_body = method_body(person_raw.decode("utf-8"), "System.Void set_live(System.Boolean value)")
    person_set_guest_body = method_body(person_raw.decode("utf-8"), "System.Void set_guest(System.Boolean value)")
    person_set_level_s_body = method_body(person_raw.decode("utf-8"), "System.Void set_level_s(System.Int32 value)")
    person_agemax_body = method_body(person_raw.decode("utf-8"), "System.Int32 agemax()")
    person_set_age_body = method_body(person_raw.decode("utf-8"), "System.Void set_age(System.Int32 value)")
    person_set_equip_body = method_body(person_raw.decode("utf-8"), "System.Void setequip(System.Int32 type, System.Int32 id0)")
    equip_set_owner_body = method_body(equip_dump, "System.Void set_owner(System.Int32 value)")
    dns_randomface_body = method_body(dns_dump, "System.Int32[] randomface(System.Int32 type, System.Int32 pid)")
    person_fields = person_fields_raw.decode("utf-8")
    dns_fields = dns_fields_raw.decode("utf-8")
    mylist_fields = mylist_fields_raw.decode("utf-8")
    if "mylist<String> saveface; //Field offset: 0xA8" not in dns_fields:
        raise ValueError("dns.saveface static field declaration or offset changed")
    if "List<T> re; //Field offset: 0x0" not in mylist_fields:
        raise ValueError("mylist<T>.re field declaration or offset changed")
    expected_person_fields = [
        "public int id; //Field offset: 0x28",
        "public int partner; //Field offset: 0xA4",
        "public int _pet; //Field offset: 0xDC",
        "public bool _guest; //Field offset: 0x158",
        "public List<Int32> flags; //Field offset: 0xE0",
        "public bool onevent; //Field offset: 0x13C",
    ]
    if any(declaration not in person_fields for declaration in expected_person_fields):
        raise ValueError("person event113 producer field layout changed")

    event81_creator_instructions = {
        "source_sex_receiver": require_instruction(person_body, 0x00B188F4, "MOV X0, X19"),
        "source_sex_call": require_instruction(person_body, 0x00B188FC, "BL 0xB3EF28"),
        "source_sex_compare": require_instruction(person_body, 0x00B18900, "CMP W0, 0x3"),
        "opposite_sex_base": require_instruction(person_body, 0x00B18904, "MOVZ W8, 0x3"),
        "opposite_sex_select": require_instruction(person_body, 0x00B18908, "CINC W20, W8, EQ"),
        "source_linggen_argument": require_instruction(person_body, 0x00B1892C, "LDR W2, [X19 + 0x80]"),
        "creator_type_argument": require_instruction(person_body, 0x00B18930, "MOV X1, X20"),
        "extra_x3_argument": require_instruction(person_body, 0x00B18934, "MOVZ X3, 0x0"),
        "creator_call": require_instruction(person_body, 0x00B18938, "BL 0xB55A30"),
        "get_sex_reads_sex_field": require_instruction(person_sex_body, 0x00B3EF78, "LDR W0, [X19 + 0x64]"),
        "creator_captures_level": require_instruction(root_creator_body, 0x00B55A50, "MOV X22, X2"),
        "creator_captures_type": require_instruction(root_creator_body, 0x00B55A54, "MOV X23, X1"),
        "creator_writes_sex_field": require_instruction(root_creator_body, 0x00B55B40, "STR W23, [X19 + 0x64]"),
        "person_constructor_call": require_instruction(root_creator_body, 0x00B55B30, "BL 0xB4CA48"),
        "person_constructor_entry": instruction(person_ctor_body, 0x00B4CA48),
        "creator_personsface_field_load": require_instruction(root_creator_body, 0x00B55C00, "LDR X25, [X8 + 0x40]"),
        "randomface_call": require_instruction(root_creator_body, 0x00B55C10, "BL 0xB2BB2C"),
        "creator_face_set_item": require_instruction(root_creator_body, 0x00B55C34, "BL 0xCC0444"),
        "randomface_method_entry": instruction(dns_randomface_body, 0x00B2BB2C),
        "creatname_call": require_instruction(root_creator_body, 0x00B55C40, "BL 0xB557DC"),
        "creatname_method_entry": instruction(root_creatname_body, 0x00B557DC),
        "set_linggen_call": require_instruction(root_creator_body, 0x00B55F14, "BL 0xB3F3E4"),
        "set_linggen_second_call": require_instruction(root_creator_body, 0x00B56064, "BL 0xB3F3E4"),
        "set_linggen_method_entry": instruction(person_set_linggen_body, 0x00B3F3E4),
        "addtag_call": require_instruction(root_creator_body, 0x00B5618C, "BL 0xB3F434"),
        "addtag_method_entry": instruction(person_addtag_body, 0x00B3F434),
        "beauty_call": require_instruction(root_creator_body, 0x00B562A0, "BL 0xB56338"),
        "beauty_method_entry": instruction(root_beauty_body, 0x00B56338),
        "addbookeff_call": require_instruction(root_creator_body, 0x00B562CC, "BL 0xB40B9C"),
        "addbookeff_method_entry": instruction(person_addbookeff_body, 0x00B40B9C),
        "addabookeff_call": require_instruction(person_addbookeff_body, 0x00B40DFC, "BL 0xB40E84"),
        "addabookeff_method_entry": instruction(person_addabookeff_body, 0x00B40E84),
        "random_value_call_1": require_instruction(root_creator_body, 0x00B55F1C, "BL 0x16E6848"),
        "random_range_float_call_1": require_instruction(root_creator_body, 0x00B55FFC, "BL 0x16E6724"),
        "random_range_float_call_2": require_instruction(root_creator_body, 0x00B5608C, "BL 0x16E6724"),
        "random_value_call_2": require_instruction(root_creator_body, 0x00B56114, "BL 0x16E6848"),
    }
    random_float_body = method_body(random_dump, "System.Single Range(System.Single minInclusive, System.Single maxInclusive)")
    random_int_body = method_body(random_dump, "System.Int32 Range(System.Int32 minInclusive, System.Int32 maxExclusive)")
    random_value_body = method_body(random_dump, "System.Single get_value()")
    random_wrapper_instructions = {
        "range_float_entry": require_instruction(random_float_body, 0x016E6724, "STP D9, D8, [X31 - 0x30]!"),
        "range_int_entry": require_instruction(random_int_body, 0x016E6780, "STP X22, X21, [X31 - 0x30]!"),
        "value_entry": require_instruction(random_value_body, 0x016E6848, "STP X20, X19, [X31 - 0x20]!"),
    }
    random_call_bodies = {
        "root.creatperson": root_creator_body,
        "root.creatname": root_creatname_body,
        "dns.randomface": dns_randomface_body,
        "person.set_linggen": person_set_linggen_body,
        "person.addtag": person_addtag_body,
        "root.beauty": root_beauty_body,
        "person.addbookeff": person_addbookeff_body,
        "person.addabookeff": person_addabookeff_body,
        "person..ctor": person_ctor_body,
    }
    random_callsite_census = {
        method: direct_unity_random_calls(method_body_text)
        for method, method_body_text in random_call_bodies.items()
    }
    expected_random_callsite_addresses = {
        "root.creatperson": ["0x00B55F1C", "0x00B55FFC", "0x00B5608C", "0x00B56114"],
        "root.creatname": ["0x00B55918", "0x00B559E8"],
        "dns.randomface": [
            "0x00B2BBF4", "0x00B2BC38", "0x00B2BC7C", "0x00B2BCC4", "0x00B2BD08", "0x00B2BD4C",
            "0x00B2BD90", "0x00B2BDB0", "0x00B2BDD0", "0x00B2BDF0", "0x00B2BE10", "0x00B2BE30",
            "0x00B2BE50", "0x00B2BE70", "0x00B2BE90", "0x00B2BEB0", "0x00B2BED0", "0x00B2BEF0",
        ],
        "person.set_linggen": [],
        "person.addtag": [],
        "root.beauty": [],
        "person.addbookeff": [],
        "person.addabookeff": [],
        "person..ctor": [],
    }
    observed_random_callsite_addresses = {
        method: [site["address"] for site in sites]
        for method, sites in random_callsite_census.items()
    }
    if observed_random_callsite_addresses != expected_random_callsite_addresses:
        raise ValueError(f"event81 creator/helper Unity RNG callsites changed: {observed_random_callsite_addresses}")
    if sum(map(len, random_callsite_census.values())) != 24:
        raise ValueError("event81 creator/helper direct Unity RNG callsite census changed")
    event81_generated_creator_evidence = {
        "producer_method": "person.addday()",
        "producer_call_site": "0x00B18938",
        "creator_method": "root.creatperson(System.Int32 type, System.Int32 level)",
        "creator_entry": "0x00B55A30",
        "creator_face_cache": {
            "dictionary": "dns.personsface at static field offset +0x40",
            "key": "the temporary creator person ID in W24",
            "value": "the Int32[22] result returned by dns.randomface(type, person.id)",
            "set_item_method": "Dictionary<Int32, Int32[]>.set_Item",
            "set_item_callsite": "0x00B55C34",
            "saveface_queue": "This root.creatperson body stores the vector in personsface and has no direct root.savenewface call; qsavegame's separately pinned persons_face.sa append path serializes dns.saveface.re at static +0xA8.",
            "persistence_limit": "This separates the generated cache entry from the explicit saveface queue. It does not exclude other writers or establish whether the creator-ID cache entry reaches disk, nor original-app archive acceptance.",
        },
        "arguments": {
            "type": "3 when source.get_sex() != 3; 4 when source.get_sex() == 3",
            "level": "source._linggen (person field +0x80)",
            "caller_x3": "0; not present in the recovered managed signature",
        },
        "confirmed_created_person_field": "creator argument type is stored as person._sex at +0x64",
        "direct_unity_random_callsite_census": {
            "unique_static_callsite_count": 24,
            "by_method": random_callsite_census,
            "random_wrapper_entries": random_wrapper_instructions,
            "interpretation": "24 unique call instructions are present across the creator and its named direct helper methods. Conditional paths and loops mean this is not a per-invocation RNG draw count; dynamic execution and Unity RNG state remain unresolved.",
        },
        "mapped_helper_calls": [
            {"address": "0x00B55B30", "target": "person..ctor() at 0x00B4CA48"},
            {"address": "0x00B55C10", "target": "dns.randomface(type, person.id) at 0x00B2BB2C"},
            {"address": "0x00B55C40", "target": "root.creatname(person, type) at 0x00B557DC"},
            {"address": "0x00B55F14", "target": "person.set_linggen() at 0x00B3F3E4"},
            {"address": "0x00B56064", "target": "person.set_linggen() at 0x00B3F3E4"},
            {"address": "0x00B5618C", "target": "person.addtag() at 0x00B3F434"},
            {"address": "0x00B562A0", "target": "root.beauty() at 0x00B56338"},
            {"address": "0x00B562CC", "target": "person.addbookeff() at 0x00B40B9C"},
            {"address": "0x00B40DFC", "target": "person.addabookeff(book) at 0x00B40E84"},
        ],
        "pinned_instructions": event81_creator_instructions,
        "limitations": [
            "These are static caller inputs and direct callsites, not a dynamic RNG draw count or whole-adday execution order.",
            "The caller's post-creator assignments are separately mapped; dynamic RNG draws inside creator helpers and the generated branch's complete append/exception behavior remain unresolved.",
        ],
    }
    equipment_roll_sites = [0x00B1B828, 0x00B1B89C, 0x00B1B910, 0x00B1B984, 0x00B1B9F8]
    equipment_skip_branches = [
        (0x00B1B834, "B.PL 0xB1B898"), (0x00B1B8A8, "B.PL 0xB1B90C"),
        (0x00B1B91C, "B.PL 0xB1B980"), (0x00B1B990, "B.PL 0xB1B9F4"),
        (0x00B1BA04, "B.PL 0xB1BA68"),
    ]
    equipment_create_sites = [0x00B1B868, 0x00B1B8DC, 0x00B1B950, 0x00B1B9C4, 0x00B1BA38]
    equipment_owner_sites = [0x00B1B880, 0x00B1B8F4, 0x00B1B968, 0x00B1B9DC, 0x00B1BA50]
    equipment_assign_sites = [0x00B1B894, 0x00B1B908, 0x00B1B97C, 0x00B1B9F0, 0x00B1BA64]
    equipment_type_load_sites = [0x00B1B860, 0x00B1B8D4, 0x00B1B948, 0x00B1B9BC, 0x00B1BA30]
    equipment_rng_calls = []
    for roll_site, (branch_site, branch), create_site, owner_site, assign_site, type_site in zip(
        equipment_roll_sites, equipment_skip_branches, equipment_create_sites,
        equipment_owner_sites, equipment_assign_sites, equipment_type_load_sites
    ):
        equipment_rng_calls.extend(direct_unity_random_calls(
            f"0x{roll_site:08X} {instruction(person_body, roll_site)}"
        ))
        require_instruction(person_body, branch_site - 8, "FMOV S1, 0.5")
        require_instruction(person_body, branch_site, branch)
        require_instruction(person_body, create_site, "BL 0xB76BF0")
        require_instruction(person_body, create_site - 0x10, "LDR W1, [X20 + 0xD8]")
        require_instruction(person_body, create_site - 0x0C, "MOVN W2, 0x0")
        require_instruction(person_body, type_site, f"MOVZ W3, 0x{equipment_type_load_sites.index(type_site):X}")
        require_instruction(person_body, owner_site - 8, "MOVN W1, 0x1")
        require_instruction(person_body, owner_site, "BL 0xB342DC")
        require_instruction(person_body, assign_site - 0x10, "LDR W2, [X21 + 0x10]")
        require_instruction(person_body, assign_site - 8, f"MOVZ W1, 0x{equipment_type_load_sites.index(type_site):X}")
        require_instruction(person_body, assign_site, "BL 0xB3F4B0")

    def pinned_random_call(body: str, address: int) -> dict[str, str]:
        return direct_unity_random_calls(f"0x{address:08X} {instruction(body, address)}")[0]

    event81_postcreator_random_sites = [0x00B189A0, 0x00B189DC, 0x00B1B7C4, *equipment_roll_sites]
    event81_postcreator_random_calls = [pinned_random_call(person_body, address) for address in event81_postcreator_random_sites]
    root_guestevent_random_calls = direct_unity_random_calls(root_guestevent_body)
    native_face_save_queue_evidence = {
        "method": "root.savenewface(System.Int32[] face)",
        "event81_callsite": "0x00B18988",
        "event81_input": "The created person's generated 22-slot appearance vector; slot 0 is the native person ID.",
        "serialization": "JsonUtility.ToJson(face), called at 0x00B61D7C.",
        "queue_field": "dns.saveface is mylist<String> at static field offset +0xA8; mylist<T>.re is List<T> at field offset +0x0.",
        "append": "List<String>.Add is called at 0x00B61DBC after the wrapper/List null guards.",
        "direct_callsite_census": {
            "count": len(face_save_callsite_census),
            "dump_scope": "All current Cpp2IL ISIL text dumps; exact callsite and owner census checked against pinned person/root/loadgame dumps.",
            "callers": face_save_callsite_census,
            "unmodeled_callers": unmodeled_face_save_callers,
        },
        "verified_creator_routes": face_queue_creator_routes,
        "partially_modeled_routes": face_queue_partial_routes,
        "person_adday_missing_face_route": adday_missing_face_route,
        "existing_adday_face_requeue_routes": existing_adday_face_requeue_routes,
        "qsavegame_flush": qsavegame_face_flush,
        "persons_face_load_semantics": persons_face_load_semantics,
        "loadgame_face_restore_route": loadgame_face_restore_route,
        "disstartgame_founder_face_route": disstartgame_founder_face_route,
        "verified_deferred_routes": [championship_deferred_face_route],
        "archive_projection": "Replica appends valid explicit nativeFaceSaveQueue snapshots in recorded order, including repeated IDs and changed vectors for the same ID. Mapped creator, import/restore, founder, and confirmed championship routes feed this queue; legacy boolean-only saves retain a one-vector-per-person fallback. The archive projection uses json-string encoding only when the source persons_face table format is confirmed.",
        "unverified": "Unwired or partial savenewface callers, malformed/missing parent vectors on the beanface path, exact native exception messages/stack traces, missing-field/malformed JSON deserialization, original-app ZIP acceptance/reload, exact startup founder vector sourcing, the branch predicates and RNG order of the two classified adday postprocessing routes, and deferred championship decision timing remain unresolved. The root.loadgame missing-key path now has pinned null-to-empty-string serialization and queue append evidence; load duplicate-row precedence, native exception type names for null-reference/empty-array branches, local error.name mapping, and qsavegame append/clear calls are also hash-pinned or regression-tested. This does not prove original-app runtime acceptance or full game equivalence.",
    }
    expected_guestevent_random_addresses = [
        "0x00B85B7C", "0x00B85BA0", "0x00B85C04", "0x00B85C20", "0x00B85C50", "0x00B85C74",
        "0x00B85CBC", "0x00B85D04", "0x00B85D80", "0x00B85DDC", "0x00B85E3C", "0x00B85E84",
        "0x00B85ED0", "0x00B85F18", "0x00B85F60", "0x00B85FAC", "0x00B85FF4", "0x00B86040",
        "0x00B86088",
    ]
    if [call["address"] for call in root_guestevent_random_calls] != expected_guestevent_random_addresses:
        raise ValueError("root.guestevent direct Unity RNG callsites changed")
    event81_postcreator_instructions = {
        "generated_id_dictionary_lookup": require_instruction(person_body, 0x00B18974, "BL 0xCC027C"),
        "dictionary_get_item_entry": instruction(dictionary_get_item_body, 0x00CC027C),
        "save_created_person_face": require_instruction(person_body, 0x00B18988, "BL 0xB61CF4"),
        "save_face_method_entry": instruction(root_save_new_face_body, 0x00B61CF4),
        "save_face_json_serialize": require_instruction(root_save_new_face_body, 0x00B61D7C, "BL 0x173EC80"),
        "save_face_dns_wrapper_field": require_instruction(root_save_new_face_body, 0x00B61D9C, "LDR X8, [X8 + 0xA8]"),
        "save_face_inner_list_field": require_instruction(root_save_new_face_body, 0x00B61DA4, "LDR X0, [X8 + 0x10]"),
        "save_face_list_add": require_instruction(root_save_new_face_body, 0x00B61DBC, "BL 0xB29F14"),
        "family_range": require_instruction(person_body, 0x00B189A0, "BL 0x16E6724"),
        "family_range_min": require_instruction(person_body, 0x00B18998, "FMOV S0, 4"),
        "family_range_max_low": require_instruction(person_body, 0x00B1898C, "MOVZ W8, 0xAE14"),
        "family_range_max_high": require_instruction(person_body, 0x00B18990, "MOVK W8, 0x40DF0000"),
        "family_range_truncate": require_instruction(person_body, 0x00B189A4, "FCVTZS W8, S0"),
        "set_family": require_instruction(person_body, 0x00B189C4, "BL 0xB3F424"),
        "copy_source_level_l": require_instruction(person_body, 0x00B189C8, "LDR W1, [X19 + 0xD8]"),
        "set_initial_level_l": require_instruction(person_body, 0x00B189D4, "BL 0xB40150"),
        "level_adjust_random_value": require_instruction(person_body, 0x00B189DC, "BL 0x16E6848"),
        "increase_threshold": require_instruction(person_body, 0x00B189E8, "MOVK X8, 0x3FD30000"),
        "increase_threshold_branch": require_instruction(person_body, 0x00B189F4, "B.PL 0xB1B724"),
        "increase_level_by_one": require_instruction(person_body, 0x00B18A00, "ADD W1, W8, 0x1"),
        "increase_level_cap_check": require_instruction(person_body, 0x00B18A14, "CMP W8, 0x9"),
        "decrease_threshold_low": require_instruction(person_body, 0x00B1B724, "ORR X8, X31, 0x3333333333333333"),
        "decrease_threshold_high": require_instruction(person_body, 0x00B1B728, "MOVK X8, 0x3FE30000"),
        "decrease_threshold_branch": require_instruction(person_body, 0x00B1B734, "B.PL 0xB1B768"),
        "decrease_level_by_one": require_instruction(person_body, 0x00B1B740, "SUB W1, W8, 0x1"),
        "decrease_level_floor_check": require_instruction(person_body, 0x00B1B754, "TBZ X8, 0x1F, 0xB1B768"),
        "decrease_level_floor_zero": require_instruction(person_body, 0x00B1B75C, "MOVZ W1, 0x0"),
        "set_live_true": require_instruction(person_body, 0x00B1B774, "BL 0xB3F0C0"),
        "set_live_value": require_instruction(person_body, 0x00B1B76C, "MOVZ W1, 0x1"),
        "set_guest_true": require_instruction(person_body, 0x00B1B784, "BL 0xB402AC"),
        "set_guest_value": require_instruction(person_body, 0x00B1B77C, "MOVZ W1, 0x1"),
        "set_level_s_two": require_instruction(person_body, 0x00B1B794, "BL 0xB40210"),
        "set_level_s_value": require_instruction(person_body, 0x00B1B78C, "MOVZ W1, 0x2"),
        "agemax_call": require_instruction(person_body, 0x00B1B7A0, "BL 0xB40AAC"),
        "age_range_min": require_instruction(person_body, 0x00B1B7A8, "MOVZ W8, 0xCCCD"),
        "age_range_max": require_instruction(person_body, 0x00B1B7B4, "MOVZ W8, 0x999A"),
        "age_random_range": require_instruction(person_body, 0x00B1B7C4, "BL 0x16E6724"),
        "age_factor_sixty_percent": require_instruction(person_body, 0x00B1B7D0, "MOVK X8, 0x3FE30000"),
        "age_calculation_truncate": require_instruction(person_body, 0x00B1B7E4, "FCVTZS W8, D0"),
        "set_calculated_age": require_instruction(person_body, 0x00B1B804, "BL 0xB3F384"),
        "age_minimum_check": require_instruction(person_body, 0x00B1B810, "B.GT 0xB1B824"),
        "age_minimum_fifteen": require_instruction(person_body, 0x00B1B818, "MOVZ W1, 0xF"),
        "set_age_minimum": require_instruction(person_body, 0x00B1B820, "BL 0xB3F384"),
        "guestevent_person_argument": require_instruction(person_body, 0x00B1BA90, "MOV X1, X20"),
        "guestevent_call": require_instruction(person_body, 0x00B1BA98, "BL 0xB85B28"),
        "guestevent_entry": instruction(root_guestevent_body, 0x00B85B28),
        "createquip_entry": instruction(root_createquip_body, 0x00B76BF0),
        "equip_set_owner_entry": instruction(equip_set_owner_body, 0x00B342DC),
        "person_setequip_entry": instruction(person_set_equip_body, 0x00B3F4B0),
    }
    event81_generated_postprocessing = {
        "method": "person.adday() continuation after the 0x00B18938 root.creatperson call",
        "known_effects": [
            "Looks up the created person by ID and calls root.savenewface; the face vector is serialized and queued in dns.saveface.re (see native_face_save_queue evidence).",
            "Sets fami to trunc(Random.Range(4, 6.99)).",
            "Copies source level_l; a single Random.value increments it when <0.3 (cap 8), decrements it when >=0.3 and <0.6 (floor 0), and otherwise leaves it unchanged.",
            "Sets live=true, guest=true, and level_s=2.",
            "Sets age to trunc(agemax * 0.6 * Random.Range(0.8, 1.2)); age is raised to 15 if lower.",
            "For each equipment category 0-4, independently rolls Random.value <0.5; success calls root.createquip(level_l, -1, category), sets item owner to -1, then calls person.setequip(category, item.id).",
            "Calls root.guestevent(person) after the equipment routes.",
        ],
        "native_face_save_queue": native_face_save_queue_evidence,
        "equipment_categories": [
            {"category": index, "random_value_call": f"0x{equipment_roll_sites[index]:08X}", "createquip_call": f"0x{equipment_create_sites[index]:08X}", "set_owner_call": f"0x{equipment_owner_sites[index]:08X}", "setequip_call": f"0x{equipment_assign_sites[index]:08X}"}
            for index in range(5)
        ],
        "direct_random_callsite_census": {
            "adday_postcreator": event81_postcreator_random_calls,
            "root_guestevent": root_guestevent_random_calls,
            "adday_postcreator_static_site_count": len(event81_postcreator_random_calls),
            "guestevent_static_site_count": len(root_guestevent_random_calls),
            "interpretation": "Static call instructions, not a per-invocation draw count; equipment routes are conditional and root.guestevent has its own branches. root.createquip transitive draws and whole-adday RNG state/order remain unresolved.",
        },
        "pinned_instructions": event81_postcreator_instructions,
        "limitations": [
            "The mapped generated-guest creator and post-creator fields plus the dns.saveface.re queue append are integrated. Explicit queue snapshots retain their local order and repeated-ID history; partial/unwired savenewface routes, duplicate-row reload behavior, original-app acceptance, whole-adday Unity RNG state, and transitive root.createquip draw parity remain unverified.",
        ],
    }
    segments = macho_segments(binary)
    guest_route_array_typeinfo_va = add_target(
        binary, 0x00B20F54, 8, adrp_target(binary, 0x00B20F50, 8),
    )
    guest_route_array_typeinfo_offset = file_offset_for_va(segments, guest_route_array_typeinfo_va, 8)
    guest_route_array_typeinfo_usage = struct.unpack_from("<Q", binary, guest_route_array_typeinfo_offset)[0]
    guest_route_array_typeinfo_kind = (guest_route_array_typeinfo_usage & 0xE0000000) >> 29
    if guest_route_array_typeinfo_va != 0x01E34250 or guest_route_array_typeinfo_kind != 1:
        raise ValueError(
            "guest route String[] typeinfo target or metadata-usage kind changed: "
            f"{guest_route_array_typeinfo_va:#x}, kind {guest_route_array_typeinfo_kind}"
        )
    guest_route_key = decode_global_string(
        binary, metadata, segments, "event81_generated_guest_route_key",
        (0x00B20F6C, 0x00B20F70, 8, 0x01E6AF60, "event34"),
    )
    event81_guest_routing_instructions = {
        "candidate_guest_field": require_instruction(person_body, 0x00B20F2C, "LDRB W9, [X20 + 0x158]"),
        "guest_false_routes_to_event81_builder": require_instruction(person_body, 0x00B20F38, "TBZ X9, 0x0, 0xB219A4"),
        "guest_true_falls_through_to_alternate_builder": require_instruction(person_body, 0x00B20F3C, "CBNZ W8, 0xB20F48"),
        "guest_route_array_typeinfo_page_cpp2il_display": require_instruction(person_body, 0x00B20F50, "ADRP X8, 0x1314000"),
        "guest_route_array_typeinfo_address_cpp2il_display": require_instruction(person_body, 0x00B20F54, "ADD X8, X8, 0x250"),
        "guest_route_key_page_cpp2il_display": require_instruction(person_body, 0x00B20F6C, "ADRP X8, 0x134A000"),
        "guest_route_key_address_cpp2il_display": require_instruction(person_body, 0x00B20F70, "ADD X8, X8, 0xF60"),
        "guest_route_key_element0_index": require_instruction(person_body, 0x00B20F7C, "MOVZ X1, 0x0"),
        "guest_route_key_element0_set": require_instruction(person_body, 0x00B20F80, "BL 0x9465BC"),
        "guest_route_source_id_receiver": require_instruction(person_body, 0x00B20F84, "ADD X0, X19, 0x28"),
        "guest_route_source_id_to_string": require_instruction(person_body, 0x00B20F8C, "BL 0xF5955C"),
        "guest_route_source_id_element_index": require_instruction(person_body, 0x00B20F98, "MOVZ W1, 0x1"),
        "guest_route_source_id_element_set": require_instruction(person_body, 0x00B20F9C, "BL 0x9465BC"),
        "guest_route_candidate_id_receiver": require_instruction(person_body, 0x00B20FA0, "ADD X0, X31, 0x64"),
        "guest_route_candidate_id_to_string": require_instruction(person_body, 0x00B20FA8, "BL 0xF5955C"),
        "guest_route_candidate_id_element_index": require_instruction(person_body, 0x00B20FB4, "MOVZ W1, 0x2"),
        "guest_route_candidate_id_element_set": require_instruction(person_body, 0x00B20FB8, "BL 0x9465BC"),
        "guest_route_array_length": require_instruction(person_body, 0x00B20F5C, "MOVZ W1, 0x3"),
        "guest_route_addevent": require_instruction(person_body, 0x00B20FCC, "BL 0xBD5900"),
        "event81_non_guest_addevent": require_instruction(person_body, 0x00B21A34, "BL 0xBD5900"),
    }
    event81_generated_guest_routing = {
        "person_guest_field": "person._guest at +0x158",
        "routing": {
            "guest_false": "branches to 0x00B219A4 and reaches the event81 non-guest producer at 0x00B21A34",
            "guest_true": "falls through to a three-element String[] producer at 0x00B20F3C and root.addevent at 0x00B20FCC",
        },
        "guest_route_array_typeinfo": {
            "global_va": hex(guest_route_array_typeinfo_va),
            "encoded_usage": hex(guest_route_array_typeinfo_usage),
            "usage_kind": guest_route_array_typeinfo_kind,
            "note": "Raw ARM64 ADRP/ADD resolves the String[] typeinfo cell used by newarr; Cpp2IL's displayed page target is not the raw binary target.",
        },
        "guest_route_literal": {
            **guest_route_key,
            "raw_arm64_words": {
                "0x00B20F6C": hex(instruction_word(binary, segments, 0x00B20F6C)),
                "0x00B20F70": hex(instruction_word(binary, segments, 0x00B20F70)),
            },
        },
        "payload": ["event34", "person.id.ToString()", "current [SP+0x64] candidate id.ToString()"],
        "queue_dispatch": "root.dayevent's event34 dispatcher and callbacks 35/36 are mapped in native-autorecruitment-analysis.json; the existing nativeGuestRelationshipProposalModal consumes this event34 queue.",
        "pinned_instructions": event81_guest_routing_instructions,
        "limitations": [
            "root.checklive excludes guest records from dns.persons0; the generated guest now enters this event34 route from the mapped event81 creator path. Unity RNG state/order, complete adday execution parity, and the native root.events array's full payload representation remain incomplete.",
        ],
    }
    if "public static Dictionary<Int32, person> persons; //Field offset: 0x30" not in dns_fields:
        raise ValueError("dns.persons field type or offset changed")
    dictionary_body = method_body(dictionary_raw.decode("utf-8"), "System.Boolean ContainsKey(TKey key)")
    require_instruction(dictionary_body, 0x00CC0DE4, "STP X26, X25, [X31 - 0x50]!")
    list_contains_body = method_body(list_raw.decode("utf-8"), "System.Boolean Contains(T item)")
    require_instruction(list_contains_body, 0x00D028EC, "STP X26, X25, [X31 - 0x50]!")
    list_remove_at_body = method_body(list_raw.decode("utf-8"), "System.Void RemoveAt(System.Int32 index)")
    require_instruction(list_remove_at_body, 0x00D04938, "STP X26, X25, [X31 - 0x50]!")
    localization = json.loads(localization_raw)
    event113_preselector_tag4_page = adrp_target(binary, 0x00B0DDDC, 8)
    event113_preselector_tag4_va = event113_preselector_tag4_page + 0x520
    event113_preselector_tag4_offset = file_offset_for_va(segments, event113_preselector_tag4_va, 8)
    event113_preselector_tag4_threshold = struct.unpack_from(
        "<d", binary, event113_preselector_tag4_offset,
    )[0]
    event113_threshold_page = adrp_target(binary, 0x00B0DEC0, 8)
    event113_threshold_va = event113_threshold_page + 0x530
    event113_threshold_offset = file_offset_for_va(segments, event113_threshold_va, 8)
    event113_threshold = struct.unpack_from("<d", binary, event113_threshold_offset)[0]
    if event113_preselector_tag4_page != event113_threshold_page:
        raise ValueError("event113 tag-4 preselector thresholds no longer share their native page")
    if event113_preselector_tag4_threshold != 1 / 3600:
        raise ValueError(
            f"event113 tag-4 preselector threshold changed: {event113_preselector_tag4_threshold!r}"
        )
    if event113_threshold != 1 / 36000:
        raise ValueError(f"event113 Random.value threshold changed: {event113_threshold!r}")
    event113_preselector_instructions = {
        "tags_list": require_instruction(person_body, 0x00B1C3B8, "LDR X0, [X19 + 0xC0]"),
        "tags_contains_four_argument": require_instruction(person_body, 0x00B1C3C4, "MOVZ W8, 0x4"),
        "tags_contains_four": require_instruction(person_body, 0x00B1C3D0, "BL 0xD028EC"),
        "random_value_call": require_instruction(person_body, 0x00B1C3DC, "BL 0x16E6848"),
        "select_tag_dependent_threshold": require_instruction(
            person_body, 0x00B1C3E8, "FCSEL D1, D10, D9, NE",
        ),
        "threshold_compare": require_instruction(person_body, 0x00B1C3EC, "FCMP D1, D0"),
        "preselector_miss_branch": require_instruction(person_body, 0x00B1C3F0, "B.LE 0xB1C474"),
        "pet_id_field": require_instruction(person_body, 0x00B1C3F4, "LDR W8, [X19 + 0xDC]"),
        "pet_minus_one_test": require_instruction(person_body, 0x00B1C3F8, "ADDS W31, W8, 0x1"),
        "pet_minus_one_branch": require_instruction(person_body, 0x00B1C3FC, "B.EQ 0xB1C474"),
        "flags_contains_one": require_instruction(person_body, 0x00B1C418, "BL 0xD028EC"),
        "flags_contains_one_branch": require_instruction(person_body, 0x00B1C41C, "TBNZ X0, 0x0, 0xB1C474"),
        "persons_dictionary": require_instruction(person_body, 0x00B1C438, "LDR X0, [X8 + 0x30]"),
        "pet_lookup": require_instruction(person_body, 0x00B1C45C, "BL 0xCC027C"),
        "pet_age": require_instruction(person_body, 0x00B1C468, "LDR W8, [X8 + 0x6C]"),
        "pet_age_threshold": require_instruction(person_body, 0x00B1C46C, "CMP W8, 0xF"),
        "pet_age_exit_branch": require_instruction(person_body, 0x00B1C470, "B.GE 0xB1E1B4"),
    }
    if instruction_word(binary, segments, 0x00B0DDDC) != 0xB0007C68:
        raise ValueError("event113 tag-4 preselector threshold ADRP instruction changed")
    if instruction_word(binary, segments, 0x00B0DDE0) != 0xFD42910A:
        raise ValueError("event113 tag-4 preselector threshold LDR D10 instruction changed")
    event113_producer_instructions = {
        "random_value_call": require_instruction(person_body, 0x00B1C478, "BL 0x16E6848"),
        "random_threshold_compare": require_instruction(person_body, 0x00B1C480, "FCMP D0, D9"),
        "threshold_miss_branch": require_instruction(person_body, 0x00B1C484, "B.PL 0xB1C4B4"),
        "flags_list": require_instruction(person_body, 0x00B1C488, "LDR X0, [X19 + 0xE0]"),
        "flags_contains_argument": require_instruction(person_body, 0x00B1C494, "MOVZ W8, 0x1"),
        "flags_contains_one": require_instruction(person_body, 0x00B1C4A0, "BL 0xD028EC"),
        "flags_miss_branch": require_instruction(person_body, 0x00B1C4A4, "TBZ X0, 0x0, 0xB1C4B4"),
        "partner_field": require_instruction(person_body, 0x00B1C4A8, "LDR W8, [X19 + 0xA4]"),
        "partner_minus_one_test": require_instruction(person_body, 0x00B1C4AC, "ADDS W31, W8, 0x1"),
        "partner_minus_one_branch": require_instruction(person_body, 0x00B1C4B0, "B.EQ 0xB1E0F8"),
        "set_onevent_value": require_instruction(person_body, 0x00B1E0F8, "MOVZ W8, 0x1"),
        "set_onevent_field": require_instruction(person_body, 0x00B1E0FC, "STRB W8, [X19 + 0x13C]"),
        "clear_friends_call": require_instruction(person_body, 0x00B1E1AC, "BL 0xB40900"),
    }
    if instruction_word(binary, segments, 0x00B0DEC0) != 0xB0007C68:
        raise ValueError("event113 random threshold ADRP instruction changed")
    if instruction_word(binary, segments, 0x00B0DEC4) != 0xFD429909:
        raise ValueError("event113 random threshold LDR D9 instruction changed")
    event113_producer_evidence = {
        "method": "person.addday()",
        "eligibility": [
            "Random.value < 1/36000",
            "person.flags.Contains(1)",
            "person.partner == -1",
        ],
        "random_threshold": {
            "register": "D9",
            "value": event113_threshold,
            "fraction": "1/36000",
            "data_va": f"0x{event113_threshold_va:08X}",
            "source_instructions": {"page": "0x00B0DEC0", "load": "0x00B0DEC4"},
        },
        "preselector": {
            "random_value_call": "0x00B1C3DC",
            "thresholds": {
                "tag4_present": {
                    "register": "D10",
                    "value": event113_preselector_tag4_threshold,
                    "fraction": "1/3600",
                    "data_va": f"0x{event113_preselector_tag4_va:08X}",
                    "source_instructions": {"page": "0x00B0DDDC", "load": "0x00B0DDE0"},
                },
                "tag4_absent": {
                    "register": "D9",
                    "value": event113_threshold,
                    "fraction": "1/36000",
                    "data_va": f"0x{event113_threshold_va:08X}",
                    "source_instructions": {"page": "0x00B0DEC0", "load": "0x00B0DEC4"},
                },
            },
            "flow": [
                "The preselector Random.value call occurs before the 1/36000 event113 roll.",
                "FCSEL D1, D10, D9, NE selects 1/3600 when tags.Contains(4), otherwise 1/36000; a preselector miss branches directly to the event113 roll.",
                "On a preselector hit, _pet == -1 or flags.Contains(1) branches directly to the event113 roll.",
                "Only when _pet != -1 and flags lacks 1 does the producer look up _pet and compare its age; age >= 15 branches to 0x00B1E1B4 and skips the event113 roll.",
            ],
            "pinned_instructions": event113_preselector_instructions,
        },
        "payload": ["event113", "person.id.ToString()", "person._pet.ToString()"],
        "post_enqueue": "person.blankfriends() at 0x00B1E1AC",
        "pinned_instructions": event113_producer_instructions,
    }

    string_sites = {
        "event81_dispatch_key": (0x00B93FB4, 0x00B93FB8, 8, 0x01E6AF80, "event81"),
        "event81_name_template": (0x00B94070, 0x00B94074, 21, 0x01E6E478, "name"),
        "event81_prefix": (0x00B940C0, 0x00B940C4, 8, 0x01E6B898, "eventt810"),
        "event81_suffix": (0x00B9412C, 0x00B94130, 8, 0x01E6B8A0, "eventt811"),
        "event113_dispatch_key": (0x00B94460, 0x00B94464, 8, 0x01E6AF48, "event113"),
        "event113_name_template": (0x00B9459C, 0x00B945A0, 21, 0x01E6E478, "name"),
        "event113_prefix": (0x00B945E4, 0x00B945E8, 8, 0x01E6B040, "eventt1130"),
        "event113_suffix": (0x00B94650, 0x00B94654, 8, 0x01E6B048, "eventt1131"),
    }
    decoded_strings = {
        name: decode_global_string(binary, metadata, segments, name, site)
        for name, site in string_sites.items()
    }

    pinned_instructions = {
        "event81_mismatch_routes_to_event113": require_instruction(body, 0x00B93FD0, "CBZ W8, 0xB94438"),
        "event113_mismatch_routes_to_following_dispatch": require_instruction(body, 0x00B9447C, "CBZ W8, 0xB94888"),
        "event81_payload_name_id": require_instruction(body, 0x00B93FFC, "LDR X0, [X8 + 0x28]"),
        "event81_payload_second_id": require_instruction(body, 0x00B94038, "LDR X0, [X8 + 0x30]"),
        "event113_payload_name_id": require_instruction(body, 0x00B944A8, "LDR X0, [X8 + 0x28]"),
        "event113_payload_second_id": require_instruction(body, 0x00B944E8, "LDR X0, [X8 + 0x30]"),
        "event81_accept_callback": require_instruction(body, 0x00B94178, "MOVZ W9, 0x51"),
        "event81_decline_callback": require_instruction(body, 0x00B941BC, "MOVZ W9, 0x52"),
        "event113_accept_callback": require_instruction(body, 0x00B9469C, "MOVZ W9, 0x71"),
        "event113_decline_callback": require_instruction(body, 0x00B946E0, "MOVZ W9, 0x72"),
        "event113_first_predicate": require_instruction(body, 0x00B9453C, "CBZ W0, 0xB937D8"),
        "event113_first_dictionary_receiver": require_instruction(body, 0x00B9451C, "LDR X0, [X8 + 0x30]"),
        "event113_first_key_argument": require_instruction(body, 0x00B94530, "STR W21, [X31 + 0x58]"),
        "event113_first_contains_key_call": require_instruction(body, 0x00B94538, "BL 0xCC0DE4"),
        "event113_second_predicate": require_instruction(body, 0x00B94570, "CBZ W0, 0xB937D8"),
        "event113_second_dictionary_receiver": require_instruction(body, 0x00B94558, "LDR X0, [X8 + 0x30]"),
        "event113_second_key_argument": require_instruction(body, 0x00B94564, "STR W20, [X31 + 0x58]"),
        "event113_second_contains_key_call": require_instruction(body, 0x00B9456C, "BL 0xCC0DE4"),
        "event113_missing_payload_events_list": require_instruction(body, 0x00B937D8, "LDR X0, [X19 + 0xD0]"),
        "event113_missing_payload_remove_index_zero": require_instruction(body, 0x00B937E4, "MOVZ W1, 0x0"),
        "event113_missing_payload_remove_event": require_instruction(body, 0x00B937E8, "BL 0xD04938"),
        "event113_missing_payload_resume_dayevent": require_instruction(body, 0x00B937F0, "BL 0xB93298"),
    }

    resource_keys = ["eventt810", "eventt811", "eventt1130", "eventt1131"]
    resource_values = {key: localization.get(key) for key in resource_keys}
    expected_values = {
        "eventt810": "和",
        "eventt811": "情投意合，意欲結為道侣，是否同意？",
        "eventt1130": "和",
        "eventt1131": "日夜相處，漸生情愫，意欲結為道侶，是否同意呢？",
    }
    if resource_values != expected_values:
        raise ValueError(f"Prompt localization values changed: {resource_values}")

    report = {
        "status": "PASS_HASH_PINNED_EVENT81_EVENT113_PROMPTS_AND_EVENT113_PRODUCER_GATE",
        "authority": "shipped-artifact static analysis",
        "source_hashes": hashes,
        "method": "root.dayevent()",
        "prompt_builders": {
            "event81": {
                "input_array": "root.events[0] String[]",
                "name_ids": [1, 2],
                "segments": ["name{payload[1]}", "eventt810", "name{payload[2]}", "eventt811"],
                "callback_event_ids": {"accept": 81, "decline": 82},
                "resources": {key: resource_values[key] for key in ("eventt810", "eventt811")},
                "producer_selection": {
                    "evidence_report": "research/evidence/native-autorecruitment-analysis.json",
                    "adday_entry_gates": event81_candidate_search["adday_entry_gates"],
                    "branch": event81_candidate_search["generated_person_branch"],
                    "append_gate": event81_candidate_search["event81_append_gate"],
                },
                "partner_projection": {
                    "native_event_field": "person.partner (+0xA4)",
                    "replica_field": "partnerId, gated by nativePartnerKnown",
                    "separate_field": "person._partner0 (+0x164) -> partner0",
                    "unpartnered_sentinel": -1,
                },
                "limitations": ["The persons0 scan branch, type-2 relation filter, cleanup calls, and append gates are integrated. The generated guest's mapped creator fields, post-creator age/family/level/equipment-selection flow, guestevent schedule slice, event34 queue route, and dns.saveface.re face-vector append are integrated with explicit partial-coverage markers. Explicit queue snapshots retain insertion order and repeated IDs; partial/unwired face callers, null/empty/malformed face-row exception semantics, exact Unity RNG state and the 135-callsite pre-selector region remain unresolved, along with transitive createquip draw parity, event expiry effects, missing-record/null exception behavior, and original-app interaction/render parity."],
            },
            "event113": {
                "input_array": "root.events[0] String[]",
                "name_ids": [1, 2],
                "segments": ["name{payload[1]}", "eventt1130", "name{payload[2]}", "eventt1131"],
                "callback_event_ids": {"accept": 113, "decline": 114},
                "resources": {key: resource_values[key] for key in ("eventt1130", "eventt1131")},
                "eligibility_predicates": {
                    "dictionary": "dns.persons (Dictionary<Int32, person>, field offset 0x30)",
                    "checks": [
                        {"payload_index": 1, "key_register": "W21", "call": "Dictionary<Int32, person>.ContainsKey at 0x00CC0DE4", "false_branch": "0x00B937D8"},
                        {"payload_index": 2, "key_register": "W20", "call": "Dictionary<Int32, person>.ContainsKey at 0x00CC0DE4", "false_branch": "0x00B937D8"},
                    ],
                },
                "invalid_payload_disposition": {
                    "events_field": "root.events: List<String[]> at field offset 0xD0",
                    "missing_person_key_branch": "0x00B937D8",
                    "remove_index": 0,
                    "remove_method": "List<String[]>.RemoveAt(System.Int32) at 0x00D04938",
                    "resume_dispatch": "root.dayevent() at 0x00B93298",
                    "pinned_instructions": {
                        key: value for key, value in pinned_instructions.items()
                        if key.startswith("event113_missing_payload_")
                    },
                },
                "pet_value_projection": {
                    "native_field": "person._pet (+0xDC)",
                    "replica_field": "nativePersonType, gated by nativePersonTypeKnown",
                },
                "producer_gate": event113_producer_evidence,
                "limitations": ["The producer and missing-key skip are modeled as an isolated callable slice, not wired into the shared advanceSeason RNG stream; exact executed call order across surrounding adday branches, missing non-sentinel pet-record exception behavior, and original-app event replay remain unverified."],
            },
        },
        "event113_producer_gate": event113_producer_evidence,
        "event81_generated_person_creator": event81_generated_creator_evidence,
        "event81_generated_person_postprocessing": event81_generated_postprocessing,
        "event81_generated_person_guest_routing": event81_generated_guest_routing,
        "decoded_string_literals": decoded_strings,
        "pinned_instructions": pinned_instructions,
        "prototype_integration": {
            "prompt_display_module": "src/native-event81-113-display.mjs",
            "modal_entrypoint": "src/main.mjs nativeRelationshipProposalModal",
            "choice_resolution": "src/game.mjs resolveNativeRelationshipProposal",
            "event81_generated_guest_route": {
                "runtime_helper": "src/game.mjs createNativeEvent81GeneratedGuest",
                "creation_result": "generated-guest-event34-pending",
                "creator_callsite": "0x00B18938",
                "guest_route_callsite": "0x00B20FCC",
                "advance_season_summary": "nativeEvent81GeneratedGuests",
                "callback_role_projection": "Replica inference: resolveNativeGuestRelationshipProposal selects the joining guest from the two participant guest flags, covering the event81 route where the generated guest is the second participant; unresolved equal/unknown guest flags stop safely. Native callback-role equivalence is not runtime-confirmed.",
                "coverage": "Mapped creator fields, post-creator family/level/age/equipment loop, guestevent scheduling slice, event34 prompt queue, role-aware callbacks, and guarded persons_face projection across five direct creator routes plus the deferred championship decision route are integrated; explicit queue snapshots preserve append order and repeated IDs, and local import rejects absent/null decoded vectors and empty arrays with error names matching the pinned native NullReferenceException/IndexOutOfRangeException branches, while missing-field/malformed JSON deserialization, exact messages/stacks, partial/unwired callers, original-app ZIP acceptance/reload, and full native RNG remain partial.",
            },
            "status": "PARTIAL_EVENT81_SCAN_SELECTOR_CREATOR_POSTCREATOR_AND_GUEST_EVENT34_INTEGRATED; five direct generated-person routes plus the deferred championship decision route now project savenewface vectors into guarded persons_face save rows; the 15-callsite census is fully classified (five verified, nine partial, one deferred, zero unmodeled), while partial routes still lack exact trigger or side-effect semantics, including two adday postprocessing routes now pinned in evidence; qsavegame append/clear and persons_face duplicate-row last-write-wins load precedence are hash-pinned, explicit queue snapshots preserve local order/repeated IDs, and serialized persons_face rows with missing/null/empty vectors fail closed before prototype import, while a missing dictionary key queues its pinned empty-string serialization, but exact native exception details, malformed JSON, original-app acceptance, the 135-callsite pre-selector region, Unity-wide RNG state, transitive createquip draw parity, event expiry effects, and event81 callback parity remain incomplete; event113 tag-dependent preselector, rarity/flag/partner gate, conditional pet-age exit, blankfriends traversal, and missing-pet dispatch skip are modeled as an isolated helper; shared advanceSeason RNG placement remains unresolved; original-app UI and replay parity are not established",
        },
        "overall_gameplay_equivalence": "NOT_ESTABLISHED",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: hash-pinned event81/event113 prompts written to {OUTPUT}")


if __name__ == "__main__":
    main()
