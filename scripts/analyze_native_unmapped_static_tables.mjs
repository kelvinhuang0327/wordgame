import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { relative, resolve, sep } from 'node:path';
import { NATIVE_GAME_TABLES, NATIVE_STATIC_FIELD_CANDIDATES } from '../src/data.mjs';

const root = resolve(import.meta.dirname, '..');
const paths = {
  appInventory: 'research/evidence/app-inventory.json',
  candidates: 'research/evidence/native-static-data-candidates.json',
  recovered: 'research/evidence/recovered-static-game-data.json',
  nativeDnsStaticFieldScan: 'research/evidence/native-dns-static-typeinfo-scan.json',
  implementation: 'src/data.mjs',
  rootIsil: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt',
  shopClosure0: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass94_0.txt',
  shopClosure1: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType___c__DisplayClass94_1.txt',
  resizewIsil: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/resizew.txt',
  dnsFields: '.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs',
  isilDirectory: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp',
  fullManagedIsilDirectory: '.research-cache/cpp2il-isil/IsilDump',
};
const expectedSourceHashes = {
  rootIsil: '04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4',
  shopClosure0: 'b95926ea6a1229f3c063e8369925dff103fec882b204ae5e43902a1cf289a741',
  shopClosure1: '32ca33df9427f45bf629dfbeba31d0000fdac0032365006f071a2f3b747f2d7a',
  resizewIsil: 'f86f6800a4189cc67b2badf885d72bc8e2fc8563607fed5e9bc8c9cecc8bf71e',
  dnsFields: '12a9d625c4496cd472ea7f28a9444352dac3072ff4d0cdc227d52cdc1e859701',
};
const expectedIsilCorpus = {
  file_count: 161,
  sha256: 'ff4a56cc96f11cd6114b5c179b16ff79fca8ce25cfe507480da6913ae00ce59b',
};
const expectedFullManagedIsilCorpus = {
  file_count: 6500,
  sha256: 'a0136556ce7cdb3119aaf02d952c25479b6c3fc39711addda90ae1dd60298416',
};
const dnsTypeInfoGlobalVa = 0x01E3ACB0;
const readJson = (relativePath) => JSON.parse(readFileSync(resolve(root, relativePath), 'utf8'));
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');
const candidateEvidence = readJson(paths.candidates);
const recoveredData = readJson(paths.recovered);
const nativeDnsStaticFieldScan = readJson(paths.nativeDnsStaticFieldScan);
const appInventory = readJson(paths.appInventory);
const target = candidateEvidence.target;
const installedFramework = appInventory.binaries.find((binary) => binary.path.endsWith('/UnityFramework'));
const frameworkBytes = installedFramework ? readFileSync(installedFramework.path) : null;

if (target.bundle_id !== 'com.hydrozoa.bac'
    || target.app_version !== '1.368'
    || target.unityframework_sha256 !== recoveredData.target.unityframework_sha256
    || !installedFramework
    || installedFramework.sha256 !== target.unityframework_sha256
    || sha256(frameworkBytes) !== target.unityframework_sha256) {
  throw new Error('Static evidence does not describe the same installed 1.368 build.');
}

const nativeEquiptimeScan = nativeDnsStaticFieldScan.conclusion?.equiptime;
const nativeOffset328Census = nativeDnsStaticFieldScan.il2cpp_offset_328_load_census;
if (nativeDnsStaticFieldScan.status !== 'PASS_HASH_PINNED_DNS_STATIC_FIELD_DIRECT_ACCESS_SCAN'
    || nativeDnsStaticFieldScan.target?.unityframework_sha256 !== target.unityframework_sha256
    || nativeDnsStaticFieldScan.coverage?.functions_referencing_dns_typeinfo !== 409
    || nativeDnsStaticFieldScan.coverage?.dns_typeinfo_adrp_add_pairs !== 1264
    || nativeDnsStaticFieldScan.coverage?.lc_function_starts_count !== 104382
    || nativeEquiptimeScan?.observed_dns_typeinfo_function_accesses !== 1
    || nativeEquiptimeScan?.direct_loads !== 0
    || nativeEquiptimeScan?.initializer_store?.field_offset !== '0x328'
    || nativeEquiptimeScan?.initializer_store?.access_kind !== 'STRX'
    || nativeOffset328Census?.section !== 'il2cpp'
    || nativeOffset328Census?.field_like_offset !== '0x328'
    || nativeOffset328Census?.load_instruction_count !== 272
    || nativeOffset328Census?.unique_function_count !== 193
    || nativeOffset328Census?.functions_referencing_dns_typeinfo?.length !== 0
    || nativeOffset328Census?.exact_virtual_dispatch_pattern_count !== 95
    || nativeOffset328Census?.loads_not_matching_exact_virtual_dispatch_pattern !== 177
    || nativeOffset328Census?.loads?.length !== 272
    || nativeOffset328Census?.function_starts?.length !== 193) {
  throw new Error('The pinned native dns TypeInfo scan no longer supports the bounded equiptime no-direct-load conclusion.');
}

