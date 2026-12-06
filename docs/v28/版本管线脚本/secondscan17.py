from base17 import *
from scan17 import detector
import time
def run():
 while not (HERE/'画面复查区段.json').exists() or not MOV.is_file():time.sleep(2)
 c=cap(MOV);net=detector();entries=load(PRE/'单帧修复测量.json');rows=[];proof=[];d=HERE/'V17旧插帧逐一复核';d.mkdir(exist_ok=True)
 for sh,t,*unused in entries:
  ims=[rd(c,t+k) for k in (-1,0,1)];bb=[]
  for k in (1,0,2):
   small=cv.resize(ims[k],(768,432),interpolation=cv.INTER_AREA);b,kt=net.detect(small)
   bb=[np.int32(q[:4]*2.5) for q in b if q[3]-q[1]>=15]
   if bb:break
  if bb:
   for x,y,u,v in bb[:3]:
    h=v-y;w=u-x;rect=[max(0,int(x-.17*w)),max(0,int(y-.32*h)),min(1920,int(u+.17*w)),min(1080,int(v+.12*h))]
    proof.append([int(sh),int(t),list(map(int,rect))])
    a,b,cx,cy=rect;parts=[cv.resize(i[b:cy,a:cx],(120,122)) for i in ims]
    rows.append(np.hstack([tag(cv.resize(ims[1],(126,122)),f'{sh}/{t}'),*parts]))
  else:rows.append(np.hstack([tag(cv.resize(ims[1],(126,122)),f'{sh}/{t}'),*[cv.resize(i,(120,122)) for i in ims]]))
  if len(rows)>=12:
   n=(len(list(d.glob('局部*.jpg')))+1);save(d/f'局部{n:02}.jpg',grid(rows,2));rows=[]
 if rows:save(d/'末组.jpg',grid(rows,2))
 dump(d/'审查帧.json',proof);c.release();print('复核既有插帧',len(entries),'人脸位置',len(proof),flush=True)
if __name__=='__main__':run()

