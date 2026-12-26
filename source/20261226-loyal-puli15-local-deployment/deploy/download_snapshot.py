from pathlib import Path
import argparse
from huggingface_hub import snapshot_download
p=argparse.ArgumentParser();p.add_argument('target',type=Path);a=p.parse_args()
snapshot_download(repo_id='LoyalAI/Loyal-Puli-1.5-30B',revision='0a1513241ed08e53fcc3e6695f7bb0b69249c4a4',local_dir=a.target.expanduser())
