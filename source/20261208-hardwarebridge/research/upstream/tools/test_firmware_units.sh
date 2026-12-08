#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for src in deckbridge/tests/test_boot_gate.cpp deckbridge/tests/test_gpu_frame.cpp deckbridge/tests/test_perf_frame.cpp deckbridge/tests/test_uart_ring.cpp; do
    c++ -std=c++17 -Wall -Wextra "$src" -I deckbridge/firmware/DeckBridge -o "$tmp/test"
    "$tmp/test"
done
echo "Host C++ units passed; no physical hardware."
