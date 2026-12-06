from pathlib import Path
import sys,json,numpy as np,cv2 as cv,subprocess,csv
from collections import deque
w=Path(__file__).resolve().parent;root=w.parents[1];ver=int(sys.argv[1]);film=next((root/f'V{ver}/成片').glob('*.mp4'))
sys.path.insert(0,'E:/短剧修复/V25/教室续查');from 逐镜动作核验 import cap,frame,table,base,people
cv.setNumThreads(1)
def write(p,z):
 f=p.with_suffix('.part');f.write_text(json.dumps(z,ensure_ascii=False,indent=1),'utf8');f.replace(p)
def faces(n,regs,sequence,stash):
 for face in regs:
  if not face[6]:continue
  x,y,X,Y=face[0];fw,fh=X-x,Y-y
  if fw<32 or fh<27:continue
  pts=np.array(face[6]);mid=pts[3:5].mean(0)
  for lab,rect in [('口部',[mid[0]-.23*fw,mid[1]-.085*fh,mid[0]+.23*fw,mid[1]+.085*fh]),('发际与眉眼',[x+.08*fw,y-.12*fh,X-.08*fw,pts[2][1]-.10*fh])]:
   xx,yy,rr,bb=[max(0,min(sz,int(val*.5))) for val,sz in zip(rect,[384,216,384,216])]
   if min(rr-xx,bb-yy)<4:continue
   roi=np.s_[yy:bb,xx:rr];off=lambda a,b:float(cv.absdiff(a[roi],b[roi]).mean())
   ds,rs=zip(*sequence);cur=off(ds[2],rs[2]);future=off(ds[2],rs[3]);past=off(ds[2],rs[1]);anchors=[off(ds[j],rs[j]) for j in (1,4)]
   if cur<4.5 or min(future,past)>cur*.64 or cur-min(future,past)<2.5 or max(anchors)>max(9,cur*.75):continue
   stash.append({'帧':n,'部位':lab,'同期与早晚一帧误差':[round(z,2) for z in [cur,past,future]],'前后参照误差':np.round(anchors,2).tolist(),'角色候选':face[2],'脸框':face[0]})
out=[];v=cap(film)
for s,rec in enumerate(table):
 key=rec[1];a,b=map(int,rec[2:4]);source=base/(key+'.mp4');live=cap(source);q=people(s);found=[];ring=deque(maxlen=5);dec=0;faceframes=0
 for n in range(a,b+1):
  pic=frame(v,n);ok,z=live.read()
  if not ok:continue
  pic=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA);z=cv.copyMakeBorder(cv.resize(z,(378,216),interpolation=cv.INTER_AREA),0,0,3,3,cv.BORDER_CONSTANT)
  ring.append((pic,z));dec+=1
  if len(ring)==5 and q.get(n-2):faceframes+=1;faces(n-2,q[n-2],ring,found)
 live.release();out.append({'镜':s,'本镜正式帧':b-a+1,'同期直接可读':dec,'可检人脸中心帧':faceframes,'候选':found})
 if s%12==0:print(s,sum(len(z['候选']) for z in out),flush=True)
v.release()
write(w/f'V{ver}全片五官提前滞后候选.json',out)
print('全片完成',sum(z['本镜正式帧'] for z in out),sum(z['可检人脸中心帧'] for z in out),sum(len(z['候选']) for z in out),flush=True)
