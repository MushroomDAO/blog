# Qwen4-35B-A3B · Pi step 070 standalone GGUFs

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

## Build and verification

The builds start from the Atomic Chat MTP-v2 quants. Each bake merges the rank-8 update into layer 39 query and value projections in FP32. Every other tensor keeps its source payload and quantization. Each layout passed a standalone load and token-generation check. File sizes and SHA-256 hashes were checked against the public Hub. Behavioral scores in the model card were measured using a separate runtime adapter.

[File checksums and source revisions](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/blob/86746bec456cbd620937955a76e72e7c0565cf34/gguf/step-070/index.json) · [Training and benchmark results](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA)
