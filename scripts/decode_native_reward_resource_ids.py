#!/usr/bin/env python3
"""Pin root.rereward's native resource labels and resource pair tables."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    file_offset_for_va,
    macho_segments,
    sign_extend,
    u32,
    u64,
)

ROOT_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
DNS_DUMP = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt"
ASSEMBLY_DUMP_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
LOCALE = PROJECT / "research/private/samples/resources.assets-40-af.json"
STATIC_DATA = PROJECT / "research/evidence/recovered-static-game-data.json"
WORK_RESOURCE_ANALYSIS = PROJECT / "research/evidence/native-work-resource-keys.json"
OUTPUT = PROJECT / "research/evidence/native-reward-resource-ids-analysis.json"

EXPECTED_ROOT_DUMP_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
EXPECTED_DNS_DUMP_SHA256 = "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28"
EXPECTED_LOCALE_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
EXPECTED_STATIC_DATA_SHA256 = "e43ee214737cbae40f7df08afbac1a08d47baf2c0910b9c9bb22a7895eed6246"
EXPECTED_ASSEMBLY_DUMP_TREE_SHA256 = "b39363e62eb9b7ecbc3cdf43cef313bd1a9f60b5ffb6c86a49799431a6d1c3fe"
METHOD_START = 0x00BB3400
RESOURCE_TABLE_NAMES = (
    "fightreward", "work2reward", "protcost", "dancost", "equipcost", "repaircost", "workunlock",
)

EXPECTED_WORDS = {
    0x00BB3490: 0x7100067F,  # cmp w19, #1 (native reward type)
    0x00BB3494: 0x540001E0,  # beq type-1 path at 0x00BB34D0
    0x00BB3498: 0x350004D3,  # cbnz type; nonzero non-1 values branch away
    0x00BB34C4: 0xF00095C8,  # adrp x8, money StringLiteral usage
    0x00BB34C8: 0x910C8108,  # add x8, x8, #0x320
    0x00BB34F8: 0xF00095C8,  # adrp x8, people StringLiteral usage
    0x00BB34FC: 0x913C2108,  # add x8, x8, #0xF08
    0x00BB3530: 0x51002A75,  # sub w21, w19, #10
    0x00BB3534: 0x310022BF,  # adds wzr, w21, #8
    0x00BB3538: 0x54000182,  # b.cs 0x00BB3568 (types 2..9)
    0x00BB353C: 0x51004A68,  # sub w8, w19, #18
    0x00BB3540: 0x3100211F,  # adds wzr, w8, #8
    0x00BB3544: 0x540004E2,  # b.cs 0x00BB35E0 (types 10..17)
    0x00BB3548: 0xB0009528,  # adrp x8, fallback StringLiteral usage
    0x00BB354C: 0x910AC108,  # add x8, x8, #0x2B0
    0x00BB3594: 0x51000A68,  # sub w8, w19, #2
    0x00BB35AC: 0xB00095C8,  # adrp x8, g StringLiteral usage
    0x00BB35B0: 0x9106C108,  # add x8, x8, #0x1B0
    0x00BB360C: 0xB90007F5,  # str w21, [sp, #4], type-10 index
    0x00BB3620: 0x900095E8,  # adrp x8, r StringLiteral usage
    0x00BB3624: 0x910A0108,  # add x8, x8, #0x280
    0x00BB365C: 0x51000A75,  # sub w21, w19, #2
    0x00BB3668: 0x97FDE2D5,  # bl dns.relvcolors(type-2)
    0x00BB36BC: 0x97FDE2C0,  # bl dns.relvcolors(type-10)
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def method_body(text: str, signature: str) -> str:
    start = text.find(f"Method: {signature}")
    if start < 0:
        raise ValueError(f"Cpp2IL method not found: {signature}")
    end = text.find("\nMethod: ", start + 1)
    return text[start:end if end >= 0 else None]


def rereward_call_inventory(text: str) -> list[dict]:
    """List direct managed call sites in the hash-pinned root ISIL dump."""
    method = None
    calls = []
    for line in text.splitlines():
        if line.startswith("Method: "):
            method = line.removeprefix("Method: ")
            continue
        match = re.match(r"\s*(\d+) Call root\.rereward(?:,|$)", line)
        if match:
            if method is None:
                raise ValueError("root.rereward callsite has no enclosing method header")
            calls.append({"method": method, "isil_instruction_index": int(match.group(1))})
    return calls


def assembly_dump_inventory(directory: Path) -> tuple[str, list[dict], int]:
    """Hash every Assembly-CSharp ISIL dump and inventory direct label calls."""
    files = sorted(directory.glob("*.txt"))
    tree_hash = hashlib.sha256()
    calls = []
    fightreward_symbol_references = 0
    for path in files:
        payload = path.read_bytes()
        text = payload.decode("utf-8")
        tree_hash.update(path.name.encode("utf-8"))
        tree_hash.update(b"\0")
        tree_hash.update(sha256(payload).encode("ascii"))
        tree_hash.update(b"\n")
        method = None
        for line in text.splitlines():
            if line.startswith("Method: "):
                method = line.removeprefix("Method: ")
            if "fightreward" in line:
                fightreward_symbol_references += 1
            match = re.match(r"\s*(\d+) Call root\.rereward(?:,|$)", line)
            if match:
                if method is None:
                    raise ValueError(f"root.rereward call in {path.name} has no enclosing method header")
                calls.append({
                    "dump": path.name,
                    "method": method,
                    "isil_instruction_index": int(match.group(1)),
                })
    return tree_hash.hexdigest(), calls, fightreward_symbol_references


def branch_target(word: int, pc: int) -> int:
    # B.cond and CBZ/CBNZ both encode a signed 19-bit word offset in bits 5–23.
    return pc + (sign_extend((word >> 5) & 0x7FFFF, 19) << 2)


def adds_carry(left: int, right: int) -> bool:
    """Return ARM64 W-register ADDS carry for unsigned 32-bit operands."""
    return (left & 0xFFFFFFFF) + (right & 0xFFFFFFFF) > 0xFFFFFFFF


def dispatch_resource_group(resource_type: int) -> str | None:
    """Mirror rereward's two subtract/add carry range tests after types 0/1."""
    if resource_type in (0, 1):
        return "direct"
    if adds_carry((resource_type - 10) & 0xFFFFFFFF, 8):
        return "g"
    if adds_carry((resource_type - 18) & 0xFFFFFFFF, 8):
        return "r"
    return None


