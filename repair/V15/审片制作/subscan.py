from realtime import *
from collections import defaultdict
def scan():
 out=D/'下脸字幕检查';out.mkdir(exist_ok=True);cap=cv2.VideoCapture(str(V),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);hits=[]
 for row in ROWS:
  n=int(row[0]);s=int(row[2]);L=int(row[3])-s+1; tr=PROJECT/f'V12/对白画面/轨迹{n}.npz'
  if not tr.exists() or not row[6]:continue
  track=np.load(tr);tabs=[dict(zip(track['t'+k[1:]],track[k])) for k in track.files if k.startswith('q')];cap.set(1,s);found={}
  for j in range(L):
   if j%6:cap.grab();continue
   ok,im=cap.read();assert ok
   small=cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA);g=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY);mg=small.min(2);mx=small.max(2);dark=cv2.erode(g,np.ones((5,5),'u1'))
   edge=(mg>178)&(mx-mg<30)&(dark<68);freq=edge.sum(1);ys=np.flatnonzero(freq>40)
   if not len(ys):continue
   for k,tab in enumerate(tabs):
    if j not in tab:continue
    q=tab[j]*.5;chin=np.argmax(q[:33,1]);jaw=q[chin];mc=(q[52]+q[61])*.5
    mask=np.zeros(g.shape,'u1');center=np.int32((jaw+mc)*.5);a,b=int(max(8,np.linalg.norm(q[52]-q[61])*.72)),int(max(6,np.linalg.norm(jaw-mc)*.68))
    cv2.ellipse(mask,center,(a,b),0,0,360,1,-1)
    sel=edge&(mask>0);gated=np.zeros_like(sel);gated[ys]=sel[ys]
    cnt=gated.sum()
    if cnt<9 or (k in found and cnt<found[k][0]):continue
    yy,xx=np.where(gated);thumb=cv2.resize(im,(560,315));cv2.rectangle(thumb,tuple(np.int32((center-[a,b])*560/960)),tuple(np.int32((center+[a,b])*560/960)),(100,240,200),1)
    cut=small[max(0,center[1]-78):min(540,center[1]+78),max(0,center[0]-165):min(960,center[0]+165)]
    if not cut.size:continue
    found[k]=(int(cnt),j,float(np.median(yy)),thumb,cv2.resize(cut,(330,156)))
  for k,(cnt,j,y,im,cut) in found.items():
   p=out/f'{n}_{k}_{j}.jpg';storeimg(p,np.hstack([cv2.resize(im,(277,156)),cut]));hits.append([cnt,n,k,j,round(y*2),str(p)])
 cap.release();hits.sort(reverse=True)
 for st in range(0,len(hits),8):
  line=[]
  for cnt,n,k,j,y,p in hits[st:st+8]:
   im=cv2.imdecode(np.fromfile(p,'u1'),1);cv2.putText(im,f'{n}/{k} +{j} ({cnt})',(2,14),0,.5,(20,255,230),1);line.append(im)
  storeimg(out/f'核对{st:02}.jpg',np.vstack(line))
 (out/'候选.json').write_text(json.dumps(hits,ensure_ascii=False),'utf8');print([(t[:5]) for t in hits[:20]],flush=True)
if __name__=='__main__':scan()
