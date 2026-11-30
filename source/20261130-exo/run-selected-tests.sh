#!/bin/sh
set -eu
cd /tmp/exo-research-20261130
[ "$(git rev-parse HEAD)" = 961f6bb6be6948caf729907b6991764c724b5d5f ]
exec /tmp/exo-test-env/node_modules/.bin/vitest run exoharness/typescript/codex/usage.test.ts examples/self-improving-agent/tools/guardian-tools.test.ts --reporter=verbose
