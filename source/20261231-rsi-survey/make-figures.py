from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='agent-rsi-survey-what-improves-who-drives-it';r=Path('source/20261231-rsi-survey');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
figure(1,'Two questions about the same change','A reading guide to section 2 of the survey',[(70,196,610,360,'What changed?','Current answer|Model parameters|Persistent workflow, tools, memory or skills|Task environment and learning conditions|The mechanism that proposes future changes','#e4f0ff'),(756,196,610,360,'Who provided the signal?','Human reviewer|Environment or executable check|AI critic|An evolving rubric or diagnostic process','#fff2dd')],[],['Example: a reviewer flags a false citation. The agent could correct one footnote or revise a reusable check.','The same feedback can lead to different kinds of change.'])
figure(2,'Seven milestones in the RSI survey','Sections 3 through 9 group related research questions.',[(65,175,403,180,'1   Output','Revise one answer.','#e4f0ff'),(516,175,403,180,'2   Model','Update model parameters.','#e4f0ff'),(967,175,403,180,'3   Harness','Change reusable components.','#e4f0ff'),(65,405,303,189,'4   Environment','Build new tasks|and conditions.','#fff2dd'),(396,405,303,189,'5   Feedback','Automate checks|and diagnosis.','#fff2dd'),(727,405,303,189,'6   Co-evolution','Agent and tasks|adapt together.','#fff2dd'),(1058,405,303,189,'7   Recursion','Study future gains|from a new improver.','#dff6ee')],[],['The numbers follow the paper. They do not certify seven levels of product maturity.'])
figure(3,'How would you compare two improvers?','An illustrative review design based on section 9.3. No experiments were run.',[(63,284,324,180,'Same starting agent','Same initial workflow|and task distribution','#e5f1ff'),(510,153,392,172,'Original improver','Record candidate count,|time and verification cost.','#ffefd7'),(510,440,392,172,'Revised improver','Record the same costs|under a matched budget.','#ffefd7'),(1025,284,355,180,'Independent review','Compare future gains,|transfer and regressions.','#dcf5ee')],[('M387 344 H452 V239 H500','',0,0,'#28528c'),('M387 402 H452 V522 H500','',0,0,'#28528c'),('M902 239 H961 V340 H1016','',0,0,'#28725c'),('M902 522 H961 V399 H1016','',0,0,'#28725c')],['Keep held-out cases and the final scoring rule outside the proposed changes.'])
