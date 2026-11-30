#!/bin/sh
set -eu
cd /tmp/harrymonkey-research-20261130
[ "$(git rev-parse HEAD)" = cffb31524592f9175651e2b71329191d1972905f ]
python3 - <<'PY'
import subprocess
p='godot/2026-11-19-tall-grass/tools/ref_model.py'
r=subprocess.run(['python3',p],text=True,capture_output=True,check=True)
assert r.stdout.count('  OK ')==9 and 'ALL MATCH' in r.stdout and 'DIFF' not in r.stdout
print(r.stdout)
PY
