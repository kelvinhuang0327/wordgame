import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const evidence = JSON.parse(readFileSync(path.join(projectRoot, 'research/evidence/recreation-assets.json'), 'utf8'));
const face = evidence.native_face_layers;

test('every native face selector has a source-pinned, full-frame exported PNG', (t) => {
  // Exported PNGs live under gitignored public/assets/; skip on clean checkouts.
  const firstAsset = Object.values(face.assets)[0];
  if (!firstAsset || !existsSync(path.join(projectRoot, firstAsset.output))) {
    t.skip('exported face assets not present in this checkout');
    return;
  }
  const requiredCount = Object.values(face.index_limits_by_family)
    .flatMap((parts) => Object.values(parts))
    .reduce((total, maximum) => total + maximum + 1, 0);
  assert.deepEqual(face.missing, []);
  assert.equal(face.expected_count, requiredCount);
  assert.equal(face.exported_count, requiredCount);
  assert.equal(Object.keys(face.assets).length, requiredCount);
  assert.ok(Object.values(evidence.source_asset_sha256).every((hash) => /^[a-f0-9]{64}$/.test(hash)));

  for (const [name, asset] of Object.entries(face.assets)) {
    const bytes = readFileSync(path.join(projectRoot, asset.output));
    assert.equal(bytes.toString('ascii', 1, 4), 'PNG');
    assert.deepEqual([bytes.readUInt32BE(16), bytes.readUInt32BE(20)], asset.source_frame, `${name} frame dimensions`);
    assert.equal(asset.width, asset.source_frame[0]);
    assert.equal(asset.height, asset.source_frame[1]);
    assert.deepEqual(asset.pivot, [0.5, 0.5], `${name} center pivot`);
    assert.equal(asset.pixels_per_unit, 100, `${name} pixels-per-unit`);
    assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256, `${name} content hash`);
    assert.equal(path.basename(asset.output), `${name}.png`);
  }

  for (const [name, asset] of Object.entries(face.tattoo_layers.assets)) {
    const bytes = readFileSync(path.join(projectRoot, asset.output));
    assert.deepEqual(asset.source_frame, [192, 192], `${name} tattoo source frame`);
    assert.deepEqual(asset.pivot, [0.5, 0.5], `${name} tattoo center pivot`);
    assert.equal(asset.pixels_per_unit, 100, `${name} tattoo pixels-per-unit`);
    assert.deepEqual([bytes.readUInt32BE(16), bytes.readUInt32BE(20)], [192, 192], `${name} tattoo export frame`);
    assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256, `${name} tattoo content hash`);
  }
});
