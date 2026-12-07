from deliver import *
import visualqa,cadence
from concurrent.futures import ThreadPoolExecutor
def mouth():
 c=cap(MAIN);b=cap(ROOT/'早八起床/早八起床_00233-00816.mkv');rows=json.loads((D/'嘴角补片.json').read_text('utf8'));series=[];out=[]
 for r in rows:
  t,x,y=r['帧'],r['x'],r['y'];im=cv.imdecode(np.fromfile(r['文件'],'u1'),1);h,w=im.shape[:2]
  raw=rd(b,t-233)[y:y+h,x:x+w];new=rd(c,t)[y:y+h,x:x+w];delta=cv.absdiff(im,raw).max(2);mask=delta>=5
  if mask.any():
   a=float(cv.absdiff(im,raw)[mask].mean());v=float(cv.absdiff(im,new)[mask].mean());out.append([t,round(a,2),round(v,2)]);assert v<a
  series.append(np.hstack([cv.resize(a,(150,150)) for a in (raw,im,new)]))
 c.release();b.release();writeim(D/'嘴角落片核查.jpg',np.vstack(series));print('嘴角补片',out,flush=True)
def film():
 join(False)
 with ThreadPoolExecutor(max_workers=3) as ex:
  jobs=[ex.submit(f) for f in [compare,cadence.measure,mouth]]
  for j in jobs:j.result()
def limits():
 join(True);play()
if __name__=='__main__':
 {'film':film,'limits':limits}[sys.argv[1]]()

