from a18 import *
from time import sleep
classes=['chen','zhou','lin','wang'];references=[]
for key in classes:
 z=im(R/f'characters/{key}/{key}.png');b,k=det.detect(z);v=Face(bbox=b[0,:4],kps=k[0]);rec.get(z,v);references.append(v.normed_embedding)
ref=np.array(references);c=getc(V);report=[];sheets=[]
for s in [90,103,127,123,92,91]:
 dest=D/(f'陈瑶镜框身份{s}.json' if s!=123 else '陈瑶镜框123接回原框.json')
 while not dest.exists():sleep(3)
 parts=rd(dest);vals={r[0]:r for r in rd(D/f'眼部坐标{s}.json')}
 for idx in np.linspace(1,len(parts)-2,4).astype(int):
  p=parts[idx];t=p['帧'];z=get(c,t);orig=z.copy();q=np.float32(vals[t][2]);kp=q[[38,92,86,52,61]];bb=np.float32(vals[t][1]);x,y=p['x'],p['y'];patch=im(Path(p['文件']));h,w=patch.shape[:2];z[y:y+h,x:x+w]=patch;rr=[]
  for uu in (orig,z):
   feat=Face(bbox=bb,kps=kp);rec.get(uu,feat);rr.append((ref@feat.normed_embedding).round(3).tolist())
  report.append([s,t,rr]);print(s,t,np.round(rr,2).tolist(),flush=True)
wr(D/'多人定妆交叉检验.json',report)
