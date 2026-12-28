from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='zhanggungun-ai-course-eight-stage-product-guide';r=Path('source/20261228-zhanggungun-static-review');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
figure(1,'Eight stages connect several different abilities','An original reading map, not an official assessment or tested learning outcome.',[(70,245,330,195,'Understand + use','Stages1-3: foundations|Tool use and prompting|Define an actual question','#eff6ff'),(550,245,330,195,'Organize the work','Stages4-7: applications|Sources and automation|Agent tools and authority','#fff7ed'),(1030,245,330,195,'Explain a product','Stage8: small interfaces|State and failure cases|Delivery and ownership','#f0fdf4')],[('M400 340H540','connect',418,310,'#52657b'),('M880 340H1020','apply',925,310,'#52657b')],['A short introductory curriculum is a map; watching it is not evidence of production readiness.','The handover outcomes in this article are our proposal, not completed course experiments.'])
figure(2,'A working button is one layer of a product','A static source-reading distinction, not a functional or security test.',[(70,245,330,195,'Page memory','A visible count changes|Refresh resets the value|Simple interface behaviour','#eff6ff'),(550,245,330,195,'Local database','IndexedDB example|Local read and write state|Browser data can be lost','#fff7ed'),(1030,245,330,195,'Shared service','Users and permissions|Concurrent updates|Recovery and ownership','#f1f5f9')],[('M400 340H540','persist',425,310,'#52657b'),('M880 340H1020','separate work',883,310,'#52657b')],['The small teaching pages do not establish a multi-user backend or an LLM inference service.','No page, course model, agent, renderer, media file or experiment was run for this review.'])
figure(3,'Leave four things another person can continue','An original event-registration design exercise; proposed, not implemented.',[(70,245,330,195,'Purpose + data','Who needs the tool?|Fields and access rules|Sources and ownership','#eff6ff'),(550,245,330,195,'Expected behaviour','Capacity and duplicates|Missing or cancelled data|What failure should show','#fff7ed'),(1030,245,330,195,'Handover note','Version and limitations|Unresolved decisions|Resources and responsibility','#f0fdf4')],[('M400 340H540','specify',423,310,'#52657b'),('M880 340H1020','handover',902,310,'#52657b')],['AI decisions and external actions need their own scope; ordinary rules can remain ordinary code.','These are design documents, not model evaluations, course solutions or measured outcomes.'])
print('Three original static course and prototype-boundary diagrams created')
