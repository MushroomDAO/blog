# PerPay source and verification record

Primary repository: https://github.com/Mashiro0619/PerPay
Pinned commit: 0580b8642ea2cb872269b90acfdbb925550e4d78 (package 1.1.0, MIT).
Selected unmodified upstream sources retain LICENSE and NOTICE; source-audit.json hashes each file.
This archive contains a selected subset, not a standalone installation.

Reproduce tests in a fresh full clone checked out to the pin, not in this partial archive:

```sh
npm ci --ignore-scripts
node --experimental-strip-types --test --test-isolation=process --test-concurrency=2 test/ledger-model.test.ts test/api-signature.test.ts test/order-store.test.ts test/reconciliation-store.test.ts test/notifications-model.test.ts test/notifications-store.test.ts
```

95 tests passed, 0 failed/skipped on Node26.10.0 macOSARM64, using temporary SQLite and synthetic transactions. Upstream production engines require Node>=24.15.0,<25; recommended runtime/container not validated. No real Alipay credentials, live money, full suite, frontend E2E or security audit.
Initial npm --prefix call from blog working directory failed; running clean install inside the isolated clone succeeded. Lock and source remained unchanged. This is an invocation correction, not a source fix.

Hero: inspected upstream dashboard screenshot, rejected as text-heavy. Original local FLUX12109 concept photo, machine and manual verification. Three separate LittleM figures, each manually reviewed and compressed below90KB. Not screenshots or verified payment evidence.

Exact repository dedup clear. Bot generic Github/PerPay substring collisions were not existing PerPay articles. Remote published list unavailable (48001); remote before had5drafts and after6. New draft full normalized content/metadata/cover/source/comment settings verified. See proofs for current IDs and statuses.
