from pathlib import Path
import hashlib,json,sys,numpy as np,cv2 as cv
w=Path(__file__).parent;d=w.parent;p=d.parent
def load(j):return json.loads(j.read_text('utf-8-sig'))
def get(c,t):
 if c.get(1)!=t:c.set(1,t)
 ok,z=c.read();assert ok and int(c.get(1))==t+1;return z
def cap(n):return cv.VideoCapture(str(next((p/f'V{n}/成片').glob(f'*V{n}.mp4'))),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
def check():
 final=len(sys.argv)>1 and sys.argv[1]=='发行';plan=load(w/('正式采用清单.json' if final else '预编清单.json'))
 v26=cap(26);v27=cap(27);v28=cap(28) if final else None;data=[]
 for group in plan['定稿']:
  gr=Path(group);doc=load(gr)
  for manifest in doc['补片']:
   f=Path(manifest);rows=load(f);rows=rows if isinstance(rows,list) else rows['补片']
   for item in rows:
    t=item['帧'];x,y=item['x'],item['y'];im=cv.imdecode(np.fromfile(f.parent/item['文件'],dtype=np.uint8),1);h,ww=im.shape[:2]
    g=get(v27,t)[y:y+h,x:x+ww];r=get(v26,t)[y:y+h,x:x+ww];diff=np.max(abs(r.astype('i2')-g.astype('i2')),axis=2)
    delta=np.mean(abs(im.astype('i2')-g.astype('i2')),axis=2);mask=delta>1;strong=delta>3;bd={'组':gr.parent.name,'帧':t,'前代至基线工作区差最大值':int(diff.max()),'实改像素差值大于1的个数':int(mask.sum()),'基线到目标平均误差':round(float(delta[mask].mean()),3)}
    if final:
     actual=get(v28,t)[y:y+h,x:x+ww];er=np.mean(abs(im.astype('i2')-actual.astype('i2')),axis=2);bd.update({'成片到目标平均误差':round(float(er[mask].mean()),3),'较强像素数':int(strong.sum()),'较强像素基线到目标及成片到目标均差':[round(float(v[strong].mean()),3) for v in (delta,er)] if strong.any() else []})
    data.append(bd)
 for c in (v26,v27,v28):
  if c:c.release()
 dest=w/('发行逐帧实改像素复核.json' if final else '原始试修至预编基线逐帧核对.json');dest.write_text(json.dumps(sorted(data,key=lambda r:r['帧']),ensure_ascii=False,indent=1),'utf8');print(len(data),[(r['帧'],r['前代至基线工作区差最大值']) for r in data if r['前代至基线工作区差最大值']],flush=True)
if __name__=='__main__':check()

