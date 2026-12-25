from pathlib import Path
from tempfile import TemporaryDirectory
import json,importlib.metadata,platform
import numpy as np
from orion_ann import Index
rng=np.random.default_rng(42);base=rng.standard_normal((1024,64),dtype=np.float32);warmup=rng.standard_normal((32,64),dtype=np.float32);queries=base[[42,73,500,901]];external=np.arange(10000,11024,dtype=np.uint64);checks=[]
with TemporaryDirectory(prefix='orion-ann-smoke-')as td:
 root=Path(td);idx=Index.from_array(base,metric='cosine',external_ids=external,cache_dir=root/'work',threads=2)
 try:idx.search(queries,k=10,search_list_size=100)
 except Exception as e:
  assert 'calibrat'in str(e).lower()or'invalid_state'in str(e).lower(),str(e);checks.append('uncalibrated k rejected with state/calibration error')
 else:raise AssertionError('Expected missing-k calibration error')
 idx.calibrate(warmup,k=10);assert 10 in idx.calibrated_ks;checks.append('k10 calibration exposed')
 before=idx.search(queries,k=10,search_list_size=100,scores=True);assert len(before.counts)==4 and all(0<int(n)<=10 for n in before.counts);checks.append('four query batches return valid counts')
 for i,n in enumerate(before.counts):
  n=int(n);rows=before.ids[i,:n];keys=before.external_ids[i,:n];np.testing.assert_array_equal(keys,external[rows])
  assert [42,73,500,901][i] in rows
  exact=(base[rows]@queries[i])/(np.linalg.norm(base[rows],axis=1)*np.linalg.norm(queries[i]));np.testing.assert_allclose(before.scores[i,:n],exact,rtol=2e-4,atol=2e-4)
 checks.extend(['self vectors retrieved in four synthetic queries','external IDs map to returned internal rows','returned cosine scores match NumPy exact scoring'])
 snap=idx.save(root/'snapshot');restored=Index.open(snap,base=base,threads=2);assert 10 in restored.calibrated_ks;after=restored.search(queries,k=10,search_list_size=100,scores=True)
 np.testing.assert_array_equal(before.counts,after.counts)
 for i,n in enumerate(after.counts):
  n=int(n);np.testing.assert_array_equal(before.ids[i,:n],after.ids[i,:n]);np.testing.assert_allclose(before.scores[i,:n],after.scores[i,:n],rtol=1e-6,atol=1e-6)
 checks.append('snapshot restores calibrated k and identical tested results')
try:restored.search(queries[0],k=10,search_list_size=100)
except Exception as e:
 assert '2'in str(e)or'dim'in str(e).lower()or'shape'in str(e).lower(),str(e);checks.append('one-dimensional query shape rejected')
else:raise AssertionError('Expected 2D shape error')
x={'passed':len(checks),'checks':checks,'python':platform.python_version(),'platform':platform.platform(),'orionAnnVersion':importlib.metadata.version('orion-ann'),'numpyVersion':np.__version__,'baseShape':[1024,64],'warmupShape':[32,64],'queryCount':4,'threads':2,'k':10,'L':100,'scope':'Official PyPI0.1.0 wheel in isolated venv, synthetic cosine functional/snapshot checks only. No million/billion datasets, QPS/latency/RSS/SIMD benchmark, Rust source build, cross-platform validation or claimed speedup reproduction. Reviewed source pinned separately, binary not asserted bit-identical to current commit.'};Path(__file__).with_name('smoke-result.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x))
