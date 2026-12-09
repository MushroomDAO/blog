# OfficeRL component review

Reviewed 2026-12-09. Source https://github.com/baidu-frontier-research/OfficeRL at 8dc1e478dd5a534ed2a5b961a8d3711a993d67c5 (Apache-2.0; upstream license included). Dataset card and viewer metadata from https://huggingface.co/datasets/baidu-frontier-research/OfficeRL-500 (CC-BY-4.0). Model card https://huggingface.co/baidu-frontier-research/OfficeRL-9B; consult base model terms. Upstream texts retain their own licenses; article and our research notes are CC-BY-4.0.

## Reproduce component checks

Clone and checkout the pinned commit, create Python 3.12 venv, install research/test-requirements.txt, then run `python -m pytest tests/officerl_rules -q --junitxml=scorer-pytest.xml`. Dependencies include pytest-subtests functionality provided by current pytest. No upstream edits. Report: 3300 passed tests, 8582 passed subtests, six duplicate-ZIP fixture warnings. Subtests are not independent main tests.

Initial existing-environment attempt failed with missing dependencies; private job retains original log. Isolated dependencies fixed collection, not source logic. No Docker, actual LibreOffice recalculation, Office GUI rendering, model inference, RL training, external benchmark or performance reproduction. Full Parquets not downloaded or audited row-by-row. HF viewer size API and dataset card independently list 525 training and 96 validation rows. Registered executable rules counted from upstream engine: Word233/Excel204/PPT238.

Banner is a conceptual generated office workbench (FLUX.2 Klein seed12118), not an OfficeRL screenshot. Three Little M body figures are explanatory illustrations.

## Restored task check on December 9

Reused the original publication and matched images. Fresh remote query still returned40164IP223.206.210.108; prior actual M2 access-token failure retained, no new M2 invocation or draft creation. Public article, list rank2/carousel3, five image responses, current semantic IDs/search and KB fulltext rechecked. No redeploy, rewrite, image generation or semantic upsert.

`verify-integrity.py` remains the initial-deploy preservation check; other article content can legitimately change later. Its historical other-input comparison detects the subsequently authorized Sophonv2 update. For read-only task restorations, use `verify-current.py`, which checks this article's frozen body/images and six live FAQ entries; other-input changes are informational. The original initial-deployment proof remains dated. No unrelated article was reverted.

## Paper-source update 2026-12-09T13:35:48.708201+00:00

Same canonicalarticle updatedwith https://arxiv.org/abs/2612.13448 ; see ../20261209-officerl-paper for12downloadedsourcefiguremanifest, paperTable4verification andnewdeploymentb3dc89eb. No originaltests rerun orimages regenerated. Currentbodyfreeze/newsemanticplan updated; historicalfirstdeploymentproofs remain dated. LatestM2oneattemptfailed40164IP223.206.210.108,nodraft. Currentsemanticversionacceptedbutpropagationpending; previousverifiedstatus belongedtopriorbody.
