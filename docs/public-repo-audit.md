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

## W7/W8 re-check 2026-12-16 (seal negative drill + test baseline)

Base: `main` at `69e4ab0`. Nothing was resealed in this re-check.

Correction to W5 above: that section was written against `fe67e95`,
before PR #37 (`607ed7c`) resealed `20261023-validation-01` and added
the CI seal gate (`test/evidence-seals.test.mjs`). Current coverage:

- `20261023-validation-01`: 102 ok, 0 mismatch, 0 missing, 0 unlisted.
- `20261023-validation-02`: 24 ok, 0 mismatch, 0 missing, 0 unlisted.

### W7 — seal negative drill

One-byte / one-line tampering after sealing, automated table-driven in
`test/seal-report.test.mjs` (14 drill cases; all must exit 1):

| Tamper | Before | After |
| --- | --- | --- |
| 1-byte flip, text/binary payload (same length) | `MISMATCH`, exit 1 | same |
| 1-byte flip in `MANIFEST.txt`; 1 hex digit in `SHA256SUMS.txt` | `MISMATCH`, exit 1 | same |
| Payload line deleted from `SHA256SUMS.txt` | `UNLISTED`, exit 1 | same |
| `MANIFEST.txt` line deleted from `SHA256SUMS.txt` | **exit 0 (hole)** | `UNLISTED MANIFEST.txt`, exit 1 |
| Duplicate `SHA256SUMS.txt` line | **exit 0 (hole)** | `DUPLICATE`, exit 1 |
| Malformed `SHA256SUMS.txt` line | traceback, exit 1 | `MALFORMED`, exit 1 |
| `../` or absolute-path entry (hash correct) | **exit 0 (hole)** | `INVALID-PATH`, exit 1 |
| Manifest listing edited to hide a payload file, manifest hash fixed up | **exit 0 (hole)** | `MANIFEST-DRIFT`, exit 1 |
| Payload replaced by symlink to identical content | **exit 0 (hole)** | `SYMLINK`, exit 1 |
| Empty directory / empty `SHA256SUMS.txt` (vacuous seal) | **exit 0 (hole)** | seal refused; `EMPTY`, exit 1 |
| 1-byte flip in a copy of real `20261023-validation-02/report.md` | — | `23 ok, 1 mismatch`, exit 1; original untouched |

Fix: `scripts/seal_report.py` `verify` is now fail-closed about the
seal's own structure (strict line format, no duplicates, paths stay
inside the report, `MANIFEST.txt` must be listed and its listing must
equal the payload on disk, no symlinked payload, no vacuous seal);
`seal` refuses empty or symlinked-payload directories. Both real seals
still verify clean. Limit: the seal is tamper-evidence against the
committed `SHA256SUMS.txt`, not a signature — rewriting payload and
seal together is only caught by reviewing the diff.

### W8 — test baseline

`npm test` on Node v24.22.1, no `npm ci` (built-ins only):

| Point | Tests | Pass | Fail | Skipped | Todo |
| --- | ---: | ---: | ---: | ---: | ---: |
| P0 (as recorded in the 2026-12-16 re-analysis; total not recorded) | — | — | 13 | — | — |
| `main` `69e4ab0`, before W7 | 1179 | 1172 | 0 | 7 | 0 |
| After W7 drill (+14 tests) | 1193 | 1186 | 0 | 7 | 0 |

The 13 P0 failures are gone: 0 fail at `69e4ab0` and after W7. The 7
skips are unchanged and explicit: 6 need a private research sample and
1 needs exported face assets, neither present in a public checkout.
Full-suite duration ~24 s before W7. CI additionally requires a clean
`git status --porcelain` after tests and a clean secret scan.
