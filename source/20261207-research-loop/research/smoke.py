from pathlib import Path
import copy,json,subprocess,tempfile,sys,datetime
BASE=Path('/tmp/research-loop-skills-20261207');CLI=BASE/'scripts/research_run.py';out=Path(__file__).resolve().parent
rows=[]
with tempfile.TemporaryDirectory(prefix='research-loop-review-') as temp:
 root=Path(temp);init=root/'initial'
 a=subprocess.run([sys.executable,str(CLI),'init',str(init),'--question','Does the evidence support this arithmetic claim?'],capture_output=True,text=True);assert a.returncode==0
 original=(init/'run.json').read_bytes();again=subprocess.run([sys.executable,str(CLI),'init',str(init),'--question','Overwrite?'],capture_output=True,text=True);assert again.returncode==1 and (init/'run.json').read_bytes()==original
 rows.append({'name':'init refuses overwrite','expectedExit':1,'actualExit':again.returncode,'stderr':again.stderr})
 valid=json.loads(original);valid.update(status='complete',sources=[{'id':'S1','title':'Arithmetic evidence','location':'evidence.txt','accessed_at':'2026-12-07','access':'full','limitations':''}],claims=[{'id':'C1','text':'Two plus two equals four.','kind':'observation','status':'supported','confidence':'high','limits':'This fixture only.','evidence':[{'source_id':'S1','locator':'line1','relation':'supports','note':'The source states 2+2=4.'}]}],review={'verdict':'pass','reviewer':'Synthetic fixture label; not an independent reviewer','critical_open':0,'notes':'Checks demonstrate record rules only.'},closeout={'answer':'Four.','limitations':'Synthetic bookkeeping fixture.','next_step':'None for this fixture.','reason':'Completed planned check.'})
 cases=[]
 cases.append(('valid complete local record',copy.deepcopy(valid),0))
 d=copy.deepcopy(valid);d['claims'][0]['text']='Two plus two equals five.';d['closeout']['answer']='Five.';cases.append(('contradictory prose is not interpreted',d,0))
 d=copy.deepcopy(valid);d['sources'][0]['access']='unavailable';cases.append(('unavailable source cannot support claim',d,1))
 d=copy.deepcopy(valid);d['claims'][0]['evidence'][0]['source_id']='missing';cases.append(('unknown source identifier rejected',d,1))
 d=copy.deepcopy(valid);d['budget']['iterations_used']=4;cases.append(('over-budget recorded count rejected',d,1))
 d=copy.deepcopy(valid);d['review']['reviewer']='';cases.append(('complete record requires reviewer label',d,1))
 d=copy.deepcopy(valid);d['claims'][0].update(kind='hypothesis',status='unresolved',confidence='low',evidence=[],limits='No evidence to decide.');d['closeout']['answer']='Unresolved within the requested scope.';cases.append(('completed investigation may retain unresolved claim',d,0))
 d=copy.deepcopy(valid);d['sources'][0]['location']='https://nonexistent-source.example.invalid/paper';cases.append(('syntactically valid URL with declared full access accepted',d,0))
 for i,(name,d,expected) in enumerate(cases):
  folder=root/str(i);folder.mkdir();(folder/'evidence.txt').write_text('2+2=4\n');(folder/'run.json').write_text(json.dumps(d));r=subprocess.run([sys.executable,str(CLI),'check',str(folder)],capture_output=True,text=True);assert r.returncode==expected, (name,r.stderr)
  rows.append({'name':name,'expectedExit':expected,'actualExit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
 (out/'semantic-boundary-record.json').write_text(json.dumps(cases[1][1],indent=2));(out/'semantic-boundary-evidence.txt').write_text('2+2=4\n')
r={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':rows,'passedAssertions':len(rows),'scope':'Original unmodified CLI invoked as a subprocess in temporary fixtures. Self-check, no second researcher or model agent. No real research-quality, cost, loading, retrieval or prompt-injection evaluation.'};(out/'smoke-results.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
