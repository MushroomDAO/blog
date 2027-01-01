from pathlib import Path
import json,subprocess,hashlib,shutil,zipfile,html,re,math
from PIL import Image,ImageDraw,ImageFont
slug='cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course';r=Path('source/20270101-cmu768');d=r/'figures';d.mkdir(exist_ok=True);images=Path('src/assets/images')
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
 label(70,785,'Mycelium Protocol | Static engineering diagrams; not project renders, tests or measured results',18,'#64748b')
 for q in [85,80,75,70,65,60]:
  im.save(out,'JPEG',quality=q,optimize=True)
  if out.stat().st_size<92160:break
 assert out.stat().st_size<92160
def card(n,title,rows,note):
 zh=[
 ['搭建可回放的执行循环','优先保留目标、约束和最新证据。','按需加载技能，写明工具权限和返回值。','并行读取，按依赖写入，提前定义停止条件。'],
 ['按任务选择验收证据','定位失败路径，修改后检查原问题和相邻功能。','查看保存后的真实状态，不能只看点击动作。','逐条对应主张、来源和日期，保留相互矛盾的证据。'],
 ['读懂训练轨迹','区分用户请求、环境返回和助手动作。','仅监督助手时，环境观察可见，但不作为预测目标。','在相同预算下比较不同起点的后续收益。'],
 ['跟踪跨机器流转的词元','保留动作、奖励和采样策略版本。','传递词元编号，核对掩码与位置。','同时观察策略滞后、环境耗时和慢任务。'],
 ['判断哪些操作可以交给智能体','隔离工作区，限制权限，重要写操作先审批。','配对检查成功与失败轨迹，聚类后回看原始动作。','区分稳定性和可验证性，难核验的决定保留人工复核。'],
 ['三条选读路线','应用工程师：交付可回放的任务轨迹和回归用例。','算法工程师：标出词元来源、掩码、奖励和策略版本。','技术负责人：写清权限、证据、责任人和回退路径。']][n-1]
 title=zh[0]+'   /   '+title
 rows=[(a,zh[i+1]+'|'+b)for i,(a,b)in enumerate(rows)]
 figure(n,str(n).zfill(2)+'   '+title,'CMU 11-768   /   Fall 2026   /   Mycelium reading guide',[(68,156+169*i,1304,145,a,b,c)for i,((a,b),c)in enumerate(zip(rows,['#e2edff','#dcf5ee','#ffecd1']))],[],[note])
card(1,'Build a loop you can inspect',[('Observe   /   lectures 1–3','Keep the goal, constraints and latest evidence. Cache reusable prefixes. Summarize stale details.'),('Act   /   lecture 4','Load the relevant skill on demand. Give each tool a clear input, output and permission boundary.'),('Check   /   lecture 5','Run independent reads together. Order dependent writes. Stop on success, failure or budget.')],'A useful trace connects a decision to the observation that justified it.')
card(2,'Choose evidence by task',[('Code   /   lecture 6','Locate the failing path. Make a focused edit. Check regressions as well as the original failure.'),('Computer use   /   lecture 7','Observe the updated screen. Confirm the saved state before reporting success.'),('Deep research   /   lecture 10','Link each claim to a dated source. Preserve conflicting evidence and unresolved questions.')],'The final answer alone cannot prove what changed.')
card(3,'Read the training trajectory',[('Context   /   lecture 8','User request and environment feedback help predict the next action. Mark their source.'),('Supervision   /   lecture 8','In assistant-only SFT, score assistant tokens. Keep observations visible as context.'),('Reward   /   lecture 9','Measure the resulting state. Compare several starting checkpoints under the same budget.')],'A strong standalone SFT score does not settle which checkpoint works best for RL.')
card(4,'Follow the tokens across machines',[('Collect   /   lectures 9 and 11','Record actions, rewards and the policy version that generated each trajectory.'),('Transport   /   lecture 12','Pass token IDs across the rollout and training boundary. Check the loss mask and token positions.'),('Update   /   lectures 11 and 12','Track policy lag, expensive environments and slow workers alongside throughput.')],'Token-in, token-out protects alignment across serialization boundaries.')
card(5,'Decide how much to delegate',[('Limit access   /   lecture 13','Isolate workspaces. Grant narrow operations through a broker. Require approval for consequential writes.'),('Review behavior   /   lecture 15','Compare successful and failed traces. Group recurring errors, then inspect the source actions.'),('Calibrate trust   /   November 19','Separate repeated success from ease of verification. Keep hard-to-check decisions under review.')],'A reliable system can still be difficult for a person to verify.')
card(6,'Three paths through the course',[('Application engineer','1–7, 10, 14–15   /   Deliver a replayable task trace and a regression case.'),('Training engineer','8–9, 11–12   /   Annotate one trajectory with token sources, masks, rewards and policy versions.'),('Technical lead','13, 15, November 19   /   Define permissions, evidence, ownership and rollback for a release.')],'Shared checkpoint: Assignment 2. Agree on what success means before optimizing it.')