const sourceTexts = Object.fromEntries(Object.entries(expectedSourceHashes).map(([key, expectedHash]) => {
  const bytes = readFileSync(resolve(root, paths[key]));
  const actualHash = sha256(bytes);
  if (actualHash !== expectedHash) throw new Error(`${key} Cpp2IL evidence changed: ${actualHash}`);
  return [key, bytes.toString('utf8')];
}));

const isilFiles = readdirSync(resolve(root, paths.isilDirectory))
  .filter((name) => name.endsWith('.txt'))
  .sort();
const corpusHasher = createHash('sha256');
const isilTexts = new Map();
for (const name of isilFiles) {
  const bytes = readFileSync(resolve(root, paths.isilDirectory, name));
  corpusHasher.update(name).update('\0').update(bytes).update('\0');
  isilTexts.set(name, bytes.toString('utf8'));
}
const isilCorpusHash = corpusHasher.digest('hex');
if (isilFiles.length !== expectedIsilCorpus.file_count || isilCorpusHash !== expectedIsilCorpus.sha256) {
  throw new Error(`Assembly-CSharp ISIL corpus changed: ${isilFiles.length} files, ${isilCorpusHash}`);
}

function listTextFilesRecursively(directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
    const entryPath = resolve(directory, entry.name);
    if (entry.isDirectory()) return listTextFilesRecursively(entryPath);
    return entry.isFile() && entry.name.endsWith('.txt') ? [entryPath] : [];
  });
}

const fullManagedIsilRoot = resolve(root, paths.fullManagedIsilDirectory);
const fullManagedIsilFiles = listTextFilesRecursively(fullManagedIsilRoot)
  .sort((left, right) => {
    const leftRelative = relative(fullManagedIsilRoot, left).split(sep).join('/');
    const rightRelative = relative(fullManagedIsilRoot, right).split(sep).join('/');
    return leftRelative < rightRelative ? -1 : leftRelative > rightRelative ? 1 : 0;
  });
const fullManagedIsilHasher = createHash('sha256');
const equiptimeNameReferenceLines = [];
const nativeOffset328LoadsByFunction = new Map();
for (const load of nativeOffset328Census.loads) {
  const functionStart = load.function_start.toLowerCase();
  if (!nativeOffset328LoadsByFunction.has(functionStart)) nativeOffset328LoadsByFunction.set(functionStart, []);
  nativeOffset328LoadsByFunction.get(functionStart).push(load);
}
const nativeOffset328FunctionLocations = new Map(
  nativeOffset328Census.function_starts.map((functionStart) => [functionStart.toLowerCase(), []]),
);
if (nativeOffset328LoadsByFunction.size !== nativeOffset328Census.unique_function_count
    || [...nativeOffset328LoadsByFunction.keys()].some((address) => !nativeOffset328FunctionLocations.has(address))) {
  throw new Error('The native +0x328 load list does not agree with its unique function-start census.');
}
for (const filePath of fullManagedIsilFiles) {
  const relativePath = relative(fullManagedIsilRoot, filePath).split(sep).join('/');
  const bytes = readFileSync(filePath);
  fullManagedIsilHasher.update(relativePath).update('\0').update(bytes).update('\0');
  const lines = bytes.toString('utf8').split(/\r?\n/);
  let currentMethod = null;
  for (let lineIndex = 0; lineIndex < lines.length; lineIndex += 1) {
    const line = lines[lineIndex];
    const methodHeader = /^Method:\s*(.+?)\s*$/.exec(line);
    if (methodHeader) currentMethod = methodHeader[1];
    if (/\bequiptime\b/i.test(line)) {
      equiptimeNameReferenceLines.push({ file: relativePath, line: lineIndex + 1, text: line.trim() });
    }
    const instructionAddress = /^\s*(0x[0-9A-Fa-f]+)\s+/.exec(line)?.[1]?.toLowerCase();
    if (instructionAddress && nativeOffset328FunctionLocations.has(instructionAddress)) {
      nativeOffset328FunctionLocations.get(instructionAddress).push({
        function_start: instructionAddress,
        assembly: relativePath.split('/')[0],
        file: relativePath,
        method: currentMethod,
        line: lineIndex + 1,
      });
    }
  }
}
const fullManagedIsilCorpusHash = fullManagedIsilHasher.digest('hex');
if (fullManagedIsilFiles.length !== expectedFullManagedIsilCorpus.file_count
    || fullManagedIsilCorpusHash !== expectedFullManagedIsilCorpus.sha256) {
  throw new Error(`Full managed ISIL corpus changed: ${fullManagedIsilFiles.length} files, ${fullManagedIsilCorpusHash}`);
}
if (equiptimeNameReferenceLines.length !== 0) {
  throw new Error(`equiptime has new managed ISIL name references that need mapping: ${JSON.stringify(equiptimeNameReferenceLines)}`);
}

