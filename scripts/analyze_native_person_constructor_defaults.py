#!/usr/bin/env python3
"""Pin selected person..ctor defaults used by native person creators."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_UNITY_SHA256,
    UNITY,
    branch_target,
    file_offset_for_va,
    macho_segments,
)

PROJECT = Path(__file__).resolve().parents[1]
PERSON_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt"
ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
LIST_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt"
OBJECT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Object.txt"
PERSON_FIELDS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs"
OUTPUT = PROJECT / "research/evidence/native-person-constructor-defaults-analysis.json"
DISASSEMBLY_OUTPUT = PROJECT / "research/evidence/native-person-constructor-defaults-disassembly.txt"

EXPECTED_HASHES = {
    "UnityFramework": EXPECTED_UNITY_SHA256,
    "person.txt": "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be",
    "root.txt": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "List`1.txt": "7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d",
    "Object.txt": "25a1a04888d54d3830869f136b50e18e7ddd723b76d60c058f2f87a641001cf0",
    "person.cs": "19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7",
}

FIELD_OFFSETS = {
    "onchange": 0x10,
    "enemy0": 0x40,
    "_history": 0x48,
    "history": 0x50,
    "type1": 0x58,
    "par0": 0x5C,
    "_onstar": 0x6A,
    "master": 0x98,
    "father": 0x9C,
    "mother": 0xA0,
    "partner": 0xA4,
    "lgs": 0x88,
    "_work": 0x120,
    "_lg_work": 0x128,
    "_pet": 0xDC,
    "born": 0x134,
    "eventnum": 0x160,
    "_partner0": 0x164,
    "_writenum": 0xF0,
    "_exp": 0xD4,
    "_effect0": 0xF8,
    "_effect1": 0x100,
    "_effect2": 0x108,
    "_lvupsrate": 0x110,
    "_lvupdrate": 0x114,
    "_expspeed": 0x118,
    "lvuptime": 0x168,
    "books": 0xB8,
    "flags": 0xE0,
}

RAW_WORDS = {
    0x00B4CC08: 0x92800008,  # MOVN X8, 0 (X8 = 0xFFFFFFFFFFFFFFFF)
    0x00B4CC0C: 0xA909A268,  # STP X8, X8, [X19 + 0x98] (four Int32 relationship IDs = -1)
    0x00B4CB24: 0x52800028,  # MOVZ W8, 1
    0x00B4CB28: 0x39004268,  # STRB W8, [X19 + 0x10]
    0x00B4CB7C: 0xB900427B,  # STR W27, [X19 + 0x40] (enemy0 = -1)
    0x00B4CBD0: 0xB9005E7B,  # STR W27, [X19 + 0x5C] (par0 = -1)
    0x00B4CBD8: 0x52800039,  # MOVZ W25, 1
    0x00B4CCDC: 0xB900D27B,  # STR W27, [X19 + 0xd0]
    0x00B4CCE0: 0xB900DE7B,  # STR W27, [X19 + 0xdc]
    0x00B4CD9C: 0x3904D279,  # STRB W25, [X19 + 0x134]
    0x00B4CD5C: 0x52A85908,  # MOVZ W8, 0x42C80000 (float32 100.0)
    0x00B4CD60: 0xB9011268,  # STR W8, [X19 + 0x110] (_lvupsrate)
    0x00B4CD08: 0xF9400300,  # LDR X0, [X24] (System.Single[] TypeInfo)
    0x00B4CD0C: 0x52800161,  # MOVZ W1, 11
    0x00B4CD10: 0x97FC1F2D,  # BL System.Single[11] allocation helper
    0x00B4CD18: 0xAA1303E0,  # MOV X0, X19
    0x00B4CD1C: 0xF80F8C01,  # STR X1, [X0 + 0xF8]!
    0x00B4CD24: 0xF9400300,  # LDR X0, [X24]
    0x00B4CD28: 0x52800161,  # MOVZ W1, 11
    0x00B4CD2C: 0x97FC1F26,  # BL System.Single[11] allocation helper
    0x00B4CD34: 0xF9008260,  # STR X0, [X19 + 0x100]
    0x00B4CD38: 0x91040260,  # ADD X0, X19, 0x100
    0x00B4CD3C: 0x97FC1EDB,  # IL2CPP write barrier
    0x00B4CD40: 0xF9400300,  # LDR X0, [X24]
    0x00B4CD44: 0x52800161,  # MOVZ W1, 11
    0x00B4CD48: 0x97FC1F1F,  # BL System.Single[11] allocation helper
    0x00B4CD50: 0xF9008660,  # STR X0, [X19 + 0x108]
    0x00B4CD54: 0x91042260,  # ADD X0, X19, 0x108
    0x00B4CD58: 0x97FC1ED4,  # IL2CPP write barrier
    0x00B4CE0C: 0x6F07E7E0,  # MOVI V0.2D, all-ones
    0x00B4CE10: 0xFD00B260,  # STR D0, [X19 + 0x160]
    0x00B4CBE4: 0xF0009728,  # ADRP X8, 0x12E7000
    0x00B4CBE8: 0x91356108,  # ADD X8, X8, 0xD58
    0x00B4CBEC: 0xF9400100,  # LDR X0, [X8]
    0x00B4CBF0: 0x52800101,  # MOVZ W1, 8
    0x00B4CBF4: 0x97FC1F74,  # BL Boolean[] allocation helper
    0x00B4CBF8: 0xAA0003E1,  # MOV X1, X0
    0x00B4CBFC: 0xAA1303E0,  # MOV X0, X19
    0x00B4CC00: 0xF8088C01,  # STR X1, [X0 + 0x88]!
    0x00B4CC04: 0x97FC1F29,  # IL2CPP write barrier
    0x00B4CA90: 0xD0009737,  # ADRP X23, System.Int32[] TypeInfo page
    0x00B4CA94: 0x912C62F7,  # ADD X23, X23, System.Int32[] TypeInfo slot
    0x00B4CA98: 0x90009758,  # ADRP X24, System.Single[] TypeInfo page
    0x00B4CA9C: 0x91070318,  # ADD X24, X24, System.Single[] TypeInfo slot
    0x00B4CD64: 0xF9400300,  # LDR X0, [X24] (System.Single[] TypeInfo)
    0x00B4CD68: 0x52800101,  # MOVZ W1, 8
    0x00B4CD6C: 0x97FC1F16,  # BL System.Single[] allocation helper
    0x00B4CD74: 0xF9009260,  # STR X0, [X19 + 0x120] (_work)
    0x00B4CD78: 0x91048260,  # ADD X0, X19, 0x120
    0x00B4CD7C: 0x97FC1ECB,  # IL2CPP write barrier
    0x00B4CD80: 0xF94002E0,  # LDR X0, [X23] (System.Int32[] TypeInfo)
    0x00B4CD84: 0x52800101,  # MOVZ W1, 8
    0x00B4CD88: 0x97FC1F0F,  # BL System.Int32[] allocation helper
    0x00B4CD90: 0xF9009660,  # STR X0, [X19 + 0x128] (_lg_work)
    0x00B4CD94: 0x9104A260,  # ADD X0, X19, 0x128
    0x00B4CD98: 0x97FC1EC4,  # IL2CPP write barrier
    0x00B4CC58: 0xF94002C0,  # LDR X0, [X22]
    0x00B4CC5C: 0x97FC1FCA,  # BL List<Int32> allocation helper
    0x00B4CC60: 0xAA0003F4,  # MOV X20, X0
    0x00B4CC64: 0xF94002A1,  # LDR X1, [X21]
    0x00B4CC68: 0x9406D17B,  # BL List<Int32>..ctor()
    0x00B4CC6C: 0xAA1303E0,  # MOV X0, X19
    0x00B4CC70: 0xF80B8C14,  # STR X20, [X0 + 0xB8]!
    0x00B4CC74: 0xAA1403E1,  # MOV X1, X20
    0x00B4CC78: 0x97FC1F0C,  # IL2CPP write barrier
    0x00D01254: 0xA9BE4FF4,  # List<Int32>..ctor() prologue
    0x00D01268: 0xD2800001,  # MOVZ X1, 0
    0x00D0126C: 0x940AA05C,  # BL System.Object..ctor()
    0x00D012B4: 0xF8010E61,  # STR empty array, [List + 0x10]!
    0x00D012C4: 0x17F54D79,  # branch to IL2CPP write barrier
    0x00D0187C: 0xB9401800,  # LDR W0, [List + 0x18] (Count)
    0x00D01880: 0xD65F03C0,  # RET
    0x00FA93DC: 0xD65F03C0,  # System.Object..ctor() RET
    0x00B55B30: 0x97FFDBC6,  # BL person..ctor
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    marker = f"Method: {signature}"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + len(marker))
    return text[start:end if end >= 0 else None]


def disassembly_instructions(body: str) -> dict[int, str]:
    disassembly = body.split("\nISIL:", 1)[0]
    return {
        int(match.group(1), 16): match.group(2).strip()
        for line in disassembly.splitlines()
        if (match := re.match(r"\s*(0x[0-9A-Fa-f]+)\s+(.*)", line))
    }


def field_offsets(text: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for line in text.splitlines():
        match = re.search(r"\b(?P<field>[A-Za-z_][A-Za-z0-9_]*)\s*;\s*//Field offset: 0x(?P<offset>[0-9A-Fa-f]+)$", line)
        if match:
            result[match.group("field")] = int(match.group("offset"), 16)
    return result


def require_instruction(instructions: dict[int, str], pc: int, expected: str) -> None:
    actual = instructions.get(pc)
    if actual != expected:
        raise ValueError(f"Instruction {pc:#x} changed: expected {expected!r}, got {actual!r}")


def directly_stores_person_field(instructions: dict[int, str], field_offset: int) -> list[dict[str, str]]:
    return stores_covering_field(instructions, field_offset, base_register="X19")


def directly_stores_field_offset(instructions: dict[int, str], field_offset: int) -> list[dict[str, str]]:
    return stores_covering_field(instructions, field_offset)


def stores_covering_field(
    instructions: dict[int, str], field_offset: int, *, base_register: str | None = None,
) -> list[dict[str, str]]:
    """Find stores whose byte range includes the requested field offset.

    STP writes two adjacent registers. Checking only its starting address misses
    fields covered by the second register, which caused the prior partner=0
    conclusion for STP X8,X8,[X19+0x98].
    """
    pattern = re.compile(
        r"\b(?P<op>STR|STUR|STP)(?P<suffix>B|H|S|D|Q)?\s+"
        r"(?P<registers>.+?)\s*,\s*\[(?P<base>X\d+)\s*\+\s*0x(?P<offset>[0-9A-Fa-f]+)\]"
    )
    register_widths = {"B": 1, "H": 2, "S": 4, "W": 4, "D": 8, "X": 8, "Q": 16}
    found = []
    for pc, instruction in instructions.items():
        match = pattern.search(instruction)
        if not match or (base_register is not None and match.group("base") != base_register):
            continue
        registers = [register.strip() for register in match.group("registers").split(",")]
        if not registers or any(register[0] not in register_widths for register in registers):
            continue
        if match.group("op") == "STP":
            if len(registers) != 2:
                continue
            width = sum(register_widths[register[0]] for register in registers)
        else:
            suffix = match.group("suffix")
            width = register_widths[suffix] if suffix else register_widths[registers[0][0]]
        start = int(match.group("offset"), 16)
        if start <= field_offset < start + width:
            found.append({"address": hex(pc), "instruction": instruction})
    return found


def references_person_field(
    instructions: dict[int, str], field_offset: int, *, base_register: str,
) -> list[dict[str, str]]:
    pattern = re.compile(
        rf"\[(?P<base>{re.escape(base_register)})\s*\+\s*0x{field_offset:X}\]"
        rf"!?"
    )
    return [
        {"address": hex(pc), "instruction": instruction}
        for pc, instruction in instructions.items() if pattern.search(instruction)
    ]


def main() -> None:
    paths = {
        "UnityFramework": UNITY,
        "person.txt": PERSON_DUMP,
        "root.txt": ROOT_DUMP,
        "List`1.txt": LIST_DUMP,
        "Object.txt": OBJECT_DUMP,
        "person.cs": PERSON_FIELDS,
    }
    sources = {name: path.read_bytes() for name, path in paths.items()}
    actual_hashes = {name: sha256(data) for name, data in sources.items()}
    for name, expected in EXPECTED_HASHES.items():
        if actual_hashes[name] != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {actual_hashes[name]}")

    person_text = sources["person.txt"].decode("utf-8")
    root_text = sources["root.txt"].decode("utf-8")
    list_text = sources["List`1.txt"].decode("utf-8")
    object_text = sources["Object.txt"].decode("utf-8")
    fields = field_offsets(sources["person.cs"].decode("utf-8"))
    for name, expected in FIELD_OFFSETS.items():
        if fields.get(name) != expected:
            raise ValueError(f"person.{name} field offset changed: {fields.get(name)!r} != {expected:#x}")
    if "public float _exp; //Field offset: 0xD4" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person._exp float field declaration changed")
    if "public float _expspeed; //Field offset: 0x118" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person._expspeed float field declaration changed")
    if "public float _lvupsrate; //Field offset: 0x110" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person._lvupsrate float field declaration changed")
    if "public float _lvupdrate; //Field offset: 0x114" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person._lvupdrate float field declaration changed")
    if "public Boolean[] lgs; //Field offset: 0x88" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person.lgs Boolean[] field declaration changed")
    if "public Single[] _work; //Field offset: 0x120" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person._work Single[] field declaration changed")
    if "public Int32[] _lg_work; //Field offset: 0x128" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person._lg_work Int32[] field declaration changed")
    for declaration in (
        "public Single[] _effect0; //Field offset: 0xF8",
        "public Single[] _effect1; //Field offset: 0x100",
        "public Single[] _effect2; //Field offset: 0x108",
    ):
        if declaration not in sources["person.cs"].decode("utf-8"):
            raise ValueError(f"Native person effect vector declaration changed: {declaration}")
    if "public List<Int32> books; //Field offset: 0xB8" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person.books List<Int32> field declaration changed")
    if "public List<Int32> flags; //Field offset: 0xE0" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person.flags List<Int32> field declaration changed")
    if "public int _partner0; //Field offset: 0x164" not in sources["person.cs"].decode("utf-8"):
        raise ValueError("person._partner0 field declaration changed")
    for declaration in (
        "public int enemy0; //Field offset: 0x40",
        "public List<String> _history; //Field offset: 0x48",
        "public List<Int32[]> history; //Field offset: 0x50",
        "public int par0; //Field offset: 0x5C",
        "public int _writenum; //Field offset: 0xF0",
    ):
        if declaration not in sources["person.cs"].decode("utf-8"):
            raise ValueError(f"Native relationship/writer field declaration changed: {declaration}")

    ctor = method_body(person_text, "System.Void .ctor()")
    creator = method_body(root_text, "person creatperson(System.Int32 type, System.Int32 level)")
    creator_name = method_body(root_text, "System.Void creatname(person p0, System.Int32 type)")
    set_linggen = method_body(person_text, "System.Void set_linggen(System.Int32 value)")
    add_tag = method_body(person_text, "System.Void addtag(System.Int32 n)")
    add_book_effects = method_body(person_text, "System.Void addbookeff()")
    add_book_effect = method_body(person_text, "System.Void addabookeff(book book1)")
    cday = method_body(person_text, "System.Void cday()")
    startgame = method_body(root_text, "System.Void startgame()")
    list_ctor = method_body(list_text, "System.Void .ctor()")
    list_count = method_body(list_text, "System.Int32 get_Count()")
    object_ctor = method_body(object_text, "System.Void .ctor()")
    ctor_instructions = disassembly_instructions(ctor)
    creator_instructions = disassembly_instructions(creator)
    creator_name_instructions = disassembly_instructions(creator_name)
    set_linggen_instructions = disassembly_instructions(set_linggen)
    add_tag_instructions = disassembly_instructions(add_tag)
    add_book_effects_instructions = disassembly_instructions(add_book_effects)
    add_book_effect_instructions = disassembly_instructions(add_book_effect)
    cday_instructions = disassembly_instructions(cday)
    startgame_instructions = disassembly_instructions(startgame)
    list_ctor_instructions = disassembly_instructions(list_ctor)
    list_count_instructions = disassembly_instructions(list_count)
    object_ctor_instructions = disassembly_instructions(object_ctor)
    required_ctor = {
        0x00B4CB24: "MOVZ W8, 0x1",
        0x00B4CB28: "STRB W8, [X19 + 0x10]",
        0x00B4CB78: "MOVN W27, 0x0",
        0x00B4CB7C: "STR W27, [X19 + 0x40]",
        0x00B4CBD0: "STR W27, [X19 + 0x5C]",
        0x00B4CCDC: "STR W27, [X19 + 0xD0]",
        0x00B4CCE0: "STR W27, [X19 + 0xDC]",
        0x00B4CBD8: "MOVZ W25, 0x1",
        0x00B4CD9C: "STRB W25, [X19 + 0x134]",
        0x00B4CD5C: "MOVZ W8, 0x42C80000",
        0x00B4CD60: "STR W8, [X19 + 0x110]",
        0x00B4CE0C: "MOVI V0.2D, 0xFFFFFFFFFFFFFFFF",
        0x00B4CE10: "STR D0, [X19 + 0x160]",
        0x00B4CBE4: "ADRP X8, 0x12E7000",
        0x00B4CBE8: "ADD X8, X8, 0xD58",
        0x00B4CBEC: "LDR X0, [X8]",
        0x00B4CBF0: "MOVZ W1, 0x8",
        0x00B4CBF4: "BL 0xA549C4",
        0x00B4CBF8: "MOV X1, X0",
        0x00B4CBFC: "MOV X0, X19",
        0x00B4CC00: "STR X1, [X0 + 0x88]!",
        0x00B4CC04: "BL 0xA548A8",
        0x00B4CC08: "MOVN X8, 0x0",
        0x00B4CC0C: "STP X8, X8, [X19 + 0x98]",
        0x00B4CA90: "ADRP X23, 0x12E6000",
        0x00B4CA94: "ADD X23, X23, 0xB18",
        0x00B4CA98: "ADRP X24, 0x12E8000",
        0x00B4CA9C: "ADD X24, X24, 0x1C0",
        0x00B4CD64: "LDR X0, [X24]",
        0x00B4CD68: "MOVZ W1, 0x8",
        0x00B4CD6C: "BL 0xA549C4",
        0x00B4CD74: "STR X0, [X19 + 0x120]",
        0x00B4CD78: "ADD X0, X19, 0x120",
        0x00B4CD7C: "BL 0xA548A8",
        0x00B4CD80: "LDR X0, [X23]",
        0x00B4CD84: "MOVZ W1, 0x8",
        0x00B4CD88: "BL 0xA549C4",
        0x00B4CD90: "STR X0, [X19 + 0x128]",
        0x00B4CD94: "ADD X0, X19, 0x128",
        0x00B4CD98: "BL 0xA548A8",
    }
    for pc, instruction in required_ctor.items():
        require_instruction(ctor_instructions, pc, instruction)
    required_book_list = {
        0x00B4CC58: "LDR X0, [X22]",
        0x00B4CC5C: "BL 0xA54B84",
        0x00B4CC60: "MOV X20, X0",
        0x00B4CC64: "LDR X1, [X21]",
        0x00B4CC68: "BL 0xD01254",
        0x00B4CC6C: "MOV X0, X19",
        0x00B4CC70: "STR X20, [X0 + 0xB8]!",
        0x00B4CC74: "MOV X1, X20",
        0x00B4CC78: "BL 0xA548A8",
    }
    for pc, instruction in required_book_list.items():
        require_instruction(ctor_instructions, pc, instruction)
    required_flags_list = {
        0x00B4CCE4: "LDR X0, [X22]",
        0x00B4CCE8: "BL 0xA54B84",
        0x00B4CCEC: "MOV X20, X0",
        0x00B4CCF0: "LDR X1, [X21]",
        0x00B4CCF4: "BL 0xD01254",
        0x00B4CCF8: "MOV X0, X19",
        0x00B4CCFC: "STR X20, [X0 + 0xE0]!",
        0x00B4CD00: "MOV X1, X20",
        0x00B4CD04: "BL 0xA548A8",
    }
    for pc, instruction in required_flags_list.items():
        require_instruction(ctor_instructions, pc, instruction)
    required_effect_vectors = {
        0x00B4CD08: "LDR X0, [X24]",
        0x00B4CD0C: "MOVZ W1, 0xB",
        0x00B4CD10: "BL 0xA549C4",
        0x00B4CD18: "MOV X0, X19",
        0x00B4CD1C: "STR X1, [X0 + 0xF8]!",
        0x00B4CD24: "LDR X0, [X24]",
        0x00B4CD28: "MOVZ W1, 0xB",
        0x00B4CD2C: "BL 0xA549C4",
        0x00B4CD34: "STR X0, [X19 + 0x100]",
        0x00B4CD38: "ADD X0, X19, 0x100",
        0x00B4CD3C: "BL 0xA548A8",
        0x00B4CD40: "LDR X0, [X24]",
        0x00B4CD44: "MOVZ W1, 0xB",
        0x00B4CD48: "BL 0xA549C4",
        0x00B4CD50: "STR X0, [X19 + 0x108]",
        0x00B4CD54: "ADD X0, X19, 0x108",
        0x00B4CD58: "BL 0xA548A8",
    }
    for pc, instruction in required_effect_vectors.items():
        require_instruction(ctor_instructions, pc, instruction)
    for pc, instruction in {
        0x00B4CB80: "LDR X0, [X25]",
        0x00B4CB84: "BL 0xA54B84",
        0x00B4CB88: "MOV X20, X0",
        0x00B4CB8C: "LDR X1, [X28]",
        0x00B4CB90: "BL 0xD01254",
        0x00B4CB94: "MOV X0, X19",
        0x00B4CB98: "STR X20, [X0 + 0x48]!",
        0x00B4CB9C: "MOV X1, X20",
        0x00B4CBA0: "BL 0xA548A8",
        0x00B4CBA4: "LDR X0, [X23]",
        0x00B4CBA8: "BL 0xA54B84",
        0x00B4CBAC: "MOV X20, X0",
        0x00B4CBB0: "ADRP X8, 0x12F6000",
        0x00B4CBB4: "ADD X8, X8, 0x5A0",
        0x00B4CBB8: "LDR X1, [X8]",
        0x00B4CBBC: "BL 0xD01254",
        0x00B4CBC0: "MOV X0, X19",
        0x00B4CBC4: "STR X20, [X0 + 0x50]!",
        0x00B4CBC8: "MOV X1, X20",
        0x00B4CBCC: "BL 0xA548A8",
    }.items():
        require_instruction(ctor_instructions, pc, instruction)
    for pc, instruction in {
        0x00D01268: "MOVZ X1, 0x0",
        0x00D0126C: "BL 0xFA93DC",
        0x00D012B4: "STR X1, [X19 + 0x10]!",
        0x00D012C4: "B 0xA548A8",
    }.items():
        require_instruction(list_ctor_instructions, pc, instruction)
    require_instruction(list_count_instructions, 0x00D0187C, "LDR W0, [X0 + 0x18]")
    require_instruction(object_ctor_instructions, 0x00FA93DC, "RET")
    list_size_writes = directly_stores_person_field(list_ctor_instructions, 0x18)
    if list_size_writes:
        raise ValueError(f"List<T> parameterless constructor now writes _size: {list_size_writes}")

    history_container_creator_methods = {
        "root.creatperson": creator_instructions,
        "root.creatname": creator_name_instructions,
        "person.set_linggen": set_linggen_instructions,
        "person.addtag": add_tag_instructions,
        "person.addbookeff": add_book_effects_instructions,
        "person.addabookeff": add_book_effect_instructions,
    }
    history_container_creator_accesses = {
        method: [
            {"address": hex(pc), "instruction": instruction}
            for pc, instruction in instructions.items()
            if re.search(r"\[(?!X31\s*\+)(X\d+)\s*\+\s*0x(?:48|50)\]", instruction)
        ]
        for method, instructions in history_container_creator_methods.items()
    }
    if any(history_container_creator_accesses.values()):
        raise ValueError(
            "The pinned sparse-repair creator/helper bodies now access person history containers: "
            f"{history_container_creator_accesses}"
        )
    require_instruction(creator_instructions, 0x00B55B30, "BL 0xB4CA48")
    require_instruction(creator_instructions, 0x00B55C40, "BL 0xB557DC")
    require_instruction(creator_instructions, 0x00B55F14, "BL 0xB3F3E4")
    require_instruction(creator_instructions, 0x00B56064, "BL 0xB3F3E4")
    require_instruction(creator_instructions, 0x00B5618C, "BL 0xB3F434")
    require_instruction(creator_instructions, 0x00B562CC, "BL 0xB40B9C")
    require_instruction(startgame_instructions, 0x00B5716C, "BL 0xB4CA48")
    require_instruction(startgame_instructions, 0x00B57238, "LDR X2, [X22]")

    addflag_calls = {
        "root.creatperson": [
            {"address": hex(pc), "instruction": instruction}
            for pc, instruction in creator_instructions.items() if instruction == "BL 0xB40178"
        ],
        "root.creatname": [
            {"address": hex(pc), "instruction": instruction}
            for pc, instruction in creator_name_instructions.items() if instruction == "BL 0xB40178"
        ],
        "person.set_linggen": [
            {"address": hex(pc), "instruction": instruction}
            for pc, instruction in set_linggen_instructions.items() if instruction == "BL 0xB40178"
        ],
        "person.addtag": [
            {"address": hex(pc), "instruction": instruction}
            for pc, instruction in add_tag_instructions.items() if instruction == "BL 0xB40178"
        ],
        "person.addbookeff": [
            {"address": hex(pc), "instruction": instruction}
            for pc, instruction in add_book_effects_instructions.items() if instruction == "BL 0xB40178"
        ],
        "person.addabookeff": [
            {"address": hex(pc), "instruction": instruction}
            for pc, instruction in add_book_effect_instructions.items() if instruction == "BL 0xB40178"
        ],
    }
    flag_list_writes = {
        "root.creatperson": directly_stores_person_field(creator_instructions, FIELD_OFFSETS["flags"]),
        "root.creatname": directly_stores_person_field(creator_name_instructions, FIELD_OFFSETS["flags"]),
        "person.set_linggen": stores_covering_field(set_linggen_instructions, FIELD_OFFSETS["flags"]),
        "person.addtag": directly_stores_person_field(add_tag_instructions, FIELD_OFFSETS["flags"]),
        "person.addbookeff": directly_stores_person_field(add_book_effects_instructions, FIELD_OFFSETS["flags"]),
        "person.addabookeff": stores_covering_field(
            add_book_effect_instructions, FIELD_OFFSETS["flags"], base_register="X20",
        ),
    }
    if any(addflag_calls.values()) or any(flag_list_writes.values()):
        raise ValueError(
            f"The pinned sparse-repair creator path mutates person.flags: "
            f"calls={addflag_calls}, stores={flag_list_writes}"
        )
    effect_tail_accesses = {
        "root.creatperson": {
            field: references_person_field(creator_instructions, FIELD_OFFSETS[field], base_register="X19")
            for field in ("_effect1", "_effect2")
        },
        "root.creatname": {
            field: references_person_field(creator_name_instructions, FIELD_OFFSETS[field], base_register="X19")
            for field in ("_effect1", "_effect2")
        },
        "person.set_linggen": {
            field: references_person_field(set_linggen_instructions, FIELD_OFFSETS[field], base_register="X0")
            for field in ("_effect1", "_effect2")
        },
        "person.addtag": {
            field: references_person_field(add_tag_instructions, FIELD_OFFSETS[field], base_register="X19")
            for field in ("_effect1", "_effect2")
        },
        "person.addbookeff": {
            field: references_person_field(add_book_effects_instructions, FIELD_OFFSETS[field], base_register="X19")
            for field in ("_effect1", "_effect2")
        },
        "person.addabookeff": {
            field: references_person_field(add_book_effect_instructions, FIELD_OFFSETS[field], base_register="X20")
            for field in ("_effect1", "_effect2")
        },
    }
    if any(accesses for helper in effect_tail_accesses.values() for accesses in helper.values()):
        raise ValueError(f"The pinned sparse-repair creator path accesses effect1/effect2: {effect_tail_accesses}")

    lvupdrate_accesses = {
        "person..ctor": references_person_field(ctor_instructions, FIELD_OFFSETS["_lvupdrate"], base_register="X19"),
        "root.creatperson": references_person_field(creator_instructions, FIELD_OFFSETS["_lvupdrate"], base_register="X19"),
        "root.creatname": references_person_field(creator_name_instructions, FIELD_OFFSETS["_lvupdrate"], base_register="X19"),
        "person.set_linggen": references_person_field(set_linggen_instructions, FIELD_OFFSETS["_lvupdrate"], base_register="X0"),
        "person.addtag": references_person_field(add_tag_instructions, FIELD_OFFSETS["_lvupdrate"], base_register="X19"),
        "person.addbookeff": references_person_field(add_book_effects_instructions, FIELD_OFFSETS["_lvupdrate"], base_register="X19"),
        "person.addabookeff": references_person_field(add_book_effect_instructions, FIELD_OFFSETS["_lvupdrate"], base_register="X20"),
    }
    if any(lvupdrate_accesses.values()):
        raise ValueError(f"The pinned sparse-repair creator methods access _lvupdrate: {lvupdrate_accesses}")
    cday_lvupdrate_stores = directly_stores_person_field(cday_instructions, FIELD_OFFSETS["_lvupdrate"])
    require_instruction(cday_instructions, 0x00B420B4, "STR S0, [X19 + 0x114]")
    if not any(item["address"] == "0xb420b4" for item in cday_lvupdrate_stores):
        raise ValueError(f"person.cday no longer has its pinned _lvupdrate store: {cday_lvupdrate_stores}")
    creator_cday_calls = {
        "root.creatperson": [hex(pc) for pc, instruction in creator_instructions.items() if instruction == "BL 0xB41070"],
        "root.creatname": [hex(pc) for pc, instruction in creator_name_instructions.items() if instruction == "BL 0xB41070"],
        "person.set_linggen": [hex(pc) for pc, instruction in set_linggen_instructions.items() if instruction == "BL 0xB41070"],
        "person.addtag": [hex(pc) for pc, instruction in add_tag_instructions.items() if instruction == "BL 0xB41070"],
        "person.addbookeff": [hex(pc) for pc, instruction in add_book_effects_instructions.items() if instruction == "BL 0xB41070"],
        "person.addabookeff": [hex(pc) for pc, instruction in add_book_effect_instructions.items() if instruction == "BL 0xB41070"],
    }
    if any(creator_cday_calls.values()):
        raise ValueError(f"The pinned sparse-repair creator methods call person.cday: {creator_cday_calls}")

    segments = macho_segments(sources["UnityFramework"])
    for pc, expected in RAW_WORDS.items():
        offset = file_offset_for_va(segments, pc, 4)
        actual = struct.unpack_from("<I", sources["UnityFramework"], offset)[0]
        if actual != expected:
            raise ValueError(f"Raw ARM64 word at {pc:#x} changed: {actual:#010x} != {expected:#010x}")

    zero_initialized = []
    for field in ("type1", "_onstar", "lvuptime", "_writenum", "_exp", "_expspeed", "_lvupdrate"):
        offset = FIELD_OFFSETS[field]
        ctor_writes = directly_stores_person_field(ctor_instructions, offset)
        creator_writes = directly_stores_person_field(creator_instructions, offset)
        if ctor_writes or creator_writes:
            raise ValueError(f"Unexpected direct write to person.{field}: ctor={ctor_writes}, creator={creator_writes}")
        zero_initialized.append({
            "field": field,
            "offset": hex(offset),
            "value": False if field == "_onstar" else (0.0 if field in ("_exp", "_expspeed", "_lvupdrate") else 0),
            "basis": "fresh IL2CPP object zero-initialization; no direct field store in person..ctor or root.creatperson",
            "direct_store_scan": {"constructor": ctor_writes, "creator": creator_writes},
            **({
                "creator_helper_access_scan": lvupdrate_accesses,
                "creator_helper_cday_calls": creator_cday_calls,
                "later_writer": {
                    "method": "person.cday()",
                    "stores": cday_lvupdrate_stores,
                    "meaning": "A later mapped cday cache refresh writes the derived death rate; it is not called by the pinned sparse-repair creator methods.",
                },
                "scope": "fresh root.creatperson(3,1) sparse-repair state before later person.cday refresh",
            } if field == "_lvupdrate" else {}),
            **({
                "scope": "fresh-person construction only; does not establish how loadgame handles a missing or malformed serialized _expspeed field"
            } if field == "_expspeed" else {}),
        })

    partner_ctor_writes = directly_stores_person_field(ctor_instructions, FIELD_OFFSETS["partner"])
    partner_startgame_writes = directly_stores_field_offset(startgame_instructions, FIELD_OFFSETS["partner"])
    partner_setter_calls = [
        {"address": hex(pc), "instruction": instruction}
        for pc, instruction in startgame_instructions.items()
        if instruction == "BL 0xB4C008"
    ]
    expected_partner_store = [{
        "address": "0xb4cc0c",
        "instruction": ctor_instructions[0x00B4CC0C],
    }]
    if partner_ctor_writes != expected_partner_store or partner_startgame_writes or partner_setter_calls:
        raise ValueError(
            "Unexpected person.partner initialization in person..ctor/root.startgame: "
            f"ctor={partner_ctor_writes}, startgame={partner_startgame_writes}, setter={partner_setter_calls}"
        )
    partner_default = {
        "field": "partner",
        "offset": "0xA4",
        "value": -1,
        "basis": "MOVN X8, 0 sets X8 to all ones; STP X8, X8 at +0x98 writes four covered Int32 relationship fields, including partner at +0xA4",
        "constructor_direct_stores": partner_ctor_writes,
        "constructor_store_coverage": {
            "base_offset": "0x98",
            "width_bytes": 16,
            "covered_fields": {name: hex(FIELD_OFFSETS[name]) for name in ("master", "father", "mother", "partner")},
            "register_value": -1,
            "instruction_sites": ["0x00B4CC08", "0x00B4CC0C"],
        },
        "startgame_direct_stores": partner_startgame_writes,
        "startgame_setpartner_calls": partner_setter_calls,
        "startup_instruction_sites": ["0x00B5716C", "0x00B57238"],
        "cday_consumer": "person.cday reads person.partner at +0xA4, calls root.checklive(0x00B727B0), and adds 10 percentage points when that referenced person is live",
        "founder_id_zero_result": "The initial raw partner value -1 does not resolve to founder ID 0; root.checklive(-1) returns false, so the fresh founder receives no living-partner bonus.",
        "scope": "hash-pinned constructor store and root.startgame direct writes/setpartner calls; writes inside unexpanded helper callees remain outside this scan",
    }

    constructor_relationship_sentinels = {}
    for field, pc in (("enemy0", 0x00B4CB7C), ("par0", 0x00B4CBD0)):
        writes = directly_stores_person_field(ctor_instructions, FIELD_OFFSETS[field])
        expected = [{"address": hex(pc), "instruction": ctor_instructions[pc]}]
        if writes != expected:
            raise ValueError(f"Unexpected person.{field} constructor store: {writes}")
        creator_writes = directly_stores_person_field(creator_instructions, FIELD_OFFSETS[field])
        if creator_writes:
            raise ValueError(f"root.creatperson directly overwrites person.{field}: {creator_writes}")
        constructor_relationship_sentinels[field] = {
            "offset": hex(FIELD_OFFSETS[field]),
            "value": -1,
            "basis": "MOVN W27, 0 produces Int32 -1; the following STR writes it to this field",
            "constructor_direct_stores": writes,
            "root_creatperson_direct_stores": creator_writes,
            "instruction_sites": ["0x00B4CB78", hex(pc)],
            "scope": "person..ctor state before later creator/helper mutations",
        }

    report = {
        "status": "PASS_HASH_PINNED_PERSON_CONSTRUCTOR_DEFAULTS",
        "target": {
            "app": "建立门派",
            "version": "1.368 build 4",
            "architecture": "arm64",
            "unityframework_sha256": actual_hashes["UnityFramework"],
        },
        "source_hashes": actual_hashes,
        "person_fields": {name: hex(offset) for name, offset in FIELD_OFFSETS.items()},
        "creator_call": {
            "method": "root.creatperson(System.Int32 type, System.Int32 level)",
            "constructor": "person..ctor()",
            "call_site": "0x00B55B30",
            "target": "0x00B4CA48",
            "raw_instruction_word": hex(RAW_WORDS[0x00B55B30]),
        },
        "explicit_constructor_defaults": {
            "onchange": {"field_offset": "0x10", "value": True, "instruction_sites": ["0x00B4CB24", "0x00B4CB28"]},
            "_legacy": {"field_offset": "0xd0", "value": -1, "instruction_sites": ["0x00B4CB78", "0x00B4CCDC"]},
            "_pet": {"field_offset": "0xdc", "value": -1, "instruction_sites": ["0x00B4CB78", "0x00B4CCE0"]},
            "born": {"field_offset": "0x134", "value": True, "instruction_sites": ["0x00B4CBD8", "0x00B4CD9C"]},
            "_lvupsrate": {
                "field_offset": "0x110",
                "value": 100.0,
                "float32_bits": "0x42c80000",
                "instruction_sites": ["0x00B4CD5C", "0x00B4CD60"],
            },
            "eventnum_and_partner0": {
                "field_offset": "0x160",
                "covered_fields": {"eventnum": "0x160", "_partner0": "0x164"},
                "value_per_field": {"eventnum": -1, "_partner0": -1},
                "packed_store_width_bytes": 8,
                "instruction_sites": ["0x00B4CE0C", "0x00B4CE10"],
            },
            "master_father_mother_partner": {
                "field_offset": "0x98",
                "covered_fields": {name: hex(FIELD_OFFSETS[name]) for name in ("master", "father", "mother", "partner")},
                "value_per_field": {name: -1 for name in ("master", "father", "mother", "partner")},
                "packed_store_width_bytes": 16,
                "instruction_sites": ["0x00B4CC08", "0x00B4CC0C"],
            },
        },
        "zero_initialized_person_fields": zero_initialized,
        "constructor_initialized_native_partner": partner_default,
        "constructor_relationship_sentinels": constructor_relationship_sentinels,
        "constructor_collections": [{
            "field": "_history",
            "offset": "0x48",
            "element_type": "System.String",
            "initial_values": [],
            "allocation_instruction_sites": ["0x00B4CB80", "0x00B4CB84"],
            "list_constructor_instruction_sites": ["0x00B4CB8C", "0x00B4CB90"],
            "field_store_instruction_sites": ["0x00B4CB94", "0x00B4CB98", "0x00B4CB9C", "0x00B4CBA0"],
            "basis": "person..ctor allocates a fresh List<String>, invokes the pinned List<T> parameterless constructor, and stores it at +0x48; its initial Count is zero because the constructor installs the empty-items array without writing _size.",
            "creator_route": {
                "direct_field_accesses": history_container_creator_accesses,
                "scope": "root.creatperson and the identified creatname/set_linggen/addtag/addbookeff/addabookeff bodies; later history formatting/cache behavior is outside this constructor projection.",
            },
            "scope": "constructor state before any later personal-history formatting or event mutation",
            "confidence": "hash-pinned-derived-static",
        }, {
            "field": "history",
            "offset": "0x50",
            "element_type": "System.Int32[]",
            "initial_values": [],
            "allocation_instruction_sites": ["0x00B4CBA4", "0x00B4CBA8"],
            "list_constructor_instruction_sites": ["0x00B4CBB8", "0x00B4CBBC"],
            "field_store_instruction_sites": ["0x00B4CBC0", "0x00B4CBC4", "0x00B4CBC8", "0x00B4CBCC"],
            "basis": "person..ctor allocates a fresh List<Int32[]>, invokes the pinned List<T> parameterless constructor, and stores it at +0x50; its initial Count is zero because the constructor installs the empty-items array without writing _size.",
            "creator_route": {
                "direct_field_accesses": history_container_creator_accesses,
                "archive_row_projection": "The same-build native save directory analysis observes no history key in 3,486 live-person rows; sparse-repair row candidates omit this runtime field. Personal event payloads are persisted separately in persons_log.sa.",
                "scope": "root.creatperson and the identified creatname/set_linggen/addtag/addbookeff/addabookeff bodies; later event writers are outside this constructor projection.",
            },
            "scope": "constructor state immediately after the mapped sparse-load repair creator route",
            "confidence": "hash-pinned-derived-static",
        }, {
            "field": "books",
            "offset": "0xB8",
            "element_type": "System.Int32",
            "initial_ids": [],
            "allocation_instruction_sites": ["0x00B4CC58", "0x00B4CC5C"],
            "list_constructor_instruction_sites": ["0x00B4CC64", "0x00B4CC68"],
            "field_store_instruction_sites": ["0x00B4CC6C", "0x00B4CC70", "0x00B4CC74", "0x00B4CC78"],
            "list_empty_state": {
                "count_offset": "0x18",
                "count_getter": {"0x00D0187C": list_count_instructions[0x00D0187C]},
                "object_constructor_metadata_argument": {"0x00D01268": list_ctor_instructions[0x00D01268]},
                "parameterless_constructor_no_count_store": list_size_writes,
                "empty_items_store": {"0x00D012B4": list_ctor_instructions[0x00D012B4]},
                "object_constructor": {"0x00FA93DC": object_ctor_instructions[0x00FA93DC]},
            },
            "basis": "person..ctor allocates a fresh List<Int32>, runs its parameterless constructor, and stores it at +0xB8; List<T>.get_Count reads +0x18, while the pinned parameterless constructor initializes only the empty items array and has no _size store, so fresh-object zero initialization yields Count=0.",
            "scope": "constructor state before later book creation or list mutation",
            "confidence": "derived-static",
        }, {
            "field": "flags",
            "offset": "0xE0",
            "element_type": "System.Int32",
            "initial_ids": [],
            "allocation_instruction_sites": ["0x00B4CCE4", "0x00B4CCE8"],
            "list_constructor_instruction_sites": ["0x00B4CCF0", "0x00B4CCF4"],
            "field_store_instruction_sites": ["0x00B4CCF8", "0x00B4CCFC", "0x00B4CD00", "0x00B4CD04"],
            "list_empty_state": {
                "count_offset": "0x18",
                "count_getter": {"0x00D0187C": list_count_instructions[0x00D0187C]},
                "parameterless_constructor_no_count_store": list_size_writes,
                "empty_items_store": {"0x00D012B4": list_ctor_instructions[0x00D012B4]},
            },
            "basis": "person..ctor allocates a fresh List<Int32>, runs its parameterless constructor, and stores it at +0xE0; the pinned List<T> constructor leaves Count at fresh-object zero and installs the empty-items array.",
            "creator_route": {
                "direct_addflag_calls": addflag_calls["root.creatperson"],
                "helper_addflag_calls": {
                    key: value for key, value in addflag_calls.items() if key != "root.creatperson"
                },
                "direct_flags_list_stores": flag_list_writes["root.creatperson"],
                "helper_flags_list_stores": {
                    key: value for key, value in flag_list_writes.items() if key != "root.creatperson"
                },
                "person_mutator_calls": [
                    {"address": "0x00B55F14", "instruction": creator_instructions[0x00B55F14], "method": "set_linggen"},
                    {"address": "0x00B56064", "instruction": creator_instructions[0x00B56064], "method": "set_linggen"},
                    {"address": "0x00B5618C", "instruction": creator_instructions[0x00B5618C], "method": "addtag"},
                    {"address": "0x00B562CC", "instruction": creator_instructions[0x00B562CC], "method": "addbookeff"},
                ],
                "known_tag_mutator": {
                    "address": "0x00B5618C",
                    "instruction": creator_instructions[0x00B5618C],
                    "field": "tags (+0xC0)",
                },
                "scope": "The pinned root.creatperson body and identified creatname/set_linggen/addtag/addbookeff/addabookeff bodies; later gameplay mutations are outside this constructor projection.",
            },
            "scope": "constructor state after root.creatperson's mapped sparse-load repair path",
            "confidence": "hash-pinned-derived-static",
        }],
        "constructor_effect_vectors": {
            "element_type": "System.Single",
            "length": 11,
            "constructor_allocations": [
                {
                    "field": "_effect0", "offset": "0xF8", "initial_values": [0.0] * 11,
                    "allocation_instruction_sites": ["0x00B4CD08", "0x00B4CD0C", "0x00B4CD10"],
                    "field_store_instruction_sites": ["0x00B4CD18", "0x00B4CD1C"],
                },
                {
                    "field": "_effect1", "offset": "0x100", "initial_values": [0.0] * 11,
                    "allocation_instruction_sites": ["0x00B4CD24", "0x00B4CD28", "0x00B4CD2C"],
                    "field_store_instruction_sites": ["0x00B4CD34", "0x00B4CD38", "0x00B4CD3C"],
                },
                {
                    "field": "_effect2", "offset": "0x108", "initial_values": [0.0] * 11,
                    "allocation_instruction_sites": ["0x00B4CD40", "0x00B4CD44", "0x00B4CD48"],
                    "field_store_instruction_sites": ["0x00B4CD50", "0x00B4CD54", "0x00B4CD58"],
                },
            ],
            "basis": "Each constructor call allocates a new Single[11]; the CLR initializes all new Single elements to 0.0.",
            "creator_route": {
                "effect0": {
                    "mutator": "person.addbookeff",
                    "root_creatperson_call": {"address": "0x00B562CC", "instruction": creator_instructions[0x00B562CC]},
                    "projection_gate": "nativeSparseRepairEffect0Known is set only when the fully resolved modeled global-book refresh returns applied.",
                },
                "effect1_effect2": {
                    "constructor_zero_preserved": True,
                    "field_accesses_in_root_and_scanned_helpers": effect_tail_accesses,
                    "basis": "The pinned root.creatperson body and its identified creator/helper methods contain no direct field access to +0x100 or +0x108; addbookeff's effect mutation is isolated to effect0.",
                    "projection_gate": "nativeSparseRepairEffectTailKnown plus valid 11-slot zero vectors; a failed later effect refresh suppresses the projection.",
                },
                "scope": "The pinned sparse-load repair creator route and scanned direct person-mutator bodies; later unmodeled effect writers remain outside this projection.",
            },
            "confidence": "hash-pinned-derived-static",
        },
        "constructor_arrays": [
            {
                "field": "lgs",
                "offset": "0x88",
                "element_type": "System.Boolean",
                "length": 8,
                "initial_values": [False] * 8,
                "allocation_instruction_sites": ["0x00B4CBE4", "0x00B4CBE8", "0x00B4CBEC", "0x00B4CBF0", "0x00B4CBF4"],
                "field_store_instruction_sites": ["0x00B4CBF8", "0x00B4CBFC", "0x00B4CC00", "0x00B4CC04"],
                "basis": "person..ctor allocates a fresh Boolean[8]; newly allocated Boolean array elements default to false",
                "scope": "constructor state before any creator or later gameplay mutation",
            },
            {
                "field": "_work",
                "offset": "0x120",
                "element_type": "System.Single",
                "length": 8,
                "initial_values": [0.0] * 8,
                "type_info_register": "X24",
                "type_info_instructions": ["0x00B4CA98", "0x00B4CA9C"],
                "allocation_instruction_sites": ["0x00B4CD64", "0x00B4CD68", "0x00B4CD6C"],
                "field_store_instruction_sites": ["0x00B4CD70", "0x00B4CD74", "0x00B4CD78", "0x00B4CD7C"],
                "basis": "person..ctor loads System.Single[] TypeInfo, allocates length 8, and stores it at the declared _work offset; new array elements default to 0.0",
                "scope": "constructor state before any creator or later gameplay mutation",
            },
            {
                "field": "_lg_work",
                "offset": "0x128",
                "element_type": "System.Int32",
                "length": 8,
                "initial_values": [0] * 8,
                "type_info_register": "X23",
                "type_info_instructions": ["0x00B4CA90", "0x00B4CA94"],
                "allocation_instruction_sites": ["0x00B4CD80", "0x00B4CD84", "0x00B4CD88"],
                "field_store_instruction_sites": ["0x00B4CD8C", "0x00B4CD90", "0x00B4CD94", "0x00B4CD98"],
                "basis": "person..ctor loads System.Int32[] TypeInfo, allocates length 8, and stores it at the declared _lg_work offset; new array elements default to 0",
                "scope": "constructor state before any creator or later gameplay mutation",
            },
        ],
        "prototype_projection": {
            "fields": {
                "nativeOnChange": True,
                "nativeType1": 0,
                "nativeOnStar": False,
                "nativeLinggenFlags": [False] * 8,
                "nativeWork": [0.0] * 8,
                "nativeLinggenWork": [0] * 8,
                "nativePersonType": -1,
                "nativeBorn": True,
                "nativeLvupsrate": 100.0,
                "nativeLvupdrate": 0.0,
                "nativeLvupTime": 0,
                "nativeBookIds": [],
                "nativeFlags": [],
                "masterId": -1,
                "fatherId": -1,
                "motherId": -1,
                "enemy0": -1,
                "par0": -1,
                "nativeEnemy0Known": True,
                "nativePar0Known": True,
                "nativeMasterKnown": True,
                "nativeFatherKnown": True,
                "nativeMotherKnown": True,
                "partnerId": -1,
                "nativePartnerKnown": True,
                "eventNum": -1,
            },
            "eventnum": "Constructor sentinel is -1; creator paths that schedule guest events overwrite eventNum after applying constructor defaults.",
        },
        "limitations": [
            "The zero-initialized fields are derived from fresh IL2CPP instance allocation and the absence of direct stores in the constructor and root.creatperson body; this does not rule out writes inside unexpanded helper callees.",
            "person.partner is not zero-initialized: a hash-pinned 128-bit STP beginning at +0x98 covers the +0xA4 field and writes -1.",
            "root.savenewface facekey/facevalue writes, portrait-cache effects, seeded-person fields, Unity RNG state, and controlled original-app output remain outside this analysis.",
            "The report pins constructor defaults only; it does not establish all final fields after every creator route's downstream helpers.",
            "The lgs values describe the array immediately after person..ctor allocation; creator-specific or later mutations require separate evidence.",
            "The constructor initializes _history and history to empty lists. Same-build live-person JSON rows omit history, whose event payloads are persisted separately in persons_log.sa. The candidate may emit _history: [] only for the mapped constructor-empty state; later cache population remains unverified.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    excerpt_lines = [
        "Native person constructor defaults — hash-pinned disassembly excerpt",
        f"UnityFramework SHA-256: {actual_hashes['UnityFramework']}",
        f"person.txt SHA-256: {actual_hashes['person.txt']}",
        f"root.txt SHA-256: {actual_hashes['root.txt']}",
        "",
        "person..ctor():",
    ]
    for pc in (0x00B4CA90, 0x00B4CA94, 0x00B4CA98, 0x00B4CA9C,
               0x00B4CBE4, 0x00B4CBE8, 0x00B4CBEC, 0x00B4CBF0, 0x00B4CBF4, 0x00B4CBF8, 0x00B4CBFC, 0x00B4CC00, 0x00B4CC04,
               0x00B4CB80, 0x00B4CB84, 0x00B4CB8C, 0x00B4CB90, 0x00B4CB94, 0x00B4CB98, 0x00B4CB9C, 0x00B4CBA0,
               0x00B4CBA4, 0x00B4CBA8, 0x00B4CBB8, 0x00B4CBBC, 0x00B4CBC0, 0x00B4CBC4, 0x00B4CBC8, 0x00B4CBCC,
               0x00B4CD64, 0x00B4CD68, 0x00B4CD6C, 0x00B4CD70, 0x00B4CD74, 0x00B4CD78, 0x00B4CD7C,
               0x00B4CD80, 0x00B4CD84, 0x00B4CD88, 0x00B4CD8C, 0x00B4CD90, 0x00B4CD94, 0x00B4CD98,
               *required_book_list.keys(), *required_flags_list.keys(), *required_effect_vectors.keys(), 0x00B4CB78, 0x00B4CB7C, 0x00B4CBD0,
               0x00B4CC08, 0x00B4CC0C, 0x00B4CD5C, 0x00B4CD60,
               0x00B4CB24, 0x00B4CB28, 0x00B4CB78, 0x00B4CCDC, 0x00B4CCE0, 0x00B4CBD8, 0x00B4CD9C, 0x00B4CE0C, 0x00B4CE10):
        excerpt_lines.append(f"  {pc:#010x}  {ctor_instructions[pc]}")
    excerpt_lines.extend(["", "List<Int32> parameterless constructor and Count getter:"])
    for pc in (0x00D01268, 0x00D0126C, 0x00D012B4, 0x00D012C4, 0x00D0187C):
        excerpt_lines.append(f"  {pc:#010x}  {list_ctor_instructions.get(pc, list_count_instructions.get(pc))}")
    excerpt_lines.extend(["", "person.flags (+0xE0) constructor list and creator mutation scan:"])
    for pc in required_flags_list:
        excerpt_lines.append(f"  {pc:#010x}  {ctor_instructions[pc]}")
    excerpt_lines.extend(["", "person._history/history constructor lists and creator access scan:"])
    for pc in (0x00B4CB80, 0x00B4CB84, 0x00B4CB8C, 0x00B4CB90, 0x00B4CB94, 0x00B4CB98,
               0x00B4CB9C, 0x00B4CBA0, 0x00B4CBA4, 0x00B4CBA8, 0x00B4CBB8, 0x00B4CBBC,
               0x00B4CBC0, 0x00B4CBC4, 0x00B4CBC8, 0x00B4CBCC):
        excerpt_lines.append(f"  {pc:#010x}  {ctor_instructions[pc]}")
    excerpt_lines.append(f"  identified creator/helper field accesses: {history_container_creator_accesses}")
    excerpt_lines.extend(["", "person._effect0/_effect1/_effect2 constructor arrays:"])
    for pc in required_effect_vectors:
        excerpt_lines.append(f"  {pc:#010x}  {ctor_instructions[pc]}")
    excerpt_lines.append(f"  effect1/effect2 direct creator/helper field accesses: {effect_tail_accesses}")
    excerpt_lines.extend([
        f"  direct root.creatperson addflag calls: {addflag_calls['root.creatperson']}",
        f"  direct creator/helper flags-list stores: {flag_list_writes}",
        f"  root.creatperson addtag call (targets tags +0xC0): {creator_instructions[0x00B5618C]}",
    ])
    excerpt_lines.extend(["", "root.creatperson():", f"  {0x00B55B30:#010x}  {creator_instructions[0x00B55B30]}"])
    excerpt_lines.extend([
        "",
        "Zero-init scan:",
        "  person.lgs (+0x88) is allocated as Boolean[8]; each fresh array element defaults to false.",
        "  person._work (+0x120) is allocated as Single[8]; each fresh array element defaults to 0.0.",
        "  person._lg_work (+0x128) is allocated as Int32[8]; each fresh array element defaults to 0.",
        "  person._lvupsrate (+0x110) is explicitly initialized from float32 0x42C80000 (100.0) at 0x00B4CD5C-0x00B4CD60.",
        "  person._exp (+0xD4) has no direct store in person..ctor() or root.creatperson();",
        "  person._expspeed (+0x118) has no direct store in person..ctor() or root.creatperson();",
        "  person._lvupdrate (+0x114) remains zero in the pinned sparse-repair creator/helper methods; person.cday writes the later cache at 0x00B420B4.",
        "  MOVN X8, 0 at +0x00B4CC08 and STP X8, X8 at +0x00B4CC0C write -1 to master (+0x98), father (+0x9C), mother (+0xA0), and partner (+0xA4).",
        "  root.startgame has no direct partner store or setpartner call in the pinned method body; the fresh founder's mapped partner value is -1, so checklive(-1) adds no living-partner bonus.",
        "  this does not exclude indirect writes inside helper callees.",
    ])
    DISASSEMBLY_OUTPUT.write_text("\n".join(excerpt_lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "explicit_defaults": len(report["explicit_constructor_defaults"]),
        "zero_initialized_fields": len(zero_initialized),
        "native_partner_default": partner_default,
        "native_flags_constructor_list": next(
            collection for collection in report["constructor_collections"]
            if collection["field"] == "flags"
        ),
        "constructor_effect_vectors": report["constructor_effect_vectors"],
        "exp_zero_init": next(row for row in zero_initialized if row["field"] == "_exp"),
        "expspeed_zero_init": next(row for row in zero_initialized if row["field"] == "_expspeed"),
        "lvupdrate_zero_init": next(row for row in zero_initialized if row["field"] == "_lvupdrate"),
        "lvupsrate_default": report["explicit_constructor_defaults"]["_lvupsrate"],
        "creator_call": report["creator_call"],
        "analysis": "research/evidence/native-person-constructor-defaults-analysis.json",
        "disassembly": "research/evidence/native-person-constructor-defaults-disassembly.txt",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
