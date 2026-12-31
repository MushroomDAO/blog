from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='interax-realtime-interaction-guide';r=Path('source/20261231-interax');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Static engineering diagrams; not project renders, tests or measured results',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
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
 label(70,785,'Mycelium Protocol | Static engineering diagrams; not project renders, tests or measured results',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
figure(1,'One task, two ways to steer it','Interax architecture, simplified from the Open Interaction Lab article',[(70,161,360,163,'Interax Voice','Speech and turn taking|Spoken progress reports','#e2edff'),(70,413,360,163,'Application UI','Clicks and edits|Live pages and files','#dbf4eb'),(535,256,365,213,'BackendInterface','Actions and updates|Shared task access|A2A connection','#ffecd1'),(1000,256,365,213,'Interax Work','Plan and run tasks|Track page versions|Publish artifacts','#eee7ff')],[('M430 242 H485 V318 H535','',0,0,'#365f75'),('M430 494 H485 V401 H535','',0,0,'#365f75'),('M900 365 H1000','',0,0,'#365f75')],['Arrows show requests. Updates flow back to the UI and Voice independently.','Captions and settings travel separately between Voice and the UI.'])
figure(2,'A question in the middle of a lesson','Illustrative application state for a fractions lesson',[(60,212,415,244,'1   Explain','Slide 3: equal parts|Highlight: second diagram|Next slide in preparation','#ffecd1'),(514,212,415,244,'2   Take a question','Pause narration|Keep the current diagram|Answer about equal sizes','#dbf4eb'),(968,212,415,244,'3   Resume','Return to slide 3|Restore the highlight|Continue the explanation','#e2edff')],[],['The application owns the lesson sequence. A finished background slide need not become the current slide.'])
figure(3,'What is saved after a conversation?','Defaults in the generated Interax configuration, not a claim about the hosted demo',[(60,211,410,237,'Audio recordings','Enabled by default|31-day retention|--no-recording','#ffecd1'),(515,211,410,237,'Memory','Enabled by default|Separate option|--no-memory','#dbf4eb'),(970,211,410,237,'Conversation history','Separate storage|data/conversations|Review retention policy','#e2edff')],[],['A localhost address only describes the listener. Check where speech and dialogue requests are processed.'])
