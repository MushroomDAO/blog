from html.parser import HTMLParser
from pathlib import Path
import re,json,hashlib,sys
class Canonical(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.tokens=[];self.images=[]
 def handle_starttag(self,t,attrs):
  if t=='a':return
  a=dict(attrs)
  if t=='img':
   url=a.pop('data-src',None) or a.pop('src',None)
   self.images.append({'url':url,'alt':a.get('alt','')})
   assert url and 'mmbiz.qpic.cn/' in url
   a['src']=re.sub(r'/[0-9]+\?', '/SIZE?',url.replace('http://','https://',1))
  self.tokens.append(['start',t,sorted(a.items())])
 def handle_startendtag(self,t,a):self.handle_starttag(t,a)
 def handle_endtag(self,t):
  if t not in ['a','img','br','hr','input','meta','link']:self.tokens.append(['end',t])
 def handle_data(self,d):
  self.tokens.append(['text',d])
r=Path(sys.argv[2]);slug=sys.argv[1]
local=Path('pipeline/m2/output',slug+'.html');local=local if local.exists() else r/'wechat-local-body.html'
a=Canonical();a.feed(local.read_text());b=Canonical();b.feed((r/'wechat-remote-body.html').read_text())
def merge(tokens):
 out=[]
 for t in tokens:
  if t[0]=='text' and out and out[-1][0]=='text':out[-1][1]+=t[1]
  else:out.append(t.copy())
 return [[t[0],re.sub(r'\s+',' ',t[1]).strip()] if t[0]=='text' else t for t in out if t[0]!='text' or t[1].strip()]
a.tokens=merge(a.tokens);b.tokens=merge(b.tokens)
assert a.tokens==b.tokens,'Unexpected server transformation outside link unwrapping/entities/responsive image URLs'
x={'canonicalContentEqual':True,'normalization':'HTML entity decoding, anchor unwrapping, img src/data-src with http/https and WeChat size0/640, void-tag spelling and whitespace','localCanonicalSha256':hashlib.sha256(json.dumps(a.tokens,ensure_ascii=False).encode()).hexdigest(),'remoteCanonicalSha256':hashlib.sha256(json.dumps(b.tokens,ensure_ascii=False).encode()).hexdigest(),'images':b.images}
(r/'wechat-body-comparison.json').write_text(json.dumps(x,ensure_ascii=False,indent=2));print(json.dumps(x,ensure_ascii=False))
