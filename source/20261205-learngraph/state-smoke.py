from pathlib import Path
import os,sys,tempfile,json
from datetime import datetime,timedelta,timezone
sys.path.insert(0,'/tmp/learngraph-20261205/backend')
with tempfile.TemporaryDirectory(prefix='learngraph-state-review-') as td:
 os.environ.update(LEARNGRAPH_ENV='test',LEARNGRAPH_STORAGE_ROOT=td+'/storage',LEARNGRAPH_MEMORY_ROOT=td+'/memory',LEARNGRAPH_DATABASE_URL='sqlite:///'+td+'/unused.db',LEARNGRAPH_MEMORY_EVENT_MASTER_KEY='test-review-key',LEARNGRAPH_MODELS_DEV_REFRESH_ENABLED='false')
 from sqlalchemy import create_engine
 from sqlalchemy.orm import Session
 from app.domain.models import Base,Workspace,Evidence
 from app.domain.memory_event_models import MemoryScopeContext
 from app.services.learning_state import LearningStateProjector
 engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=Session(engine);db.add(Workspace(id='review-ws',owner_user_id='review-user',name='Synthetic Review'));db.commit();scope=MemoryScopeContext(tenant_id='local-tenant',principal_user_id='review-user',workspace_id='review-ws');projector=LearningStateProjector(db);snapshots=[]
 def snap(label):
  v=projector.rebuild_node(scope,'review-node',head_event_id=label).state;db.commit();r={'scenario':label,'status':v.status,'score':v.mastery_score,'confidence':v.confidence,'count':v.evidence_count,'misconceptions':len(v.misconceptions_json),'evidenceIds':v.source_evidence_ids_json};snapshots.append(r);return r
 a=snap('no-evidence');assert a['status']=='unseen'
 wrong=Evidence(workspace_id='review-ws',node_id='review-node',source_type='exercise',summary='Synthetic wrong answer',result='incorrect',confidence=.35,status='pending',difficulty=.5,assistance_level=0,score=0,validity_status='active');db.add(wrong);db.commit();a=snap('automatic-wrong-answer');assert a['status']=='weak' and a['count']==1 and a['misconceptions']==1
 pending=Evidence(workspace_id='review-ws',node_id='review-node',source_type='artifact',summary='Unreviewed positive evidence',result='passed',confidence=1,status='pending',difficulty=1,assistance_level=0,score=1,validity_status='active');db.add(pending);db.commit();a=snap('pending-positive-excluded');assert a['count']==1 and a['status']=='weak'
 positives=[]
 for i in range(4):
  v=Evidence(workspace_id='review-ws',node_id='review-node',source_type='exercise',summary=f'Synthetic independent correct answer {i}',result='correct',confidence=.95,status='accepted',difficulty=.7,assistance_level=0,score=1,validity_status='active');db.add(v);positives.append(v)
 db.commit();a=snap('accepted-correct-evidence');assert a['status']=='mastered' and a['count']==5
 b=snap('rebuild-same-evidence');assert (a['score'],a['count'],set(a['evidenceIds']))==(b['score'],b['count'],set(b['evidenceIds']))
 for v in positives:v.validity_status='invalidated'
 db.commit();a=snap('invalidated-evidence-excluded');assert a['status']=='weak' and a['count']==1
 old=datetime.now(timezone.utc)-timedelta(days=21)
 for v in positives:v.validity_status='active';v.updated_at=old
 wrong.updated_at=old;db.commit();a=snap('stale-mastery-needs-review');assert a['status']=='needs_review' and a['count']==5
 out={'scope':'Synthetic SQLite + original LearningStateProjector; service-level only, not HTTP/auth/LLM/UI/student evaluation. Rebuild repeat does not test HTTP ingestion idempotency.','scenariosPassed':len(snapshots),'snapshots':snapshots};Path('/Users/jason/Dev/mycelium/blog/source/20261205-learngraph/state-smoke.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2));db.close();engine.dispose()
