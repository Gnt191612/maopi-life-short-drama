from scan17 import detector
from base17 import *
def go():
 det=detector();c=cap(V);out=[];stats=[];bf=[];prior=None;uv=np.dstack(np.meshgrid(np.arange(288,dtype='f'),np.arange(288,dtype='f')));flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM);flow.setFinestScale(0);cards=[]
 for t in [*range(59,81),*range(107,138)]:
  z=cv.rotate(rd(c,t),cv.ROTATE_90_CLOCKWISE);small=cv.resize(z,None,fx=.45,fy=.45);box,k=det.detect(small);assert k is not None,t
  p=k[box[:,4].argmax()]/.45;M=cv.estimateAffinePartial2D(p,np.float32([[96,125],[187,125],[142,169],[110,208],[174,208]]),method=cv.LMEDS)[0];im=cv.warpAffine(z,M,(288,288),flags=cv.INTER_AREA)
  small=tag(cv.resize(im,(132,132)),str(t));out.append(small)
  gs=cv.cvtColor(im,cv.COLOR_BGR2GRAY);bf.append((t,im,gs))
  if len(bf)<3:continue
  a,b,d=bf[-3:];v=[cv.remap(o[2],uv+flow.calc(b[2],o[2],None),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE).astype('f') for o in [a,d]];c0=b[2].astype('f');dist=np.minimum(abs(c0-v[0]),abs(c0-v[1]))*(np.sign(c0-v[0])==np.sign(c0-v[1]));reg=[(48,178,87,120),(45,235,33,95),(76,212,184,223),(60,230,220,264)]
  vals=[round(float(cv.resize(dist[y:y2,x:x2],(6,4),interpolation=cv.INTER_AREA).max()),2) for x,x2,y,y2 in reg];stats.append([b[0],*vals])
  if max(vals)>2.0:cards.append((max(vals),np.hstack([tag(k[1],str(k[0])) for k in [a,b,d]])))
 c.release();save(HERE/'卧床实际眉眼口颌逐帧.jpg',grid(out,7));dump(HERE/'卧床额眉嘴颌.json',stats)
 if cards:save(HERE/'卧床局部波峰.jpg',np.vstack([k[1] for k in sorted(cards,key=lambda r:-r[0])[:5]]))
 print(sorted(stats,key=lambda r:-max(r[1:]))[:9],flush=True)
if __name__=='__main__':go()
