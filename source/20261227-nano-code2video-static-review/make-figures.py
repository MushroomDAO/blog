from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='nano-code2video-skill-slurm-harness-review';r=Path('source/20261227-nano-code2video-static-review');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
figure(1,'Choose an entry point before choosing infrastructure','These are separate workflows in NVlabs/nanolize.',[(70,245,330,195,'Standalone skill','One coding agent|Renderer-specific guidance|Small procedural project','#eff6ff'),(550,245,330,195,'Cluster harness','Linux + Slurm + storage|Blender + paid agents|Research-preview workflow','#fff7ed'),(1030,245,330,195,'Product mode','Existing render command|Simplify existing code|Separate optimizer path','#f0fdf4')],[],['Installing a skill or the nanolize Python package does not install the harness.','The harness CPU smoke path still needs a Slurm allocation; it is not a laptop fallback.'])
figure(2,'Review the exact version that reaches the farm','A documentation map of the shot contract and evidence lock.',[(65,245,295,195,'Shot contract','Required content|Framing + duration|Frame rate + resolution','#eff6ff'),(405,245,295,195,'Lock a candidate','Build code into scene|Preview + file digests|Source-version receipts','#f1f5f9'),(745,245,295,195,'Review evidence','Fresh image reviewers|Detail + motion questions|Record missing verdicts','#fff7ed'),(1085,245,290,195,'Render locked files','Frame ranges + receipts|Checks and delivery|Explicit missing results','#f0fdf4')],[('M360 340H395','',0,0,'#52657b'),('M700 340H735','',0,0,'#52657b'),('M1040 340H1075','',0,0,'#52657b')],['Changed or missing evidence blocks the decision rather than silently approving another version.','A passing summary covers returned verdicts; it does not prove that every question was checked.'])
figure(3,'Keep state, decisions and remaining uncertainty visible','A proposed reading checklist for adapting the documented design.',[(70,245,330,195,'Program owns control','Task graph + journal|Queues + deadlines|Versioned run settings','#eff6ff'),(550,245,330,195,'Sessions submit files','Short isolated tasks|Explicit handoffs|Recoverable stage records','#f1f5f9'),(1030,245,330,195,'Humans read limits','Open findings + no verdict|Model spend vs GPU hours|Exact release test scope','#fff7ed')],[('M400 340H540','assign',425,310,'#52657b'),('M880 340H1020','review',910,310,'#52657b')],['More concurrency does not remove serial stages or cap model spending.','No agents, renderers, models, trials, evaluations or example media were run for this article.'])
print('Three original static Nano Code2Video diagrams created')
