from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='avartha-ava-voice-agent-engineering-guide';r=Path('source/20261227-avartha-voice-engineering');d=r/'design-kit';d.mkdir(exist_ok=True);images=Path('src/assets/images')
# Original code-native vector diagrams: fixed geometry, no image/model generation.
def figure(n,title,subtitle,items,arrows,notes):
 svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="810" viewBox="0 0 1440 810"><rect width="1440" height="810" fill="#fff"/><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10" fill="none" stroke="#52657b" stroke-width="1.5"/></marker></defs>']
 def text(x,y,t,size=25,color='#1e293b',weight=400):svg.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}">{html.escape(t)}</text>')
 text(70,75,title,38,weight=700);text(70,115,subtitle,22,'#64748b')
 for x,y,w,h,label,small,color in items:
  svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{color}" stroke="#cbd5e1" stroke-width="2"/>');text(x+23,y+45,label,27,weight=700)
  for i,line in enumerate(small.split('|')):text(x+23,y+82+i*30,line,21,'#475569')
 for points,label,x,y,color in arrows:
  svg.append(f'<path d="{points}" stroke="{color}" fill="none" stroke-width="3" marker-end="url(#a)"/>');text(x,y,label,21,color)
 for i,t in enumerate(notes):text(70,710+i*31,t,22,'#475569')
 text(70,785,'Mycelium Protocol | Proposed reference design, not Ava source or measured results',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
 def label(x,y,t,size=25,color='#1e293b',bold=False):
  font='/System/Library/Fonts/Supplemental/Arial Bold.ttf'if bold else'/System/Library/Fonts/Supplemental/Arial.ttf';draw.text((x,y-size),t,font=ImageFont.truetype(font,size),fill=color)
 label(70,75,title,38,bold=True);label(70,115,subtitle,22,'#64748b')
 for x,y,w,h,lab,small,color in items:
  draw.rounded_rectangle((x,y,x+w,y+h),radius=18,fill=color,outline='#cbd5e1',width=2);label(x+23,y+45,lab,27,bold=True)
  for i,line in enumerate(small.split('|')):label(x+23,y+82+i*30,line,21,'#475569')
 for commands,lab,x,y,color in arrows:
  tokens=re.findall(r'[MHV]|-?[0-9]+',commands);pts=[];i=0;cx=cy=0
  while i<len(tokens):
   cmd=tokens[i];i+=1
   if cmd=='M':cx,cy=int(tokens[i]),int(tokens[i+1]);i+=2
   elif cmd=='H':cx=int(tokens[i]);i+=1
   elif cmd=='V':cy=int(tokens[i]);i+=1
   pts.append((cx,cy))
  draw.line(pts,fill=color,width=3);ex,ey=pts[-1];px,py=pts[-2];angle=math.atan2(ey-py,ex-px);tri=[(ex,ey),(ex-13*math.cos(angle-.45),ey-13*math.sin(angle-.45)),(ex-13*math.cos(angle+.45),ey-13*math.sin(angle+.45))];draw.polygon(tri,fill=color);label(x,y,lab,21,color)
 for i,t in enumerate(notes):label(70,710+i*31,t,22,'#475569')
 label(70,785,'Mycelium Protocol | Proposed reference design, not Ava source or measured results',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
figure(1,'Keep the interruption path short','Separate immediate playback control from conversational planning.',[(70,250,280,170,'Input events','Speech start|Transcript revisions','#f1f5f9'),(520,250,330,170,'Coordinator','Choose when to speak|Track current intent','#eff6ff'),(1030,250,330,170,'Playback','Output queue|Played-prefix journal','#f1f5f9'),(520,500,330,145,'Tool workers','Read-only tasks|Versioned results','#fff7ed')],[('M350 330H510','signals',390,310,'#52657b'),('M850 330H1020','approved output',860,310,'#52657b'),('M210 250V175H1195V240','speech-start -> stop / clear pending playback',490,166,'#c2410c'),('M685 420V490','dispatch',705,465,'#52657b'),('M850 565H935V400H860','results',947,520,'#52657b')],['Fast playback stop does not prove that a business operation was cancelled.','Use a separate confirmation and execution journal for external writes.'])
figure(2,'Reject results from an old intent','A branch carries the intent revision it was created from.',[(70,240,340,155,'Intent revision 7','Route A requested|Dispatch quote worker','#eff6ff'),(550,240,340,155,'Intent revision 8','Caller changes airport|Mark old work obsolete','#fff7ed'),(1030,240,340,155,'Worker returns v7','Compare with current v8|Discard stale proposal','#fef2f2'),(550,500,340,135,'Fresh plan v8','Collect current quotes|Ask for exact confirmation','#f0fdf4')],[('M410 305H540','change',430,284,'#52657b'),('M890 305H1020','late result',905,284,'#52657b'),('M720 395V490','fresh reads',745,455,'#52657b')],['Changing intent invalidates old plans; it does not rewind completed external writes.','Confirm plan ID, price/version and intent revision immediately before a write.'])
figure(3,'From reading to an implementable design','Deliver contracts and review artifacts before choosing model infrastructure.',[(65,250,295,185,'1. Event contract','IDs + time + revision|Explicit ordering rules|No model dependency','#f1f5f9'),(405,250,295,185,'2. Session state','Played vs generated|Worker lifecycle|Stale-result rejection','#eff6ff'),(745,250,295,185,'3. Action gate','Exact plan confirmation|Single-use intent token|Idempotency + journal','#fff7ed'),(1085,250,290,185,'4. Operations','Disconnect behavior|Resource quotas|Timestamp definitions','#f0fdf4')],[('M360 345H395','',0,0,'#52657b'),('M700 345H735','',0,0,'#52657b'),('M1040 345H1075','',0,0,'#52657b')],['The accompanying design kit contains schemas, example traces and decision tables.','It contains no model, provider client, runtime, benchmark or automatic execution.'])
# Adopt real source artwork, resized using deterministic image processing only.
cover=Path('/tmp/mycelium-avartha/avartha-cover.webp');media=Path('/Users/jason/.heinu1-bot/media/avartha-official-swirl.webp');shutil.copy2(cover,media)
hero=images/f'{slug}-banner.jpg';subprocess.run(['magick',str(cover),'-resize','1200x630^','-gravity','center','-extent','1200x630','-strip','-define','jpeg:extent=98KB','-set','comment','banner-creator/adopted src=https://avartha.ai/assets/shared/blog/covers/swirl.webp',str(hero)],check=True)
assert hero.stat().st_size<99000
(d/'README.md').write_text('''# Voice-agent design kit (model-free reference artifacts)

This packet accompanies the Mycelium Protocol Avartha engineering guide. It is our proposed application design, not Avartha/Ava source, an API compatibility claim, a runnable voice bot or deployment proof.

Read events.schema.json -> state-transitions.csv -> example-trace.json -> implementation-review.md. All data is invented to illustrate ordering; timestamps are design examples, not measurements. Nothing contacts a provider or runs a model. No dependency installation is required to read these files. No tests or simulations have been executed.

Source reading: https://avartha.ai/blog/cascaded-approach-to-duplex/
Related public code: https://github.com/pipecat-ai/pipecat ; https://github.com/sierra-research/tau2-bench ; https://github.com/microsoft/sarathi-serve

Our original prose, tables and SVG diagrams are CC BY 4.0, Mycelium Protocol. Upstream sources retain their own licenses. Hosted Avartha, open-weight models and open-source reference projects are separate licensing/delivery boundaries.
''')
(d/'events.schema.json').write_text(json.dumps({'$schema':'https://json-schema.org/draft/2020-12/schema','title':'Proposed session event envelope','type':'object','required':['event_id','session_id','event_type','intent_revision','monotonic_ms','payload'],'additionalProperties':False,'properties':{'event_id':{'type':'string','minLength':1},'session_id':{'type':'string','minLength':1},'event_type':{'enum':['speech_started','asr_partial','asr_final','intent_changed','playback_progress','worker_started','worker_result','plan_presented','action_confirmed','action_committed','disconnected']},'intent_revision':{'type':'integer','minimum':0},'monotonic_ms':{'type':'number','minimum':0},'worker_id':{'type':'string'},'payload':{'type':'object','description':'Application-specific payload needs its own schema. This envelope alone does not validate action permission or payload semantics.'}}},indent=2))
(d/'state-transitions.csv').write_text('event,guard,state_update,allowed_effect\nspeech_started,session active,stop playback and preserve acknowledged prefix,clear queued output and request task cancellation\nintent_changed,accepted semantic change,increment intent_revision and invalidate old plans,no external write\nworker_result,result revision equals active revision,store current evidence,propose plan only\nworker_result,result revision differs,record discarded result,no speech or external write from stale result\naction_confirmed,exact plan plus active revision plus fresh quote plus unused token,consume confirmation token,issue idempotent write\naction_committed,verified downstream receipt,record operation result,report receipt without inventing rollback\ndisconnected,any nonterminal session,stop playback and reconcile pending operations,no new unconfirmed write\n')
rows=[('e1','intent_changed',7,{'airport':'JFK'}),('e2','worker_started',7,{'worker_id':'quote-7','mode':'read-only'}),('e3','speech_started',7,{'effect':'stop playback only'}),('e4','intent_changed',8,{'airport':'EWR'}),('e5','worker_result',7,{'worker_id':'quote-7','decision':'discard-stale'}),('e6','plan_presented',8,{'plan_id':'p8','quote_version':'q8','operation_id':'op8'}),('e7','action_confirmed',8,{'plan_id':'p8','quote_version':'q8','operation_id':'op8','confirmation_token':'fictional-single-use-token'})]
(d/'example-trace.json').write_text(json.dumps({'notice':'Illustrative authored events only; not executed or measured. No real airport API or model is called.','events':[{'event_id':a,'session_id':'fictional-session','event_type':b,'intent_revision':c,'monotonic_ms':i*100,'payload':v}for i,(a,b,c,v)in enumerate(rows)]},indent=2))
(d/'implementation-review.md').write_text('''# Decisions the implementation must make

- Session owner serializes accepted semantic intent changes. ASR partial revisions do not automatically become confirmed intent changes.
- Playback journal stores text-generation progress separately from client-acknowledged playback progress; missing acknowledgements remain uncertain. Do not assume a generated sentence was heard.
- Read-only worker tasks carry immutable snapshots and current intent revision. Limit branch count, lifetime, queue depth and retry budget per session.
- Copying text or a Python dict is not an inference-cache fork. Same-model prefix reuse requires an explicitly supported serving API and compatible tokenizer/config/adapter context; do not assume caches transfer across models.
- Mutations require the exact plan ID, intent revision, quote version/expiry and unused confirmation token. Validate at the serialized commit gate; use a stable operation ID for downstream idempotency and reconcile unknown outcomes before retry.
- Cancellation stops future work where possible. It cannot guarantee reversal of an accepted business mutation. Record downstream receipts and define compensation/manual handling separately.
- Record input-stop, transcript-final, dispatch, model-first-token, first-played-audio and playback-stop as distinct clock events. Frontend and server clocks require explicit correlation.
- Define admission and resource budgets before speculative work. Document TTLs and whether stalled sessions retain resources. No numerical SLO is claimed by this packet.

These are implementation review requirements, not assertions that Ava or any reference framework enforces them. No model execution, provider probe or performance experiment accompanies this packet.
''')
zipout=Path('public/downloads')/(slug+'-design-kit.zip');zipout.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(zipout,'w',zipfile.ZIP_DEFLATED)as z:
 for f in sorted(d.iterdir()):z.write(f,arcname='voice-agent-design-kit/'+f.name)
(r/'design-kit-manifest.json').write_text(json.dumps({'url':'https://blog.mushroom.cv/downloads/'+zipout.name,'sha256':hashlib.sha256(zipout.read_bytes()).hexdigest(),'bytes':zipout.stat().st_size,'files':[{ 'path':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}for f in sorted(d.iterdir())],'modelCalls':0,'runtimeExecution':False},indent=2))
print('Created deterministic diagrams and static design packet:',zipout,zipout.stat().st_size)