const nativeOffset328ManagedMethodMap = [...nativeOffset328FunctionLocations.entries()]
  .sort(([left], [right]) => Number.parseInt(left, 16) - Number.parseInt(right, 16))
  .map(([functionStart, locations]) => {
    if (locations.length !== 1 || !locations[0].method) {
      throw new Error(`Native function ${functionStart} mapped to ${locations.length} managed ISIL method entries.`);
    }
    const loads = nativeOffset328LoadsByFunction.get(functionStart);
    return {
      function_start: functionStart,
      assembly: locations[0].assembly,
      file: locations[0].file,
      method: locations[0].method,
      native_load_count: loads.length,
      native_load_addresses: loads.map(({ address }) => address)
        .sort((left, right) => Number.parseInt(left, 16) - Number.parseInt(right, 16)),
      exact_virtual_dispatch_pattern_count: loads.filter(({ exact_virtual_dispatch_pattern }) => exact_virtual_dispatch_pattern).length,
    };
  });
if (nativeOffset328ManagedMethodMap.length !== nativeOffset328Census.unique_function_count) {
  throw new Error('Not every native +0x328 function start was mapped to managed ISIL.');
}
const gameAssemblyOffset328Methods = nativeOffset328ManagedMethodMap
  .filter(({ assembly }) => assembly === 'Assembly-CSharp');
if (gameAssemblyOffset328Methods.length !== 1
    || gameAssemblyOffset328Methods[0].file !== 'Assembly-CSharp/resizew.txt'
    || gameAssemblyOffset328Methods[0].method !== 'System.Void SetLayoutHorizontal()'
    || gameAssemblyOffset328Methods[0].native_load_addresses.length !== 1
    || gameAssemblyOffset328Methods[0].native_load_addresses[0] !== '0x00be6d84'
    || gameAssemblyOffset328Methods[0].exact_virtual_dispatch_pattern_count !== 1) {
  throw new Error(`Unexpected Assembly-CSharp +0x328 consumer candidates: ${JSON.stringify(gameAssemblyOffset328Methods)}`);
}
const nativeOffset328AssemblyCounts = Object.fromEntries(
  [...nativeOffset328ManagedMethodMap.reduce((counts, row) => counts.set(row.assembly, (counts.get(row.assembly) ?? 0) + 1), new Map())]
    .sort(([left], [right]) => left.localeCompare(right)),
);

function methodBody(text, signature) {
  const start = text.indexOf(`Method: ${signature}`);
  if (start < 0) throw new Error(`Cpp2IL method ${signature} is missing`);
  const end = text.indexOf('\nMethod: ', start + 1);
  return text.slice(start, end < 0 ? text.length : end);
}

function methodInstructions(text, signature) {
  return Object.fromEntries([...methodBody(text, signature).matchAll(/^\s*(0x[0-9A-Fa-f]+)\s+(.+?)\s*$/gm)]
    .map(([, address, instruction]) => [address.toLowerCase(), instruction.trim()]));
}

function parseLdrX(instruction) {
  const match = /^LDR X(\d+), \[X(\d+) \+ 0x([0-9A-Fa-f]+)\]$/.exec(instruction);
  if (!match) return null;
  return { destination: Number(match[1]), base: Number(match[2]), offset: Number.parseInt(match[3], 16) };
}

function encodeLdrX(instruction) {
  const parsed = parseLdrX(instruction);
  if (!parsed || parsed.offset % 8 !== 0) throw new Error(`Unsupported LDR X instruction: ${instruction}`);
  return (0xF9400000 | ((parsed.offset / 8) << 10) | (parsed.base << 5) | parsed.destination) >>> 0;
}

function virtualAddressToFileOffset(va) {
  const commandCount = frameworkBytes.readUInt32LE(16);
  let cursor = 32;
  for (let index = 0; index < commandCount; index += 1) {
    const command = frameworkBytes.readUInt32LE(cursor);
    const commandSize = frameworkBytes.readUInt32LE(cursor + 4);
    if (command === 0x19) {
      const vmAddress = frameworkBytes.readBigUInt64LE(cursor + 24);
      const fileOffset = frameworkBytes.readBigUInt64LE(cursor + 40);
      const fileSize = frameworkBytes.readBigUInt64LE(cursor + 48);
      const targetAddress = BigInt(va);
      if (targetAddress >= vmAddress && targetAddress + 4n <= vmAddress + fileSize) {
        return Number(fileOffset + targetAddress - vmAddress);
      }
    }
    cursor += commandSize;
  }
  throw new Error(`Native address 0x${va.toString(16)} is not file-backed`);
}

function rawWordAtVa(address) {
  return frameworkBytes.readUInt32LE(virtualAddressToFileOffset(Number.parseInt(address, 16)));
}

function verifyRawLdrX(address, instruction) {
  const actualWord = rawWordAtVa(address);
  const expectedWord = encodeLdrX(instruction);
  if (actualWord !== expectedWord) {
    throw new Error(`Raw ARM64 mismatch at ${address}: expected 0x${expectedWord.toString(16)}, found 0x${actualWord.toString(16)}`);
  }
  return `0x${actualWord.toString(16).padStart(8, '0')}`;
}

