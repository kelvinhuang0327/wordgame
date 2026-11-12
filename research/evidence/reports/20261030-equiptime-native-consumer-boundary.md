# 2026-10-30 `dns.equiptime` consumer boundary

## Native identity and values

The target is `com.hydrozoa.bac` 1.368 (build 4), with installed `UnityFramework` SHA-256 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.

`dns.equiptime` is a resolved `Int32[]` FieldRVA at static-field offset `+0x328`, with values `[60, 300, 1200, 2400, 4500, 9000, 18000, 36000]`. Those numbers match `dns.worktime[6]`, but `worktime` is a separately declared `Single[][]` at `+0x2f8` with a different FieldRVA digest. The identical values do not establish an alias or shared behavior.

## Consumer scans

The hash-pinned [native TypeInfo scan](../native-dns-static-typeinfo-scan.json) covers all four executable text sections and decodes the binary's 104,382 `LC_FUNCTION_STARTS` entries. It identified 1,264 direct `dns` TypeInfo reference pairs in 409 functions. Among those functions, the only direct `+0x328` access is the `.cctor` initializer store at `0x00b31c8c`; no direct load was found.

The existing [static-table analyzer](../../../scripts/analyze_native_unmapped_static_tables.mjs) also checks 161 Assembly-CSharp ISIL files and all 6,500 hash-pinned managed ISIL files: it finds no direct `dns.equiptime` field read in the Assembly-CSharp corpus and no named `equiptime` reference in the full managed corpus. The lone Assembly-CSharp `LDR X` at `+0x328` is `resizew.SetLayoutHorizontal` virtual dispatch, confirmed by its adjacent vtable metadata load and indirect call.

A separate offset census covers every `LDR X [base + 0x328]` in `__TEXT,il2cpp`: 272 instructions in 193 functions. All 193 native function starts map once to the hash-pinned managed ISIL corpus. Ninety-five instructions match the exact sequence `LDR X [same base + 0x330]` followed by `BLR` or `BR` through the `+0x328`-loaded register. Only one mapped function is in `Assembly-CSharp`: `resizew.SetLayoutHorizontal`, with one such virtual-dispatch sequence. The other 192 methods are in framework/library assemblies. The remaining 177 same-offset instructions are not proven field reads and are not attributed to `dns.equiptime`.

## Prototype decision

The prototype keeps the exact eight values under `NATIVE_GAME_TABLES.equiptime` and does not assign them to a gameplay feature. The analyzer cross-checks the native TypeInfo scan and target binary hash, then maps every same-offset native function entry to the managed ISIL corpus. The game test asserts the census counts, full method mapping, lone Assembly-CSharp collision, and its virtual-dispatch classification.

## Limits

This rules out a direct load only within the functions carrying the scanned `dns` TypeInfo references. It does not rule out a cached or aliased static-fields pointer, computed/register-offset access, reflection, runtime-generated access, use from another image, or dynamic behavior. No controlled original-app runtime observation has identified this table's consumer. Its gameplay role remains unresolved.

The full managed ISIL source hash includes only `*.txt` files below `.research-cache/cpp2il-isil/IsilDump`. The `pinned-source/**/__pycache__/**` artifact reported as created at 2026-10-30 11:29 is recorded and excluded; generated Python bytecode is outside the hashed text corpus. No cache files were removed. The REA `procedure_assembly` request timed out during Ghidra startup and was not retried; this census uses hash-pinned raw ARM64 words cross-checked with the Cpp2IL managed ISIL output.

## Verification

- `python3 -B scripts/analyze_native_dns_static_typeinfo_accesses.py`: passed; 4 executable sections, 1,264 TypeInfo pairs across 409 functions, 272 `__TEXT,il2cpp` `+0x328` loads in 193 functions, 95 exact virtual-dispatch patterns.
- `npm run analyze:unmapped-static-tables`: passed; mapped all 193 native function entries to the hash-pinned 6,500-file managed ISIL corpus.
- Focused `unmapped native static arrays retain exact values and FieldRVA identity` game test: 1 passed, 293 skipped by name filter.
- `npm test`: 648 passed, 0 failed, 0 skipped.
- Localhost `GET /`: HTTP 200.
