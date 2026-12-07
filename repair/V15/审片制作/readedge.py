from master import *
from realtime import storeimg
import cv2,numpy as np
f=Path((D/'待核验影片.txt').read_text('utf8'));assert f.parent.name=='定稿_7425b1be4cdc16b'
rows=json.loads((ROOT/'侧脸外缘独立复审/主线最终候选.json').read_text('utf8'));prev=m.cap(V);cur=m.cap(f);out=[];tiles=[]
for r in rows:
 t,x,y=r['帧'],r['x'],r['y'];p=ROOT/'侧脸外缘独立复审'/r['文件'];patch=cv2.imdecode(np.fromfile(p,'u1'),1);h,w=patch.shape[:2];a=m.cvframe(prev,t);b=m.cvframe(cur,t);sl=np.s_[y:y+h,x:x+w];d=cv2.absdiff(a[sl],patch).mean(2);sel=d>4
 u=float(d[sel].mean());v=float(cv2.absdiff(b[sl],patch).mean(2)[sel].mean());assert v<u*.5,(t,u,v);out.append([t,round(u,2),round(v,2)])
 if t in [3176,3180,3183,3187,3188]:
  x0=x-58;y0=y-30;x1=x+w+22;y1=y+h+22;pair=np.hstack([cv2.resize(z[y0:y1,x0:x1],(216,165)) for z in [a,b]]);cv2.putText(pair,str(t),(2,14),0,.45,(20,255,255),1);tiles.append(pair)
prev.release();cur.release();storeimg(D/'最终侧脸实读.jpg',np.vstack(tiles));(D/'侧脸落盘读数.json').write_text(json.dumps(out),'utf8');print(len(out),np.round(np.mean(np.array(out)[:,1:],axis=0),2))

