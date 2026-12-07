from realtime import *
def go():
 cv2.setNumThreads(1);dest=D/'下唇接缝排查';dest.mkdir(exist_ok=True);v=cv2.VideoCapture(str(V),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);rows=[]
 for row in ROWS:
  n=int(row[0]);lo=int(row[2]);L=int(row[3])-lo+1;tr=PROJECT/f'V12/对白画面/轨迹{n}.npz'
  if not row[6] or not tr.is_file():continue
  vals=np.load(tr);tabs=[dict(zip(vals['t'+k[1:]],vals[k])) for k in vals.files if k.startswith('q')];v.set(1,lo);best={}
  for t in range(L):
   if t%3:v.grab();continue
   ok,f=v.read();assert ok
   for k,ta in enumerate(tabs):
    if t not in ta:continue
    q=ta[t];p=(q[52]+q[61])/2;w=np.linalg.norm(q[52]-q[61]);cx,cy=np.int32(p);x0=max(0,int(cx-w*.77));x1=min(1920,int(cx+w*.77));y0=max(0,int(cy+w*.08));y1=min(1080,int(cy+w*.87))
    if w<41 or x1-x0<45 or y1-y0<20:continue
    g=cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype('f');g=cv2.GaussianBlur(g,(3,3),.55)
    dy=g[2:]-g[:-2];ky=round(w*.48);dy0=cv2.blur(dy,(ky,1));dy1=cv2.blur(dy,(ky,9));strength=abs(dy0-dy1);left=ky//2+1;right=g.shape[1]-left-1
    if right<=left:continue
    strength[:4]=strength[-4:]=0;dm=strength[:,left:right];_,val,_,pos=cv2.minMaxLoc(dm);xx=pos[0]+left+x0;yy=pos[1]+y0+1
    if k in best and val<best[k][0]:continue
    x=max(0,int(cx-w*1.3));y=max(0,int(cy-w*.83));roi=f[y:min(1080,int(cy+w*1.25)),x:min(1920,int(cx+w*1.3))].copy()
    display=cv2.resize(roi,(228,148));pt=(int((xx-x)*228/roi.shape[1]),int((yy-y)*148/roi.shape[0]));cv2.line(display,(pt[0]-44,pt[1]),(pt[0]-32,pt[1]),(10,240,255),1);cv2.line(display,(pt[0]+32,pt[1]),(pt[0]+44,pt[1]),(10,240,255),1);cv2.putText(display,f'{n}/{t} {val:.1f}',(2,12),0,.44,(0,255,50),1)
    best[k]=(val,t,display)
  for k,(val,t,im) in best.items():rows.append([round(val,1),n,k,t,im])
 v.release();rows.sort(key=lambda r:-r[0])
 for i in range(0,len(rows),15):
  page=[r[-1] for r in rows[i:i+15]]
  while len(page)%3:page.append(np.zeros_like(page[0]))
  storeimg(dest/f'核对{i:03}.jpg',np.vstack([np.hstack(page[j:j+3]) for j in range(0,len(page),3)]))
 (dest/'排序.json').write_text(json.dumps([r[:4] for r in rows]),'utf8');print([r[:4] for r in rows[:14]])
if __name__=='__main__':go()
