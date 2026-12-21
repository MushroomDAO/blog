---
pretty_name: AsyncVoiceBench
language:
  - en
license: apache-2.0
task_categories:
  - audio-to-audio
  - audio-text-to-text
  - automatic-speech-recognition
tags:
  - voice-agent
  - full-duplex
  - speech
  - tool-use
  - benchmark
  - asynchronous-agents
  - x-live
  - arxiv:2612.14829
size_categories:
  - n<1K
configs:
  - config_name: utterances
    default: true
    data_files:
      - split: test
        path: utterances/test-*.parquet
  - config_name: episodes
    data_files:
      - split: test
        path: episodes/test-*.parquet
---

# AsyncVoiceBench

**AsyncVoiceBench** is a streaming speech benchmark for evaluating **concurrent speaking and acting** in real-time voice agents, introduced in:

> **X-Live: Concurrent Speaking and Acting in Real-Time Voice Agents**
> Hengtao Wu, Zhanxun Liu, Ningkai Wu, Yifan Duan, Xie Chen
> [[arXiv:2612.14829](https://arxiv.org/abs/2612.14829)] · [[Project Page](https://hengtaowu.github.io/xlive/)] · [[GitHub](https://github.com/HengtaoWu/xlive)] · [[X-Live Base](https://huggingface.co/HengtaoWu/X-Live-Base)] · [[X-Live Dual](https://huggingface.co/HengtaoWu/X-Live-Dual)] · [[X-Live-SFT](https://huggingface.co/datasets/HengtaoWu/X-Live-SFT)]

## Overview

Existing real-time speech benchmarks primarily evaluate synchronous tool invocation and do not cover long-running asynchronous workflows where users continue talking while tasks execute in the background.

**AsyncVoiceBench** evaluates the full asynchronous task lifecycle during live multi-turn spoken conversation:
- **100 English episodes** spanning **29 scenario templates** across diverse real-world domains
- **456 recorded user utterances** (26 min 14 s total, mono 16 kHz PCM16 WAV)
- **199 required task-lifecycle operations**: **144** task starts (`Delegate`), **38** on-the-fly modifications (`Update`), **10** cancellations (`Cancel`), and **7** retries
- Paired with a **deterministic task sandbox**, **real-time full-duplex runner**, and **programmatic + LLM-judge scoring** in the [official GitHub repository](https://github.com/HengtaoWu/xlive/tree/main/benchmark)

## Dataset Configurations

This Hugging Face dataset provides two lossless configurations:

| Config | Split | Rows | Description |
| --- | --- | ---: | --- |
| `utterances` *(default)* | `test` | 456 | Per-turn user speech (`Audio`, 16 kHz mono WAV), transcript, episode/turn IDs, trigger timing metadata, domain, difficulty, and scenario tags. Directly playable in the HF Dataset Viewer. |
| `episodes` | `test` | 100 | Per-episode metadata (`episode_id`, `template_id`, `domain`, `difficulty`, `scenario_tags`, `user_goal`, `required_ops`) plus the complete lossless `episode_json` (dialogue scripts, sandbox materials, tool behaviors, goals, checkpoints, and rubrics). |

## Quick Start

```python
from datasets import load_dataset

# Load all 456 user utterances with playable 16 kHz audio
utterances = load_dataset("HengtaoWu/AsyncVoiceBench", split="test")
print(utterances[0]["utt_id"], utterances[0]["text"])
print(utterances[0]["audio"])

# Load all 100 full episode specifications (including sandbox materials & rubrics)
import json
episodes = load_dataset("HengtaoWu/AsyncVoiceBench", "episodes", split="test")
ep0 = json.loads(episodes[0]["episode_json"])
print(ep0["episode_id"], ep0["user_goal"])
```

### Running the Full-Duplex Evaluation Harness

To run end-to-end real-time evaluation against the deterministic task sandbox and compute all 7 AsyncVoiceBench metrics (`ToolSel`, `ArgAcc`, `Pass@1`, `RespQual`, `Natural`, `FU-Ans`, `FU-Lat`), use the official runner in [`HengtaoWu/xlive/benchmark`](https://github.com/HengtaoWu/xlive/tree/main/benchmark):

```bash
git clone https://github.com/HengtaoWu/xlive.git
cd xlive/benchmark
python -m pip install -r requirements-audio.txt
python -m async_voice_bench.cli validate
```

## Reference Results

| System | Pass@1 ↑ | RespQual ↑ | Natural ↑ | FU-Ans ↑ |
| --- | ---: | ---: | ---: | ---: |
| **X-Live Dual (Ours)** | **0.470** | **0.471** | **0.618** | 72.4% |
| X-Live Base | 0.370 | 0.324 | 0.583 | **78.1%** |
| Venus-Audio | 0.230 | 0.026 | 0.074 | 4.7% |
| Venus-Omni | 0.220 | 0.048 | 0.103 | 3.3% |
| Gander | 0.180 | 0.189 | 0.274 | 34.9% |

## Citation

```bibtex
@article{wu2026xlive,
  title   = {X-Live: Concurrent Speaking and Acting in Real-Time Voice Agents},
  author  = {Wu, Hengtao and Liu, Zhanxun and Wu, Ningkai and Duan, Yifan and Chen, Xie},
  journal = {arXiv preprint arXiv:2612.14829},
  year    = {2026}
}
```
