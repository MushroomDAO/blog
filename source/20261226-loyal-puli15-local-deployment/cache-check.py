from pathlib import Path
import json
import mlx.core as mx
from mlx_lm.models.cache import KVCache,RotatingKVCache
checks=[]
for local,cache in[(False,KVCache()),(True,RotatingKVCache(2048))]:
 for n in[9,1]:
  mask=None
  if n>1:mask=cache.make_mask(n,window_size=2048,return_array=True)if local else cache.make_mask(n,return_array=False,window_size=None)
  k,v=cache.update_and_fetch(mx.zeros((1,2,n,128),mx.float16),mx.zeros((1,2,n,128),mx.float16));y=mx.fast.scaled_dot_product_attention(mx.ones((1,32,n,128),mx.float16),k,v,scale=128**-.5,mask=mask);mx.eval(y);assert y.shape==(1,32,n,128)
 assert cache.offset==10;checks.append('sliding cache+GQA prefill/decode'if local else'full cache+GQA prefill/decode')
x={'passed':2,'checks':checks,'scope':'Synthetic FP16 zero K/V and small GQA, same runtime cache/mask/attention interfaces as official runner. No checkpoint/model inference or capacity benchmark.'};Path('/tmp/mycelium-puli15/cache-result.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x))
