from pathlib import Path
import argparse,gc,os,subprocess,sys
p=argparse.ArgumentParser();p.add_argument('--model-dir',required=True,type=Path);p.add_argument('--max-prompt-tokens',type=int,default=2048);p.add_argument('--max-tokens',type=int,default=512);p.add_argument('--strength',choices=['low','medium','high','xhigh'],default='low');p.add_argument('prompt');a=p.parse_args()
if not a.prompt.strip():raise SystemExit('Provide a nonempty prompt.')
if not 1<=a.max_prompt_tokens<=131072 or not 1<=a.max_tokens<=4096:raise SystemExit('Invalid token budgets.')
root=a.model_dir.expanduser().resolve();subprocess.run([sys.executable,str(Path(__file__).with_name('verify_snapshot.py')),str(root)],check=True)
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False);ids=tok.apply_chat_template([{'role':'user','content':a.prompt}],tokenize=True,return_dict=False,reasoning_effort=a.strength,add_generation_prompt=True)
if len(ids)>a.max_prompt_tokens or len(ids)+a.max_tokens>131072:raise SystemExit(f'Prompt has {len(ids)}tokens; reduce it or consciously adjust the prompt budget.')
del tok,ids;gc.collect();print('Powered by Loyal Puli 1.5 by Loyal (https://loyal.ai)',flush=True)
raise SystemExit(subprocess.call([sys.executable,str(root/'puli_mlx.py'),'--strength',a.strength,'--max-tokens',str(a.max_tokens),'--temperature','0','--',a.prompt],env={**os.environ,'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1'}))
