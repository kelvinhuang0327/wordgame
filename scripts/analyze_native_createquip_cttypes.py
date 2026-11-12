#!/usr/bin/env python3
"""Resolve root.cttypes initialization, native consumers, and fixed values.

The UnityFramework identity check is deliberately the first evidence gate.
The analyzer reads only the installed build and hash-pinned static project
evidence; it never launches the app or reads user saves.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
UNITY = Path('/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework')
METADATA = Path('/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat')
ROOT_DUMP = PROJECT / '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt'
ROOT_CS = PROJECT / '.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs'
SCENE_REPORT = PROJECT / 'research/evidence/native-scene-startup-binding-analysis.json'
OUTPUT = PROJECT / 'research/evidence/native-createquip-cttypes-analysis.json'

UNITY_SHA256 = '4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a'
PINNED = {
    'global-metadata.dat': ('/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat',
                            '378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e'),
    'root.txt': ('.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt',
                 '04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4'),
    'root.cs': ('.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs',
                '99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15'),
    'native-scene-startup-binding-analysis.json': ('research/evidence/native-scene-startup-binding-analysis.json',
                                                   'f556502f61d1e2166732bd6a6c659c47fe03c60a742fe296cab0c1c39f10d921'),
}

CTOR = 'System.Void .ctor()'
CREATEQUIP = 'equip createquip(System.Int32 lv, System.Int32 maker, System.Int32 type0 = -1)'
ANCHORS = {
    0xBE1578: 'LDR X0, [X27]',
    0xBE157C: 'MOVZ W1, 0x5',
    0xBE1580: 'BL 0xA549C4',
    0xBE1588: 'ADRP X8, 0x1E57000',
    0xBE158C: 'ADD X8, X8, 0xB8',
    0xBE1590: 'LDR X1, [X8]',
    0xBE1598: 'BL 0xE86EB0',
    0xBE159C: 'STR X20, [X19 + 0x170]',
    0xB76CF8: 'MOVZ W8, 0xAE14',
    0xB76CFC: 'MOVK W8, 0x409F0000',
    0xB76D0C: 'BL 0x16E6724',
    0xB76D10: 'FCVTZS W8, S0',
    0xB76D2C: 'CSEL W28, W8, W22, EQ',
    0xB76DB0: 'LDR X8, [X19 + 0x170]',
    0xB76DB8: 'LDR W9, [X8 + 0x18]',
    0xB76DBC: 'CMP W28, W9',
    0xB76DCC: 'ADD X8, X8, X20, 0x2, LSL',
    0xB76DD0: 'LDR S1, [X8 + 0x20]',
    0xB76DDC: 'BL 0x16E6724',
    0xB76DE0: 'FCVTZS W8, S0',
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def u32(data: bytes, va: int) -> int:
    return struct.unpack_from('<I', data, va)[0]


def u64(data: bytes, offset: int) -> int:
    return struct.unpack_from('<Q', data, offset)[0]


def method_body(text: str, signature: str) -> str:
    marker = f'Method: {signature}'
    require(text.count(marker) == 1, f'expected one Cpp2IL method block: {signature}')
    begin = text.index(marker)
    end = text.find('\nMethod: ', begin + len(marker))
    return text[begin:end if end >= 0 else None]


def instructions(body: str) -> dict[int, str]:
    return {int(m.group(1), 16): m.group(2).strip()
            for m in re.finditer(r'^\s*(0x[0-9A-Fa-f]+)\s+(.+)$', body, re.M)}


def field_rva_defaults(metadata: bytes, tables: dict[int, tuple[int, int]]) -> dict[int, list[tuple[int, int]]]:
    offset, size = tables[7]
    require(size % 12 == 0, 'IL2CPP FieldRVA table stride changed')
    result: dict[int, list[tuple[int, int]]] = {}
    for row in range(size // 12):
        field_index, _type_index, data_index = struct.unpack_from('<iii', metadata, offset + row * 12)
        if data_index >= 0:
            result.setdefault(field_index, []).append((_type_index, data_index))
    return result


def llvm_decode(binary_path: Path, binary: bytes, begin: int, end: int, tool: str) -> dict[int, dict]:
    run = subprocess.run([tool, '--disassemble', f'--start-address=0x{begin:x}',
                          f'--stop-address=0x{end:x}', str(binary_path)],
                         check=True, capture_output=True, text=True)
    found: dict[int, dict] = {}
    for match in re.finditer(r'^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+)$', run.stdout, re.M):
        va, word = int(match.group(1), 16), int(match.group(2), 16)
        require(word == u32(binary, va), f'LLVM/raw instruction word mismatch at 0x{va:X}')
        found[va] = {'address': f'0x{va:08X}', 'word': f'0x{word:08X}',
                     'llvm': re.sub(r'\s+', ' ', match.group(3).strip())}
    require(set(found) == set(range(begin, end, 4)),
            f'LLVM failed to decode complete anchor interval 0x{begin:X}-0x{end:X}')
    return found


def adrp_target(binary: bytes, pc: int, rd: int) -> int:
    word = u32(binary, pc)
    require(word & 0x9F000000 == 0x90000000 and word & 31 == rd,
            f'0x{pc:X} is not ADRP X{rd}: 0x{word:08X}')
    imm = (((word >> 5) & 0x7FFFF) << 2) | ((word >> 29) & 3)
    signed = imm - (1 << 21) if imm & (1 << 20) else imm
    return (pc & ~0xFFF) + (signed << 12)


def add_imm(binary: bytes, pc: int, rd: int, rn: int) -> int:
    word = u32(binary, pc)
    require(word & 0xFFC00000 == 0x91000000 and (word & 31) == rd and ((word >> 5) & 31) == rn,
            f'0x{pc:X} is not ADD X{rd}, X{rn}, immediate: 0x{word:08X}')
    immediate = (word >> 10) & 0xFFF
    return immediate << (12 if (word >> 22) & 1 else 0)


def branch_target(binary: bytes, pc: int) -> int:
    word = u32(binary, pc)
    require(word >> 26 == 0b100101, f'0x{pc:X} is not a direct ARM64 BL: 0x{word:08X}')
    immediate = word & 0x03FFFFFF
    signed = immediate - (1 << 26) if immediate & (1 << 25) else immediate
    return pc + (signed << 2)


def main() -> int:
    # Mandatory first gate: no address-based read, source parsing, or output write before this.
    binary = UNITY.read_bytes()
    actual_unity_hash = sha256(binary)
    if actual_unity_hash != UNITY_SHA256:
        print(f'FAIL: UnityFramework SHA-256 mismatch: {actual_unity_hash}', file=sys.stderr)
        return 2

    sys.path.insert(0, str(PROJECT / 'scripts'))
    from extract_static_game_data import (  # noqa: E402
        METADATA_REGISTRATION_VA, decode_field_rva, file_offset_for_va,
        macho_segments, metadata_tables,
    )

    source_data = {'UnityFramework': binary}
    source_paths = {'UnityFramework': str(UNITY)}
    for name, (path, expected) in PINNED.items():
        data = (PROJECT / path).read_bytes() if not Path(path).is_absolute() else Path(path).read_bytes()
        actual = sha256(data)
        require(actual == expected, f'{name} SHA-256 changed: expected {expected}, got {actual}')
        source_data[name] = data
        source_paths[name] = path

    require(struct.unpack_from('<I', binary)[0] == 0xFEEDFACF, 'expected little-endian Mach-O 64')
    root_text = source_data['root.txt'].decode('utf-8')
    root_cs = source_data['root.cs'].decode('utf-8')
    ctor = instructions(method_body(root_text, CTOR))
    creator = instructions(method_body(root_text, CREATEQUIP))
    require('private Single[] cttypes; //Field offset: 0x170' in root_cs,
            'root.cttypes declaration or native field offset changed')
    require(ctor.get(0xBE157C) == 'MOVZ W1, 0x5' and ctor.get(0xBE1598) == 'BL 0xE86EB0'
            and ctor.get(0xBE159C) == 'STR X20, [X19 + 0x170]',
            'root..ctor no longer creates, initializes, and stores the five-element cttypes array')
    require(creator.get(0xB76DB0) == 'LDR X8, [X19 + 0x170]'
            and creator.get(0xB76DD0) == 'LDR S1, [X8 + 0x20]',
            'root.createquip no longer reads cttypes[category] at the expected sites')
    require(branch_target(binary, 0xB76D0C) == 0x16E6724
            and branch_target(binary, 0xB76DDC) == 0x16E6724,
            'raw category/subtype calls no longer target UnityEngine.Random.Range(float,float)')
    require(u32(binary, 0xB76CF8) == 0x5295C288
            and u32(binary, 0xB76CFC) == 0x72A813E8,
            'raw category upper-bound constant no longer decodes to float32 4.99')

    # Resolve the exact InitializeArray FieldInfo from raw ADRP/ADD/LDR code and
    # follow FieldRef -> FieldDef -> FieldRVA using the pinned global metadata.
    field_page = adrp_target(binary, 0xBE1588, 8)
    field_slot = field_page + add_imm(binary, 0xBE158C, 8, 8)
    require(field_page == 0x1E57000 and field_slot == 0x1E570B8,
            'cttypes FieldInfo global slot changed')
    segments = macho_segments(binary)
    metadata = source_data['global-metadata.dat']
    tables = metadata_tables(metadata)
    registration = file_offset_for_va(segments, METADATA_REGISTRATION_VA, 16 * 8)
    type_list_va = u64(binary, registration + 7 * 8) & 0xFFFFFFFFF
    field_rva = decode_field_rva(binary, metadata, segments, tables, type_list_va,
                                 field_rva_defaults(metadata, tables), field_slot)
    require(field_rva.get('status') == 'resolved'
            and field_rva.get('declaring_type') == '<PrivateImplementationDetails>'
            and field_rva.get('length_bytes') == 20
            and field_rva.get('field_name_matches_blob_sha256') is True,
            f'cttypes FieldRVA did not resolve uniquely: {field_rva}')
    values = list(struct.unpack('<5f', bytes.fromhex(field_rva['blob_hex'])))
    expected_values = [3.990000009536743] * 4 + [5.989999771118164]
    require(values == expected_values, f'cttypes values changed: {values}')

    # Census every non-stack access to the field offset in root's generated methods.
    field_accesses = []
    for method_match in re.finditer(r'^Method: (.+)$([\s\S]*?)(?=^Method: |\Z)', root_text, re.M):
        signature, body = method_match.group(1), method_match.group(2)
        for line in body.splitlines():
            insn = re.match(r'^\s*(0x[0-9A-Fa-f]+)\s+(.+)$', line)
            if insn and re.search(r'\[[XW](?:[0-9]|[12][0-9]|30) \+ 0x170\]', insn.group(2)):
                field_accesses.append({'method': signature, 'address': f'0x{int(insn.group(1),16):08X}',
                                       'instruction': insn.group(2).strip()})
    field_accesses.sort(key=lambda item: int(item['address'], 16))
    require(field_accesses == [
        {'method': CREATEQUIP, 'address': '0x00B76DB0', 'instruction': 'LDR X8, [X19 + 0x170]'},
        {'method': CTOR, 'address': '0x00BE159C', 'instruction': 'STR X20, [X19 + 0x170]'},
    ], f'root.cttypes field access census changed: {field_accesses}')

    # Independently disassemble every evidence interval with Apple's LLVM tool.
    tool = subprocess.run(['xcrun', '--find', 'llvm-objdump'], check=True,
                          capture_output=True, text=True).stdout.strip()
    intervals = [(0xBE1578, 0xBE15A0), (0xB76CF8, 0xB76D30), (0xB76DB0, 0xB76DE4)]
    disassembly = {}
    for begin, end in intervals:
        disassembly.update(llvm_decode(binary_path=UNITY, binary=binary, begin=begin, end=end, tool=tool))
    for address, expected in ANCHORS.items():
        # Cpp2IL's symbolic ADRP target is stale at BE1588; raw decode and LLVM
        # are authoritative for the global address, while other anchors match.
        cpp = ctor.get(address) if address >= 0xBE0000 else creator.get(address)
        if address == 0xBE1588:
            require(cpp == 'ADRP X8, 0x1276000', 'Cpp2IL ctor anchor changed unexpectedly')
        else:
            require(cpp == expected, f'Cpp2IL anchor changed at 0x{address:X}: {cpp!r}')
    # Confirm key disassembly semantics and raw words, rather than trusting text dumps.
    for address in (0xBE157C, 0xBE1580, 0xBE1588, 0xBE158C, 0xBE1590, 0xBE1598, 0xBE159C,
                    0xB76CF8, 0xB76CFC, 0xB76D0C, 0xB76D10, 0xB76D2C, 0xB76DB0,
                    0xB76DB8, 0xB76DBC, 0xB76DCC, 0xB76DD0, 0xB76DDC, 0xB76DE0):
        require(address in disassembly, f'LLVM did not produce raw anchor 0x{address:X}')
    require(disassembly[0xBE1588]['llvm'].startswith('adrp x8, 0x1e57000')
            and disassembly[0xBE159C]['llvm'].startswith('str x20, [x19, #0x170]')
            and disassembly[0xB76DB0]['llvm'].startswith('ldr x8, [x19, #0x170]')
            and disassembly[0xB76D0C]['llvm'].startswith('bl 0x16e6724')
            and disassembly[0xB76DDC]['llvm'].startswith('bl 0x16e6724')
            and disassembly[0xB76D10]['llvm'].startswith('fcvtzs w8, s0')
            and disassembly[0xB76DE0]['llvm'].startswith('fcvtzs w8, s0'),
            'independent LLVM field disassembly disagrees')

    scene_report = json.loads(source_data['native-scene-startup-binding-analysis.json'])
    root_scene = scene_report['scene_inventory']['root_components']
    require(len(root_scene) == 1 and root_scene[0]['script']['class'] == 'root',
            'pinned scene report no longer identifies a unique root MonoBehaviour')

    index_values = [{'index': i, 'value_float32': value,
                     'subtype_integer_values': list(range(int(value) + 1))}
                    for i, value in enumerate(values)]
    source_hashes = {name: sha256(data) for name, data in source_data.items()}
    report = {
        'schema_version': 1,
        'status': 'PASS_STATIC_CTTYPES_INITIALIZER_AND_ACCESS_MAP',
        'scope': 'root.cttypes initialization, category indexing, numeric values, native field reads/writes, and mutability evidence; excludes indirect RNG call graph.',
        'binary': {'path': str(UNITY), 'sha256': actual_unity_hash},
        'field': {'owner': 'root', 'name': 'cttypes', 'declared_type': 'Single[]',
                  'native_field_offset': '0x170', 'constructor': 'root..ctor'},
        'initialization': {
            'status': 'confirmed',
            'array_length': 5,
            'allocation': {'address': '0x00BE157C', 'raw_word': f'0x{u32(binary,0xBE157C):08X}',
                           'llvm': disassembly[0xBE157C]['llvm']},
            'initialize_array_call': {'address': '0x00BE1598', 'target': '0x00E86EB0',
                                      'raw_word': f'0x{u32(binary,0xBE1598):08X}',
                                      'semantics': 'RuntimeHelpers.InitializeArray'},
            'field_info_source': {'adrp': {'address': '0x00BE1588', 'raw_word': f'0x{u32(binary,0xBE1588):08X}',
                                           'llvm_target': '0x01E57000'},
                                  'add': {'address': '0x00BE158C', 'raw_word': f'0x{u32(binary,0xBE158C):08X}',
                                          'result_va': '0x01E570B8'},
                                  'load': {'address': '0x00BE1590', 'raw_word': f'0x{u32(binary,0xBE1590):08X}',
                                           'encoded_usage': field_rva['encoded_usage']},
                                  'metadata_resolution': {key: field_rva[key] for key in (
                                      'usage_kind', 'field_ref_index', 'declaring_type', 'field_token',
                                      'static_blob_field_name', 'length_bytes', 'metadata_offset', 'sha256',
                                      'blob_hex', 'field_name_matches_blob_sha256')},
                                  'values_float32': values},
            'store': {'address': '0x00BE159C', 'raw_word': f'0x{u32(binary,0xBE159C):08X}',
                      'llvm': disassembly[0xBE159C]['llvm'], 'target_field_offset': '0x170'},
            'Cpp2IL_and_raw_mapping': 'Cpp2IL maps the store to root+0x170 and InitializeArray; raw ADRP/ADD resolves the FieldInfo slot, which the pinned metadata FieldRef/FieldRVA tables resolve to the SHA-named 20-byte float blob.',
        },
        'category_index_mapping': {
            'category_draw': {'address': '0x00B76D0C', 'range': ['0.0f', '4.99f'],
                              'upper_float_bits': '0x409FAE14', 'conversion': 'FCVTZS, signed truncation toward zero',
                              'raw_target': f'0x{branch_target(binary,0xB76D0C):X}',
                              'verification': 'UnityFramework BL word decoded directly to 0x016E6724; MOVZ/MOVK raw words at 0x00B76CF8/0x00B76CFC encode 0x409FAE14; FCVTZS at 0x00B76D10 verified against LLVM and raw word.',
                              'category_indices_on_normal_finite_path': [0, 1, 2, 3, 4]},
            'cttypes_access': {'field_load_address': '0x00B76DB0',
                               'length_load_address': '0x00B76DB8',
                               'unsigned_bounds_check_address': '0x00B76DBC',
                               'element_address': 'array + 0x20 + 4*category',
                               'element_load_address': '0x00B76DD0',
                               'range_call_address': '0x00B76DDC', 'range_lower_bound': '0.0f',
                               'raw_range_target': f'0x{branch_target(binary,0xB76DDC):X}',
                               'conversion_address': '0x00B76DE0'},
            'confirmed_index_values': index_values,
            'interpretation': 'The five constructor entries map to category indices 0..4. Float Range results are truncated to Int32; values 3.99 produce subtype integers 0..3 and 5.99 produces 0..5.',
        },
        'native_field_accesses': {
            'method_scope': 'All methods in the pinned generated root.txt class dump; stack-relative frame accesses excluded.',
            'expected_count': 2, 'confirmed_count': len(field_accesses),
            'reads_and_writes': [
                {'kind': 'write', 'method': CTOR, 'address': '0x00BE159C', 'raw_word': f'0x{u32(binary,0xBE159C):08X}',
                 'operation': 'stores the initialized array reference in root+0x170'},
                {'kind': 'read', 'method': CREATEQUIP, 'address': '0x00B76DB0', 'raw_word': f'0x{u32(binary,0xB76DB0):08X}',
                 'operation': 'loads the array reference; element read follows at 0x00B76DD0'},
            ],
            'no_other_root_owner_field_accesses_found': True,
        },
        'mutability': {
            'constructor_value_source': 'FieldRVA blob initialized in root..ctor; each new root instance receives the same five float32 values.',
            'native_runtime_writes': 'No subsequent root.cttypes field writes were found in the complete pinned root owner dump; createquip only reads it.',
            'load_time_override': {'status': 'unconfirmed',
                                   'evidence': 'The pinned root.cs declaration is private and shows no SerializeField attribute; scene MonoBehaviour type-tree decoding is unavailable in the pinned scene report.',
                                   'inference': 'Unity default serialization would not serialize an unannotated private field, but the stripped metadata and unavailable root type tree prevent treating the absence of load-time replacement as proven.'},
            'external_reflection_or_memory_mutation': 'outside static native/code evidence',
        },
        'counts': {'expected_categories': 5, 'confirmed_index_values': len(index_values),
                   'unconfirmed_index_values': 0, 'expected_field_accesses': 2,
                   'confirmed_field_accesses': len(field_accesses), 'unconfirmed_field_accesses': 0},
        'evidence': {
            'sources': {name: {'path': source_paths[name], 'sha256': source_hashes[name], 'bytes': len(data)}
                        for name, data in source_data.items()},
            'cpp2il_instruction_anchors': {f'0x{address:08X}': expected for address, expected in ANCHORS.items()},
            'llvm_independent_disassembly': [disassembly[address] for address in sorted(disassembly)],
            'raw_instruction_words': {f'0x{address:08X}': f'0x{u32(binary,address):08X}'
                                      for address in sorted(disassembly)},
            'index_to_field_address': 'root.cttypes + 0x20 + 4*index',
        },
        'limitations': [
            'Static evidence only; original app was not launched and no user saves were read.',
            'Unity load-time replacement of cttypes remains unconfirmed because this build’s root MonoBehaviour type tree could not be decoded; runtime values beyond the constructor state are therefore conditional on no such replacement.',
            'The analysis does not trace indirect RNG calls or their call graph.',
        ],
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('PASS: UnityFramework SHA-256 matches pinned source')
    print('PASS: root.cttypes FieldInfo resolves to a 20-byte FieldRVA with five confirmed float32 values')
    print(f"PASS: category indices 0..4 mapped; {len(field_accesses)} native field accesses confirmed")
    print(f'PASS: raw ARM64 anchors independently match llvm-objdump')
    print(f'WROTE: {OUTPUT.relative_to(PROJECT)}')
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, struct.error, subprocess.CalledProcessError) as error:
        print(f'FAIL: {error}', file=sys.stderr)
        raise SystemExit(1)
