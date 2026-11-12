#!/usr/bin/env python3
"""Save the Cpp2IL method disassembly and the evidence-backed growth formula."""

import argparse
import hashlib
import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/建立门派.app/Wrapper/ProductName.app")
UNITY = APP / "Frameworks/UnityFramework.framework/UnityFramework"
METADATA = APP / "Data/Managed/Metadata/global-metadata.dat"
TOOL_SHA256 = "6670ddb93f28d4e7f329251d2597d2abbc6ba23e46382f7ca7b5e437ec93606a"
PERSON_LISTING_SHA256 = "e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be"
METHODS = {
    "System.Boolean canlvup()": "person.canlvup",
    "System.Int32 lvupl()": "person.lvupl",
    "System.Int32 lvup()": "person.lvup",
    "System.Void cday()": "person.cday",
    "System.Void getlvupsrate()": "person.getlvupsrate",
    "System.Void getatkmax()": "person.getatkmax",
}
PERSON_FIELDS = {
    "_exp": "0xD4",
    "_level_l": "0xD8",
    "_level_s": "0xE8",
    "partner": "0xA4",
    "_dan": "0x130",
    "_feel": "0x138",
    "_fu": "0x7C",
    "lvuptime": "0x168",
    "_guest": "0x158",
    "_lvupsrate": "0x110",
    "_atk": "0xEC",
    "atkmax": "0x11C",
    "born": "0x134",
    "onchange": "0x10",
    "_linggen": "0x80",
    "tags": "0xC0",
    "_effect0": "0xF8",
    "_effect1": "0x100",
    "_effect2": "0x108",
}
DNS_FIELDS = {
    "lvup": "0x210",
    "exp": "0x218",
    "parbuff": "0x1C8",
    "danbuff": "0x308",
    "root0": "0x28",
    "baseatk": "0x200",
    "lg_atkmax": "0x228",
}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def method_disassembly(source: Path, signature: str) -> tuple[str, list[str]]:
    lines = source.read_text(errors="replace").splitlines()
    starts = [i for i, line in enumerate(lines) if line == f"Method: {signature}"]
    if len(starts) != 1:
        raise ValueError(f"Expected one {signature}, found {len(starts)}")
    start = starts[0]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Method: ")), len(lines))
    section = lines[start:end]
    instruction_end = next((i for i, line in enumerate(section) if line == "ISIL:"), len(section))
    raw = section[:instruction_end]
    addresses = []
    for line in raw:
        match = re.match(r"\s*(0x[0-9A-Fa-f]+)\s", line)
        if match:
            addresses.append(match.group(1))
    if not addresses:
        raise ValueError(f"No native instructions found for {signature}")
    return "\n".join(raw), addresses


