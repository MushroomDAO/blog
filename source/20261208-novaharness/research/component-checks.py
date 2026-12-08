from pathlib import Path
import sys,random,itertools,json,platform,hashlib
import numpy as np
base=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/novaharness-20261208');sys.path.insert(0,str(base/'src/rsi'))
import factorial_eval as fe,factorial_fit as ff
from minibatch import pool
rows=[]
def check(name,condition):
 assert condition,name
 rows.append({'name':name,'passed':True})
free=[f'c{i}' for i in range(8)]
check('unconstrained quad balances every candidate two-on/two-off',all(sum(c in pool.sample_quad(17,4*b+p,free,[]) for p in range(4))==2 for b in range(40) for c in free))
check('adding candidate preserves existing free-candidate schedules',all(pool.sample_quad(17,i,free,[]) == pool.sample_quad(17,i,free+['new'],[])-{'new'} for i in range(80)))
check('mutually exclusive candidates never both active',all(not {'a','b'}<=fe.sample_mask(random.Random(i),['free'],[['a','b']]) for i in range(100)))
check('dependent candidate only active with requirement',all('b' not in (on:=pool.sample_quad(17,i,['a','b'],[],{'b':['a']})) or 'a' in on for i in range(100)))
parent='def f():\n return 0\ndef g():\n return 0\n';sources={'a':parent.replace('return 0','return 1',1),'b':parent.replace('return 0','return 2',1),'c':parent.replace('def g():\n return 0','def g():\n return 1')};f,g,t=fe.exclusive_groups(parent,sources)
check('edits to same top-level definition grouped apart from independent edit',set(f)=={'c'} and len(g)==1 and set(g[0])=={'a','b'})
rs=[];ys=[]
for q,baseline in [('q1',10.),('q2',20.),('q3',30.)]:
 for a,b in itertools.product([0,1],repeat=2):
  for noise in [-.3,-.1,.1,.3]:
   rs.append({'q':q,'on':set((['a'] if a else [])+(['b'] if b else []))});ys.append(baseline+2*a-b+noise)
r=ff.fit(rs,['a','b'],[],np.array(ys),se='cluster_question',digits=7)
check('joint fit recovers known synthetic effects with task offsets',abs(r['a']['effect']-2)<1e-6 and abs(r['b']['effect']+1)<1e-6)
bad=ff.fit([{'q':'q','on':{'a'}} for _ in range(8)],['a'],[],np.array([1.,1.1,1.2,1.3,1.,1.1,1.2,1.3]))
check('always-on confounded effect marked non-estimable',bad['a'].get('estimable') is False)
check('failed harness and capacity failures counted differently',pool.outcome({'status':'failed','failure':'harness'},'failcount')==0 and pool.outcome({'status':'failed','failure':'capacity'},'failcount') is None)
cfg={'pool':{'min_rows':8,'max_rows':40,'drop_z':-2},'admission':{'n_dec':32,'z1':2,'lb':0}}
check('strong pool candidate reaches level1, not final admission',pool.rule_two_level({'rows':32,'effect':.1,'se':.02,'z':5},cfg)==('level1','level1'))
check('unfitted candidate ends inconclusive at maximum rows',pool.rule_two_level({'rows':40,'fitted':False},cfg)==('inconclusive','max_rows'))
out={'python':platform.python_version(),'numpy':np.__version__,'platform':platform.platform(),'revision':'e6772395876aa2b9385d70ccaa7a5b85c3284109','passed':len(rows),'checks':rows,'syntheticRecoveredEffects':r,'nonEstimableResult':bad,'sourceHashes':{str(p.relative_to(base)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [base/'src/rsi/factorial_eval.py',base/'src/rsi/factorial_fit.py',base/'src/rsi/minibatch/pool.py']},'limits':'Synthetic local components only; no LLM, data API, E2B, gated dataset, complete RSI, heldout validation, performance or investment-return study.'};Path(__file__).with_name('component-results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
