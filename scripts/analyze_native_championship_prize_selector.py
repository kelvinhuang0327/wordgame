#!/usr/bin/env python3
"""Pin the native sect-championship prize-picker facts used by the prototype."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FRAMEWORK = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
ROOT_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt"
PRIZE_ROW_CLOSURE_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass254_1.txt"
ROOT_TYPE = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs"
RESOURCES = ROOT / "research/private/samples/resources.assets-40-af.json"
EQUIPMENT_TYPE = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
DNS_TYPE = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
DICTIONARY_ENUMERATOR_ISIL = ROOT / ".research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2_NestedType_Enumerator.txt"
DICTIONARY_TYPE = ROOT / ".research-cache/cpp2il-output/DiffableCs/mscorlib/System/Collections/Generic/Dictionary`2.cs"
REPORT = ROOT / "research/evidence/native-championship-prize-selector-analysis.json"

EXPECTED = {
    "unity_framework": "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "prize_row_closure_isil": "a9c98a5361488f1fcf94112982a9a798f0ea98737ac96b0014ef17a36fbfca1e",
    "root_type": "99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15",
    "localized_resources": "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad",
    "equipment_type": "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530",
    "dns_type": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
    "dictionary_enumerator_isil": "0e88b69c280e737109877723d950c86c74a7bbdba79bf48b17425218bd6234f2",
    "dictionary_type": "e85902dfde5902ad5ad1ddf314d93f3bae3763d0cd326831f800cf7d6384eca7",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def method_body(lines: list[str], signature: str) -> list[str]:
    start = next((i for i, line in enumerate(lines) if line.startswith("Method: ") and signature in line), None)
    if start is None:
        raise ValueError(f"method not found: {signature}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    return lines[start:end]


def instruction_at(lines: list[str], address: str) -> str:
    prefix = f"\t{address} "
    line = next((line for line in lines if line.startswith(prefix)), None)
    if line is None:
        raise ValueError(f"instruction not found: {address}")
    return line[len(prefix):].strip()


def main() -> None:
    sources = {
        "unity_framework": FRAMEWORK,
        "root_isil": ROOT_ISIL,
        "prize_row_closure_isil": PRIZE_ROW_CLOSURE_ISIL,
        "root_type": ROOT_TYPE,
        "localized_resources": RESOURCES,
        "equipment_type": EQUIPMENT_TYPE,
        "dns_type": DNS_TYPE,
        "dictionary_enumerator_isil": DICTIONARY_ENUMERATOR_ISIL,
        "dictionary_type": DICTIONARY_TYPE,
    }
    observed_hashes = {name: sha256(path) for name, path in sources.items()}
    mismatches = {name: {"expected": EXPECTED[name], "observed": digest}
                  for name, digest in observed_hashes.items() if digest != EXPECTED[name]}
    if mismatches:
        raise ValueError(f"source digest mismatch: {mismatches}")

    isil_lines = ROOT_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    showchampion = method_body(isil_lines, "showchampion()")
    show10equip = method_body(isil_lines, "show10equip(System.Int32 type0)")
    disequiplist = method_body(isil_lines, "disequiplist(System.Int32 p0n, System.Int32 type, System.Int32 num)")
    row_closure_lines = PRIZE_ROW_CLOSURE_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    row_detail_callback = method_body(row_closure_lines, "<show10equip>b__2()")
    setequipbts = method_body(isil_lines, "setequipbts(")
    accept_callback = method_body(isil_lines, "<showchampion>b__147_3()")
    cancel_callback = method_body(isil_lines, "<showchampion>b__147_4()")

    selector_line = next((i for i, line in enumerate(showchampion) if "Call root.setequipbts" in line), None)
    if selector_line is None:
        raise ValueError("showchampion no longer calls root.setequipbts")
    selector_context = showchampion[max(0, selector_line - 5):selector_line + 1]
    if not any("Move W3, 3" in line for line in selector_context):
        raise ValueError("showchampion selector call no longer passes type=3")
    if not any("Not TEMP" in line for line in selector_context):
        raise ValueError("showchampion selector call no longer forms p0n=-1")
    if not any("Call root.show10equip" in line for line in setequipbts):
        raise ValueError("setequipbts no longer delegates item rendering to show10equip")

    champion_asm = showchampion[:next(i for i, line in enumerate(showchampion) if line.strip() == "ISIL:")]
    category_reads = {
        "0": ("0x00B7EB8C", "LDR X0, [X8 + 0x20]"),
        "1": ("0x00B7EBE8", "LDR X0, [X8 + 0x28]"),
        "2": ("0x00B7EC3C", "LDR X0, [X8 + 0x30]"),
        "3": ("0x00B7EC90", "LDR X0, [X8 + 0x38]"),
        "4": ("0x00B7ECE4", "LDR X0, [X8 + 0x40]"),
    }
    if any(instruction_at(champion_asm, address) != instruction
           for address, instruction in category_reads.values()):
        raise ValueError("showchampion no longer reads all five dns.equips category slots")
    candidate_indexing = {
        "counter_initialization": ("0x00B7ED40", "MOVZ W25, 0x0"),
        "dictionary_key_store": ("0x00B7EDD4", "STR W25, [X31 + 0x8]"),
        "dictionary_add": ("0x00B7EDE0", "BL 0xCC0444"),
        "counter_increment": ("0x00B7EDE4", "ADD W25, W25, 0x1"),
    }
    if any(instruction_at(champion_asm, address) != instruction
           for address, instruction in candidate_indexing.values()):
        raise ValueError("showchampion prize entries no longer use the pinned sequential-key path")
    root_type = ROOT_TYPE.read_text(encoding="utf-8", errors="replace")
    required_row_closure_fields = (
        "public equip e1; //Field offset: 0x10",
        "public int type; //Field offset: 0x18",
        "public int id; //Field offset: 0x1C",
    )
    if any(field not in root_type for field in required_row_closure_fields):
        raise ValueError("show10equip row-callback closure fields changed")
    row_identity_sites = {
        "row_equipment_reference_capture": ("0x00BBA488", "STR X1, [X26 + 0x10]!"),
        "load_equipment_native_id": ("0x00BBA49C", "LDR W2, [X8 + 0x10]"),
        "capture_native_id_for_row_callback": ("0x00BBA4A4", "STR W2, [X24 + 0x1C]!"),
    }
    for address, instruction in row_identity_sites.values():
        if instruction_at(show10equip, address) != instruction:
            raise ValueError(f"show10equip row identity instruction changed at {address}")
    row_callback_sites = {
        "pass_native_picker_page": ("0x00BF1630", "LDR W1, [X0 + 0x230]"),
        "pass_captured_type_and_equipment_id": ("0x00BF1634", "LDP W2, W3, [X19 + 0x18]"),
        "call_disequiplist": ("0x00BF1644", "B 0xB9C56C"),
    }
    for address, instruction in row_callback_sites.values():
        if instruction_at(row_detail_callback, address) != instruction:
            raise ValueError(f"show10equip row callback instruction changed at {address}")
    disequiplist_arguments = {
        "native_equipment_id": ("0x00B9C58C", "MOV X19, X3"),
        "category_type": ("0x00B9C590", "MOV X20, X2"),
        "picker_page": ("0x00B9C594", "MOV X21, X1"),
    }
    for address, instruction in disequiplist_arguments.values():
        if instruction_at(disequiplist, address) != instruction:
            raise ValueError(f"disequiplist callback argument mapping changed at {address}")
    eligibility_sites = {
        "owner_first_pass": {
            "owner_read": ("0x00B7ED88", "LDR W8, [X8 + 0x38]"),
            "minus_one_check": ("0x00B7ED8C", "ADDS W31, W8, 0x1"),
            "skip_other_owners": ("0x00B7ED90", "B.NE 0xB7ED5C"),
            "damage_read": ("0x00B7EDB0", "LDRB W8, [X8 + 0x40]"),
            "skip_damaged": ("0x00B7EDB4", "TBNZ X8, 0x0, 0xB7ED5C"),
        },
        "owner_second_pass": {
            "owner_read": ("0x00B7EE28", "LDR W8, [X8 + 0x38]"),
            "minus_one_check": ("0x00B7EE2C", "ADDS W31, W8, 0x1"),
            "skip_other_owners": ("0x00B7EE30", "B.NE 0xB7EDFC"),
            "damage_read": ("0x00B7EE50", "LDRB W8, [X8 + 0x40]"),
            "skip_damaged": ("0x00B7EE54", "TBNZ X8, 0x0, 0xB7EDFC"),
        },
    }
    for checks in eligibility_sites.values():
        for address, instruction in checks.values():
            if instruction_at(champion_asm, address) != instruction:
                raise ValueError(f"championship eligibility instruction changed at {address}")

    dictionary_lines = DICTIONARY_ENUMERATOR_ISIL.read_text(encoding="utf-8", errors="replace").splitlines()
    move_next = method_body(dictionary_lines, "MoveNext()")
    enumeration_sites = {
        "entry_array_address": ("0x00CD6758", "MADD X21, X26, X25, X21"),
        "entry_hash_code_read": ("0x00CD6770", "LDR W8, [X0]"),
        "skip_free_entry": ("0x00CD6774", "TBZ X8, 0x1F, 0xCD697C"),
        "index_bound_check": ("0x00CD67E8", "CMP W23, W24"),
        "index_bound_branch": ("0x00CD67EC", "B.CS 0xCD68C8"),
        "current_index_read": ("0x00CD6844", "LDRSW X25, [X0]"),
        "next_index_calculation": ("0x00CD6868", "ADD W27, W25, 0x1"),
        "next_index_store": ("0x00CD6888", "STR W27, [X0]"),
    }
    if any(instruction_at(move_next, address) != instruction
           for address, instruction in enumeration_sites.values()):
        raise ValueError("Dictionary<TKey,TValue>.Enumerator.MoveNext ordering anchors changed")
    dictionary_type = DICTIONARY_TYPE.read_text(encoding="utf-8", errors="replace")
    if "private Entry<TKey, TValue>[] _entries;" not in dictionary_type or "private int _count;" not in dictionary_type:
        raise ValueError("Dictionary backing entry array/count declaration changed")

    equipment_type = EQUIPMENT_TYPE.read_text(encoding="utf-8")
    dns_type = DNS_TYPE.read_text(encoding="utf-8")
    if "public int _owner; //Field offset: 0x38" not in equipment_type:
        raise ValueError("equip._owner no longer maps to native offset +0x38")
    if "public bool mar; //Field offset: 0x40" not in equipment_type:
        raise ValueError("equip.mar no longer maps to native offset +0x40")
    if "public static Dictionary<Int32, equip>[] equips; //Field offset: 0x48" not in dns_type:
        raise ValueError("dns.equips category-array declaration changed")
    if not any("Call MonoBehaviour.StartCoroutine" in line for line in accept_callback):
        raise ValueError("showchampion accept callback no longer starts enterchampion")
    if not any("Call root.cancelchampion" in line for line in cancel_callback):
        raise ValueError("showchampion cancel callback no longer reaches cancelchampion")

    resources = json.loads(RESOURCES.read_text(encoding="utf-8"))
    required_resources = {
        "championbt": "選擇大比獎品",
        "champion1": "舉辦",
        "champion2": "宗門大比中",
    }
    if any(resources.get(key) != value for key, value in required_resources.items()):
        raise ValueError("championship localization values changed")
    help_text = resources.get("help_champion", "")
    help_markers = ["大於3人", "有空缺位置", "可以作為獎品的法寶", "每十年", "法寶等級越高"]
    if any(marker not in help_text for marker in help_markers):
        raise ValueError("championship help text no longer contains the expected rule markers")

    report = {
        "status": "PASS_HASH_PINNED_NATIVE_CHAMPIONSHIP_PRIZE_PICKER_AND_ELIGIBILITY",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4", "architecture": "ARM64"},
        "sources": {
            name: {"path": str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path), "sha256": observed_hashes[name]}
            for name, path in sources.items()
        },
        "native_prize_picker": {
            "method": "root.showchampion",
            "entry_address": "0x00B7E70C",
            "selector": "root.setequipbts",
            "call_arguments": {"type": 3, "p0n": -1},
            "renderer": "root.setequipbts delegates into root.show10equip(type0)",
            "category_source": {
                "field": "dns.equips",
                "native_type": "Dictionary<int,equip>[]",
                "native_field_offset": "0x48",
                "categories_read": list(category_reads),
                "array_element_instruction_addresses": {
                    category: address for category, (address, _) in category_reads.items()
                },
            },
            "candidate_indexing": {
                "key_semantics": "Each eligible equip reference is inserted into the temporary prize dictionary with a zero-based sequential ordinal; the key is not the equip's native ID.",
                "native_instruction_sites": {
                    name: {"address": address, "instruction": instruction}
                    for name, (address, instruction) in candidate_indexing.items()
                },
                "order_limit": "The ordinal follows category slots 0 through 4, then each category Dictionary enumerator's ascending backing-entry index; free entries are skipped. The set of eligible entries is fixed by the native owner/damage checks. Row callback identity is separately pinned under rendered_row_identity; exact live Unity layout and scroll behavior remain unverified.",
                "enumeration_order": {
                    "category_order": [0, 1, 2, 3, 4],
                    "dictionary_order": "Ascending Dictionary backing entry-array index, skipping entries whose hashCode sign bit is set; no key sort is performed by MoveNext.",
                    "native_instruction_sites": {
                        name: {"address": address, "instruction": instruction}
                        for name, (address, instruction) in enumeration_sites.items()
                    },
                    "basis": "Hash-pinned ARM64 MoveNext address arithmetic, index increment/store and free-entry check, plus the Cpp2IL Dictionary entry-array/count declaration.",
                },
            },
            "rendered_row_identity": {
                "method": "root.show10equip(System.Int32 type0)",
                "closure_type": "root.<>c__DisplayClass254_1",
                "closure_fields": {
                    "equipment_reference": "e1 at +0x10",
                    "category_type": "type at +0x18",
                    "native_equipment_id": "id at +0x1C",
                },
                "native_id_capture": {
                    name: {"address": address, "instruction": instruction}
                    for name, (address, instruction) in row_identity_sites.items()
                },
                "detail_callback": {
                    "method": "root.<>c__DisplayClass254_1.<show10equip>b__2()",
                    "passes": "root.equiplistp0n, captured category type, and the captured equip.id to root.disequiplist; the captured value is the source equipment's native ID, not the temporary prize ordinal.",
                    "native_instruction_sites": {
                        name: {"address": address, "instruction": instruction}
                        for name, (address, instruction) in row_callback_sites.items()
                    },
                    "disequiplist_argument_registers": {
                        "native_equipment_id": "X3",
                        "category_type": "X2",
                        "picker_page": "X1",
                        "method_entry_sites": {
                            name: {"address": address, "instruction": instruction}
                            for name, (address, instruction) in disequiplist_arguments.items()
                        },
                    },
                },
                "prototype_mapping": "The prototype's championship row data-equipment uses item.id and its selection handler resolves that native ID; the pinned native row callback also carries equip.id.",
                "limits": ["This pins the equipment identity passed by a row callback. It does not establish Unity's rendered layout, scroll order under live mutation, or original-app click/selection behavior."],
            },
            "prize_eligibility": {
                "native_rule": "Across the five dns.equips category dictionaries, prize entries require equip._owner == -1 and equip.mar == false.",
                "owner_field_offset": "0x38",
                "damage_field": "mar",
                "damage_field_offset": "0x40",
                "native_instruction_sites": eligibility_sites,
                "confidence": "hash-pinned ARM64 instruction checks plus IL2CPP field declarations",
            },
            "accept_callback": "root.<showchampion>b__147_3 starts the enterchampion coroutine",
            "cancel_callback": "root.<showchampion>b__147_4 calls root.cancelchampion",
            "localized_resources": required_resources,
            "help_text": help_text,
            "help_gate": "The help says outsiders > 3, an inner-door vacancy, and a prize-eligible artifact; it also says the event is every ten years and higher artifact level may improve candidate quality.",
            "scene_gate_conflict": "The hash-pinned showcrect00 scene button gate uses waimen >= 3 and championtime <= 1. The help's wording '大於3人' is not silently normalized to that button condition.",
        },
        "prototype_mapping": {
            "entry_label": "championbt localized label",
            "candidate_source": "game.equipment records whose modeled owner is -1 and whose native mar damage flag is not true",
            "candidate_status": "native owner/damage eligibility, category 0–4 order, within-category backing-entry order, temporary zero-based ordinal key, and row callback identity via equip.id are mapped; original Unity layout, live scroll/display behavior, and interaction remain unresolved",
            "selection": "local dialog state only; does not transfer or consume the equipment",
            "acceptance": "selected candidate gates the local 舉辦 action; verified enterchampion state 4 -> showchampion1 reset remains applied",
            "not_modeled": ["inner-door vacancy check", "candidate generation", "admission choice", "prize transfer timing", "match schedule", "match result", "Unity RNG parity", "controlled original-app interaction"],
        },
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "report": str(REPORT.relative_to(ROOT)), "source_sha256": observed_hashes}, ensure_ascii=False))


if __name__ == "__main__":
    main()