function adrpPageAtVa(address) {
  const pc = Number.parseInt(address, 16);
  const word = rawWordAtVa(address);
  if (((word & 0x9F000000) >>> 0) !== 0x90000000) return null;
  let immediate = (((word >>> 5) & 0x7FFFF) << 2) | ((word >>> 29) & 3);
  if (immediate & (1 << 20)) immediate -= 1 << 21;
  return { destination: word & 31, page: (pc & ~0xFFF) + (immediate << 12), word };
}

function addXImmediateAtVa(address) {
  const word = rawWordAtVa(address);
  if (((word & 0xFFC00000) >>> 0) !== 0x91000000) return null;
  return {
    destination: word & 31,
    base: (word >>> 5) & 31,
    immediate: ((word >>> 10) & 0xFFF) << ((word >>> 22) & 1 ? 12 : 0),
    word,
  };
}

function findDnsTypeInfoPair(instructions, beforeAddress) {
  const limit = Number.parseInt(beforeAddress, 16);
  const sorted = Object.entries(instructions)
    .filter(([address]) => Number.parseInt(address, 16) < limit)
    .sort(([left], [right]) => Number.parseInt(left, 16) - Number.parseInt(right, 16));
  const pairs = [];
  for (let index = 0; index < sorted.length; index += 1) {
    const [addAddress, addInstruction] = sorted[index];
    const addText = /^ADD X(\d+), X(\d+), 0x([0-9A-Fa-f]+)$/.exec(addInstruction);
    if (!addText || Number(addText[1]) !== Number(addText[2])
        || Number.parseInt(addText[3], 16) !== (dnsTypeInfoGlobalVa & 0xFFF)) continue;
    const addRaw = addXImmediateAtVa(addAddress);
    if (!addRaw || addRaw.destination !== Number(addText[1])
        || addRaw.base !== Number(addText[2])
        || addRaw.immediate !== (dnsTypeInfoGlobalVa & 0xFFF)) continue;
    for (let previous = Math.max(0, index - 3); previous < index; previous += 1) {
      const [adrpAddress, adrpInstruction] = sorted[previous];
      const adrpText = /^ADRP X(\d+), 0x[0-9A-Fa-f]+$/.exec(adrpInstruction);
      if (!adrpText || Number(adrpText[1]) !== Number(addText[1])) continue;
      const adrpRaw = adrpPageAtVa(adrpAddress);
      if (!adrpRaw || adrpRaw.destination !== Number(adrpText[1])
          || adrpRaw.page !== (dnsTypeInfoGlobalVa & ~0xFFF)) continue;
      pairs.push({
        type_info_global: `0x${dnsTypeInfoGlobalVa.toString(16)}`,
        adrp: { address: adrpAddress, instruction: adrpInstruction, raw_instruction_word: `0x${adrpRaw.word.toString(16).padStart(8, '0')}` },
        add: { address: addAddress, instruction: addInstruction, raw_instruction_word: `0x${addRaw.word.toString(16).padStart(8, '0')}` },
      });
      break;
    }
  }
  return pairs.at(-1) ?? null;
}

function verifyConsumerRead({ name, fileKey, signature, address, expectedFieldOffset }) {
  const instructions = methodInstructions(sourceTexts[fileKey], signature);
  const instruction = instructions[address.toLowerCase()];
  const parsed = parseLdrX(instruction ?? '');
  if (!parsed || parsed.offset !== expectedFieldOffset) {
    throw new Error(`${name} field read changed at ${address}: ${instruction ?? 'missing'}`);
  }
  const previousAddress = `0x${(Number.parseInt(address, 16) - 4).toString(16).padStart(8, '0')}`;
  const staticFieldsInstruction = instructions[previousAddress];
  const staticFieldsLoad = parseLdrX(staticFieldsInstruction ?? '');
  if (!staticFieldsLoad || staticFieldsLoad.offset !== 0xB8) {
    throw new Error(`${name} read at ${address} is no longer preceded by an Il2CppClass.static_fields load`);
  }
  const dnsTypeInfoPair = findDnsTypeInfoPair(instructions, address);
  if (!dnsTypeInfoPair) throw new Error(`${name} read at ${address} has no preceding raw dns TypeInfo global reference`);
  return {
    method: signature,
    address,
    instruction,
    raw_instruction_word: verifyRawLdrX(address, instruction),
    static_fields_load: { address: previousAddress, instruction: staticFieldsInstruction },
    dns_type_info_pair: dnsTypeInfoPair,
  };
}

