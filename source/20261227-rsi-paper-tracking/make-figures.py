from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='rsi-paper-tracking-reading-evidence-guide';r=Path('source/20261227-rsi-paper-tracking');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Proposed reference design, not repository source or measured results',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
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
 label(70,785,'Mycelium Protocol | Proposed reference design, not repository source or measured results',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
figure(1,'A collection with three reading entry points','A file archive and prompt materials do not establish a running research system.',[(70,250,330,170,'Daily reports','Discovery and updates|Dates + coverage notes','#f1f5f9'),(550,250,330,170,'Paper summaries','Closer reading|Links to original evidence','#eff6ff'),(1030,250,330,170,'Prompt materials','Tracking + summarizing|Configuration still needed','#fff7ed')],[('M400 330H540','read deeper',410,305,'#52657b'),('M880 330H1020','reuse ideas',900,305,'#52657b')],['At the reviewed commit: 67 dated report files and 28 paper-summary files.','These are file counts, not independent validations or continuous-run records.'])
figure(2,'Describe the improvement claim precisely','A proposed reading card, not a recipe for executing experiments.',[(65,250,295,185,'What changes?','Weights, instructions,|memory or workflow?','#eff6ff'),(405,250,295,185,'What survives?','Saved artifact|Next-round reuse|Reset conditions','#f1f5f9'),(745,250,295,185,'How selected?','Feedback source|Acceptance decision|Rejected candidates','#fff7ed'),(1085,250,290,185,'What evidence?','Baseline + split|Budget + limitations|Source location','#f0fdf4')],[('M360 345H395','',0,0,'#52657b'),('M700 345H735','',0,0,'#52657b'),('M1040 345H1075','',0,0,'#52657b')],['More calls or a revised answer alone do not establish persistent self-improvement.','State exactly which artifact improved and which evaluation supports that claim.'])
figure(3,'Keep discovery and evidence separate','Record what you actually inspected before writing a conclusion.',[(70,250,330,170,'Discovery entry','Title + canonical ID|Report date vs paper date','#f1f5f9'),(550,250,330,170,'Primary material','Method + result context|Version + availability','#eff6ff'),(1030,250,330,170,'Bounded conclusion','Author claim or finding|Unresolved limitations','#f0fdf4')],[('M400 330H540','follow link',410,305,'#52657b'),('M880 330H1020','qualify claim',900,305,'#52657b')],['A source-coverage gap is not proof that no relevant work exists.','Reading an experiment does not mean independently reproducing its result.'])
print('Three static reading-guide diagrams created.')
