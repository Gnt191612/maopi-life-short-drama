from teacher18 import *
def run():
 j=9898;rows=load(D/'王老师局部.json');ks=np.load(D/'主讲老师轨迹.npz')['k'];c=cap(MOV);bl=[];cc=[]
 for t in [9897,9898,9899]:
  im=rd(c,t);r=rows[t-start];x,y=r['x'],r['y'];p=cv.imdecode(np.fromfile(r['文件'],'u1'),1);h,w=p.shape[:2];im[y:y+h,x:x+w]=p;M=estimate_norm(ks[t-start],image_size=128)*2;cc.append(cv.warpAffine(im,M,(256,256),borderMode=cv.BORDER_REPLICATE));bl.append((im,M,r,p))
 c.release();a,curr,b=cc;g1,g2=[cv.cvtColor(u,cv.COLOR_BGR2GRAY) for u in (a,b)];flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM);flow.setFinestScale(0);xy=np.dstack(np.meshgrid(np.arange(256,dtype='f'),np.arange(256,dtype='f')))
 def midway(im,f):
  q=xy-.5*f
  for n in range(2):q=xy-.5*cv.remap(f,q,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  return cv.remap(im,q,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 aa=midway(a,flow.calc(g1,g2,None));bb=midway(b,flow.calc(g2,g1,None))
 # 两端对齐后沿清晰的嘴鼻轮廓交接，同时顺接原镜亮度变化。
 err=cv.GaussianBlur(cv.absdiff(aa,bb).mean(2).astype('f'),(5,5),1.1);wt=.5+.50*ease((err-7)/14)
 tgt=aa*wt[:,:,None]+bb*(1-wt[:,:,None]);delta=tgt-curr
 delta-=.55*cv.GaussianBlur(delta,(0,0),28)
 im,m,r,p=bl[1];x,y=r['x'],r['y'];h,w=p.shape[:2];kp=cv.transform(ks[j-start][None],m)[0];X,Y=xy[:,:,0],xy[:,:,1]
 mask=ease((1-((X-kp[2,0])/90)**2-((Y-(kp[2,1]+4))/102)**2)/.30)
 inv=cv.invertAffineTransform(m);inv[:,2]-=[x,y];d=cv.warpAffine(delta*mask[:,:,None],inv,(w,h));v=np.uint8(np.clip(np.rint(p.astype('f')+d),0,255))
 new=im.copy();new[y:y+h,x:x+w]=v;prop=cv.warpAffine(new,m,(256,256))
 save(D/'讲台转接三帧修复.jpg',np.hstack([tag(z,l) for z,l in zip((a,curr,prop,b),('9897','9898 before','9898 corrected','9899'))]))
 if '采用' in sys.argv:
  outp=out/'9898_转接.png';outp.write_bytes(cv.imencode('.png',v)[1].tobytes());rows[j-start]=dict(r,文件=str(outp));dump(D/'王老师接镜修订.json',rows)
if __name__=='__main__':run()

