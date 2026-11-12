#!/usr/bin/env python3
"""Reproduce bounded static evidence for UnityEngine.Random initialization."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
FRAMEWORK = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework")
APP_EXECUTABLE = Path("/Applications/建立门派.app/Wrapper/ProductName.app/ProductName")
APP_ROOT = Path("/Applications/建立门派.app")
METADATA = Path("/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat")
BOUNDARY = ROOT / "research/evidence/native-unity-rng-boundary-analysis.json"
REA_MACHO = ROOT / "research/evidence/rea-unity-macho.json"
RNG_MODULE = ROOT / "src/native-unity-rng.mjs"
ISIL_ROOT = ROOT / ".research-cache/cpp2il-isil/IsilDump"
CS_ROOT = ROOT / ".research-cache/cpp2il-output/DiffableCs"
APP_CSHARP = ISIL_ROOT / "Assembly-CSharp"
OUTPUT = ROOT / "research/evidence/native-unity-rng-initialization-analysis.json"

EXPECTED = {
    FRAMEWORK: "4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a",
    BOUNDARY: "12dff49c992a53357e35d157229e23fdf0e6450c0c7f38dfa1b509e9c8474743",
    RNG_MODULE: "3913b8a01a489225f498e609cac0c5c2175d465510e437fea0c7363ea1dcbb10",
    METADATA: "378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e",
}
EXPECTED_CORPORA = {
    ISIL_ROOT: ("**/*.txt", 6500, "efb834fe861219e3410253ae849ac5b98c241e7fffb912bdd616939f79807bc7"),
    CS_ROOT: ("**/*.cs", 5637, "0c0bfba52a4fd08335ddc59b47e9d845ebc24101d1d2959a45395d28d34baa58"),
}
RNG_API = re.compile(r"(?:UnityEngine\s*\.\s*)?Random\s*(?:\.|::)\s*(?:InitState|state|GetState|SetState|get_state|set_state)\b", re.I)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file_magic(path: Path) -> bytes:
    with path.open("rb") as f:
        return f.read(4)


def corpus_sha(root: Path, pattern: str) -> tuple[int, str]:
    # Match the existing corpus recipe's Path ordering exactly (Path compares
    # component-wise, which differs from sorting the joined relative string).
    paths = sorted(path for path in root.rglob(pattern.rsplit("/", 1)[-1]) if path.is_file())
    h = hashlib.sha256()
    for path in paths:
        h.update(path.relative_to(root).as_posix().encode())
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    return len(paths), h.hexdigest()


def u32(data: bytes, address: int) -> int:
    if address < 0 or address + 4 > len(data):
        raise ValueError(f"address outside file: 0x{address:X}")
    return int.from_bytes(data[address : address + 4], "little")


def bl_target(address: int, word: int) -> int:
    if word >> 26 != 0b100101:
        raise ValueError(f"expected BL at 0x{address:X}, got 0x{word:08X}")
    imm = word & 0x03FFFFFF
    if imm & (1 << 25):
        imm -= 1 << 26
    return address + (imm << 2)


def b_target(address: int, word: int) -> int:
    if word >> 26 != 0b000101:
        raise ValueError(f"expected B at 0x{address:X}, got 0x{word:08X}")
    imm = word & 0x03FFFFFF
    if imm & (1 << 25):
        imm -= 1 << 26
    return address + (imm << 2)


def test_branch_target(address: int, word: int) -> int:
    imm = (word >> 5) & 0x3FFF
    if imm & (1 << 13):
        imm -= 1 << 14
    return address + (imm << 2)


def adrp_add_target(address: int, adrp: int, add: int) -> int:
    if (adrp & 0x9F000000) != 0x90000000:
        raise ValueError(f"expected ADRP at 0x{address:X}, got 0x{adrp:08X}")
    if (add & 0x7F000000) != 0x11000000 or not add & (1 << 31):
        raise ValueError(f"expected 64-bit ADD immediate, got 0x{add:08X}")
    rd = adrp & 31
    if (add & 31) != rd or ((add >> 5) & 31) != rd:
        raise ValueError("ADRP/ADD register chain mismatch")
    page_imm = (((adrp >> 5) & 0x7FFFF) << 2) | ((adrp >> 29) & 3)
    if page_imm & (1 << 20):
        page_imm -= 1 << 21
    page = (address & ~0xFFF) + (page_imm << 12)
    imm12 = (add >> 10) & 0xFFF
    if add & (1 << 22):
        imm12 <<= 12
    return page + imm12


def raw_anchor(data: bytes, address: int, role: str, decoded: str | None = None) -> dict[str, str]:
    out = {"va": f"0x{address:08X}", "word": f"0x{u32(data, address):08X}", "role": role}
    if decoded:
        out["decoded"] = decoded
    return out


def require_word(data: bytes, address: int, expected: int) -> None:
    got = u32(data, address)
    if got != expected:
        raise RuntimeError(f"anchor changed at 0x{address:08X}: 0x{got:08X} != 0x{expected:08X}")


def verify_random_methods(boundary: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    corpus = []
    matches = []
    for root, (pattern, expected_count, expected_hash) in EXPECTED_CORPORA.items():
        count, digest = corpus_sha(root, pattern)
        if count != expected_count or digest != expected_hash:
            raise RuntimeError(f"managed corpus identity mismatch for {root}: {count}/{digest}")
        corpus.append({"root": root.relative_to(ROOT).as_posix(), "glob": pattern, "file_count": count, "sha256": digest})
        for path in sorted(root.glob(pattern)):
            text = path.read_text(errors="replace")
            for line_number, line in enumerate(text.splitlines(), 1):
                if RNG_API.search(line):
                    matches.append({"path": path.relative_to(ROOT).as_posix(), "line": line_number, "text": line.strip()[:240]})
    if matches:
        raise RuntimeError("managed RNG state API negative search changed: matches found")

    callsite = boundary["assembly_csharp_random_callsites"]
    start_path = APP_CSHARP / "root.txt"
    text = start_path.read_text()
    header = "Method: System.Void startgame2()"
    start = text.index(header)
    end = text.find("\nMethod:", start + len(header))
    body = text[start : end if end >= 0 else len(text)]
    calls = []
    for line_number, line in enumerate(body.splitlines(), 1):
        m = re.search(r"(\d+)\s+Call Random\.(get_value|Range|RandomRangeInt)\b", line)
        if m:
            calls.append({"instruction_index": int(m.group(1)), "api": m.group(2), "file_line": text[:start].count("\n") + line_number})
    if not calls or calls[0]["api"] != "Range":
        raise RuntimeError("startgame2 first Random call no longer matches the pinned ISIL evidence")
    root_caller = APP_CSHARP / "root_NestedType___c__DisplayClass322_0.txt"
    caller_text = root_caller.read_text()
    if "Call root.startgame2" not in caller_text:
        raise RuntimeError("expected static callback edge to root.startgame2 not found")
    start_method = text[text.index("Method: System.Void Start()") : text.index("\nMethod:", text.index("Method: System.Void Start()"))]
    if re.search(r"\bCall Random\.", start_method):
        raise RuntimeError("root.Start now contains a direct Random call")
    first_candidate = {
        "method": "Assembly-CSharp::root.startgame2()",
        "managed_isil_file": start_path.relative_to(ROOT).as_posix(),
        "first_direct_call_in_method": calls[0],
        "static_caller_method_file": root_caller.relative_to(ROOT).as_posix(),
        "static_caller_edge": "Call root.startgame2",
        "runtime_first_draw": "UNCONFIRMED; call graph/lifecycle order across Unity callbacks and other direct callsites is not statically ordered here",
        "root_Start_direct_random_call_count": 0,
    }
    return corpus, {"state_api_matches": matches, "candidate": first_candidate, "method_callsite_count": len(calls), "global_callsite_summary": {"calls": callsite["total_call_instructions"], "methods": callsite["methods_with_calls"], "files": callsite["files_with_calls"]}}


def verify_entropy_failure_fallback(binary: bytes) -> dict[str, Any]:
    calls = {
        0x17AD2C: (0x208174, "gettimeofday-derived time helper"),
        0x17AD34: (0x812510, "clock reading helper"),
        0x17AD6C: (0x59E540, "opaque seed-material helper"),
        0x17AD7C: (0x213628, "two-word XOR helper"),
        0x17AD90: (0x197E98C, "OSAtomicAdd32Barrier"),
        0x17AD9C: (0x197F6AC, "getpid"),
        0x17ADA8: (0x69A270, "opaque environment/string helper"),
        0x17ADC8: (0x59E540, "opaque seed-material helper"),
        0x17ADDC: (0x213628, "two-word XOR helper"),
        0x17ADF8: (0x59E540, "final opaque seed-material helper"),
    }
    observed_calls = []
    for address, (expected_target, role) in calls.items():
        target = bl_target(address, u32(binary, address))
        if target != expected_target:
            raise RuntimeError(f"fallback BL target changed at 0x{address:08X}: 0x{target:08X}")
        observed_calls.append({"va": f"0x{address:08X}", "target_va": f"0x{target:08X}", "role": role})

    success_target = test_branch_target(0x17AD28, u32(binary, 0x17AD28))
    if success_target != 0x17AE04:
        raise RuntimeError("entropy-success branch no longer skips the fallback block")
    gettimeofday_target = bl_target(0x208188, u32(binary, 0x208188))
    if gettimeofday_target != 0x197F70C:
        raise RuntimeError("fallback time helper no longer calls gettimeofday")
    clock_tail_target = b_target(0x812514, u32(binary, 0x812514))
    clock_initialized_target = bl_target(0x812528, u32(binary, 0x812528))
    if clock_tail_target != 0x197F328 or clock_initialized_target != 0x197F328:
        raise RuntimeError("fallback clock helper no longer dispatches to clock_gettime_nsec_np")
    for address, expected in [
        (0x213628, 0xA9402408),  # LDP X8, X9, [X0]
        (0x21362C, 0xCA080120),  # EOR X0, X9, X8
        (0x213630, 0xD65F03C0),  # RET
        (0x17ADF4, 0x52800601),  # MOV W1, #0x30
        (0x17AE00, 0xA9002668),  # STP X8, X9, [X19]
    ]:
        require_word(binary, address, expected)

    anchors = [
        raw_anchor(binary, 0x17AD28, "entropy-success skips fallback", f"TBNZ W0, #0 -> 0x{success_target:08X}; zero falls through to fallback"),
        *[
            raw_anchor(binary, address, role, f"BL 0x{expected_target:08X}")
            for address, (expected_target, role) in calls.items()
        ],
        raw_anchor(binary, 0x208188, "fallback wall-clock source", f"BL 0x{gettimeofday_target:08X}"),
        raw_anchor(binary, 0x812514, "fallback clock source, tail branch", f"B 0x{clock_tail_target:08X}"),
        raw_anchor(binary, 0x812528, "fallback clock source, initialized branch", f"BL 0x{clock_initialized_target:08X}"),
        raw_anchor(binary, 0x213628, "XOR helper input pair load"),
        raw_anchor(binary, 0x21362C, "XOR helper combines two 64-bit words"),
        raw_anchor(binary, 0x17ADF4, "final helper receives 0x30 in W1"),
        raw_anchor(binary, 0x17AE00, "final helper output copied as 16-byte state"),
    ]
    return {
        "summary": {
            "status": "PASS_HASH_PINNED_ENTROPY_FAILURE_FALLBACK_PARTIALLY_MAPPED",
            "entry_condition": "The 16-byte OS entropy helper returns false; the branch at 0x17AD28 then falls through into the fallback block.",
            "entropy_failure_conditions": [
                "/dev/urandom and the fallback /dev/random open both fail.",
                "An opened device returns a byte count other than the requested 16 bytes.",
            ],
            "observed_inputs": [
                "gettimeofday-derived time via helper 0x00208174",
                "clock_gettime_nsec_np via helper 0x00812510 (clock selectors 8 and 4)",
                "OSAtomicAdd32Barrier counter",
                "getpid result",
                "opaque helper output from 0x0069A270",
            ],
            "observed_transform": "The fallback calls helper 0x0059E540 on seed material, calls helper 0x00213628 twice (each loads two 64-bit words and XORs them), then calls 0x0059E540 with W1=0x30; the caller copies 16 output bytes into the state buffer at 0x0017AE00.",
            "semantic_limit": "The exact 0x0059E540 transform and resulting four state words are not identified; this evidence does not claim an exact fallback-state implementation.",
            "calls": observed_calls,
        },
        "raw_instruction_anchors": anchors,
    }


def main() -> int:
    # Required first gate: hash the exact shipped UnityFramework before reading
    # any analysis/report input. A mismatch exits nonzero without output write.
    if not FRAMEWORK.is_file() or file_sha(FRAMEWORK) != EXPECTED[FRAMEWORK]:
        print("FAIL: UnityFramework SHA-256 mismatch or missing", file=sys.stderr)
        return 2

    for path, expected in EXPECTED.items():
        if not path.is_file() or file_sha(path) != expected:
            raise RuntimeError(f"source identity mismatch: {path}")
    boundary = json.loads(BOUNDARY.read_text())
    rea = json.loads(REA_MACHO.read_text())
    binary = FRAMEWORK.read_bytes()
    fallback = verify_entropy_failure_fallback(binary)
    macho = rea["normalized_result"]
    if rea["subject"]["digest"]["sha256"] != EXPECTED[FRAMEWORK]:
        raise RuntimeError("REA Mach-O Evidence does not match UnityFramework input")

    text_seg = next(x for x in macho["segments"]["items"] if x["name"] == "__TEXT")
    init_section = next(x for x in text_seg["sections"]["items"] if x["name"] == "__init_offsets")
    if int(text_seg["vm_address"], 16) != 0 or text_seg["file_offset"] != 0:
        raise RuntimeError("expected __TEXT VA/file offset mapping changed")
    init_va = int(init_section["address"], 16)
    init_off = init_section["file_offset"]
    init_size = init_section["size"]
    if init_va != 0x19859A0 or init_off != 0x19859A0 or init_size != 0x8F4:
        raise RuntimeError("REA __init_offsets section identity changed")
    entries = [int.from_bytes(binary[o : o + 4], "little") for o in range(init_off, init_off + init_size, 4)]
    if entries.count(0x17AE34) != 1:
        raise RuntimeError("expected one initializer entry for 0x17AE34")
    table_index = entries.index(0x17AE34)
    table_entry_va = init_va + table_index * 4

    ctor = adrp_add_target(0x17AEA4, u32(binary, 0x17AEA4), u32(binary, 0x17AEA8))
    dtor = adrp_add_target(0x17AEAC, u32(binary, 0x17AEAC), u32(binary, 0x17AEB0))
    init_helper = bl_target(0x17AEC0, u32(binary, 0x17AEC0))
    constructor_helper = bl_target(0x17AC64, u32(binary, 0x17AC64))
    entropy_helper = bl_target(0x17AD24, u32(binary, 0x17AD24))
    if (ctor, dtor, init_helper, constructor_helper, entropy_helper) != (0x17AC24, 0x17ACB0, 0x2040EC, 0x17ACF8, 0x21338C):
        raise RuntimeError("native initializer call graph anchor changed")
    require_word(binary, 0x17AC58, 0x3DC3C900)
    require_word(binary, 0x17AC5C, 0x3D8003E0)
    require_word(binary, 0x17AC6C, 0xA9002668)
    require_word(binary, 0x17AC74, 0xF905C513)
    require_word(binary, 0x17AD20, 0x52800201)
    require_word(binary, 0x17AD28, 0x370006E0)
    require_word(binary, 0x2133B8, 0x36F800E0)
    require_word(binary, 0x2133D0, 0x37F801C0)
    require_word(binary, 0x2133E4, 0xEB13001F)
    require_word(binary, 0x2133E8, 0x1A9F17F3)

    entropy_devices = []
    for path, a_adrp, a_add, a_flag, a_open in [
        ("/dev/urandom", 0x2133A4, 0x2133A8, 0x2133AC, 0x2133B0),
        ("/dev/random", 0x2133BC, 0x2133C0, 0x2133C4, 0x2133C8),
    ]:
        name_va = adrp_add_target(a_adrp, u32(binary, a_adrp), u32(binary, a_add))
        end = binary.find(b"\0", name_va)
        observed = binary[name_va:end].decode("ascii")
        if observed != path:
            raise RuntimeError(f"entropy path literal changed: {observed!r}")
        open_target = bl_target(a_open, u32(binary, a_open))
        if open_target != 0x197FBA4:
            raise RuntimeError("entropy open wrapper target changed")
        entropy_devices.append({"path": observed, "open_flags": (u32(binary, a_flag) >> 5) & 0xFFFF, "open_call": raw_anchor(binary, a_open, "open wrapper call", f"BL 0x{open_target:08X}")})
    read_target = bl_target(0x2133E0, u32(binary, 0x2133E0))
    close_target = bl_target(0x2133F0, u32(binary, 0x2133F0))
    if (read_target, close_target) != (0x197FDFC, 0x197F334):
        raise RuntimeError("entropy read/close wrapper target changed")

    rng_resolver = bl_target(0x16E6874, u32(binary, 0x16E6874))
    if rng_resolver != 0xA548C4 or u32(binary, 0x16E6878) != 0xF9017660 or u32(binary, 0x16E6884) != 0xD61F0000:
        raise RuntimeError("get_value internal-call resolver/cache/dispatch changed")
    native_getter = 0x6A35C
    native_range = 0x6A2C0

    corpus, managed = verify_random_methods(boundary)
    app_sha = file_sha(APP_EXECUTABLE)
    if app_sha != "4b8d7973de58af1ac45519615d8318fa7407e50d439464b4de9967bf2cb992f7":
        raise RuntimeError("host application executable changed")
    macho_magics = {b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca", b"\xca\xfe\xba\xbf", b"\xbf\xba\xfe\xca"}
    package_files = [p for p in APP_ROOT.rglob("*") if p.is_file() and not p.is_symlink()]
    macho_files = [p for p in package_files if file_magic(p) in macho_magics]
    expected_machos = {APP_EXECUTABLE.resolve(), FRAMEWORK.resolve()}
    if {p.resolve() for p in macho_files} != expected_machos:
        raise RuntimeError("installation package Mach-O inventory changed")
    app_modules = [
        {"path": p.relative_to(APP_ROOT).as_posix(), "format": "Mach-O arm64 executable" if p == APP_EXECUTABLE else "Mach-O arm64 dylib", "sha256": file_sha(p)}
        for p in sorted(macho_files)
    ]

    anchors = [
        raw_anchor(binary, table_entry_va, "__TEXT,__init_offsets table entry", f"32-bit offset 0x{entries[table_index]:08X} -> function 0x{entries[table_index]:08X}"),
        raw_anchor(binary, 0x17AEA4, "initializer constructor target ADRP", f"ADRP/ADD target 0x{ctor:08X}"),
        raw_anchor(binary, 0x17AEA8, "initializer constructor target ADD"),
        raw_anchor(binary, 0x17AEAC, "initializer destructor target ADRP", f"ADRP/ADD target 0x{dtor:08X}"),
        raw_anchor(binary, 0x17AEB0, "initializer destructor target ADD"),
        raw_anchor(binary, 0x17AEC0, "initializer helper call", f"BL 0x{init_helper:08X}; target is in __TEXT,__text per REA symbol inventory"),
        raw_anchor(binary, 0x17AC64, "constructor to state/entropy helper", f"BL 0x{constructor_helper:08X}"),
        raw_anchor(binary, 0x17AC58, "load four-word bootstrap template"),
        raw_anchor(binary, 0x17AC5C, "place template in caller buffer"),
        raw_anchor(binary, 0x17AC6C, "copy four state words to allocated state object"),
        raw_anchor(binary, 0x17AC74, "publish state object through global pointer slot 0x0204DB88"),
        raw_anchor(binary, 0x17AD20, "request length", "MOV W1, #16"),
        raw_anchor(binary, 0x17AD24, "request OS bytes", f"BL 0x{entropy_helper:08X}"),
        raw_anchor(binary, 0x17AD28, "initializer entropy-success branch", f"TBNZ W0, #0 -> 0x{test_branch_target(0x17AD28, u32(binary, 0x17AD28)):08X}; nonzero helper success takes success path"),
        raw_anchor(binary, 0x2133B8, "first-open result branch", f"TBZ X0, #31 -> 0x{test_branch_target(0x2133B8, u32(binary, 0x2133B8)):08X}; nonnegative /dev/urandom open skips fallback; negative result falls through to /dev/random"),
        raw_anchor(binary, 0x2133D0, "fallback-open error branch", f"TBNZ X0, #63 -> 0x{test_branch_target(0x2133D0, u32(binary, 0x2133D0)):08X}; negative open result takes failure path"),
        raw_anchor(binary, 0x2133E0, "read call", f"BL 0x{read_target:08X}"),
        raw_anchor(binary, 0x2133E4, "read length compare", "CMP X0, X19"),
        raw_anchor(binary, 0x2133E8, "exact-read success flag", "CSET W19, EQ"),
        raw_anchor(binary, 0x2133F0, "close call", f"BL 0x{close_target:08X}"),
        raw_anchor(binary, 0x16E6874, "Random.get_value internal-call resolver", f"BL 0x{rng_resolver:08X}"),
        raw_anchor(binary, 0x16E6878, "cache resolved internal-call function pointer"),
        raw_anchor(binary, 0x16E6884, "indirect dispatch", "BR X0"),
    ]
    anchors.extend(fallback["raw_instruction_anchors"])

    report: dict[str, Any] = {
        "schema_version": 1,
        "status": "PASS",
        "scope": {"evidence_mode": "static only", "app_launched": False, "user_saves_read": False, "writes_performed_by_analyzer": [str(OUTPUT.relative_to(ROOT))]},
        "confirmed": {
            "macho_initialization_entry": {"binary": "UnityFramework", "section": "__TEXT,__init_offsets", "section_va": f"0x{init_va:08X}", "section_file_offset": init_off, "section_size": init_size, "entry_index": table_index, "entry_va": f"0x{table_entry_va:08X}", "entry_function_va": "0x0017AE34", "semantic_limit": "static table membership is observed; dyld execution time and ordering relative to other modules are not observed"},
            "native_call_graph": [
                {"from": "__init_offsets[92]", "to": "0x0017AE34", "evidence": "REA Mach-O section inventory plus raw 32-bit offset table word"},
                {"from": "0x0017AE34", "to": f"0x{init_helper:08X}", "edge": "BL", "arguments_observed": {"x1": f"0x{ctor:08X} constructor", "x2": f"0x{dtor:08X} destructor", "x3": "0", "x4": "0"}, "semantic_limit": "helper's exact constructor scheduling semantics are opaque in current static evidence"},
                {"from": "initializer helper 0x2040EC", "to": "constructor 0x0017AC24", "edge": "constructor pointer passed in x1", "direct_invocation": "UNCONFIRMED; helper body was not recovered"},
                {"from": "constructor 0x0017AC24", "to": f"state helper 0x{constructor_helper:08X}", "edge": "BL at 0x0017AC64"},
                {"from": "state helper 0x0017ACF8", "to": f"entropy helper 0x{entropy_helper:08X}", "edge": "BL at 0x0017AD24 after MOV W1,#16"},
                {"from": f"entropy helper 0x{entropy_helper:08X}", "to": "/dev/urandom then /dev/random", "edge": "open wrapper 0x00197FBA4", "branch_condition": "try /dev/random only when /dev/urandom open returns a negative value"},
                {"from": f"entropy helper 0x{entropy_helper:08X}", "to": "read wrapper 0x00197FDFC", "branch_condition": "after an open succeeds; success flag is true only if read return equals 16"},
                {"from": "UnityEngine.Random.get_value wrapper 0x016E6848", "to": f"resolver 0x{rng_resolver:08X}", "edge": "BL at 0x016E6874; cache at 0x016E6878; indirect BR at 0x016E6884"},
                {"from": "native internal-call registration", "to": f"get_value core 0x{native_getter:08X} and float Range core 0x{native_range:08X}", "evidence": "hash-pinned boundary evidence; wrappers route by resolver names"},
            ],
            "os_entropy_requested": {"status": "CONFIRMED_IN_CONSTRUCTOR_CODE; CONSTRUCTOR_INVOCATION_BY_INITIALIZER_HELPER_UNCONFIRMED", "requested_bytes": 16, "devices": entropy_devices, "read_wrapper_va": f"0x{read_target:08X}", "close_wrapper_va": f"0x{close_target:08X}", "qualification": "the request and branch code are present in the constructor's helper path; static evidence does not resolve whether 0x2040EC invokes the passed constructor"},
            "seed_created": {"status": "CONFIRMED_ONLY_IF_CONSTRUCTOR_PATH_RUNS_AND_READ_RETURNS_EXACTLY_16", "condition": "read return value == 16", "mechanism": "the four-word bootstrap buffer is overwritten by the OS bytes; helper returns a success flag", "fallback": "the failure path and its time/clock/counter/PID inputs are pinned; exact seed mixing remains unresolved"},
            "fallback_seed_generation": fallback["summary"],
            "unity_random_state_write": {"status": "CONFIRMED_IN_CONSTRUCTOR_SUCCESS_PATH; STARTUP_EXECUTION_UNCONFIRMED", "mechanism": "state helper initializes a four-word buffer, constructor copies it to state object, then stores the object pointer at global slot 0x0204DB88", "write_anchors": ["0x0017AC6C", "0x0017AC74"], "state_setter_api": "no managed InitState/state accessor/setter reference in bounded managed corpus"},
            "first_random_consumption": {"status": "UNCONFIRMED", "candidate": managed["candidate"], "limit": "static caller/order evidence does not order Unity lifecycle callbacks, scene callbacks, coroutines, or user-triggered events; no claim about the process's first RNG draw"},
            "raw_instruction_anchors": anchors,
            "native_internal_call_resolver": {"address": f"0x{rng_resolver:08X}", "managed_get_value_name": "UnityEngine.Random::get_value()", "cache_slot": "[X19 + 0x2E8]", "dispatch": "BR X0", "core_entry_va": f"0x{native_getter:08X}"},
        },
        "unconfirmed": [
            "whether helper 0x2040EC invokes the constructor pointer passed from initializer function 0x17AE34, and the initializer table entry's execution/order in a particular app process",
            "the actual OS entropy bytes and concrete process-start Random state",
            "the exact fallback transform and resulting four state words when either open fails or read is not exactly 16 bytes",
            "the first runtime Random call across Unity lifecycle and user interaction paths",
            "full gameplay sequence equivalence to the JavaScript prototype",
        ],
        "negative_search": {
            "managed_rng_state_api": {"pattern": RNG_API.pattern, "result": "no matches", "files": corpus},
            "metadata_random_method_range": {"source": "hash-pinned global-metadata.dat, metadata version 31", "observed_methods": ["UnityEngine.Random.Range(System.Single,System.Single)", "UnityEngine.Random.Range(System.Int32,System.Int32)", "UnityEngine.Random.RandomRangeInt(System.Int32,System.Int32)", "UnityEngine.Random.get_value()"], "range": "only methods declared on this metadata type; no state API method found", "metadata_evidence_id": boundary["rea_metadata_observation"]["metadata_summary_evidence_id"]},
            "native_module_boundary": {"modules": app_modules, "regular_file_count": len(package_files), "inventory": "reproducible regular-file scan under /Applications/建立门派.app, classifying Mach-O magic; exactly these two arm64 Mach-O files were observed (corroborated by `file`)", "coverage_limit": "negative native search anchors only UnityFramework's static code/data mapped above; no claim of absence across OS frameworks or all Unity versions"},
        },
        "tooling": {
            "rea_evidence": [
                {"evidence_id": "ev_b1783c760bfe29bb057847a766fb43e58161e7158b0e60087c0a63d012396144", "artifact": "UnityFramework Mach-O arm64", "result": "REA native-macos inspect_macho; section and segment inventory"},
                {"evidence_id": "ev_0ce789298f1d7a21ef3b742641a1d0560e9e78e937e8a08b6b0da56c03bd7d56", "artifact": "UnityFramework", "result": "REA GNU objdump symbol-scoped request rejected by installed Apple objdump (`--disassemble=0x17ac24` unsupported); nonzero exit, not used as evidence of absence"},
                {"evidence_id": "ev_1e21c9ccaee698caa7b9a67536a6871a41126908054d35ff7386079d361038fd", "artifact": "UnityFramework + global-metadata.dat", "result": "REA IL2CPP linker observed unsupported Mach-O chained pointer encoding; partial observation only"},
            ],
            "deep_provider_availability": {"ghidra": "unavailable: JDK ownership probe timed out", "hopper": "unavailable: launcher missing", "ida": "unavailable: not configured", "kuna": "unavailable: not configured"},
            "raw_word_source": "hash-pinned UnityFramework bytes; VA=file offset for __TEXT because REA reports vmaddr=0/fileoff=0",
        },
        "source_tool_output_sha256": {
            "sources": {},
            "tools": {},
            "output_sha256_scope": "SHA-256 over canonical UTF-8 JSON serialization with this output_sha256 field omitted; sorted keys, compact separators, no trailing newline",
        },
    }

    sources = [FRAMEWORK, APP_EXECUTABLE, METADATA, BOUNDARY, REA_MACHO, RNG_MODULE, ROOT / "scripts/analyze_native_unity_rng_boundary.py", APP_CSHARP / "root.txt", APP_CSHARP / "person.txt", APP_CSHARP / "dns.txt", APP_CSHARP / "root_NestedType___c__DisplayClass322_0.txt"]
    report["source_tool_output_sha256"]["sources"] = {p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p): file_sha(p) for p in sources}
    tool_paths = [Path(sys.executable), Path("/usr/bin/file"), Path("/Library/Developer/CommandLineTools/usr/bin/llvm-otool"), Path("/Library/Developer/CommandLineTools/usr/bin/llvm-nm"), Path("/Library/Developer/CommandLineTools/usr/bin/llvm-objdump")]
    report["source_tool_output_sha256"]["tools"] = {str(p): file_sha(p) for p in tool_paths if p.is_file()}
    report["source_tool_output_sha256"]["analyzer_sha256"] = file_sha(Path(__file__).resolve())
    report["source_tool_output_sha256"]["managed_corpus_sha256"] = {x["root"]: x["sha256"] for x in corpus}
    canonical = json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    report["source_tool_output_sha256"]["output_sha256"] = sha256(canonical)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"PASS: {OUTPUT.relative_to(ROOT)}")
    print(f"UnityFramework SHA-256: {EXPECTED[FRAMEWORK]}")
    print(f"Report canonical SHA-256: {report['source_tool_output_sha256']['output_sha256']}")
    print(f"Random callsite audit: {managed['global_callsite_summary']['calls']} calls / {managed['global_callsite_summary']['methods']} methods")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # fail closed; no partial report should be accepted
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
