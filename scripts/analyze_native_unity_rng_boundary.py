#!/usr/bin/env python3
"""Pin the UnityEngine.Random managed surface and the managed RNG-state boundary."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
UNITY_FRAMEWORK = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework"
)
METADATA = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat"
)
RANDOM_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/UnityEngine.CoreModule/UnityEngine/Random.cs"
RANDOM_ISIL = PROJECT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt"
ISIL_ROOT = PROJECT / ".research-cache/cpp2il-isil/IsilDump"
ASSEMBLY_CSHARP_ISIL = ISIL_ROOT / "Assembly-CSharp"
DIFFABLE_ROOT = PROJECT / ".research-cache/cpp2il-output/DiffableCs"
OUTPUT = PROJECT / "research/evidence/native-unity-rng-boundary-analysis.json"
PROTOTYPE_RNG_MODULE = PROJECT / "src/native-unity-rng.mjs"
PROTOTYPE_RNG_TEST = PROJECT / "test/native-unity-rng.test.mjs"
REA_MACHO = PROJECT / "research/evidence/rea-unity-macho.json"

EXPECTED_HASHES = {
    UNITY_FRAMEWORK: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
    RANDOM_CS: "c1cb2af3b67089c4cd3c8d07c514a0d6911b93df0ebc665966345bea4867b2e5",
    RANDOM_ISIL: "31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b",
    REA_MACHO: "8105e07496f2bb63c56d1ed5f6a0cfe5adec63b22f9d50a258b7c6cbc133458f",
}

EXPECTED_CORPUS_HASHES = {
    ISIL_ROOT: "efb834fe861219e3410253ae849ac5b98c241e7fffb912bdd616939f79807bc7",
    DIFFABLE_ROOT: "0c0bfba52a4fd08335ddc59b47e9d845ebc24101d1d2959a45395d28d34baa58",
}

EXPECTED_RANDOM_CALLSITE_INPUTS = {
    ASSEMBLY_CSHARP_ISIL / "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    ASSEMBLY_CSHARP_ISIL / "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    ASSEMBLY_CSHARP_ISIL / "dns.txt": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
}

EXPECTED_RANDOM_CALLSITE_TOTALS = {
    "assembly_csharp_isil_files": 161,
    "call_instructions": {"get_value": 210, "Range": 131, "RandomRangeInt": 0},
    "methods_with_calls": 33,
    "files_with_calls": 6,
}

RNG_STATE_API = re.compile(
    r"(?:UnityEngine\s*\.\s*)?Random\s*(?:\.|::)\s*"
    r"(?:InitState|state|GetState|SetState|get_state|set_state)\b",
    re.IGNORECASE,
)
METHOD_HEADER = re.compile(r"^Method:\s*(.+?)\s*$")
RNG_CALL = re.compile(r"\bCall\s+Random\.(get_value|Range|RandomRangeInt)\b")

NATIVE_RANDOM_WRAPPERS = [
    {
        "method": "UnityEngine.Random.Range(System.Single, System.Single)",
        "entry_va": 0x016E6724,
        "icall_name": "UnityEngine.Random::Range(System.Single,System.Single)",
        "name_adrp_va": 0x016E6750,
        "name_add_va": 0x016E6754,
        "resolver_call_va": 0x016E6760,
        "cache_store_va": 0x016E676C,
        "dispatch_va": 0x016E677C,
        "cache_slot": "[X19 + 0x2D8]",
    },
    {
        "method": "UnityEngine.Random.Range(System.Int32, System.Int32)",
        "entry_va": 0x016E6780,
        "icall_name": "UnityEngine.Random::RandomRangeInt(System.Int32,System.Int32)",
        "name_adrp_va": 0x016E67AC,
        "name_add_va": 0x016E67B0,
        "resolver_call_va": 0x016E67C0,
        "cache_store_va": 0x016E67D0,
        "dispatch_va": 0x016E67E0,
        "cache_slot": "[X19 + 0x2E0]",
    },
    {
        "method": "UnityEngine.Random.RandomRangeInt(System.Int32, System.Int32)",
        "entry_va": 0x016E67E4,
        "icall_name": "UnityEngine.Random::RandomRangeInt(System.Int32,System.Int32)",
        "name_adrp_va": 0x016E6810,
        "name_add_va": 0x016E6814,
        "resolver_call_va": 0x016E6824,
        "cache_store_va": 0x016E6834,
        "dispatch_va": 0x016E6844,
        "cache_slot": "[X19 + 0x2E0]",
    },
    {
        "method": "UnityEngine.Random.get_value()",
        "entry_va": 0x016E6848,
        "icall_name": "UnityEngine.Random::get_value()",
        "name_adrp_va": 0x016E686C,
        "name_add_va": 0x016E6870,
        "resolver_call_va": 0x016E6874,
        "cache_store_va": 0x016E6878,
        "dispatch_va": 0x016E6884,
        "cache_slot": "[X19 + 0x2E8]",
    },
]

NATIVE_RANDOM_REGISTRATIONS = [
    {
        "method": "UnityEngine.Random.Range(System.Single, System.Single)",
        "name": "UnityEngine.Random::Range",
        "name_adrp_va": 0x76044,
        "name_add_va": 0x76048,
        "native_adrp_va": 0x7604C,
        "native_add_va": 0x76050,
        "registration_branch_va": 0x76054,
        "native_entry_va": 0x6A2C0,
    },
    {
        "method": "UnityEngine.Random.RandomRangeInt(System.Int32, System.Int32)",
        "name": "UnityEngine.Random::RandomRangeInt",
        "name_adrp_va": 0x76058,
        "name_add_va": 0x7605C,
        "native_adrp_va": 0x76060,
        "native_add_va": 0x76064,
        "registration_branch_va": 0x76068,
        "native_entry_va": 0x6A330,
    },
    {
        "method": "UnityEngine.Random.get_value()",
        "name": "UnityEngine.Random::get_value",
        "name_adrp_va": 0x7606C,
        "name_add_va": 0x76070,
        "native_adrp_va": 0x76074,
        "native_add_va": 0x76078,
        "registration_branch_va": 0x7607C,
        "native_entry_va": 0x6A35C,
    },
]

XORSHIFT128_STEPS_FLOAT = [
    0xB9400008, 0x4A082D08, 0xFC404000, 0xFD000000, 0xB9400C09,
    0x4A482108, 0x4A090108, 0x4A494D08, 0x29012009,
]
XORSHIFT128_STEPS_INT = [
    0xB9400009, 0x4A092D29, 0xFC404000, 0xFD000000, 0xB9400C0A,
    0x4A492129, 0x4A0A0129, 0x4A4A4D29, 0x2901240A,
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_arm64_word(binary: bytes, address: int) -> int:
    # The hash-pinned Mach-O has __TEXT vmaddr=0 and fileoff=0.
    if address < 0 or address + 4 > len(binary):
        raise RuntimeError(f"instruction address is outside UnityFramework: 0x{address:X}")
    return int.from_bytes(binary[address : address + 4], "little")


def expect_arm64_words(binary: bytes, start: int, expected: list[int], label: str) -> list[dict]:
    observed = []
    for index, word in enumerate(expected):
        address = start + index * 4
        actual = read_arm64_word(binary, address)
        if actual != word:
            raise RuntimeError(
                f"{label} instruction mismatch at 0x{address:X}: "
                f"expected 0x{word:08X}, got 0x{actual:08X}"
            )
        observed.append({"va": f"0x{address:08X}", "word": f"0x{actual:08X}"})
    return observed


def decode_bl_target(address: int, instruction: int) -> int:
    if instruction >> 26 != 0b100101:
        raise RuntimeError(f"expected ARM64 BL at 0x{address:X}, got 0x{instruction:08X}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def decode_b_target(address: int, instruction: int) -> int:
    if (instruction & 0xFC000000) != 0x14000000:
        raise RuntimeError(f"expected ARM64 B at 0x{address:X}, got 0x{instruction:08X}")
    immediate = instruction & 0x03FFFFFF
    if immediate & (1 << 25):
        immediate -= 1 << 26
    return address + (immediate << 2)


def decode_adrp_add_target(adrp_address: int, adrp: int, add: int) -> int:
    if (adrp & 0x9F000000) != 0x90000000:
        raise RuntimeError(f"expected ARM64 ADRP at 0x{adrp_address:X}, got 0x{adrp:08X}")
    if (add & 0x7F000000) != 0x11000000 or (add & (1 << 31)) == 0:
        raise RuntimeError(f"expected 64-bit ARM64 ADD immediate, got 0x{add:08X}")
    adrp_rd = adrp & 0x1F
    add_rd = add & 0x1F
    add_rn = (add >> 5) & 0x1F
    if adrp_rd != add_rd or adrp_rd != add_rn:
        raise RuntimeError("ADRP/ADD register chain does not preserve the resolved string pointer")
    immediate = (((adrp >> 5) & 0x7FFFF) << 2) | ((adrp >> 29) & 0x3)
    if immediate & (1 << 20):
        immediate -= 1 << 21
    page = (adrp_address & ~0xFFF) + (immediate << 12)
    add_immediate = (add >> 10) & 0xFFF
    if add & (1 << 22):
        add_immediate <<= 12
    return page + add_immediate


def verify_native_binary_wrapper_surface() -> dict:
    binary = UNITY_FRAMEWORK.read_bytes()
    wrappers = []
    for item in NATIVE_RANDOM_WRAPPERS:
        name_adrp = read_arm64_word(binary, item["name_adrp_va"])
        name_add = read_arm64_word(binary, item["name_add_va"])
        name_va = decode_adrp_add_target(item["name_adrp_va"], name_adrp, name_add)
        name_end = binary.find(b"\0", name_va)
        if name_end < 0:
            raise RuntimeError(f"unterminated Unity Random internal-call name at 0x{name_va:X}")
        actual_name = binary[name_va:name_end].decode("utf-8", errors="strict")
        if actual_name != item["icall_name"]:
            raise RuntimeError(
                f"Unity Random internal-call name mismatch for {item['method']}: "
                f"expected {item['icall_name']!r}, got {actual_name!r}"
            )

        resolver_target = decode_bl_target(
            item["resolver_call_va"], read_arm64_word(binary, item["resolver_call_va"])
        )
        if resolver_target != 0x00A548C4:
            raise RuntimeError(
                f"Unity Random resolver target mismatch for {item['method']}: 0x{resolver_target:X}"
            )

        store = read_arm64_word(binary, item["cache_store_va"])
        dispatch = read_arm64_word(binary, item["dispatch_va"])
        if store not in {0xF9016E60, 0xF9017262, 0xF9017660}:
            raise RuntimeError(f"unrecognized Unity Random cache store at 0x{item['cache_store_va']:X}")
        if dispatch not in {0xD61F0000, 0xD61F0040}:
            raise RuntimeError(f"unrecognized Unity Random indirect dispatch at 0x{item['dispatch_va']:X}")

        wrappers.append({
            "method": item["method"],
            "entry_va": f"0x{item['entry_va']:08X}",
            "icall_name_va": f"0x{name_va:08X}",
            "icall_name": actual_name,
            "resolver_call_va": f"0x{item['resolver_call_va']:08X}",
            "resolver_target_va": f"0x{resolver_target:08X}",
            "cache_store_va": f"0x{item['cache_store_va']:08X}",
            "cache_store_instruction": f"0x{store:08X}",
            "cache_slot": item["cache_slot"],
            "dispatch_va": f"0x{item['dispatch_va']:08X}",
            "dispatch_instruction": f"0x{dispatch:08X}",
        })

    if len(wrappers) != 4:
        raise RuntimeError(f"expected 4 native Unity Random wrappers, found {len(wrappers)}")
    if wrappers[1]["icall_name"] != wrappers[2]["icall_name"]:
        raise RuntimeError("integer Range and RandomRangeInt no longer share an internal-call name")
    if wrappers[1]["cache_slot"] != wrappers[2]["cache_slot"]:
        raise RuntimeError("integer Range and RandomRangeInt no longer share an internal-call cache slot")

    return {
        "authority": "hash-pinned-shipped-UnityFramework-arm64-machine-code",
        "binary_sha256": EXPECTED_HASHES[UNITY_FRAMEWORK],
        "address_mapping": "REA Mach-O inspection records __TEXT vmaddr=0 and fileoff=0, so VA equals file offset for these code/string reads.",
        "architecture": "arm64",
        "wrapper_count": len(wrappers),
        "wrappers": wrappers,
        "conclusion": "All four machine-code wrappers resolve and cache a function pointer through 0xA548C4 before indirect dispatch. Integer Range and RandomRangeInt use the same internal-call name and cache slot. The wrapper code does not reveal the native implementation or PRNG state.",
    }


def verify_native_rng_implementation() -> dict:
    binary = UNITY_FRAMEWORK.read_bytes()
    registrations = []
    for item in NATIVE_RANDOM_REGISTRATIONS:
        name_adrp = read_arm64_word(binary, item["name_adrp_va"])
        name_add = read_arm64_word(binary, item["name_add_va"])
        name_va = decode_adrp_add_target(item["name_adrp_va"], name_adrp, name_add)
        name_end = binary.find(b"\0", name_va)
        if name_end < 0:
            raise RuntimeError(f"unterminated native registration name at 0x{name_va:X}")
        actual_name = binary[name_va:name_end].decode("utf-8", errors="strict")
        if actual_name != item["name"]:
            raise RuntimeError(
                f"native Random registration name mismatch for {item['method']}: {actual_name!r}"
            )

        native_adrp = read_arm64_word(binary, item["native_adrp_va"])
        native_add = read_arm64_word(binary, item["native_add_va"])
        native_va = decode_adrp_add_target(item["native_adrp_va"], native_adrp, native_add)
        if native_va != item["native_entry_va"]:
            raise RuntimeError(
                f"native Random registration target mismatch for {item['method']}: 0x{native_va:X}"
            )
        registration_target = decode_b_target(
            item["registration_branch_va"], read_arm64_word(binary, item["registration_branch_va"])
        )
        if registration_target != 0x247BD0:
            raise RuntimeError(f"native Random registration helper changed: 0x{registration_target:X}")

        registrations.append({
            "method": item["method"],
            "registration_name_va": f"0x{name_va:08X}",
            "registration_name": actual_name,
            "native_entry_va": f"0x{native_va:08X}",
            "registration_helper_va": f"0x{registration_target:08X}",
        })

    # The shared helper retains the supplied name and implementation pointer
    # across optional registration callbacks before tail-calling IL2CPP.
    helper_anchors = [
        (0x247BE0, 0xAA0103F3),  # MOV X19, X1
        (0x247BE4, 0xAA0003F4),  # MOV X20, X0
        (0x247C24, 0xAA1403E0),  # MOV X0, X20
        (0x247C28, 0xAA1303E1),  # MOV X1, X19
    ]
    for address, expected in helper_anchors:
        actual = read_arm64_word(binary, address)
        if actual != expected:
            raise RuntimeError(f"native call registration helper changed at 0x{address:X}")
    il2cpp_add_target = decode_b_target(0x247C38, read_arm64_word(binary, 0x247C38))
    if il2cpp_add_target != 0xA52384:
        raise RuntimeError(f"native call registration no longer reaches il2cpp_add_internal_call: 0x{il2cpp_add_target:X}")

    # All three implemented random accessors fetch the same four-word state.
    state_getter_calls = {
        "0x0006A2D4": decode_bl_target(0x6A2D4, read_arm64_word(binary, 0x6A2D4)),
        "0x0006A344": decode_bl_target(0x6A344, read_arm64_word(binary, 0x6A344)),
        "0x0006A364": decode_bl_target(0x6A364, read_arm64_word(binary, 0x6A364)),
    }
    if set(state_getter_calls.values()) != {0x17ACEC}:
        raise RuntimeError(f"native Random methods no longer share the state getter: {state_getter_calls}")
    accessor_adrp = read_arm64_word(binary, 0x17ACEC)
    accessor_ldr = read_arm64_word(binary, 0x17ACF0)
    state_page = (0x17ACEC & ~0xFFF)
    page_imm = (((accessor_adrp >> 5) & 0x7FFFF) << 2) | ((accessor_adrp >> 29) & 3)
    if page_imm & (1 << 20):
        page_imm -= 1 << 21
    state_page += page_imm << 12
    if (accessor_ldr & 0xFFC00000) != 0xF9400000:
        raise RuntimeError("native Random state getter no longer performs an unsigned 64-bit load")
    if (accessor_ldr & 0x1F) != 0 or ((accessor_ldr >> 5) & 0x1F) != 8:
        raise RuntimeError("native Random state getter register flow changed")
    state_global = state_page + (((accessor_ldr >> 10) & 0xFFF) * 8)
    if state_global != 0x204DB88:
        raise RuntimeError(f"native Random state global changed: 0x{state_global:X}")

    xorshift_sites = {
        "float_range": expect_arm64_words(binary, 0x6A2D8, XORSHIFT128_STEPS_FLOAT, "float Range xorshift128"),
        "integer_range_forward": expect_arm64_words(binary, 0x7802C, XORSHIFT128_STEPS_INT, "integer Range xorshift128 forward"),
        "integer_range_reverse": expect_arm64_words(binary, 0x78068, XORSHIFT128_STEPS_INT, "integer Range xorshift128 reverse"),
        "get_value": expect_arm64_words(binary, 0x6A368, XORSHIFT128_STEPS_FLOAT, "get_value xorshift128"),
    }

    # Verify the 23-bit fraction path and IEEE-754 scale used by value/float Range.
    float_value_words = [
        (0x6A2FC, 0x12005908),  # AND W8, W8, #0x7FFFFF
        (0x6A300, 0x1E230100),  # UCVTF S0, W8
        (0x6A38C, 0x12005908),
        (0x6A390, 0x1E230100),
    ]
    for address, expected in float_value_words:
        if read_arm64_word(binary, address) != expected:
            raise RuntimeError(f"native Random 23-bit float conversion changed at 0x{address:X}")
    scale_adrp = read_arm64_word(binary, 0x6A304)
    scale_load = read_arm64_word(binary, 0x6A308)
    scale_page_imm = (((scale_adrp >> 5) & 0x7FFFF) << 2) | ((scale_adrp >> 29) & 3)
    if scale_page_imm & (1 << 20):
        scale_page_imm -= 1 << 21
    scale_page = (0x6A304 & ~0xFFF) + (scale_page_imm << 12)
    if (scale_load & 0xFFC00000) != 0xBD400000:
        raise RuntimeError("native Random float scale is no longer loaded as an ARM64 single")
    scale_va = scale_page + (((scale_load >> 10) & 0xFFF) * 4)
    if scale_va != 0x1A41310 or len(binary) < scale_va + 4:
        raise RuntimeError(f"native Random scale constant location changed: 0x{scale_va:X}")
    import struct
    scale_word = int.from_bytes(binary[scale_va : scale_va + 4], "little")
    if scale_word != 0x34000001:
        raise RuntimeError(f"native Random scale constant bits changed: 0x{scale_word:08X}")
    observed_scale = struct.unpack("<f", binary[scale_va : scale_va + 4])[0]

    # Integer Range delegates to a helper that computes a uint32 modulo width.
    integer_helper_target = decode_b_target(0x6A358, read_arm64_word(binary, 0x6A358))
    integer_helper_words = [
        (0x78020, 0x6B020028),  # SUBS W8,W1,W2
        (0x78024, 0x540001EA),  # B.GE to separate equal/reversed path
        (0x78050, 0x1AC8092A),  # UDIV W10,W9,W8
        (0x78054, 0x1B08A548),  # MSUB W8,W10,W8,W9 => unsigned remainder
        (0x78058, 0x0B010101),  # ADD W1,W8,W1
        (0x7808C, 0x1AC8092A),
        (0x78090, 0x4B0903E9),  # NEG W9,W9
        (0x78094, 0x1B082548),  # MADD W8,W10,W8,W9
        (0x78098, 0x0B080021),  # ADD W1,W1,W8
    ]
    for address, expected in integer_helper_words:
        if read_arm64_word(binary, address) != expected:
            raise RuntimeError(f"native Random integer range instruction changed at 0x{address:X}")
    if integer_helper_target != 0x78020:
        raise RuntimeError(f"RandomRangeInt helper target changed: 0x{integer_helper_target:X}")

    state_template = [
        int.from_bytes(binary[0x1A44F20 + offset : 0x1A44F24 + offset], "little")
        for offset in (0, 4, 8, 12)
    ]
    if state_template != [0, 1, 0x6C078966, 0x714ACB3F]:
        raise RuntimeError(f"native Random initial-state template changed: {state_template}")
    initializer_anchors = [
        (0x17AC54, 0xD000C648),  # ADRP X8, 0x1A44000
        (0x17AC58, 0x3DC3C900),  # LDR Q0, [X8, #0xF20]
        (0x17AC5C, 0x3D8003E0),  # STR Q0, [SP]
        (0x17AC60, 0x910003E0),  # MOV X0, SP
        (0x17AC64, 0x94000025),  # BL 0x17ACF8
        (0x17AC68, 0xA94027E8),  # LDP X8, X9, [SP]
        (0x17AC6C, 0xA9002668),  # STP X8, X9, [X19]
        (0x17AC70, 0xF000F688),  # ADRP X8, 0x204D000
        (0x17AC74, 0xF905C513),  # STR X19, [X8, #0xB88]
    ]
    for address, expected in initializer_anchors:
        if read_arm64_word(binary, address) != expected:
            raise RuntimeError(f"native Random state initializer changed at 0x{address:X}")

    constructor_va = decode_adrp_add_target(
        0x17AEA4, read_arm64_word(binary, 0x17AEA4), read_arm64_word(binary, 0x17AEA8)
    )
    destructor_va = decode_adrp_add_target(
        0x17AEAC, read_arm64_word(binary, 0x17AEAC), read_arm64_word(binary, 0x17AEB0)
    )
    if constructor_va != 0x17AC24 or destructor_va != 0x17ACB0:
        raise RuntimeError("native Random initializer constructor/destructor registration changed")
    init_registration_target = decode_bl_target(0x17AEC0, read_arm64_word(binary, 0x17AEC0))
    if init_registration_target != 0x2040EC:
        raise RuntimeError("native Random initializer registration helper changed")
    initializer_offsets = [
        int.from_bytes(binary[offset : offset + 4], "little")
        for offset in range(0x19859A0, 0x19859A0 + 2292, 4)
    ]
    if initializer_offsets.count(0x17AE34) != 1:
        raise RuntimeError("native Random static initializer registration offset changed")
    initializer_table_entry_va = 0x19859A0 + initializer_offsets.index(0x17AE34) * 4

    # The constructor helper requests 16 OS-random bytes before installing the
    # state. Pin the success path and its /dev/urandom -> /dev/random open path.
    entropy_length_instruction = read_arm64_word(binary, 0x17AD20)
    if entropy_length_instruction != 0x52800201:  # MOV W1, #16
        raise RuntimeError("native Random initializer entropy length changed")
    entropy_helper_va = decode_bl_target(0x17AD24, read_arm64_word(binary, 0x17AD24))
    if entropy_helper_va != 0x21338C:
        raise RuntimeError(f"native Random entropy helper changed: 0x{entropy_helper_va:X}")
    entropy_success_branch = read_arm64_word(binary, 0x17AD28)
    if entropy_success_branch != 0x370006E0:  # TBNZ W0, #0, success/return
        raise RuntimeError("native Random initializer entropy-success branch changed")

    entropy_paths = []
    for item in [
        {
            "path": "/dev/urandom",
            "name_adrp_va": 0x2133A4,
            "name_add_va": 0x2133A8,
            "open_flags_va": 0x2133AC,
            "open_call_va": 0x2133B0,
        },
        {
            "path": "/dev/random",
            "name_adrp_va": 0x2133BC,
            "name_add_va": 0x2133C0,
            "open_flags_va": 0x2133C4,
            "open_call_va": 0x2133C8,
        },
    ]:
        name_va = decode_adrp_add_target(
            item["name_adrp_va"],
            read_arm64_word(binary, item["name_adrp_va"]),
            read_arm64_word(binary, item["name_add_va"]),
        )
        name_end = binary.find(b"\0", name_va)
        actual_path = binary[name_va:name_end].decode("utf-8", errors="strict")
        if actual_path != item["path"]:
            raise RuntimeError(f"native entropy device path changed: {actual_path!r}")
        flags_word = read_arm64_word(binary, item["open_flags_va"])
        if (flags_word & 0x7F800000) != 0x52800000 or (flags_word & 0x1F) != 1:
            raise RuntimeError("native entropy open flags are no longer loaded by MOV W1 immediate")
        flags = (flags_word >> 5) & 0xFFFF
        open_target = decode_bl_target(
            item["open_call_va"], read_arm64_word(binary, item["open_call_va"])
        )
        if open_target != 0x197FBA4:
            raise RuntimeError("native entropy path no longer calls the pinned open wrapper")
        entropy_paths.append({"path": actual_path, "open_flags": flags})

    entropy_read_target = decode_bl_target(0x2133E0, read_arm64_word(binary, 0x2133E0))
    entropy_close_target = decode_bl_target(0x2133F0, read_arm64_word(binary, 0x2133F0))
    if entropy_read_target != 0x197FDFC or entropy_close_target != 0x197F334:
        raise RuntimeError("native entropy read/close wrappers changed")
    if read_arm64_word(binary, 0x2133E4) != 0xEB13001F or read_arm64_word(binary, 0x2133E8) != 0x1A9F17F3:
        raise RuntimeError("native entropy helper no longer requires an exact-length read")
    entropy_helper_anchors = [
        (0x21339C, 0xAA0103F3),  # MOV X19, X1 (requested byte count)
        (0x2133A0, 0xAA0003F4),  # MOV X20, X0 (caller state buffer)
        (0x2133B4, 0xAA0003F5),  # MOV X21, X0 (first open result)
        (0x2133B8, 0x36F800E0),  # TBZ X0, #31, read path; negative opens try fallback
        (0x2133CC, 0xAA0003F5),  # MOV X21, X0 (fallback open result)
        (0x2133D0, 0x37F801C0),  # TBNZ X0, #63, failure path
        (0x2133D4, 0xAA1503E0),  # MOV X0, X21 (fd)
        (0x2133D8, 0xAA1403E1),  # MOV X1, X20 (destination buffer)
        (0x2133DC, 0xAA1303E2),  # MOV X2, X19 (requested length)
        (0x2133E4, 0xEB13001F),  # CMP X0, X19
        (0x2133E8, 0x1A9F17F3),  # CSET W19, EQ
        (0x2133EC, 0xAA1503E0),  # MOV X0, X21 before close
        (0x2133F4, 0xAA1303E0),  # return exact-read success flag
        (0x213408, 0x52800013),  # MOV W19, #0 on open failure
    ]
    for address, expected in entropy_helper_anchors:
        if read_arm64_word(binary, address) != expected:
            raise RuntimeError(f"native entropy helper instruction changed at 0x{address:08X}")

    constructor_dispatch = verify_native_constructor_dispatch(binary)

    return {
        "authority": "hash-pinned-shipped-UnityFramework-arm64-machine-code",
        "binary_sha256": EXPECTED_HASHES[UNITY_FRAMEWORK],
        "native_icall_registration": {
            "entries": registrations,
            "shared_add_internal_call_helper_va": "0x00247BD0",
            "il2cpp_add_internal_call_va": f"0x{il2cpp_add_target:08X}",
            "interpretation": "The executable registration stubs pass the exact method name and native implementation address through the shared helper to IL2CPP internal-call registration.",
        },
        "state": {
            "shared_getter_va": "0x00017ACEC",
            "global_pointer_slot_va": f"0x{state_global:08X}",
            "core_state_shape": "four consecutive uint32 state words, updated in place by the verified xorshift128 transition",
            "initializer_table_va": "0x019859A0",
            "initializer_table_entry_va": f"0x{initializer_table_entry_va:08X}",
            "initializer_function_va": "0x0017AE34",
            "initializer_constructor_va": f"0x{constructor_va:08X}",
            "initializer_destructor_va": f"0x{destructor_va:08X}",
            "initializer_registration_helper_va": f"0x{init_registration_target:08X}",
            "constructor_registration_and_dispatch": constructor_dispatch,
            "bootstrap_template_va": "0x001A44F20",
            "bootstrap_template_words": [f"0x{word:08X}" for word in state_template],
            "initializer_helper_va": "0x0017ACF8",
            "seed_source": {
                "status": "PASS_HASH_PINNED_OS_ENTROPY_SUCCESS_PATH",
                "requested_bytes": 16,
                "devices": entropy_paths,
                "read_wrapper_va": f"0x{entropy_read_target:08X}",
                "close_wrapper_va": f"0x{entropy_close_target:08X}",
                "helper_instruction_anchors": [
                    {"va": f"0x{address:08X}", "word": f"0x{word:08X}"}
                    for address, word in entropy_helper_anchors
                ],
                "fallback_device_attempt_condition": "The /dev/random open is attempted only when the /dev/urandom open result is negative.",
                "read_must_match_requested_length": True,
                "success_path": "If the registered constructor runs and the read returns exactly 16 bytes, the OS bytes overwrite the bootstrap template and are installed as the four-word state.",
                "fallback_path": "If neither device can be opened or the exact-length read fails, helper 0x17ACF8 continues through a separate fallback path that is not yet decoded.",
            },
            "runtime_seed_state": "The entropy source is mapped, but the concrete 128-bit bytes differ per process and were not observed in the running app.",
        },
        "xorshift128_transition_instruction_evidence": xorshift_sites,
        "value_and_float_range": {
            "uint32_output_mask": "0x7FFFFF",
            "float_scale_address_va": f"0x{scale_va:08X}",
            "float_scale": observed_scale,
            "float_scale_word": f"0x{scale_word:08X}",
            "float_scale_exact": "float32(1 / (2^23 - 1))",
            "get_value_interval": "[0, 1]",
            "range_formula": "min * r + max * (1 - r), where r is the verified get_value output",
            "range_draws_per_call": 1,
        },
        "integer_range": {
            "helper_va": f"0x{integer_helper_target:08X}",
            "normal_bounds": "For signed min < max, result = min + (next_uint32 % (max - min)); upper bound is exclusive.",
            "equal_bounds": "Returns min without advancing the state.",
            "reversed_bounds": "Separate signed-comparison path uses unsigned division over the 32-bit wrapped width and negates the remainder before adding to min.",
            "modulo_bias": True,
        },
        "conclusion": "The shipped binary reveals the xorshift128 state transition, all three exposed native RNG operations, and the constructor's OS-entropy success path. Static data flow connects the registered constructor to a guarded callback dispatcher; this does not observe its runtime invocation time. If that constructor runs and reads exactly 16 bytes, those bytes become the state. The per-process bytes and the helper's read-failure fallback remain unresolved.",
    }


def verify_native_constructor_dispatch(binary: bytes) -> dict:
    """Pin registration separately from the guarded constructor invocation path."""
    registration_words = expect_arm64_words(binary, 0x2040EC, [
        0xA9010801, 0xF9000404, 0xB9000003, 0x3900801F, 0xF000F248,
        0xF9442909, 0xA902FC09, 0xB4000049, 0xF9001920, 0xF9042900,
        0xD65F03C0,
    ], "constructor registration helper")
    node_words = expect_arm64_words(binary, 0x17AE9C, [
        0xD000F393, 0x91000273, 0x90000001, 0x91309021, 0x90000002,
        0x9132C042, 0xAA1303E0, 0x52800003, 0xD2800004, 0x9402248B,
    ], "RNG constructor registration arguments")
    dispatch_words = expect_arm64_words(binary, 0x2057D8, [
        0xF873690A, 0xF9400949, 0xB40000C9, 0x3940814B, 0x3500008B,
        0xF9400540, 0xD63F0120, 0xF94007E8, 0xF8736909, 0x39008135,
        0x91002273, 0xEB13029F, 0x54FFFE81,
    ], "guarded constructor callback dispatch")
    head_words = expect_arm64_words(binary, 0x205744, [
        0xD000F248, 0xF9442913, 0xB4000273,
    ], "constructor dispatcher list head")
    traversal_words = expect_arm64_words(binary, 0x20576C, [
        0xF8347913, 0xF9401673, 0xB40000D3,
    ], "constructor dispatcher list traversal")
    node_va = decode_adrp_add_target(0x17AE9C, read_arm64_word(binary, 0x17AE9C), read_arm64_word(binary, 0x17AEA0))
    if node_va != 0x1FEC000:
        raise RuntimeError("RNG constructor registration node changed")
    head_adrp = read_arm64_word(binary, 0x2040FC)
    head_imm = (((head_adrp >> 5) & 0x7FFFF) << 2) | ((head_adrp >> 29) & 3)
    if head_imm & (1 << 20):
        head_imm -= 1 << 21
    head_va = (0x2040FC & ~0xFFF) + (head_imm << 12) + (((read_arm64_word(binary, 0x204100) >> 10) & 0xFFF) * 8)
    if head_va != 0x204F850:
        raise RuntimeError("constructor registration list head changed")

    layout = json.loads(REA_MACHO.read_text(encoding="utf-8"))
    sections = [section for segment in layout["normalized_result"]["segments"]["items"]
                for section in segment.get("sections", {}).get("items", [])]
    text = next(section for section in sections if section["segment"] == "__TEXT" and section["name"] == "__text")
    start = int(text["address"], 16)
    end = start + text["size"]
    if (start, end, text["file_offset"]) != (0x4000, 0xAD0C04, 0x4000):
        raise RuntimeError("REA native __text range changed")
    callers = []
    for address in range(start, end, 4):
        word = read_arm64_word(binary, address)
        opcode = word & 0xFC000000
        if opcode not in (0x14000000, 0x94000000):
            continue
        target = decode_bl_target(address, word) if opcode == 0x94000000 else decode_b_target(address, word)
        if target == 0x205718:
            callers.append({"va": f"0x{address:08X}", "word": f"0x{word:08X}", "kind": "BL" if opcode == 0x94000000 else "B"})
    if [(item["va"], item["word"]) for item in callers] != [("0x0018B87C", "0x9401E7A7"), ("0x00229158", "0x97FF7170")]:
        raise RuntimeError("bounded constructor dispatcher direct caller inventory changed")

    return {
        "status": "PASS_HASH_PINNED_STATIC_CONSTRUCTOR_REGISTRATION_AND_GUARDED_DISPATCH",
        "observed": {
            "registration_helper_va": "0x002040EC",
            "registration_node_va": f"0x{node_va:08X}",
            "list_head_pointer_va": f"0x{head_va:08X}",
            "registration_effect": "Stores constructor at node+0x10, destructor at +0x18, context at +0x08, priority at +0x00 and initialized=false at +0x20, then links the node through +0x28/+0x30. This complete helper body does not call the constructor.",
            "rng_registration_arguments": {"constructor": "0x0017AC24", "destructor": "0x0017ACB0", "priority": 0, "context": 0},
            "dispatcher_va": "0x00205718",
            "dispatcher_effect": "Traverses the same list through node+0x28, then invokes node+0x10 only when non-null and node+0x20 is false, passing node+0x08 in X0; it sets node+0x20=true after the guarded call.",
            "direct_callers": callers,
        },
        "inferred": "After the RNG node is registered, an execution of the recovered dispatcher can invoke its constructor once while its initialized flag remains false. This is a static pointer/data-flow result, not an observed startup event.",
        "unresolved": ["The dispatcher invocation time and ordering in a particular original-app process.", "The concrete entropy bytes, first runtime RNG draw, and full cross-system draw ordering."],
        "bounded_direct_caller_inventory": {"section": "__TEXT,__text", "start_va": f"0x{start:08X}", "end_va_exclusive": f"0x{end:08X}", "expected_callers": 2, "produced_callers": len(callers), "limitations": "Only direct ARM64 B/BL targets in this native __text section are enumerated; indirect and other-section callers are outside this negative-search boundary."},
        "reused_rea_layout": {"path": REA_MACHO.relative_to(PROJECT).as_posix(), "sha256": EXPECTED_HASHES[REA_MACHO], "evidence_id": layout["evidence_id"]},
        "raw_instruction_evidence": {"registration": registration_words, "rng_node_arguments": node_words, "head_load": head_words, "list_traversal": traversal_words, "guarded_dispatch": dispatch_words},
    }


def corpus_inventory(root: Path, suffix: str) -> dict:
    files = sorted(path for path in root.rglob(f"*{suffix}") if path.is_file())
    if not files:
        raise RuntimeError(f"no {suffix} source files found under {root}")

    digest = hashlib.sha256()
    matches = []
    for path in files:
        relative = path.relative_to(root).as_posix()
        data = path.read_bytes()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(data)
        digest.update(b"\0")
        text = data.decode("utf-8", errors="replace")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if RNG_STATE_API.search(line):
                matches.append({
                    "path": path.relative_to(PROJECT).as_posix(),
                    "line": line_number,
                    "text": line.strip(),
                })

    return {
        "root": root.relative_to(PROJECT).as_posix(),
        "included_files": f"**/*{suffix}",
        "file_count": len(files),
        "corpus_sha256": digest.hexdigest(),
        "hash_recipe": "SHA-256 over sorted relative POSIX path + NUL + raw bytes + NUL for each included file",
        "rng_state_api_pattern": RNG_STATE_API.pattern,
        "rng_state_api_match_count": len(matches),
        "matches": matches,
    }


def verify_get_value_wrapper() -> dict:
    text = RANDOM_ISIL.read_text(encoding="utf-8")
    marker = "Method: System.Single get_value()"
    if marker not in text:
        raise RuntimeError("UnityEngine.Random.get_value ISIL method is missing")
    body = text.split(marker, 1)[1].split("\nMethod:", 1)[0]
    required = [
        "0x016E6848",
        "BL 0xA548C4",
        "STR X0, [X19 + 0x2E8]",
        "CallNoReturn X0",
    ]
    missing = [anchor for anchor in required if anchor not in body]
    if missing:
        raise RuntimeError(f"get_value wrapper anchors missing: {missing}")
    return {
        "method": "UnityEngine.Random.get_value",
        "entry_va": "0x016E6848",
        "resolver_call_va": "0xA548C4",
        "cached_icall_slot_offset": "0x2E8",
        "verified_anchors": required,
        "interpretation": "The managed binding caches and indirectly calls a resolved native internal-call pointer; this wrapper body does not expose the RNG algorithm or state initializer.",
    }


def verify_native_wrapper_surface() -> dict:
    text = RANDOM_ISIL.read_text(encoding="utf-8")
    definitions = [
        {
            "method": "UnityEngine.Random.Range(System.Single, System.Single)",
            "marker": "Method: System.Single Range(System.Single minInclusive, System.Single maxInclusive)",
            "entry_va": "0x016E6724",
            "cache_slot": "[X19 + 0x2D8]",
            "cache_store": "STR X0, [X19 + 0x2D8]",
            "dispatch": "BR X0",
        },
        {
            "method": "UnityEngine.Random.Range(System.Int32, System.Int32)",
            "marker": "Method: System.Int32 Range(System.Int32 minInclusive, System.Int32 maxExclusive)",
            "entry_va": "0x016E6780",
            "cache_slot": "[X19 + 0x2E0]",
            "cache_store": "STR X2, [X19 + 0x2E0]",
            "dispatch": "BR X2",
        },
        {
            "method": "UnityEngine.Random.RandomRangeInt(System.Int32, System.Int32)",
            "marker": "Method: System.Int32 RandomRangeInt(System.Int32 minInclusive, System.Int32 maxExclusive)",
            "entry_va": "0x016E67E4",
            "cache_slot": "[X19 + 0x2E0]",
            "cache_store": "STR X2, [X19 + 0x2E0]",
            "dispatch": "BR X2",
        },
        {
            "method": "UnityEngine.Random.get_value()",
            "marker": "Method: System.Single get_value()",
            "entry_va": "0x016E6848",
            "cache_slot": "[X19 + 0x2E8]",
            "cache_store": "STR X0, [X19 + 0x2E8]",
            "dispatch": "BR X0",
        },
    ]
    for index, method in enumerate(definitions):
        if method["marker"] not in text:
            raise RuntimeError(f"Unity Random wrapper is missing: {method['method']}")
        body = text.split(method["marker"], 1)[1]
        body = body.split("\nMethod:", 1)[0]
        required = [method["entry_va"], "BL 0xA548C4", method["cache_store"], method["dispatch"]]
        missing = [anchor for anchor in required if anchor not in body]
        if missing:
            raise RuntimeError(f"Unity Random wrapper anchors missing for {method['method']}: {missing}")
        method["resolver_call_va"] = "0xA548C4"
        method["verified_anchors"] = required
        method["interpretation"] = "resolves and caches a native internal-call function pointer, then dispatches indirectly"
        del method["marker"]

    return {
        "source": RANDOM_ISIL.relative_to(PROJECT).as_posix(),
        "source_sha256": EXPECTED_HASHES[RANDOM_ISIL],
        "wrapper_count": len(definitions),
        "wrappers": definitions,
        "conclusion": "All four exposed UnityEngine.Random methods route through the same native resolver; their Cpp2IL wrapper bodies do not expose the PRNG implementation or runtime seed/state.",
    }


def scan_game_random_callsites() -> dict:
    files = sorted(path for path in ASSEMBLY_CSHARP_ISIL.rglob("*.txt") if path.is_file())
    api_counts = {"get_value": 0, "Range": 0, "RandomRangeInt": 0}
    methods = []
    files_with_calls = set()

    for path in files:
        current_method = None
        method_counts = {}
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            header = METHOD_HEADER.match(line)
            if header:
                if current_method and method_counts:
                    methods.append({
                        "file": path.relative_to(ISIL_ROOT).as_posix(),
                        "method": current_method,
                        "call_instructions": sum(method_counts.values()),
                        "api_counts": method_counts,
                    })
                current_method = header.group(1)
                method_counts = {}
                continue

            for api in RNG_CALL.findall(line):
                api_counts[api] += 1
                method_counts[api] = method_counts.get(api, 0) + 1
                files_with_calls.add(path)

        if current_method and method_counts:
            methods.append({
                "file": path.relative_to(ISIL_ROOT).as_posix(),
                "method": current_method,
                "call_instructions": sum(method_counts.values()),
                "api_counts": method_counts,
            })

    totals = {
        "assembly_csharp_isil_files": len(files),
        "call_instructions": api_counts,
        "methods_with_calls": len(methods),
        "files_with_calls": len(files_with_calls),
    }
    if totals != EXPECTED_RANDOM_CALLSITE_TOTALS:
        raise RuntimeError(
            "Assembly-CSharp RNG callsite inventory changed: "
            f"expected {EXPECTED_RANDOM_CALLSITE_TOTALS}, got {totals}"
        )

    input_hashes = {}
    for path, expected in EXPECTED_RANDOM_CALLSITE_INPUTS.items():
        actual = sha256(path)
        if actual != expected:
            raise RuntimeError(f"hash mismatch for RNG callsite input {path}: expected {expected}, got {actual}")
        input_hashes[path.relative_to(PROJECT).as_posix()] = actual

    return {
        "authority": "hash-pinned-shipped-assembly-csharp-isil",
        "directory": ASSEMBLY_CSHARP_ISIL.relative_to(PROJECT).as_posix(),
        "corpus_file_count": len(files),
        "corpus_identity": EXPECTED_CORPUS_HASHES[ISIL_ROOT],
        "instruction_semantics": "counts direct ISIL Call instructions naming Random.get_value or Random.Range; not a runtime draw count",
        "call_instruction_counts": api_counts,
        "total_call_instructions": sum(api_counts.values()),
        "methods_with_calls": len(methods),
        "files_with_calls": len(files_with_calls),
        "hash_pinned_method_inputs": input_hashes,
        "methods": methods,
        "limitations": [
            "ISIL call-instruction counts do not determine runtime branch frequency or the number of draws in a playthrough.",
            "Calls through unresolved native, indirect, reflective, or other-assembly paths are outside this direct-call inventory.",
            "The callsite inventory does not reveal the native PRNG algorithm, process seed/state, or cross-system stream parity.",
        ],
    }


def main() -> None:
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256(path)
        if actual != expected:
            raise RuntimeError(f"hash mismatch for {path}: expected {expected}, got {actual}")

    corpus = [
        corpus_inventory(ISIL_ROOT, ".txt"),
        corpus_inventory(DIFFABLE_ROOT, ".cs"),
    ]
    for item in corpus:
        root = PROJECT / item["root"]
        expected = EXPECTED_CORPUS_HASHES[root]
        if item["corpus_sha256"] != expected:
            raise RuntimeError(
                f"corpus hash mismatch for {root}: expected {expected}, got {item['corpus_sha256']}"
            )

    if any(item["rng_state_api_match_count"] for item in corpus):
        raise RuntimeError("managed RNG initialization/state references were found; review the hits")

    random_callsites = scan_game_random_callsites()
    native_rng_implementation = verify_native_rng_implementation()

    output = {
        "schema_version": 1,
        "status": "PASS_HASH_PINNED_RANDOM_METADATA_SURFACE_4_METHODS; PASS_HASH_PINNED_NATIVE_WRAPPER_CACHE_SURFACE_4_METHODS; PASS_HASH_PINNED_NATIVE_BINARY_WRAPPER_SURFACE_4_METHODS; PASS_HASH_PINNED_NATIVE_XORSHIFT128_AND_RANGE_CORE; PASS_HASH_PINNED_OS_ENTROPY_SUCCESS_PATH; PASS_MANAGED_RNG_STATE_SCAN_0_OF_12137_FILES; PASS_HASH_PINNED_ASSEMBLY_CSHARP_RANDOM_CALLS_341_INSTRUCTIONS_33_METHODS; PROCESS_START_RNG_STATE_AND_STREAM_PARITY_UNRESOLVED",
        "target": {
            "application": "建立门派",
            "version": "1.368/4",
            "unity_version": "2022.3.62f3",
            "unityframework": {
                "path": str(UNITY_FRAMEWORK),
                "sha256": EXPECTED_HASHES[UNITY_FRAMEWORK],
            },
            "metadata": {
                "path": str(METADATA),
                "sha256": EXPECTED_HASHES[METADATA],
                "metadata_version": 31,
            },
        },
        "rea_metadata_observation": {
            "authority": "shipped-artifact",
            "metadata_parent_evidence_id": "ev_98dc0ae100ef68758a93287c7f38b2b10066d18f19e461ee4cb7eba3e2f3e192",
            "type_view_digest": "d4ac99f0d34e9ed5ff7b147f1d531299fd34c35d67b2df1cd471f3ecb24d26ef",
            "method_view_digest": "4f1e40f0618840fd8c588874a2bc4d2fbad26491beee9437aa765a7d08ee0713",
            "metadata_summary_evidence_id": "ev_2e4b68126b29cf187804bc128ad19dcc7e5c10c13f891dba02200921a50bb811",
            "unity_random_type": {
                "namespace": "UnityEngine",
                "name": "Random",
                "type_index": 5576,
                "method_start": 40670,
                "method_count": 4,
            },
            "methods": [
                {"index": 40670, "name": "Range"},
                {"index": 40671, "name": "Range"},
                {"index": 40672, "name": "RandomRangeInt"},
                {"index": 40673, "name": "get_value"},
            ],
            "native_method_address_linkage": {
                "status": "RESOLVED_FROM_HASH_PINNED_NATIVE_REGISTRATION_STUBS",
                "partial_evidence_id": "ev_1e21c9ccaee698caa7b9a67536a6871a41126908054d35ff7386079d361038fd",
                "reason": "The metadata-linkage provider could not resolve chained fixups, but direct ARM64 registration stubs and the internal-call registration helper map the three UnityEngine.Random internal calls to native code addresses.",
            },
        },
        "source_hashes": {
            RANDOM_CS.relative_to(PROJECT).as_posix(): EXPECTED_HASHES[RANDOM_CS],
            RANDOM_ISIL.relative_to(PROJECT).as_posix(): EXPECTED_HASHES[RANDOM_ISIL],
            PROTOTYPE_RNG_MODULE.relative_to(PROJECT).as_posix(): sha256(PROTOTYPE_RNG_MODULE),
            PROTOTYPE_RNG_TEST.relative_to(PROJECT).as_posix(): sha256(PROTOTYPE_RNG_TEST),
        },
        "managed_source_scans": corpus,
        "assembly_csharp_random_callsites": random_callsites,
        "native_icall_wrapper_surface": verify_native_wrapper_surface(),
        "native_binary_wrapper_surface": verify_native_binary_wrapper_surface(),
        "native_rng_implementation": native_rng_implementation,
        "prototype_explicit_state_model": {
            "module": PROTOTYPE_RNG_MODULE.relative_to(PROJECT).as_posix(),
            "module_sha256": sha256(PROTOTYPE_RNG_MODULE),
            "focused_test": PROTOTYPE_RNG_TEST.relative_to(PROJECT).as_posix(),
            "focused_test_sha256": sha256(PROTOTYPE_RNG_TEST),
            "integration_status": "The exact RNG core seeds a shared prototype process stream from 16 bytes of host cryptographic entropy and is wired to game RNG defaults and native person-generation defaults. Host entropy follows the recovered native constructor success path as a reconstruction choice; the original dispatcher invocation time, process bytes and complete cross-system call order remain unobserved.",
        },
        "get_value_wrapper": verify_get_value_wrapper(),
        "conclusion": {
            "verified": [
                "The hash-pinned IL2CPP metadata exposes exactly four UnityEngine.Random methods: two Range overloads, RandomRangeInt, and get_value.",
                "Neither the complete Cpp2IL ISIL .txt corpus (6,500 files) nor the complete DiffableCs .cs corpus (5,637 files) contains a matched Random InitState/state accessor reference.",
                "The local Random.get_value body is a cached native internal-call binding, not the random-state algorithm.",
                "A hash-pinned scan of all 161 Assembly-CSharp ISIL files found 341 direct Random.get_value/Range call instructions across 33 methods and 6 files; person.adday has 213 static call instructions and root.guestevent has 19.",
                "All four UnityEngine.Random wrapper bodies call the same native resolver at 0xA548C4 and cache an indirect function pointer; these wrappers do not disclose the native implementation.",
                "Direct ARM64 instructions in the hash-pinned UnityFramework confirm the four wrapper call targets, resolved method-name strings, cache stores, and indirect dispatches; integer Range and RandomRangeInt share a resolver name and cache slot.",
                "Native registration stubs map UnityEngine.Random::Range, RandomRangeInt, and get_value to addresses 0x6A2C0, 0x6A330, and 0x6A35C, and the shared helper forwards these pairs to il2cpp_add_internal_call.",
                "The native Random cores use the verified four-word xorshift128 transition; get_value returns (new_state_word & 0x7FFFFF) * float32(1/(2^23-1)) in [0,1], float Range uses min*r + max*(1-r), and the normal integer Range path uses unsigned modulo over the exclusive width.",
                "The RNG constructor is registered in a native callback list. The registration helper does not invoke it; a separate guarded dispatcher can call the stored constructor once while the node's initialized flag is false. Two direct caller instructions are pinned within the native __TEXT,__text boundary.",
            ],
            "unresolved": [
                "The recovered constructor dispatcher's invocation time and ordering in a particular original-app process; static callback registration and call paths do not observe startup execution.",
                "The concrete 128-bit process-start RNG state; the native success path samples it from OS entropy, so the bytes differ by process and were not observed here.",
                "The helper 0x17ACF8 fallback behavior if the OS entropy path fails to read exactly 16 bytes.",
                "Cross-system Unity RNG call-order parity and any effect of runtime scheduling.",
            ],
            "limitations": [
                "An absent managed InitState/state reference does not exclude engine-side initialization, native-only state changes, reflection, or other runtime mechanisms.",
                "Static instruction evidence establishes the packaged native algorithms but does not observe the live process state or prove a complete gameplay draw sequence.",
                "The 16-byte OS-entropy constructor success path is verified as static code; the dispatcher's runtime invocation, the read-failure fallback and concrete runtime bytes remain unobserved.",
            ],
        },
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": output["status"],
        "output": OUTPUT.relative_to(PROJECT).as_posix(),
        "scanned_files": sum(item["file_count"] for item in corpus),
        "state_api_matches": sum(item["rng_state_api_match_count"] for item in corpus),
        "game_random_call_instructions": random_callsites["total_call_instructions"],
        "game_methods_with_random_calls": random_callsites["methods_with_calls"],
        "native_wrapper_count": 4,
        "random_methods": len(output["rea_metadata_observation"]["methods"]),
        "get_value_wrapper": output["get_value_wrapper"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
