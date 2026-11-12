import { mkdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const project = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const baseUrl = (process.env.NATIVE_REPLICA_URL ?? 'http://localhost:4174').replace(/\/$/, '');
const response = await fetch(`${baseUrl}/api/native-save/summary`, { cache: 'no-store' });
if (!response.ok) throw new Error(`Local native-save summary returned HTTP ${response.status}.`);
const payload = await response.json();
if (payload?.available !== true || !payload.report || typeof payload.report !== 'object') {
  throw new Error('Local app did not expose a readable native-save summary.');
}

const report = payload.report;
const countFields = [
  'nativeEquipmentFaceTablesAvailable',
  'nativeEquipmentFacesAvailable',
  'nativeEquipmentFacesImported',
  'nativeEquipmentFaceDuplicateRowsCollapsed',
  'nativeEquipmentFaceConflictIdsSkipped',
  'nativeEquipmentFaceOrphanRowsSkipped',
  'nativeEquipmentFaceInvalidRowsSkipped',
];
for (const key of countFields) {
  if (!Number.isSafeInteger(report[key]) || report[key] < 0) {
    throw new TypeError(`Local native-save summary is missing a valid aggregate ${key}.`);
  }
}

const evidence = {
  schema_version: 1,
  checked_at: new Date().toISOString(),
  status: 'PASS_LIVE_LOCAL_NATIVE_EQUIPMENT_FACE_SUMMARY',
  target: { application: '/Applications/建立门派.app', version: report.sourceBuild ?? 'unknown' },
  observation: {
    method: 'Read-only GET from the restarted local replica server.',
    endpoint: `${baseUrl}/api/native-save/summary`,
    http_status: response.status,
    save_available: payload.available,
  },
  aggregate_counts: Object.fromEntries(countFields.map((key) => [key, report[key]])),
  limits: [
    'This verifies the current local save through the summary route, not the browser import-confirm action.',
    'Original-app portrait pixel parity, remote queue delivery, and Unity RNG parity remain unverified.',
  ],
  privacy: 'Only aggregate import counts are retained; no save identifiers, person records, equipment IDs, or face-vector values are emitted.',
};

const output = path.join(project, 'research/evidence/native-equipment-soul-face-live-summary.json');
mkdirSync(path.dirname(output), { recursive: true });
writeFileSync(output, `${JSON.stringify(evidence, null, 2)}\n`);
process.stdout.write(`${JSON.stringify(evidence, null, 2)}\n`);
