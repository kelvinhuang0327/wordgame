#!/usr/bin/env python3
"""Map createquip's eight direct RNG sites from pinned ARM64 and Cpp2IL.

Read-only toward the shipped app. Writes only the named evidence JSON.
Requires Apple's local llvm-objdump (xcrun), no network or Python packages.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
BINARY = Path('/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework')
BINARY_SHA = '4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a'
OUTPUT = PROJECT / 'research/evidence/native-createquip-rng-analysis.json'
CTTYPES_REPORT = PROJECT / 'research/evidence/native-createquip-cttypes-analysis.json'
CTTYPES_REPORT_SHA = 'f1142ca9b19e3918bb53e5d91cbd92e66c379be7fb520b852ec49668053d2902'
INDIRECT_REPORT = PROJECT / 'research/evidence/native-createquip-indirect-rng-analysis.json'
INDIRECT_REPORT_SHA = 'b41045f438148429c0e8d1022019ad6240103661e8af77b38a8eb3ceb567b515'
GAME_SOURCE_SHA = 'a261b5c479f06be8f8598d768381e27fb868408dc1acb9795a5ea2ce4a45124b'
TEST_SOURCE_SHA = '468d0dbd5b2e51d759987627d68571d8a84e23f5e199ec3e96faccfae3056bcb'
START, END = 0xB76BF0, 0xB7765C
FUNCTION_SHA = '98baad17a859b908ecc6929dbc61068e318ccec84ae09e288ad0e03f7fea9cc0'
ISIL_PATH = '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt'
RANDOM_PATH = '.research-cache/cpp2il-isil/IsilDump/UnityEngine.CoreModule/UnityEngine/Random.txt'
CS_ROOT = '.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/'
PINS = {
    ISIL_PATH: '04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4',
    RANDOM_PATH: '31a5baafe5f4d5ed3bc155bca46b557efdaf563d4928537aeb9dd6512e0a267b',
    CS_ROOT + 'root.cs': '99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15',
    CS_ROOT + 'equip.cs': 'bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530',
    CS_ROOT + 'myobj.cs': 'd1b11d9e19aab7bbf03ba6cafbd7e8f497d34ba99425480ab85aaac02b8a2be7',
    CS_ROOT + 'cond.cs': '2da1bdd706a3ed26491792b244bf40a5c511ace8a742de062da61b6a041e5d05',
    CS_ROOT + 'dns.cs': '12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701',
}
SITES = [0xB76D0C, 0xB76DDC, 0xB771B8, 0xB77278, 0xB773B4, 0xB774AC, 0xB77504, 0xB7758C]
TARGETS = {0x16E6724: 'Range(float,float)', 0x16E6780: 'Range(int,int)',
           0x16E67E4: 'RandomRangeInt(int,int)', 0x16E6848: 'get_value'}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def hx(n: int) -> str:
    return f'0x{n:08X}'


def bl_target(va: int, word: int) -> int | None:
    if word >> 26 != 0b100101:
        return None
    imm = word & 0x3FFFFFF
    return va + ((imm - (1 << 26) if imm & (1 << 25) else imm) << 2)


def extract_method(text: str, signature: str) -> str:
    marker = 'Method: ' + signature
    begin = text.index(marker)
    end = text.find('\nMethod:', begin + len(marker))
    return text[begin:end if end >= 0 else None]


def disassembly(text: str) -> dict[int, str]:
    return {int(m[1], 16): m[2] for m in re.finditer(r'^\s*(0x[0-9A-F]+) (.+)$', text, re.M)}


def llvm_decode(tool: str, path: Path, binary: bytes, begin: int, end: int) -> dict[int, dict]:
    result = subprocess.run([tool, '--disassemble', f'--start-address={hx(begin)}',
                             f'--stop-address={hx(end)}', str(path)],
                            check=True, capture_output=True, text=True)
    decoded = {}
    for m in re.finditer(r'^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+)$', result.stdout, re.M):
        va, word = int(m[1], 16), int(m[2], 16)
        require(word == struct.unpack_from('<I', binary, va)[0], f'raw/LLVM mismatch at {hx(va)}')
        decoded[va] = {'address': hx(va), 'word': hx(word),
                       'llvm': re.sub(r'\s+', ' ', m[3].strip())}
    require(set(decoded) == set(range(begin, end, 4)), 'LLVM did not cover requested instruction range')
    return decoded


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, default=BINARY,
                        help='Alternate binary input; the same mandatory SHA pin applies')
    args = parser.parse_args()
    binary = args.binary.read_bytes()
    # This guard deliberately precedes every address-based read and every output write.
    require(digest(binary) == BINARY_SHA, 'UnityFramework SHA-256 mismatch; no addresses used and no report written')
    require(struct.unpack_from('<I', binary)[0] == 0xFEEDFACF, 'expected little-endian Mach-O 64')
    ncmds = struct.unpack_from('<I', binary, 16)[0]
    offset, text_mapping = 32, None
    for _ in range(ncmds):
        cmd, size = struct.unpack_from('<II', binary, offset)
        if cmd == 0x19 and binary[offset + 8:offset + 24].rstrip(b'\0') == b'__TEXT':
            text_mapping = struct.unpack_from('<QQQQ', binary, offset + 24)
        offset += size
    require(text_mapping is not None and text_mapping[0] == text_mapping[2] == 0
            and END <= text_mapping[3], '__TEXT VA/file offset mapping changed')
    require(digest(binary[START:END]) == FUNCTION_SHA, 'function body hash mismatch')

    sources, source_texts = {}, {}
    for name, expected in PINS.items():
        data = (PROJECT / name).read_bytes()
        require(digest(data) == expected, f'input SHA mismatch: {name}')
        sources[name] = {'sha256': expected, 'bytes': len(data)}
        source_texts[name] = data.decode()
    cttypes_report_bytes = CTTYPES_REPORT.read_bytes()
    require(digest(cttypes_report_bytes) == CTTYPES_REPORT_SHA, 'cttypes analysis report SHA mismatch')
    cttypes_report = json.loads(cttypes_report_bytes)
    require(cttypes_report.get('binary', {}).get('sha256') == BINARY_SHA,
            'cttypes analysis report does not match pinned UnityFramework')
    cttypes_values = cttypes_report.get('initialization', {}).get('field_info_source', {}).get('values_float32')
    require(cttypes_values == [3.990000009536743] * 4 + [5.989999771118164],
            'cttypes constructor values changed; re-review subtype evidence')
    cttypes_subtypes = cttypes_report.get('category_index_mapping', {}).get('confirmed_index_values')
    require(cttypes_subtypes == [
        {'index': index, 'value_float32': cttypes_values[index], 'subtype_integer_values': list(range(4 if index < 4 else 6))}
        for index in range(5)
    ], 'cttypes category-to-subtype map changed; re-review subtype evidence')
    cttypes_mutability = cttypes_report.get('mutability', {}).get('load_time_override', {}).get('status')
    require(cttypes_mutability == 'unconfirmed', 'cttypes load-time override status changed; re-review runtime bounds')
    indirect_report_bytes = INDIRECT_REPORT.read_bytes()
    require(digest(indirect_report_bytes) == INDIRECT_REPORT_SHA, 'indirect RNG analysis report SHA mismatch')
    indirect_report = json.loads(indirect_report_bytes)
    require(indirect_report.get('binary', {}).get('sha256') == BINARY_SHA,
            'indirect RNG report does not match pinned UnityFramework')
    indirect_bounds = indirect_report.get('rng_accounting', {}).get('indirect_rng_bounds_per_path', {})
    for path_key in ['constructor_path_equip_to_myobj_to_cond', 'name_path_get_name_to_initname', 'save_path_savenewequip']:
        bounds = indirect_bounds.get(path_key, {}).get('transitive_rng_draws', {})
        require(bounds.get('status') == 'unresolved' and bounds.get('min') == 0 and bounds.get('max') is None,
                f'indirect RNG uncertainty changed for {path_key}; re-review before carrying it forward')
    method = extract_method(source_texts[ISIL_PATH],
                            'equip createquip(System.Int32 lv, System.Int32 maker, System.Int32 type0 = -1)')
    cpp = disassembly(method)
    require(set(cpp) == set(range(START, END, 4)), 'Cpp2IL function boundary mismatch')
    tool = subprocess.run(['xcrun', '--find', 'llvm-objdump'], check=True,
                          capture_output=True, text=True).stdout.strip()
    raw = llvm_decode(tool, args.binary, binary, START, END)
    for va, entry in raw.items():
        entry['cpp2il'] = cpp[va]
    # Independent raw BL census, then correspondence to both Cpp2IL views.
    calls = [(va, bl_target(va, struct.unpack_from('<I', binary, va)[0])) for va in range(START, END, 4)]
    calls = [(va, target) for va, target in calls if target in TARGETS]
    require([va for va, _ in calls] == SITES, f'expected 8 direct RNG sites, got {calls}')
    isil_calls = re.findall(r'^\s*(\d+) Call Random\.(Range|get_value|RandomRangeInt)(.*)$', method, re.M)
    require(len(isil_calls) == 8, f'expected 8 ISIL calls, got {len(isil_calls)}')
    for index, (va, target) in enumerate(calls):
        require(cpp[va] == f'BL 0x{target:X}', f'Cpp2IL BL differs at {hx(va)}')
        require(isil_calls[index][1] == ('get_value' if target == 0x16E6848 else 'Range'), 'ISIL order differs')
        if target == 0x16E6724:
            require(isil_calls[index][2].strip() == ', V0, V1', 'expected float argument registers')
    wrappers = []
    for signature, address in [
        ('System.Single Range(System.Single minInclusive, System.Single maxInclusive)', 0x16E6724),
        ('System.Int32 Range(System.Int32 minInclusive, System.Int32 maxExclusive)', 0x16E6780),
        ('System.Single get_value()', 0x16E6848),
    ]:
        wrapper = extract_method(source_texts[RANDOM_PATH], signature)
        require(min(disassembly(wrapper)) == address, 'Random overload entry mismatch')
        wrappers.append({'signature': signature, 'entry': hx(address), 'source': RANDOM_PATH,
                         'source_sha256': PINS[RANDOM_PATH], 'instruction': disassembly(wrapper)[address],
                         'raw_word': hx(struct.unpack_from('<I', binary, address)[0]), 'binary_sha256': BINARY_SHA})

    def evidence(*ranges: tuple[int, int]) -> dict:
        addresses = sorted({va for begin, end in ranges for va in range(begin, end + 1, 4)})
        require(all(va in raw for va in addresses), 'evidence range outside mapped function')
        return {'binary_sha256': BINARY_SHA, 'cpp2il_source_sha256': PINS[ISIL_PATH],
                'ranges_inclusive': [[hx(a), hx(b)] for a, b in ranges],
                'instructions': [raw[va] for va in addresses]}

    truncation = 'FCVTZS to signed Int32 (toward zero); explicit +Infinity comparison selects INT_MIN. Normal bounded finite draws are nonnegative.'
    rows = [
        dict(purpose='category', arguments={'S0': '0.0f', 'S1': 'float32 bits 0x409FAE14 = 4.99f'},
             result_conversion=truncation,
             state_write='W28 = truncated draw when type0 == -1, otherwise original W22/type0; equip.type at +0x2C via STP at 0xB770CC',
             control_flow='First direct RNG call, unconditional with respect to type0. Draw is consumed even for explicitly supplied category.',
             evidence=evidence((0xB76C18, 0xB76C24), (0xB76CF8, 0xB76D2C), (0xB770C8, 0xB770D4))),
        dict(purpose='subtype', arguments={'S0': '0.0f', 'S1': 'root.cttypes[category], root field +0x170; array float element at +0x20+4*category'},
             result_conversion=truncation,
             state_write='[SP+0x24] then equip.type1 at +0x30 via STP at 0xB770CC',
             control_flow='After category and dictionary ID collision loop; once per successful path with valid cttypes/category. Null or unsigned index bounds failure exits via native throw helpers.',
             evidence=evidence((0xB76DB0, 0xB76DF8), (0xB770C8, 0xB770D4))),
        dict(purpose='effect_row_index', arguments={'S0': '1.0f', 'S1': 'float32(int32(row.Length)) + float32(bits 0xBC23D70A = -0.01f)',
                                                    'row': 'dns.equipeffectrange[category][clamp(lv,0,7)]'},
             result_conversion=truncation + ' Selected effectId = row[truncated draw]; it is not the draw itself.',
             state_write='W25 row index; X26 sign-extended index; row[index] indexes equip.effect and dns.equipeffectbase',
             control_flow='First of two draws per effect iteration. W23 starts at zero; loop while W23 < row[0], increment at 0xB7733C. Duplicates are allowed.',
             evidence=evidence((0xB76D30, 0xB76D40), (0xB770C4, 0xB770E4), (0xB770FC, 0xB77148),
                               (0xB77174, 0xB7724C), (0xB7733C, 0xB77348))),
        dict(purpose='effect_magnitude', arguments={'S0': '0.5f', 'S1': '1.5f'},
             result_conversion='float32 multiply base*basem, multiply (clampedLevel+1), multiply draw, add previous effect; then float32(total*100), FCVTZS Int32, SCVTF, float32 divide by 100. Explicit +Infinity selects float32 bits 0xCBA3D70A.',
             state_write='equip.effect[effectId] at 0xB7728C, rounded/truncated value overwritten at 0xB77338',
             control_flow='Second draw per effect iteration; uses index chosen by call 3. Earlier repeated effect IDs accumulate before each truncation.',
             evidence=evidence((0xB770D8, 0xB770E4), (0xB7721C, 0xB7728C), (0xB772DC, 0xB77348))),
        dict(purpose='condition_quality', arguments={}, result_conversion='No integer conversion; S0 compared with float32 thresholds 0.05, 0.1, 0.15, 0.3, 0.5, 0.6.',
             state_write='For original input lv >= 4: quality < 0.05 writes cond.c1[5]=2; else <0.1 writes [6]=2; else <0.15 writes [7]=2. Other values select ordinary branches. quality >= 0.6 writes no c1 slot here.',
             control_flow='Exactly once after effect loop. Compares original lv restored from [SP+0x14], not clamped equip.level. Special branches skip all three ordinary-index calls. Float FCMP/B.PL skips each threshold branch for >= threshold (and unordered).',
             evidence=evidence((0xB76D30, 0xB76D40), (0xB7734C, 0xB77488), (0xB774E4, 0xB774EC), (0xB77564, 0xB77574), (0xB77600, 0xB77610))),
        dict(purpose='condition_one_slot', arguments={'S0': '0.0f', 'S1': '4.99f'}, result_conversion=truncation,
             state_write='cond.c1[index]=2 at common 0xB77604',
             control_flow='Only after special high-level branches did not match and quality < float32(0.3). This branch skips calls 7 and 8.',
             evidence=evidence((0xB77478, 0xB774E0), (0xB77600, 0xB77604))),
        dict(purpose='condition_two_slots', arguments={'S0': '0.0f', 'S1': '4.99f'}, result_conversion=truncation,
             state_write='cond.c1[index]=2 and cond.c1[next(index)]=2, next(i)=0 when i+1>=5 else i+1; second write common 0xB77604',
             control_flow='Only float32(0.3) <= quality < 0.5, after previous branches; skips call 8. One draw total for both adjacent slots.',
             evidence=evidence((0xB774E4, 0xB77560), (0xB77600, 0xB77604))),
        dict(purpose='condition_three_slots', arguments={'S0': '0.0f', 'S1': '4.99f'}, result_conversion=truncation,
             state_write='cond.c1[index], c1[next(index)], c1[next(next(index))] set to 2; next wraps to 0 at 5',
             control_flow='Only 0.5 <= quality < float32(0.6). One draw total for all three adjacent slots. Calls 6/7/8 are mutually exclusive.',
             evidence=evidence((0xB77564, 0xB77604))),
    ]
    for index, row in enumerate(rows):
        va, target = calls[index]
        row.update(call_id=index + 1, address=hx(va), target=hx(target), overload=TARGETS[target],
                   isil_instruction=' '.join(isil_calls[index]), status='confirmed', unknowns=[])

    fields = []
    for file, fragments in {
        'root.cs': ['Single[] cttypes;'], 'equip.cs': ['int type;', 'int type1;', 'int maker;', 'int level;'],
        'myobj.cs': ['cond cond;', 'Single[] effect;'], 'cond.cs': ['Int32[] c0;', 'Int32[] c1;'],
        'dns.cs': ['equipeffectbase;', 'equipeffectbasem;', 'equipeffectrange;'],
    }.items():
        name = CS_ROOT + file
        for fragment in fragments:
            lines = [line.strip() for line in source_texts[name].splitlines() if fragment in line]
            require(len(lines) == 1, f'ambiguous field mapping {file}:{fragment}')
            fields.append({'declaration': lines[0], 'source': name, 'source_sha256': PINS[name]})

    game_bytes = (PROJECT / 'src/game.mjs').read_bytes()
    game = game_bytes.decode()
    require(digest(game_bytes) == GAME_SOURCE_SHA, 'src/game.mjs SHA mismatch; refresh comparisons from the current source')
    test_bytes = (PROJECT / 'test/game.test.mjs').read_bytes()
    require(digest(test_bytes) == TEST_SOURCE_SHA, 'test/game.test.mjs SHA mismatch; refresh comparison tests from the current source')
    test_source = test_bytes.decode()

    def extract_test(name: str, expected_assertions: list[str]) -> dict:
        marker = f"test('{name}', () => {{"
        begin = test_source.find(marker)
        require(begin >= 0, f'missing focused test {name}')
        next_test = re.search(r'(?m)^test\(', test_source[begin + len(marker):])
        end = begin + len(marker) + next_test.start() if next_test else len(test_source)
        text = test_source[begin:end].rstrip()
        require(all(assertion in text for assertion in expected_assertions),
                f'focused test changed in {name}; re-review before marking prototype aligned')
        return {'source': 'test/game.test.mjs', 'file_sha256': digest(test_bytes),
                'first_line': test_source.count('\n', 0, begin) + 1,
                'test_sha256': digest(text.encode()), 'verified_assertions': expected_assertions}

    test_proofs = {
        'native equipment categories and randomized effect values follow recovered tables': extract_test(
            'native equipment categories and randomized effect values follow recovered tables',
            ["createEquipment(state, 4, 2, equipmentRng)",
             "['rangeFloat', 0, Math.fround(4.99)], ['rangeFloat', 0, Math.fround(5.99)]",
             'root.createquip draws category, cttypes subtype, effects, then condition values in native order']),
        'root.createquip uses cttypes Float Range bounds and truncates subtype endpoints': extract_test(
            'root.createquip uses cttypes Float Range bounds and truncates subtype endpoints',
            ['for (let category = 0; category < 5; category += 1)',
             '[0, Math.fround(category === 4 ? 5.99 : 3.99)]',
             'const highestIndex = category === 4 ? 5 : 3',
             'EQUIPMENT_CATEGORIES[category].subtypes[highestIndex]']),
        'root.createquip writes c0 subtype markers only for subtype 0/1 outside category 4': extract_test(
            'root.createquip writes c0 subtype markers only for subtype 0/1 outside category 4',
            ['makeC0(0, 0)', 'makeC0(0, 1)', 'makeC0(0, 2)', 'makeC0(4, 0)']),
        'native equipment condition generation follows level gates, quality buckets, and wrap rules': extract_test(
            'native equipment condition generation follows level gates, quality buckets, and wrap rules',
            ['float32 0.3 equals the native threshold',
             "['value'], ['rangeFloat', 0, Math.fround(4.99)]",
             'ordinary condition generation uses one quality draw followed by exactly one native Float Range',
             'invalid raw quality sample',
             'a malformed native Float Range result must not select a fabricated condition slot']),
        'equipment crafting rejects malformed condition RNG without charging or creating partial gear': extract_test(
            'equipment crafting rejects malformed condition RNG without charging or creating partial gear',
            ['result.randomStage, \'condition\'',
             'invalid RNG does not consume recipe materials',
             'invalid RNG does not append partial equipment',
             'failed crafting does not write a success event']),
    }

    prototype = {}
    for name in ['nativeEquipmentCategory', 'generateNativeEquipmentEffects',
                 'generateNativeEquipmentConditionC1', 'nativeEquipmentConditionC0',
                 'createNativeAutoRecruitmentEquipment', 'craftEquipment', 'createNativeGuestRewardEquipment']:
        match = re.search(r'^(?:export )?function ' + name + r'\(', game, re.M)
        require(match is not None, f'missing prototype function {name}')
        begin = match.start()
        end = game.index('\n}', begin) + 2
        text = game[begin:end]
        prototype[name] = {'source': 'src/game.mjs', 'file_sha256': digest(game_bytes),
                           'first_line': game.count('\n', 0, begin) + 1,
                           'function_sha256': digest(text.encode()), 'text': text}

    subtype_constant_match = re.search(
        r'^const NATIVE_EQUIPMENT_SUBTYPE_RANGE_MAX_BY_CATEGORY = Object\.freeze\(\[\n.*?\n\]\);',
        game, re.M | re.S)
    require(subtype_constant_match is not None, 'missing pinned cttypes prototype mapping')
    subtype_constant_text = subtype_constant_match.group(0)
    require(subtype_constant_text.count('Math.fround(3.99)') == 4
            and subtype_constant_text.count('Math.fround(5.99)') == 1,
            'cttypes prototype mapping changed; re-review against pinned constructor values')
    subtype_constant = {'source': 'src/game.mjs', 'file_sha256': digest(game_bytes),
                        'first_line': game.count('\n', 0, subtype_constant_match.start()) + 1,
                        'constant_sha256': digest(subtype_constant_text.encode()),
                        'text': subtype_constant_text}

    def comparison(name: str, call_ids: list[int], finding: str, expected_fragments: list[str],
                   test_names: list[str], status='aligned_with_native_callsite') -> dict:
        item = prototype[name]
        require(all(fragment in item['text'] for fragment in expected_fragments),
                f'prototype changed in {name}; re-review comparison rather than replay stale finding')
        return {'status': status, 'finding': finding, 'current_prototype_comparison_only': item,
                'test_cases_checked_against_source_pin': {test_name: test_proofs[test_name] for test_name in test_names},
                'call_ids': call_ids, 'native_evidence': [rows[i - 1]['evidence'] for i in call_ids]}

    comparisons = [
        comparison('nativeEquipmentCategory', [1], 'The current prototype consumes Float Range(0,4.99f), truncates that draw, and then retains an explicitly requested type0; this matches the decoded unconditional category call and override.',
                   ['nativeFcvtzsInt32(nativeFloatRange(rng, nativeFloat(0), nativeFloat(4.99)))', 'requested === -1 ? categoryRoll : requested'],
                   ['native equipment categories and randomized effect values follow recovered tables',
                    'root.createquip uses cttypes Float Range bounds and truncates subtype endpoints']),
        comparison('nativeEquipmentCategory', [2], 'The prototype maps the pinned root..ctor cttypes defaults to Float Range(0,upperBound), then applies FCVTZS. Constructor values and endpoint tests are pinned; whether Unity replaces them at load time remains unknown, so runtime behavior is conditional on no override.',
                   ['const subtypeUpperBound = NATIVE_EQUIPMENT_SUBTYPE_RANGE_MAX_BY_CATEGORY[id]',
                    'nativeFcvtzsInt32(nativeFloatRange(rng, nativeFloat(0), subtypeUpperBound))'],
                   ['root.createquip uses cttypes Float Range bounds and truncates subtype endpoints',
                    'native equipment categories and randomized effect values follow recovered tables'],
                   status='aligned_with_ctor_defaults_conditional_on_no_load_time_override'),
        comparison('generateNativeEquipmentEffects', [3], 'The current prototype uses Float Range(1,float32(int32(row.Length)+(-0.01f))) and FCVTZS-style truncation to choose row[index], matching the decoded call arguments and conversion.',
                   ['const rowIndexMax = nativeFloat(nativeFloat(row.length) + nativeFloat(-0.01))', 'nativeFcvtzsInt32(nativeFloatRange(rng, nativeFloat(1), rowIndexMax))', 'const effectId = row[rowIndex]'],
                   ['native equipment categories and randomized effect values follow recovered tables']),
        comparison('generateNativeEquipmentEffects', [4], 'The current prototype uses Float Range(0.5f,1.5f), float32 multiplications in base*basem, level, then draw order, adds the prior value, and applies float32 hundredths conversion/truncation.',
                   ['nativeFloatRange(rng, nativeFloat(0.5), nativeFloat(1.5))', 'const addition = nativeFloat(scaled * randomFactor)', 'nativeFcvtzsInt32(nativeFloat(total * 100))', 'nativeFloat(nativeFloat(hundredths) / nativeFloat(100))'],
                   ['native equipment categories and randomized effect values follow recovered tables']),
        comparison('generateNativeEquipmentConditionC1', [5, 6, 7, 8], 'The current prototype validates the raw quality sample and condition-slot Float Range before use, preserves ordered float32 thresholds, special-slot early returns and adjacent wrapping, and propagates unknown RNG instead of inventing a condition vector.',
                   ['const qualitySample = readNativeUnityRandomSample(rng)',
                    'if (!qualitySample.ok) throw new NativeUnityRandomInputError(qualitySample)',
                    'const indexRange = readNativeUnityFloatRange(rng, nativeFloat(0), nativeFloat(4.99))',
                    'if (!indexRange.ok) throw new NativeUnityRandomInputError(indexRange)',
                    'index = index >= 4 ? 0 : index + 1'],
                   ['native equipment condition generation follows level gates, quality buckets, and wrap rules',
                    'equipment crafting rejects malformed condition RNG without charging or creating partial gear',
                    'native equipment categories and randomized effect values follow recovered tables']),
    ]
    comparisons[1]['current_prototype_constants'] = subtype_constant
    prototype_source_pins = {
        'src/game.mjs': {'sha256': digest(game_bytes), 'expected_sha256': GAME_SOURCE_SHA},
        'test/game.test.mjs': {'sha256': digest(test_bytes), 'expected_sha256': TEST_SOURCE_SHA},
    }
    c0_native_evidence = evidence((0xB7734C, 0xB773AC))
    c0_comparison = {
        'status': 'aligned_with_native_callsite',
        'finding': 'The native branch compares category against 4 and subtype against 0/1, then writes 2 to the corresponding cond.c0 slot. The current prototype implements those branches and keeps all other c0 entries at 1.',
        'current_prototype_comparison_only': prototype['nativeEquipmentConditionC0'],
        'test_cases_checked_against_source_pin': {
            'root.createquip writes c0 subtype markers only for subtype 0/1 outside category 4': test_proofs['root.createquip writes c0 subtype markers only for subtype 0/1 outside category 4'],
        },
        'native_evidence': [c0_native_evidence],
        'shared_helper_callers': {},
    }
    for caller in ['createNativeAutoRecruitmentEquipment', 'craftEquipment', 'createNativeGuestRewardEquipment']:
        item = prototype[caller]
        require('nativeEquipmentConditionC0(selectedCategory.id, selectedCategory.subtypeId)' in item['text'],
                f'{caller} no longer writes the shared native c0 condition; re-review before accepting')
        c0_comparison['shared_helper_callers'][caller] = item
    comparisons.append(c0_comparison)

    shared_helper_callers = {
        'nativeEquipmentCategory': ['createNativeAutoRecruitmentEquipment', 'craftEquipment', 'createNativeGuestRewardEquipment'],
        'generateNativeEquipmentEffects': ['createNativeAutoRecruitmentEquipment', 'craftEquipment', 'createNativeGuestRewardEquipment'],
        'generateNativeEquipmentConditionC1': ['createNativeAutoRecruitmentEquipment', 'craftEquipment', 'createNativeGuestRewardEquipment'],
        'nativeEquipmentConditionC0': ['createNativeAutoRecruitmentEquipment', 'craftEquipment', 'createNativeGuestRewardEquipment'],
    }
    for helper, callers in shared_helper_callers.items():
        for caller in callers:
            require(helper + '(' in prototype[caller]['text'], f'{caller} no longer calls {helper}; re-review caller coverage')
    indirect_rng_reference = {
        'source_report': str(INDIRECT_REPORT.relative_to(PROJECT)),
        'source_report_sha256': INDIRECT_REPORT_SHA,
        'binary_sha256': BINARY_SHA,
        'bounded_custom_method_direct_rng_calls': indirect_report['rng_accounting']['bounded_custom_method_direct_rng_calls'],
        'indirect_rng_bounds_per_path': indirect_bounds,
        'unresolved': indirect_report.get('unresolved', []),
    }
    report = {
        'task_id': 'WORDGAME_CREATEQUIP_RNG_MAP_R1', 'status': 'COMPLETED_STATIC_MAPPING',
        'scope': 'Eight direct Random call instructions in root.createquip; no original runtime or save access.',
        'binary': {'path': str(args.binary), 'sha256': BINARY_SHA, 'text_va_equals_file_offset': True},
        'function': {'signature': method.splitlines()[0], 'start': hx(START), 'end_exclusive': hx(END),
                     'bytes_sha256': FUNCTION_SHA, 'instruction_count': len(raw),
                     'cpp2il_method_sha256': digest(method.encode())},
        'inputs': sources, 'overload_evidence': wrappers, 'field_mappings': fields,
        'counts': {'expected_direct_calls': 8, 'raw_binary_calls': len(calls), 'cpp2il_isil_calls': len(isil_calls),
                   'confirmed_calls': 8, 'unconfirmed_calls': 0, 'float_range': 7, 'int_range': 0, 'get_value': 1},
        'calls': rows, 'prototype_comparisons': comparisons,
        'prototype_comparison_basis': 'Current game and focused test files are SHA-pinned; test assertions are verified before a comparison is marked aligned. Prototype text is implementation comparison only; native claims come from raw binary and pinned native/Cpp2IL evidence.',
        'prototype_source_pins': prototype_source_pins,
        'prototype_test_cases': test_proofs,
        'shared_helper_callers': shared_helper_callers,
        'sequence': {'description': '1 -> 2 -> (3 -> 4) repeated max(row[0],0) times -> 5 -> zero or one of {6,7,8}.',
                     'successful_path_direct_draw_count': '3 + 2*max(row[0],0) + ordinary_condition_branch_indicator',
                     'not_a_total_callgraph_count': True,
                     'binary_sha256': BINARY_SHA, 'instruction_anchors': [hx(x) for x in SITES],
                     'loop_evidence': evidence((0xB77140, 0xB77148), (0xB7733C, 0xB77354)),
                     'branch_evidence': evidence((0xB77478, 0xB77488), (0xB774E0, 0xB774EC), (0xB77560, 0xB77574))},
        'cttypes_load_time_reference': {
            'source_report': str(CTTYPES_REPORT.relative_to(PROJECT)),
            'source_report_sha256': CTTYPES_REPORT_SHA,
            'binary_sha256': BINARY_SHA,
            'constructor_values_float32': cttypes_values,
            'subtype_integer_values': [list(range(4))] * 4 + [list(range(6))],
            'load_time_override_status': cttypes_mutability,
            'interpretation': 'These are confirmed root..ctor FieldRVA values; their replacement at Unity load time is unconfirmed, so runtime subtype bounds remain conditional.',
        },
        'indirect_rng_reference': indirect_rng_reference,
        'unknowns': [
            {'item': 'root.cttypes runtime values and possible Unity load-time replacement', 'status': 'unknown',
             'known': 'The pinned constructor initializes cttypes to float32 [3.99,3.99,3.99,3.99,5.99], yielding subtype integers 0–3 for categories 0–3 and 0–5 for category 4. Scene/load-time replacement remains unconfirmed; the prototype subtype upper bound is not promoted to native evidence.',
             'constructor_values_float32': cttypes_values,
             'subtype_integer_values': [list(range(4))] * 4 + [list(range(6))],
             'load_time_override_status': cttypes_mutability,
             'evidence': rows[1]['evidence'],
             'supporting_analysis': {'path': str(CTTYPES_REPORT.relative_to(PROJECT)), 'sha256': CTTYPES_REPORT_SHA}},
            {'item': 'Indirect RNG consumption in constructors, class initialization, equip.get_name and savenewequip callees',
             'status': 'unknown_outside_direct_call_scope',
             'known': 'The separate hash-pinned report finds equip.initname may invoke 0–2 direct Random APIs, while transitive RNG draws/state advance remain unbounded and unresolved for constructor, get_name/initname and savenewequip paths. Eight remains only the root.createquip direct-call instruction count.',
             'supporting_analysis': {'path': str(INDIRECT_REPORT.relative_to(PROJECT)), 'sha256': INDIRECT_REPORT_SHA},
             'evidence': evidence((0xB76DFC, 0xB76E0C), (0xB77608, 0xB77618))},
            {'item': 'Live original RNG seed/state, runtime tables and native-vs-prototype end-to-end trace equality',
             'status': 'not_run', 'reason': 'Static task explicitly excludes launching the original app or reading saves.'},
        ],
        'verification': {'raw_word_vs_llvm': 'PASS for all function instructions',
                         'raw_branch_decode_vs_cpp2il_and_isil': 'PASS for all 8 calls',
                         'all_source_pins': 'PASS', 'cttypes_analysis_pin': 'PASS',
                         'indirect_rng_analysis_pin': 'PASS',
                         'prototype_game_and_test_source_pins': 'PASS',
                         'focused_test_assertions': 'PASS for all recorded prototype comparisons',
                         'full_suite': 'NOT RUN BY THIS STATIC ANALYZER; see the supplemental current-tree report',
                         'tool': tool, 'no_external_service': True},
        'analyzer_sha256': digest(Path(__file__).read_bytes()),
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'expected_calls': 8, 'confirmed_calls': 8, 'unconfirmed_calls': 0,
                      'float_range': 7, 'int_range': 0, 'get_value': 1,
                      'function_instructions_checked': len(raw), 'prototype_comparisons': len(comparisons),
                      'prototype_test_cases_verified': len(test_proofs),
                      'output': str(OUTPUT), 'output_sha256': digest(OUTPUT.read_bytes()),
                      'binary_sha256': BINARY_SHA, 'game_source_sha256': GAME_SOURCE_SHA,
                      'test_source_sha256': TEST_SOURCE_SHA,
                      'analyzer_sha256': report['analyzer_sha256']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
