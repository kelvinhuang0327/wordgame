#!/usr/bin/env python3
"""Verify the recovered shape and partial generation rules for native books."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from decode_native_retarspeed_literals import METADATA, UNITY, parse_isil_method, scan_literal_references
from extract_static_game_data import EXPECTED_METADATA_SHA256, EXPECTED_UNITY_SHA256, macho_segments


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-book-generation-analysis.json"
ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
BOOK = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/book.txt"
MYOBJ = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/myobj.txt"
COND = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/cond.txt"
DNS = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
PERSON = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
DICTIONARY = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt"
DNS_SOURCE = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
PERSON_SOURCE = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
STATIC = PROJECT / "research/evidence/recovered-static-game-data.json"
LOCALIZED = PROJECT / "research/private/samples/resources.assets-40-af.json"
LEGACY = PROJECT / "research/evidence/native-legacy-creation-analysis.json"
CCOND = PROJECT / "research/evidence/native-person-ccond-analysis.json"
TYPES = PROJECT / "research/evidence/il2cpp-game-types.json"
GAME = PROJECT / "src/game.mjs"
UI = PROJECT / "src/main.mjs"
TESTS = PROJECT / "test/game.test.mjs"
NAMES = PROJECT / "src/native-book-names.mjs"
NAME_TESTS = PROJECT / "test/native-book-names.test.mjs"

HASHES = {
    UNITY: EXPECTED_UNITY_SHA256,
    METADATA: EXPECTED_METADATA_SHA256,
    ROOT: "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    BOOK: "d19777eadf1079933c86a428212d896a6ec32d8c9ca29b30f14a09d05f9bb604",
    MYOBJ: "3bc8ab267fb66e9b7269e8ad0318384ce587d1b0974652502efbb55644b3d072",
    COND: "94d58250adf1510dbf28ee381f44bdd6323d6060e6348cba9f8606849fa6e260",
    DNS: "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    PERSON: "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    DICTIONARY: "9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb",
    DNS_SOURCE: "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    PERSON_SOURCE: "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
    STATIC: "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246",
    LOCALIZED: "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    LEGACY: "a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b",
    CCOND: "fa2398098fc32482709fe630fc056046a5b1d1edfae3567870c417f559378b12",
    TYPES: "fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb",
}


def read_pinned(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        raise ValueError(f"{path} SHA-256 changed: {actual}")
    return raw


def method_body(raw: bytes, signature: str) -> str:
    text = raw.decode("utf-8")
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Method not found: {signature}")
    end = text.find("\nMethod: ", start + 1)
    return text[start:] if end < 0 else text[start:end]


def require(body: str, *anchors: str) -> None:
    missing = [anchor for anchor in anchors if anchor not in body]
    if missing:
        raise ValueError(f"Missing native anchors: {missing}")


def f32_from_u32(value: int) -> float:
    return struct.unpack("<f", struct.pack("<I", value & 0xFFFFFFFF))[0]


def main() -> None:
    inputs = {path: read_pinned(path, expected) for path, expected in HASHES.items() if isinstance(path, Path)}
    root = inputs[ROOT]
    book = inputs[BOOK]
    myobj = inputs[MYOBJ]
    cond = inputs[COND]
    dns = inputs[DNS]
    person = inputs[PERSON]
    dictionary = inputs[DICTIONARY]
    static = json.loads(inputs[STATIC])
    dns_source = inputs[DNS_SOURCE].decode("utf-8")
    person_source = inputs[PERSON_SOURCE].decode("utf-8")

    book_multiplier = static["static_scalars"]["bookeffectbasem"]
    if (book_multiplier.get("native_field_offset") != "0x368"
            or book_multiplier.get("value") != 2.0
            or book_multiplier.get("native", {}).get("initializer_va") != "0xb32d88"
            or book_multiplier.get("native", {}).get("store_va") != "0xb32d8c"):
        raise ValueError("dns.bookeffectbasem initializer mapping changed")
    require(dns_source, "public static float bookeffectbasem; //Field offset: 0x368")

    creation = method_body(root, "System.Int32 creatbook(System.Int32 p0n)")
    get_level_l = method_body(person, "System.Int32 get_level_l()")
    get_item = method_body(dictionary, "TValue get_Item(TKey key)")
    checklive = method_body(root, "System.Boolean checklive(System.Int32 p0n)")
    initname = method_body(book, "System.String initname()")
    rebookname = method_body(root, "System.String rebookname(System.String name0, System.Int32 n)")
    renum = method_body(root, "System.String renum(System.Int32 num)")
    book_ctor = method_body(book, "System.Void .ctor()")
    myobj_ctor = method_body(myobj, "System.Void .ctor()")
    cond_ctor = method_body(cond, "System.Void .ctor()")
    dns_ctor = method_body(dns, "System.Void .cctor()")

    require(creation,
        "0x00BB7D74 STR W20, [X31 + 0x10]",
        "0x00BB7D78 ADD X1, X31, 0x10",
        "0x00BB7D7C ADD X2, X31, 0x20",
        "0x00BB7D80 BL 0xCC027C",
        "0x00BB7D88 LDR X21, [X31 + 0x20]",
        "0x00BB7E8C LDRSW X10, [X21 + 0x80]",
        "0x00BB7EA8 LDR W9, [X21 + 0xD8]!",
        "0x00BB7D8C STR W20, [X19 + 0x28]",
        "0x00BB7DB8 LDR X9, [X21 + 0x88]",
        "0x00BB7E18 CMP W9, 0x1",
        "0x00BB7E2C FCMP S0, S8",
        "0x00BB7E30 B.LE 0xBB7DF4",
        "0x00BB7E58 STR W22, [X9 + 0x20]",
        "0x00BB7E64 BL 0x16E6848",
        "0x00BB7E78 FCMP S0, S1",
        "0x00BB7E7C B.PL 0xBB7EB8",
        "0x00BB7EA4 STR W10, [X9 + 0x20]",
        "0x00BB7ED0 SUB W9, W9, 0x1",
        "0x00BB7EE8 STR W9, [X8 + 0x20]",
        "0x00BB7F24 LDR S0, [X8 + 0x18]",
        "0x00BB7F3C FCVTZS W8, S0",
        "0x00BB7F74 ADD X10, X8, W20, 0x2, SXTW",
        "0x00BB7F80 FCMP S0, 0x0",
        "0x00BB7F84 B.NE 0xBB7FA4",
        "0x00BB7FD4 LDR S9, [X9 + 0x368]",
        "0x00BB7FD8 LDR S10, [X21]",
        "0x00BB7FE0 BL 0x16E6848",
        "0x00BB7FE4 FMUL S1, S8, S9",
        "0x00BB7FE8 SCVTF S2, S10",
        "0x00BB7FEC FMUL S1, S1, S2",
        "0x00BB7FF4 FADD S0, S0, S2",
        "0x00BB7FF8 FMUL S0, S1, S0",
        "0x00BB8004 FMUL S0, S0, S1",
        "0x00BB8008 FCVTZS S2, S0",
        "0x00BB8010 FDIV S1, S2, S1",
        "0x00BB8048 STR S0, [X8 + 0x20]",
        "0x00BB825C BL 0xB40E84",
        "0x00BB8284 BL 0xB34A8C",
        "0x00BB8290 BL 0xBACE7C",
        "0x00BB81CC BL 0xB727B0",
        "0x00BB81D0 TBZ X0, 0x0, 0xBB80C4",
        "0x00BB8348 STR X22, [X0 + 0x30]!",
        "0x00BB839C BL 0xB29F14",
    )
    require(get_level_l, "0x00B40148 LDR W0, [X0 + 0xD8]")
    require(get_item,
        "0x00CC027C STP X28, X27, [X31 - 0x60]!",
        "0x00CC029C MOV X21, X3",
        "0x00CC02A4 MOV X22, X1",
        "0x00CC02A8 MOV X23, X0",
        "0x00CC0360 ADD X0, X8, 0x20",
        "0x00CC0368 BL 0xA54930",
        "0x00CC03B0 RET",
    )
    require(person_source,
        "public int _linggen; //Field offset: 0x80",
        "public int _level_l; //Field offset: 0xD8",
    )
    require(checklive,
        "0x00B727FC ADDS W31, W19, 0x1",
        "0x00B7288C LDRB W8, [X19 + 0x68]",
        "0x00B728A4 BL 0xB3F0C0",
        "0x00B728A8 LDRB W8, [X19 + 0x78]",
        "0x00B728B0 LDRB W8, [X19 + 0x60]",
        "0x00B728BC LDRB W8, [X19 + 0x136]",
        "0x00B728C4 LDRB W8, [X19 + 0x13C]",
        "0x00B728CC LDRB W8, [X19 + 0x158]",
        "0x00B728EC MOVZ W0, 0x1",
    )
    if creation.index("0x00BB81CC BL 0xB727B0") >= creation.index("0x00BB825C BL 0xB40E84"):
        raise ValueError("root.creatbook must gate the recipient through checklive before addabookeff")
    require(initname,
        "0x00B34BB4 LDR X8, [X20 + 0x18]",
        "0x00B34C04 LDR W10, [X10 + 0x20]",
        "0x00B34C08 CMP W10, 0x2",
        "0x00B34C34 BL 0xF5955C",
        "0x00B34C44 BL 0xDF466C",
        "0x00B34C5C BL 0xCC027C",
        "0x00B34C6C BL 0xDF466C",
        "0x00B34CA0 LDR V0, [X9, X8, LSL #2]",
        "0x00B34CA4 FCMP S0, 0x0",
        "0x00B34CA8 B.GT 0xB34CBC",
        "0x00B34CB4 B.NE 0xB34CA0",
        "0x00B34CFC BL 0xDF466C",
        "0x00B34D24 BL 0xDF466C",
        "0x00B34D28 MOV X19, X0",
        "0x00B34D2C MOV X0, X19",
        "0x00B34D44 RET",
    )
    require(rebookname, "0x00BACEEC BL 0xBACAF8", "0x00BACF00 BL 0xE00B40")
    require(renum,
        "0x00BACBAC CMP W20, 0x3E8", "0x00BACBB0 B.LT 0xBACC6C",
        "0x00BACC64 MADD W20, W8, W9, W20", "0x00BACC6C CMP W20, 0x64",
        "0x00BACD24 MADD W20, W8, W9, W20", "0x00BACD2C CMP W20, 0xA",
        "0x00BACDE8 MADD W20, W9, W10, W8", "0x00BACDF0 CMP W20, 0x1",
        "0x00BACDF4 B.LT 0xBACE5C",
    )
    require(creation,
        "0x00BB8078 BL 0xCC0444", "0x00BB8278 MOVZ W21, 0x1",
        "0x00BB829C ADD W21, W21, 0x1", "0x00BB82D8 SUB W8, W0, 0x1",
        "0x00BB82E0 B.GE 0xBB8344", "0x00BB8334 BL 0xE004E4",
        "0x00BB833C TBZ X0, 0x0, 0xBB82A0", "0x00BB8340 B 0xBB827C",
    )

    # Resolve the lookup prefixes from ARM64 ADRP/ADD global references and
    # IL2CPP StringLiteral handles rather than guessing from resource names.
    title_literals = {}
    segments = macho_segments(inputs[UNITY])
    literal_methods = [
        ("book.initname", book, "System.String initname()", [
            ("", "0xb34b5c"), ("lg", "0xb34b74"), ("", "0xb34b80"),
            ("book", "0xb34b8c"), ("lg", "0xb34bc8"), ("book", "0xb34cec"),
        ]),
        ("root.rebookname", root, "System.String rebookname(System.String name0, System.Int32 n)", [
            ("bookn0", "0xbacec4"), ("bookn0", "0xbacf24"),
        ]),
        ("root.renum", root, "System.String renum(System.Int32 num)", [
            ("", "0xbacb20"), ("n", "0xbacb38"), ("n1000", "0xbacb44"),
            ("n10", "0xbacb50"), ("n100", "0xbacb5c"), ("", "0xbacb68"),
            ("n", "0xbacb90"), ("n1000", "0xbacc2c"), ("n100", "0xbaccec"), ("n10", "0xbacdac"),
        ]),
    ]
    for label, raw, signature, expected in literal_methods:
        instructions = parse_isil_method(raw.decode("utf-8"), signature)
        references = scan_literal_references(inputs[UNITY], inputs[METADATA], segments, instructions)
        if [(ref["name"], ref["reference_instructions"][0]) for ref in references] != expected:
            raise ValueError(f"{label} raw string-literal mapping changed")
        title_literals[label] = references
        if label == "book.initname":
            allowed_calls = {"0xA5490C", "0xA54A60", "0xF5955C", "0xDF466C", "0xCC027C", "0xA54B98", "0xA54BA4"}
            actual_calls = {instruction[3:] for _, instruction in instructions if instruction.startswith("BL ")}
            if actual_calls != allowed_calls:
                raise ValueError("book.initname has an unreviewed call; title RNG consumption is unproven")
    require(book_ctor, "0x00B34D9C STR X1, [X0 + 0x30]!", "0x00B34DB4 B 0xB34048")
    require(myobj_ctor,
        "0x00B340AC STR X20, [X0 + 0x18]!",
        "0x00B340BC MOVZ W1, 0xB",
        "0x00B340C0 BL 0xA549C4",
        "0x00B340CC STR X1, [X0 + 0x20]!",
    )
    require(cond_ctor,
        "0x00B33C6C MOVZ W1, 0x2",
        "0x00B33C88 STR W8, [X1 + 0x20]",
        "0x00B33CAC STR W8, [X1 + 0x24]",
        "0x00B33CC0 MOVZ W1, 0x8",
        "0x00B33D18 MOVZ W1, 0x9",
        "0x00B33D44 MOVZ W1, 0x6",
    )
    require(dns_ctor,
        "0x00B30D50 MOVZ W1, 0xB",
        "0x00B30D64 BL 0xE86EB0",
        "0x00B30D70 STR X19, [X8 + 0x268]",
        "0x00B32D64 BL 0xE86EB0",
        "0x00B32D70 STR X19, [X8 + 0x360]",
        "0x00B32D88 MOVZ W9, 0x40000000",
        "0x00B32D8C STR W9, [X8 + 0x368]",
    )

    static = json.loads(inputs[STATIC])
    localized = json.loads(inputs[LOCALIZED])
    localized_book_terms = {
        **{f"lg{index}": term for index, term in enumerate(["金", "水", "木", "火", "土", "冰", "風", "雷"])},
        **{f"n{number}": term for number, term in enumerate(["", "壹", "貳", "參", "肆", "伍", "陸", "柒", "捌", "玖"]) if number},
        "n10": "拾", "n100": "佰", "n1000": "仟",
        "bookn0": "卷",
        "bookn1": "異卷",
        "book0": "訣",
        "book1": "心法",
        "book2": "功",
        "book3": "術",
        "book4": "聚木陣",
        "book5": "聚金陣",
        "book6": "丹鼎篇",
        "book7": "法器篇",
        "book10": "神行篇",
    }
    if {key: localized.get(key) for key in localized_book_terms} != localized_book_terms:
        raise ValueError("Localized book-related resource strings changed")
    if any(key in localized for key in ("book8", "book9")):
        raise ValueError("Previously missing book8/book9 title entries are now present")
    base_call = next(row for row in static["all_initializer_calls"] if row.get("call_va") == "0xb32d64")
    if base_call.get("direct_dns_field") != {
        "name": "bookeffectbase", "type": "Single[]", "offset": "0x360",
        "store_va": "0xb32d70", "store_raw_instruction": "0xf901b113",
    }:
        raise ValueError("dns.bookeffectbase FieldInfo/field-store association changed")
    raw_base = base_call["static_array_data"].get("values_int32")
    if raw_base != [1077936128, 0, 1077936128, 1084227584, 1077936128, 1077936128,
                    1077936128, 1077936128, 0, 0, 1077936128]:
        raise ValueError("bookeffectbase static blob changed")
    effect_base = [f32_from_u32(value) for value in raw_base]

    book_limits = next(row for row in static["all_initializer_calls"] if row.get("call_va") == "0xb30d64")
    if book_limits.get("direct_dns_field", {}).get("name") != "book":
        raise ValueError("dns.book table initializer mapping changed")
    if book_limits["static_array_data"].get("values_int32") != list(range(10)) + [9]:
        raise ValueError("dns.book static values changed")

    condition = json.loads(inputs[LEGACY])["condition_constructor"]["arrays"]
    if {key: item["values"] for key, item in condition.items()} != {
        "c0": [1, 1], "c1": [1] * 8, "c2": [1] * 8, "c3": [1] * 9, "c4": [1] * 6,
    }:
        raise ValueError("Native cond constructor defaults changed")
    ccond = json.loads(inputs[CCOND])["condition_arrays"]
    if ccond["lengths"] != {"c0": 2, "c1": 8, "c2": 8, "c3": 9, "c4": 6}:
        raise ValueError("Native ccond field lengths changed")
    types = json.loads(inputs[TYPES])
    game_types = {item["name"]: item for item in types["game_types"]}
    if [item["name"] for item in game_types["book"]["fields"]] != ["author", "_name"]:
        raise ValueError("book fields changed")
    if [item["name"] for item in game_types["myobj"]["fields"]] != ["id", "cond", "effect"]:
        raise ValueError("myobj base fields changed")
    if [item["name"] for item in game_types["cond"]["fields"]] != ["c0", "c1", "c2", "c3", "c4"]:
        raise ValueError("cond fields changed")

    evidence = {
        "subject": "Native root.creatbook content generation",
        "status": "PASS_HASH_PINNED_STATIC_RECOVERY_WITH_LIMITATIONS",
        "target": {
            "app": "/Applications/建立门派.app",
            "version": "1.368 build 4",
            "unityframework_sha256": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
        },
        "sources": [
            {"path": path.relative_to(PROJECT).as_posix() if path.is_relative_to(PROJECT) else str(path), "sha256": HASHES[path]}
            for path in (UNITY, METADATA, ROOT, BOOK, MYOBJ, COND, DNS, PERSON, DICTIONARY, DNS_SOURCE, PERSON_SOURCE, STATIC, LOCALIZED, LEGACY, CCOND, TYPES)
        ],
        "native_record_shape": {
            "book_fields": ["author", "_name"],
            "myobj_fields": ["id", "cond", "effect"],
            "condition_fields": ["c0", "c1", "c2", "c3", "c4"],
            "condition_lengths": {"c0": 2, "c1": 8, "c2": 8, "c3": 9, "c4": 6},
            "condition_defaults": {key: item["values"] for key, item in condition.items()},
            "effect_length": 11,
            "author_store": {"address": "0x00BB7D8C", "instruction": "STR W20, [X19 + 0x28]"},
            "native_id_store": {"address": "0x00BB807C", "instruction": "STR W20, [X19 + 0x10]"},
        },
        "condition_generation": {
            "c1": {
                "source": "author.lgs[0..7]",
                "rule": "For each active lgs flag, the first active index receives one Random.value gate (> 0.5); after that first active index, every later active flag is required without another gate. If the first draw fails, that first index is skipped and the remaining active indices are required.",
                "instruction_addresses": ["0x00BB7E18", "0x00BB7E2C", "0x00BB7E30", "0x00BB7E58"],
            },
            "c2": {
                "source": "author._linggen",
                "chance": 0.2,
                "rule": "Random.value < 0.2 sets c2[author._linggen] = 2; otherwise c2 stays at its constructor default.",
                "instruction_addresses": ["0x00BB7E64", "0x00BB7E78", "0x00BB7E7C", "0x00BB7EA4"],
            },
            "c3": {
                "source": "author._level_l",
                "rule": "Always sets c3[max(author._level_l, 1) - 1] = 2.",
                "instruction_addresses": ["0x00BB7EA8", "0x00BB7EB0", "0x00BB7ED0", "0x00BB7EE8"],
            },
            "c0_c4": "No write to either field appears in the pinned root.creatbook body; they retain the exact constructor defaults.",
        },
        "effect_generation": {
            "effect_base": effect_base,
            "effect_base_raw_u32": raw_base,
            "effect_base_field": "dns.bookeffectbase @ +0x360",
            "effect_multiplier": book_multiplier["value"],
            "effect_multiplier_source": {
                "native_field": "dns.bookeffectbasem",
                "declared_type": "Single",
                "field_offset": book_multiplier["native_field_offset"],
                "static_initializer_va": book_multiplier["native"]["initializer_va"],
                "static_initializer_raw_instruction": book_multiplier["native"]["initializer_raw_instruction"],
                "static_store_va": book_multiplier["native"]["store_va"],
                "runtime_load_va": "0x00BB7FD4",
                "runtime_load_instruction": "LDR S9, [X9 + 0x368]",
            },
            "selection": "Float Random.Range(0, 10.99), converted toward zero to an index; zero-valued base entries are rerolled until a nonzero slot is selected.",
            "quantization": "The single selected effect slot is multiplied by the base, multiplier, author-level factor and (Random.value + 0.5); result × 100 is converted toward zero and divided by 100.",
            "scale_factor": "author._level_l at +0xD8; hash-pinned ARM64 load, IL2CPP field declaration and getter establish the field identity and its conversion/use in the effect formula.",
            "level_scale_trace": {
                "source_method": "root.creatbook(System.Int32 p0n)",
                "person_reference": {
                    "parameter_store": {"address": "0x00BB7D74", "instruction": "STR W20, [X31 + 0x10]"},
                    "dictionary_get_item": {
                        "call_address": "0x00BB7D80",
                        "call_instruction": "BL 0xCC027C",
                        "method_signature": "TValue get_Item(TKey key)",
                        "method_entry": "0x00CC027C",
                        "dictionary_dump": DICTIONARY.relative_to(PROJECT).as_posix(),
                        "dictionary_dump_sha256": HASHES[DICTIONARY],
                    },
                    "person_pointer_load": {"address": "0x00BB7D88", "instruction": "LDR X21, [X31 + 0x20]"},
                    "interpretation": "The method stores p0n as the key, calls the hash-pinned Dictionary.get_Item(TKey key) body at 0xCC027C, passes the adjacent +0x20 generic-result slot, then loads the returned TValue pointer into X21. Subsequent +0x80 and +0xD8 reads match the pinned person layout.",
                },
                "field_identity": {
                    "linggen": {"address": "0x00BB7E8C", "instruction": "LDRSW X10, [X21 + 0x80]", "declared_field": "person._linggen", "field_offset": "0x80"},
                    "level": {"address": "0x00BB7EA8", "instruction": "LDR W9, [X21 + 0xD8]!", "declared_field": "person._level_l", "field_offset": "0xD8"},
                    "field_declaration_source": ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs",
                    "field_declaration_sha256": HASHES[PERSON_SOURCE],
                },
                "getter_cross_check": {
                    "method": "person.get_level_l()",
                    "address": "0x00B40148",
                    "instruction": "LDR W0, [X0 + 0xD8]",
                    "source_sha256": HASHES[PERSON],
                },
                "formula_use": [
                    {"address": "0x00BB7FD8", "instruction": "LDR S10, [X21]", "meaning": "read _level_l from the post-indexed +0xD8 address"},
                    {"address": "0x00BB7FE8", "instruction": "SCVTF S2, S10", "meaning": "convert the integer level to float"},
                    {"address": "0x00BB7FEC", "instruction": "FMUL S1, S1, S2", "meaning": "multiply the effect term by the level"},
                ],
                "confidence": "hash-pinned-static-field-load",
                "runtime_boundary": "This proves the static field read and formula use in the pinned binary. It does not establish Unity RNG parity or controlled original-app output parity.",
            },
            "instruction_addresses": ["0x00BB7F24", "0x00BB7F3C", "0x00BB7F80", "0x00BB7FD4", "0x00BB7FD8", "0x00BB7FE4", "0x00BB7FE8", "0x00BB7FEC", "0x00BB7FF4", "0x00BB7FF8", "0x00BB8004", "0x00BB8008", "0x00BB8010", "0x00BB8048"],
            "limitations": [
                "The Unity RNG state and full call sequence are not reproduced. book.initname performs no random draw.",
                "The local model follows the native unbounded reroll loop. A caller-supplied RNG that repeatedly selects zero-valued base slots can therefore fail to terminate, as the native loop would.",
            ],
        },
        "title_and_distribution": {
            "title": "book.initname scans c1 in ascending index order and appends the localized lg{index} for every entry equal to 2. It then appends book{index} for the FIRST positive effect and returns, without continuing the effect scan. Missing/null lookup values concatenate as empty strings. There are no RNG calls in the reviewed body.",
            "raw_literal_references": title_literals,
            "title_random_draws": 0,
            "first_positive_effect_return": ["0x00B34CA8", "0x00B34D24", "0x00B34D28", "0x00B34D2C", "0x00B34D44"],
            "localized_book_related_terms": {
                "source": LOCALIZED.relative_to(PROJECT).as_posix(),
                "sha256": HASHES[LOCALIZED],
                "values_by_key": localized_book_terms,
                "scope": "Raw ARM64 StringLiteral handles confirm lg/book lookup prefixes in book.initname, bookn0 in root.rebookname, and n/n10/n100/n1000 in root.renum. bookn1 belongs to the separate rebookname0 path, not the recovered creatbook suffix path.",
            },
            "deduplication": "root.creatbook starts at volume 1, obtains the base name through book.get_name, and calls rebookname(base, volume). It scans pre-existing indexed books (dictionary count minus the just-inserted book); equality restarts the scan with the next volume. The first free candidate is stored and serialized. root.rebookname concatenates base + bookn0 (卷) + root.renum(volume).",
            "volume_number_rule": "root.renum visits thousands, hundreds, tens and units in that order, appending n{quotient} and the place key only for a nonzero place. No zero is inserted and the leading 壹 is retained in 壹拾. Lookups use the resource table directly, including an empty lookup for missing keys; this is not a general Chinese numeral formatter.",
            "save_corroboration": "node scripts/verify_native_book_names.mjs compares computed names against the installed save and emits aggregate-only native-book-name-save-validation.json. It does not execute the original app or establish RNG parity.",
            "recipient_update": "root.creatbook loops roster IDs, calls root.checklive and then person.addabookeff(book). root.checklive rejects the -1 sentinel, missing IDs, pets, non-live, leaving, onevent, and guests; fly first sets live=false. No job or age filter appears in this gate, so work-assigned people remain eligible for book distribution. person.addabookeff applies the ccond gate and updates _effect0.",
            "recipient_eligibility": {
                "gate": "root.checklive",
                "checks": ["id != -1 and resolves in roster dictionary", "not fly (fly mutates live=false)", "not ispet", "live", "not leave", "not onevent", "not guest"],
                "no_filters_found": ["job", "age"],
                "instruction_addresses": ["0x00B727FC", "0x00B7288C", "0x00B728A4", "0x00B728A8", "0x00B728B0", "0x00B728BC", "0x00B728C4", "0x00B728CC", "0x00BB81CC", "0x00BB825C"],
                "fly_side_effect": "person.set_live(false) before remaining eligibility checks",
            },
            "dns_book_table": {
                "values": book_limits["static_array_data"]["values_int32"],
                "native_field": "dns.book @ +0x268",
                "meaning": "Per-author book-count limit indexed by person._level_l. showchoosewriter requires count below the limit; ccrect1 appends the generated ID and stops the author at count >= limit. The pinned consumer instructions are recorded in native-book-writing-analysis.json.",
            },
        },
        "prototype": {
            "condition_model": "Implements the hash-pinned c1/c2/c3 writes and constructor defaults only when author nativeLinggenFlags, linggenId and nativeLevelL are all present and valid.",
            "effect_model": "Implements one selected nonzero effect slot and float32 quantization using dns.bookeffectbasem and author._level_l; the author-level field load and multiplication are hash-pinned to ARM64 instructions and corroborated by the IL2CPP field declaration/getter. Unity RNG state and complete original-app output remain unverified.",
            "recipient_model": "On completion, applies the modeled book through the known condition/c1 helper to root.checklive-equivalent roster members, without combat's job filter. A fly=true member is marked alive=false and excluded; missing person inputs remain unknown.",
            "random_model": "Uses the caller-supplied random stream and modeled call count, but does not reproduce Unity global RNG state or claim parity.",
            "title_model": "Implements the recovered lg/book assembly, first-positive effect return, native numeral lookup, and first-free 卷 suffix without any RNG draw. Earlier partial records remain readable with titleKnown=false; newly generated records retain the exact baseName with titleKnown=true. Incomplete author inputs retain an unknown placeholder.",
            "implementation_sources": [
                {"path": path.relative_to(PROJECT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                for path in (GAME, UI, TESTS, NAMES, NAME_TESTS)
            ],
        },
        "unknown": [
            "UnityEngine.Random global-state parity and exact draw results.",
            "Controlled original-app output to validate generated title, condition and effect together.",
            "Controlled original-app validation of root.checklive eligibility and addabookeff outcomes.",
        ],
    }
    OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Verified native book shape, conditions, effect table, literal-backed titles and volume rules; wrote", OUTPUT.relative_to(PROJECT))


if __name__ == "__main__":
    main()
