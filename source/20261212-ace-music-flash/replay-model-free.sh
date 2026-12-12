#!/bin/sh
set -eu
source_dir=${1:?Provide the pinned upstream source directory}
cli_binary=${2:?Provide its compiled acemusic binary}
python_bin=${3:-python3}
record_dir=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
"$cli_binary" --version
"$cli_binary" examples --json | "$python_bin" -c 'import json,sys; print(json.dumps([{k:x[k] for k in ("id","language","family","style")} for x in json.load(sys.stdin)]))' > "$record_dir/replayed-examples-metadata.json"
"$cli_binary" examples --language zh --json | "$python_bin" -c 'import json,sys; print(json.dumps([{k:x[k] for k in ("id","language","family","style")} for x in json.load(sys.stdin)]))' > "$record_dir/replayed-examples-zh-metadata.json"
"$cli_binary" hardware --json > "$record_dir/replayed-hardware.json"
(cd "$source_dir" && "$python_bin" -m unittest src.tests.test_loop_depth src.tests.test_lm_prompt src.tests.test_encoding src.tests.test_timeline -v)
"$python_bin" "$record_dir/audio-export-smoke.py" "$source_dir"
