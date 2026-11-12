import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const workspace = resolve(fileURLToPath(new URL('..', import.meta.url)));
const sources = [
  {
    path: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/dns.txt',
    sha256: 'd362da024e739ea2559401d63797b98e1a07838a9ed7f2ed066d91023c1dfc28',
    signatures: [
      'Method: System.String EncryptDES(System.String pToEncrypt, System.String sKey)',
      'Method: System.String DecryptDES(System.String pToDecrypt, System.String sKey)',
      'Call Convert.ToBase64String',
      'Call Convert.FromBase64String',
      'Call DESCryptoServiceProvider..ctor',
      'Call CryptoStream.FlushFinalBlock',
    ],
  },
  {
    path: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt',
    sha256: '04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4',
    signatures: ['Call dns.EncryptDES', 'Method: System.Void savefloats()'],
  },
  {
    path: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root_NestedType__loadgame_d__46.txt',
    sha256: 'be433f9d95d08dfc65192a27736a5d5523bf1171ea045fb4e8932cb93df67292',
    signatures: ['Call dns.DecryptDES'],
  },
  {
    path: '.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicint.txt',
    sha256: '3a97c23fcd1ca5dafdd810d7c9b1f05f82332924c66bce5f4b2261ad1c028989',
    signatures: ['Method: System.String keytojson()', 'Method: System.String valuetojson()', 'Method: System.Boolean setre(System.String keys, System.String values)', 'Call JsonUtility.ToJson'],
  },
  {
    path: '.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/root.cs',
    sha256: '99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15',
    signatures: ['private string _uuid; //Field offset: 0x88'],
  },
];

for (const source of sources) {
  const bytes = readFileSync(resolve(workspace, source.path));
  const actualHash = createHash('sha256').update(bytes).digest('hex');
  if (actualHash !== source.sha256) throw new Error(`Source hash mismatch: ${source.path}`);
  const text = bytes.toString('utf8');
  for (const signature of source.signatures) {
    if (!text.includes(signature)) throw new Error(`Missing pinned save-format evidence in ${source.path}`);
  }
}

process.stdout.write(`${JSON.stringify({
  status: 'PASS_STATIC_SAVE_FORMAT',
  sourcesChecked: sources.length,
  nativePayload: 'UTF-8 JSON encrypted by DES and emitted as Base64',
  uuidUse: 'root._uuid at instance offset 0x88; dns EncryptDES/DecryptDES take the key as a method argument',
  mapEnvelope: '{"re":[...]}',
  loadPath: 'root.loadgame calls dns.DecryptDES before restoring paired key/value maps',
  inMemoryWriter: 'encryptNativeSavePayload and encodeNativeSaveMapPair generate aligned DES-CBC/PKCS7 Base64 map payloads without writing files',
  plaintextTableFormats: ['re-envelope', 'JSON array', 'bare JSON sequence with trailing comma', 'JSON-string-wrapped records'],
  scope: 'format, in-memory payload encoding, and read-only directory parsing are implemented; a separate importer maps supported live records and all unique equipment IDs, while native directory write-back, original-app acceptance, cross-device UUID handling, dead-person/history semantics, and original-app parity remain unverified',
})}\n`);
