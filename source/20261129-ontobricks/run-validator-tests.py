"""Run original pure-validator tests without loading Databricks application wiring."""
from pathlib import Path
import sys,types,json,hashlib,subprocess
root=Path('/tmp/ontobricks-research-20261129');sys.path.insert(0,str(root/'src'))
# Only bypass eager package initializers; validator, rdflib and errors remain original.
for name in ['back','back.core','back.core.w3c','back.core.w3c.sparql']:
 module=types.ModuleType(name);module.__path__=[str(root/'src'/name.replace('.','/'))];sys.modules[name]=module
import pytest
out=Path(__file__).parent
code=pytest.main(['-q','-p','no:cacheprovider','--noconftest','-c','/dev/null','--rootdir='+str(out.resolve()),str(root/'tests/units/graphdb/test_v090_graph_access_sparql_validator.py')])
(out/'validator-scope.json').write_text(json.dumps({'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'exitCode':int(code),'scope':'Original SPARQL capability-validator tests; synthetic queries; no Databricks/SQLWarehouse/backend/LLM/MCP or performance test','bootstrap':'Namespace packages bypass eager application initializers only; original validator, errors and rdflib parser unmodified','sourceSha256':hashlib.sha256((root/'src/back/core/w3c/sparql/SparqlCapabilityValidator.py').read_bytes()).hexdigest()},indent=2))
raise SystemExit(code)
