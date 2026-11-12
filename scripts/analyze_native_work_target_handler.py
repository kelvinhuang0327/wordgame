#!/usr/bin/env python3
"""Verify the shared work-target callback graph against pinned static inputs."""

from __future__ import annotations

import hashlib
import json
import re
import struct
from datetime import datetime, timezone
from pathlib import Path

from extract_static_game_data import (
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    add_target,
    adrp_target,
    decode_movz_w,
    file_offset_for_va,
    macho_segments,
    sign_extend,
)
from decode_native_retarspeed_literals import read_literal


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_PATH = ROOT / "research/evidence/native-work-target-handler-analysis.json"
STATIC_DATA_PATH = ROOT / "research/evidence/recovered-static-game-data.json"
SECRET_REALM_CATALOG_PATH = ROOT / "research/evidence/native-secret-realm-catalog-analysis.json"
OLD_EVIDENCE_PATH = ROOT / "research/evidence/native-lock-tower-callback-analysis.json"
ISIL_PATH = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
EXPECTED_ISIL_SHA256 = "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4"
CALLBACK_ISIL_PATH = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass210_0.txt"
EXPECTED_CALLBACK_ISIL_SHA256 = "c775147bab7858cd6eadab0e213b1148a8f4a6398193a3f914c667b32fc3a5de"
TARGET_SELECTOR_CALLBACK_ISIL_PATH = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass216_0.txt"
EXPECTED_TARGET_SELECTOR_CALLBACK_ISIL_SHA256 = "e7e57bd90e62438c9fc160479c12a6df463a7edda50b3e82da261b55e0b38043"
LOCALIZATION_PATH = ROOT / "research/private/samples/resources.assets-40-af.json"
EXPECTED_LOCALIZATION_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"

BOUNDS_HELPER_EVIDENCE = {
    "bounds_helper": {
        "path": "research/evidence/native-worklock-bounds-helper-rea-evidence.json",
        "evidence_id": "ev_167349faa7acf926baa0df0acb088c7d9dcf3d4cc088e74fa500453e0e1f0853",
        "slice_start": 0x00A54B80,
        "slice_size": 0x100,
        "slice_sha256": "f89150c139b69b06f6aafc759722e2d4182b41acdec7e3514adff8e77c061b98",
        "procedure": "0xA54BA4",
        "required_pseudocode": "func_0x00a97c18();",
    },
    "exception_helper": {
        "path": "research/evidence/native-worklock-bounds-exception-rea-evidence.json",
        "evidence_id": "ev_ec77b8c2db4b218c3113b942dbc15d9e0126a994640c9280197b712533edb98a",
        "slice_start": 0x00A97C00,
        "slice_size": 0x100,
        "slice_sha256": "a095de631f5abbdd8fb84c83ea9125ddb5dcc98f1776b569e90408dfa14f9562",
        "procedure": "0xA97C18",
        "required_pseudocode": "func_0x00a98494(uVar1,0x1c2d399,0x1c2da03,&uStack_30);",
    },
    "exception_factory": {
        "path": "research/evidence/native-worklock-bounds-exception-factory-rea-evidence.json",
        "evidence_id": "ev_9c8a41fd3c3202eb3f48b0f1718ac29176993cbe4a20d6db24df4f5529735c42",
        "slice_start": 0x00A98400,
        "slice_size": 0x400,
        "slice_sha256": "467e643ffd2d375a69d3d4cd4b39b9c864f950401da7e533ea2002d093cb6fd2",
        "procedure": "0xA98494",
        "required_pseudocode": "lVar1 = func_0x00a8837c();",
    },
}

CALL_SITES = {
    "setjob": {
        "signature": "System.Void setjob(System.Int32 num, System.Int32 p0n)",
        "calls": {0x00B9E704: 0x00B9ED14},
    },
    "showworktar": {
        "signature": "System.Void showworktar(System.Int32 num, System.Int32 tar)",
        "calls": {
            0x00BADD1C: 0x00B9ED14,
            0x00BAE0A4: 0x00E00DC8,
            0x00BAE0B8: 0x00B2B388,
            0x00BAE0C8: 0x00BB057C,
        },
    },
    "showcrect1": {
        "signature": "System.Void showcrect1()",
        "calls": {
            0x00BA5C4C: 0x00BA77DC,
            0x00BA5C58: 0x00BA77DC,
            0x00BA5C64: 0x00BA77DC,
            0x00BA5C70: 0x00BA77DC,
            0x00BA5C7C: 0x00BA77DC,
        },
    },
    "showwork": {
        "signature": "System.Void showwork(System.Int32 num)",
        "calls": {
            0x00BA8D50: 0x00E00B40,
            0x00BA8D64: 0x00B2B388,
            0x00BA8DC0: 0x00BAD054,
        },
    },
    "showwork_add_callback": {
        "signature": "System.Void <showwork>b__4()",
        "listing": "callback",
        "calls": {
            0x00BEEE68: 0x00E00B40,
            0x00BEEE7C: 0x00B2B388,
            0x00BEEEFC: 0x00B2B388,
            0x00BEEF10: 0x00B3C924,
            0x00BEEF3C: 0x00E00B40,
            0x00BEEF50: 0x00B2B388,
            0x00BEF050: 0x00E00B40,
            0x00BEF064: 0x00B2B388,
            0x00BEF138: 0x00BAD054,
        },
    },
    "showworktarboss": {
        "signature": "System.Void showworktarboss(System.Int32 num, System.Int32 tar)",
        "calls": {0x00B9F37C: 0x00BB057C},
    },
    "changeworktar": {
        "signature": "System.Void changeworktar(System.Int32 num, System.Int32 tar)",
        "calls": {
            0x00BB0D8C: 0x00BAF4EC,
            0x00BB1B04: 0x00BAF4EC,
            0x00BB0E78: 0x00BAFACC,
            0x00BB27B4: 0x00BAFACC,
            0x00BB3074: 0x00BAFACC,
            0x00BB1C3C: 0x00BAF1A0,
            0x00BB18D0: 0x00BB3400,
            0x00BB1A80: 0x00BB3400,
        },
    },
}

