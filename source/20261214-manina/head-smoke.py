from pathlib import Path
import ast,sys,json,hashlib,math,datetime
import torch
from safetensors.torch import load_file
p=Path(sys.argv[1]);out=Path(__file__).parent
# Execute only the inspected mathematical head/resize definitions; no backbone loader or network entrypoint.
tree=ast.parse((p/'manina_hd.py').read_text());wanted={'_resize_budget','_fourier_2d','ManinaLocatorHead'};nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in wanted];assert len(nodes)==3
ns={'torch':torch,'nn':torch.nn,'math':math,'Tuple':tuple,'DECODE_MODES':{'bm_kl':'support_kl','bm_kl_iou':'support_kl_iou','stock':'argmax'}};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p/'manina_hd.py'),'exec'),ns)
w=p/'locator.safetensors';tree=json.loads((p/'file-tree.json').read_text());meta=next(x for x in tree if x['path']=='locator.safetensors');sha=hashlib.sha256(w.read_bytes()).hexdigest();assert sha==meta['lfs']['oid']
weights=load_file(str(w));sd={k.removeprefix('manina_locator.'):v for k,v in weights.items()};head=ns['ManinaLocatorHead']();head.load_state_dict(sd,strict=True);head.eval();assert all(torch.isfinite(v).all()for v in weights.values())
with torch.no_grad():
 raw=head.decode(torch.zeros(1,2560),torch.zeros(16,2560),4,4,mode='all')
 for mode,d in raw.items():
  assert d['box'].shape==(1,4) and torch.isfinite(d['box']).all() and ((d['box']>=0)&(d['box']<=1)).all()
  assert d['present'].shape==(1,) and d['iou'].shape==(1,)
  assert ((d['present']>=0)&(d['present']<=1)).all() and ((d['iou']>=0)&(d['iou']<=1)).all()
assert set(raw)=={'argmax','support_kl','support_kl_iou'}
cases=[]
for width,height in [(1170,2532),(2360,1640),(1920,1080),(128,128)]:
 w2,h2=ns['_resize_budget'](width,height,1280);assert w2%32==0 and h2%32==0 and w2//32*(h2//32)<=1280;cases.append({'input':[width,height],'resized':[w2,h2],'visualTokens':w2//32*(h2//32)})
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'headBytes':w.stat().st_size,'sha256':sha,'weightTensors':len(weights),'headParameters':sum(v.numel()for v in head.parameters()),'allWeightsFinite':True,'strictStateLoad':True,'decoderModesValidated':list(raw),'resizeCases':cases,'scope':'Actual released small spatial-head weights and inspected head mathematics on CPU with synthetic zero hidden states; no Qwen backbone, screenshot inference, phone operation, API call or model quality/speed benchmark.'};(out/'head-smoke-result.json').write_text(json.dumps(x,indent=2));print(json.dumps(x))
