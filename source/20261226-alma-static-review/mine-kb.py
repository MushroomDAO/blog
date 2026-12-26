from pathlib import Path
from mempalace.miner import mine
r=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')
mine(str(r),'/Users/jason/.mempalace/palace',wing_override='mycelium-blog',agent='codex',files=[r/'project_alma-herdr-agent-desktop-mobile-review.md',r/'feedback_no_self_initiated_model_experiments.md'])