GHIDRA_BUNDLES = {
    "changeworktar": {
        "path": "research/evidence/native-lock-tower-changeworktar-ghidra-bundle.json",
        "sha256": "d9b2d4a50ee23c308beb4ce074737cbe6b78bdda395202a76ed9a9c086d58725",
        "evidence_id": "ev_68de5ef8ed8a88eee99d8b7da494e23c0fe97d891155052db6a23a42f40eacab",
        "entry": "0x00BB057C",
        "end": "0x00BB3287",
        "length": 11532,
    },
    "worklock": {
        "path": "research/evidence/native-lock-tower-worklock-ghidra-bundle.json",
        "sha256": "8fa249b3b0446e6815c292e4377a5b0b1599d07d778aede4cd1561bdd405d3e9",
        "evidence_id": "ev_5f980274c8033125ca4ba4c9a758b1b58fa15fcc85c7206cd25a22b831cbde81",
        "entry": "0x00BAF4EC",
        "end": "0x00BAF92B",
        "length": 1088,
    },
}

CALL_PATTERN = re.compile(
    r"^\s*(0x[0-9A-Fa-f]+) BL (0x[0-9A-Fa-f]+)$", re.MULTILINE
)
INSTRUCTION_PATTERN = re.compile(r"^\s*(0x[0-9A-Fa-f]+)\s+(.*?)\s*$", re.MULTILINE)

EXPECTED_INSTRUCTIONS = {
    "showcrect1": {
        0x00BA5C48: "MOVZ W1, 0x2",
        0x00BA5C54: "MOVZ W1, 0x3",
        0x00BA5C60: "MOVZ W1, 0x4",
        0x00BA5C6C: "MOVZ W1, 0x5",
        0x00BA5C78: "MOVZ W1, 0x6",
    },
    "showwork": {
        0x00BA8D2C: "BL 0xF5955C",
        0x00BA8D50: "BL 0xE00B40",
        0x00BA8D64: "BL 0xB2B388",
        0x00BA8D9C: "MOVZ W22, 0x0",
        0x00BA8DAC: "CMP X0, W22, SXTW",
        0x00BA8DB0: "B.LE 0xBA8DF8",
        0x00BA8DC0: "BL 0xBAD054",
        0x00BA8DC4: "ADD W22, W22, 0x1",
    },
    "showwork_add_callback": {
        0x00BEEF00: "ADD X2, X0, 0x1",
        0x00BEEF10: "BL 0xB3C924",
        0x00BEEF54: "CMP X0, 0x9",
        0x00BEEF58: "B.LT 0xBEEF94",
        0x00BEF128: "SUB W2, W0, 0x1",
        0x00BEF130: "MOV X1, X21",
        0x00BEF138: "BL 0xBAD054",
    },
    "showworktar": {
        0x00BAE0A4: "BL 0xE00DC8",
        0x00BAE0B8: "BL 0xB2B388",
        0x00BAE0C8: "BL 0xBB057C",
    },
}

COUNT_KEY_LITERAL_SITES = {
    "showwork_count_prefix": (0x00BA8D34, 0x00BA8D38, 23, "work"),
    "showwork_count_suffix": (0x00BA8D40, 0x00BA8D44, 24, "1lv"),
    "add_callback_count_prefix": (0x00BEEE4C, 0x00BEEE50, 23, "work"),
    "add_callback_count_suffix": (0x00BEEE58, 0x00BEEE5C, 24, "1lv"),
}

