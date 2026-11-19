#!/usr/bin/env python3
"""Pin the same-build JsonUtility result and save-queue path for a missing face."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_calendar import metadata_literal  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
)

ROOT_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LOADGAME_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt"
JSONUTILITY_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.JSONSerializeModule/UnityEngine/JsonUtility.txt"
DNS_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
MYLIST_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mylist`1.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
MYLIST_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/mylist`1.cs"
PERSON_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
ASSEMBLY_CSHARP_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
OUTPUT = PROJECT / "research/evidence/native-person-face-lookup-miss-analysis.json"
EXPECTED_ASSEMBLY_CSHARP_ISIL_COUNT = 161
EXPECTED_ASSEMBLY_CSHARP_ISIL_MANIFEST_SHA256 = "b39363e62eb9b7ecbc3cdf43cef313bd1a9f60b5ffb6c86a49799431a6d1c3fe"

EXPECTED_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "loadgame_isil": "be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292",
    "jsonutility_isil": "9be7ab532bef9a5347aa956b329a5155a18e03e117fa0397132db5d65aadab9c",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "mylist_isil": "498f23f867c0a5cef789826e6291db6932d245483281c3ebea1dbff8518b977b",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "mylist_cs": "384e1e48a2f9a05b1b085a9c5d6f58c21685bc0839331dffa088c4db05baabb5",
    "person_cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
}

PERSON_FACE_LIST_FIELDS = {
    "facekey": {"declaration": "public List<String> facekey; //Field offset: 0x30", "offset": 0x30},
    "facevalue": {"declaration": "public List<Int32> facevalue; //Field offset: 0x38", "offset": 0x38},
}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read_word(binary: bytes, segments, address: int) -> int:
    return struct.unpack_from("<I", binary, file_offset_for_va(segments, address, 4))[0]


def savenewface_callsite_census() -> dict:
    files = sorted(ASSEMBLY_CSHARP_ISIL.rglob("*.txt"))
    if len(files) != EXPECTED_ASSEMBLY_CSHARP_ISIL_COUNT:
        raise ValueError(
            f"Assembly-CSharp ISIL file count changed: expected "
            f"{EXPECTED_ASSEMBLY_CSHARP_ISIL_COUNT}, got {len(files)}"
        )

    manifest = bytearray()
    callsites = []
    for path in files:
        relative_path = path.relative_to(ASSEMBLY_CSHARP_ISIL).as_posix()
        raw = path.read_bytes()
        manifest.extend(relative_path.encode("utf-8"))
        manifest.extend(b"\0")
        manifest.extend(digest(raw).encode("ascii"))
        manifest.extend(b"\n")

        method = None
        for line_number, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
            if line.startswith("Method: "):
                method = line[len("Method: "):].strip()
            if "Call root.savenewface, X0, X1" not in line:
                continue
            instruction_index = line.strip().split(maxsplit=1)[0]
            if method is None or not instruction_index.isdigit():
                raise ValueError(f"Malformed root.savenewface callsite at {relative_path}:{line_number}")
            callsites.append({
                "file": relative_path,
                "method": method,
                "il_instruction_index": int(instruction_index),
                "source_line": line_number,
            })

    manifest_sha256 = digest(bytes(manifest))
    if manifest_sha256 != EXPECTED_ASSEMBLY_CSHARP_ISIL_MANIFEST_SHA256:
        raise ValueError(
            "Assembly-CSharp ISIL manifest changed: "
            f"expected {EXPECTED_ASSEMBLY_CSHARP_ISIL_MANIFEST_SHA256}, got {manifest_sha256}"
        )
    if len(callsites) != 15:
        raise ValueError(f"Expected 15 direct root.savenewface callsites, got {len(callsites)}")

    return {
        "scanned_directory": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp",
        "file_count": len(files),
        "file_manifest_sha256": manifest_sha256,
        "matched_instruction": "Call root.savenewface, X0, X1",
        "callsite_count": len(callsites),
        "callsites": callsites,
        "scope": "Direct statically named calls in the pinned Assembly-CSharp ISIL text dump; this does not find reflection, indirect/delegate dispatch, or other-assembly references.",
    }


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def disassembly_instructions(body: str) -> dict[int, str]:
    disassembly = body.split("\nISIL:", 1)[0]
    instructions = {}
    for line in disassembly.splitlines():
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line)
        if match:
            instructions[int(match.group(1), 16)] = match.group(2).strip()
    return instructions


def non_stack_field_references(instructions: dict[int, str], offset: int) -> list[dict[str, str]]:
    pattern = re.compile(rf"\[(?P<base>X\d+)\s*\+\s*0x{offset:X}\]")
    return [
        {"address": hex(address), "instruction": instruction}
        for address, instruction in instructions.items()
        if (match := pattern.search(instruction)) and match.group("base") != "X31"
    ]


def branch_target(binary: bytes, segments, address: int) -> int:
    word = read_word(binary, segments, address)
    if word >> 26 != 0b100101:
        raise ValueError(f"Expected BL at {address:#x}, got {word:#010x}")
    immediate = word & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + immediate * 4


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    inputs = {
        "root_isil": ROOT_ISIL.read_bytes(),
        "loadgame_isil": LOADGAME_ISIL.read_bytes(),
        "jsonutility_isil": JSONUTILITY_ISIL.read_bytes(),
        "dns_isil": DNS_ISIL.read_bytes(),
        "mylist_isil": MYLIST_ISIL.read_bytes(),
        "dns_cs": DNS_CS.read_bytes(),
        "mylist_cs": MYLIST_CS.read_bytes(),
        "person_cs": PERSON_CS.read_bytes(),
    }
    observed_hashes = {
        "unityframework": digest(binary),
        "global_metadata": digest(metadata),
        **{name: digest(raw) for name, raw in inputs.items()},
    }
    if observed_hashes["unityframework"] != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework no longer matches the pinned 1.368 build 4 target")
    if observed_hashes["global_metadata"] != EXPECTED_METADATA_SHA256:
        raise ValueError("global-metadata.dat no longer matches the pinned target")
    for name, expected in EXPECTED_HASHES.items():
        if observed_hashes[name] != expected:
            raise ValueError(f"{name} hash changed: expected {expected}, got {observed_hashes[name]}")

    dns_fields = inputs["dns_cs"].decode("utf-8")
    mylist_fields = inputs["mylist_cs"].decode("utf-8")
    person_fields = inputs["person_cs"].decode("utf-8")
    if "mylist<String> saveface; //Field offset: 0xA8" not in dns_fields:
        raise ValueError("dns.saveface declaration or static field offset changed")
    if "public List<T> re; //Field offset: 0x0" not in mylist_fields:
        raise ValueError("mylist<T>.re declaration or managed field offset changed")
    for field, field_info in PERSON_FACE_LIST_FIELDS.items():
        if field_info["declaration"] not in person_fields:
            raise ValueError(f"person.{field} declaration or field offset changed")
    dns_ctor = inputs["dns_isil"].decode("utf-8")
    mylist_ctor = inputs["mylist_isil"].decode("utf-8")
    loadgame_text = inputs["loadgame_isil"].decode("utf-8")
    root_text = inputs["root_isil"].decode("utf-8")
    savenewface_text = method_body(root_text, "System.Void savenewface(System.Int32[] face)")
    savenewface_instructions = disassembly_instructions(savenewface_text)
    for address, expected in {
        0x00B61D58: "STR X1, [X31 + 0x8]",
        0x00B61D6C: "LDR X0, [X19]",
        0x00B61D7C: "BL 0x173EC80",
        0x00B61DBC: "BL 0xB29F14",
    }.items():
        actual = savenewface_instructions.get(address)
        if actual != expected:
            raise ValueError(f"savenewface instruction changed at {address:#x}: {actual!r} != {expected!r}")
    face_list_accesses = {
        field: non_stack_field_references(savenewface_instructions, field_info["offset"])
        for field, field_info in PERSON_FACE_LIST_FIELDS.items()
    }
    if any(face_list_accesses.values()):
        raise ValueError(f"savenewface now directly references person custom-list offsets: {face_list_accesses}")
    for expected in [
        "Method: System.Void .cctor()",
        "0x00B2EA20 BL 0xA54B84",
        "0x00B2EA2C BL 0xDAA624",
        "0x00B2EA38 STR X19, [X0 + 0xA8]!",
    ]:
        if expected not in dns_ctor:
            raise ValueError(f"dns static saveface initialization changed: missing {expected}")
    for expected in [
        "Type: mylist`1",
        "Method: System.Void .ctor()",
        "0x00DAA66C BL 0xD01254",
        "0x00DAA674 STR X21, [X0 + 0x10]!",
    ]:
        if expected not in mylist_ctor:
            raise ValueError(f"mylist<T> inner List<T> construction changed: missing {expected}")

    load_repair_and_face_pass = [
        "0x00C070D4 BL 0xB55A30",  # root.loadgame creates the repaired person.
        "0x00C07114 BL 0xCC0444",  # the repaired person is inserted under the missing key.
        "0x00C0762C BL 0xCC027C",  # later TryGetValue(person.id) reads personsface.
        "0x00C07640 BL 0xB61CF4",  # the out-vector is sent to savenewface.
    ]
    repair_face_positions = [loadgame_text.find(instruction) for instruction in load_repair_and_face_pass]
    if any(position < 0 for position in repair_face_positions) or repair_face_positions != sorted(repair_face_positions):
        raise ValueError("root.loadgame repair, rekey, and face-save instruction order changed")
    for expected in [
        "0x00C07634 LDUR X1, [X29 - 0x98]",  # TryGetValue out-vector becomes the face argument.
        "0x00C07638 MOV X0, X21",  # root0 is the receiver; no person object is passed.
        "0x00C07640 BL 0xB61CF4",
    ]:
        if expected not in loadgame_text:
            raise ValueError(f"root.loadgame face-save argument flow changed: missing {expected}")

    segments = macho_segments(binary)
    expected_words = {
        0x0173EC80: 0x52800001,  # ToJson(object) sets prettyPrint=false.
        0x0173EC84: 0x14000001,  # Branch to ToJson(object, false).
        0x0173ECD0: 0xD00038C0,  # ADRP X0, data page containing null-result literal.
        0x0173ECD4: 0x910AC000,  # ADD X0, X0, #0x2b0.
        0x0173ECD8: 0x97CC570D,  # Initialize that runtime metadata slot.
        0x0173ECE4: 0xB4000574,  # CBZ obj, branch to the null-result return.
        0x0173ED90: 0xD00038C8,  # ADRP X8, same data page.
        0x0173ED94: 0x910AC108,  # ADD X8, X8, #0x2b0.
        0x0173ED98: 0xF9400100,  # LDR X0, [X8].
        0x0173EDA8: 0xD65F03C0,  # RET.
        0x00B61D7C: 0x942F73C1,  # savenewface calls ToJson(object).
        0x00B61DBC: 0x97FF2056,  # savenewface calls List<String>.Add.
        0x00C07640: 0x97FD69AD,  # loadgame calls savenewface.
        0x00B2EA20: 0x97FC9859,  # dns.cctor allocates the mylist<String> wrapper.
        0x00B2EA2C: 0x9409EEFE,  # dns.cctor invokes mylist<String>..ctor.
        0x00B2EA38: 0xF80A8C13,  # dns.cctor stores the wrapper at static +0xA8.
        0x00DAA66C: 0x97FD5AFA,  # mylist<T>..ctor invokes List<T>..ctor.
        0x00DAA674: 0xF8010C15,  # mylist<T>..ctor stores List<T> in re.
    }
    observed_words = {f"0x{address:08X}": read_word(binary, segments, address)
                      for address in expected_words}
    for address, expected in expected_words.items():
        if observed_words[f"0x{address:08X}"] != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}")

    null_literal_va = add_target(
        binary, 0x0173ED94, 8, adrp_target(binary, 0x0173ED90, 8),
    )
    initialization_literal_va = add_target(
        binary, 0x0173ECD4, 0, adrp_target(binary, 0x0173ECD0, 0),
    )
    if null_literal_va != 0x01E582B0 or initialization_literal_va != null_literal_va:
        raise ValueError("ToJson null-result runtime metadata slot changed")
    usage_handle = struct.unpack_from(
        "<Q", binary, file_offset_for_va(segments, null_literal_va, 8),
    )[0]
    usage_kind = (usage_handle & 0xE0000000) >> 29
    literal_index = (usage_handle & 0x1FFFFFFF) >> 1
    if usage_kind != 5 or literal_index != 0:
        raise ValueError(f"Expected StringLiteral metadata index 0, got kind={usage_kind}, index={literal_index}")
    literal, literal_byte_length, literal_data_index = metadata_literal(metadata, literal_index)
    if literal != "":
        raise ValueError(f"StringLiteral index 0 changed from empty string to {literal!r}")

    calls = {
        "loadgame_to_savenewface": branch_target(binary, segments, 0x00C07640),
        "savenewface_to_tojson": branch_target(binary, segments, 0x00B61D7C),
        "savenewface_to_list_add": branch_target(binary, segments, 0x00B61DBC),
    }
    if calls != {
        "loadgame_to_savenewface": 0x00B61CF4,
        "savenewface_to_tojson": 0x0173EC80,
        "savenewface_to_list_add": 0x00B29F14,
    }:
        raise ValueError(f"Pinned face queue call targets changed: {calls}")

    report = {
        "target": {
            "app": "/Applications/建立门派.app/Wrapper/ProductName.app",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": observed_hashes["unityframework"],
            "metadata_sha256": observed_hashes["global_metadata"],
        },
        "source_hashes": {name: observed_hashes[name] for name in EXPECTED_HASHES},
        "raw_instruction_words": {
            f"0x{address:08X}": f"0x{observed_words[f'0x{address:08X}']:08X}"
            for address in expected_words
        },
        "null_serialization": {
            "method": "UnityEngine.JsonUtility.ToJson(object)",
            "default_pretty_print": False,
            "null_branch": "ToJson(object, false) branches to a return that loads the StringLiteral runtime-metadata slot directly.",
            "runtime_metadata_slot": hex(null_literal_va),
            "encoded_usage_handle": hex(usage_handle),
            "metadata_usage_kind": "StringLiteral",
            "metadata_literal_index": literal_index,
            "literal": literal,
            "literal_utf8_byte_length": literal_byte_length,
            "metadata_data_index": literal_data_index,
            "conclusion": "JsonUtility.ToJson(null) returns the empty string on the pinned build.",
        },
        "queue_path": {
            "root_loadgame_trygetvalue_bool_tested": False,
            "call_condition": "dns.root0 is non-null",
            "calls": {name: hex(address) for name, address in calls.items()},
            "savenewface_queue_type": "dns.saveface.re is List<String>",
            "append": "List<String>.Add receives the JsonUtility.ToJson result, including the empty string for a miss.",
            "native_save_projection": "qsavegame appends the queue to persons_face; the prototype preserves the empty row as a JSON value rather than inventing a face vector.",
        },
        "sparse_repair_order": {
            "same_coroutine_instruction_sequence": load_repair_and_face_pass,
            "conclusion": "The root.loadgame coroutine creates and inserts repaired people before its later personsface lookup and savenewface call. A missing target-ID key for a repaired person therefore follows the pinned null-to-empty-string queue path.",
            "scope": "Pinned same-build instruction order; it does not establish original-app archive acceptance or other runtime writers.",
        },
        "person_custom_face_lists": {
            "fields": {
                field: {"declaration": field_info["declaration"], "offset": hex(field_info["offset"])}
                for field, field_info in PERSON_FACE_LIST_FIELDS.items()
            },
            "post_repair_call": {
                "caller": "root.loadgame() / <loadgame>d__46.MoveNext()",
                "callsite": "0x00C07640",
                "receiver": "dns.root0 is restored into X0 at 0x00C07638",
                "argument": "The Dictionary.TryGetValue Int32[] out-vector is loaded into X1 at 0x00C07634; no person reference is passed to savenewface.",
                "callee_signature": "root.savenewface(System.Int32[] face)",
                "callee_effect": "The pinned body serializes the supplied vector with JsonUtility.ToJson and appends the resulting String to dns.saveface.re.",
                "person_custom_list_direct_accesses": face_list_accesses,
                "conclusion": "This mapped post-repair face-save call has no direct access to person.facekey (+0x30) or person.facevalue (+0x38); it supports preserving their constructor-empty state across this queueing step.",
            },
            "scope": "This closes only the direct access gap for the mapped savenewface queue call. It does not exclude unexpanded helper effects, indirect/reflection writes elsewhere, other runtime writers, or prove original-app archive acceptance.",
        },
        "queue_initialization": {
            "static_field": "dns.saveface",
            "static_field_offset": "0xA8",
            "wrapper_type": "mylist<String>",
            "initializer": "dns..cctor",
            "initializer_callsite": "0x00B2EA2C",
            "initializer_store": "0x00B2EA38",
            "inner_list_type": "List<String>",
            "inner_list_field": "mylist<T>.re at managed offset 0x0 (native object displacement +0x10)",
            "inner_list_constructor_callsite": "0x00DAA66C",
            "conclusion": "The pinned dns static constructor creates the mylist<String> saveface wrapper and its List<String> re field. This closes the missing static-initialization evidence gap for the pinned build; it does not prove original-app archive acceptance or exclude runtime queue replacement/mutation outside the separately pinned qsavegame append/clear path.",
        },
        "savenewface_direct_callsite_census": savenewface_callsite_census(),
        "limitations": [
            "The static path establishes the returned literal and enqueue call, not whether an original-app save containing an empty persons_face row reloads successfully.",
            "Malformed but present face vectors take a separate route and remain outside this missing-key fix.",
            "The pinned static constructor initializes dns.saveface.re; archive acceptance and runtime queue replacement/mutation outside the pinned qsavegame append/clear path were not observed.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
