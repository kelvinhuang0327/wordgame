# Public repository audit (2026-12-10)

This repository is intentionally public (confirmed by the owner). This
document inventories what is exposed and records the result of a
secret-pattern scan. It is an inventory only: nothing was deleted or
rewritten, and no suspected secret content is reproduced here.

## Secret scan

Tool: `scripts/scan_secrets.py` (standard library only, no network).
It scans git-tracked files for credential-shaped patterns (private keys,
AWS/GitHub/Slack/Google tokens, JWTs, and generic credential assignments)
and reports only `path:line: type` — never the matched content.

```sh
npm run scan:secrets
# or: python3 scripts/scan_secrets.py
```

Exit code 0 means no findings, 1 means findings were reported.

Result on 2026-12-10 against `main` (`e58eb6f`): **915 tracked files
scanned, 0 findings.**

Caveats: pattern scanning cannot prove the absence of secrets (unknown
formats, split/encoded values, and binary files such as PNG screenshots
are out of scope), and it does not scan git history. Re-run it before
pushing new evidence files.

## Tracked content inventory (915 files)

| Area | Files | Notes |
| --- | ---: | --- |
| `research/` | 643 | Evidence JSON/log/txt, reports, and 50 PNG screenshots |
| `scripts/` | 183 | Native-analysis scripts (mostly Python) |
| `test/` | 47 | Node test files and helpers |
| `src/` | 29 | Game source |
| root + `docs/` + `.codex/` | 13 | README, `index.html`, favicons, lockfiles, `replica-unknowns.md` (2.4 MB) |

Largest tracked files are research evidence (several 5–8.6 MB JSON/PNG
files under `research/evidence/`). File names containing "secret" or
"token" (14 paths, e.g. `scripts/analyze_native_secret_realm_team_aggregate.py`)
refer to in-game features ("secret realm", token resolution), not
credentials; the content scan above found no credential-shaped values.

## Licensing

- There is **no `LICENSE`/`COPYING`/`NOTICE` file**, and `package.json`
  has no `license` field. Public visibility alone grants no reuse rights
  beyond GitHub's terms; adding an explicit license (or an explicit
  "all rights reserved" note) is an owner decision, so none was added here.
- `research/evidence/` contains material derived from a third-party
  game's client (metadata dumps, screenshots). Redistribution rights for
  that material are the owner's call to review; this audit only flags it.

## Hygiene already in place

- `.gitignore` covers `.env`, `.env.*` (except `.env.example`),
  `research/private/`, `node_modules/`, `.venv/`, and build artifacts.
  No `.env*`, `*.pem`, `*.key`, or credential files are tracked.
- Recommended going forward: run `npm run scan:secrets` before pushing
  new research evidence, and keep private fixtures under
  `research/private/` (already ignored).

## Re-check 2026-12-16 (W3/W5/W6)

Base: `main` at `fe67e95` (929 tracked files; visibility remains Public by
owner decision, unchanged here).

### W3 — sensitive-content re-scan

Independent pattern scan of all 929 files (879 text, 50 binary skipped):
private keys, AWS/GitHub/Slack/Google tokens, and JWTs: **0 findings**.
One credential-assignment hit is the synthetic fixture in
`test/secret-scan.test.mjs`. Non-credential exposure to be aware of, already
public and not reproduced here: absolute local paths (`/Users/...`) appear
281 times across 47 files (mostly research evidence), and 5 email-shaped
strings at one consumer mail domain appear in 4 evidence JSON files
(apparently third-party game metadata; owner to confirm they are not
personal). Pattern scanning cannot prove absence; binary files and git
history remain out of scope.

### W5 — seal coverage inventory

`research/evidence/reports/` has 120 entries: 118 loose `.md` reports
(unsealed by design) and 2 sealed directories. Verify with the new
general tool (below):

- `20261023-validation-02`: 24 ok, 0 mismatch — seal intact.
- `20261023-validation-01`: 101 ok, **2 mismatch**
  (`finalize_report.py`, `verify_report.py` changed after sealing),
  0 missing, 0 unlisted. This drift is surfaced, not resealed over:
  resealing would legitimize unexplained changes. Owner should confirm
  the script edits are intended, then reseal (W6).

### W6 — reseal procedure

`scripts/seal_report.py` generalizes the per-report seal scripts:

```sh
python3 -B scripts/seal_report.py coverage            # inventory + verify all
python3 -B scripts/seal_report.py verify <report-dir> # check one seal
python3 -B scripts/seal_report.py seal <report-dir>   # (re)write MANIFEST/SHA256SUMS
# or: npm run seal:coverage
```

Procedure: (1) run `verify`/`coverage` first and explain every
MISMATCH/MISSING/UNLISTED line — never reseal over unexplained drift;
(2) once drift is confirmed intended, run `seal` (rewrites only
`MANIFEST.txt`/`SHA256SUMS.txt`, never payload); (3) re-run `verify`
and require exit 0; (4) commit payload and seal files together.
New report directories should be sealed before commit; loose `.md`
reports stay unsealed.
