#!/usr/bin/env bash
set -euo pipefail
puli_scripts="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
puli_home="${1:-$HOME/Models/loyal-puli-1.5}"
python3 "$puli_scripts/preflight.py" "$puli_home"
echo 'Model modifications use NAL1.0, with attribution and Anthropic/Claude integration restrictions. Read the upstream license before use.'
mkdir -p "$puli_home/launcher"
if [ ! -x "$puli_home/.venv/bin/python" ]; then python3 -m venv "$puli_home/.venv"; fi
"$puli_home/.venv/bin/python" -m pip install --no-cache-dir -r "$puli_scripts/requirements-tested.txt"
HF_HOME="$puli_home/cache" "$puli_home/.venv/bin/python" "$puli_scripts/download_snapshot.py" "$puli_home/model"
"$puli_home/.venv/bin/python" "$puli_scripts/verify_snapshot.py" "$puli_home/model"
cp "$puli_scripts/safe_run.py" "$puli_scripts/verify_snapshot.py" "$puli_home/launcher/"
cp "$puli_scripts/run-mac.sh" "$puli_home/run-mac.sh"
printf 'Prepared. Run: bash "%s/run-mac.sh" "用一句话解释为什么冰会浮在水上。"\n' "$puli_home"
