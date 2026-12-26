from pathlib import Path
import importlib.util,json,numpy as np
import mlx.core as mx
p=Path(__file__).parent/'research/packed/puli_mlx.py';spec=importlib.util.spec_from_file_location('puli_synthetic',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rng=np.random.default_rng(2026);M,K=16,512;codes=rng.integers(0,3,size=(M,K),dtype=np.uint8);flat=codes.flatten();padded=np.pad(flat,(0,(-flat.size)%5),constant_values=1);q=(padded.reshape(-1,5).astype(np.uint16)*(3**np.arange(5,dtype=np.uint16))).sum(-1).astype(np.uint8)
a=m.Tern(mx.array(q),mx.full((M,K//128),128,dtype=mx.uint8),mx.zeros((M,K//64),dtype=mx.uint8),mx.ones((M,),dtype=mx.float32),mx.ones((K,),dtype=mx.float32))
def hadamard(x):
 y=x.astype(np.float32).copy();h=1
 while h<K:
  z=y.reshape(*y.shape[:-1],-1,2*h);left=z[...,:h].copy();right=z[...,h:].copy();z[...,:h]=left+right;z[...,h:]=left-right;h*=2
 return y*np.float32(K**-.5)
checks=[];maxErrors={}
for W in [1,8,9]:
 x=rng.standard_normal((1,W,K)).astype(np.float32);actual=np.array(a(mx.array(x)));rot=hadamard(x).astype(np.float16).astype(np.float32);reference=rot@((codes.astype(np.float32)-1)*np.float32(np.float16(.62))).T
 np.testing.assert_allclose(actual,reference,rtol=.01,atol=.08);checks.append('synthetic ternary projection W='+str(W));maxErrors[str(W)]=float(np.max(np.abs(actual-reference)))
out={'passed':len(checks),'checks':checks,'matrixShape':[M,K],'maxAbsoluteErrors':maxErrors,'rtol':.01,'atol':.08,'scope':'Unmodified official MLX code, generated ternary matrix and independent NumPy Hadamard/dense reference. Exercises Metal packed W1/W8 and expanded W9 paths only; no checkpoint weights, full model inference, throughput or memory benchmark.'};Path(__file__).with_name('kernel-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
