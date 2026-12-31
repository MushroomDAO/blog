from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='ai-infer-rsi-infrastructure-project-map';r=Path('source/20261231-infermap');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
figure(1,'27 projects across the inference stack','Display labels from tom-zju / awesome-ai-infer-rsi, snapshot 6234118',[(70,160,1300,99,'L3   Service systems    /    4','Queueing, scheduling and deployment simulation','#e2edff'),(70,275,640,115,'L2 A   Existing engines    /    6','Improve the engine already in production','#dbf4eb'),(730,275,640,115,'L2 B   Specialized engines    /    5','Build for a particular model and device','#dbf4eb'),(70,406,1300,105,'L1   Kernels    /    6','Optimize an operation on specific hardware','#ffecd1'),(70,528,1300,109,'Independent evaluation    /    6','Compare kernels, engines or complete services','#eee7ff')],[],['The evaluation group spans the stack. Each entry is counted once.'])
figure(2,'What can a faster kernel buy?','Illustrative latency budget for one serial request',[(60,212,415,244,'Before','Queue                 60 ms|Other work          30 ms|Target kernel      10 ms|Total                   100 ms','#ffecd1'),(514,212,415,244,'After','Queue                 60 ms|Other work          30 ms|Target kernel        5 ms|Total                     95 ms','#dbf4eb'),(968,212,415,244,'Effect','2x faster kernel|5 ms saved|5% lower total latency','#e2edff')],[],['Assumption: unchanged queue, no overlap and one invocation. This is arithmetic, not a benchmark.'])
figure(3,'Two different things can improve','Each claim needs its own evidence',[(60,192,628,287,'The serving system','Fixed workload and hardware|Same quality threshold|Compare tail latency and cost|Keep a rollback version','#dbf4eb'),(748,192,628,287,'The optimizer','Freeze old and new optimizers|Use fresh tasks and equal budgets|Count valid improvements and failures|Include search and evaluation costs','#eee7ff')],[],['An accepted patch answers a question about the system. Transfer requires a separate comparison.'])
