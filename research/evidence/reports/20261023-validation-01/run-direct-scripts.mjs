import { spawnSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
const reportRoot = path.dirname(new URL(import.meta.url).pathname);
const artifactRoot = path.join(reportRoot, 'artifacts', 'direct-scripts');
mkdirSync(artifactRoot, { recursive: true });
const commands = [
  ['analyze_native_fightbar_layout', '.venv/bin/python scripts/analyze_native_fightbar_layout.py'],
  ['analyze_native_scene_startup_binding', '.venv/bin/python scripts/analyze_native_scene_startup_binding.py'],
  ['decode_native_exile_family', 'python3 scripts/decode_native_exile_family.py'],
  ['decode_native_exile_history', 'python3 scripts/decode_native_exile_history.py'],
  ['decode_native_calendar', 'python3 scripts/decode_native_calendar.py'],
  ['decode_native_retarspeed_literals', 'python3 scripts/decode_native_retarspeed_literals.py'],
  ['decode_native_retarspeed_xrefs', 'python3 scripts/decode_native_retarspeed_xrefs.py'],
  ['decode_native_time_initial_state', 'python3 scripts/decode_native_time_initial_state.py'],
  ['decode_native_time_speed', 'python3 scripts/decode_native_time_speed.py'],
  ['extract_person_growth_evidence', '.venv/bin/python scripts/extract_person_growth_evidence.py'],
  ['extract_static_game_data', 'python3 scripts/extract_static_game_data.py'],
  ['scan_work_scalar_writes', 'python3 scripts/scan_work_scalar_writes.py'],
  ['verify_native_book_names', 'node scripts/verify_native_book_names.mjs'],
];
const results=[];
for(const [name,command] of commands){
 process.stdout.write(`RUN ${command}\n`);
 const result=spawnSync('sh',['-lc',command],{encoding:'utf8',timeout:120000,maxBuffer:8*1024*1024});
 const output=`${result.stdout??''}${result.stderr??''}`;
 const log=path.join(artifactRoot,`${name}.log`); writeFileSync(log,output);
 const row={component_id:`script:${name}`,command,status:result.status===0?'PASS':'FAIL',exit_code:result.status,signal:result.signal??null,timed_out:result.error?.code==='ETIMEDOUT',output_artifact:path.relative(reportRoot,log),tail:output.split('\n').slice(-12).join('\n')};
 results.push(row);process.stdout.write(`${row.status} ${name}\n`);
}
const summary={executed:results.length,passed:results.filter(x=>x.status==='PASS').length,failed:results.filter(x=>x.status==='FAIL').length,results};
writeFileSync(path.join(artifactRoot,'summary.json'),JSON.stringify(summary,null,2)+'\n');
console.log(JSON.stringify({executed:summary.executed,passed:summary.passed,failed:summary.failed}));
if(summary.failed)process.exitCode=1;
