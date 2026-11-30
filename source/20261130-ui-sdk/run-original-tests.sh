#!/bin/sh
# Requires the pinned repository and isolated dependencies described in test-scope.json.
set -eu
cd /tmp/ui-sdk-research-20261130
[ "$(git rev-parse HEAD)" = 12af339be047274c80aceec4d5a809f91ab19653 ]
exec /tmp/ui-sdk-test-env/node_modules/.bin/vitest run packages/core/test/agent-server.test.ts packages/core/test/agent-toggle-value.test.ts packages/core/test/agent-marks.test.ts packages/core/test/agent-security.test.ts --reporter=verbose
