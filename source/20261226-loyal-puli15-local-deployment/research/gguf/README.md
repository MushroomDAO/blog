---
license: other
license_name: no-anthropic-license-v1.0
license_link: https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B-GGUF/blob/main/LICENSE-NAL.txt
base_model: LoyalAI/Loyal-Puli-1.5-30B
pipeline_tag: text-generation
tags:
  - loyal
  - gguf
  - llama.cpp
  - conversational
  - tool-use
  - reasoning
---

# Loyal Puli 1.5 GGUF

GGUF files of [Loyal Puli 1.5](https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B), our ternary build of Meta's Muse
Glimmer 1.5 30B, for llama.cpp and the apps built on it. They think before they answer and call tools through the
built-in chat template.

The TQ1_G file keeps Puli 1.5 in its packed ternary format, so it is 7.6 GB and matches the 16-bit weights more
closely than Q8_0 does. It needs our llama.cpp patch, included here as `llama.cpp-puli-tq1g.patch`; stock llama.cpp
can't read it. The other four files are ordinary GGUF types that run on any recent llama.cpp.

| File | Size | Same top token as 16-bit | Mean KL divergence |
|---|---:|---:|---:|
| [TQ1_G](./Loyal-Puli-1.5-30B-TQ1_G.gguf), ternary | 7.6 GB | 99.4% | 0.0002 |
| [Q8_0](./Loyal-Puli-1.5-30B-Q8_0.gguf) | 29.6 GB | 98.8% | 0.0009 |
| [Q6_K](./Loyal-Puli-1.5-30B-Q6_K.gguf) | 22.9 GB | 97.1% | 0.0032 |
| [Q5_K_M](./Loyal-Puli-1.5-30B-Q5_K_M.gguf) | 19.8 GB | 95.9% | 0.0087 |
| [Q4_K_M](./Loyal-Puli-1.5-30B-Q4_K_M.gguf) | 16.9 GB | 93.8% | 0.0196 |

Each file was measured against a 16-bit GGUF decoded straight from Puli 1.5's packed weights, on 24 chunks of 512
tokens of chat text. The 16-bit GGUF itself matches Puli 1.5 served by vLLM token for token: all 40 greedy tokens on
one test prompt, and the first 30 on the other, where the two split at a near tie and both reach the right answer.
Q4_K_M was quantized with an importance matrix from 48 chunks of chat text.

The four standard files are larger because stock llama.cpp can't apply Puli's per-channel input scaling and
Hadamard rotation at run time, so their weights are stored unrotated, the way a normal model's are. TQ1_G stores the
ternary matrices bit for bit and adds those two steps to the graph. Its 4-bit key and value projections are also
exact. The output head and embedding are stored as Q4_1, which rounds each group's offset to 16 bits; that rounding is
the only difference from the packed weights.

## Run the ternary file

Build llama.cpp b13449 with the patch. It adds the TQ1_G type with CPU and Apple Metal kernels:

```bash
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
git checkout b13449
hf download LoyalAI/Loyal-Puli-1.5-30B-GGUF llama.cpp-puli-tq1g.patch --local-dir .
git apply llama.cpp-puli-tq1g.patch
cmake -B build && cmake --build build -j --config Release
build/bin/llama-server -hf LoyalAI/Loyal-Puli-1.5-30B-GGUF:TQ1_G --jinja -c 32768
```

On an M5 Max with 48 GB it generates 40.7 tokens per second and reads prompts at 771 tokens per second. On 32 cores
of an x86 server it generates 10 tokens per second. On the two greedy test prompts it follows vLLM exactly as the
16-bit GGUF does: all 40 tokens on one, and the first 30 on the other, where both take the same branch at a near tie.

## Run the standard files

You need a llama.cpp build with Muse Glimmer support, added in August 2026. We tested build 13449.

```bash
llama-server -hf LoyalAI/Loyal-Puli-1.5-30B-GGUF:Q4_K_M --jinja -c 32768
```

Then call the OpenAI-compatible API at `http://127.0.0.1:8080/v1`. llama-server returns the thinking in
`reasoning_content` and the answer in `content`, and turns tool calls into `tool_calls`:

```bash
curl http://127.0.0.1:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "messages": [{"role": "user", "content": "What is the capital of Australia? One word."}],
    "chat_template_kwargs": {"reasoning_effort": "low"}
  }'
```

`reasoning_effort` accepts `low`, `medium`, `high` and `xhigh`, and is `xhigh` if you leave it out. Puli 1.5's
own sampling settings are temperature 1.0, top-p 0.95 and top-k 64. The context is 131,072 tokens; `-c` sets how
much of it llama.cpp reserves.

## License

Loyal’s modifications to the model weights are licensed under the [No Anthropic License v1.0 (NAL)](./LICENSE-NAL.txt),
as described on [Loyal Puli 1.5's card](https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B#license). Anthropic and its
subsidiaries may not use these files, and nobody may use them or their outputs to train, evaluate or improve
Anthropic's products, including Claude and Claude Code. For the original release, display **Powered by Loyal Puli 1.5
by [Loyal](https://loyal.ai)**.

The base model [**Muse Glimmer 1.5 30B**](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) by Meta remains
under the [Apache License 2.0](./LICENSE). Meta's usage policy for Muse Glimmer 1.5 is in
[USAGE_POLICY.md](USAGE_POLICY.md).
