from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='hilary-mason-llm-pretraining-handbook-guide';r=Path('source/20270101-hmhandbook');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Reading guide | hmason/pretraining-handbook | Source data from the handbook',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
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
 label(70,785,'Mycelium Protocol | Reading guide | hmason/pretraining-handbook | Source data from the handbook',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
def card(n,title,rows,note):
 figure(n,f'0{n}   '+title,'PRE-TRAINING HANDBOOK   /   Hilary Mason   /   Mycelium',[(68,156+169*i,1304,145,a,b,c)for i,((a,b),c)in enumerate(zip(rows,['#e2edff','#dcf5ee','#ffecd1']))],[],[note])
card(1,'预算变了，分词器排名也变了   /   Two budgets',[('01    One pass','语料读一遍。320 词表更新 37 次，384 词表更新 33 次。|Bits per byte: 320 = 1.387, 384 = 1.510. Lower is better.'),('02    Thirty updates','固定 30 次更新。两者分别覆盖 9,668 和 10,767 字节。|Bits per byte: 320 = 1.689, 384 = 1.599.'),('03    Follow-up','屏蔽多余输出行后，四组种子的平均差距缩小，排名未变。|Mean gap across four seeds: 0.0880 to 0.0559 bits per byte.')],'Source: agent/tokenizer-case.md and agent/research/masking.md. Small CPU fixture.')
card(2,'三档硬件，三种阅读重点   /   Hardware notes',[('01    RTX 3090','参考单卡。关注持续吞吐、显存和输入速度。|Reference machine. Look at sustained throughput and memory.'),('02    Mac Studio','规划案例。能装下多大的模型，和多久能训完是两个问题。|Planning scenario. Capacity and training speed are separate.'),('03    NVIDIA cluster','规划案例。检查通信、等待、故障恢复和按时计费成本。|Planning scenario. Count communication, stalls and recovery time.')],'See chapters 1, 12 and 13. These are not three comparable benchmark results.')
card(3,'从研究问题到交付   /   Fifteen agent skills',[('01    Scope and inputs','明确研究问题，检查数据和分词方案。|research  /  plan  /  data-audit  /  data-clean  /  tokenizer'),('02    Design and training','选择架构与规模，观察训练并定位异常。|architecture  /  scaling  /  train  /  monitor  /  debug'),('03    Decisions and delivery','比较方案、后训练、导出和发布。|evaluate  /  ablation  /  posttrain  /  export  /  release')],'Directory names omit the llm- prefix. Groups are editorial.')
