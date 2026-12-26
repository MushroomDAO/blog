from pathlib import Path
import argparse,json,platform,shutil,subprocess,sys
ap=argparse.ArgumentParser();ap.add_argument('target',type=Path);ap.add_argument('--min-free-gib',type=float,default=20);a=ap.parse_args();p=a.target.expanduser().resolve();ancestor=p
while not ancestor.exists():ancestor=ancestor.parent
errors=[];ram=0
if sys.platform!='darwin'or platform.machine()!='arm64':errors.append('This launcher targets native Apple Silicon macOS only.')
if sys.version_info<(3,11):errors.append('Python 3.11+ required.')
if sys.platform=='darwin':ram=int(subprocess.check_output(['sysctl','-n','hw.memsize'],text=True))
if ram<16*2**30:errors.append('This conservative launcher requires at least16GiB physical RAM;8GiB is not recommended.')
free=shutil.disk_usage(ancestor).free
if free<a.min_free_gib*2**30:errors.append(f'Need {a.min_free_gib:g}GiB free on target volume before install; no cleanup is performed.')
x={'ok':not errors,'target':str(p),'volumeProbe':str(ancestor),'platform':platform.platform(),'python':platform.python_version(),'ramGiB':ram/2**30,'freeGiB':round(free/2**30,2),'requiredFreeGiB':a.min_free_gib,'policy':'20GiB is deployment headroom, not an official model minimum. Download about6.98GB; memory and disk are separate.','errors':errors};print(json.dumps(x,ensure_ascii=False,indent=2));sys.exit(0 if x['ok']else 2)
