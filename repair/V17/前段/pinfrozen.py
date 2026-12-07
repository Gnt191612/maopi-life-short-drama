from cleanedge import *
def smoothclip(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def nx(v):
 z=v['z'].astype('i');ys=int(v['pts'][0,1])-11;out=[]
 for y in range(ys-4,ys+5):
  ok=np.where((z[y,50:190,2]-z[y,50:190,0])>40)[0]
  if len(ok):out.append(50+ok[0])
 return np.median(out) if out else 129
def prep(j,v,bx):
 z=v['z'];bkz,oldmask=clean(j,v,None);k=v['kp'];q=v['pts'];ey=k[:2].mean(0);h=max(52,q[0,1]-ey[1]);er=Y-ey[1]
 right=smoothclip((X-k[1,0]-4)/9);upper=smoothclip((-24-er)/12);left=smoothclip((k[0,0]-45-X)/13)
 # 只在眼外上方和耳外侧取实际墙面，小范围避开下方的肩和领口。
 wa=right*upper;wa=np.clip(wa,0,1);v0=z.astype('f')
 if j>=25:
  # 耳垂下方轮廓以本帧本人的干净颈缘为下端，源镜颈部给出阴影质地。左侧墙从同一行取色。
  ye=q[1,1]+40;yb=q[0,1]-13;dy=np.clip((Y-ye)/(yb-ye),0,1);edge=bx-8+9*dy;d=X-edge
  a=smoothclip((Y-ye)/7)*smoothclip((yb+3-Y)/7)*smoothclip((d+32)/7)*smoothclip((22-d)/9)*smoothclip((j-24)/4)
  org=v['org'].astype('f');src=v['raw'].astype('f');r=np.arange(512);ln=int(round(bx));floor=np.median(org[:,max(0,ln-76):ln-52],1);refspot=(X>edge+19)&(X<edge+42)&(Y>ye+8)&(Y<yb-3);off=np.clip(np.median((z-src)[refspot],axis=0),-53,53);fg=np.clip(src+off,0,255);sil=smoothclip((d+3.3)/6.6);expected=fg*sil[:,:,None]+floor[:,None,:]*(1-sil[:,:,None]);v0=v0*(1-a[:,:,None])+expected*a[:,:,None]
 return np.uint8(np.clip(np.rint(v0),0,255))
def guided(j,i,data,stage):
 v=data[j];u=data[i];a=pr.sim(u['pts'],v['pts']);move=lambda x:cv.warpAffine(x,a,(512,512),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT101)
 rg=cv.cvtColor(v['raw'],cv.COLOR_BGR2GRAY);pg=cv.cvtColor(move(u['raw']),cv.COLOR_BGR2GRAY);od=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);od.setFinestScale(1);f=od.calc(rg,pg,None);f=np.clip(f,-22,22)
 return cv.remap(move(stage[i]),X+f[:,:,0],Y+f[:,:,1],cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def regl(z,p,alpha):
 return np.uint8(np.clip(np.rint(z*(1-alpha[:,:,None])+p*alpha[:,:,None]),0,255))
def detail(j,v,data,stage,z):
 # 外耳不与眼睛共用轨迹。相邻实拍的耳头与发梢按照同一时刻原表演光流对齐。
 if j in (8,9,10,15,16,17,24,25,54,55,56,57,58,59):
  if j==9:
   p=guided(j,10,data,stage);a=smoothclip((156-X)/12)*smoothclip((Y-145)/10)*smoothclip((330-Y)/11)*smoothclip((X-35)/10);z=regl(z,p,a)
  if j==10:
   p=guided(j,11,data,stage);a=smoothclip((X-297)/13)*smoothclip((Y-132)/13)*smoothclip((354-Y)/10);z=regl(z,p,a)
  if j in (15,16,17,24,25):
   p=guided(j,19 if j<20 else 26,data,stage);v0=v['kp'][0];a=smoothclip((v0[0]-87-X)/13)*smoothclip((Y-235)/9)*smoothclip((307-Y)/9);dif=np.max(abs(p.astype('f')-z),2);hot=(cv.GaussianBlur(dif,(0,0),1.4)>15).astype('u1');a*=cv.GaussianBlur(cv.dilate(hot,np.ones((5,5),'u1')).astype('f'),(0,0),1.3);z=regl(z,p,a)
 return z
def robust(j,data,stage):
 v=data[j];z=stage[j].astype('f');k=v['kp'];q=v['pts'];ey=k[:2].mean(0);h=max(60,q[0,1]-ey[1]);sibs=[i for i in range(max(0,j-2),min(66,j+3)) if i!=j];vs=np.stack([guided(j,i,data,stage).astype('f') for i in sibs]);median=np.median(vs,axis=0);mad=np.median(np.abs(vs-median),axis=0);err=np.maximum(abs(z-median)-1.8*mad,0).max(2);gb=cv.GaussianBlur(err,(0,0),1.28);roi=smoothclip((k[0,0]-24-X)/13)+smoothclip((X-k[1,0]-4)/8);roi=np.clip(roi,0,1)*smoothclip((Y-ey[1]+1.14*h)/11)*smoothclip((ey[1]+.98*h-Y)/10)
 cnt,lab,st,_=cv.connectedComponentsWithStats(((gb>14.0)&(roi>.18)).astype('u1'));mask=np.zeros((512,512),'u1')
 for i,s in enumerate(st[1:],1):
  if s[4]>13:mask[lab==i]=1
 a=cv.GaussianBlur(cv.dilate(mask,np.ones((5,5),'u1')).astype('f'),(0,0),1.3)*roi*smoothclip((gb-7)/10)
 return detail(j,v,data,stage,np.uint8(np.clip(np.rint(z*(1-a[:,:,None])+median*a[:,:,None]),0,255)))
def finishpin(j,data,base):
 v=data[j];z=base[j].copy();x=v['kp'][:2].mean(0)[0];al=v['al'];ey=v['kp'][:2].mean(0)[1];ro=(al>100);m=np.zeros((512,512),'u1')
 # 清除错误边缘只借本帧同一条墙，保留原墙面的斜影与纹理。
 def flank(left,center,lo,hi):
  nonlocal z
  yy=np.arange(512);valid=(X<x-7) if left else (X>x+8)
  body=ro&valid;bd=np.where(body,X,999 if left else -1).min(1) if left else np.where(body,X,-1).max(1)
  xs=np.arange(512);bad=(bd<8)|(bd>500)
  if not np.any(~bad):return
  bd=np.interp(yy,yy[~bad],bd[~bad]);bd=median_filter(bd,size=5);off=(bd[:,None]-X if left else X-bd[:,None]);vp=smoothclip((Y-lo)/7)*smoothclip((hi-Y)/7)*smoothclip((off+.2)/2.5)*smoothclip((57-off)/15)
  # 非连续背景仅在头部附近局部还原，距离耳或额超过约50像素的床架与房间均不参与。
  far=np.rint(bd+(-55 if left else 55)).astype(int);inds=np.clip(far[:,None]+np.arange(-6,7)[None],0,511);vals=np.median(v['z'][yy[:,None],inds],axis=1);bg=np.broadcast_to(vals[:,None],z.shape).astype('f')
  dif=np.max(abs(z.astype('f')-bg),2);h=(cv.GaussianBlur(dif,(0,0),1.15)>9).astype('u1');h=cv.GaussianBlur(cv.dilate(h,np.ones((7,7),'u1')).astype('f'),(0,0),1.5);z=regl(z,bg,h*vp)
 if 6<=j<=18:
  flank(False,x,ey-100,ey+76)
 if j>=14:
  flank(True,x,ey-50,ey+59);flank(False,x,ey-106,ey-24)
 if j==9:
  # 617左耳骤现矩形，核心为下一帧同一只耳朵。
  a=smoothclip((167-X)/16)*smoothclip((X-45)/12)*smoothclip((Y-109)/19)*smoothclip((299-Y)/13)
  p=guided(j,10,data,base);z=regl(z,p,a)
 if j==10:
  # 仅处理右侧眼外及脸外，眼内、眉峰与嘴线沿用当前位置。
  p=guided(j,11,data,{11:finishpin(11,data,base)});cut=np.interp(Y,[110,165,207,251,289,326,353],[339,327,315,312,305,297,315]);a=smoothclip((X-cut)/13)*smoothclip((406-X)/18)*smoothclip((Y-105)/14)*smoothclip((352-Y)/14)
  z=regl(z,p,a)
 return z
def main(mode):
 data=[dict(np.load(dst/f'{j:03d}.npz')) for j in range(66)];bxs=gaussian_filter1d(np.array([nx(v) for v in data]),1.4);base=[prep(j,v,bxs[j]) for j,v in enumerate(data)];cleaned=[finishpin(j,data,base) for j in range(66)];pan=[];tiles=[];metrics=[]
 for j,v in enumerate(data):
  if j in [8,9,10,11,16,24,33,45,52,55,56,57,58,59,65]:
   t=j+608;pan.append(np.hstack([tag(fit(g,218,218),t) for g in [v['z'],cleaned[j]]]))
   slices=(np.s_[201:350,53:171],np.s_[148:285,272:367]);b=[]
   for g in [v['z'],cleaned[j]]:
    for sl in slices:b.append(fit(g[sl],130,145))
   tiles.append(tag(np.hstack(b),t))
 put('人脸核定修前修后',grid(pan,3));put('人脸核定细查',grid(tiles,2))
 if mode=='试':return
 c=cap(V);dp=W/'人脸核定补片';dp.mkdir(exist_ok=True);rows=[];H=[]
 for j,v in enumerate(data):
  t=608+j;im=get(c,t);out=pr.restore(im,v['z'],v['A'],cleaned[j]);ys,xs=np.where(np.any(im!=out,axis=2))
  if not len(xs):continue
  x,r=int(xs.min()),int(xs.max()+1);y,b=int(ys.min()),int(ys.max()+1);pat=out[y:b,x:r];p=dp/f'{t}.png';p.write_bytes(cv.imencode('.png',pat,[cv.IMWRITE_PNG_COMPRESSION,3])[1].tobytes());assert np.array_equal(pat,cv.imdecode(np.fromfile(p,'u1'),1));rows.append({'帧':t,'x':x,'y':y,'文件':str(p)})
 c.release();(W/'陈瑶人脸核定定位.json').write_text(json.dumps(rows,ensure_ascii=False),'utf8');print(len(rows),'修后逐帧回读')
main(sys.argv[1])