const tableConsumerSites = {
  shop: [
    { name: 'shop', fileKey: 'rootIsil', signature: 'System.Void showshop0(System.Int32 type)', address: '0x00B62C58', expectedFieldOffset: 0x2E0 },
    { name: 'shop', fileKey: 'rootIsil', signature: 'System.Void buydrug()', address: '0x00BDEF5C', expectedFieldOffset: 0x2E0 },
    { name: 'shop', fileKey: 'shopClosure1', signature: 'System.Void <showshop0>b__4()', address: '0x00BF9C54', expectedFieldOffset: 0x2E0 },
  ],
  shopma: [
    { name: 'shopma', fileKey: 'rootIsil', signature: 'System.Void buydrug0(System.String text)', address: '0x00BDF2F8', expectedFieldOffset: 0x2E8 },
    { name: 'shopma', fileKey: 'rootIsil', signature: 'System.Void buydrug0(System.String text)', address: '0x00BDF360', expectedFieldOffset: 0x2E8 },
    { name: 'shopma', fileKey: 'rootIsil', signature: 'System.Void buydrug0(System.String text)', address: '0x00BDF43C', expectedFieldOffset: 0x2E8 },
    { name: 'shopma', fileKey: 'rootIsil', signature: 'System.Void buydrug0(System.String text)', address: '0x00BDF4A4', expectedFieldOffset: 0x2E8 },
    { name: 'shopma', fileKey: 'shopClosure0', signature: 'System.Void <showshop0>b__0()', address: '0x00BF93DC', expectedFieldOffset: 0x2E8 },
    { name: 'shopma', fileKey: 'shopClosure0', signature: 'System.Void <showshop0>b__0()', address: '0x00BF9500', expectedFieldOffset: 0x2E8 },
    { name: 'shopma', fileKey: 'shopClosure0', signature: 'System.Void <showshop0>b__1()', address: '0x00BF97A4', expectedFieldOffset: 0x2E8 },
    { name: 'shopma', fileKey: 'shopClosure0', signature: 'System.Void <showshop0>b__1()', address: '0x00BF98C8', expectedFieldOffset: 0x2E8 },
  ],
};
const verifiedTableConsumerSites = Object.fromEntries(Object.entries(tableConsumerSites).map(([name, sites]) => [
  name, sites.map(verifyConsumerRead),
]));

const shopBuyInstructions = methodInstructions(sourceTexts.rootIsil, 'System.Void buydrug()');
const shopPurchaseGuard = {
  '0x00bdef5c': 'LDR X24, [X9 + 0x2E0]',
  '0x00bdef84': 'LDR W8, [X24 + 0x18]',
  '0x00bdef88': 'CMP W0, W8',
  '0x00bdef90': 'ADD X8, X24, W0, 0x2, SXTW',
  '0x00bdef94': 'LDR W8, [X8 + 0x20]',
  '0x00bdef98': 'CMP W22, W8',
  '0x00bdef9c': 'B.GE 0xBDEFFC',
};
for (const [address, instruction] of Object.entries(shopPurchaseGuard)) {
  if (shopBuyInstructions[address] !== instruction) {
    throw new Error(`dns.shop purchase bound changed at ${address}: ${shopBuyInstructions[address] ?? 'missing'}`);
  }
}

const equiptimeOffsetLoads = [];
for (const [fileName, text] of isilTexts) {
  const lines = text.split(/\r?\n/);
  let currentMethod = null;
  for (const line of lines) {
    const methodMatch = /^Method: (.+)$/.exec(line);
    if (methodMatch) currentMethod = methodMatch[1];
    const instructionMatch = /^\s*(0x[0-9A-Fa-f]+)\s+(LDR X\d+, \[X\d+ \+ 0x328\])\s*$/.exec(line);
    if (instructionMatch) equiptimeOffsetLoads.push({
      file: fileName,
      method: currentMethod,
      address: instructionMatch[1],
      instruction: instructionMatch[2],
    });
  }
}
if (equiptimeOffsetLoads.length !== 1
    || equiptimeOffsetLoads[0].file !== 'resizew.txt'
    || equiptimeOffsetLoads[0].method !== 'System.Void SetLayoutHorizontal()'
    || equiptimeOffsetLoads[0].address.toLowerCase() !== '0x00be6d84') {
  throw new Error(`Unexpected Assembly-CSharp LDR X access at dns.equiptime offset: ${JSON.stringify(equiptimeOffsetLoads)}`);
}
const resizewInstructions = methodInstructions(sourceTexts.resizewIsil, 'System.Void SetLayoutHorizontal()');
if (resizewInstructions['0x00be6d80'] !== 'LDR X8, [X0]'
    || resizewInstructions['0x00be6d88'] !== 'LDR X1, [X8 + 0x330]'
    || resizewInstructions['0x00be6d8c'] !== 'BLR X9') {
  throw new Error('The equiptime-offset collision no longer matches resizew.SetLayoutHorizontal vtable dispatch.');
}
const equiptimeCollisionWord = verifyRawLdrX('0x00BE6D84', 'LDR X9, [X8 + 0x328]');

