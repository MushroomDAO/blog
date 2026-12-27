from pathlib import Path
import json,hashlib,re,datetime
r=Path(__file__).parent;root=r.resolve().parents[1];slug='hitchhikers-guide-agentic-ai-book'
prior=json.loads((r/'prior-input-hashes.json').read_text())
for p,h in prior.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
f=json.loads((r/'body-freeze.json').read_text());s=(root/'src/content/blog'/f'{slug}.md').read_text();assert hashlib.sha256(s.split('---',2)[2].encode()).hexdigest()==f['bodySha256']
for p,h in f['images'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
assert json.loads(re.search(r'^pubDate: (.*)$',s,re.M)[1])=='2026-06-28', 'Original publication date changed'
page=(root/'dist/blog'/slug/'index.html').read_text();questions=[]
for x in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>',page,re.S):
 d=json.loads(x)
 if isinstance(d,dict)and d.get('@type')=='FAQPage':questions.extend(d['mainEntity'])
assert len(questions)==6,len(questions)
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'priorArticleInputsUnchanged':len(prior),'finalBodyUnchanged':True,'imagesUnchanged':len(f['images']),'faqQuestions':len(questions)};(r/'final-integrity.json').write_text(json.dumps(out,indent=2));print(out)
