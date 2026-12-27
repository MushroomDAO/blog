from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='agent-wechat-shared-backend-interface-review';r=Path('source/20261227-agent-wechat-overview');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Proposed reference design, not Agent WeChat source or measured results',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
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
 label(70,785,'Mycelium Protocol | Proposed reference design, not Agent WeChat source or measured results',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
figure(1,'Four interfaces, one application state','Conceptual product view based on the README; not a wire-protocol diagram.',[(60,215,280,145,'Desktop','Human review|Account context','#eff6ff'),(400,215,280,145,'CLI','Structured output|Script integration','#f1f5f9'),(740,215,280,145,'HTTP / WS','Requests + events|App integration','#f1f5f9'),(1080,215,290,145,'Agent plugin','Context + proposals|Permission checks','#fff7ed'),(440,490,570,145,'Shared backend','State, jobs, events and access decisions','#f0fdf4')],[('M200 360V435H540V480','',0,0,'#52657b'),('M540 360V480','',0,0,'#52657b'),('M880 360V480','',0,0,'#52657b'),('M1225 360V435H930V480','',0,0,'#52657b')],['A shared backend can reduce duplicated state and behavior across interfaces.','It also concentrates responsibility for permissions, outages and recovery.'])
figure(2,'A reply proposal is a separate stage','Our reference application workflow; not a verified project guarantee.',[(65,250,295,185,'Observe','Allowed conversations|Minimum necessary text|No automatic send','#f1f5f9'),(405,250,295,185,'Propose','Draft a reply|Show target + account|Keep context version','#eff6ff'),(745,250,295,185,'Review','Check exact content|Confirm destination|Apply access rules','#fff7ed'),(1085,250,290,185,'Record outcome','Stable operation ID|Delivery receipt|Unknown stays unknown','#f0fdf4')],[('M360 345H395','',0,0,'#52657b'),('M700 345H735','',0,0,'#52657b'),('M1040 345H1075','',0,0,'#52657b')],['Reading permission does not imply permission to send or change account state.','The backend should apply the same authorization rules to every interface.'])
figure(3,'Reconnect with an event journal','Reference recovery responsibilities for an application integration.',[(70,250,330,170,'Before disconnect','Remember event cursor|Record pending operation','#f1f5f9'),(550,250,330,170,'After reconnect','Detect event gaps|Reconcile current state','#eff6ff'),(1030,250,330,170,'Resume carefully','Deduplicate events|Check unknown outcomes','#f0fdf4')],[('M400 330H540','disconnect',410,305,'#52657b'),('M880 330H1020','reconcile',910,305,'#52657b')],['An event stream alone does not establish delivery, retention or replay guarantees.','Define recovery semantics explicitly instead of assuming an always-on connection.'])
print('Three code-native product diagrams created; no models used.')
