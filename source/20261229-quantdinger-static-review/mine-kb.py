from pathlib import Path
from mempalace.miner import mine
r=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')
mine(str(r),'/Users/jason/.mempalace/palace',wing_override='mycelium-blog',agent='codex',files=[r/'project_quantdinger-ssrn-forecast-audit-engineering-review.md'])
