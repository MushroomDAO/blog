from pathlib import Path
import hashlib,json,subprocess,re,datetime
r=Path(__file__).parent;root=r.parents[1];s='nvx-openvmm-microvm-agent-sandbox-platform-review'
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((r/'prior-input-hashes.json').read_text())
changed=[p for p,v in old.items() if h(root/p)!=v]
for p in changed:
 assert p=='src/content/blog/idoris-estaff-ai-team-knowledge-base-pilot-review.md',p
 text=(root/p).read_text()
 before=text.replace('heroImage: "../../assets/images/bisheng-enterprise-agent-rag-workflow-deployment-banner.jpg"','heroImage: "../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-banner.jpg"',1)
 assert hashlib.sha256(before.encode()).hexdigest()==old[p], 'Prior article has changes beyond its previously authorized banner alias alignment'

f=json.loads((r/'body-freeze.json').read_text());a=root/'src/content/blog'/f'{s}.md';assert hashlib.sha256(a.read_text().split('---',2)[2].encode()).hexdigest()==f['bodySha256'];assert all(h(root/p)==v for p,v in f['images'].items())
page=subprocess.check_output(['curl','-fsSL','--compressed','--retry','2',f'https://blog.mushroom.cv/blog/{s}/'],text=True)
n=0
for t in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',page,re.S):
 x=json.loads(t)
 for z in (x if isinstance(x,list) else [x]):
  if z.get('@type')=='FAQPage':n+=len(z['mainEntity'])
assert n==6,n
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'priorArticleInputsUnchanged':len(old)-len(changed),'previouslyAuthorizedMetadataOnlyChanges':changed,'finalBodyUnchanged':True,'imagesUnchanged':len(f['images']),'liveFaqEntities':n}
(r/'final-integrity.json').write_text(json.dumps(out,indent=2));print(out)