const nativeFields = new Map(candidateEvidence.direct_field_candidates.map((field) => [field.name, field]));
const unmapped = NATIVE_STATIC_FIELD_CANDIDATES.unmappedArrays;
const names = Object.keys(unmapped).sort();
const equiptimeWorktime6 = recoveredData.nested_tables.worktime.rows[6];
const equiptimeField = nativeFields.get('equiptime');
if (JSON.stringify(unmapped.equiptime.values) !== JSON.stringify(equiptimeWorktime6.values)
    || unmapped.equiptime.valueRelationship?.numericValuesMatch !== 'dns.worktime[6]'
    || unmapped.equiptime.valueRelationship?.nativeFieldIsDistinct !== true
    || JSON.stringify(NATIVE_GAME_TABLES.equiptime) !== JSON.stringify(unmapped.equiptime.values)
    || equiptimeField.native_field_offset !== unmapped.equiptime.nativeFieldOffset
    || equiptimeWorktime6.field_rva.sha256 === unmapped.equiptime.fieldRvaSha256) {
  throw new Error('dns.equiptime numeric match or distinct FieldRVA identity changed.');
}
const equiptimeValueIdentity = {
  status: 'EXACT_NUMERIC_SEQUENCE_MATCH_SEPARATE_NATIVE_FIELDS',
  compared_table: 'dns.worktime[6]',
  equiptime_values: unmapped.equiptime.values,
  worktime_row_values: equiptimeWorktime6.values,
  equiptime_field: {
    declared_type: equiptimeField.declared_type,
    native_field_offset: equiptimeField.native_field_offset,
    field_rva_sha256: equiptimeField.field_rva_sha256,
  },
  worktime_field: {
    declared_type: recoveredData.nested_tables.worktime.declared_type,
    native_field_offset: recoveredData.nested_tables.worktime.native_field_offset,
    row_field_rva_sha256: equiptimeWorktime6.field_rva.sha256,
  },
  interpretation: 'The numeric sequences match exactly, but the fields have separate native offsets, types, and FieldRVA blobs. This does not prove an alias, shared consumer, or runtime role for dns.equiptime.',
};
const rows = [];
const mappedConsumers = [];
for (const name of names) {
  const candidate = unmapped[name];
  const direct = nativeFields.get(name);
  if (!direct) throw new Error(`${name} has no direct native field candidate.`);
  if (direct.field_rva_status !== 'resolved') throw new Error(`${name} FieldRVA is not resolved.`);
  if (candidate.declaredType !== direct.declared_type
      || candidate.nativeFieldOffset !== direct.native_field_offset
      || candidate.fieldRvaSha256 !== direct.field_rva_sha256
      || candidate.values.length !== direct.native_array_length
      || JSON.stringify(candidate.values) !== JSON.stringify(direct.typed_values)) {
    throw new Error(`${name} does not match the native FieldRVA record.`);
  }
  if (candidate.runtimeUse !== 'unresolved') {
    if (!candidate.staticConsumer) throw new Error(`${name} has a mapped runtimeUse but no static consumer description.`);
    mappedConsumers.push({
      name,
      runtime_use: candidate.runtimeUse,
      static_consumer: candidate.staticConsumer,
      direct_consumer_sites: verifiedTableConsumerSites[name] ?? [],
    });
    continue;
  }
  rows.push({
    name,
    declared_type: direct.declared_type,
    native_field_offset: direct.native_field_offset,
    field_rva_sha256: direct.field_rva_sha256,
    values: direct.typed_values,
    value_count: direct.typed_values.length,
    runtime_use: 'unresolved',
    consumer_scan: candidate.consumerScan ?? null,
    static_consumer: candidate.staticConsumer ?? null,
  });
}

