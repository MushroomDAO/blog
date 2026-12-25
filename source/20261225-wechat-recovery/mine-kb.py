from pathlib import Path
import json
from mempalace.miner import mine
r=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory');files=[Path(x)for x in json.loads(Path(__file__).with_name('memory-files.json').read_text())]
mine(str(r),'/Users/jason/.mempalace/palace',wing_override='mycelium-blog',agent='codex',files=files)
