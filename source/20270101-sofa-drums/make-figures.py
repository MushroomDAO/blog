from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='jav-sofa-drums-vision-audio-transient-detection';r=Path('source/20270101-sofa-drums');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Reading Jav’s Sofa Drums | Illustrative examples only',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
 def label(x,y,t,size=25,color='#1e293b',bold=False):
  if any(ord(c)>0x3000 for c in t):
   draw.text((x,y-size),t,font=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',size),fill=color);return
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
 label(70,785,'Mycelium Protocol | Reading Jav’s Sofa Drums | Illustrative examples only',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
def card(n,title,rows,note):
 figure(n,f'0{n}   '+title,'SOFA DRUMS   /   @javpixel_art   /   Mycelium',[(68,156+169*i,1304,145,a,b,c)for i,((a,b),c)in enumerate(zip(rows,['#e2edff','#dcf5ee','#ffecd1']))],[],[note])
card(1,'九路鼓声   /   Nine instrument labels',[('02    Kick','左底鼓、右底鼓。|Left kick, right kick.'),('03    Snare and toms','军鼓、架子通鼓、落地通鼓。|Snare, rack tom, floor tom.'),('04    Cymbals','踩镲、叮叮镲、两路碎音镲。|Hi-hat, ride, crash 1, crash 2.')],'Grouped from the display. The labels do not show physical zone boundaries.')
card(2,'作者确认了哪些环节？   /   What Jav described',[('01    Inputs','把计算机视觉和音频瞬态检测结合起来。|Combine computer vision with audio transient detection.'),('02    Mapping','把鼓棒和踏板的击打映射到九个区域。|Map stick and pedal hits across nine zones.'),('03    Sound','根据估计的速度和强度触发金属乐鼓采样。|Estimated velocity and intensity inform sample playback.')],'Conceptual summary of the original post. The implementation order is undisclosed.')
card(3,'漏拍要看什么证据？   /   Evidence for a missed hit',[('01    Performance','先标记演奏者实际敲击的时刻和预期鼓件。|Mark the intended hit and instrument.'),('02    Hit history','核对同一时刻有没有记录，记录落在哪一路。|Check whether a hit appears and which instrument received it.'),('03    Output','再对照输出音轨，区分没有记录、分错区和听不清。|Compare the output with the event history.')],'Suggested review method only. No error rate was measured.')
