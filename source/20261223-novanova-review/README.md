# NovaNova Studio / NanaiTV review receipts

Task:9ee119ce-9112-49c9-a798-b1b9ec3ff5a8; source https://github.com/Swayingleaves/novanova-studio. Pin d234f571a675b54d5d75516f591247d33f50a7d5. Raw-KB-only dedup hit inspected; blog/local M2/remote drafts had no exact topic. Published-list API48001 permission gap retained. No prior draft credential exists for this topic.

Curated first-party findings mined and SQLite read back before article writing. README current name NanaiTV; current LICENSE custom Source-Available with No-Resale/paid third-party deployment restrictions. Earlier MIT versions retain original terms according to LICENSE; no assumptions about current code coverage by past terms. Third-party search snippets conflict, so pinned primary source controls findings.

## Reproduce scoped functional checks

In a private checkout of the pinned source, first attempt used existing loader and two existing tests without dependencies. It failed before tests loaded because next-intl was missing. Preserve research/canvas-tests.log; this was not a functional assertion failure.

Installed minimal next-intl4.14.9 and react19.2.5 under /tmp/mycelium-novanova-review/test-deps using npm --ignore-scripts --legacy-peer-deps --no-audit --no-fund. Symlinked private web/node_modules to that directory. No tracked upstream code/package/lock edits or global installs. No full upstream dependency installation. Actual successful command from web/:

```sh
node --experimental-strip-types --loader ./scripts/node-test-loader.mjs --test src/features/canvas/domain/canvas-first-last-frame-template.test.ts src/features/canvas/domain/video-composition.test.ts
```

Five tests passed, zero skips/failures. Two validate first/last-frame template node positioning, ratios, centering and connection ordering; three validate direct-video inputs/duplicate/20input limit, stable input ordering, and readiness only after persisted successful input states. These exercise actual local source functions with test fixtures, not model providers or browser media. No app/UI/server/Docker/DB/Redis, model generation, queue recovery, credits/payment, actual FFmpeg encode, performance/cost, or cross-platform verification. No security research. Upstream guidance read; no upstream changes/commits.

## Publication plan

Official homepage screenshot viewed and rejected due to recognizable faces, dark empty areas and text. Local FLUX generation attempted and MODEL_MISSING retained. Reuse canonical matching script/microphone/filmreel photographic asset (do not rename identical bytes), root visual inspection and banner gate0fail0warn. Three new LittleM figures produced separately. Final bilingual body and four assets frozen before publish. Preserve1122 prior article inputs/routes. Canonical main build/push/deploy only, then public exact title/hero bytes/illustration MIME/FAQ/list/carousel checks. Create draft once only after public verification; remote full body normalized equality, cover ID, metadata/comment settings, three imageHTTP200. Read-only robot validator. Two language vectors plus public search readback. Final source/deployment/media receipts mined and read back. Ledger+feedback+receipts committed/pushed; jobcompleted only after final consistency checks. Draftonly, no mass-send.

Actual production:039397b6/main/08a571c8. Public list1/carousel1,5assets200,exacthero bytes,6FAQ. All1122priorarticleinputs/routespreserved. Fullremote newdraft/body/cover/settings/3images verified. Robotvalidatorpassed. Two language vectors/readback/publicsearchverified; initial propagationpending was resolved through read-only checks, no extra index writes. Curated initialfacts and final receipts mined/read back.
