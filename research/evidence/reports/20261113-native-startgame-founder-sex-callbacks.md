# Native `root.startgame` founder sex callbacks

## Finding

Build 1.368 static evidence maps two methods in `root+<>c__DisplayClass79_0`:

- `<startgame>b__1` calls `dns.randomface(3, 0)` and stores integer `3` at the looked-up person's `+0x64` field.
- `<startgame>b__2` calls `dns.randomface(4, 0)` and stores integer `4` at the looked-up person's `+0x64` field.

The pinned `person.cs` declaration identifies `+0x64` as `person._sex`; `person.set_sex` also writes that offset. The generated type metadata names both methods as members of the compiler-generated `root.startgame` display class. This establishes the two callback effects and their sex codes from shipped static artifacts.

`root.startgame` contains two listener-registration sequences in this same startup path, each constructing a `UnityAction` and adding it to a `UnityEvent`, followed by `root.showmalebt()`. The currently pinned local evidence does not resolve the method-info values used by those registrations back to `<startgame>b__1` versus `<startgame>b__2`, or to the corresponding control labels. Therefore the exact native control-to-callback binding remains open; no controlled original-app interaction was available.

The browser prototype already accepts founder sex codes 3/4, resets the startup appearance when the selection changes, passes the selected code to `createGame`, and saves the matching sex slot in the appearance vector. Existing focused game/UI tests cover this path. No prototype code change was justified by this static finding.

## Pinned inputs

Target identity: `/Applications/建立门派.app/Wrapper/ProductName.app/Frameworks/UnityFramework.framework/UnityFramework`, SHA-256 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`; build 1.368, ARM64. Metadata SHA-256: `378ceb591c779f0f14cdc94af5724513cce5ec1b51348e2a969ed818a6cdbb5e`.

Relevant extracted artifacts:

- `root.txt`: `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a`
- `root_NestedType___c__DisplayClass79_0.txt`: `7c0dc55e48eb71ab033cf6e1a29c03dc4e19173b1cdf151d90958d556016a183`
- `person.txt`: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`
- `root.cs`: `99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15`
- `person.cs`: `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`
- `il2cpp-game-types.json`: `fb1c23a0676bbc1477a7e916951c323b65e3a515a1fbe1f3ddb47ef09d5af7bb`

## Instruction anchors

- `<startgame>b__1` begins at `0x00BF4E94`; it sets random-face type `3` at `0x00BF4F48`, calls `dns.randomface` at `0x00BF4F54`, resolves a dictionary value via `0x00BF4FA4`, then writes `3` to `[X8 + 0x64]` at `0x00BF4FB4`.
- `<startgame>b__2` begins at `0x00BF50A4`; it sets random-face type `4` at `0x00BF5158`, calls `dns.randomface` at `0x00BF5164`, resolves a dictionary value via `0x00BF51B4`, then writes `4` to `[X8 + 0x64]` at `0x00BF51C4`.
- The nested-type metadata lists `<startgame>b__1` and `<startgame>b__2` with tokens `0x060003E7` and `0x060003E8`; its captured fields include `root <>4__this` at `+0x10` and `person p0` at `+0x18`.
- `root.startgame` has two `UnityAction..ctor` / `UnityEvent.AddListener` registration pairs in the startup UI path and calls `root.showmalebt` at `0x00B57928`. This sequence supports a relation to startup UI but does not by itself identify which named control maps to each callback.

## Prototype verification and closure status

Existing tests cover the sex radio choices and submission: `test/ui.test.mjs` test `new-game screen exposes localized native initial traits and applies selected IDs to the starting leader` checks code `4` persists to the founder and appearance vector. `test/game.test.mjs` test `fresh startup queues the supplied founder face for native persistence` checks the matching appearance input.

Matrix rows 4 (person creation and naming) and 17 (sect-wide technique writing) remain `PARTIAL_MODELED`. Remaining minimum evidence: resolve each listener's method-info reference to its callback and named control in the build 1.368 artifact, then compare both selections and saved founder output in a controllable native App. This report makes no claim of runtime observation or complete row closure.
