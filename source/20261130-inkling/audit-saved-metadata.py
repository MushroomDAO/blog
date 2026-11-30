from pathlib import Path
import hashlib,json,re
p=Path(__file__).parent/'research';rows=[]
for f in sorted(p.glob('sc_*-api.json')):
 branch=f.name[:-9];a=json.loads(f.read_text());raw=(p/(branch+'-config.json')).read_bytes();c=json.loads(raw)
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==next(x['blobId']for x in a['siblings']if x['rfilename']=='config.json')
 t=c['text_config'];q=c['quantization_config'];loop=t['loop_config'];assert t['num_hidden_layers']==24 and (loop['core_start'],loop['core_end'],loop['num_passes'])==(6,18,3)
 assert q['quant_method']=='exl3'and 'vision_config'in c and'mtp_config'in c
 files=[x for x in a['siblings']if re.fullmatch(r'model(?:-\d+-of-\d+)?\.safetensors',x['rfilename'])];assert files
 rows.append({'branch':branch,'revision':a['sha'],'weightBytes':sum(x['size']for x in files),'shards':len(files)})
assert len(rows)==6
print(json.dumps({'scope':'offlineauditofsavedpublicmetadata, notinference','rows':rows},indent=2))
