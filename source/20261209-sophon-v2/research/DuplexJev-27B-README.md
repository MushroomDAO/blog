---
license: apache-2.0
language:
- zh
- en
- ja
- ko
- vi
- th
- ar
- ru
- yue
library_name: vllm
pipeline_tag: audio-text-to-text
base_model:
- Qwen/Qwen3.8-27B
tags:
- duplexjev
- speech-to-decision
- full-duplex
- paralinguistics
- prosody
- turn-detection
- multilingual
- speech-llm
- vllm
---

# DuplexJev-27B (v2.0)

**Raw speech in, typed decisions out.** Has the user finished? Which word did they stress? Are they annoyed, laughing,
whispering? DuplexJev answers each question as a single-token distribution, with no transcription and no decoding, and
many questions about the same clip share one forward pass. It is the hearing layer for full-duplex voice agents.

**v2.0 is a new generation**: a 27B hybrid backbone that hears more than our previous 32B, on one 80 GB GPU, now under
**Apache-2.0**.

<p>
<a href="https://github.com/adventists-ai/duplexjev"><img src="https://img.shields.io/badge/GitHub-duplexjev-181717?logo=github" alt="GitHub"></a>
<a href="https://arxiv.org/abs/2610.02638"><img src="https://img.shields.io/badge/arXiv-2610.02638-b31b1b" alt="arXiv"></a>
<a href="https://pypi.org/project/duplexjev-vllm/"><img src="https://img.shields.io/pypi/v/duplexjev-vllm?label=duplexjev-vllm" alt="duplexjev-vllm"></a>
<a href="https://www.modelscope.cn/models/AdventistsAI/DuplexJev-27B"><img src="https://img.shields.io/badge/ModelScope-mirror-624aff" alt="ModelScope"></a>
<a href="https://huggingface.co/collections/adventists-ai/duplexjev-6acc69e95e4fc69acd09adaf"><img src="https://img.shields.io/badge/%F0%9F%A4%97-DuplexJev%20family-yellow" alt="Collection"></a>
</p>

![DuplexJev-27B v2.0 vs DuplexJev-32B-Para v1.5](assets/duplexjev_v2_vs_v15.png)

## Quick start

```bash
pip install "vllm[audio]>=0.29" "duplexjev-vllm>=0.5" duplexjev
hf download adventists-ai/DuplexJev-27B --local-dir DuplexJev-27B
vllm serve ./DuplexJev-27B --max-model-len 4096 \
  --chat-template ./DuplexJev-27B/chat_template_cowork.jinja --chat-template-content-format string
duplexjev quick call.wav --vllm http://localhost:8000/v1   # turn, gender, emotion, … in one call
```