const report = {
  status: 'PASS_HASH_PINNED_STATIC_TABLE_VALUE_COVERAGE',
  checked_at: new Date().toISOString(),
  target: {
    bundle_id: target.bundle_id,
    app_version: target.app_version,
    unityframework_sha256: target.unityframework_sha256,
    metadata_sha256: target.metadata_sha256,
    installed_framework_path: installedFramework.path,
    installed_framework_verified: true,
  },
  summary: {
    unmapped_primitive_tables_in_prototype_data: rows.length,
    exact_values_preserved: rows.reduce((total, row) => total + row.value_count, 0),
    fields_with_resolved_FieldRVA_bytes: rows.filter((row) => row.field_rva_sha256).length,
    static_consumers_traced_here: rows.filter((row) => row.static_consumer).length
      + mappedConsumers.filter((row) => row.static_consumer).length,
    arrays_with_partially_mapped_consumers: mappedConsumers.length,
    new_direct_consumer_arrays_mapped: Object.keys(verifiedTableConsumerSites).length,
    equiptime_static_values_projected_to_native_game_tables: 1,
    equiptime_direct_dns_reads_in_assembly_csharp_isil: 0,
    equiptime_native_dns_typeinfo_functions_scanned: nativeDnsStaticFieldScan.coverage.functions_referencing_dns_typeinfo,
    equiptime_native_dns_typeinfo_reference_pairs: nativeDnsStaticFieldScan.coverage.dns_typeinfo_adrp_add_pairs,
    equiptime_direct_native_reads_in_dns_typeinfo_functions: nativeEquiptimeScan.direct_loads,
    native_il2cpp_plus_328_load_instructions_scanned: nativeOffset328Census.load_instruction_count,
    native_il2cpp_plus_328_unique_functions_mapped: nativeOffset328Census.unique_function_count,
    native_il2cpp_plus_328_exact_virtual_dispatch_patterns: nativeOffset328Census.exact_virtual_dispatch_pattern_count,
    native_il2cpp_plus_328_functions_mapped_to_managed_isil: nativeOffset328ManagedMethodMap.length,
    assembly_csharp_plus_328_candidate_functions: gameAssemblyOffset328Methods.length,
    equiptime_numeric_values_match_worktime6: true,
    assembly_csharp_isil_files_scanned: isilFiles.length,
    equiptime_named_references_in_full_managed_isil_corpus: equiptimeNameReferenceLines.length,
    full_managed_isil_files_scanned: fullManagedIsilFiles.length,
    runtime_behavior_compared_here: 0,
  },
  tables: rows,
  mapped_consumers: mappedConsumers,
  consumer_trace: {
    shop: {
      native_field_offset: '0x2e0',
      values: unmapped.shop.values,
      category_selection_bounds: unmapped.shop.values.map((upperBound, categoryIndex) => ({
        category_index: categoryIndex,
        exclusive_upper_bound: upperBound,
        nonnegative_value_preview: Array.from({ length: upperBound }, (_, index) => index),
      })),
      direct_consumer_sites: verifiedTableConsumerSites.shop,
      purchase_guard: Object.entries(shopPurchaseGuard).map(([address, instruction]) => ({ address, instruction })),
      lower_bound: 'The compared root.fishes selection is rejected at >= dns.shop[parsedCategory]; this branch does not establish rejection of negative values.',
      interpretation: 'root.showshop0 reads dns.shop while building the store view. root.buydrug indexes dns.shop by its parsed category value and branches away when the root.fishes selection is greater than or equal to that entry; each value is the exclusive upper bound for that category selection.',
    },
    shopma: {
      native_field_offset: '0x2e8',
      values: unmapped.shopma.values,
      direct_consumer_sites: verifiedTableConsumerSites.shopma,
      interpretation: 'The root.showshop0 b__0/b__1 callbacks display each shopma[index] beside the localized g{index}/r{index} material name. root.buydrug0 adds the indexed quantity to grass{index}/rock{index} in the native float ledger in its corresponding response branches. The localized shopma0/shopma1 text labels the unit 個 and says the purchased resources expire at reincarnation.',
    },
    equiptime: {
      native_field_offset: '0x328',
      declared_type: 'Int32[]',
      values: unmapped.equiptime.values,
      prototype_data_projection: {
        status: 'PASS_EXACT_NATIVE_VALUES_PRESERVED_WITH_UNRESOLVED_CONSUMER',
        path: 'src/data.mjs:NATIVE_GAME_TABLES.equiptime',
        values: NATIVE_GAME_TABLES.equiptime,
      },
      value_identity: equiptimeValueIdentity,
      direct_dns_reads_in_assembly_csharp_isil: 0,
      full_managed_isil_name_scan: {
        status: 'PASS_NO_NAMED_EQUIPTIME_REFERENCES',
        files_scanned: fullManagedIsilFiles.length,
        corpus_sha256: fullManagedIsilCorpusHash,
        reference_lines: equiptimeNameReferenceLines,
      },
      native_dns_typeinfo_scan: {
        report: paths.nativeDnsStaticFieldScan,
        status: nativeDnsStaticFieldScan.status,
        unityframework_sha256: nativeDnsStaticFieldScan.target.unityframework_sha256,
        lc_function_starts_count: nativeDnsStaticFieldScan.coverage.lc_function_starts_count,
        dns_typeinfo_reference_pairs: nativeDnsStaticFieldScan.coverage.dns_typeinfo_adrp_add_pairs,
        functions_referencing_dns_typeinfo: nativeDnsStaticFieldScan.coverage.functions_referencing_dns_typeinfo,
        direct_loads: nativeEquiptimeScan.direct_loads,
        observed_offset_accesses: nativeEquiptimeScan.observed_dns_typeinfo_function_accesses,
        initializer_store: nativeEquiptimeScan.initializer_store,
        interpretation: 'Across the functions carrying direct dns TypeInfo references, the only +0x328 access is the dns static-constructor initializer store; no direct load of equiptime was found. This is bounded negative evidence, not proof of global non-use.',
      },
      native_il2cpp_offset_328_census: {
        report: paths.nativeDnsStaticFieldScan,
        section: `__TEXT,${nativeOffset328Census.section}`,
        load_instruction_count: nativeOffset328Census.load_instruction_count,
        unique_function_count: nativeOffset328Census.unique_function_count,
        exact_virtual_dispatch_pattern_count: nativeOffset328Census.exact_virtual_dispatch_pattern_count,
        loads_not_matching_exact_virtual_dispatch_pattern: nativeOffset328Census.loads_not_matching_exact_virtual_dispatch_pattern,
        functions_referencing_dns_typeinfo: nativeOffset328Census.functions_referencing_dns_typeinfo,
        functions_mapped_to_managed_isil: nativeOffset328ManagedMethodMap.length,
        assembly_function_counts: nativeOffset328AssemblyCounts,
        managed_method_map: nativeOffset328ManagedMethodMap,
        interpretation: 'This census follows every managed +0x328 LDR X to its hash-pinned Cpp2IL ISIL function entry. It identifies one Assembly-CSharp method, resizew.SetLayoutHorizontal, whose exact +0x330 metadata load and BLR sequence is a virtual dispatch. The other same-offset loads are not classified as equiptime field reads by offset alone.',
      },
      same_offset_collision: {
        ...equiptimeOffsetLoads[0],
        role: 'virtual dispatch: X8 is loaded from [X0], the function pointer is loaded from vtable slot +0x328, the signature metadata is loaded from +0x330, and BLR X9 performs the indirect call.',
        raw_instruction_word: equiptimeCollisionWord,
      },
    },
  },
  source_hashes: Object.fromEntries(Object.entries(expectedSourceHashes).map(([key, expectedHash]) => [
    key, expectedHash,
  ]).concat([['isil_assembly_csharp_corpus', isilCorpusHash], ['isil_full_managed_corpus', fullManagedIsilCorpusHash]]).concat(Object.entries(paths)
    .filter(([key]) => !Object.hasOwn(expectedSourceHashes, key)
      && key !== 'isilDirectory' && key !== 'fullManagedIsilDirectory')
    .map(([key, relativePath]) => [key, sha256(readFileSync(resolve(root, relativePath)))]))),
  source_hash_scope: {
    full_managed_isil: {
      root: paths.fullManagedIsilDirectory,
      included_files: '**/*.txt only',
      file_count: fullManagedIsilFiles.length,
      sha256: fullManagedIsilCorpusHash,
      excluded_artifacts: [{
        path_pattern: '<pinned-source>/**/__pycache__/**',
        recorded_creation_time_local: '2026-10-30 11:29 (Owner-provided)',
        included_in_full_managed_isil_hash: false,
        reason: 'The hash input is limited to .txt files under the Cpp2IL IsilDump root; generated Python bytecode is not source evidence and is outside that file set.',
      }],
    },
  },
  limitations: [
    'The values are tied to resolved native FieldRVA blobs and the installed 1.368 binary. saleg, saler, and gongdeeffect are covered by the material-market report; peoples and tag_start are covered by separate consumer reports; tag_gd is mapped as the selected-trait term in root.cgongde; lg_gd is an indexed root.startgame/root.cgongde term, but the fresh-start person input and full starting gongde value remain unresolved.',
    'shop exclusive category-selection bounds are mapped; this branch does not establish negative-value handling, localized category/product names, product prices or complete payment behavior. shopma entry-to-resource reward semantics are mapped, but the external payment product/receipt contract remains outside this static table analysis. equiptime exact values are now preserved as NATIVE_GAME_TABLES.equiptime; the array exactly matches worktime[6], but is a separately declared Int32[] field with a different FieldRVA blob and no verified semantic link. It has no direct dns-field load in the 161-file Assembly-CSharp ISIL corpus, no named reference in the hash-pinned 6,500-file managed ISIL corpus, and no direct load among the 409 UnityFramework functions carrying dns TypeInfo references; that native scan finds only the .cctor initializer store. The sole Assembly-CSharp +0x328 LDR X collision is a virtual-method dispatch in resizew.SetLayoutHorizontal. Cached pointers, computed/register-offset accesses, reflection, runtime-generated access, and code outside the scanned functions or binary remain possible.',
    'The complete __TEXT,il2cpp +0x328 load census is an offset-based inventory, not proof that the 272 instructions access dns.equiptime. It maps 193 native function entries to the managed ISIL corpus; 95 loads match the exact virtual-dispatch instruction sequence, and the remaining 177 stay semantically unclassified.',
    'Static consumer traces do not establish controlled original-app runtime or screen parity.',
    'Unity random behavior, downstream consumers, and controlled original-app input/output parity are outside this static table check.',
  ],
};

