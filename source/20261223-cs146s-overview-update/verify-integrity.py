from pathlib import Path
import json,hashlib,datetime,re,subprocess
r=Path(__file__).parent;s='stanford-cs146s-modern-software-developer-ai-coding-agent-mcp-course';h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();old=json.loads((r/'prior-input-hashes.json').read_text());assets=json.loads((r/'reused-inputs.json').read_text());assert all(h(p)==v for p,v in old.items());assert all(h(p)==v for p,v in assets.items());a=Path('src/content/blog/'+s+'.md').read_text();f=json.loads((r/'body-freeze.json').read_text());assert hashlib.sha256(a.split('---',2)[2].encode()).hexdigest()==f['bodySha256'];assert 'pubDate: "2026-09-16"'in a and 'updatedDate: "2026-12-23"'in a
page=subprocess.check_output(['curl','-fsSL','--compressed','--retry','2','https://blog.mushroom.cv/blog/'+s+'/'],text=True);n=0
for v in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',page,re.S):
 x=json.loads(v)
 for z in (x if isinstance(x,list)else[x]):
  if z.get('@type')=='FAQPage':n+=len(z['mainEntity'])
assert n==6,n
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'unrelatedArticleInputsUnchanged':len(old),'reusedImagesAndM2Unchanged':len(assets),'finalBodyUnchanged':True,'originalPubDatePreserved':True,'substantiveUpdatedDate':'2026-12-23','faqEntities':n};(r/'final-integrity.json').write_text(json.dumps(out,indent=2));print(out)
