from base17 import *
from scan17 import detector
def nativ(z):
 h,w=z.shape[:2];x,y,u,v=np.rint(np.array([.14,0,.965,.78])*[w,h,w,h]).astype(int);return cv.copyMakeBorder(cv.resize(z[y:v,x:u],(1890,1080),interpolation=cv.INTER_CUBIC),0,0,14,16,cv.BORDER_CONSTANT)
def check():
 s=cap('D:/v11/build/cloud_out/final_fun/real/s04_00_0362.mp4');c=cap(V);d=detector();rows=[];boxdata=[];mask=PRE.parent/'前段/门口人物'
 for t in range(4136,4219):
  a=rd(c,t);b=nativ(rd(s,t-4100));bb,k=d.detect(cv.resize(a,(768,432))); 
  if len(bb)==0:continue
  idx=np.argmax(bb[:,4]);x,y,u,v=bb[idx,:4]*2.5;kp=k[idx]*2.5;w=u-x;h=v-y;ey=(kp[3,1]+kp[4,1])/2;cx=(kp[3,0]+kp[4,0])/2
  sl=np.s_[max(0,int(ey-.25*h)):min(1080,int(ey+.27*h)),int(cx-.35*w):min(1920,int(cx+.54*w))]
  if not a[sl].size:continue
  mp=mask/f'{t-4100:03d}.png';m=nativ(cv.resize(cv.imdecode(np.fromfile(mp,'u1'),0), (round(s.get(3)),round(s.get(4))))) if mp.exists() else np.zeros(a.shape[:2],'u1')
  boxdata.append([t,x,y,u,v,ey,cx])
  if 4158<=t<=4170 or t in (4141,4150,4176,4186,4198,4210):
   rows.append(np.hstack([tag(cv.resize(im[sl],(170,122)),f'{t} {nm}') for im,nm in [(b,'source'),(a,'V16'),(cv.cvtColor(m,cv.COLOR_GRAY2BGR),'alpha')]]))
 save(HERE/'门外原始嘴颌与抠像.jpg',grid(rows,2));dump(HERE/'门外位置.json',[[int(r[0]),*[float(x) for x in r[1:]]] for r in boxdata]);s.release();c.release()
if __name__=='__main__':check()
