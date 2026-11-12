# Backend boundary revalidation

Date: 2026-11-11 (Asia/Taipei)

## Verified client boundary

The hash-pinned static analysis still maps 2 API bases, 20 method-to-route references across 11 unique PHP routes, request/response nonce-signature headers, primary-response signature verification, three failover-excluded routes, and the backup retry gates. The prototype source contains no original Felisworks host or direct fetch of the original PHP routes; its native-save calls remain local `/api/native-save/*` endpoints.

## Verification

- `npm run analyze:backend-boundaries`: PASS; verified all 20 method/route references and the pinned API/signature/failover anchors.
- `node --test --test-reporter=spec test/native-backend-boundaries.test.mjs`: PASS, 3/3.
- Network requests sent: 0.
- Product source changed: no.

## Remaining boundary

Static client code does not establish current server availability or route behavior, authentication acceptance, response-key meaning, account or purchase side effects, or the original app's user-visible timing and output. These require server responses and a controlled original-app interaction trace; the installed original app bundle is unavailable in this environment. Row 16 remains `PARTIAL_STATIC_MAP`.
