from a18 import *
def clean():
 nm=D/'陈瑶镜框身份91.json';rows=rd(nm);c=getc(V)
 for x in rows:
  a,b=x['x'],x['y'];fu=Path(x['文件']);pa=im(fu);h,w=pa.shape[:2]
  if a<16:
   src=get(c,x['帧']);pa[:,:16-a]=src[b:b+h,a:16];fu.write_bytes(cv.imencode('.png',pa,[16,2])[1].tobytes())
 r=next(x for x in rows if x['帧']==9663);z=get(c,9663);n=get(c,9664);x,y=r['x'],r['y'];p=im(Path(r['文件']));h,w=p.shape[:2];diff=np.zeros_like(z,dtype='f');diff[y:y+h,x:x+w]=p.astype('f')-z[y:y+h,x:x+w].astype('f')
 tmp=z[757:811,44:64];ref=n[743:834,10:55];v=cv.matchTemplate(ref,tmp,cv.TM_CCOEFF_NORMED);_,cc,_,xy=cv.minMaxLoc(v);dx=xy[0]+10-44;dy=xy[1]+743-757;assert -45<dx<-13 and abs(dy)<12,(dx,dy,cc);xp=8;yp=701;w=72;h=180;sh=cv.warpAffine(diff,np.float32([[1,0,dx-xp],[0,1,dy-yp]]),(w,h),flags=cv.INTER_LINEAR);sh[:,:16-xp]=0;pa=np.uint8(np.clip(np.rint(n[yp:yp+h,xp:xp+w].astype('f')+sh),0,255));fn=D/'白衫陈瑶91/9664出画.png';fn.write_bytes(cv.imencode('.png',pa)[1].tobytes());last={'帧':9664,'x':xp,'y':yp,'文件':str(fn)};wr(D/'陈瑶镜框身份91含出画.json',rows+[last]);print(dx,dy,cc)
if __name__=='__main__':clean()
