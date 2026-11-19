# `person.adday` tag-9 divisor correction

Date: 2026-11-17 (Asia/Taipei)

## Finding

The static call-path summary previously said tag 9 multiplies the selected
denominator by 10. The pinned `person.adday` ISIL listing at
`0x00B13E48–0x00B13E74` shows the tag-9 membership result in `W20`, computes
`D12 × 8.000000000465661`, and selects that product when tag 9 is present.
The previous factor-of-10 summary was incorrect.

The same instruction window also corrects the tag-0 selector summary. The
`MOVZ`/`MOVK` pairs decode to D0 = 3584.0000000037253 and D1 =
704.0000000037253; `FCSEL D12, D1, D0, NE` selects D1 when the tag-0 lookup
returns true. Thus the earlier 720/3600 denominator summary was also wrong.
The complete upstream branch, shared RNG order, and equipment-condition rules
at `root.freeequip` remain unresolved.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` lists the
  tag-9 lookup, `FMOV D1, 8.000000000465661`, `FMUL D1, D12, D1`, and
  `FCSEL D1, D1, D12, NE` at `0x00B13E2C–0x00B13E74`. The preceding tag-0
  selector loads D0 from bits `0x40AC000000002000` and D1 from
  `0x4086000000008000`; these decode to 3584.0000000037253 and
  704.0000000037253, respectively.
- The source listing SHA-256 is
  `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- `FCSEL` selects the first source for `NE`; `W20` is compared with zero, so
  the product is selected when the tag-9 lookup is true.
- At `0x00B13E28`, `FCSEL D12, D1, D0, NE` selects the 704.0000000037253 value
  when `Contains(0)` is true; otherwise it selects 3584.0000000037253.
- The corrected summary is in
  `research/evidence/native-defense-incident-callpaths.txt`. The same
  correction is reflected in `research/evidence/native-defense-formation-analysis.json`,
  `research/evidence/validation.json`, and both `replica-unknowns.md` mirrors.

## Verification and limits

- Re-read the pinned ISIL instructions, decoded both MOVZ/MOVK bit patterns,
  and checked both conditional-select operand orders. JavaScript DataView
  round-trips the exact resulting binary64 values.
- The prototype now applies the mapped trigger prefix and exact denominator
  values; unknown downstream branches remain stopped. Focused local regression
  covers the tag-0/tag-9 calculation. No controlled build 1.368 replay was
  available.
- Row 13 remains `PARTIAL_MODELED`; the par0 equipment-gift route and complete
  adday RNG order remain unresolved.
