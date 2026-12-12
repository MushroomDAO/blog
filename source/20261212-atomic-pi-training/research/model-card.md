---
base_model: Qwen/Qwen4-35B-A3B
base_model_relation: adapter
library_name: peft
license: apache-2.0
tags:
- lora
- gguf
- reinforcement-learning
- harness-adapter
- pi
---

# Pi LoRA step 070 · [How to run Qwen4-35B-A3B locally](https://atomic.chat/blog/guides/how-to-run-qwen-4-35b-locally?utm_source=huggingface&utm_medium=referral&utm_campaign=hf_qwen4_pi_lora_step070&utm_content=h1_guide)

*The Atomic Chat team trained this adapter inside the Pi coding agent. Download a standalone GGUF with step 070 built in, or use the separate adapter with your Qwen4 base model.*

<div style="display: flex; gap: 8px; align-items: center; margin-top: 10px; margin-bottom: 10px;">
  <a href="https://atomic.chat/?utm_source=huggingface&amp;utm_medium=referral&amp;utm_campaign=hf_qwen4_pi_lora_step070&amp;utm_content=btn_atomic" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_atomic.png" width="162" alt="Atomic Chat" referrerpolicy="no-referrer"></a>
  <a href="https://discord.gg/8wGSsvmg4V" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_discord.png" width="119" alt="Discord" referrerpolicy="no-referrer"></a>
  <a href="https://github.com/AtomicBot-ai/Atomic-Chat" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_github.png" width="115" alt="GitHub" referrerpolicy="no-referrer"></a>
  <a href="https://x.com/atomic_chat_hq" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_x.png" width="108" alt="X" referrerpolicy="no-referrer"></a>
</div>

> [!IMPORTANT]
> **UltraTerminal · 7.6% more successful attempts.** Step 070 passed **85/96** attempts versus **79/96** for the base model on the same 32 held-out tasks and three seeds. Success rate rose from **82.3% to 88.5%** (+6.25 percentage points).
>
> **SWE-bench Pro · 32.9% less agent time per task on average.** On four Open Library issues, mean Pi execution time fell from **10 min 25 s to 7 min 00 s**. Both models solved **4/4** with reasoning effort `xhigh`.

