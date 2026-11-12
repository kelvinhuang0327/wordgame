import { createHash } from 'node:crypto';
import { writeFile } from 'node:fs/promises';
import { getNativeBookBaseName, getUniqueNativeBookName } from '../src/native-book-names.mjs';

// The loopback import endpoint only reads the native save and returns its
// projection. This verifier does not alter the original or browser save.
const origin = new URL(process.argv[2] ?? 'http://127.0.0.1:4174/');
if (origin.protocol !== 'http:' || !['127.0.0.1', 'localhost', '[::1]'].includes(origin.hostname)) {
  throw new Error('A local HTTP prototype server is required.');
}
const response = await fetch(new URL('/api/native-save/import', origin), {
  method: 'POST', headers: { Origin: origin.origin },
});
if (!response.ok) throw new Error(`Native save read failed: HTTP ${response.status}`);
const { game } = await response.json();
const books = game.techniques.filter((book) => book.nativeImportedRecord).sort((a, b) => a.id - b.id);
if (!books.length) throw new Error('No native books available; an empty sample cannot verify naming.');
const existingNames = new Set();
let baseMatches = 0;
let fullNameMatches = 0;
const mismatches = [];
const volumes = new Set();
for (const book of books) {
  const { conditions, effect } = book.nativeImportedRecord;
  const baseName = getNativeBookBaseName(conditions, effect);
  if (baseName === null) throw new Error(`Invalid native vectors for book ID ${book.id}`);
  const computed = getUniqueNativeBookName(baseName, existingNames);
  const suffix = book.name.slice(baseName.length);
  if (book.name.startsWith(baseName) && /^卷[壹貳參肆伍陸柒捌玖拾佰仟]+$/u.test(suffix)) baseMatches += 1;
  if (book.name === computed) fullNameMatches += 1;
  else mismatches.push(book.id);
  volumes.add(suffix);
  existingNames.add(book.name);
}
const report = {
  subject: 'Recovered book title and first-free volume rules versus installed native books',
  status: fullNameMatches === books.length && baseMatches === books.length ? 'PASS' : 'FAIL',
  checked_at: new Date().toISOString(),
  source: 'Read-only loopback native-save import projection; ordered by native book ID',
  sample_sha256: createHash('sha256').update(JSON.stringify(books.map(({ id, name, nativeImportedRecord }) => ({ id, name, nativeImportedRecord })))).digest('hex'),
  book_count: books.length,
  base_match_count: baseMatches,
  full_name_match_count: fullNameMatches,
  distinct_volume_count: volumes.size,
  mismatched_native_ids: mismatches,
  limitations: [
    'Existing save corroboration, not controlled original-app execution.',
    'The observed save does not establish effect magnitude or Unity RNG parity.',
    'No native save, browser save, or raw title/person record is written by this verifier.',
  ],
};
await writeFile(new URL('../research/evidence/native-book-name-save-validation.json', import.meta.url), `${JSON.stringify(report, null, 2)}\n`);
console.log(JSON.stringify(report));
if (report.status !== 'PASS') process.exitCode = 1;
