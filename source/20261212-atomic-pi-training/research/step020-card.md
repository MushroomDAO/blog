---
base_model: Qwen/Qwen4-35B-A3B
base_model_relation: adapter
library_name: peft
license: apache-2.0
tags:
- lora
- gguf
- reinforcement-learning
- pi
---

# Qwen4-35B-A3B · Pi LoRA

*A coding-agent LoRA for Pi 0.74.2. The base and the RL adapter each solved all four development tasks. At scale 1 the adapter generated 5,962 output tokens, 10.0% fewer than the base.*

<div style="display: flex; gap: 8px; align-items: center; margin-top: 10px; margin-bottom: 10px;">
  <a href="https://atomic.chat/?utm_source=huggingface&amp;utm_medium=referral&amp;utm_campaign=hf_qwen4_pi_lora&amp;utm_content=btn_atomic" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_atomic.png" width="162" alt="Atomic Chat" referrerpolicy="no-referrer"></a>
  <a href="https://discord.gg/8wGSsvmg4V" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_discord.png" width="119" alt="Discord" referrerpolicy="no-referrer"></a>
  <a href="https://github.com/AtomicBot-ai/Atomic-Chat" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_github.png" width="115" alt="GitHub" referrerpolicy="no-referrer"></a>
  <a href="https://x.com/atomic_chat_hq" rel="noreferrer"><img src="https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF/resolve/36fa9f758b3cd8b8ef1be3a5d99ff814dac5e462/btn_x.png" width="108" alt="X" referrerpolicy="no-referrer"></a>
</div>

**[Full standalone Pi GGUF (35.48 GB)](Qwen4-35B-A3B-Pi-AD-IQ4_XS.gguf)** · [Separate adapter (206 KB)](adapter.gguf)

The full model includes the adapter. Run it with `llama-server -m Qwen4-35B-A3B-Pi-AD-IQ4_XS.gguf`.


