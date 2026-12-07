from a18 import *
from scipy.ndimage import median_filter,gaussian_filter1d
DATA=rd(D/'角色原位.json')
cfg={90:(.50,.52,1),91:(.16,.64,0),92:(.49,.53,1),103:(.50,.50,1),123:(.37,.52,0),127:(.23,.47,0)}
def ocular(im):
 k=face(im);return k
def nearest(s,j,bb):
 if s==91:return min(bb,key=lambda v:v[0][0]) if len(bb)>=2 else None
 if s in (123,127):
  real=[v for v in bb if v[0][2]-v[0][0]>55 and 290<v[0][0]<900 and 240<v[0][1]<490];return min(real,key=lambda v:v[0][0]) if real else None
 return min(bb,key=lambda v:abs((v[0][0]+v[0][2])/2-952))
def scan(s):
 a,b=map(int,rows[s][2:4]);c=getc(V);key=rows[s][1];o=getc(raw/'pulled_fun'/f'{key}.mp4');ref=DATA;ts=range(b-a+1);sn=[];example=[]
 times=np.linspace(1,b-a-1,5).astype(int)
 for j in ts:
  z=get(c,a+j);dd=get(o,min(j,int(o.get(7))-1));H,W=dd.shape[:2];G=np.diag([1890/W,1080/H,1.]);G[0,2]=15
  if s==91 and j>90:break
  if s in (91,123) or j%5==0 or not sn:
   down=cv.resize(z,(1280,720));box,kps=det.detect(down);zs=[[b[:4]*1.5,p*1.5] for b,p in zip(box,kps)];pick=nearest(s,j,zs) if zs else None
   if pick is None:
    if s==91:break
    if not sn:continue
   else:bbox,eyes=pick
  if not sn and ('bbox' not in locals()):continue
  p=lm(z,bbox);bb=np.r_[trans(bbox[None,:2],np.linalg.inv(G)[:2])[0],trans(bbox[None,2:4],np.linalg.inv(G)[:2])[0]];d=lm(dd,bb)
  kp=p[[38,92,86,52,61]].copy();dst=pp(z,kp);kp0=trans(d,G[:2])[[38,92,86,52,61]];src=pp(dd,kp0)@G
  U=warp(z,dst,182,138);O=warp(dd,src,182,138);sn.append([a+j,bbox.tolist(),p.tolist(),d.tolist(),dst.tolist(),src.tolist(),G.tolist()])
  if j in times or j in [10,25,53]:
   dt=np.hstack([U,O]);cv.putText(dt,str(a+j),(2,14),0,.4,(100,230,255),1);example.append(dt)
 if example:write(f'眼部原位对照{s}.jpg',np.vstack(example))
 wr(D/f'眼部坐标{s}.json',sn);print(s,len(sn),'frame',sn[0][0],sn[-1][0],flush=True)
if __name__=='__main__':
 for x in sys.argv[1:]:scan(int(x))



