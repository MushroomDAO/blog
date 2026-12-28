from pathlib import Path
from mempalace.miner import mine
r=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')
mine(str(r),'/Users/jason/.mempalace/palace',wing_override='mycelium-blog',agent='codex',files=[r/'project_cpp-3d-styles-code-animation-reference-guide.md'])
