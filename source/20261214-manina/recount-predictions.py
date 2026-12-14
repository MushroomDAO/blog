from pathlib import Path
import json,sys,datetime,collections
rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()];assert len(rows)==1272 and len({x['id']for x in rows})==1272
out=[]
for platform in ['mobile','desktop','web','all']:
 z=[x for x in rows if platform=='all' or x['platform']==platform];good=sum(x['hit']for x in z);geos=[]
 for x in z:
  px,py=x['point'][0]*x['image_size'][0],x['point'][1]*x['image_size'][1];b=x['gt_box_px'];hit=b[0]<=px<=b[2] and b[1]<=py<=b[3];assert hit==x['hit'],x['id'];geos.append(hit)
 out.append({'platform':platform,'count':len(z),'reportedHits':good,'recomputedPointHits':sum(geos),'accuracy':good/len(z),'confidenceBelowHalfButHit':sum(x['hit'] and x['confidence']<.5 for x in z)})
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Recount and geometry verification of released author predictions only; no model rerun.','groups':out};Path(__file__).with_name('prediction-recalculation.json').write_text(json.dumps(x,indent=2));print(json.dumps(x))
