#!/usr/bin/env python3
"""Map the shipped client's static API boundary without contacting a server."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))

from decode_native_retarspeed_literals import scan_literal_references  # noqa: E402
from extract_static_game_data import (  # noqa: E402
    EXPECTED_METADATA_SHA256,
    EXPECTED_UNITY_SHA256,
    METADATA,
    UNITY,
    file_offset_for_va,
    macho_segments,
)

ISIL_DIR = PROJECT / ".research-cache/cpp2il-isil/IsilDump/Assembly-CSharp"
ROOT_ISIL = ISIL_DIR / "root.txt"
DNS_ISIL = ISIL_DIR / "dns.txt"
GETPOST_ISIL = ISIL_DIR / "root_NestedType__getpost_d__408.txt"
GETPOST_NOWAIT_ISIL = ISIL_DIR / "root_NestedType__getpostnowait_d__409.txt"
DNS_CS = PROJECT / ".research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs"
OUTPUT = PROJECT / "research/evidence/native-backend-boundaries-analysis.json"

EXPECTED_INPUT_HASHES = {
    "root_isil": "04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4",
    "dns_isil": "d362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28",
    "getpost_isil": "2baf4ae550c5803116099e619b5e25b7137634eba3a4dd5b2bddfa71c05f243b",
    "getpostnowait_isil": "27d1f04836bf1b615eeceba22e4b960ada12c054628f21d669333abf51ec0d5c",
    "dns_cs": "12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701",
}

METHODS = {
    "root.canFailoverEndpoint": {
        "path": ROOT_ISIL,
        "signature": "System.Boolean canFailoverEndpoint(System.String url0)",
        "start": 0x00BDD008,
        "end": 0x00BDD0C4,
        "sha256": "198d52d5a9833c7754ca5614c640e4e45f8e14d9f26b59461844274954a3fb16",
    },
    "root.tryUseBackupApi": {
        "path": ROOT_ISIL,
        "signature": "System.Boolean tryUseBackupApi(UnityEngine.Networking.UnityWebRequest www, System.Boolean signatureFailure = False)",
        "start": 0x00BDD0C4,
        "end": 0x00BDD214,
        "sha256": "4c0c6d2ad090b623a2447ba2d8762d9eb3197b8259d6772a59da00e950e27a60",
    },
    "root.verifyServerResponse": {
        "path": ROOT_ISIL,
        "signature": "System.Boolean verifyServerResponse(UnityEngine.Networking.UnityWebRequest www, System.String requestNonce, System.String responseBody, System.Boolean requestWasPrimary)",
        "start": 0x00BDD214,
        "end": 0x00BDD334,
        "sha256": "320d312811c10cf0509f79c780dadec37d02fe77d04972174a8aef58494690d7",
    },
    "dns.TryUseBackupMyUrl": {
        "path": DNS_ISIL,
        "signature": "System.Boolean TryUseBackupMyUrl()",
        "start": 0x00B2AFFC,
        "end": 0x00B2B0B0,
        "sha256": "695454aec2e71c6fad05b1d212e03315e7c4d27ad031dc178a539706d9b6dd22",
    },
    "dns..cctor": {
        "path": DNS_ISIL,
        "signature": "System.Void .cctor()",
        "start": 0x00B2D4BC,
        "end": 0x00B33100,
        "sha256": "c3fd398df7affc5ffbd40c64305ecf1801b6d8951bc84e06871aa7206ec57490",
    },
    "root.<getpost>d__408.MoveNext": {
        "path": GETPOST_ISIL,
        "signature": "System.Boolean MoveNext()",
        "start": 0x00BFB9C8,
        "end": 0x00BFC52C,
        "sha256": "7d458376e3b639913aa4e09becc760f958e00c639bd43ef44a567e7fa2d4ec11",
    },
    "root.<getpostnowait>d__409.MoveNext": {
        "path": GETPOST_NOWAIT_ISIL,
        "signature": "System.Boolean MoveNext()",
        "start": 0x00BFC5AC,
        "end": 0x00BFCE6C,
        "sha256": "2ec926dc9c2d43614bd5168a2ffeaa723a7d93be311a71b843700fed8eeda5a5",
    },
}

EXPECTED_URLS = {
    "https://hydrozoadata.felisworks.com/hydrozoa/games/bac/bac/": 10539,
    "https://bac.felisworks.com:14433/bac/": 10533,
}
EXPECTED_ROUTES = {
    ("canFailoverEndpoint", "mycheck_google.php", 11314),
    ("canFailoverEndpoint", "mycheck_ios.php", 11315),
    ("canFailoverEndpoint", "mycheck_ios_v2.php", 11316),
    ("qsavegame", "geterr.php", 10295),
    ("ReportSaveErrorSafely", "geterr.php", 10295),
    ("al4", "getv1.php", 10303),
    ("buydrug", "buydrug.php", 8816),
    ("changepw", "changepw.php", 8875),
    ("deleteaccount", "deleteaccount.php", 9321),
    ("entersignin", "signin.php", 12114),
    ("entersignup", "signup.php", 12122),
    ("getpost1", "geterr.php", 10295),
    ("getv", "getv1.php", 10303),
    ("getv1", "getv1.php", 10303),
    ("posterr", "geterr.php", 10295),
    ("signinpost", "signin.php", 12114),
    ("signuppost", "signup.php", 12122),
    ("tocheck1", "mycheck_google.php", 11314),
    ("tocheck1", "mycheck_ios_v2.php", 11316),
    ("useitem1", "useitemv.php", 12900),
}

EXPECTED_DNS_FIELDS = {"0x0": "myurl", "0x8": "myurl0", "0x10": "myurl1"}
REQUEST_HEADER = ("X-Hydrozoa-Request-Nonce", 7908)
RESPONSE_HEADERS = {
    "X-Hydrozoa-Response-Nonce": 7909,
    "X-Hydrozoa-Response-Signature": 7910,
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_method(path: Path, signature: str) -> tuple[str, list[tuple[int, str]]]:
    text = path.read_text(encoding="utf-8")
    headers = list(re.finditer(r"^Method: (.*)$", text, re.M))
    matches = [index for index, match in enumerate(headers) if match.group(1) == signature]
    if len(matches) != 1:
        raise ValueError(f"expected one method {signature!r} in {path.name}, found {len(matches)}")
    index = matches[0]
    start = headers[index].start()
    end = headers[index + 1].start() if index + 1 < len(headers) else len(text)
    body = text[start:end]
    instructions = []
    for line in body.splitlines():
        match = re.match(r"\s*0x([0-9a-fA-F]+)\s+(.*)$", line)
        if match:
            instructions.append((int(match.group(1), 16), match.group(2).strip()))
    if not instructions:
        raise ValueError(f"method {signature!r} has no addressed native instructions")
    return body, instructions


def parse_objdump(text: str) -> dict[int, dict[str, str]]:
    result = {}
    for line in text.splitlines():
        match = re.match(r"\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+)$", line, re.I)
        if match:
            address = int(match.group(1), 16)
            mnemonic = match.group(3).split(";", 1)[0].split("<", 1)[0].strip().lower()
            mnemonic = re.sub(r"\s+", " ", mnemonic)
            result[address] = {"word": match.group(2).lower(), "mnemonic": mnemonic}
    return result


def verify_raw_method(binary: bytes, segments: list, label: str, spec: dict) -> dict:
    output = subprocess.run(
        [
            "xcrun", "llvm-objdump", "--arch=arm64", "--disassemble",
            f"--start-address=0x{spec['start']:x}",
            f"--stop-address=0x{spec['end']:x}", str(UNITY),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    instructions = parse_objdump(output.stdout)
    addresses = list(range(spec["start"], spec["end"], 4))
    if sorted(instructions) != addresses:
        raise ValueError(f"{label} native instruction window is incomplete")
    file_offset = file_offset_for_va(segments, spec["start"], spec["end"] - spec["start"])
    body = binary[file_offset:file_offset + spec["end"] - spec["start"]]
    decoded = b"".join(int(instructions[address]["word"], 16).to_bytes(4, "little") for address in addresses)
    if decoded != body:
        raise ValueError(f"{label} llvm-objdump words do not round-trip to UnityFramework bytes")
    actual_hash = sha256(body)
    if actual_hash != spec["sha256"]:
        raise ValueError(f"{label} raw body hash changed: {actual_hash}")
    return {
        "entry": hex(spec["start"]),
        "end_exclusive": hex(spec["end"]),
        "instruction_count": len(addresses),
        "native_body_sha256": actual_hash,
        "raw_instruction_roundtrip": True,
    }


def unique_literal_references(binary: bytes, metadata: bytes, segments: list,
                              instructions: list[tuple[int, str]]) -> list[dict]:
    refs = scan_literal_references(binary, metadata, segments, instructions)
    unique = {}
    for ref in refs:
        key = (ref["value"], ref["literal_index"])
        unique.setdefault(key, {
            "value": ref["value"],
            "literal_index": ref["literal_index"],
            "storage_address": ref["storage_address"],
            "reference_instruction": ref["reference_instructions"][0],
        })
    return sorted(unique.values(), key=lambda row: (row["value"], row["literal_index"]))


def main() -> None:
    binary = UNITY.read_bytes()
    metadata = METADATA.read_bytes()
    dns_cs_bytes = DNS_CS.read_bytes()
    input_files = {
        "unityframework": (UNITY, EXPECTED_UNITY_SHA256),
        "global_metadata": (METADATA, EXPECTED_METADATA_SHA256),
        **{key: (path, expected) for key, path, expected in [
            ("root_isil", ROOT_ISIL, EXPECTED_INPUT_HASHES["root_isil"]),
            ("dns_isil", DNS_ISIL, EXPECTED_INPUT_HASHES["dns_isil"]),
            ("getpost_isil", GETPOST_ISIL, EXPECTED_INPUT_HASHES["getpost_isil"]),
            ("getpostnowait_isil", GETPOST_NOWAIT_ISIL, EXPECTED_INPUT_HASHES["getpostnowait_isil"]),
            ("dns_cs", DNS_CS, EXPECTED_INPUT_HASHES["dns_cs"]),
        ]},
    }
    input_hashes = {}
    for name, (path, expected) in input_files.items():
        actual = sha256(path.read_bytes())
        if actual != expected:
            raise ValueError(f"{name} SHA-256 changed: expected {expected}, got {actual}")
        input_hashes[name] = actual

    segments = macho_segments(binary)
    method_bodies = {}
    method_results = {}
    for label, spec in METHODS.items():
        body, instructions = read_method(spec["path"], spec["signature"])
        if min(address for address, _ in instructions) != spec["start"] or max(address for address, _ in instructions) + 4 != spec["end"]:
            raise ValueError(f"{label} ISIL range does not match pinned native range")
        method_hash = sha256(body.encode("utf-8"))
        method_bodies[label] = (body, instructions)
        method_results[label] = {
            **verify_raw_method(binary, segments, label, spec),
            "isil_body_sha256": method_hash,
        }

    root_body = ROOT_ISIL.read_text(encoding="utf-8")
    root_headers = list(re.finditer(r"^Method: (.*)$", root_body, re.M))
    route_refs = []
    for index, match in enumerate(root_headers):
        end = root_headers[index + 1].start() if index + 1 < len(root_headers) else len(root_body)
        method_body = root_body[match.start():end]
        instructions = []
        for line in method_body.splitlines():
            instruction = re.match(r"\s*0x([0-9a-fA-F]+)\s+(.*)$", line)
            if instruction:
                instructions.append((int(instruction.group(1), 16), instruction.group(2).strip()))
        if not instructions:
            continue
        method_name = match.group(1).split("(", 1)[0].split()[-1]
        for ref in unique_literal_references(binary, metadata, segments, instructions):
            if ref["value"].endswith(".php"):
                route_refs.append((method_name, ref["value"], ref["literal_index"], ref))
    route_pairs = sorted({(method, route, index) for method, route, index, _ in route_refs})
    if set(route_pairs) != EXPECTED_ROUTES:
        missing = sorted(EXPECTED_ROUTES - set(route_pairs))
        extra = sorted(set(route_pairs) - EXPECTED_ROUTES)
        raise ValueError(f"root PHP route inventory changed; missing={missing}, extra={extra}")

    dns_body, dns_instructions = read_method(DNS_ISIL, "System.Void .cctor()")
    dns_literals = unique_literal_references(binary, metadata, segments, dns_instructions)
    urls = {row["value"]: row["literal_index"] for row in dns_literals if row["value"].startswith("https://")}
    if urls != EXPECTED_URLS:
        raise ValueError(f"dns endpoint literals changed: {urls}")
    url_storage = {row["value"]: row["storage_address"] for row in dns_literals if row["value"].startswith("https://")}
    expected_url_storage = {
        "https://hydrozoadata.felisworks.com/hydrozoa/games/bac/bac/": "0x1e6cbe8",
        "https://bac.felisworks.com:14433/bac/": "0x1e6cbb8",
    }
    if url_storage != expected_url_storage:
        raise ValueError(f"dns endpoint literal storage changed: {url_storage}")
    backup_body, backup_instructions = method_bodies["dns.TryUseBackupMyUrl"]
    backup_literals = unique_literal_references(binary, metadata, segments, backup_instructions)
    if {row["value"]: row["literal_index"] for row in backup_literals} != {"https://bac.felisworks.com:14433/bac/": 10533}:
        raise ValueError("backup-url switch no longer references the pinned backup URL")

    dns_fields = {
        f"0x{int(offset, 16):X}": name
        for name, offset in re.findall(r"public static string (\w+); //Field offset: 0x([0-9A-Fa-f]+)", dns_cs_bytes.decode("utf-8"))
    }
    if {offset: dns_fields.get(offset) for offset in EXPECTED_DNS_FIELDS} != EXPECTED_DNS_FIELDS:
        raise ValueError("dns.myurl field layout changed")

    excluded_refs = unique_literal_references(
        binary, metadata, segments, method_bodies["root.canFailoverEndpoint"][1]
    )
    excluded_routes = sorted(row["value"] for row in excluded_refs if row["value"].endswith(".php"))
    if excluded_routes != ["mycheck_google.php", "mycheck_ios.php", "mycheck_ios_v2.php"]:
        raise ValueError(f"canFailoverEndpoint route exclusion set changed: {excluded_routes}")

    request_header = None
    request_calls = {}
    coroutine_calls = {}
    required_calls = {
        "WWWForm..ctor",
        "WWWForm.AddField",
        "UnityWebRequest.Post",
        "ApiResponseSignature.CreateNonce",
        "UnityWebRequest.SetRequestHeader",
        "UnityWebRequest.SendWebRequest",
        "root.verifyServerResponse",
        "root.canFailoverEndpoint",
        "root.tryUseBackupApi",
    }
    for label, path in [("getpost", GETPOST_ISIL), ("getpostnowait", GETPOST_NOWAIT_ISIL)]:
        body, instructions = read_method(path, "System.Boolean MoveNext()")
        calls = sorted({
            match.group(1).strip()
            for line in body.splitlines()
            if (match := re.match(r"\s*\d+\s+Call(?:Virt)? ([^,]+)", line))
        })
        missing = required_calls - set(calls)
        if missing:
            raise ValueError(f"{label} request coroutine lacks required API calls: {sorted(missing)}")
        coroutine_calls[label] = calls
        refs = unique_literal_references(binary, metadata, segments, instructions)
        header_refs = [row for row in refs if row["value"] == REQUEST_HEADER[0]]
        if not any(row["literal_index"] == REQUEST_HEADER[1] for row in header_refs):
            raise ValueError(f"{label} request nonce header literal is missing")
        request_header = {
            "name": REQUEST_HEADER[0],
            "literal_index": REQUEST_HEADER[1],
        }

    verify_body, verify_instructions = method_bodies["root.verifyServerResponse"]
    verify_refs = unique_literal_references(binary, metadata, segments, verify_instructions)
    response_headers = {
        row["value"]: row["literal_index"] for row in verify_refs if row["value"].startswith("X-Hydrozoa-Response-")
    }
    if response_headers != RESPONSE_HEADERS or "ApiResponseSignature.Verify" not in verify_body:
        raise ValueError("server response signature verification anchors changed")

    # The initializer's store window is decoded independently from its method ISIL.
    init_start, init_end = 0x00B2DD50, 0x00B2DD98
    init_output = subprocess.run(
        ["xcrun", "llvm-objdump", "--arch=arm64", "--disassemble",
         f"--start-address=0x{init_start:x}", f"--stop-address=0x{init_end:x}", str(UNITY)],
        check=True, capture_output=True, text=True,
    )
    init_instructions = parse_objdump(init_output.stdout)
    init_addresses = list(range(init_start, init_end, 4))
    if sorted(init_instructions) != init_addresses:
        raise ValueError("dns.myurl initializer store window is incomplete")
    init_file_offset = file_offset_for_va(segments, init_start, init_end - init_start)
    init_bytes = binary[init_file_offset:init_file_offset + init_end - init_start]
    init_decoded = b"".join(int(init_instructions[address]["word"], 16).to_bytes(4, "little") for address in init_addresses)
    if init_decoded != init_bytes:
        raise ValueError("dns.myurl initializer disassembly does not round-trip to target bytes")
    base_start, base_end = 0x00B2D4E0, 0x00B2D4F0
    base_output = subprocess.run(
        ["xcrun", "llvm-objdump", "--arch=arm64", "--disassemble",
         f"--start-address=0x{base_start:x}", f"--stop-address=0x{base_end:x}", str(UNITY)],
        check=True, capture_output=True, text=True,
    )
    base_instructions = parse_objdump(base_output.stdout)
    base_addresses = list(range(base_start, base_end, 4))
    if sorted(base_instructions) != base_addresses:
        raise ValueError("dns URL literal-register window is incomplete")
    base_file_offset = file_offset_for_va(segments, base_start, base_end - base_start)
    base_bytes = binary[base_file_offset:base_file_offset + base_end - base_start]
    base_decoded = b"".join(int(base_instructions[address]["word"], 16).to_bytes(4, "little") for address in base_addresses)
    if base_decoded != base_bytes:
        raise ValueError("dns URL literal-register disassembly does not round-trip to target bytes")
    expected_base_registers = {
        0x00B2D4E0: "adrp x28, 0x1e6c000",
        0x00B2D4E4: "add x28, x28, #0xbe8",
        0x00B2D4E8: "adrp x19, 0x1e6c000",
        0x00B2D4EC: "add x19, x19, #0xbb8",
    }
    for address, expected in expected_base_registers.items():
        actual = base_instructions[address]["mnemonic"]
        if actual != expected:
            raise ValueError(f"dns base URL literal register changed at {address:#x}: {actual}")
    expected_assignments = {
        0x00B2DD50: "ldr x1, [x28]",
        0x00B2DD64: "str x1, [x0]",
        0x00B2DD6C: "ldr x1, [x28]",
        0x00B2DD7C: "str x1, [x0, #0x8]!",
        0x00B2DD84: "ldr x1, [x19]",
        0x00B2DD90: "str x1, [x0, #0x10]!",
    }
    for address, expected in expected_assignments.items():
        actual = init_instructions[address]["mnemonic"]
        if actual != expected:
            raise ValueError(f"dns static URL field assignment changed at {address:#x}: {actual}")

    report = {
        "status": "PARTIAL_STATIC_BACKEND_BOUNDARY_MAPPED",
        "target": {"bundle_id": "com.hydrozoa.bac", "version": "1.368", "build": "4"},
        "scope": {
            "network_requests_sent": 0,
            "external_behavior_status": "NOT VERIFIED",
            "description": "Static client configuration and request-control flow only; no endpoint was contacted.",
        },
        "input_hashes": input_hashes,
        "api_bases": [
            {
                "role": "primary",
                "url": "https://hydrozoadata.felisworks.com/hydrozoa/games/bac/bac/",
                "metadata_literal_index": 10539,
                "initializer_register": "x28",
                "initial_fields": ["dns.myurl", "dns.myurl0"],
                "mutable_field_note": "dns.myurl is switched to the backup base on the first eligible failover.",
            },
            {
                "role": "backup",
                "url": "https://bac.felisworks.com:14433/bac/",
                "metadata_literal_index": 10533,
                "initializer_register": "x19",
                "initial_fields": ["dns.myurl1"],
                "failover_write_field": "dns.myurl",
            },
        ],
        "dns_url_fields": {
            "fields": [{"name": name, "offset": offset} for offset, name in EXPECTED_DNS_FIELDS.items()],
            "initializer_literal_registers": {
                "start": hex(base_start),
                "end_exclusive": hex(base_end),
                "native_body_sha256": sha256(base_bytes),
                "instructions": {hex(address): mnemonic for address, mnemonic in expected_base_registers.items()},
            },
            "initializer_store_window": {
                "start": hex(init_start),
                "end_exclusive": hex(init_end),
                "native_body_sha256": sha256(init_bytes),
                "assignments": {hex(address): mnemonic for address, mnemonic in expected_assignments.items()},
            },
            "backup_switch": {
                "method": "dns.TryUseBackupMyUrl",
                "method_native_body_sha256": method_results["dns.TryUseBackupMyUrl"]["native_body_sha256"],
                "backup_literal": "https://bac.felisworks.com:14433/bac/",
                "literal_index": 10533,
                "static_semantics": "If myurl was not already equal to the backup URL, write the backup URL to myurl and return true; if already equal, return false.",
            },
        },
        "php_route_references": [
            {"method": method, "route": route, "metadata_literal_index": index}
            for method, route, index in route_pairs
        ],
        "failover_policy": {
            "method": "root.canFailoverEndpoint",
            "excluded_routes": excluded_routes,
            "static_semantics": "Returns false when url0 equals any of the three listed routes; otherwise the final String inequality result is returned.",
            "native_body_sha256": method_results["root.canFailoverEndpoint"]["native_body_sha256"],
        },
        "backup_retry_conditions": {
            "method": "root.tryUseBackupApi",
            "native_body_sha256": method_results["root.tryUseBackupApi"]["native_body_sha256"],
            "static_semantics": [
                "Returns false for a null UnityWebRequest.",
                "For a non-null request, a true signatureFailure argument enters the backup-switch path.",
                "Otherwise, the method enters that path when UnityWebRequest.result equals numeric value 2 or responseCode is at least 500.",
                "The backup-switch path returns false if dns.TryUseBackupMyUrl reports that the URL was already switched; after a successful switch it logs a warning and returns true.",
            ],
            "coroutine_gate": "Both getpost coroutines call root.canFailoverEndpoint(url) before root.tryUseBackupApi(request, signatureFailure).",
        },
        "request_integrity": {
            "request_header": request_header,
            "response_headers": [{"name": name, "metadata_literal_index": index} for name, index in RESPONSE_HEADERS.items()],
            "verifier": "ApiResponseSignature.Verify(responseBody, requestNonce, responseNonceHeader, responseSignatureHeader)",
            "primary_only": "When requestWasPrimary is false, the method returns true without reading response headers or invoking the signature verifier.",
            "failure_behavior": "The verifier logs a warning and returns false when verification fails.",
            "native_body_sha256": method_results["root.verifyServerResponse"]["native_body_sha256"],
        },
        "coroutine_call_chains": coroutine_calls,
        "native_methods": method_results,
        "unverified": [
            "Server availability, response bodies, authentication acceptance, account operations, purchases, and transaction side effects.",
            "Whether each route currently exists or returns the historically expected data.",
            "Original-runtime request scheduling, retry timing, and user-visible output under controlled network conditions.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"verified {len(route_pairs)} method/route references, {len(EXPECTED_URLS)} API bases, signed-response/failover anchors -> {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
