from pathlib import Path
import cv2 as cv,numpy as np,json,sys
r=Path('E:/短剧修复');w=r/'V30/制作/本轮直修';sys.path.insert(0,str(r/'V29/制作'));import 口型相关性核查 as q
base=json.loads((q.W/'核查/口型相关性核查.json').read_text('utf8'));env=q.audio_env(q.FILM);out=[]
for row in base:
 s=row['镜']
 if s not in [22,41,52,60,102]:continue
 a,b=row['帧范围']; p=w/f'修订镜{s:03}.mkv'
 if not p.exists():continue
 faces=dict(json.loads((q.W/f'核查/逐帧人脸/镜{s:03}.json').read_text('utf-8-sig')))
 measures=[]
 for path,start in [(q.FILM,a),(p,0)]:
  cap=cv.VideoCapture(str(path));cap.set(1,start);prev=None;m=np.zeros(b-a+1)
  for t in range(a,b+1):
   ok,im=cap.read();assert ok
   if not faces.get(t):prev=None;continue
   f=max(faces[t],key=lambda f:np.prod(np.subtract(f[0][2:],f[0][:2])));roi=q.mouth_roi(f[2])
   if roi is None:prev=None;continue
   x,y,u,v=roi;g=cv.resize(cv.cvtColor(im,cv.COLOR_BGR2GRAY),(768,432),interpolation=cv.INTER_AREA)
   cur=cv.resize(g[y:v,x:u],(48,32),interpolation=cv.INTER_AREA).astype('f4')
   if prev is not None:m[t-a]=np.abs(cur-prev).mean()
   prev=cur
  cap.release();measures.append(round(float(np.corrcoef(m,env[a:b+1])[0,1]),3))
 out.append([s,*measures])
print(out);(w/'对白修前修后.json').write_text(json.dumps(out),'utf8')

