from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='jiayi-weng-rsi-self-improving-systems';r=Path('source/20261231-weng');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
figure(1,'Where do you spend the model calls?','Two routes in Jiayi Weng’s Go example',[(70,173,350,161,'Direct play','Send the board again|after every move.','#fff0d7'),(540,173,360,161,'Language model','Select one coordinate.','#fff0d7'),(1020,173,350,161,'One move','Repeat on the next turn.','#fff0d7'),(70,443,350,171,'Policy development','Inspect self-play records|and opponent win rates.','#d8f4ed'),(540,443,360,171,'Coding agent','Revise the Go player|over many rounds.','#d8f4ed'),(1020,443,350,171,'Frozen player','Choose moves without|calling the coding model.','#d8f4ed')],[(f'M{x} {y} H{x+109}','',0,0,'#365f75')for x in [420,900]for y in [254,528]],['The second route shifts costs into development. The player still uses computation at runtime.'])
figure(2,'Three records against Pachi 500','Source: Beating Neural Nets with Code and results/go.csv, 6.3 Astra series',[(60,228,412,217,'Direct play','6 wins in 32 games|18.75%|Reported aggregate only','#fcebd6'),(514,228,412,217,'Development, round 300','24 wins in 32 games|75%|Feedback during development','#e5edff'),(968,228,412,217,'Selected program','384 wins in 512 games|75%|Held-out games, same opponent','#def5ed')],[],['The two 75% figures refer to different games. Direct play and development had different budgets.','These are archived author results, not an independent evaluation.'])
figure(3,'What changed after the feedback?','Three distinct claims require different evidence',[(64,215,402,231,'One output','A better move now.|Did the immediate|decision improve?','#fff0d7'),(518,215,402,231,'Reusable player','A better program later.|Can the frozen version|play on new starts?','#dcf5ee'),(972,215,402,231,'Improvement method','A better way to revise.|Does it produce better|successors at equal cost?','#e9ebff')],[],['A higher win rate for the player answers the middle question. The last one needs its own comparison.'])
