---
license: apache-2.0
base_model: CohereLabs/cohere-transcribe-2.0-nano
base_model_relation: quantized
pipeline_tag: automatic-speech-recognition
library_name: mlx-audio
tags:
  - mlx
  - mlx-audio
  - speech-recognition
  - transcription
  - word-timestamps
language:
  - ar
  - de
  - el
  - en
  - es
  - fr
  - it
  - ja
  - ko
  - nl
  - pl
  - pt
  - vi
  - zh
---

# Cohere Transcribe 2 Nano MLX (8bit)

This is [CohereLabs/cohere-transcribe-2.0-nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) converted for [mlx-audio](https://github.com/Blaizzy/mlx-audio) with `mlx_audio.convert`. The weights are 8-bit affine quantization (group size 64) of the encoder and decoder layers; the two word-timing heads stay in float32.

Cohere Transcribe 2 Nano is a 0.45B-parameter speech recognition model from Cohere and Cohere Labs. It has a Conformer encoder and a Transformer decoder. It:
- transcribes 14 languages: Arabic, German, Greek, English, Spanish, French, Italian, Japanese, Korean, Dutch, Polish, Portuguese, Vietnamese and Chinese;
- can detect the language itself;
- writes verbatim transcripts (with fillers and repetitions) or clean ones;
- times every word, using two small heads on the encoder.

See the [original model card](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) for benchmarks and details.

| | |
| --- | --- |
| Size on disk | 0.56 GB |
| Speed (M4 Pro, word timestamps on) | 113x real time |
| Peak memory | 0.7 GB |

## Accuracy check

The original repository ships 28 FLEURS clips, 2 per language, with the transformers reference output for both transcript modes. That makes 56 transcripts with word timestamps. This conversion was run on all of them with the language set, greedy decoding and word timestamps on:

| | This model | Unconverted bf16 checkpoint in mlx-audio |
| --- | --- | --- |
| Transcripts identical to the transformers reference | 54/56 | 54/56 |
| Mean character error rate against the reference | 0.03% | 0.03% |
| Mean word-time difference from the reference, where the words match | 2.6 ms | 0.7 ms |


Against the unconverted bf16 checkpoint run in mlx-audio, 54/56 transcripts are identical and word times differ by 2.9 ms on average.

## Install

Cohere Transcribe 2 support was merged into mlx-audio in [#1281](https://github.com/Blaizzy/mlx-audio/pull/1281) on 7 December 2026. It isn't in a PyPI release yet, so install from GitHub:

```bash
pip install -U "mlx-audio @ git+https://github.com/Blaizzy/mlx-audio.git"
```

## Use

```python
from mlx_audio.stt import load

model = load("mlx-community/cohere-transcribe-2.0-nano-8bit")
result = model.generate(
    "audio.wav",
    language="en",            # one of the 14 codes, or "auto" to detect it
    transcript_mode="clean",  # "verbatim" keeps fillers and repetitions
    word_timestamps=True,
)
print(result.text)
for segment in result.segments:
    for word in segment["words"]:
        print(word["word"], word["start"], word["end"])
```

```bash
python -m mlx_audio.stt.generate \
  --model mlx-community/cohere-transcribe-2.0-nano-8bit \
  --audio audio.wav \
  --output-path transcript \
  --format json \
  --language en \
  --gen-kwargs '{"transcript_mode": "verbatim", "word_timestamps": true}'
```

Audio longer than 35 seconds is split at quiet points, and the word times are relative to the whole recording. Passing `language` is recommended for clips shorter than 4 seconds.

The mlx-audio port uses greedy, sequential decoding. It has no batching, beam search or standalone forced-alignment API, and `language="auto"` does not report which language it detected.

## Conversion

```bash
python -m mlx_audio.convert --hf-path CohereLabs/cohere-transcribe-2.0-nano --mlx-path cohere-transcribe-2.0-nano-8bit \
  --model-domain stt --dtype bfloat16 --quantize --q-bits 8
```

The source was CohereLabs/cohere-transcribe-2.0-nano at revision `5c711e6`, converted with mlx-audio at commit [`41fef3e`](https://github.com/Blaizzy/mlx-audio/commit/41fef3e98702bf59c75f2994a6227afdffefa62d). `fp8_scales.safetensors` from the source repository is left out: it holds calibration data for vLLM and other GPU runtimes, and mlx-audio doesn't use it.

## License

Apache 2.0, the same as the original model.
