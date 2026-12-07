from master import *
from realtime import ROWS,storeimg
from preview15 import wait_path,choose
import cv2,numpy as np
def main():
 f=wait_path();d,items,bs,edits,boxes,aud=m.scene_plan(D/'合片清单.json');before=m.cap(V);after=m.cap(f);cv2.setNumThreads(1);samples=[];log=[];ts=choose()
 for row in ROWS:
  lo,hi=map(int,row[2:4]);targets=[t for t in ts if lo<=t<=hi]
  if not targets:continue
  vals=[];n=int(row[0]);pre=None
  for t in sorted(set(np.linspace(0,len(targets)-1,min(10,len(targets)),dtype=int))):
   frame=targets[t];a=m.cvframe(before,frame);b=m.cvframe(after,frame)
   if frame not in boxes:continue
   goal,changed,regs=m.regions(frame,a,boxes[frame]);gain=cv2.absdiff(goal,a).mean(2);pick=gain>4
   if pick.any():vals.append([float(gain[pick].mean()),float(cv2.absdiff(goal,b).mean(2)[pick].mean())])
   if pre is None or t==len(targets)//2:pre=(frame,b)
  if vals:
   avg=np.mean(vals,axis=0);assert avg[1]<avg[0]*.60,(n,avg)
  else:avg=[None,None]
  log.append([n,lo,hi,len(targets),avg[0],avg[1]])
  if pre is not None:
   ix,im=pre;z=cv2.resize(im,(355,200));cv2.putText(z,f'{n} {ix//1440:02d}:{ix//24%60:02d}+{ix%24}',(4,16),0,.52,(30,255,250),1);samples.append(z)
 before.release();after.release()
 for offset in range(0,len(samples),15):
  group=samples[offset:offset+15];last=group[-1]
  while len(group)%3:group.append(np.zeros_like(last))
  storeimg(D/f'交付镜头实读{offset:02}.jpg',np.vstack([np.hstack(group[i:i+3]) for i in range(0,len(group),3)]))
 (D/'逐镜落盘复测.json').write_text(json.dumps(log,ensure_ascii=False,indent=1),'utf8');print('实改镜数',len(log),'涉及帧',sum(z[3] for z in log),'镜头',[z[0] for z in log],flush=True)
if __name__=='__main__':main()