const output = resolve(root, 'research/evidence/native-unmapped-static-table-analysis.json');
writeFileSync(output, `${JSON.stringify(report, null, 2)}\n`);
process.stdout.write(`${JSON.stringify({
  status: report.status,
  tables: report.summary.unmapped_primitive_tables_in_prototype_data,
  values: report.summary.exact_values_preserved,
  arrays_with_partially_mapped_consumers: report.summary.arrays_with_partially_mapped_consumers,
  new_direct_consumer_arrays_mapped: report.summary.new_direct_consumer_arrays_mapped,
  equiptime_direct_dns_reads_in_assembly_csharp_isil: report.summary.equiptime_direct_dns_reads_in_assembly_csharp_isil,
  equiptime_named_references_in_full_managed_isil_corpus: report.summary.equiptime_named_references_in_full_managed_isil_corpus,
  full_managed_isil_files_scanned: report.summary.full_managed_isil_files_scanned,
  native_il2cpp_plus_328_load_instructions_scanned: report.summary.native_il2cpp_plus_328_load_instructions_scanned,
  native_il2cpp_plus_328_unique_functions_mapped: report.summary.native_il2cpp_plus_328_unique_functions_mapped,
  native_il2cpp_plus_328_functions_mapped_to_managed_isil: report.summary.native_il2cpp_plus_328_functions_mapped_to_managed_isil,
  report: 'research/evidence/native-unmapped-static-table-analysis.json',
}, null, 2)}\n`);
