# LycheeAudio source notes

All findings are scoped to 322cf65c182c359b64b5fc08532be969112191fa. Full fetched documents and source checkout remain in the private task directory; this public archive stores original analysis, hashes and test receipts.

- README: Preview inference code published18Dec; HuggingFace weights still planned. Lite/Pro upcoming. Five Mandarin two-speaker examples. Three compatible safetensors required.
- Architecture/code: Gemma conditioning, joint audio timeline, iterative velocity model/Euler updates, VAE+vocoder stereo mix. Stereo channels are not speaker stems. Default32steps/cfg2/seed44; sampling rate comes from vocoder.
- model.py accepts CUDA and CPU only, rejects MPS. Default CUDA0; CPU tiny tests do not establish full-model Mac performance.
- License inventory: no root LICENSE/license metadata in pyproject; _core/LICENSE Apache2 and NOTICE attribute adapted LTX Core1.6.2 plus BigVGAN MIT resampling. The note explicitly separates model-weight terms. No blanket full-project or model-weight license claimed.
- Official product page: Lychee Audio2.0, reference voice and two-minute-level marketing; kept separate from Preview CLI, which has no reference-audio argument. No account/API operation used.
- Public backstage MP3 container probed:18.32s,48kHz,stereo; downloaded source not re-published, no perceptual quality score.
- 10upstream offline tiny-random-weight tests pass, no trained-model demonstration.
