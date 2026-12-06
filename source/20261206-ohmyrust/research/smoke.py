from pathlib import Path
import tempfile,subprocess,json,os,hashlib,datetime
repo=Path('/tmp/ohmyrust-20261206');cli=repo/'skills/ohmyrust/scripts/ohmyrust.mjs';out=Path('/Users/jason/Dev/mycelium/blog/source/20261206-ohmyrust/research');reports=[]
def run(args,cwd=None,env=None):
 p=subprocess.run(['node',str(cli),*args],cwd=cwd,env=env,text=True,capture_output=True,timeout=100);return {'exitCode':p.returncode,'report':json.loads(p.stdout),'stderr':p.stderr}
with tempfile.TemporaryDirectory(prefix='mycelium-ohmyrust-') as raw:
 root=Path(raw);project=root/'fixture';(project/'src').mkdir(parents=True);(project/'Cargo.toml').write_text('[package]\nname="local_fixture"\nversion="0.1.0"\nedition="2024"\n');(project/'src/lib.rs').write_text('pub fn answer() -> u8 {\n    42\n}\n');(project/'deny.toml').write_text('')
 env=os.environ.copy();env['CARGO_NET_OFFLINE']='true';env.pop('RUSTC_WRAPPER',None);env['CARGO_TARGET_DIR']=str(root/'cargo-target')
 g=run(['gate','--cwd',str(project),'--timeout','25','--json'],env=env);reports.append({'scenario':'real_cargo_gate_zero_crate_dependencies','result':g});print('gate',g['exitCode'],g['report']['status'],[(x['name'],x['status'])for x in g['report']['gates']])
 # Explicit controlled availability experiment: only optional Cargo plugins are hidden;
 # fmt/clippy/test delegate to the actual installed cargo binary.
 import shutil,shlex
 cargo=subprocess.check_output(['rustup','which','cargo'],text=True).strip();fakebin=root/'availability-bin';fakebin.mkdir();shim=fakebin/'cargo';shim.write_text('#!/bin/sh\ncase "$1" in deny|machete|nextest) exit 1;; esac\nexec '+shlex.quote(cargo)+' "$@"\n');shim.chmod(0o755);limited=env.copy();limited['CARGO']=cargo;limited['PATH']=str(fakebin)+os.pathsep+env['PATH']
 limitedGate=run(['gate','--cwd',str(project),'--timeout','25','--json'],env=limited);(out/'availability-debug.json').write_text(json.dumps(limitedGate,indent=2));assert limitedGate['exitCode']==0 and limitedGate['report']['status']=='pass' and any(x['status']=='degraded' for x in limitedGate['report']['gates']);reports.append({'scenario':'controlled_optional_tool_unavailability','result':limitedGate,'method':'PATH shim only rejects cargo deny/machete/nextest; fmt/clippy/test use realcargo. This proves aggregator semantics, not completeauditavailability.'})
 # Capture complete realcargo-deny diagnostic (the upstream gate truncates its tail).
 diag=subprocess.run(['cargo','deny','check'],cwd=project,env=env,text=True,capture_output=True,timeout=45);(out/'cargo-deny-diagnostic.log').write_text((diag.stdout+diag.stderr).replace(raw,'<temporary-fixture>'))
 # One isolated actual CLI installation, never into the user's global skill directories.
 install=root/'install-project';install.mkdir();p=subprocess.run(['node',str(repo/'bin/install.js'),'--project',str(install),'--target','codex'],text=True,capture_output=True,timeout=30);assert p.returncode==0,p.stderr;installed=install/'.agents/skills/ohmyrust/SKILL.md';reports.append({'scenario':'project_only_skill_install','exitCode':p.returncode,'skillWritten':installed.exists(),'output':p.stdout});assert installed.exists()
 # Parse-like audit is deliberately line-oriented; verify a valid-Rust multiline method call.
 (project/'src/lib.rs').write_text('pub fn demo() -> u8 {\n    None::<u8>.unwrap\n    ()\n}\n');a=run(['audit','--cwd',str(project),'--json']);assert a['report']['score']==100 and a['exitCode']==0,a
 c=subprocess.run(['cargo','check','--offline','--manifest-path',str(project/'Cargo.toml')],env=env,text=True,capture_output=True,timeout=45);assert c.returncode==0,c.stderr
 reports.append({'scenario':'multiline_unwrap_audit_miss','result':a,'actualCargoCheckExit':c.returncode,'rustSource':(project/'src/lib.rs').read_text(),'interpretation':'Audit misses line-broken production unwrap; actualcargo check acceptsvalidsyntax. Functionnotexecuted,not a securityexploit or fullfalse-negative survey.'})
 (project/'src/lib.rs').write_text('pub fn demo() -> u8 {\n    None::<u8>.unwrap()\n}\n');b=run(['audit','--cwd',str(project),'--json']);assert b['exitCode']==2 and any(x['rule']=='PROD_UNWRAP' for x in b['report']['findings']);reports.append({'scenario':'single_line_unwrap_detected','result':b})
 # Same normalizedsource/facts, onlylinebreakchanges;do not generalize score to memory safety.
 (project/'.cargo').mkdir();(project/'.cargo/config.toml').write_text('[build]\nrustc-wrapper="sccache"\n');e=os.environ.copy();e['RUSTC_WRAPPER']='kache';d=run(['doctor','--cwd',str(project),'--json'],env=e);assert d['exitCode']==2 and d['report']['project']['rustc_wrapper_conflict'];reports.append({'scenario':'environment_config_wrapper_conflict','result':d})
 # Reusezero-installscaffoldcommand,inspectrealmanifestdependentcrates.
 n=run(['new','lib','scaffold-demo','--dir',str(root),'--json']);assert n['exitCode']==0;nmanifest=(root/'scaffold-demo/Cargo.toml').read_text();assert 'thiserror' in nmanifest;reports.append({'scenario':'generated_rust_project_has_external_crates','result':n,'manifest':nmanifest})
 # Scrubrandomtemp pathfromreports;onlysyntheticcontentsretained.
 text=json.dumps(reports,ensure_ascii=False,indent=2).replace(raw,'<temporary-fixture>');(out/'smoke-results.json').write_text(text+'\n');print('scenarios',len(reports))
