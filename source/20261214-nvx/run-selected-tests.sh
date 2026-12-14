#!/usr/bin/env bash
set -euo pipefail
repo="${1:?Pass the pinned microsoft/nvx checkout}"
target="${2:-/tmp/nvx-review-target}"
cargo +1.98.0 test --locked --no-default-features --lib net:: --manifest-path "$repo/nvx/Cargo.toml" --target-dir "$target"
cd "$repo/scripts"
/opt/homebrew/bin/python3.12 -m unittest test_nvx_cli.CliTests.test_usage_documents_every_command_and_option test_nvx_cli.CliTests.test_guest_selection_includes_azure_linux test_nvx_cli.CliTests.test_usage_states_each_guest_memory_default -v
