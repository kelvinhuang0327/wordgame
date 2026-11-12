#!/usr/bin/env python3
"""Pin root.ctoday's native money fee and nomoney transition."""

from __future__ import annotations

import json
from pathlib import Path

from decode_native_work_resource_keys import (
    EXPECTED_ROOT_DUMP_SHA256,
    EXPECTED_STATIC_GAME_DATA_SHA256,
    ROOT_DUMP,
    STATIC_GAME_DATA,
    decode_literal,
)
from extract_static_game_data import (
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
    sign_extend,
    u32,
)

PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "research/evidence/native-ctoday-money-maintenance-analysis.json"
JOB_LOAD = 0x00BCEC7C
JOB_BRANCH = 0x00BCEC84
CLEAR_JOB_STORE = 0x00BCEC88
MONEY_LOOKUP_ADRP = 0x00BCECEC
MONEY_LOOKUP_ADD = 0x00BCECF0
MONEY_GET_ITEM = 0x00BCECFC
REALM_LOAD = 0x00BCECAC
FEE_LOAD = 0x00BCED38
BALANCE_BRANCH = 0x00BCED44
CLEAR_PAID_STORE = 0x00BCED48
MONEY_SUBTRACT = 0x00BCEDAC
MONEY_SET_ITEM = 0x00BCEDD0
NO_MONEY_STORE = 0x00BCEDD8
CDAY_CALL = 0x00BCEDE4


