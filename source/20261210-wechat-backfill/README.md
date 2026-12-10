# WeChat failure compensation after whitelist repair — 2026-12-10

User explicitly requested retrying every failed WeChat publication. Nine failed SQLite jobs resolve to eight canonical articles; the current MLX job shares the original Cohere article, and two OfficeRL jobs share one article. No article, image, test, deployment or vector write was repeated.

Eight drafts were created once each. Remote draft/get verifies titles, authors, digests, source URLs, cover IDs, comment settings, canonical rendered body, and three accessible body images per article. WeChat rewrites entities, external anchor markup and responsive image URLs; compare-body.py permits those observed transformations and compares the remaining structure and text. A token-invalid read response was resolved by refreshing credentials, then reading the already-created drafts; it did not cause duplicate draft/add calls. Persisted attempt locks and local receipts protect reruns.

All eight project notes were mined and read back from actual ChromaDB. Nine failed task rows were compensated to complete with successful receipts; the currently running task remains owned by the bot. Source publication records, private task progress and local M2 receipts share these verified media IDs. The receipt-printer semantic vectors, previously pending, are now read-back/search verified. Existing successful indices were reused.

The account still lacks freepublish/batchget permission (48001). Fifty-three historical `recorded` entries with old creation evidence were preserved, not recreated as possible duplicates of published articles. This batch creates drafts only and does not mass-send.

Evidence: plan.json, results.json, per-article verification.json and m2.log, kb-readback.json, task-records-before/after.json, article-input-preservation.json. final-publication-results.json contains the latest per-article statuses. retry.cjs supports a single slug argument for read-only reconciliation of an existing receipt.
