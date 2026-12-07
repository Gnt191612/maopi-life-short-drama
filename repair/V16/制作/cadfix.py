from film import *
def midpair(a,b,cur,flow):
 size=(960,540);gx,gy=np.meshgrid(np.arange(960,dtype='f'),np.arange(540,dtype='f'));xy=np.dstack([gx,gy]);sm=[cv.resize(cv.cvtColor(im,cv.COLOR_BGR2GRAY),size,interpolation=cv.INTER_AREA) for im in (a,b)]
 f,g=flow.calc(sm[0],sm[1],None),flow.calc(sm[1],sm[0],None)
 def rem(im,where):return cv.remap(im,where,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 def inv(vec):
  pos=xy-vec*.5
  return xy-.5*rem(vec,pos)
 p,q=inv(f),inv(g)
 va=rem(f,p);vb=rem(g,q);mismatch=np.linalg.norm(va+vb,axis=2)
 origin=np.dstack(np.meshgrid(np.arange(1920,dtype='f'),np.arange(1080,dtype='f')))
 a2=rem(a,origin+cv.resize((p-xy)*2,(1920,1080)));b2=rem(b,origin+cv.resize((q-xy)*2,(1920,1080)))
 phot=cv.resize(cv.absdiff(a2,b2).max(2),(960,540),interpolation=cv.INTER_AREA)
 amp=np.maximum(np.linalg.norm(va,axis=2),np.linalg.norm(vb,axis=2))
 # 只在前后向位移吻合、两份投影相合的区域移动画面；显露的背景保留原像素。
 w=np.clip((34-phot)/22,0,1)*np.clip(1-(mismatch-.25)/(1.3+amp*.035),0,1)
 w*=np.clip((amp-.05)/.25,0,1)
 w=cv.resize(cv.GaussianBlur(w,(5,5),.8),(1920,1080));mean=.5*(a2.astype('f')+b2.astype('f'))
 lum=cv.cvtColor(cur,cv.COLOR_BGR2GRAY);glyph=((lum>175)&(cv.erode(lum,np.ones((5,5),'u1'))<95)).astype('u1');glyph[160:865]=0
 safe=cv.dilate(glyph,np.ones((11,11),'u1'));w*=1-cv.GaussianBlur(safe.astype('f'),(7,7),1.2)
 z=np.clip(np.rint(cur+(mean-cur)*w[:,:,None]),0,255).astype('u1');return z
def go():
 c=cap(V);dst=HERE/'帧间补片';dst.mkdir(exist_ok=True);flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);flow.setFinestScale(1);rows=[];log=[];proof=[]
 for ix,t,*rest in load(HERE/'单帧停顿候选.json'):
  a=rd(c,t-1);orig=rd(c,t);b=rd(c,t+1);z=midpair(a,b,orig,flow)
  def metric(u,v):return float(cv.absdiff(cv.resize(u,(480,270),interpolation=cv.INTER_AREA),cv.resize(v,(480,270),interpolation=cv.INTER_AREA)).mean())
  before,span,first,second=metric(a,orig),metric(a,b),metric(a,z),metric(z,b)
  if not (first>before*1.8 and .18<first/max(.01,span)<.70 and second<.88*span):continue
  dif=cv.absdiff(z,orig).max(2);yy,xx=np.where(dif>0);x=max(0,xx.min()-6);y=max(0,yy.min()-6);u=min(1920,xx.max()+7);v=min(1080,yy.max()+7);p=dst/f'{t:05}.png'
  p.write_bytes(cv.imencode('.png',z[y:v,x:u],[16,2])[1].tobytes())
  rows.append({'帧':t,'x':int(x),'y':int(y),'文件':str(p)})
  log.append([ix,t,*[round(f,3) for f in (before,span,first,second)]])
  if len(rows)%12==1:
   ims=[tag(cv.resize(q,(230,129)),f'{t} {k}') for k,q in zip('ABMC',[a,orig,z,b])];proof.append(np.hstack(ims))
 c.release()
 dump(HERE/'帧间候选清单.json',rows);dump(HERE/'单帧修复测量.json',log)
 if proof:save(HERE/'动作插帧抽查.jpg',np.vstack(proof))
 print('通过运动一致性检查的数量',len(rows),'涉及镜头',len(set(i[0] for i in log)),flush=True)
if __name__=='__main__':go()
