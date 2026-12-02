from pathlib import Path
import ctypes as c,json,re,subprocess,tempfile,datetime
r=Path(__file__).resolve().parent;u=r/'upstream';build=Path(tempfile.mkdtemp(prefix='sms-pdu-host-'))
# Extract the only external utility verbatim. The full PDU implementation and headers remain unchanged.
util=(u/'idf/components/core/src/util.c').read_text();fn=re.search(r'int util_hex_val\(char c\)\n\{.*?\n\}',util,re.S)[0];(build/'hex.c').write_text(fn+'\n')
cmd=['cc','-shared','-fPIC','-O2','-Wall','-Wextra','-I'+str(u/'idf/components/modem/include'),'-I'+str(u/'idf/components/core/include'),str(u/'idf/components/modem/src/pdu.c'),str(build/'hex.c'),'-o',str(build/'pdu.dylib')];subprocess.run(cmd,check=True)
lib=c.CDLL(str(build/'pdu.dylib'))
class SMS(c.Structure):_fields_=[('sender',c.c_char*40),('timestamp',c.c_char*32),('text',c.c_char*1024),('dcs',c.c_int),('ref',c.c_int),('part',c.c_int),('total',c.c_int)]
f=lib.pdu_decode_deliver;f.argtypes=[c.c_char_p,c.POINTER(SMS)];f.restype=c.c_bool
# Independent SMS-DELIVER fixtures: synthetic sender +1234567890; date26/12/02 12:34:56.
def pdu(dcs,udl,ud,first='00'):return '00'+first+'0A912143658709'+'00'+dcs+'62212021436500'+udl+ud
cases=[('gsm7 hello',pdu('00','05','E8329BFD06'),'hello',None),('ucs2 Chinese',pdu('08','04','4F60597D'),'你好',None),('8bit concat header',pdu('08','0A','0500037A02014F60597D','40'),'你好',(122,1,2)),('16bit concat header',pdu('08','0B','060804123402024E16754C','40'),'世界',(4660,2,2)),('empty','',None,None),('invalid hex','XYZ',None,None),('wrong TPDU type',pdu('08','04','4F60597D','01'),None,None),('truncated UCS2',pdu('08','06','4F60597D'),None,None),('8bit data not text',pdu('04','04','4F60597D'),None,None)]
results=[]
for name,raw,expected,concat in cases:
 out=SMS();ok=bool(f(raw.encode(),c.byref(out)));assert ok==(expected is not None),(name,ok)
 if expected is not None:
  assert out.text.decode()==expected,(name,out.text);assert out.sender.decode()=='+1234567890';assert out.timestamp.decode()=='26/12/02 12:34:56'
  if concat:assert(out.ref,out.part,out.total)==concat
 results.append({'name':name,'passed':True})
report={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'passed','cases':results,'method':'host shared library, original full pdu.c and headers, verbatim util_hex_val; independently constructed synthetic SMS-DELIVER fixtures','scope':'No ESP-IDF firmware build, radio/SIM/eSIM/assembler/HTTP delivery/reliability test','compileCommand':cmd};(r/'host-pdu-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
