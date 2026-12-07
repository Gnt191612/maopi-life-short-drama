from captionfix import *
n=68;s=int(ROWS[n][2]);dat=np.load(PROJECT/f'V12/对白画面/轨迹{n}.npz')
caps=[capture(V)]+[capture(Path('build/cloud_out')/z/(ROWS[n][1]+'.mp4')) for z in ['final_fun/real','pulled_fun']];sf=cv.SIFT_create(1800,contrastThreshold=.013)
def affine(ref,tar):
 def det(z):
  return sf.detectAndCompute(cv.resize(cv.cvtColor(z,cv.COLOR_BGR2GRAY),(960,540)),None)
 k,u=det(ref);b,v=det(tar);ms=[a for a,c in cv.BFMatcher().knnMatch(u,v,2) if a.distance<.72*c.distance];p=np.float32([k[m.queryIdx].pt for m in ms])*2;qq=np.float32([b[m.trainIdx].pt for m in ms])*2;M,ok=cv.estimateAffinePartial2D(p,qq,method=cv.RANSAC,ransacReprojThreshold=4);return M,int(ok.sum())
seq=[]
for t,k in [(18,1),(24,1),(30,1),(38,0),(52,0),(66,0),(94,0),(133,0)]:
 q=dat['q'+str(k)][list(dat['t'+str(k)]).index(t)];cx,cy=(q[52]+q[61])/2;w=np.linalg.norm(q[52]-q[61]);xs=np.s_[max(0,int(cy-w*.88)):min(1080,int(cy+w*1.65)),max(0,int(cx-w*1.35)):min(1920,int(cx+w*1.35))]
 imgs=[]
 for i,cap in enumerate(caps):
  cap.set(1,t+(s if i==0 else 0));ok,im=cap.read();assert ok
  if i==0:base=im
  else:
   im=full(im);M,count=affine(im,base);im=cv.warpAffine(im,M,(1920,1080),flags=cv.INTER_CUBIC);print(t,i,count,np.round(M,2).tolist(),flush=True)
  im=cv.resize(im[xs],(240,162));cv.putText(im,str((t,i)),(3,13),0,.4,(50,255,240),1);imgs.append(im)
 seq.append(np.hstack(imgs))
storeimg(D/'跑道下巴配准.jpg',np.vstack(seq))

