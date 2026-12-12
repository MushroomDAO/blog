#!/usr/bin/env bash
set -euo pipefail
# Downloads only the small step070 adapter/config/license, not the full base or merged models.
out_dir="${1:-atomic-pi-step070}"
hf download AtomicChat/Qwen4-35B-A3B-Pi-LoRA --revision ae51b31112e4eb683e09bea57301e7ea4116f939 --local-dir "$out_dir" --include adapter_model.safetensors adapter_config.json adapter.gguf LICENSE README.md swe.json ultra.json
python3 - "$out_dir" <<'PY'
import sys,hashlib,pathlib
p=pathlib.Path(sys.argv[1])
for n,h in {'adapter_model.safetensors':'c88ff5e82288fc2c550847cfe57601dd81a16fc42485a880755079bb3c38b939','adapter.gguf':'135fa675f82ff8399207c94bcb3a746ab24ae8f6b3cc8e1de078b9d8031179f7'}.items():
 assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h,n
 print(n,'SHA-256 verified')
PY