- [**Download a standalone Pi 070 GGUF**](#standalone-gguf-downloads) with the adapter already merged, or [load the adapter separately](#run-the-separate-adapter-locally).
- Get the [**Atomic Chat desktop app**](https://atomic.chat/?utm_source=huggingface&utm_medium=referral&utm_campaign=hf_qwen4_pi_lora_step070&utm_content=bullet_app) and follow our [local Qwen4 setup guide](https://atomic.chat/blog/guides/how-to-run-qwen-4-35b-locally?utm_source=huggingface&utm_medium=referral&utm_campaign=hf_qwen4_pi_lora_step070&utm_content=bullet_guide).
- To try the original model, choose from our [**base Qwen4 GGUFs**](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF). For MLX on Apple Silicon, see our [4-bit base model](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-MLX-AD-4bit).
- Explore the [**Atomic Chat Qwen4 collection**](https://huggingface.co/collections/AtomicChat/qwen-4-35b-a3b-6b1266868eebb7a64cd95391) for other releases, including [Qwen4 Uncensored GGUFs](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF).

## Standalone GGUF downloads

All five standalone builds include the Pi step 070 adapter at scale 1. **Start with AD-Q4-Quality** if the 36 GB download fits your setup. For a split build, keep both shards in one directory and open shard 00001. Sizes are decimal GB on disk; runtime memory also depends on context and offload settings.

| Quant | Download size | When to choose it | Files |
|---|---:|---|---|
| AD-IQ1-Quality | 21.20 GB | Smallest download, single file | [GGUF](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/resolve/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-IQ1-Quality.gguf?download=true) |
| AD-IQ2-Quality-v3 | 23.39 GB | Higher fidelity in the 23 GB range | [Shard 1](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/resolve/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-IQ2-Quality-v3-00001-of-00002.gguf?download=true) · [Shard 2](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/resolve/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-IQ2-Quality-v3-00002-of-00002.gguf?download=true) |
| AD-IQ4_XS | 34.80 GB | IQ4_XS format used for the runtime-adapter evaluations | [GGUF](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/resolve/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-IQ4_XS.gguf?download=true) |
| AD-Q4-Quality | 35.92 GB | Recommended starting point for quality and size | [Shard 1](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/resolve/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-Q4-Quality-00001-of-00002.gguf?download=true) · [Shard 2](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/resolve/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-Q4-Quality-00002-of-00002.gguf?download=true) |
| AD-Q6_K | 53.51 GB | Higher precision, single file | [GGUF](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/resolve/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-Q6_K.gguf?download=true) |

### Run a standalone build

```sh
hf download AtomicChat/Qwen4-35B-A3B-Pi-LoRA --include 'gguf/step-070/*-AD-Q4-Quality-*.gguf' --local-dir pi070
llama-server -m pi070/gguf/step-070/Qwen4-35B-A3B-Pi070-AD-Q4-Quality-00001-of-00002.gguf --jinja -ngl 99 -c 16384
```

The two projections updated by LoRA are already merged. Loading a separate adapter on top would apply the update twice.

[Build details and SHA-256 manifest](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/blob/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/index.json)


## What changed at step 070

With the same quantized Qwen4 base and Pi tools, the adapter passed **85 of 96 UltraTerminal attempts**, up from **79 of 96**. In a separate SWE-bench Pro pilot, both models passed all four Open Library tasks. Pi spent **27 min 59 s with the adapter and 41 min 42 s with the base**, a **32.9% reduction in total agent time**. The two evaluations used different reasoning settings and budgets.

## UltraTerminal · held-out office tasks

![Success rates for all tasks and each source](step070-ultra.png)

We froze 32 new tasks before generating answers. Each qualified under the dataset's nine-point review. We excluded previously registered train and development task groups and duplicate input files, then checked that the original grader rejected an empty submission and accepted the reference solution. Each model saw the same starter files and three seeds (9103, 9127, 9199). We ran native Pi with thinking off, a 16,384-token context, temperature 0.8, up to eight model requests and up to 512 output tokens per request. All 96 pairs received external grades.

| Source | Tasks | Base successes | Step 070 successes |
|---|---:|---:|---:|
| MultiHiertt | 12 | 22/36 | 31/36 |
| TAT-QA | 12 | 34/36 | 32/36 |
| TAT-DQA | 8 | 23/24 | 22/24 |
| **Total** | **32** | **79/96 (82.3%)** | **85/96 (88.5%)** |

The paired gain was **6.25 percentage points** (95% paired bootstrap interval -1.0 to +13.5 points, resampling tasks within source, 10,000 draws). Step 070 solved 13 attempts the base missed and missed seven the base solved. With three tries per task, the base solved 31/32 and step 070 solved 32/32. Most of the gain came from MultiHiertt. On the **72 attempts both solved**, base → adapter means were 1,151 → 1,182 generated tokens, 6.04 → 5.92 tool calls and 47.0 → 48.4 seconds. The improvement on this panel was in success rate. [Paired attempt metrics](ultra.json) · [UltraTerminal source revision](https://huggingface.co/datasets/harness-hub/UltraTerminal/tree/1bede45955e0deaa5b1be73b7281a581d1ec4767)

## SWE-bench Pro · Open Library pilot

![Agent time for the base and step 070 on four Open Library tasks](step070-swe.png)

Four Open Library instances from the Hard-51 task list were matched by instance ID to the Harbor SWE-bench Pro task definitions. Each model got one attempt per task with seed 9103. Both passed **4/4** using the task verifiers. Pi 0.85.1 ran through Harbor on the same A100 40 GB, with reasoning effort `xhigh`, 131,072 context tokens, a 32,768-token per-request output cap, temperature 0.8, top-p 1, and a budget of 100 turns and two hours per attempt. Times below measure agent execution. Output counts include generated reasoning and tool requests.

| Open Library issue | Base → 070 time | Base → 070 output tokens | Base → 070 tool calls |
|---|---:|---:|---:|
| Import alternate-script author names | 8:25 → 9:15 | 42,681 → 44,411 | 68 → 88 |
| Refactor the Solr `update_work` path | 6:02 → 4:14 | 24,642 → 18,216 | 69 → 52 |
| Match authors using names and dates | 6:39 → 10:19 | 29,130 → 44,753 | 63 → 79 |
| Add backend support for Best Book Awards | 20:35 → 4:10 | 33,483 → 18,463 | 107 → 75 |
| **Total** | **41:42 → 27:59** | **129,936 → 125,843** | **307 → 294** |

Summed over all four successful pairs, step 070 used **32.9% less time, 3.2% fewer output tokens and 4.2% fewer tool calls**. The awards task accounts for most of the time saving. The base finished faster on two of the four tasks. This pilot covers one repository and one seed per issue. [Instance IDs, revisions and per-attempt measurements](swe.json)

## How we trained the adapter

1. **Initialize from native Pi demonstrations.** We started with Qwen4-35B-A3B and a supervised Pi adapter trained on assistant actions from recorded tool-use episodes. The adapter targets the query and value projections in text layer 39. Rank is 8, alpha is 16 and dropout is zero. The base weights stayed frozen. [Pinned base model](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/849378c8db0d4537b7c6731738147378729d8920)
2. **Collect fresh attempts with the current checkpoint.** Pi 0.74.2 used read, edit and bash in isolated workspaces. Each task group had four attempts with different seeds. An executable verifier graded the resulting files with a binary reward. Sampling used thinking off, temperature 0.8, top-p 1 and full vocabulary support. Early training mixed local repairs with compact tasks based on UltraTerminal material. Starting with policy 039, which produced checkpoint 040, we switched to reviewed UltraTerminal environments and their original graders.
3. **Update from groups with a learning signal.** In synchronous group-relative policy optimization (GRPO), each attempt's reward was centered and scaled within its four-attempt group. Groups containing both successes and failures contributed to the update. The later training loop targeted seven or eight mixed groups on distinct tasks. It recorded the sampled action tokens and their behavior log probabilities. The differentiable policy scored the completion tokens, with equal trajectory weight and a probability ratio clipped to [0.8, 1.2]. The final training stage used full-completion gradients, AdamW at a constant learning rate of 2 × 10⁻⁵, zero weight decay and gradient norm clipping at 1. The reward came from task completion alone.
4. **Resume and verify.** Training moved from an RTX A6000 to eight A100 SXM4 40 GB GPUs, resuming checkpoint 037 with optimizer state. Before accepting updates we checked token support and agreement between the quantized behavior policy and the differentiable policy. The final update used eight groups from eight tasks and covered 61,935 completion tokens. All had support, with a mean probability ratio of 1.001. We exported the adapter to F16 GGUF and verified the exported tensors against the PEFT weights.

Through checkpoint 070 the run recorded **5,172 attempts**, including **5,088 externally graded, infrastructure-valid rollouts**. The optimizer consumed **492 mixed groups from 39 distinct task IDs**. The 32-task evaluation used a separately frozen panel.

## Run the separate adapter locally

Use the standalone base quant and the separate LoRA at scale 1. The measurements used AD-IQ4_XS, base GGUF SHA-256 `d9215ed75d57d8026d11fdd832b273faa050149658faa5571b17944f46854759`. Use a Qwen4-compatible llama.cpp build with chat templates and runtime LoRA support. [Measured engine revision](https://github.com/ggml-org/llama.cpp/tree/c1ba741d4b2f9f4a05b3689f21ccfd74c59e3b06)

```sh
hf download AtomicChat/Qwen4-35B-A3B-GGUF Qwen4-35B-A3B-AD-IQ4_XS.gguf --local-dir qwen4-base
hf download AtomicChat/Qwen4-35B-A3B-Pi-LoRA adapter.gguf --local-dir pi-step070
llama-server -m qwen4-base/Qwen4-35B-A3B-AD-IQ4_XS.gguf --jinja -ngl 99 -c 16384 --lora pi-step070/adapter.gguf
```

Point Pi's OpenAI-compatible provider at `http://127.0.0.1:8080/v1`. The command above uses the UltraTerminal context size. For the SWE pilot use `-c 131072` and set Pi's context, output cap and thinking level to the values in the evaluation section. Check the loaded file and scale at `http://127.0.0.1:8080/lora-adapters`.

| Step 070 artifact | SHA-256 |
|---|---|
| [PEFT weights](adapter_model.safetensors) with [configuration](adapter_config.json) | `c88ff5e82288fc2c550847cfe57601dd81a16fc42485a880755079bb3c38b939` |
| [F16 GGUF adapter](adapter.gguf) | `135fa675f82ff8399207c94bcb3a746ab24ae8f6b3cc8e1de078b9d8031179f7` |

The previous step-020 release, including its merged GGUF, remains available at its [pinned revision](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/tree/1b7a84435433988c1184d876bbcdc3df0b30b095). [Apache 2.0 license](LICENSE)