def condition_target(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> tuple[int, int]:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFF000010 != 0x54000000:
        raise ValueError(f"{pc:#x} is not a conditional branch: {word:#010x}")
    imm19 = (word >> 5) & 0x7FFFF
    return pc + (sign_extend(imm19, 19) << 2), word & 0xF


def store_byte_offset(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> tuple[int, int, int]:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFC00000 != 0x39000000:
        raise ValueError(f"{pc:#x} is not STRB unsigned immediate: {word:#010x}")
    return word & 31, (word >> 5) & 31, (word >> 10) & 0xFFF


def load_word_offset(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> tuple[int, int, int]:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFC00000 != 0xB9400000:
        raise ValueError(f"{pc:#x} is not LDR W unsigned immediate: {word:#010x}")
    return word & 31, (word >> 5) & 31, ((word >> 10) & 0xFFF) << 2


def ldr_s_offset(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> tuple[int, int, int]:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFC00000 != 0xBD400000:
        raise ValueError(f"{pc:#x} is not LDR S unsigned immediate: {word:#010x}")
    return word & 31, (word >> 5) & 31, ((word >> 10) & 0xFFF) << 2


def ldrsw_offset(binary: bytes, segments: list[tuple[int, int, int, str]], pc: int) -> tuple[int, int, int]:
    word = u32(binary, file_offset_for_va(segments, pc, 4))
    if word & 0xFFC00000 != 0xB9800000:
        raise ValueError(f"{pc:#x} is not LDRSW unsigned immediate: {word:#010x}")
    return word & 31, (word >> 5) & 31, ((word >> 10) & 0xFFF) << 2


def require_dump_instruction(disassembly: str, address: int, expected: str) -> str:
    prefix = f"0x{address:08X} "
    matches = [line.strip() for line in disassembly.splitlines() if line.strip().startswith(prefix)]
    if len(matches) != 1 or expected not in matches[0]:
        raise ValueError(f"unexpected Cpp2IL instruction at {address:#x}: {matches}")
    return matches[0]


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    disassembly = ROOT_DUMP.read_text()
    static_data = json.loads(STATIC_GAME_DATA.read_text())
    hashes = {
        "unity_framework": sha256(binary),
        "global_metadata": sha256(metadata),
        "root_isil_dump": sha256(ROOT_DUMP.read_bytes()),
        "recovered_static_game_data": sha256(STATIC_GAME_DATA.read_bytes()),
    }
    expected = {
        "unity_framework": EXPECTED_UNITY_SHA256,
        "global_metadata": EXPECTED_METADATA_SHA256,
        "root_isil_dump": EXPECTED_ROOT_DUMP_SHA256,
        "recovered_static_game_data": EXPECTED_STATIC_GAME_DATA_SHA256,
    }
    if hashes != expected:
        raise ValueError(f"evidence input hash mismatch: {hashes}")

    segments = macho_segments(binary)
    money_targets = {}
    for pc, register in ((MONEY_LOOKUP_ADRP, 8), (0x00BCED8C, 0), (0x00BCEDC0, 8)):
        base = adrp_target(binary, pc, register)
        target = add_target(binary, pc + 4, register, base)
        money_targets[hex(pc)] = hex(target)
        if target != 0x1E6E320:
            raise ValueError(f"{pc:#x} targets unexpected money key: {target:#x}")
    money_literal = decode_literal(binary, metadata, segments, "money", 0x1E6E320)

    job_target, job_condition = condition_target(binary, segments, JOB_BRANCH)
    balance_target, balance_condition = condition_target(binary, segments, BALANCE_BRANCH)
    if (job_target, job_condition) != (0x00BCECA4, 0xB):
        raise ValueError(f"unexpected _job fee gate: {job_target:#x}, condition {job_condition:#x}")
    if (balance_target, balance_condition) != (0x00BCEDD8, 0xD):
        raise ValueError(f"unexpected balance fee gate: {balance_target:#x}, condition {balance_condition:#x}")

    job_field = load_word_offset(binary, segments, JOB_LOAD)
    if job_field != (8, 21, 0x90):
        raise ValueError(f"unexpected person._job load: {job_field}")
    nomoney_stores = {
        "job_exempt": store_byte_offset(binary, segments, CLEAR_JOB_STORE),
        "fee_paid": store_byte_offset(binary, segments, CLEAR_PAID_STORE),
        "fee_unavailable": store_byte_offset(binary, segments, NO_MONEY_STORE),
    }
    if any(value[1:] != (21, 0x69) for value in nomoney_stores.values()):
        raise ValueError(f"unexpected person.nomoney stores: {nomoney_stores}")

    cday_call = branch_target(binary, segments, CDAY_CALL)
    get_item_call = branch_target(binary, segments, MONEY_GET_ITEM)
    set_item_call = branch_target(binary, segments, MONEY_SET_ITEM)
    if (get_item_call, set_item_call, cday_call) != (0x00B3C18C, 0x00B3C234, 0x00B41070):
        raise ValueError("unexpected root.ctoday money/person.cday calls")

    realm_disassembly = require_dump_instruction(disassembly, REALM_LOAD, "[X21 + 0xD8]")
    fee_disassembly = require_dump_instruction(disassembly, FEE_LOAD, "[X9 + 0x20]")
    if ldrsw_offset(binary, segments, REALM_LOAD) != (9, 21, 0xD8):
        raise ValueError("root.ctoday no longer indexes fees by person._level_l")
    if ldr_s_offset(binary, segments, FEE_LOAD) != (0, 9, 0x20):
        raise ValueError("root.ctoday fee array element load changed")

    lv_money = next(field for field in static_data["named_direct_dns_fields"] if field["name"] == "lv_money")
    if lv_money["native_field_offset"] != "0x298" or lv_money["native_array_length"] != 10:
        raise ValueError("unexpected dns.lv_money field layout")

    report = {
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4"},
        "method": {
            "name": "root.ctoday",
            "address": "0x00BCD9CC",
            "source": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt",
            "source_sha256": hashes["root_isil_dump"],
            "hash_pinned_inputs": hashes,
        },
        "money_key": money_literal,
        "fee_table": {
            "name": "dns.lv_money",
            "native_field_offset": lv_money["native_field_offset"],
            "element_type": lv_money["declared_type"],
            "values": lv_money["typed_values"],
            "field_rva_sha256": lv_money["field_rva_sha256"],
            "index_field": "person._level_l @ 0xD8",
            "fee_load": fee_disassembly,
        },
        "control_flow": {
            "job_gate": {
                "field": "person._job @ 0x90",
                "branch": hex(JOB_BRANCH),
                "condition": "_job < 1 enters the money-fee path; _job >= 1 clears nomoney and skips the fee",
                "target": hex(job_target),
                "nomoney_store": ["person", "0x69", "false"],
            },
            "money_gate": {
                "lookup_call": hex(get_item_call),
                "lookup_key": "money",
                "comparison": "money balance > float32(lv_money[_level_l]) pays and clears nomoney; balance <= fee sets nomoney=true without a debit",
                "branch": hex(BALANCE_BRANCH),
                "insufficient_target": hex(balance_target),
                "paid_nomoney_store": ["person", "0x69", "false"],
                "insufficient_nomoney_store": ["person", "0x69", "true"],
                "debit": "mydicfloat.set_Item('money', balance - float32(lv_money[_level_l]))",
                "set_item_call": hex(set_item_call),
            },
            "cday_call": {"address": hex(CDAY_CALL), "target": hex(cday_call), "after_nomoney_update": True},
            "money_global_targets_from_raw_binary": money_targets,
            "cpp2il_global_target_note": "The hash-pinned ISIL listing prints the money ADRP target as 0x12A0000, while raw ARM64 ADRP/ADD decoding targets 0x1E6E320; the binary target is corroborated as the metadata string literal 'money'.",
        },
        "replica_scope": {
            "implemented_when": "person.nativeJob is an integer, or person.job has a recovered action-code family whose sign is known, and person.realm indexes dns.lv_money",
            "native_save_balance": "uses the imported root.floats money value; an absent dictionary key reads as zero",
            "new_game_balance": "uses the local visible stones balance when no imported float dictionary exists",
            "known_limit": "Mapped action roles provide only the recovered positive/nonpositive sign gate; an exact slot-specific numeric nativeJob is not inferred. Unrecognized action roles retain the estimated behavior.",
        },
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"Wrote {OUTPUT.relative_to(PROJECT)}")
    print(json.dumps({"hashes": hashes, "money_literal": money_literal["literal"], "fee_values": lv_money["typed_values"], "job_branch": hex(job_target), "balance_branch": hex(balance_target), "cday": hex(cday_call)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