TARGET_KEY_LITERAL_SITES = {
    "showworktar_target_component": (0x00BAE060, 0x00BAE064, 23, "tar"),
    "showworktar_prefix": (0x00BAE08C, 0x00BAE090, 8, "work"),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def method_body(text: str, signature: str) -> str:
    header = f"Method: {signature}"
    start = text.find(header)
    if start < 0:
        raise ValueError(f"Missing method listing: {signature}")
    end = text.find("\nMethod: ", start + len(header))
    return text[start:] if end < 0 else text[start:end]


def verify_instructions(
    listing: str, signature: str, expected: dict[int, str]
) -> None:
    body = method_body(listing, signature)
    instructions = {
        int(site, 16): instruction
        for site, instruction in INSTRUCTION_PATTERN.findall(body)
    }
    for site, instruction in expected.items():
        if instructions.get(site) != instruction:
            raise ValueError(
                f"ISIL instruction mismatch at {site:#x}: "
                f"{instructions.get(site)!r} != {instruction!r}"
            )


def verify_isil_sequence(
    listing: str, signature: str, expected_lines: tuple[str, ...]
) -> None:
    body = method_body(listing, signature)
    lines = [line.strip() for line in body.splitlines()]
    for start in range(len(lines) - len(expected_lines) + 1):
        if tuple(lines[start : start + len(expected_lines)]) == expected_lines:
            return
    raise ValueError(
        f"ISIL instruction sequence missing from {signature}: {expected_lines!r}"
    )


def resolve_literal_sites(
    binary: bytes,
    metadata: bytes,
    segments: list[tuple[int, int, int, str]],
    sites: dict[str, tuple[int, int, int, str]],
) -> dict[str, dict[str, object]]:
    literals: dict[str, dict[str, object]] = {}
    for name, (adrp_pc, add_pc, register, expected_value) in sites.items():
        storage_address = add_target(
            binary, add_pc, register, adrp_target(binary, adrp_pc, register)
        )
        literal = read_literal(binary, metadata, storage_address, segments)
        if literal["value"] != expected_value:
            raise ValueError(
                f"{name} string literal mismatch: "
                f"{literal['value']!r} != {expected_value!r}"
            )
        literals[name] = {
            "reference_instructions": [f"0x{adrp_pc:08X}", f"0x{add_pc:08X}"],
            **literal,
        }
    return literals


def decoded_bl_target(
    binary: bytes, segments: list[tuple[int, int, int, str]], pc: int
) -> int:
    offset = file_offset_for_va(segments, pc, 4)
    word = struct.unpack_from("<I", binary, offset)[0]
    if word & 0xFC000000 != 0x94000000:
        raise ValueError(f"{pc:#x} is not an ARM64 BL: {word:#010x}")
    return pc + (sign_extend(word & 0x03FFFFFF, 26) << 2)


def c_string_at_va(
    binary: bytes, segments: list[tuple[int, int, int, str]], address: int
) -> str:
    offset = file_offset_for_va(segments, address, 1)
    end = binary.find(b"\0", offset, min(len(binary), offset + 256))
    if end < 0:
        raise ValueError(f"No terminated C string at {address:#x}")
    return binary[offset:end].decode("ascii")


def analyze_worklock_bounds_error(
    binary: bytes, segments: list[tuple[int, int, int, str]]
) -> dict[str, object]:
    expected_calls = {
        0x00BAF924: 0x00A54BA4,
        0x00BAF928: 0x00A54B98,
        0x00A54BAC: 0x00A97C18,
        0x00A97C54: 0x00A98494,
    }
    calls = {
        f"0x{site:08X}": f"0x{decoded_bl_target(binary, segments, site):08X}"
        for site in expected_calls
    }
    expected_call_strings = {
        f"0x{site:08X}": f"0x{target:08X}"
        for site, target in expected_calls.items()
    }
    if calls != expected_call_strings:
        raise ValueError(f"Bounds-error raw ARM64 call chain differs: {calls}")

    namespace_address = add_target(
        binary, 0x00A97C44, 1, adrp_target(binary, 0x00A97C40, 1)
    )
    exception_name_address = add_target(
        binary, 0x00A97C4C, 2, adrp_target(binary, 0x00A97C48, 2)
    )
    namespace = c_string_at_va(binary, segments, namespace_address)
    exception_name = c_string_at_va(binary, segments, exception_name_address)
    if (namespace, exception_name) != ("System", "IndexOutOfRangeException"):
        raise ValueError(
            "Bounds-error exception type strings changed: "
            f"{namespace!r}.{exception_name!r}"
        )

    rea_records: dict[str, dict[str, object]] = {}
    for name, expected in BOUNDS_HELPER_EVIDENCE.items():
        start = int(expected["slice_start"])
        size = int(expected["slice_size"])
        offset = file_offset_for_va(segments, start, size)
        slice_hash = hashlib.sha256(binary[offset : offset + size]).hexdigest()
        if slice_hash != expected["slice_sha256"]:
            raise ValueError(f"{name} source slice hash mismatch: {slice_hash}")

        evidence_path = ROOT / str(expected["path"])
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        pseudocode = str(evidence.get("normalized_result", ""))
        if (
            evidence.get("evidence_id") != expected["evidence_id"]
            or evidence.get("operation") != "procedure_pseudo_code"
            or evidence.get("subject", {}).get("digest", {}).get("sha256")
            != expected["slice_sha256"]
            or evidence.get("parameters", {}).get("procedure")
            != expected["procedure"]
            or str(expected["required_pseudocode"]) not in pseudocode
        ):
            raise ValueError(f"{name} retained REA evidence does not match its pinned facts")
        rea_records[name] = {
            "path": expected["path"],
            "evidence_id": evidence["evidence_id"],
            "provider": evidence.get("provider", {}).get("name"),
            "provider_version": evidence.get("provider", {}).get("version"),
            "source_slice": {
                "start_va": f"0x{start:08X}",
                "size_bytes": size,
                "sha256": slice_hash,
            },
            "procedure": expected["procedure"],
            "required_pseudocode_fragment": expected["required_pseudocode"],
        }

    return {
        "raw_arm64_call_sites": calls,
        "literal_arguments": {
            "namespace": {
                "reference_instructions": ["0x00A97C40", "0x00A97C44"],
                "address": f"0x{namespace_address:08X}",
                "value": namespace,
            },
            "exception_type": {
                "reference_instructions": ["0x00A97C48", "0x00A97C4C"],
                "address": f"0x{exception_name_address:08X}",
                "value": exception_name,
            },
        },
        "rea_function_evidence": rea_records,
        "interpretation": (
            "The selected option value outside worklock[2] reaches a shared bounds "
            "helper. Hash-pinned helper pseudocode and raw ARM64 call targets trace "
            "the path through 0xA54BA4 and 0xA97C18 to 0xA98494, which receives the "
            "namespace System and type name IndexOutOfRangeException. This confirms "
            "the native exception-type construction/dispatch path statically; it does "
            "not establish whether the exception is caught, logged, or visible to the player."
        ),
        "limitation": (
            "The 0xA54BA4 slice ends with a Ghidra bad-instruction truncation warning. "
            "Treat that warning as an analysis boundary, not a runtime result; exact "
            "exception propagation and original-app UI behavior remain unobserved."
        ),
    }


def verify_ghidra_bundle(name: str, expected: dict[str, object]) -> dict[str, object]:
    path = ROOT / str(expected["path"])
    digest = sha256(path)
    if digest != expected["sha256"]:
        raise ValueError(f"{name} Ghidra bundle hash mismatch: {digest}")
    bundle = json.loads(path.read_text(encoding="utf-8"))
    record = next(
        (
            item
            for item in bundle.get("records", [])
            if item.get("operation") == "analyze_function"
            and item.get("evidence_id") == expected["evidence_id"]
        ),
        None,
    )
    if record is None or record.get("provider", {}).get("id") != "ghidra":
        raise ValueError(f"{name} Ghidra evidence record is missing")
    normalized = record.get("normalized_result", {})
    procedure = normalized.get("procedure", {})
    body = procedure.get("body", {})
    ranges = body.get("ranges", [])
    if (
        not body.get("available")
        or not body.get("contains_entry")
        or len(ranges) != 1
        or int(ranges[0].get("start", "0"), 16) != int(str(expected["entry"]), 16)
        or int(ranges[0].get("end", "0"), 16) != int(str(expected["end"]), 16)
        or body.get("total_bytes") != expected["length"]
        or not normalized.get("pseudocode")
    ):
        raise ValueError(f"{name} Ghidra function body coverage differs")
    result = {
        "path": expected["path"],
        "sha256": digest,
        "evidence_id": expected["evidence_id"],
        "provider": "Ghidra 12.1.4",
        "function_body": {
            "start": expected["entry"],
            "end_inclusive": expected["end"],
            "bytes": expected["length"],
        },
    }
    if name == "changeworktar":
        # Keep the recovered per-slot target-value meaning tied to the complete,
        # hash-pinned Ghidra body rather than inferring it from the key spelling.
        pseudocode = str(normalized["pseudocode"])
        required_flow = (
            "local_8c = param_3;",
            "puVar21 = (uint *)(lVar5 + 0x18);",
            "*puVar21 = param_2;",
            "uVar7 = func_0x00e00dc8(_DAT_01e71980,uVar7,_DAT_01e706c8,uVar8,0);",
            "uVar3 = func_0x00b2b388(lVar15,uVar7,0);",
            "puVar16 = (uint *)(lVar5 + 0x1c);",
            "*puVar16 = uVar3;",
            "if (*(uint *)(lVar5 + 0x18) <= *puVar16) goto LAB_00bb3284;",
        )
        missing = [fragment for fragment in required_flow if fragment not in pseudocode]
        if missing:
            raise ValueError(
                "changeworktar Ghidra value-flow evidence is incomplete: "
                + "; ".join(missing)
            )
        result["per_slot_selection_value_flow"] = {
            "method": "root.changeworktar(num, slotIndex)",
            "key_pattern": "work{num}tar{slotIndex}",
            "read": "The function builds the per-slot key and reads its integer from the native integer dictionary.",
            "use": "The retrieved integer is retained separately from num and slotIndex, then bounds-checked and used as a target-data index.",
            "meaning": "The stored integer is the selected target option value; the roster-slot index only chooses which work{num}tar{slotIndex} field to read.",
            "evidence": "Hash-pinned complete Ghidra pseudocode: function parameters are kept in distinct local fields; the work/tar key is built from the category and slot arguments; dictionary return is stored in a separate value field and used in target-table indexing.",
            "confidence": "observed static data flow",
        }
    if name == "worklock":
        pseudocode = str(normalized["pseudocode"])
        required_flow = (
            "local_58 = param_3;",
            "local_54 = param_2;",
            "local_5c = func_0x00b2b388(lVar3,uVar4,0);",
            "if (local_54 == 2) {",
            "if (iVar1 < 0) {\n                  return 3;",
            "if (local_5c < *(uint *)(lVar3 + 0x18)) {",
            "if (*(int *)(local_50 + 0xd8) < *(int *)(lVar3 + (long)(int)local_5c * 4 + 0x20)",
            "return 2;",
        )
        missing = [fragment for fragment in required_flow if fragment not in pseudocode]
        if missing:
            raise ValueError(
                "worklock Ghidra gate evidence is incomplete: " + "; ".join(missing)
            )
        result["target_gate_value_flow"] = {
            "method": "root.worklock(num, slotIndex)",
            "selected_option_key": "work{num}tar{slotIndex}",
            "selected_option_value": "The integer read from the per-slot key indexes dns.worklock[num].",
            "category_2_result_codes": {
                "3": "The per-target assigned-person integer is negative.",
                "2": "The resolved person's realm value is below dns.worklock[2][selectedOptionValue].",
                "0": "The assigned person exists and meets the selected target's realm threshold.",
            },
            "evidence": "Hash-pinned Ghidra pseudocode stores num and slotIndex separately, reads the per-slot selection integer, bounds-checks it against the selected worklock row, then compares the resolved person's realm field with that indexed threshold.",
            "limitations": "The exact runtime result for a missing person record and the bounds-failure side effects are not established by this static path.",
            "confidence": "observed static data flow",
        }
    if name == "changeworktar":
        pseudocode = str(normalized["pseudocode"])
        category_2_branch = pseudocode.find("if (iVar4 == 2) {")
        category_3_branch = pseudocode.find("else if (iVar4 == 3) {", category_2_branch)
        category_2_ui_route = pseudocode.find("goto LAB_00bb0d00;", category_2_branch)
        shared_route = pseudocode.find("LAB_00bb0d00:")
        shared_to_gate = pseudocode.find("goto LAB_00bb0d48;", shared_route)
        worklock_route = pseudocode.find("LAB_00bb0d48:")
        worklock_call = pseudocode.find(
            "iVar4 = func_0x00baf4ec(param_1,*puVar21,local_8c);", worklock_route
        )
        if not (
            category_2_branch >= 0
            and category_3_branch > category_2_branch
            and category_2_ui_route > category_2_branch
            and shared_route > category_2_ui_route
            and shared_to_gate > shared_route
            and worklock_route >= 0
            and worklock_call > worklock_route
        ):
            raise ValueError(
                "changeworktar category-2 shared worklock route is incomplete"
            )
        result["category_2_worklock_route"] = {
            "category": 2,
            "worklock_call_site": "0x00BB0D8C",
            "arguments": "root.worklock(instance, category, slotIndex); selectedOptionValue is read by worklock from work{category}tar{slotIndex}.",
            "control_flow": "The category-2 target-label path enters LAB_00bb0d00 and, when the shared UI object is present, funnels through LAB_00bb0d48 to the first root.worklock call.",
            "option_8": "For category 2, worklock reads the selected option value and compares it with the eight-entry dns.worklock[2] row. Value 8 fails the row-length guard and reaches the shared native bounds helper; see worklock_bounds_error_path for the statically traced exception-type path. The player-visible result remains unobserved.",
            "evidence": "Hash-pinned complete changeworktar/worklock Ghidra bodies and Cpp2IL ISIL sequence, plus raw ARM64 validation of the shared bounds-helper and exception-type path.",
            "confidence": "static control flow confirmed; runtime error-path effect unresolved",
        }
    return result


def main() -> None:
    unity_hash = sha256(UNITY)
    if unity_hash != EXPECTED_UNITY_SHA256:
        raise ValueError("UnityFramework digest differs from the pinned app binary")
    metadata_hash = sha256(METADATA)
    if metadata_hash != EXPECTED_METADATA_SHA256:
        raise ValueError(f"IL2CPP metadata hash mismatch: {metadata_hash}")
    isil_hash = sha256(ISIL_PATH)
    if isil_hash != EXPECTED_ISIL_SHA256:
        raise ValueError(f"Cpp2IL root ISIL hash mismatch: {isil_hash}")
    callback_isil_hash = sha256(CALLBACK_ISIL_PATH)
    if callback_isil_hash != EXPECTED_CALLBACK_ISIL_SHA256:
        raise ValueError(f"Cpp2IL callback ISIL hash mismatch: {callback_isil_hash}")
    target_selector_callback_hash = sha256(TARGET_SELECTOR_CALLBACK_ISIL_PATH)
    if target_selector_callback_hash != EXPECTED_TARGET_SELECTOR_CALLBACK_ISIL_SHA256:
        raise ValueError(
            "Cpp2IL target-selector callback ISIL hash mismatch: "
            f"{target_selector_callback_hash}"
        )
    localization_hash = sha256(LOCALIZATION_PATH)
    if localization_hash != EXPECTED_LOCALIZATION_SHA256:
        raise ValueError(f"Localization extraction hash mismatch: {localization_hash}")

    text = ISIL_PATH.read_text(encoding="utf-8")
    callback_text = CALLBACK_ISIL_PATH.read_text(encoding="utf-8")
    target_selector_callback_text = TARGET_SELECTOR_CALLBACK_ISIL_PATH.read_text(encoding="utf-8")
    listings = {
        "root": text,
        "callback": callback_text,
        "target_selector_callback": target_selector_callback_text,
    }
    isil_calls: dict[int, int] = {}
    for name, spec in CALL_SITES.items():
        listing = listings[str(spec.get("listing", "root"))]
        body = method_body(listing, str(spec["signature"]))
        calls = {
            int(site, 16): int(target, 16)
            for site, target in CALL_PATTERN.findall(body)
        }
        for site, target in spec["calls"].items():
            if calls.get(site) != target:
                raise ValueError(
                    f"{name} call mismatch at {site:#x}: "
                    f"{calls.get(site)!r} != {target:#x}"
                )
            isil_calls[site] = target

    for name, expected in EXPECTED_INSTRUCTIONS.items():
        listing = callback_text if name == "showwork_add_callback" else text
        signature = str(CALL_SITES[name]["signature"])
        verify_instructions(listing, signature, expected)

    verify_instructions(
        target_selector_callback_text,
        "System.Void <showworktar>b__1()",
        {
            0x00BEF678: "SUB X2, X0, 0x1",
            0x00BEF688: "BL 0xB3C924",
            0x00BEF6E0: "CMP X0, 0x0",
            0x00BEF6E4: "B.GT 0xBEF778",
            0x00BEF738: "MOVZ X3, 0x0",
            0x00BEF73C: "BL 0xB3C924",
        },
    )
    verify_instructions(
        target_selector_callback_text,
        "System.Void <showworktar>b__2()",
        {
            0x00BEF878: "BL 0xB3C924",
            0x00BEF87C: "LDR W8, [X19 + 0x18]",
            0x00BEF880: "CMP W8, 0x5",
            0x00BEF884: "MOVZ W8, 0x7",
            0x00BEF888: "MOVZ W9, 0xA",
            0x00BEF88C: "CSEL X20, X9, X8, EQ",
            0x00BEF8E4: "CMP X0, X20",
            0x00BEF8E8: "B.LT 0xBEF97C",
            0x00BEF938: "MOV X2, X20",
            0x00BEF940: "BL 0xB3C924",
        },
    )

    verify_isil_sequence(
        text,
        str(CALL_SITES["changeworktar"]["signature"]),
        (
            "461 Move W1, [X27]",
            "462 Move W2, [X31+68]",
            "463 Move X0, [X31+16]",
            "464 Call root.worklock, X0, X1, X2",
        ),
    )

    localization = json.loads(LOCALIZATION_PATH.read_text(encoding="utf-8"))
    expected_w2_targets = [
        "百森秘境", "幻狐秘境", "飛沙秘境", "海蜃秘境",
        "空隱秘境", "火獄秘境", "惑心秘境", "墮仙秘境", "鎖妖塔",
    ]
    localized_w2_options = [
        {"option_value": index, "localization_key": f"work2tar{index}", "name": name}
        for index, name in enumerate(expected_w2_targets)
    ]
    for target in localized_w2_options:
        if localization.get(target["localization_key"]) != target["name"]:
            raise ValueError(
                f"Unexpected {target['localization_key']} localization: "
                f"{localization.get(target['localization_key'])!r} != {target['name']!r}"
            )

    static_data = json.loads(STATIC_DATA_PATH.read_text(encoding="utf-8"))
    catalog_data = json.loads(SECRET_REALM_CATALOG_PATH.read_text(encoding="utf-8"))
    static_worklock_rows = static_data["nested_tables"]["worklock"]["rows"]
    worklock_row_2 = next(row for row in static_worklock_rows if row["slot"] == 2)
    if worklock_row_2["values"] != list(range(8)) or worklock_row_2["native_array_length"] != 8:
        raise ValueError(f"Unexpected worklock[2] target domain: {worklock_row_2}")
    ordinary_target_data = {
        "worklock[2]": len(worklock_row_2["values"]),
        "worktime[2]": len(static_data["nested_tables"]["worktime"]["rows"][2]["values"]),
        "work2atk": len(catalog_data["static_evidence"]["recovered_tables"]["fields"]["work2atk"]["values"]),
        "work2reward": len(static_data["nested_tables"]["work2reward"]["rows"]),
    }
    if ordinary_target_data != {"worklock[2]": 8, "worktime[2]": 8, "work2atk": 8, "work2reward": 8}:
        raise ValueError(f"Unexpected ordinary work2 data domain: {ordinary_target_data}")

    bundle_evidence = {
        name: verify_ghidra_bundle(name, spec)
        for name, spec in GHIDRA_BUNDLES.items()
    }
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    segments = macho_segments(binary)
    category_immediates = {
        f"0x{site:08X}": decode_movz_w(binary, segments, site, 1)
        for site in (0x00BA5C48, 0x00BA5C54, 0x00BA5C60, 0x00BA5C6C, 0x00BA5C78)
    }
    if list(category_immediates.values()) != [2, 3, 4, 5, 6]:
        raise ValueError(f"Unexpected showcrect1 work categories: {category_immediates}")
    count_key_literals = resolve_literal_sites(binary, metadata, segments, COUNT_KEY_LITERAL_SITES)
    target_key_literals = resolve_literal_sites(binary, metadata, segments, TARGET_KEY_LITERAL_SITES)
    raw_calls = {
        f"0x{site:08X}": f"0x{decoded_bl_target(binary, segments, site):08X}"
        for site in isil_calls
    }
    expected_raw_calls = {
        f"0x{site:08X}": f"0x{target:08X}" for site, target in isil_calls.items()
    }
    if raw_calls != expected_raw_calls:
        raise ValueError(f"Raw ARM64 BL targets differ from the pinned listing: {raw_calls}")
    bounds_error_evidence = analyze_worklock_bounds_error(binary, segments)

    evidence = {
        "target": {
            "bundle_id": "com.hydrozoa.bac",
            "version": "1.368",
            "build": "4",
            "unity_framework_sha256": EXPECTED_UNITY_SHA256,
        },
        "inputs": {
            "unity_framework": {
                "path": str(UNITY),
                "sha256": unity_hash,
            },
            "global_metadata": {
                "path": str(METADATA),
                "sha256": metadata_hash,
            },
            "cpp2il_listing": {
                "path": str(ISIL_PATH.relative_to(ROOT)),
                "sha256": isil_hash,
            },
            "cpp2il_count_callback_listing": {
                "path": str(CALLBACK_ISIL_PATH.relative_to(ROOT)),
                "sha256": callback_isil_hash,
            },
            "cpp2il_target_selector_callback_listing": {
                "path": str(TARGET_SELECTOR_CALLBACK_ISIL_PATH.relative_to(ROOT)),
                "sha256": target_selector_callback_hash,
            },
            "localization_extraction": {
                "path": str(LOCALIZATION_PATH.relative_to(ROOT)),
                "sha256": localization_hash,
                "entry": {"key": "work2tar8", "value": "鎖妖塔", "scope": "localized target option 8"},
                "work2_target_options": localized_w2_options,
            },
        },
        "native_target_value_control": {
            "method": "root.<showworktar>b__1/b__2()",
            "listing": {
                "path": str(TARGET_SELECTOR_CALLBACK_ISIL_PATH.relative_to(ROOT)),
                "sha256": target_selector_callback_hash,
            },
            "decrement_callback": {
                "method": "root.<showworktar>b__1()",
                "behavior": "Decrements the saved per-slot target value; values at or below zero are rewritten to zero before changeworktar refreshes the slot.",
                "instruction_sites": ["0x00BEF678", "0x00BEF6E0", "0x00BEF6E4", "0x00BEF73C", "0x00BEF79C"],
            },
            "increment_callback": {
                "method": "root.<showworktar>b__2()",
                "behavior": "Increments the saved per-slot value, chooses maximum 10 for category 5 and 7 for every other category, then clamps values at or above that maximum before calling changeworktar.",
                "instruction_sites": ["0x00BEF878", "0x00BEF880", "0x00BEF884", "0x00BEF888", "0x00BEF88C", "0x00BEF8E4", "0x00BEF8E8", "0x00BEF938", "0x00BEF940"],
            },
            "selection_bounds_by_category": {
                "2": [0, 7],
                "3": [0, 7],
                "4": [0, 7],
                "5": [0, 10],
                "6": [0, 7],
            },
            "category_2_conclusion": "The ordinary native W2 target selector cannot set value 8; work2tar8 is a localization string but category 2's callback clamps to 0–7. An imported W2 slot already containing 8 still reaches the separately confirmed out-of-range worklock path when rendered.",
            "confidence": "Hash-pinned Cpp2IL ISIL callback instructions; callback ordering writes the clamped value before calling root.changeworktar.",
        },
        "target_8_route": {
            "status": "CONDITIONALLY_CONFIRMED",
            "condition": {
                "category_num": 2,
                "count_before_increment": 8,
                "count_after_increment": 9,
                "target_slot_index_opened": 8,
                "count_key_pattern": "work{num}1lv",
                "slot_selection_key_pattern": "work{num}tar{slot_index}",
                "resolved_slot_selection_key": "work2tar8",
                "stored_target_value": "not established by this route",
            },
            "steps": [
                {
                    "method": "root.showcrect1",
                    "evidence": "Five direct calls invoke root.showwork with category num 2, 3, 4, 5, and 6.",
                    "call_sites": [f"0x{site:08X}" for site in CALL_SITES["showcrect1"]["calls"]],
                    "category_immediates_raw_arm64": category_immediates,
                },
                {
                    "method": "root.showwork",
                    "evidence": "Builds and reads work{num}1lv; its loop passes indices 0 through count-1 to root.showworktar.",
                    "count_key_literals": count_key_literals,
                    "loop_call_site": "0x00BA8DC0",
                    "loop_call_target": "root.showworktar",
                },
                {
                    "method": "root.<showwork>b__4",
                    "evidence": "The plus callback increments work{num}1lv, disables the plus control when the new value is at least 9, then calls root.showworktar(num, count-1).",
                    "increment_call_site": "0x00BEEF10",
                    "plus_control_threshold_instruction": "0x00BEEF54",
                    "target_call_site": "0x00BEF138",
                },
                {
                    "method": "root.showworktar",
                    "evidence": "Builds and reads the per-slot work{num}tar{slot_index} key, then calls root.changeworktar with the category and slot index. The handler reads the slot's stored option value separately; see ghidra_function_evidence.changeworktar.per_slot_selection_value_flow.",
                    "target_key_literals": target_key_literals,
                    "dictionary_read_call_site": "0x00BAE0B8",
                    "handler_call_site": "0x00BAE0C8",
                },
                {
                    "method": "root.changeworktar",
                    "evidence": bundle_evidence["changeworktar"]["category_2_worklock_route"]["control_flow"],
                    "worklock_call_site": "0x00BB0D8C",
                    "worklock_call_target": "root.worklock",
                    "option_8_path": bundle_evidence["changeworktar"]["category_2_worklock_route"]["option_8"],
                },
            ],
            "conditional_result": "When category 2 has count 8 before the plus callback, it writes count 9 and opens roster slot 8 by constructing the per-slot key work2tar8 before entering root.changeworktar. The key's localized-name collision does not prove that slot 8 selects target option 8. If the separately stored selected option value is 8, category 2 enters worklock, fails the eight-entry worklock[2] row-length guard, and follows a statically traced System.IndexOutOfRangeException helper path; whether the player sees a message, log, or termination remains unobserved.",
            "limit_note": "The callback disables its plus control at count >= 9; the evidence does not establish a hard clamp against other state changes.",
            "gameplay_scope": "This proves the conditional key-construction and shared category-2 worklock route and identifies the exception type supplied by the bounds helper. Exception handling/visibility, Lock Tower eligibility, combat, progress, and rewards remain unobserved.",
        },
        "verified_call_graph": {
            "authority": "hash-pinned Cpp2IL ISIL plus raw ARM64 BL/MOVZ decoding and IL2CPP v31 string-literal resolution",
            "relationships": [
                {
                    "caller": "root.showcrect1",
                    "call_sites": [f"0x{site:08X}" for site in CALL_SITES["showcrect1"]["calls"]],
                    "callee": "root.showwork",
                    "arguments": "Raw ARM64 MOVZ instructions pass category values 2 through 6.",
                },
                {
                    "caller": "root.showwork",
                    "call_site": "0x00BA8DC0",
                    "callee": "root.showworktar",
                    "arguments": "The loop index starts at zero and advances until it reaches the work{num}1lv count.",
                },
                {
                    "caller": "root.<showwork>b__4",
                    "call_site": "0x00BEEF10",
                    "callee": "mydicint.set_Item",
                    "arguments": "Writes the incremented work{num}1lv count.",
                },
                {
                    "caller": "root.<showwork>b__4",
                    "call_site": "0x00BEF138",
                    "callee": "root.showworktar",
                    "arguments": "Passes num and the updated count minus one.",
                },
                {
                    "caller": "root.setjob",
                    "call_site": "0x00B9E704",
                    "callee": "root.showworktarboss",
                },
                {
                    "caller": "root.showworktar",
                    "call_site": "0x00BADD1C",
                    "callee": "root.showworktarboss",
                },
                {
                    "caller": "root.showworktar",
                    "call_site": "0x00BAE0C8",
                    "callee": "root.changeworktar",
                },
                {
                    "caller": "root.showworktarboss",
                    "call_site": "0x00B9F37C",
                    "callee": "root.changeworktar",
                    "arguments": "The caller restores the original num and tar values into W1 and W2.",
                },
            ],
            "handler_direct_calls": {
                name: [
                    {"site": f"0x{site:08X}", "target": f"0x{target:08X}"}
                    for site, target in spec["calls"].items()
                ]
                for name, spec in {
                    "worklock": {
                        "calls": {
                            site: target
                            for site, target in CALL_SITES["changeworktar"]["calls"].items()
                            if target == 0x00BAF4EC
                        }
                    },
                    "retarspeed": {
                        "calls": {
                            site: target
                            for site, target in CALL_SITES["changeworktar"]["calls"].items()
                            if target == 0x00BAFACC
                        }
                    },
                    "retaratk": {
                        "calls": {
                            site: target
                            for site, target in CALL_SITES["changeworktar"]["calls"].items()
                            if target == 0x00BAF1A0
                        }
                    },
                    "rereward": {
                        "calls": {
                            site: target
                            for site, target in CALL_SITES["changeworktar"]["calls"].items()
                            if target == 0x00BB3400
                        }
                    },
                }.items()
            },
            "raw_arm64_call_targets": raw_calls,
            "raw_arm64_category_arguments": category_immediates,
            "interpretation": (
                "For category 2, the native plus callback conditionally maps a prior "
                "count of 8 to roster slot 8. showworktar constructs and reads the "
                "per-slot work2tar8 key, then calls changeworktar(2, 8). A same-named "
                "localization entry is the option label 鎖妖塔; the route does not "
                "establish that slot 8 currently selects that option."
            ),
        },
        "verified_key_literals": {
            "count_key_components": count_key_literals,
            "target_key_components": target_key_literals,
        },
        "localized_w2_target_options": {
            "entries": localized_w2_options,
            "mapping_basis": (
                "The hash-pinned localization extraction supplies nine category-2 "
                "option labels under work2tar0..8. Separately, root.showwork calls "
                "showworktar with a roster-slot index, and changeworktar reads the "
                "corresponding work{num}tar{slot_index} integer as a separate target "
                "option value."
            ),
            "scope_limit": (
                "The localized strings work2tar0..8 and per-slot value semantics are "
                "established. The native target-value callback clamps category 2 to "
                "0..7, so localized index 8 is not reachable through that selector. "
                "The player's visible handling of imported value 8 and Lock Tower "
                "eligibility, progression, combat, and settlement remain unresolved."
            ),
        },
        "ghidra_function_evidence": bundle_evidence,
        "worklock_target_gate": {
            "source": "ghidra_function_evidence.worklock.target_gate_value_flow",
            "worklock_row_2_values": worklock_row_2["values"],
            "ordinary_work2_table_lengths": ordinary_target_data,
            "option_8": {
                "has_worklock_threshold": False,
                "bounds_path": "root.worklock checks selectedOptionValue < row length; option value 8 is outside the eight-entry row.",
                "native_error_path": "Statically passes through the shared helper chain and supplies System.IndexOutOfRangeException as the exception type.",
                "runtime_effect": "player-visible propagation, handling, or logging is not observed; no Lock Tower eligibility or failure behavior is inferred",
            },
        },
        "worklock_bounds_error_path": bounds_error_evidence,
        "scope": {
            "confirmed": [
                "The localization extraction contains strings under work2tar0..8, including work2tar8 = 鎖妖塔; the category-2 native target-value callback clamps the selectable value at 7.",
                "The root.showworktar decrement callback clamps saved target values below zero to 0 before refreshing the slot.",
                "The root.showworktar increment callback uses maximum 10 for category 5 and 7 for other categories; it writes the clamped value before calling root.changeworktar.",
                "The root.showworktar save key uses the roster-slot index; the slot key's stored selection is a separate integer value.",
                "The hash-pinned changeworktar body reads the per-slot integer and uses it as a target-data index; it is distinct from the roster-slot index.",
                "root.showcrect1 directly opens work categories 2 through 6 via root.showwork.",
                "root.showwork reads work{num}1lv and loops over indices below that count.",
                "The root.showwork plus callback increments work{num}1lv, disables its plus control at 9, then calls showworktar(num, count-1).",
                "For category 2, the native target selector reaches only values 0–7. A value 8 can enter the previously traced worklock bounds path only when it is already present in saved state or otherwise supplied outside the picker.",
                "Given category 2's pre-increment count of 8, the callback opens roster slot 8, whose per-slot key is work2tar8; this does not establish the selected option value.",
                "root.setjob and root.showworktar both call root.showworktarboss.",
                "root.showworktar and root.showworktarboss both call root.changeworktar.",
                "The category-2 target-label path funnels through root.worklock; selected option value 8 fails the eight-entry worklock[2] guard and the shared native helper path supplies the System.IndexOutOfRangeException type.",
                "The changeworktar category-2 path uses the generic worklock gate rather than a dedicated option-8 gate.",
                "The complete handler also has other branch-dependent worklock/retarspeed calls, a retaratk call, and rereward display-refresh calls.",
            ],
            "unresolved": [
                "Whether the IndexOutOfRangeException path is caught, logged, or shown to the player when worklock[2] option value 8 reaches it.",
                "Lock Tower eligibility, combat, progress, and reward settlement.",
                "Controlled original-app input/output parity.",
            ],
            "confidence": "The category/count route, selector callback clamp, per-slot key/call path, and worklock bounds helper chain are hash-pinned and instruction checked. The actual player-visible exception handling, current saved values, and Lock Tower eligibility/branch behavior remain unresolved.",
        },
        "verification": {
            "status": "PASS",
            "method": "npm run analyze:work-target-handler",
            "unityframework_sha256": EXPECTED_UNITY_SHA256,
            "global_metadata_sha256": metadata_hash,
            "listing_sha256": isil_hash,
            "callback_listing_sha256": callback_isil_hash,
            "target_selector_callback_listing_sha256": target_selector_callback_hash,
            "localization_sha256": localization_hash,
            "localized_w2_option_count": len(localized_w2_options),
            "verified_call_sites": len(isil_calls),
            "raw_arm64_targets_verified": True,
            "worklock_bounds_error_helper_verified": True,
            "native_target_option_bounds_verified": True,
            "bounds_error_ghidra_evidence_ids": {
                name: record["evidence_id"]
                for name, record in bounds_error_evidence["rea_function_evidence"].items()
            },
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        },
    }
    EVIDENCE_PATH.write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if OLD_EVIDENCE_PATH.exists():
        OLD_EVIDENCE_PATH.unlink()
    print(
        "verified work2 localized strings 0-8 and native selector clamp 0-7; "
        "a saved option value 8 reaches the statically traced System.IndexOutOfRangeException helper path because worklock[2] covers 0-7; player-visible handling and Lock Tower mechanics remain unresolved"
    )


if __name__ == "__main__":
    main()
