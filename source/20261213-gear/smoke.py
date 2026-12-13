from pathlib import Path
import sys,subprocess,json,datetime,tempfile
p=Path(sys.argv[1]);out=Path(__file__).parent
helper=p/'examples/automationbench-marketing/harness/workflows/structured-cli-requests/request.py'
def run(spec):
 r=subprocess.run([sys.executable,str(helper),'-'],input=json.dumps(spec,ensure_ascii=False),capture_output=True,text=True,timeout=15)
 return {'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
text='中文正文，包含 "双引号"、\'单引号\' 与换行\nsecond line'
spec={'command':[sys.executable,'-c','import sys; print(sys.argv[1])'],'arguments':{'body':text,'nested':{'title':'测试','items':[1,2]}},'json_fields':['nested']}
a=run(spec);assert a['exitCode']==0;v=json.loads(a['stdout']);assert v['body']==text and json.loads(v['nested'])==spec['arguments']['nested']
b=run({**spec,'json_fields':['missing']});assert b['exitCode']==2 and not b['stdout']
c=run({**spec,'base64url_fields':[['body']],'encoder_command':[sys.executable,'-c','print("d3Jvbmc")']});assert c['exitCode']==2 and not c['stdout'] and 'changed the plaintext' in c['stderr']
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':{'unicodeNestedJsonRoundTrip':a,'missingFieldRejected':b,'wrongEncoderRejected':c},'scope':'Actual local request helper subprocesses using owned Python echo/encoder; no business API, model, Hitch or Docker evaluation.'};(out/'smoke-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2));print(json.dumps(x,ensure_ascii=False))
