"""Refresh only this task's curated memory through MemPalace's file-list API."""
from pathlib import Path
from mempalace.miner import mine
root=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')
source=root/'project_rattle-verified-compiler-machine-code-trusted-base-review.md'
assert source.is_file() and not source.is_symlink()
mine(str(root),'/Users/jason/.mempalace/palace',wing_override='mycelium-blog',agent='codex',files=[source])
