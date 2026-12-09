---
license: apache-2.0
base_model: Qwen/Qwen3.5-9B
language:
  - en
  - zh
pipeline_tag: image-text-to-text
tags:
  - office-agent
  - reinforcement-learning
  - qwen3_5
---

# OfficeRL-9B

**OfficeRL-9B** is a multimodal Office-editing agent fine-tuned from [`Qwen/Qwen3.5-9B`](https://huggingface.co/Qwen/Qwen3.5-9B) via reinforcement learning (**DPPO-TV**) with deterministic OOXML rewards on **OfficeRL-500** (525 synthetic tasks across Excel, Word, and PowerPoint).

- **Paper**: *OfficeRL: Training Office-Editing Agents via Verified Task Synthesis*
- **Code**: [baidu-frontier-research/OfficeRL](https://github.com/baidu-frontier-research/OfficeRL)
- **Base Model**: [`Qwen/Qwen3.5-9B`](https://huggingface.co/Qwen/Qwen3.5-9B)

## Evaluation

Evaluated in the unified OfficeRL Docker sandbox (`temperature = 1.0`, `top_p = 1.0`):

| Model | SpreadsheetBench Verif. | PPT-Eval (succ. / avg) | WordEval | OmegaUse-OfficeVal (comp. / dim1) | OfficeRL-Val-96 (score / SR) |
| --- | :---: | :---: | :---: | :---: | :---: |
| Qwen3.5-35B-A3B | 60.0% | 50.0% / 68.3 | 19.6% | 6.2% / **87.0%** | 60.1 / 33.3% |
| Qwen3.5-9B (base) | 42.0% | 32.5% / 57.8 | 13.1% | 5.3% / 78.0% | 39.5 / 21.6% |
| **OfficeRL-9B** | **60.8%** | **52.5% / 70.3** | **19.8%** | **7.4%** / 80.0% | **60.7 / 35.4%** |

## Usage

```bash
vllm serve baidu-frontier-research/OfficeRL-9B \
  --enable-auto-tool-choice \
  --tool-call-parser qwen3_coder
```

See [baidu-frontier-research/OfficeRL](https://github.com/baidu-frontier-research/OfficeRL) for training details, the Docker sandbox, and evaluation scripts.

## License

Released under the **Apache-2.0** license, subject to the base [`Qwen/Qwen3.5-9B`](https://huggingface.co/Qwen/Qwen3.5-9B) model terms.
