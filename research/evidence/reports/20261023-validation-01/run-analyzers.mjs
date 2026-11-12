import { spawnSync } from 'node:child_process';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
const reportRoot = path.dirname(new URL(import.meta.url).pathname);
const artifactRoot = path.join(reportRoot, 'artifacts', 'analyzers');
mkdirSync(artifactRoot, { recursive: true });
const pkg = JSON.parse(readFileSync('package.json', 'utf8'));
const skip = new Set(['analyze:growth', 'analyze:native-save-directory']);
const commands = Object.keys(pkg.scripts).filter((name) => name.startsWith('analyze:') && !skip.has(name));
const results = [];
for (const name of commands) {
  process.stdout.write(`RUN ${name}\n`);
  const result = spawnSync('npm', ['run', name], { encoding: 'utf8', timeout: 120000, maxBuffer: 8 * 1024 * 1024 });
  const output = `${result.stdout ?? ''}${result.stderr ?? ''}`;
  const logPath = path.join(artifactRoot, `${name.replaceAll(':', '-')}.log`);
  writeFileSync(logPath, output);
  const row = { command: `npm run ${name}`, status: result.status === 0 ? 'PASS' : 'FAIL', exit_code: result.status, signal: result.signal ?? null, timed_out: result.error?.code === 'ETIMEDOUT', output_artifact: path.relative(reportRoot, logPath), tail: output.split('\n').slice(-12).join('\n') };
  results.push(row);
  process.stdout.write(`${row.status} ${name}${row.timed_out ? ' (timeout)' : ''}\n`);
}
const summary = { executed: results.length, passed: results.filter((x) => x.status === 'PASS').length, failed: results.filter((x) => x.status === 'FAIL').length, skipped: [...skip].map((name) => ({ command: `npm run ${name}`, reason: name === 'analyze:growth' ? 'Executed separately and recorded in artifacts/analyze-growth.log to avoid duplicate Cpp2IL cache regeneration.' : 'The analyzer is exercised with a synthetic directory; this runner does not read personal native-save files.' })), results };
writeFileSync(path.join(artifactRoot, 'summary.json'), JSON.stringify(summary, null, 2) + '\n');
console.log(JSON.stringify({ executed: summary.executed, passed: summary.passed, failed: summary.failed, skipped: summary.skipped }));
if (summary.failed) process.exitCode = 1;