def output_fields(output: Path, filename: str, fields: dict[str, str]) -> dict[str, str]:
    path = output / "DiffableCs/Assembly-CSharp" / filename
    text = path.read_text(errors="replace")
    extracted = {}
    for name, offset in fields.items():
        pattern = rf"\b{re.escape(name)}\s*;\s*//Field offset: ({re.escape(offset)})"
        if re.search(pattern, text):
            extracted[name] = offset
        else:
            raise ValueError(f"Missing field {name} at {offset} in {path}")
    return extracted


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpp2il-output", type=Path, default=PROJECT / ".research-cache/cpp2il-isil")
    parser.add_argument("--declarations-output", type=Path, default=PROJECT / ".research-cache/cpp2il-output")
    args = parser.parse_args()

    person_file = args.cpp2il_output / "IsilDump/Assembly-CSharp/person.txt"
    person_listing_sha256 = digest(person_file)
    if person_listing_sha256 != PERSON_LISTING_SHA256:
        raise ValueError(f"Pinned person.txt SHA-256 changed: {person_listing_sha256}")
    disassembly = {}
    method_records = {}
    for signature, key in METHODS.items():
        raw, addresses = method_disassembly(person_file, signature)
        start_address = addresses[0]
        method_records[key] = {
            "signature": signature,
            "virtual_address": start_address,
            "file_offset": start_address,
            "instruction_count": len(addresses),
        }
        disassembly[key] = raw

    required_cday_tokens = (
        "0x00B41F3C BL 0xB44CA8",
    )
    required_rate_tokens = (
        "0x00B44F2C STR S8, [X19 + 0x110]",
        "0x00B44FBC FMOV S0, W8",
        "0x00B44FC8 STR W8, [X19 + 0x110]",
    )
    required_attack_tokens = (
        "0x00B4145C BL 0xB4485C",
        "0x00B448BC MOVZ W8, 0x1",
        "0x00B449A0 LDR W9, [X19 + 0xE8]",
        "0x00B449B0 STR W9, [X19 + 0xE8]",
        "0x00B44BEC STR W8, [X19 + 0x11C]",
        "0x00B44BFC MOVZ W8, 0xA",
        "0x00B44C58 MOVK W8, 0x3F660000",
        "0x00B44C7C STR W8, [X19 + 0x11C]",
        "0x00B44C28 STR W8, [X19 + 0xEC]",
        "0x00B4146C STRB W31, [X19 + 0x134]",
        "0x00B41474 STR W8, [X19 + 0xEC]",
        "0x00B4147C STRB W8, [X19 + 0x10]",
    )
    for token in required_cday_tokens:
        if token not in disassembly["person.cday"]:
            raise ValueError(f"Pinned person.cday callsite is missing: {token}")
    for token in required_rate_tokens:
        if token not in disassembly["person.getlvupsrate"]:
            raise ValueError(f"Pinned person.getlvupsrate cache write is missing: {token}")
    for token in required_attack_tokens:
        method = "person.cday" if token.startswith("0x00B414") else "person.getatkmax"
        if token not in disassembly[method]:
            raise ValueError(f"Pinned {method} attack cache instruction is missing: {token}")

    evidence_dir = PROJECT / "research/evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    static_data = json.loads((evidence_dir / "recovered-static-game-data.json").read_text())
    (evidence_dir / "person-growth-disassembly.txt").write_text(
        "Cpp2IL raw ARM64 disassembly; addresses are UnityFramework virtual addresses.\n"
        "The Mach-O __TEXT segment has vmaddr 0 and its __TEXT,il2cpp section file offset\n"
        "equals the section virtual address, so these target addresses also identify file offsets.\n\n"
        + "\n\n".join(disassembly.values())
        + "\n"
    )

    report = {
        "target": {
            "app_bundle_id": "com.hydrozoa.bac",
            "app_version": "1.368",
            "unity_version": "2022.3.62f3",
            "metadata_header_version": 31,
            "effective_metadata_version": "31.1",
            "unityframework_sha256": digest(UNITY),
            "metadata_sha256": digest(METADATA),
            "unityframework_size": UNITY.stat().st_size,
            "method_mapping": {
                "binary_registration_address": "0x1D1E460",
                "metadata_registration_address": "0x1D57C58",
                "assembly_csharp_methods_mapped": 1251,
                "all_methods_mapped": 52181,
            },
        },
        "tools": {
            "cpp2il_version": "2022.1.0-pre-release.21+58fc404ac503f4e512055cafc48c03088fc6e224",
            "cpp2il_official_asset_sha256": TOOL_SHA256,
            "cpp2il_output": "ISIL machine disassembly; its ARM64 handler reports some instructions as not implemented.",
            "ghidra_version": "12.1.4",
            "ghidra_import": "PASS: Mach-O imported as AARCH64:LE:64:AppleSilicon:swift; target methods disassembled.",
            "ghidra_decompiler": "UNAVAILABLE: release did not include Ghidra/Features/Decompiler/os/mac_arm_64/decompile on this host.",
        },
        "methods": method_records,
        "source_pins": {
            "person_listing": {
                "path": str(person_file.relative_to(PROJECT)),
                "sha256": person_listing_sha256,
            },
        },
        "field_offsets": {
            "person": output_fields(args.declarations_output, "person.cs", PERSON_FIELDS),
            "dns": output_fields(args.declarations_output, "dns.cs", DNS_FIELDS),
            "root": output_fields(args.declarations_output, "root.cs", {"rooteffect": "0xA0"}),
        },
        "confirmed_behavior": {
            "canlvup": "Returns true when person._exp >= dns.exp[person._level_l]. The threshold table is an int array converted to float for the comparison.",
            "rate_base": "Read from dns.lvup[person._level_l][min(person._level_s, 9)].",
            "rate_terms": [
                "Add person._feel.",
                "Add element 8 from each person._effect0, _effect1, and _effect2 array.",
                "Add person._dan * dns.danbuff.",
                "For non-guests, add root0.rooteffect[8].",
                "If person.partner resolves to a living person, add dns.parbuff.",
                "If tags contain 17 or 18, add 10; the Chinese localization independently labels both traits as permanently adding 10% breakthrough chance.",
                "Clamp the final rate to at most 100; no lower clamp appears in this method.",
            ],
            "cday_cache": {
                "caller": "person.cday at 0x00B41F3C calls person.getlvupsrate at 0x00B44CA8",
                "destination": "person._lvupsrate @ +0x110",
                "write_instruction": "0x00B44F2C STR S8, [X19 + 0x110]",
                "upper_clamp_write_instruction": "0x00B44FC8 STR W8, [X19 + 0x110]",
                "formula": "min(100, float32(dns.lvup[nativeLevelL][min(nativeLevelS,9)] + feel + effect0[8] + effect1[8] + effect2[8] + (guest ? 0 : root.rooteffect[8]) + dan*dns.danbuff + ((tag17 || tag18) ? 10 : 0) + (livingPartner ? dns.parbuff : 0)))",
                "native_float_accumulation_order": ["base", "feel", "effect0[8]", "effect1[8]", "effect2[8]", "non-guest root effect", "dan product", "tag bonus", "living-partner bonus"],
                "lower_clamp": "none",
                "confidence": "person.cday caller and _lvupsrate writes are anchored in the pinned Cpp2IL ARM64 listing; operand order is cross-checked against the raw instruction sequence",
            },
            "attack_cache": {
                "caller": "person.cday at 0x00B4145C calls person.getatkmax at 0x00B4485C",
                "maximum_destination": "person.atkmax @ +0x11C",
                "current_attack_destination": "person._atk @ +0xEC",
                "formula": "max(1, trunc_float32((baseatk[_level_l][_level_s] * (lg_atkmax[_linggen] + effect0[2] + effect1[2] + effect2[2] + direct tag points + (guest ? 0 : root.rooteffect[2])) / 100) + effect0[3] + effect1[3] + effect2[3] + (guest ? 0 : root.rooteffect[3])))",
                "direct_tag_terms": [
                    {"tag": 1, "percentage_points": 10},
                    {"tag": 6, "percentage_points": 100},
                    {"tag": "20 or 21", "percentage_points": 100, "branch": "tag 20 suppresses a second bonus from tag 21"}
                ],
                "post_formula_tag_branch": "If tags contain 10, convert the stored integer atkmax to float32, multiply by float32(0.9), truncate toward zero, and clamp to at least 1.",
                "current_attack_clamp": "getatkmax lowers _atk to atkmax and sets onchange when current _atk exceeds the recomputed maximum.",
                "cday_born_branch": {
                    "gate": "person.born @ +0x134 is true",
                    "writes": [
                        "clear born (+0x134)",
                        "copy atkmax (+0x11C) to _atk (+0xEC)",
                        "set onchange (+0x10)"
                    ],
                    "confidence": "All call and store anchors are pinned in person.txt; the formula and 0.9 branch are visible in getatkmax ARM64 ISIL."
                },
                "native_level_indices": "The source table lookup uses _level_l and _level_s, which can differ from the prototype display realm/layer fields for generated candidates.",
            },
            "lvup_outcomes": {
                "success": "The accepted rate path clears _dan (0x130), _feel (0x138), and _fu (0x7C), sets onchange (0x10), and clears lvuptime (0x168). The ordinary success return also clears _exp (0xD4); the high-realm ascension return preserves it.",
                "failure": "A rejected rate roll draws the failure sample and checks the death gate. Nonlethal failure and tag-12 survival rejoin the common tail: _level_l > 1 with _level_s >= 2 normalizes _level_s to 3; _level_l <= 1 with _level_s >= 8 normalizes it to 9. The tail clears _exp (0xD4), _feel (0x138), and _fu (0x7C), then sets onchange (0x10). It does not clear _dan or lvuptime. A non-guest lethal return calls dead(-1) and bypasses this tail.",
                "evidence_instructions": {
                    "success_dan_reset": "0x00B423A8 STR W31, [X19 + 0x130]",
                    "success_feel_reset": "0x00B423AC STR W31, [X19 + 0x138]",
                    "success_fu_reset": "0x00B423B0 STR W31, [X19 + 0x7C]",
                    "success_onchange": "0x00B423B8 STRB W8, [X19 + 0x10]",
                    "success_lvuptime_reset": "0x00B423CC STR W31, [X19 + 0x168]",
                    "ordinary_success_exp_reset": "0x00B44804 STR W31, [X19 + 0xD4]",
                    "failure_exp_reset": "0x00B43B58 STR W31, [X19 + 0xD4]",
                    "failure_feel_reset": "0x00B43B5C STR W31, [X19 + 0x138]",
                    "failure_fu_reset": "0x00B43B60 STR W31, [X19 + 0x7C]",
                    "failure_onchange": "0x00B43B68 STRB W8, [X19 + 0x10]",
                },
            },
            "confirmed_scalar_coefficients": {
                "dns.danbuff": static_data["static_scalars"]["danbuff"]["value"],
                "dns.parbuff": static_data["static_scalars"]["parbuff"]["value"],
            },
        },
        "recovered_static_tables": {
            "evidence": "recovered-static-game-data.json",
            "exp": static_data["exp_thresholds"],
            "lvup": static_data["breakthrough_rates"],
            "dns.danbuff": static_data["static_scalars"]["danbuff"]["value"],
            "dns.parbuff": static_data["static_scalars"]["parbuff"]["value"],
        },
        "not_yet_recovered": [
            "No repeatable input/output observation from the original app is available because its window cannot be attached on this host.",
            "The full level-transition, failure-cost, and combat-stat side effects of person.lvup are not fully mapped; those prototype effects remain reconstruction choices.",
        ],
    }
    (evidence_dir / "person-growth-analysis.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    )
    print(json.dumps({"methods": method_records, "evidence": str(evidence_dir)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
