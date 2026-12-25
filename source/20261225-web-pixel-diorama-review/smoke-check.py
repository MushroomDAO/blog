from pathlib import Path
import tempfile,subprocess,socket,time,urllib.request,urllib.error,json,ast,hashlib
root=Path(__file__).parent; checks=[]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
opener=urllib.request.build_opener(NoRedirect)
with tempfile.TemporaryDirectory(prefix='pixel-diorama-smoke-')as td:
 t=Path(td);hub=t/'gallery-hub';hub.mkdir();original=root/'research/templates/gallery-hub/server.mjs';(hub/'server.mjs').write_bytes(original.read_bytes());(hub/'index.html').write_text('<main>Synthetic hub</main>');scene=t/'mech-revival-pixel-diorama/dist';scene.mkdir(parents=True);(scene/'index.html').write_text('<canvas>Synthetic scene</canvas>');(scene/'data.bin').write_bytes(bytes(range(256)));(scene/'app.js').write_text('export const fixture = 1;')
 with socket.socket()as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 import os
 proc=subprocess.Popen(['node',str(hub/'server.mjs')],env={**os.environ,'PORT':str(port)},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 def get(route):
  try:r=opener.open('http://127.0.0.1:'+str(port)+route,timeout=5)
  except urllib.error.HTTPError as e:r=e
  return r.code,dict(r.headers),r.read()
 try:
  for _ in range(60):
   try:get('/');break
   except urllib.error.URLError:time.sleep(.05)
  st,h,b=get('/');assert st==200 and b==b'<main>Synthetic hub</main>';checks.append('hub synthetic HTML served')
  st,h,b=get('/scenes/mech-revival-pixel-diorama?style=fixture');assert st==302 and h['Location']=='/scenes/mech-revival-pixel-diorama/?style=fixture';checks.append('bare scene redirect preserves query')
  st,h,b=get('/scenes/mech-revival-pixel-diorama/');assert st==200 and b==b'<canvas>Synthetic scene</canvas>';checks.append('scene directory index served')
  st,h,b=get('/scenes/mech-revival-pixel-diorama/data.bin');assert st==200 and b==bytes(range(256)) and h['Cache-Control']=='public, max-age=3600'and h['Content-Length']=='256';checks.append('binary stream bytes and cache headers')
  st,h,b=get('/scenes/mech-revival-pixel-diorama/app.js');assert st==200 and h['Content-Type'].startswith('application/javascript')and h['Cache-Control']=='no-cache';checks.append('JavaScript MIME and no-cache')
  assert get('/scenes/not-a-listed-scene/')[0]==404;checks.append('unlisted scene 404')
  assert get('/scenes/mech-revival-pixel-diorama/missing.png')[0]==404;checks.append('missing asset 404')
 finally:
  proc.terminate();proc.wait(timeout=5)
for q in sorted((root/'research/scripts').glob('*.py')):ast.parse(q.read_text());checks.append('AST parse '+q.name)
x={'passed':len(checks),'checks':checks,'unmodifiedServerSha256':hashlib.sha256(original.read_bytes()).hexdigest(),'scope':'Unmodified Node server with temporary synthetic HTML/JS/binary files and 2 Python AST parses. No real gallery, Chrome, browser/WebGL, shader/GPU/FPS/VRAM, Blender bake, 3DGS generator, audio or recording execution.'};(root/'smoke-result.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x))
