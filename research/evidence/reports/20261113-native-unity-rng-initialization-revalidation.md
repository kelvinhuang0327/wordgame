# Unity RNG initialization revalidation

The initialization analyzer now passes against the current local build and evidence chain:

- Command: `python3 -B scripts/analyze_native_unity_rng_boundary.py`
- Command: `python3 -B scripts/analyze_native_unity_rng_initialization.py`
- UnityFramework SHA-256: `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`
- RNG boundary report SHA-256: `56e6a73bed6d6367ef33c759d50ed52b4673bdbeff6f1d8a5ce8819b768136d4`
- Prototype RNG module SHA-256: `fe874a7b5e969776d14ff37c48f8bbc205488f1378ded58b87de50f669a7c7da`
- Initialization report canonical SHA-256: `5a5d89e3342ec13315a28657c23879d3e4eda8d23818315fe82b600101fd44c5`

Static evidence pins the UnityFramework initializer-table entry and traces its constructor candidate into the 16-byte OS-entropy request, with a partially mapped fallback path. It also confirms the four declared managed `UnityEngine.Random` methods and finds no managed `InitState`/state accessor references in the pinned ISIL and Cpp2IL corpora.

The constructor helper body is opaque, so execution of the passed constructor and its order in a real process remain unconfirmed. The actual entropy bytes, process-start RNG state, fallback state words, first runtime draw across Unity callbacks, and sequence parity with the prototype are still unknown. This refresh repairs stale analyzer pins and strengthens the local static evidence; it does not close Unity RNG equivalence.
