from pathlib import Path
import csv,sys,json,cv2 as cv,numpy as np
from scipy.ndimage import gaussian_filter1d
W=Path(__file__).parent;E=W.parents[1];B=Path('D:/v11');V=next((E/'V16/成片').glob('*V16.mp4'));R=list(csv.reader(next((E/'V12/GitHub发布').glob('*shotlist.csv')).open(encoding='utf-8-sig')))[1:]
sys.path.append(str(E/'试看片/林晓形象复核/起身'))
from base import cap,get,fit,tag,grid
cv.setNumThreads(2)
def put(name,im): (W/(name+'.jpg')).write_bytes(cv.imencode('.jpg',im,[1,93])[1].tobytes())
def crop(z,b,scale=1.6):
 x,y,r,u=b;cx=(x+r)/2;cy=(y+u)/2;w=(r-x)*scale;h=(u-y)*scale;return z[max(0,int(cy-h/2)):min(1080,int(cy+h/2)),max(0,int(cx-w/2)):min(1920,int(cx+w/2))]
def glance():
 c=cap(V);groups=[];diag={};tr=gaussian_filter1d(np.load(E/'试看片/室友与走位修订/近景/观测.npy'),.77,axis=0);m=[]
 for start in range(0,66,11):
  row=[]
  for j in range(start,min(start+11,66),2):
   z=get(c,608+j);row.append(tag(fit(crop(z,tr[j,:4],2.2),193,188),j+608))
  m.append(np.hstack(row))
 put('第26秒陈瑶逐格',np.vstack(m));
 for n in range(43):
  s,e=map(int,R[n][2:4]);need=set(np.linspace(s,e,7).round().astype(int));prev=None;prev2=None;ds=[];trip=[];sm=[];old=None
  for t in range(s,e+1):
   z=get(c,t);sml=cv.resize(z,(352,198),interpolation=cv.INTER_AREA);g=cv.cvtColor(sml,cv.COLOR_BGR2GRAY).astype('f')
   if prev is not None:ds.append(round(float(abs(g-prev).mean()),3))
   if prev2 is not None:
    er=np.abs(g+prev2-2*prev);trip.append([t-1,round(float(np.quantile(er,.99)),2),round(float(er.mean()),3)])
   if t in need:sm.append(tag(fit(z,252,143),t))
   prev2,prev=prev,g
  groups.append(np.hstack(sm));diag[n]={'区间':[s,e+1],'相邻差':ds,'三帧变化':trip}
  if len(groups)==8 or n==42:put('分镜复看'+str(n+1-len(groups)),np.vstack(groups));groups=[]
  print(n,end=' ',flush=True)
 (W/'时间连续性.json').write_text(json.dumps(diag,ensure_ascii=False),'utf8');c.release()
if __name__=='__main__':glance()
