from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='sci-anchor-research-agent-evidence-review';r=Path('source/20270101-sci-anchor');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 text(70,785,'Mycelium Protocol | Editorial guide to SciAnchor | Illustrative examples only',18,'#64748b');svg.append('</svg>');p=d/f'figure-{n:02}.svg';p.write_text(''.join(svg));out=images/f'{slug}-fig-{n:02}.jpg';im=Image.new('RGB',(1440,810),'white');draw=ImageDraw.Draw(im)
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
 label(70,785,'Mycelium Protocol | Editorial guide to SciAnchor | Illustrative examples only',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
def card(n,title,rows,note):
 figure(n,f'0{n}   '+title,'SciAnchor   /   Mycelium research notes',[(68,156+169*i,1304,145,a,b,c)for i,((a,b),c)in enumerate(zip(rows,['#e2edff','#dcf5ee','#ffecd1']))],[],[note])
card(1,'一条引用能支持多大的结论？   /   Check the claim',[('01    Locate','核对论文标题、作者和年份，找到支持这句话的具体段落。|Find the passage behind the claim.'),('02    Compare','对照样本、任务和指标。一个班的测验成绩能说明整所学校的变化吗？|Match the population, task and metric.'),('03    Revise','证据只覆盖一个班，就把结论限定在这个班。|Narrow the sentence to the group actually studied.')],'A correct citation can still support a narrower claim.')
card(2,'沿着一根柱子找回原始记录   /   Trace a result',[('01    Chart','从图例读出组别、时间段和单位。|Identify the group, period and unit.'),('02    Calculation','找到对应的分子、分母与排除规则。|Check the numerator, denominator and exclusions.'),('03    Source','回到数据版本和脚本，确认图、表、正文使用相同口径。|Match the data version and script across the chart, table and text.')],'Illustration: ten completions among forty learners is 25%.')
card(3,'返修时哪些地方要跟着改？   /   Follow a revision',[('01    Decision','先由研究者决定缺交记录是否计入分母。|Decide how to count missing submissions.'),('02    Affected outputs','重查统计表、结果图、摘要和讨论中的相关数字。|Revisit linked tables, figures, abstract and discussion.'),('03    Sign-off','保留旧口径、修改原因和新版本，再请共同作者确认。|Keep the original definition, revision rationale and author approval.')],'A review checklist for the human author.')