def decode_global_string(binary: bytes, metadata: bytes, segments: list[tuple[int, int, int, str]],
                         adrp_pc: int, add_pc: int, expected: str) -> dict:
    adrp_word = u32(binary, file_offset_for_va(segments, adrp_pc, 4))
    register = adrp_word & 0x1F
    address = add_target(binary, add_pc, register, adrp_target(binary, adrp_pc, register))
    encoded = u64(binary, file_offset_for_va(segments, address, 8))
    kind = (encoded & 0xE0000000) >> 29
    if kind != 5:
        raise ValueError(f"{expected}: expected StringLiteral usage kind 5, got {kind}")
    literal_index = (encoded & 0x1FFFFFFF) >> 1
    table_offset, table_size = struct.unpack_from("<II", metadata, 8)
    data_offset, data_size = struct.unpack_from("<II", metadata, 16)
    entry = table_offset + literal_index * 8
    if literal_index < 0 or entry + 8 > table_offset + table_size:
        raise ValueError(f"{expected}: StringLiteral index {literal_index} is outside metadata")
    byte_length, data_index = struct.unpack_from("<II", metadata, entry)
    if data_index + byte_length > data_size:
        raise ValueError(f"{expected}: StringLiteral bytes exceed metadata")
    value = metadata[data_offset + data_index:data_offset + data_index + byte_length].decode("utf-8")
    if value != expected:
        raise ValueError(f"{expected}: expected literal {expected!r}, got {value!r}")
    return {
        "global_va": hex(address),
        "encoded_usage": hex(encoded),
        "metadata_literal_index": literal_index,
        "literal": value,
        "instruction_addresses": [hex(adrp_pc), hex(add_pc)],
    }


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    root_dump = ROOT_DUMP.read_bytes()
    dns_dump = DNS_DUMP.read_bytes()
    locale_bytes = LOCALE.read_bytes()
    static_data_bytes = STATIC_DATA.read_bytes()
    work_resource_analysis_bytes = WORK_RESOURCE_ANALYSIS.read_bytes()
    static_data = json.loads(static_data_bytes)
    work_resource_analysis = json.loads(work_resource_analysis_bytes)
    dump_tree_sha256, all_rereward_calls, fightreward_symbol_references = assembly_dump_inventory(ASSEMBLY_DUMP_DIR)
    if dump_tree_sha256 != EXPECTED_ASSEMBLY_DUMP_TREE_SHA256:
        raise ValueError(
            "Assembly-CSharp ISIL dump inventory changed: "
            f"expected {EXPECTED_ASSEMBLY_DUMP_TREE_SHA256}, got {dump_tree_sha256}"
        )
    assembly_dump_count = len(list(ASSEMBLY_DUMP_DIR.glob("*.txt")))
    if assembly_dump_count != 161:
        raise ValueError(f"Expected 161 Assembly-CSharp ISIL text dumps, found {assembly_dump_count}")
    if fightreward_symbol_references != 0:
        raise ValueError(
            "Assembly-CSharp ISIL now contains a literal fightreward symbol reference; "
            "re-audit the reward settlement boundary"
        )
    hashes = {
        "unityframework": (sha256(binary), EXPECTED_UNITY_SHA256),
        "global_metadata": (sha256(metadata), EXPECTED_METADATA_SHA256),
        "cpp2il_root_dump": (sha256(root_dump), EXPECTED_ROOT_DUMP_SHA256),
        "cpp2il_dns_dump": (sha256(dns_dump), EXPECTED_DNS_DUMP_SHA256),
        "traditional_chinese_localization": (sha256(locale_bytes), EXPECTED_LOCALE_SHA256),
        "recovered_static_game_data": (sha256(static_data_bytes), EXPECTED_STATIC_DATA_SHA256),
    }
    for name, (actual, expected) in hashes.items():
        if actual != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {actual}")

    segments = macho_segments(binary)
    checked_words = {}
    for address, expected in EXPECTED_WORDS.items():
        actual = u32(binary, file_offset_for_va(segments, address, 4))
        if actual != expected:
            raise ValueError(f"ARM64 word changed at {address:#x}: expected {expected:#010x}, got {actual:#010x}")
        checked_words[hex(address)] = hex(actual)

    type_one_target = branch_target(EXPECTED_WORDS[0x00BB3494], 0x00BB3494)
    nonzero_target = branch_target(EXPECTED_WORDS[0x00BB3498], 0x00BB3498)
    if (type_one_target, nonzero_target) != (0x00BB34D0, 0x00BB3530):
        raise ValueError("root.rereward type selector branch targets changed")
    g_branch_target = branch_target(EXPECTED_WORDS[0x00BB3538], 0x00BB3538)
    r_branch_target = branch_target(EXPECTED_WORDS[0x00BB3544], 0x00BB3544)
    if (g_branch_target, r_branch_target) != (0x00BB3568, 0x00BB35E0):
        raise ValueError("root.rereward indexed resource range branch targets changed")

    money = decode_global_string(binary, metadata, segments, 0x00BB34C4, 0x00BB34C8, "money")
    people = decode_global_string(binary, metadata, segments, 0x00BB34F8, 0x00BB34FC, "people")
    herb_prefix = decode_global_string(binary, metadata, segments, 0x00BB35AC, 0x00BB35B0, "g")
    material_prefix = decode_global_string(binary, metadata, segments, 0x00BB3620, 0x00BB3624, "r")
    fallback_label = decode_global_string(binary, metadata, segments, 0x00BB3548, 0x00BB354C, "")
    locale = json.loads(locale_bytes)
    if locale.get("money") != "靈石" or locale.get("people") != "庇護民眾":
        raise ValueError("Localized money/people labels changed")

    root_text = root_dump.decode("utf-8")
    rereward = method_body(root_text, "System.String rereward(System.Int32 type, System.Int32 tt = 0)")
    recosts = method_body(root_text, "System.String recosts(System.Int32[] l0, System.Int32 type = 0)")
    work_cost_renderer = method_body(root_text, "System.Void showcrect1()")
    fight_target_renderer = method_body(root_text, "System.Void <showfighttar>b__134_0()")
    if "Call root.rereward" not in fight_target_renderer or "Move W1, [X24]" not in fight_target_renderer:
        raise ValueError("fight target reward renderer no longer passes the pair's type through root.rereward")
    if "Method: System.String rereward(System.Int32 type, System.Int32 tt = 0)" not in rereward:
        raise ValueError("root.rereward method identity changed")
    if "0x00BB3668 BL 0xB2C1BC" not in rereward or "0x00BB36BC BL 0xB2C1BC" not in rereward:
        raise ValueError("root.rereward no longer calls dns.relvcolors for both indexed resource groups")
    if "0x00BB35BC BL 0xDF466C" not in rereward or "0x00BB3630 BL 0xDF466C" not in rereward:
        raise ValueError("root.rereward no longer concatenates each group prefix with its numeric index")
    if not all(fragment in recosts for fragment in (
        "0x00BA64DC MOV X1, X23",
        "0x00BA64E0 MOV X2, X19",
        "0x00BA64E4 BL 0xBB3400",
    )):
        raise ValueError("root.recosts no longer forwards each resource ID and display mode to root.rereward")
    if not all(fragment in work_cost_renderer for fragment in (
        "0x00BA51C4 MOVZ W2, 0x1",
        "0x00BA51C8 BL 0xBA63E4",
    )):
        raise ValueError("root.showcrect1 no longer invokes root.recosts with display mode 1")
    dns_text = dns_dump.decode("utf-8")
    relvcolors = method_body(dns_text, "System.String relvcolors(System.Int32 num)")
    if "0x00B2C1BC" not in relvcolors or "LDR X8, [X8 + 0x150]" not in relvcolors:
        raise ValueError("dns.relvcolors method identity or its indexed color-array access changed")

    dispatch_types = {
        group: [resource_type for resource_type in range(18) if dispatch_resource_group(resource_type) == group]
        for group in ("direct", "g", "r")
    }
    if dispatch_types != {"direct": [0, 1], "g": list(range(2, 10)), "r": list(range(10, 18))}:
        raise ValueError(f"root.rereward range dispatch changed: {dispatch_types!r}")
    out_of_range_examples = [-1, 18, 19, 1000]
    if any(dispatch_resource_group(resource_type) is not None for resource_type in out_of_range_examples):
        raise ValueError("root.rereward unexpectedly routes an out-of-range sample through a known label group")
    resource_labels = {
        "0": {"key": money["literal"], "localized": locale["money"], "string_literal": money},
        "1": {"key": people["literal"], "localized": locale["people"], "string_literal": people},
    }
    for prefix, start_id, index_offset, group_name in (
        ("g", 2, 2, "herb"), ("r", 10, 10, "material"),
    ):
        prefix_literal = herb_prefix if prefix == "g" else material_prefix
        for index in range(8):
            key = f"{prefix}{index}"
            if key not in locale or not isinstance(locale[key], str) or not locale[key]:
                raise ValueError(f"localized resource label missing: {key}")
            resource_labels[str(start_id + index)] = {
                "key": key,
                "localized": locale[key],
                "group": group_name,
                "index": index,
                "index_expression": f"type - {index_offset}",
                "prefix_string_literal": prefix_literal,
            }
    rereward_calls = rereward_call_inventory(root_text)
    expected_rereward_calls = [
        {"method": "System.Void changeworktar(System.Int32 num, System.Int32 tar)", "isil_instruction_index": 1195},
        {"method": "System.Void changeworktar(System.Int32 num, System.Int32 tar)", "isil_instruction_index": 1298},
        {"method": "System.String recosts(System.Int32[] l0, System.Int32 type = 0)", "isil_instruction_index": 66},
        {"method": "System.Void showcrect1title()", "isil_instruction_index": 459},
        {"method": "System.Void showcrect1title()", "isil_instruction_index": 512},
        {"method": "System.Void <showfighttar>b__134_0()", "isil_instruction_index": 162},
    ]
    if rereward_calls != expected_rereward_calls:
        raise ValueError(f"root.rereward direct-call inventory changed: {rereward_calls!r}")
    expected_all_rereward_calls = [
        {"dump": "history.txt", "method": "System.String[] re(System.Int32[] list)", "isil_instruction_index": index}
        for index in (2279, 4128, 5424, 7053)
    ] + [
        {"dump": "root.txt", "method": call["method"], "isil_instruction_index": call["isil_instruction_index"]}
        for call in expected_rereward_calls
    ] + [
        {"dump": "root_NestedType___c__DisplayClass179_0.txt", "method": "System.Void <showequipbt>b__0()", "isil_instruction_index": 105},
    ]
    if all_rereward_calls != expected_all_rereward_calls:
        raise ValueError(f"Assembly-CSharp root.rereward direct-call inventory changed: {all_rereward_calls!r}")

    if static_data.get("target", {}).get("unityframework_sha256") != hashes["unityframework"][0]:
        raise ValueError("recovered static data does not identify the pinned UnityFramework binary")
    if static_data.get("target", {}).get("metadata_sha256") != hashes["global_metadata"][0]:
        raise ValueError("recovered static data does not identify the pinned IL2CPP metadata")
    rows = static_data["nested_tables"]["fightreward"]["rows"]
    type_one_rewards = []
    for row in rows:
        values = row["values"]
        if len(values) % 2:
            raise ValueError(f"fightreward row {row['slot']} is not a resource/amount pair list")
        pairs = list(zip(values[::2], values[1::2]))
        type_one_rewards.append({"target_index": row["slot"], "amount": next((amount for kind, amount in pairs if kind == 1), None)})
    if any(row["amount"] is None for row in type_one_rewards):
        raise ValueError("A fightreward target no longer includes native resource type 1")

    resource_table_ids = {}
    mapped_ids = {int(resource_id) for resource_id in resource_labels}
    for table_name in RESOURCE_TABLE_NAMES:
        table_rows = static_data["nested_tables"][table_name]["rows"]
        ids = set()
        for row in table_rows:
            values = row["values"]
            if len(values) % 2:
                raise ValueError(f"{table_name} row {row['slot']} is not a resource/amount pair list")
            ids.update(values[::2])
        unknown = sorted(ids - mapped_ids)
        if unknown:
            raise ValueError(f"{table_name} references unmapped native resource IDs: {unknown}")
        resource_table_ids[table_name] = sorted(ids)

    # Keep the native cost-label and ledger paths explicit. root.recosts sends
    # pair IDs through root.rereward for display, while W5 cwtime consumes the
    # separate dan{resourceId} float-map namespace and credits dan{targetId}.
    work_target = work_resource_analysis.get("target", {})
    if work_target.get("unityframework_sha256") != hashes["unityframework"][0]:
        raise ValueError("native work-resource evidence targets a different UnityFramework binary")
    if work_target.get("metadata_sha256") != hashes["global_metadata"][0]:
        raise ValueError("native work-resource evidence targets different IL2CPP metadata")
    work_progress = work_resource_analysis.get("cwtime_progress", {})
    if work_progress.get("native_work_rate_key_pattern") != "work{type}tar{slot}speed":
        raise ValueError("native W5/W6 progress evidence changed")
    if "dan{selectedTarget}" not in work_progress.get("completion_rule", ""):
        raise ValueError("native cwtime W5 output key is no longer established as dan{selectedTarget}")
    if work_resource_analysis.get("decoded_string_globals", {}).get("alchemy_output_prefix", {}).get("literal") != "dan":
        raise ValueError("native alchemy output prefix literal changed")
    dan0_label = work_resource_analysis.get("localization", {}).get("labels", {}).get("dan0")
    if dan0_label != "還春丹":
        raise ValueError(f"expected localized dan0 label 還春丹, got {dan0_label!r}")
    dancost_target_zero = static_data["nested_tables"]["dancost"]["rows"][0]["values"]
    if dancost_target_zero[:2] != [0, 3]:
        raise ValueError(f"dancost target 0 pair changed: {dancost_target_zero[:2]!r}")
    cost_ledger_namespace_boundary = {
        "display_path": {
            "method": "root.recosts(System.Int32[], System.Int32)",
            "resource_id_argument": "pair resource ID is forwarded as rereward's first argument",
            "observed_caller": "root.showcrect1 passes display mode 1 to root.recosts",
            "resource_id_0_label": resource_labels["0"]["localized"],
            "example_pair": {"table": "dancost", "target_index": 0, "values": dancost_target_zero[:2]},
        },
        "w5_transaction_path": {
            "method": "root.cwtime(5)",
            "input_key_pattern": "dan{resourceId}",
            "completion_output_key_pattern": "dan{selectedTarget}",
            "dan0_localized": dan0_label,
            "evidence_file": "research/evidence/native-work-resource-keys.json",
        },
        "interpretation": "Native cost display labels and W5 cwtime ledger keys are separate observed paths. Preserve the display label and transaction key independently; their intended shared-inventory meaning is unresolved.",
    }

    result = {
        "schema_version": 1,
        "target": static_data["target"],
        "analysis_method": {
            "basis": "hash-pinned ARM64 selector branches and IL2CPP StringLiteral handles, matching Traditional Chinese TextAsset keys, Cpp2IL root/dns method dumps, and extracted resource pair tables",
            "runtime_comparison": False,
        },
        "source_hashes": {name: actual for name, (actual, _expected) in hashes.items()},
        "cpp2il_assembly_dump_tree_sha256": dump_tree_sha256,
        "root_rereward": {
            "address": hex(METHOD_START),
            "type_parameter_register": "W19",
            "selector": {
                "type_1_branch_target": hex(type_one_target),
                "nonzero_other_type_target": hex(nonzero_target),
                "type_0_falls_through_to_money": True,
                "type_1_uses_people": True,
                "out_of_range_label": fallback_label,
                "indexed_groups": {
                    "g": {"resource_types": dispatch_types["g"], "index_expression": "type - 2", "label_key_pattern": "g{index}", "formatter": "dns.relvcolors(type - 2) when tt != 1"},
                    "r": {"resource_types": dispatch_types["r"], "index_expression": "type - 10", "label_key_pattern": "r{index}", "formatter": "dns.relvcolors(type - 10) when tt != 1"},
                },
                "dispatch_type_partition_0_to_17": dispatch_types,
                "out_of_range_examples": out_of_range_examples,
            },
            "resource_labels": resource_labels,
            "raw_instruction_checks": checked_words,
            "resource_pair_table_ids": resource_table_ids,
            "indexed_group_evidence": {
                "g_prefix": herb_prefix,
                "r_prefix": material_prefix,
                "dns_relvcolors_address": "0xb2c1bc",
                "dns_relvcolors_uses_indexed_color_array_at_offset": "0x150",
                "managed_dump_method": "System.String relvcolors(System.Int32 num)",
            },
            "out_of_range_native_label": fallback_label,
            "fight_target_preview_call": "<showfighttar>b__134_0 passes each reward pair's first Int32 through root.rereward",
            "pinned_root_isil_direct_call_inventory": rereward_calls,
            "pinned_assembly_isil_direct_call_inventory": all_rereward_calls,
            "assembly_dump_scope": {"directory": ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp", "text_dump_count": assembly_dump_count, "tree_sha256": dump_tree_sha256},
            "fightreward_symbol_reference_count_in_assembly_isil": fightreward_symbol_references,
            "callsite_boundary": "The complete hash-pinned Assembly-CSharp ISIL inventory has eleven direct root.rereward calls: four in history.re string assembly, one in the equipment button callback, and six in root work/cost/title/fight-preview display construction. The combat call is the fight-target preview renderer; this formatter inventory contains no reward-ledger write and does not establish that no separate non-formatter settlement path exists.",
        },
        "native_cost_display_ledger_boundary": cost_ledger_namespace_boundary,
        "fightreward_type_1_amounts": type_one_rewards,
        "prototype_mapping": {
            "resource_0": "local stones balance",
            "resource_1": "local protectedPeople balance, and imported nativeFloats.people when present",
            "v23_save_migration": "moves resources.nativeItems[1] into protectedPeople and updates an imported people float balance",
            "outcome_boundary": "Reward credits occur only after the prototype's estimated win; native victory/damage/death settlement remains unresolved.",
        },
        "ledger_scope_boundary": "The 0-17 names are root.rereward display labels. The complete managed direct-call inventory places uses in history/equipment/cost/title/fight-preview formatting; it does not prove ledger writes. root.recosts forwards cost pair IDs through this display path, but W5 root.cwtime uses dan{resourceId} transaction input keys and dan{targetId} as output; display names do not establish the semantics of those keys.",
        "limitations": [
            "The native selector maps display IDs 0-17 and returns an empty label outside that range; the prototype now matches this fallback. Native reward writes, shared ledger semantics, and the protected-population cap remain unresolved.",
            "The cost UI maps pair IDs through root.rereward, while W5 cwtime constructs dan{resourceId} input keys and increments dan{targetId}; the intended mapping between the displayed label and this ledger namespace remains unresolved.",
            "The native fight outcome, damage, death, party cap, and controlled original-app comparison remain unresolved.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "output": str(OUTPUT),
        "mapped_resource_ids": sorted(mapped_ids),
        "resource_labels": {resource_id: label["localized"] for resource_id, label in resource_labels.items()},
        "resource_pair_table_ids": resource_table_ids,
        "fightreward_type_1": type_one_rewards,
        "ledger_scope_boundary": result["ledger_scope_boundary"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