Built by the team behind [Atomic Chat](https://atomic.chat/?utm_source=huggingface&utm_medium=referral&utm_campaign=hf_qwen4_pi_lora), the app for running open-weight models locally. The measured setup used Pi 0.74.2 and a CUDA build of llama.cpp on one NVIDIA RTX A6000.

## Paired development results

Each task started from the same starter files in each arm, used seed 7117, and was scored by a separate executable test. Conditions ran in rotating order with read, edit and bash tools, a 32,768-token context, temperature 0.8, thinking disabled, up to eight model requests, 512 output tokens per request and a 180-second episode limit. Both reported conditions used the same base GGUF. The base disabled adapters. The Pi RL requests activated the step-20 adapter at scale 1. Every row below was checked against the saved request selectors, streamed token usage and external verdict.

![Paired output tokens for the base and runtime Pi RL LoRA](dev-panel.png)

| Task | Arm | External test | Calls | Refused | Input tokens | Output tokens | Server seconds |
|---|---|---|---:|---:|---:|---:|---:|
| ballot-transfer | Base | 1/1 | 8 | 1 | 16,353 | 2,018 | 23.55 |
| ballot-transfer | Pi RL | 1/1 | 8 | 1 | 15,992 | 1,501 | 17.61 |
| book-check-digit | Base | 1/1 | 8 | 1 | 16,930 | 1,730 | 20.32 |
| book-check-digit | Pi RL | 1/1 | 8 | 1 | 18,922 | 1,872 | 21.95 |
| build-waves | Base | 1/1 | 8 | 1 | 18,233 | 1,874 | 23.85 |
| build-waves | Pi RL | 1/1 | 6 | 0 | 10,242 | 816 | 10.61 |
| mixer-fade | Base | 1/1 | 5 | 0 | 8,450 | 999 | 11.91 |
| mixer-fade | Pi RL | 1/1 | 8 | 1 | 18,518 | 1,773 | 21.23 |
| All four | Base | 4/4 | 29 | 3 | 59,966 | 6,621 | 79.63 |
| All four | Pi RL | 4/4 | 30 | 3 | 63,674 | 5,962 | 71.40 |

Calls are requests served by the model. Refused requests reached the local call limit. Input tokens include repeated context across calls. Server seconds sum prompt processing and generation reported by the backend and exclude Pi, grading and other wall-clock overhead. All eight reported native processes exited successfully.

Relative to base, RL gained zero solutions and lost zero. The common-success set comprises all four tasks (6,621 base tokens, 5,962 RL tokens). The largest saving came from build-waves (1,874 → 816), while mixer-fade used 774 more tokens.

This repeated development panel uses one seed per task. The per-arm exact binomial 95% intervals are 39.8–100% for both conditions under an independent-trials assumption. Four selected tasks give limited evidence about performance on other projects.

## Run the measured adapter

Use the **AD-IQ4_XS** text inference base, SHA-256 `d9215ed75d57d8026d11fdd832b273faa050149658faa5571b17944f46854759`. The measured Pi runtime came from the official [ggml-org/llama.cpp source at c1ba741](https://github.com/ggml-org/llama.cpp/tree/c1ba741d4b2f9f4a05b3689f21ccfd74c59e3b06). The build script pinned that source archive. A comparison of 2,311 files in the model, inference, and server source directories found that every checked file matched upstream. The deployed Linux `llama-server` had SHA-256 `468e22e7be041df22b0ce6c298a270a903650ede172263a8824846b9caefce4e`. 

Build the server on Linux with the CUDA toolkit, CMake and a C++ compiler. The measured build targeted compute capability 8.6 for the RTX A6000. Binary hashes can vary with the toolchain.

```sh
mkdir -p llama-src
curl -fLsS --retry 3 https://codeload.github.com/ggml-org/llama.cpp/tar.gz/c1ba741d4b2f9f4a05b3689f21ccfd74c59e3b06 | tar xz -C llama-src --strip-components=1
export PATH="/usr/local/cuda/bin:$PATH"
cmake -S llama-src -B llama-src/build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86 -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_UI=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build llama-src/build --target llama-server -j 12
export PATH="$PWD/llama-src/build/bin:$PATH"
```

The following single-adapter flags were exercised with the released checkpoint in native Pi training rollouts. The engine activates a single loaded LoRA at multiplier 1 by default. In the paired results reported above a request-level selector activated the same weights at 1.

```sh
hf download AtomicChat/Qwen4-35B-A3B-GGUF Qwen4-35B-A3B-AD-IQ4_XS.gguf clients/configure.py clients/templates/hermes.yaml.in clients/templates/pi-models.json.in clients/templates/opencode.json.in \
  --revision 360689b3365b782c92b096aa0f5f2576ee14c3ea --local-dir qwen4-base
hf download AtomicChat/Qwen4-35B-A3B-Pi-LoRA adapter.gguf --local-dir pi-step20
llama-server -m qwen4-base/Qwen4-35B-A3B-AD-IQ4_XS.gguf \
  --alias Qwen4-35B-A3B-AD-IQ4_XS --host localhost --port 1343 \
  -c 8192 -np 1 --jinja -ngl 99 --lora pi-step20/adapter.gguf
```

From another terminal in the same working directory, verify the active adapter and configure a clean Pi profile. Use a Node.js installation compatible with Pi 0.74.2. Launch Pi inside the project you want it to read and edit.

```sh
curl -fsS http://localhost:1343/lora-adapters | python3 -c \
  'import json,sys; a=json.load(sys.stdin); assert len(a)==1 and a[0]["scale"]==1 and a[0]["path"].endswith("adapter.gguf")'
npm install --prefix ./pi-runtime @earendil-works/pi-coding-agent@0.74.2
export ATOMIC_CHAT_API_KEY=local
profile=$(mktemp -d)
python3 qwen4-base/clients/configure.py --base-url http://localhost:1343/v1 \
  --model Qwen4-35B-A3B-AD-IQ4_XS --context 8192 --out "$profile"
PI_CODING_AGENT_DIR="$profile/pi" ./pi-runtime/node_modules/.bin/pi \
  --offline --no-session --no-extensions --no-skills --no-context-files --no-prompt-templates \
  --provider atomic --model Qwen4-35B-A3B-AD-IQ4_XS --thinking off --tools read,edit,bash
```

The interactive command uses the 8,192-token collection context. For the development context use 32,768 in both commands. The development harness additionally enforced the fixed seed, budgets and external grading described above.

## Weights, training and license

The PEFT weights target the query and value projections of text layer 39 (rank 8, alpha 16, dropout 0). The adapter started from Atomic Chat's native Pi supervised checkpoint on Qwen's [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/849378c8db0d4537b7c6731738147378729d8920). It was then optimized using native Pi coding episodes, external pass/fail tests and group-relative policy gradients. Step 20 consumed eight mixed-reward groups on eight different training tasks.

| File | Use | Bytes | SHA-256 |
|---|---|---:|---|
| adapter_model.safetensors | PEFT weights with adapter_config.json | 410,152 | `44de7a0b350532afd45bece00b01e8bb92f90f03981c491ed56fc5707925d988` |
| adapter.gguf | F16 adapter for the measured engine | 205,792 | `27f18d47007643d977ba0fbd41fd079b2dde43be0c7a3b276414130f53b95668` |

Both files are the original checkpoint artifacts. The four exported GGUF tensors were checked against the corresponding PEFT tensors cast to F16. The compact PEFT configuration retains the inference parameters and pinned base revision. The base weights are provided separately by Qwen. Qwen's base and these adapter weights use the Apache License 2.0. See [LICENSE](LICENSE).
