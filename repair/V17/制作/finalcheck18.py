from versionreview import setup,config,m,b
from collections import OrderedDict
from pathlib import Path
import time,cv2,hashlib
previous,out,work,prior=setup(18)
while not (work/'全片人物镜头对照_120.jpg').exists():time.sleep(3)
config(18,previous,work,prior)
manifest=work/'全片复看已确认.json';plans=[Path(p) for p in b.load(manifest)['定稿']]
combined=work/('接片_'+hashlib.sha256(str([str(p) for p in plans]).encode()).hexdigest()[:12]+'.json')
z,items,bounds,edits,boxes,source=m.m.scene_plan(combined)
targets=set(boxes)|{i for lo,hi,p in edits for i in range(lo,hi)}
touched={t for lo,hi in zip(bounds,bounds[1:]) if any(t in targets for t in range(lo,hi)) for t in range(lo,hi)}
pool=OrderedDict()
class Compact:
 def __init__(self,p):self.p=p
 def release(self):
  cached=pool.pop(self,None)
  if cached is not None:cached.release()
 def __getattr__(self,name):
  cached=pool.pop(self,None)
  if cached is None:
   if len(pool)>=2:pool.popitem(last=False)[1].release()
   cached=cv2.VideoCapture(str(self.p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
  pool[self]=cached
  return getattr(cached,name)
m.m.cap=Compact
result=m.m.compare(out,edits,boxes,touched,source)
result['V17校验']=result.pop('V11文件校验');result['V18校验']=result.pop('V12文件校验')
result['修订分镜']=b.load(work/'画面复查区段.json')['镜']
b.dump(work/'成片核验.json',result)
print(result,flush=True)
