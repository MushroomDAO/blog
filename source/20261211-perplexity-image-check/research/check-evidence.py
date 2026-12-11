from pathlib import Path
import json,math,hashlib,datetime
p=Path(__file__).parent;s=json.loads((p/'official-chart-spec.json').read_text());points=s['datasets']['points'];years=[x['year']for x in points]
assert len(points)==14 and max(years)<2027
series=sorted({x['series']for x in points});assert series==['Internal model','Released models'],series
examples=[]
for name,probs in [('A',[.9,.4]),('B',[.6,.6]),('C',[.9,.9])]:
 h=-sum(math.log(x)for x in probs)/len(probs);examples.append({'name':name,'trueTokenProbabilities':probs,'meanNLLNaturalLog':h,'perplexity':math.exp(h),'binaryTop1Accuracy':sum(x>.5 for x in probs)/len(probs)})
assert math.isclose(examples[0]['meanNLLNaturalLog'],examples[1]['meanNLLNaturalLog'],abs_tol=1e-12)
assert examples[0]['binaryTop1Accuracy']!=examples[1]['binaryTop1Accuracy']
assert examples[1]['binaryTop1Accuracy']==examples[2]['binaryTop1Accuracy'] and examples[1]['meanNLLNaturalLog']>examples[2]['meanNLLNaturalLog']
imgs=[]
from PIL import Image
for f in ['/Users/jason/.heinu1-bot/media/16590fbc-716e-4a39-a992-8e1d7f23ca02.jpg','/Users/jason/.heinu1-bot/media/93b7b497-5209-4e4a-b2f0-a93d483038b9.jpg']:
 im=Image.open(f);imgs.append({'path':f,'dimensions':im.size,'sha256':hashlib.sha256(Path(f).read_bytes()).hexdigest()})
r={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'officialChartPoints':len(points),'yearRange':[min(years),max(years)],'series':series,'officialDescription':s['description'],'futureYearDataRows':[],'toyBinaryExamples':examples,'scope':'Extracted official chart data and transparent toy arithmetic only; no evaluation of OpenAI models or forecast validation.','images':imgs};(p/'evidence-check.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False))
