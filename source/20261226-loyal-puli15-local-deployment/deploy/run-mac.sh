#!/usr/bin/env bash
set -euo pipefail
puli_home="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [ "$#" -lt 1 ]; then echo 'Usage: run-mac.sh "prompt" [--max-tokens 512 --strength low]' >&2; exit 2; fi
puli_prompt="$1"; shift
exec "$puli_home/.venv/bin/python" "$puli_home/launcher/safe_run.py" --model-dir "$puli_home/model" "$@" -- "$puli_prompt"
