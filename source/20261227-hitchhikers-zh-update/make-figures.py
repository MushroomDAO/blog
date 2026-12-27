from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='hitchhikers-guide-agentic-ai-book';r=Path('source/20261227-hitchhikers-zh-update');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Original resource diagrams; no translated book figures or model experiments',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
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
 label(70,785,'Mycelium Protocol | Original resource diagrams; no translated book figures or model experiments',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
figure(1,'Two Chinese PDFs, with an English revision to cross-check','Downloaded files were parsed with native PDFKit; these are physical page counts.',[(70,245,330,195,'Chasing1020 PDF','Release v1.1.0|Cover: book Version 1.3|599 physical PDF pages','#eff6ff'),(550,245,330,195,'Andy Bo Wu PDF','Pinned source commit|Cover: book Version 1.2.2|662 physical PDF pages','#fff7ed'),(1030,245,330,195,'Current English','arXiv revision v4|Book Version 1.5|Revised Dec 7, 2026','#f0fdf4')],[],['More pages do not establish a newer edition; layout and front matter also change counts.','Chinese title, contents and sampled body pages were checked, not every translation line.'])
figure(2,'Keep three version labels separate','The same numeral can describe different things.',[(70,245,330,195,'Translation release','A repository asset tag|Example: v1.1.0|Identifies the PDF package','#eff6ff'),(550,245,330,195,'Book edition','Printed on the cover|Example: Version 1.3|Identifies content edition','#f1f5f9'),(1030,245,330,195,'arXiv revision','Original preprint revision|Example: v4|Currently book Version 1.5','#fff7ed')],[],['A translation tag v1.1.0 does not mean the English book is Version 1.1.0.','Record repository, release, cover version and PDF page location when citing a passage.'])
figure(3,'Read toward a concrete engineering question','A static reading plan, not a request to run models or notebook examples.',[(70,245,330,195,'Choose the question','Application: retrieval / state|Research: methods / goals|Operations: evidence / cost','#eff6ff'),(550,245,330,195,'Locate and compare','Relevant section first|English term + edition|Backfill needed foundations','#f1f5f9'),(1030,245,330,195,'Write bounded notes','Claim + source location|Assumptions + limitations|Unknowns and errata','#f0fdf4')],[('M400 340H540','read',435,310,'#52657b'),('M880 340H1020','record',910,310,'#52657b')],['Sampling proves the downloaded file has Chinese text; it does not certify translation accuracy.','No models, source notebooks, training, inference or evaluation experiments were run.'])
print('Three original resource and reading diagrams created')
