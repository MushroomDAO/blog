from pathlib import Path
import json,io,contextlib,platform
import numpy as np
r=Path(__file__).parent;blocks=json.loads((r/'research/selected-blocks.json').read_text());lookup={(b['chapter'],b['block']):b['code']for b in blocks};ns={};cases=[]
def execute(ch,ids,extra=None):
 d={'np':np};d.update(extra or {})
 with contextlib.redirect_stdout(io.StringIO()):
  for i in ids:exec(compile(lookup[ch,i],f'upstream-ch{ch}-block{i}','exec'),d)
 return d
x=execute(2,[0]);error=abs(x['central_diff'](x['sigmoid'],1.,1e-3)-x['exact']);assert error<1e-7;cases.append({'case':'sigmoid central finite difference','absoluteError':float(error)})
x=execute(2,[1]);error=float(np.max(np.abs(x['grad_g'](x['x'])-x['numerical_grad'](x['g'],x['x']))));assert error<1e-8;cases.append({'case':'two-variable gradient','maxAbsoluteError':error})
x=execute(2,[2,3]);z,k=x['gradient_descent'](x['grad'],[0.],lr=.25);assert np.allclose(z,[3.],atol=1e-6)and k==23;cases.append({'case':'quadratic gradient descent','x':z.tolist(),'steps':k})
x=execute(4,[0,1]);error=float(np.max(np.abs(x['A']@x['V']-x['V']*x['eigvals'])));assert error<1e-12;cases.append({'case':'symmetric eigenpair residual','maxAbsoluteError':error})
x=execute(4,[5]);error=float(np.max(np.abs(x['U']@np.diag(x['S'])@x['Vt']-x['A'])));assert error<1e-12;cases.append({'case':'SVD reconstruction','maxAbsoluteError':error})
x=execute(4,[9]);fixture=np.array([[1.,2.],[2.,4.],[3.,6.],[4.,8.]]);mu,W,var=x['pca'](fixture,1);back=(fixture-mu)@W@W.T+mu;error=float(np.max(np.abs(back-fixture)));assert error<1e-12 and np.isclose(var[1],0.,atol=1e-12);cases.append({'case':'source PCA function on our rank-one fixture','maxReconstructionError':error,'variance':var.tolist(),'fixtureScope':'Our deterministic data, not author digits example'})
x=execute(7,[0]);bits=float(-np.sum(x['p']*np.log2(x['p'])));assert bits==1.75;cases.append({'case':'discrete entropy','bits':bits})
# The source PyTorch listing expects Z/y from its previous SciPy listing.
# Supply our tiny fixture; validate the source's self-contained autograd example.
x=execute(7,[8],{'Z':np.array([[2.,1.,.5,-1.]]),'y':np.array([0])});torch=x['torch'];z=x['z'];expected=torch.softmax(z.detach(),dim=0)-torch.tensor([1.,0.,0.,0.]);error=float(torch.max(torch.abs(z.grad-expected)));assert error<1e-6;cases.append({'case':'source PyTorch cross-entropy backward','maxGradientError':error,'fixtureScope':'Our batch fixture; source single-example logits unchanged'})
out={'python':platform.python_version(),'numpy':np.__version__,'torch':torch.__version__,'device':'CPU','casesPassed':len(cases),'cases':cases,'scope':'Eight selected numerical checks; no full textbook proof audit, no SciPy/sklearn examples, no LaTeX/PDF rebuild, no model training or performance benchmark'};(r/'runtime-result.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
