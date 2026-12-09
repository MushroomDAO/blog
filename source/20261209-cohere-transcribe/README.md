# Cohere Transcribe 2 / Nano local review

Checked2026-12-09. Official announcement https://cohere.com/blog/transcribe-2 (Dec7). Model repositories CohereLabs/cohere-transcribe-2.0 and cohere-transcribe-2.0-nano, Apache-2.0 according to each card; upstream cards and metadata retain their license. Our original notes/scripts/article are CC-BY-4.0. No full proprietary website reproduction; weights and audio are not redistributed here. Model bundled FLEURS sample URLs and hashes are in research/smoke-samples.json; obtain audio from the pinned model repository under its applicable provenance/terms.

## Reproduce on Apple Silicon

Use an isolated Python3.12 environment with torch==2.11.0, torchaudio==2.11.0, transformers from https://github.com/huggingface/transformers at a1cb35ed6e4f49ff107f37a796857be3d49a94cc, and its compatible hub/tokenizer/numpy dependencies. Our local existing5.16.1 did not support cohere_asr_v2; initial missing-dependency/kernel/torchaudio attempts are preserved in the private job. Optional use_kernels=False selects standard implementation. Paired torch/torchaudio was needed instead of existing torch2.14 with no matching wheel on the configured index. This review environment is dedicated to ASR, not the separately installed FLUX environment.

Download Nano at5c711e69110b7a9759876fe2e1ad4d831ab7bdc8: model.safetensors, root JSON/Jinja, alignment_tokenizer files and two tests/audio WAVs listed in smoke-samples.json. No account or gated terms required.

Run `python research/run-nano-smoke.py --model-dir /path/to/model` then `python research/verify-smoke.py`. The runner resumes already-recorded cases; remove or move nano-smoke-results.json to request fresh inference. Inputs are local16kHz monoPCM, audio hashes verified, no hosted API used. Model weights hash recorded separately.

## Actual scope

English10.02s+Mandarin25.02s bundled clips, each verbatim/clean × explicit/automaticlanguage:8 configurations, all nonempty with ordered in-range alignment segments. ASR MPSfloat32 with CPUfallbackenabled, alignment may use CPU; no speed benchmark. Transcripts differ in number formatting; Mandarin proper name differs from reference. Fixtures are read speech, not evidence of filler-removal quality. No phones, sub4s prompts, silence, code-switching, long-form/streaming, fullWER/CER, human timestamp-accuracy measurement or2B inference. No upstream implementation/weight edits.

Banner FLUX.2 Klein seed12119 is conceptual audio equipment, not screenshot or a claim of a Cohere appliance; three original LittleM explanatory figures.

## Restored task check

Existing article, banner, three body figures, model-smoke evidence and original deployment f60dc1cf reused. Public page/list1/carousel2, five image responses, six FAQ, unchanged frozen body/images, current semantic IDs/search and KB fulltext rechecked. No model inference, article rewrite, redeploy, image generation, semantic upsert or new M2 invocation. Fresh remote token query still40164IP223.206.210.108; prior actual M2 failure retained and retries paused. No local receipt or later compensating job result was found.

Use `verify-current.py` for read-only restorations. Initial `verify-integrity.py` preserves the original-deployment check; later authorized edits to other articles, such as Sophonv2, are informational during this article-specific retry rather than grounds to revert them.
