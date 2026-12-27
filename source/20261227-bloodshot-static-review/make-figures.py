from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='bloodshot-blood-code-first-film-studio-review';r=Path('source/20261227-bloodshot-static-review');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Static engineering diagrams; not Bloodshot renders or measured results',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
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
 label(70,785,'Mycelium Protocol | Static engineering diagrams; not Bloodshot renders or measured results',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
figure(1,'One scene description, several production stages','Bloodshot brings these capability families into a Blood codebase.',[(65,245,295,195,'Scene + assets','Geometry and materials|Camera and timing|Versioned inputs','#eff6ff'),(405,245,295,195,'Render + layers','Path tracing|2D motion + compositing|Backend constraints','#f1f5f9'),(745,245,295,195,'Timeline','Shot arrangement|Frame ranges|Mixing integration','#fff7ed'),(1085,245,290,195,'Delivery','Stills / EXR plates|Video encoders|External dependencies','#f0fdf4')],[('M360 340H395','',0,0,'#52657b'),('M700 340H735','',0,0,'#52657b'),('M1040 340H1075','',0,0,'#52657b')],['This is a documentation map, not proof that every stage replaces a mature specialist tool.','A small film executable is not the complete asset and export-toolchain footprint.'])
figure(2,'Define the frame contract before distributing work','A proposed engineering record for reproducible production.',[(70,245,330,200,'Pinned inputs','Code + compiler revision|Asset versions + seed|Frame rate + color space','#eff6ff'),(550,245,330,200,'Frame evaluation','Frame number + backend|Simulation state / cache|Sampling settings','#f1f5f9'),(1030,245,330,200,'Bounded outputs','Image + metadata|Explicit failure report|Same-backend comparison','#f0fdf4')],[('M400 340H540','evaluate',420,310,'#52657b'),('M880 340H1020','record',910,310,'#52657b')],['Deterministic evaluation is a design goal; cross-backend bitwise identity is a separate claim.','No rendering, model calls, denoising or timing measurements were performed for this review.'])
figure(3,'Start with a silent, tightly scoped production brief','A learning plan, not a completed installation or render.',[(70,245,330,200,'1. Read and pin','README + architecture|Platform setup + notices|Early API compatibility','#eff6ff'),(550,245,330,200,'2. Narrow the brief','One object + camera|Two seconds + still target|No external media needed','#fff7ed'),(1030,245,330,200,'3. Define acceptance','Composition + exposure|Frame boundaries|Export and license needs','#f0fdf4')],[('M400 340H540','specify',420,310,'#52657b'),('M880 340H1020','review',910,310,'#52657b')],['Keep narrative and material choices under human review; use code for explicit, reviewable changes.','This article supplies a static study plan only. No project or example was installed or executed.'])
print('Three original static diagrams created')
