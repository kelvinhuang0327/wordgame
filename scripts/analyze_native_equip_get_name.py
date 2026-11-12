#!/usr/bin/env python3
"""Reproduce static equip.get_name/initname findings from the pinned build."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINARY = Path(
    "/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/"
    "UnityFramework.framework/UnityFramework"
)
EXPECTED_BINARY_SHA256 = "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a"
INDIRECT_REPORT = ROOT / "research/evidence/native-createquip-indirect-rng-analysis.json"
EXPECTED_INDIRECT_SHA256 = "b41045f438148429c0e8d1022019ad6240103661e8af77b38a8eb3ceb567b515"
CTTYPES_REPORT = ROOT / "research/evidence/native-createquip-cttypes-analysis.json"
EXPECTED_CTTYPES_SHA256 = "f1142ca9b19e3918bb53e5d91cbd92e66c379be7fb520b852ec49668053d2902"
EQUIP_DUMP = ROOT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/equip.txt"
EXPECTED_EQUIP_DUMP_SHA256 = "10a36808fc505cfc6f233fd7ad8f7ebb9ee1ceef9c21a2b0bacff30a21c81f75"
EQUIP_FIELDS = ROOT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs"
EXPECTED_EQUIP_FIELDS_SHA256 = "bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530"
RANDOM_DUMP = ROOT / ".research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt"
EXPECTED_RANDOM_DUMP_SHA256 = "31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b"
RESOURCE_EXPORT = ROOT / "research/private/samples/resources.assets-40-af.json"
EXPECTED_RESOURCE_EXPORT_SHA256 = "a350523516ddbdaa3e058827465e79f2f137898df66e19c37f329555e88f41ad"
REGEX_DUMP = ROOT / ".research-cache/cpp2il-output/DiffableCs/System/System/Text/RegularExpressions/Regex.cs"
EXPECTED_REGEX_DUMP_SHA256 = "ab9ad335aeeb8fec6c811eded9bcb37f265dc4433a04182bce6395bbf43d6f39"
REGEX_OPTIONS_DUMP = ROOT / ".research-cache/cpp2il-output/DiffableCs/System/System/Text/RegularExpressions/RegexOptions.cs"
EXPECTED_REGEX_OPTIONS_DUMP_SHA256 = "8a8554681b19068bf82f1dc3c1fd24c5e8b806ae6323f9a2308b0abb300659c8"
REGEX_ISIL_DUMP = ROOT / ".research-cache/cpp2il-isil/IsilDump/System/System/Text/RegularExpressions/Regex.txt"
EXPECTED_REGEX_ISIL_DUMP_SHA256 = "642986539a111f97d3bed222a38b8f6e28d899dc0c38d438114d62b001f16246"
OUTPUT = ROOT / "research/evidence/native-equip-get-name-analysis.json"
OBJDUMP = Path("/Library/Developer/CommandLineTools/usr/bin/llvm-objdump")

FUNCTIONS = {
    "equip.get_name": (0x00B34228, 0x00B342D4),
    "equip.initname": (0x00B34434, 0x00B346C8),
}
EXPECTED_WORDS = {
    # get_name's cache comparison, two exits, initname call and cached-field write.
    0x00B34260: "0x940b30a1",
    0x00B34264: "0x35000220",
    0x00B34268: "0xf9400280",
    0x00B342AC: "0x94000062",
    0x00B342B4: "0xf9002660",
    # initname resource-table path, formatting, split, bounds and writes.
    0x00B344FC: "0x94109418",
    0x00B3450C: "0x940b0058",
    0x00B34534: "0x94062f52",
    0x00B34550: "0x94109403",
    0x00B34560: "0x941093ff",
    0x00B34574: "0x940b3173",
    0x00B3458C: "0x94062f3c",
    0x00B3459C: "0x940b0034",
    0x00B345D8: "0x94062f29",
    0x00B34600: "0x52800022",
    0x00B34604: "0xd2800003",
    0x00B34608: "0x942562e6",
    0x00B34510: "0xb4000d94",
    0x00B34578: "0xb4000a55",
    0x00B345B0: "0xb4000880",
    0x00B3460C: "0xb40005a0",
    0x00B34620: "0x942ec858",
    0x00B3462C: "0x540004c2",
    0x00B34640: "0x942ec850",
    0x00B3464C: "0x540003c2",
    0x00B34664: "0x940b0002",
    0x00B3467C: "0x940b3131",
    0x00B34688: "0x540000eb",
    0x00B3468C: "0xf8058e75",
    0x00B3469C: "0x97fc8083",
    0x00B346BC: "0xd65f03c0",
    0x00B346C0: "0x97fc8136",
    0x00B346C4: "0x97fc8138",
}
RAW_ANCHOR_SET = sorted(EXPECTED_WORDS)


class AnalysisError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_sha(path: Path, expected: str) -> str:
    if not path.is_file():
        raise AnalysisError(f"missing source: {path}")
    actual = sha256(path)
    if actual != expected:
        raise AnalysisError(f"SHA-256 mismatch for {path}: {actual} != {expected}")
    return actual


def disassemble(start: int, end: int) -> list[dict[str, object]]:
    command = [
        str(OBJDUMP), "-d", f"--start-address=0x{start:x}",
        f"--stop-address=0x{end:x}", str(BINARY),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    pattern = re.compile(r"^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+?)\s*$", re.I)
    rows: list[dict[str, object]] = []
    for line in result.stdout.splitlines():
        match = pattern.match(line)
        if match:
            address, word, assembly = match.groups()
            rows.append({"address": int(address, 16), "word": "0x" + word.lower(), "assembly": assembly})
    if not rows or rows[0]["address"] != start or rows[-1]["address"] + 4 != end:
        raise AnalysisError(f"incomplete raw instruction range 0x{start:x}..0x{end:x}")
    return rows


def row_map(rows: list[dict[str, object]]) -> dict[int, dict[str, object]]:
    return {int(row["address"]): row for row in rows}


def anchor(addr: int, rows: dict[int, dict[str, object]], meaning: str) -> dict[str, str]:
    row = rows.get(addr)
    if row is None:
        raise AnalysisError(f"raw anchor missing at 0x{addr:08X}")
    expected = EXPECTED_WORDS.get(addr)
    if expected is not None and row["word"] != expected:
        raise AnalysisError(f"raw word changed at 0x{addr:08X}: {row['word']} != {expected}")
    return {
        "address": f"0x{addr:08X}",
        "raw_instruction_word": str(row["word"]),
        "instruction": str(row["assembly"]),
        "meaning": meaning,
    }


def resource_names(resources: dict[str, str]) -> dict[str, object]:
    tiers = [resources[f"mlevel{i}"] for i in range(8)]
    categories: list[dict[str, object]] = []
    for category, count in enumerate((4, 4, 4, 4, 6)):
        categories.append({
            "type": category,
            "category_name": resources[f"equip{category}"],
            "subtypes": [
                {"type1": subtype, "name": resources[f"equip{category}{subtype}"]}
                for subtype in range(count)
            ],
        })
    pool = resources["soulname"].split(",")
    if len(pool) != 93 or len(set(pool)) != 91 or pool.count("小") != 2 or pool.count("清") != 2:
        raise AnalysisError("soulname source list shape differs from the pinned 93/91 inventory")
    if len(categories) != 5 or sum(len(c["subtypes"]) for c in categories) != 22:
        raise AnalysisError("unexpected equipment type/type1 resource coverage")
    prefixes = [
        {
            "level": level,
            "level_prefix": tiers[level],
            "type": category["type"],
            "type1": subtype["type1"],
            "subtype_prefix": subtype["name"],
            "prefix": tiers[level] + subtype["name"],
            "complete_name_template": tiers[level] + subtype["name"] + "·" + "{soulname[i]}{soulname[j]}",
            "suffix_index_pairs": {"i": "0..92", "j": "0..92"},
        }
        for level in range(8)
        for category in categories
        for subtype in category["subtypes"]
    ]
    return {
        "tier_prefix_source": {"localization_key_pattern": "mlevel{level}", "entries_are_localized_values": True, "localized_entries_by_level": tiers},
        "subtype_prefix_source": {"localization_key_pattern": "equip{type}{type1}", "categories": categories},
        "separator": "·",
        "suffix_source": {
            "localization_key": "soulname",
            "split_delimiter": ",",
            "entries_by_index": pool,
            "entry_count": len(pool),
            "unique_entry_count": len(set(pool)),
            "duplicate_index_weights": {value: pool.count(value) for value in sorted(set(pool)) if pool.count(value) > 1},
            "selection_is_with_replacement": True,
        },
        "reachable_prefixes": prefixes,
        "output_count_by_source_indices": len(prefixes) * len(pool) * len(pool),
        "reachable_output_rule": "For each listed prefix, append separator + entries_by_index[i] + entries_by_index[j] for every ordered pair i,j in 0..92; duplicate text entries retain their separate index weight.",
        "explicit_combination_count": len(prefixes) * len(pool) * len(pool),
    }


def main() -> int:
    # Binary identity is the first gate: do not inspect evidence or disassemble
    # until the target bytes match the requested build.
    if not BINARY.is_file():
        print(f"FAIL: UnityFramework missing: {BINARY}", file=sys.stderr)
        return 2
    actual_binary_sha = sha256(BINARY)
    if actual_binary_sha != EXPECTED_BINARY_SHA256:
        print(f"FAIL: UnityFramework SHA-256 mismatch: {actual_binary_sha}", file=sys.stderr)
        return 2

    if not OBJDUMP.is_file():
        raise AnalysisError(f"llvm-objdump missing: {OBJDUMP}")
    input_hashes = {
        str(INDIRECT_REPORT.relative_to(ROOT)): require_sha(INDIRECT_REPORT, EXPECTED_INDIRECT_SHA256),
        str(CTTYPES_REPORT.relative_to(ROOT)): require_sha(CTTYPES_REPORT, EXPECTED_CTTYPES_SHA256),
        str(EQUIP_DUMP.relative_to(ROOT)): require_sha(EQUIP_DUMP, EXPECTED_EQUIP_DUMP_SHA256),
        str(EQUIP_FIELDS.relative_to(ROOT)): require_sha(EQUIP_FIELDS, EXPECTED_EQUIP_FIELDS_SHA256),
        str(RANDOM_DUMP.relative_to(ROOT)): require_sha(RANDOM_DUMP, EXPECTED_RANDOM_DUMP_SHA256),
        str(RESOURCE_EXPORT.relative_to(ROOT)): require_sha(RESOURCE_EXPORT, EXPECTED_RESOURCE_EXPORT_SHA256),
        str(REGEX_DUMP.relative_to(ROOT)): require_sha(REGEX_DUMP, EXPECTED_REGEX_DUMP_SHA256),
        str(REGEX_OPTIONS_DUMP.relative_to(ROOT)): require_sha(REGEX_OPTIONS_DUMP, EXPECTED_REGEX_OPTIONS_DUMP_SHA256),
        str(REGEX_ISIL_DUMP.relative_to(ROOT)): require_sha(REGEX_ISIL_DUMP, EXPECTED_REGEX_ISIL_DUMP_SHA256),
    }
    baseline = json.loads(INDIRECT_REPORT.read_text(encoding="utf-8"))
    cttypes = json.loads(CTTYPES_REPORT.read_text(encoding="utf-8"))
    resources = json.loads(RESOURCE_EXPORT.read_text(encoding="utf-8"))
    if baseline.get("binary", {}).get("sha256") != EXPECTED_BINARY_SHA256:
        raise AnalysisError("indirect RNG report is not for the pinned binary")
    if cttypes.get("binary", {}).get("sha256") != EXPECTED_BINARY_SHA256:
        raise AnalysisError("cttypes report is not for the pinned binary")
    cttype_rows = cttypes.get("category_index_mapping", {}).get("confirmed_index_values", [])
    if [row.get("index") for row in cttype_rows] != [0, 1, 2, 3, 4]:
        raise AnalysisError("cttypes evidence does not confirm the five equipment categories")

    function_rows = {name: disassemble(*bounds) for name, bounds in FUNCTIONS.items()}
    flat_rows = {name: row_map(rows) for name, rows in function_rows.items()}
    by_addr = {**flat_rows["equip.get_name"], **flat_rows["equip.initname"]}
    for addr, expected in EXPECTED_WORDS.items():
        actual = by_addr.get(addr, {}).get("word")
        if actual != expected:
            raise AnalysisError(f"raw instruction mismatch at 0x{addr:08X}: {actual!r} != {expected}")

    cpp2il_text = EQUIP_DUMP.read_text(encoding="utf-8")
    field_text = EQUIP_FIELDS.read_text(encoding="utf-8")
    random_text = RANDOM_DUMP.read_text(encoding="utf-8")
    regex_text = REGEX_DUMP.read_text(encoding="utf-8")
    regex_options_text = REGEX_OPTIONS_DUMP.read_text(encoding="utf-8")
    regex_isil_text = REGEX_ISIL_DUMP.read_text(encoding="utf-8")
    if "Method: System.String get_name()" not in cpp2il_text or "Method: System.String initname()" not in cpp2il_text:
        raise AnalysisError("same-build Cpp2IL ISIL method labels missing")
    for declaration in (
        "public int type; //Field offset: 0x2C",
        "public int type1; //Field offset: 0x30",
        "public string _name; //Field offset: 0x48",
        "public int level; //Field offset: 0x50",
        "public string soulname; //Field offset: 0x58",
    ):
        if declaration not in field_text:
            raise AnalysisError(f"same-build Cpp2IL field declaration missing: {declaration}")
    if "Method: System.Int32 Range(System.Int32 minInclusive, System.Int32 maxExclusive)" not in random_text:
        raise AnalysisError("same-build Cpp2IL Random.Range(Int32,Int32) overload missing")
    split_signature = "public static String[] Split(string input, string pattern, RegexOptions options) { }"
    if split_signature not in regex_text or "IgnoreCase = 1," not in regex_options_text:
        raise AnalysisError("same-build Regex.Split overload or RegexOptions.IgnoreCase value missing")
    if "Call Regex.Split, X0, X1, X2" not in cpp2il_text:
        raise AnalysisError("same-build Cpp2IL Regex.Split three-argument call is missing")
    regex_isil_signature = (
        "Method: System.String[] Split(System.String input, System.String pattern, "
        "System.Text.RegularExpressions.RegexOptions options)\n\nDisassembly:\n"
        "\t0x0148D1A0"
    )
    if regex_isil_signature not in regex_isil_text:
        raise AnalysisError("same-build Regex.Split overload is not mapped to call target 0x0148D1A0")

    name_sources = resource_names(resources)
    raw = {
        f"0x{addr:08X}": anchor(addr, by_addr, meaning)
        for addr, meaning in {
            0x00B34260: "calls String.op_Equality on cached name [equip+0x48] and empty-name singleton",
            0x00B34264: "CBNZ takes initname path when String.op_Equality returns true for cached name == String.Empty",
            0x00B34268: "comparison-false path reloads [equip+0x48] as return value without initname",
            0x00B342AC: "BL equip.initname(this)",
            0x00B342B4: "stores initname return string at equip+0x48",
            0x00B344FC: "Int32.ToString(equip.level at +0x50)",
            0x00B3450C: "String.Concat(mlevel singleton, level decimal string)",
            0x00B34534: "resource dictionary lookup for mlevel{level} key",
            0x00B34550: "Int32.ToString(equip.type at +0x2C)",
            0x00B34560: "Int32.ToString(equip.type1 at +0x30)",
            0x00B34574: "String.Concat(equip key prefix, type and type1 decimal strings)",
            0x00B3458C: "resource dictionary lookup for equip{type}{type1} key",
            0x00B3459C: "String.Concat(level prefix and resolved subtype prefix)",
            0x00B34510: "CBZ required first localization table/list object to failure helper",
            0x00B34578: "CBZ required second localization table/list object to failure helper",
            0x00B345B0: "CBZ required suffix localization table/list object to failure helper",
            0x00B345D8: "resource dictionary lookup for soulname localization value",
            0x00B34600: "passes RegexOptions.IgnoreCase (1) as Regex.Split's third managed argument",
            0x00B34604: "passes null IL2CPP method metadata for the three-argument Regex.Split overload",
            0x00B34608: "Regex.Split(soulname string, comma, RegexOptions.IgnoreCase); this overload splits the full input and has no count argument",
            0x00B3460C: "CBZ to failure helper if split list is null",
            0x00B34620: "UnityEngine.Random.Range(Int32,Int32), first suffix index",
            0x00B3462C: "B.HS to failure helper if first index >= list length",
            0x00B34640: "UnityEngine.Random.Range(Int32,Int32), second suffix index",
            0x00B3464C: "B.HS to failure helper if second index >= list length",
            0x00B34664: "String.Concat(first suffix, second suffix)",
            0x00B3467C: "String.Concat(level/type prefix, separator, two suffix characters)",
            0x00B34688: "B.LT skips soulname-field write for level < 6",
            0x00B3468C: "stores second selected suffix in equip.soulname at +0x58 when level >= 6",
            0x00B3469C: "sets generated name field through native setter/notification helper",
            0x00B346BC: "normal initname return",
            0x00B346C0: "failure helper on missing required resource object",
            0x00B346C4: "failure helper after invalid random list index",
        }.items()
    }

    report = {
        "schema_version": 1,
        "status": "PASS_STATIC_HASH_PINNED_NAME_MAPPING",
        "scope": "Raw-word mapping of equip.get_name/equip.initname reached from createquip. Does not repeat createquip direct RNG-call inventory; does not inspect save files, persistence/JsonUtility, root.cttypes initialization overrides, or execute the app.",
        "binary": {"path": str(BINARY), "sha256": actual_binary_sha, "identity_check": "PASS"},
        "inputs": {"sha256": input_hashes},
        "tool": {"path": str(OBJDUMP), "version": subprocess.run([str(OBJDUMP), "--version"], check=True, capture_output=True, text=True).stdout.splitlines()[0], "evidence_basis": "raw Mach-O arm64 instruction words; Cpp2IL ISIL is corroborating"},
        "function_ranges": {
            name: {"start": f"0x{start:08X}", "end_exclusive": f"0x{end:08X}", "raw_instruction_count": len(function_rows[name]), "status": "confirmed"}
            for name, (start, end) in FUNCTIONS.items()
        },
        "raw_instruction_anchors": list(raw.values()),
        "get_name": {
            "branches": [
                {"condition": "cached name equals the empty-name singleton; String.op_Equality returns true/nonzero", "raw_branch": raw["0x00B34264"], "call": {"address": "0x00B342AC", "raw_instruction_word": by_addr[0x00B342AC]["word"], "api": "equip.initname()"}, "write": {"address": "0x00B342B4", "raw_instruction_word": by_addr[0x00B342B4]["word"], "field": "equip._name", "offset": "0x48", "value": "initname return string"}, "return": "reload and return [equip+0x48]", "status": "confirmed"},
                {"condition": "String.op_Equality returns zero for cached-name comparison", "raw_branch": raw["0x00B34264"], "action": "return cached [equip+0x48]; initname is not called", "initname_random_api_calls": 0, "status": "confirmed"},
            ],
            "empty_cache_value": "Unity string.Empty singleton (static object at resolved singleton slot; comparison target loaded from the slot)",
        },
        "initname": {
            "inputs_and_fields": {"this": "equip instance", "level": {"offset": "0x50", "type": "Int32"}, "type": {"offset": "0x2C", "type": "Int32"}, "type1": {"offset": "0x30", "type": "Int32"}, "_name": {"offset": "0x48", "type": "String"}, "soulname": {"offset": "0x58", "type": "String; assigned only when level >= 6"}},
            "output_sequence": ["build localization key 'mlevel' + level.ToString(); resolve to its localized tier value", "build localization key 'equip' + type.ToString() + type1.ToString(); resolve to its localized subtype value", "concatenate localized tier and subtype values", "resolve soulname localization value and split on comma", "select two entries independently by list index", "return localized tier + localized subtype + '·' + selected[0] + selected[1]"],
            "formatting": {"numeric_conversion": "System.Int32.ToString() for level, type, and type1", "localization_lookup": "string-key dictionary lookup; runtime lookup behavior beyond raw calls and mapped source key remains unobserved", "final_separator": "·", "suffix_separator": "empty string between selected suffix entries"},
            "writes": [{"field": "equip._name", "offset": "0x48", "writer": "equip.get_name after initname return", "condition": "cached-name comparison equals String.Empty and branches to initname"}, {"field": "equip.soulname", "offset": "0x58", "writer": "second selected suffix", "condition": "equip.level >= 6", "raw_branch": raw["0x00B34688"], "raw_store": raw["0x00B3468C"]}],
        },
        "random_api_accounting": {
            "overload": "UnityEngine.Random.Range(Int32 minInclusive, Int32 maxExclusive)",
            "call_sites": [
                {"address": "0x00B34620", "raw_instruction_word": by_addr[0x00B34620]["word"], "arguments": {"W0_minInclusive": 0, "W1_maxExclusive": "split-list Count loaded from [list+0x18] immediately before call", "X2_metadata": 0}, "branch_after_call": {"address": "0x00B3462C", "raw_instruction_word": by_addr[0x00B3462C]["word"], "condition": "unsigned result >= Count", "target": "0x00B346C4 failure helper"}},
                {"address": "0x00B34640", "raw_instruction_word": by_addr[0x00B34640]["word"], "arguments": {"W0_minInclusive": 0, "W1_maxExclusive": "same split-list Count; W1 retained from first count load", "X2_metadata": 0}, "condition": "reached only if first result < Count", "branch_after_call": {"address": "0x00B3464C", "raw_instruction_word": by_addr[0x00B3464C]["word"], "condition": "unsigned result >= Count", "target": "0x00B346C4 failure helper"}},
            ],
            "paths": [
                {"direct_random_api_calls": 0, "path": "get_name comparison-false cached-value path", "condition": "String.op_Equality returns zero", "outcome": "cached value returned; no name generation"},
                {"direct_random_api_calls": 0, "path": "initname early failure before first Range", "condition": "required resource/table/list is null; raw guards 0xB34510, 0xB34578, 0xB345B0, or split result guard 0xB3460C branches to failure helper", "raw_branches": [raw["0x00B34510"], raw["0x00B34578"], raw["0x00B345B0"], raw["0x00B3460C"]], "outcome": "failure helper; no generated name confirmed"},
                {"direct_random_api_calls": 1, "path": "first generated index rejected", "condition": "first Range returns unsigned index >= Count at 0xB3462C", "raw_branch": raw["0x00B3462C"], "outcome": "failure helper; second Range and output concatenation are unreachable"},
                {"direct_random_api_calls": 2, "path": "second index reached", "condition": "first index < Count; second Range is called; if second index < Count output is returned, else failure helper", "outcome": "successful generated name requires both indices < Count"},
            ],
            "rng_state_advance": {"status": "unconfirmed", "finding": "Static evidence confirms direct API call sites and their conditional reachability only. It does not prove whether/how many underlying Unity global RNG state transitions each API call performs; API invocation count is not equated with RNG state advance."},
        },
        "name_sources_and_reachable_outputs": name_sources,
        "split_api_mapping": {
            "signature": "Regex.Split(string input, string pattern, RegexOptions options)",
            "raw_arguments": {
                "input": "soulname localization value",
                "pattern": "comma separator string",
                "options": "RegexOptions.IgnoreCase (1)",
                "il2cpp_method_info": "null (0); three-argument managed overload",
            },
            "semantics": "Splits the full comma-delimited soulname value; this overload has no count parameter. IgnoreCase does not change matching of the comma separator.",
            "evidence": {
                "binary_callsite": ["0x00B34600", "0x00B34604", "0x00B34608"],
                "cpp2il_call": "Call Regex.Split, X0, X1, X2",
                "managed_signature": split_signature,
                "same_build_method_entry": "0x0148D1A0",
                "four_argument_overload_entry": "0x0148D288",
                "enum_value": "RegexOptions.IgnoreCase = 1",
            },
        },
        "cross_checks": {
            "cpp2il_isil": "Same-build equip.txt labels get_name/initname and classifies the two call sites as Random.Range; all required addresses/raw words were independently checked against llvm-objdump.",
            "regex_split_overload": "Same-build Regex.cs, RegexOptions.cs, and Regex.txt map the call target 0x0148D1A0 to Split(input, pattern, options); the separate four-argument timeout overload starts at 0x0148D288. The passed value 1 is IgnoreCase, so the call has no count argument.",
            "unity_random_overload": "Same-build Random.txt contains the Int32 Range(minInclusive,maxExclusive) overload; static dispatch at 0x16E6780 is cross-identified by the same-build indirect RNG report.",
            "localized_resource_export": "Pinned resources.assets-40-af.json supplies every emitted mlevel0..7, equip00..45, separator, and 93 comma-delimited soulname index values.",
            "cttypes_category_domain": "Pinned cttypes report confirms five categories; its subtype integer ranges (0..3 for categories 0..3 and 0..5 for category 4) agree with the 22 equipXY resource keys.",
        },
        "counts": {"confirmed": 9, "unconfirmed": 2, "confirmed_items": ["UnityFramework identity", "get_name cache branches and field return", "initname two Range call sites and bounds branches", "name key templates and output composition", "22 subtype prefixes and eight tier prefixes", "93 suffix indices / 91 unique values", "conditional soulname write at level >= 6", "same-build overload identity", "name output index-space cardinality"], "unconfirmed_items": ["underlying Unity RNG state transitions", "runtime exceptions/side effects of opaque failure and resource helper calls"]},
        "verification": {"status": "PASS", "raw_anchor_count": len(RAW_ANCHOR_SET), "expected_raw_anchor_count": len(EXPECTED_WORDS), "reachable_prefix_count": len(name_sources["reachable_prefixes"]), "reachable_name_count_by_index_pairs": name_sources["output_count_by_source_indices"], "notes": "All complete output strings are represented exhaustively as 176 concrete prefix rows × every ordered pair of 93 source indices. Duplicate localized text indices remain distinct and retain their selection weights."},
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output_sha = sha256(OUTPUT)
    print("PASS: static equip.get_name/equip.initname analysis reproduced")
    print(f"confirmed=9 unconfirmed=2 raw_anchors={len(RAW_ANCHOR_SET)}")
    print(f"source_sha256_unityframework={actual_binary_sha}")
    print(f"output_sha256={output_sha}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AnalysisError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
