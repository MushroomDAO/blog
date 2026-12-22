"""Refresh only this task's curated memory through MemPalace's file-list API."""
from pathlib import Path
from mempalace.miner import mine
root=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')
source=root/'project_harnessrouter-uhp-unified-agent-protocol-self-hosted-codex-claude-code.md'
assert source.is_file() and not source.is_symlink()
mine(str(root),'/Users/jason/.mempalace/palace',wing_override='mycelium-blog',agent='codex',files=[source])
