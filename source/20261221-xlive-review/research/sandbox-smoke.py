from pathlib import Path
import sys,json,datetime,platform,argparse
parser=argparse.ArgumentParser();parser.add_argument('--repo',default='/tmp/mycelium-xlive-review/repo');parser.add_argument('--output',default='/tmp/mycelium-xlive-review/sandbox-smoke.json');options=parser.parse_args();repo=Path(options.repo);sys.path.insert(0,str(repo/'benchmark'))
from async_voice_bench.sandbox import Sandbox
p=repo/'benchmark/data/episodes/en_t11_kyoto_hotel_budget.json';ep=json.loads(p.read_text());sb=Sandbox(ep);args={'city':'Kyoto','check_in':'2026-04-17','check_out':'2026-04-19'};checks=[]
a=sb.call(0,'submit_task',{'tool':'search_hotels','args':args});assert a['ok']and a['status']=='running';tid=a['task_id'];checks.append('immediate task receipt')
b=sb.call(1,'amend_task',{'task_id':tid,'changes':{'max_price_per_night':250}});v=sb.call(1,'get_task',{'task_id':tid});assert b['version']==2 and v['args']==dict(args,max_price_per_night=250);checks.append('amendment version with original constraints preserved')
sb.set_anchor('u4',2);sb.advance(4);v=sb.call(4,'get_task',{'task_id':tid});assert v['status']=='completed'and sb.tasks[tid].result_version==2 and sb.events[-1]['version']==2;checks.append('versioned asynchronous completion after release anchor')
a=sb.call(5,'submit_task',{'tool':'search_hotels','args':args});cancel=a['task_id'];c=sb.call(6,'cancel_task',{'task_id':cancel});sb.advance(100);assert c['ok']and sb.tasks[cancel].status=='cancelled' and not [e for e in sb.events if e['task_id']==cancel];checks.append('cancelled work produces no completion event')
b=sb.call(101,'amend_task',{'task_id':cancel,'changes':{'max_price_per_night':200}});assert not b['ok'];checks.append('amendment of cancelled work rejected')
a=sb.call(102,'submit_task',{'tool':'search_hotels','args':{'city':'Kyoto'}});assert not a['ok']and len(sb.tasks)==2;checks.append('invalid task arguments rejected without task creation')
r={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),'sourceCommit':'704ebf5111eca17682b1c7312239f8a71cd72368','checks':checks,'allPassed':True,'scope':'Deterministic sandbox with manually supplied tool calls and simulated timestamps; no model, real speech interaction, backend Agent, ASR/TTS, judge or performance evaluation.'};Path(options.output).write_text(json.dumps(r,indent=2));print(json.dumps(r))
