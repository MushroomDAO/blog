"""Execute only inspected preprocessing and parsing expressions, never model imports."""
from pathlib import Path
import ast,json,re,sys,math,datetime
from xml.etree import ElementTree as ET
from PIL import Image,ImageOps
j=Path(sys.argv[1]);repo=j/'repo';out=Path(__file__).parent;checks=[]
def record(name):checks.append(name)
for file in ['infer_hf.py','infer_vllm.py']:
 tree=ast.parse((repo/file).read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='flatten_alpha');ns={'Image':Image,'ImageOps':ImageOps};exec(compile(ast.Module(body=[fn],type_ignores=[]),file,'exec'),ns);flatten=ns['flatten_alpha']
 cases=[('rgb',Image.new('RGB',(20,10),'red'),(255,0,0)),('rgba-transparent',Image.new('RGBA',(20,10),(0,0,0,0)),(255,255,255)),('rgba-half',Image.new('RGBA',(20,10),(0,0,0,128)),(127,127,127)),('la-transparent',Image.new('LA',(20,10),(0,0)),(255,255,255)),('cmyk',Image.new('CMYK',(20,10),(0,0,0,0)),(255,255,255))]
 pal=Image.new('P',(20,10),0);pal.putpalette([10,20,30]+[0]*765);pal.info['transparency']=0;cases.append(('palette-transparent',pal,(255,255,255)))
 for name,img,want in cases:
  got=flatten(img);assert got.mode=='RGB'and got.getpixel((0,0))==want,(file,name,got.getpixel((0,0)));record(file+':'+name)
 call=next(n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='ImageOps'and n.func.attr=='pad');expr=compile(ast.Expression(call),file,'eval')
 image_cases=[('landscape',Image.new('RGB',(400,200),'red'),(0,0),(127,127,127),(1024,1024),(255,0,0)),('portrait',Image.new('RGB',(200,400),'blue'),(0,0),(127,127,127),(1024,1024),(0,0,255)),('transparent',Image.new('RGBA',(400,200),(0,0,0,0)),(0,0),(127,127,127),(1024,1024),(255,255,255))]
 orient=Image.new('RGB',(400,200),'red');exif=orient.getexif();exif[274]=6;orient.info['exif']=exif.tobytes();image_cases.append(('exif-rotation',orient,(100,1024),(127,127,127),(1024,100),(255,0,0)))
 for name,img,p,w,q,v in image_cases:
  ns['image']=img;got=eval(expr,ns);assert got.size==(2048,2048)and got.getpixel(p)==w and got.getpixel(q)==v,(file,name);record(file+':pad-'+name)
svg=Path('/Users/jason/.heinu1-bot/media/unlimited-svg-city-output.svg').read_text();root=ET.fromstring(svg);nested=sum(1 for n in root.iter()if n.tag.rsplit('}',1)[-1]=='svg');assert nested>=2;record('official-gallery-svg-is-valid-with-nested-svg')
for file in ['infer_hf.py','infer_vllm.py']:
 tree=ast.parse((repo/file).read_text());call=next(n for n in ast.walk(tree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='search');pattern=ast.literal_eval(call.args[0]);fragment=re.search(pattern,svg,re.DOTALL).group()
 try:ET.fromstring(fragment)
 except ET.ParseError:record(file+':non-greedy-extraction-truncates-valid-nested-svg')
 else:raise AssertionError('Expected nested SVG truncation was not reproduced')
model=json.loads((j/'hf-api.json').read_text());index=json.loads((j/'hf-weight-index.json').read_text());params=model['safetensors']['total'];assert params*2==index['metadata']['total_size'];record('bf16-parameter-payload-matches-index')
tree=ast.parse((j/'modeling_unlimitedsvg.py').read_text());assignment=next(n for n in ast.walk(tree)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='tokenized_image'for t in n.targets)and 'num_queries_base'not in ast.unparse(n));augment=next(n for n in ast.walk(tree)if isinstance(n,ast.AugAssign)and isinstance(n.target,ast.Name)and n.target.id=='tokenized_image');ns={'num_queries':32,'image_token_id':128815};exec(compile(ast.Module(body=[assignment,augment],type_ignores=[]),'token-placeholders','exec'),ns);assert len(ns['tokenized_image'])==1057;record('2048-global-placeholder-count-includes-row-markers')
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checksPassed':len(checks),'checks':checks,'totalParametersFromHFMetadata':params,'bf16TensorPayloadBytes':index['metadata']['total_size'],'tensorIndexKeys':len(index['weight_map']),'visionGrid':1024,'imagePlaceholderSlots':1057,'officialCityNestedSvgElements':nested,'limitations':['No model weights downloaded or loaded','No CUDA/MPS inference, generation quality, timing or peak-memory test','AST-only preprocessing and XML extraction; no full inference entrypoint or remote code imports executed','Expected nested-SVG extraction failures are format counterexamples, not model-output quality findings']};(out/'offline-checks.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x))