Write your own decision as one line of text (a question + options); see [writing questions](https://github.com/adventists-ai/duplexjev/blob/main/docs/questions.md).

## v2.0 vs the previous generation

Same harness and test items for both columns (single-token readout, PyTorch; % correct unless marked).

| | 32B-Para v1.5 | **27B v2.0** |
|---|---:|---:|
| gender / emotion (800 each) | 93.0 / 89.0 | **98.0 / 89.6** |
| Easy-Turn* | 95.3 | **95.8** |
| **meaning from stress**: StressTest / StressPresso | 85.3 / 89.1 | **86.7 / 90.6** |
| DEBATE held-out (zh): stress / pause | 90.7 / 81.4 | **96.0 / 86.1** |
| neutral speech → "no word is stressed": zh / en / en-synthetic | 98.0 / 77.9 / 98.1 | **99.7 / 92.0 / 98.9** |
| minimal pairs (zh): neutral / stressed | 92.9 / 37.4 | **97.1 / 47.3** |
| MSPB, all six prosody tasks (160 items) | 71.3 | **91.9** |
| EMO-pack, mean of CREMA-D / ESD-en / ESD-zh | 88.1 | **88.8** |
| **LISTEN** (EACL 2026), mean of the 4 audio-only conditions, full set | 37.6 | **38.2** |
| MMSU (5,000 items) | 68.4 † | **75.5** |

- \* Easy-Turn is in-domain (its training split is in the mix).
- † v1.3 (the last 32B version measured on the full MMSU set).

## Turn-taking

**LiveKit [eot-bench](https://github.com/livekit/eot-bench)** (validation set, decision 0.2 s into each pause, with the
assistant's previous message, fast mode, official metrics). False cut-offs when the agent may wait at most
300 / 600 ms (lower is better):

| | English | Chinese |
|---|---:|---:|
| LiveKit Turn Detector v1 | 9.9 / 4.5% | 20.6 / 8.7% |
| DuplexJev-32B-Para v1.5 | 17.7 / 7.0% | 41.0 / 13.3% |
| **DuplexJev-27B v2.0** | **16.7 / 7.2%** | **35.0 / 11.7%** |
| Smart Turn v3.2 | 35.2 / 14.8% | 42.9 / 13.2% |

eot-bench audio is not in our training data.

**Pipecat [Smart Turn v3.2](https://huggingface.co/datasets/pipecat-ai/smart-turn-data-v3.2-test) test set**
(English + Chinese, 8,749 clips, accuracy at threshold 0.5):

| | all | English | Chinese |
|---|---:|---:|---:|
| Smart Turn v3.2 | — | 94.7 | 90.5 |
| DuplexJev-32B-Para v1.5 | 94.4 | — | 94.6 |
| **DuplexJev-27B v2.0** | **95.1** | **95.2** | **94.6** |

The Smart Turn v3.2 *training* set is in our training mix, so this is an in-distribution result.

## Talking and reasoning (chat mode)

With the system prompt below, DuplexJev-27B answers spoken questions in natural speech-ready text and reasons out
loud before giving a choice. Plain mode (no thinking), 300 sampled items per set, typed input:

| BBH | MMSU | OpenBookQA | IFEval (prompt-level strict) |
|---:|---:|---:|---:|
| 78.0 | 74.7 | 89.3 | 63.0 |

Recommended system prompt:

```
You are a voice assistant. You hear the user's speech directly, and your reply will be spoken aloud. Talk like a person in conversation, paying attention to the user's emotion. For small talk and simple questions, answer in one or two natural sentences. When the user asks something that needs reasoning, calculation or a choice between options, do not state the answer first: walk through the steps out loud as you work them out, and only at the end give the conclusion as "So the answer is" followed by the option letter or word. If the user asks for a particular length, format, language or style, follow it. Write only the words to be spoken: no parenthetical notes, emoji or markdown.
```

## Serve with vLLM

```bash
pip install "vllm[audio]>=0.29" "duplexjev-vllm>=0.5"
hf download adventists-ai/DuplexJev-27B --local-dir DuplexJev-27B
vllm serve ./DuplexJev-27B --max-model-len 4096 \
  --chat-template ./DuplexJev-27B/chat_template_cowork.jinja --chat-template-content-format string
```

All numbers on this card were measured with this chat template. ModelScope mirror: `modelscope download --model AdventistsAI/DuplexJev-27B --local_dir DuplexJev-27B`.

The prompt format is the same as for the 32B models; see
[`examples/vllm_client.py`](https://github.com/adventists-ai/duplexjev/blob/main/examples/vllm_client.py). Example:

```
The user said: <|audio|>

Is there laughter in this audio?

Options:
A. Yes
B. No

Answer with the letter only.
```

Always offer a "none" option for stress and non-verbal questions; the model was trained with it.
Audio is read at its true length (`"audio_full_length": true` in `config.json`).

## Limitations

- Non-verbal and emotion training audio is mostly acted; scores on natural conversation are lower.
- Accent answers describe how someone sounds, not where they are from; do not use them to make decisions about people.
- Emotion labels come from acted corpora; do not use the outputs to make decisions about individuals.
- Speaker judgments are coarse and must not be used to identify or verify people.
- Asked about itself, it may describe abilities (seeing images, speaking) that this checkpoint does not have on its
  own: it takes speech and text and replies in text.

## License

**Apache-2.0** for the weights in this repository.

- Base models keep their licences: Qwen3.8-27B and Qwen3-ASR-0.6B are Apache-2.0 (Alibaba Cloud). The vision encoder
  and MTP head of Qwen3.8-27B are not included.

## Citation

```bibtex
@misc{jin2026duplexjev,
  title         = {Batched Speech Decisions Without Decoding: Single-Token Supervision Lets a Frozen {LLM} Hear Beyond the Transcript},
  author        = {Jin, Jie and Ma, Ziyin and Yin, Min and Chen, Jinyu and Song, Haigang and Pang, Zhikun and Zhang, Xiaowen},
  year          = {2026},
  eprint        = {2610.02638},
  archivePrefix = {arXiv},
  note          = {Submitted to IEEE ICASSP 2027}
}
```

Built by [Adventists.ai](https://github.com/adventists-ai/duplexjev). Claude (Anthropic) assisted with code.
