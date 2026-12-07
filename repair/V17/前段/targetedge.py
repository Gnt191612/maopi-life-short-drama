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
 right=smoothclip((X-k[1,0]-4)/9);upper=smoothclip((11-er)/15);left=smoothclip((k[0,0]-45-X)/13)
 # 只在眼外上方和耳外侧取实际墙面，小范围避开下方的肩和领口。
 wa=right*upper+left*smoothclip((30-er)/18);wa=np.clip(wa,0,1);v0=np.float32(z)+(np.float32(bkz)-z)*wa[:,:,None]
 if j>=25:
  # 耳垂下方轮廓以本帧本人的干净颈缘为下端，源镜颈部给出阴影质地。左侧墙从同一行取色。
  ye=q[1,1]+40;yb=q[0,1]-6;dy=np.clip((Y-ye)/(yb-ye),0,1);edge=bx-8+9*dy;d=X-edge
  a=smoothclip((Y-ye)/7)*smoothclip((yb+3-Y)/7)*smoothclip((d+32)/7)*smoothclip((22-d)/9)*smoothclip((j-24)/4)
  org=v['org'].astype('f');src=v['raw'].astype('f');r=np.arange(512);ln=int(round(bx));floor=np.median(org[:,max(0,ln-76):ln-52],1);refspot=(X>edge+19)&(X<edge+42)&(Y>ye+8)&(Y<yb-3);off=np.clip(np.median((z-src)[refspot],axis=0),-53,53);fg=np.clip(src+off,0,255);sil=smoothclip((d+1.8)/3.8);expected=fg*sil[:,:,None]+floor[:,None,:]*(1-sil[:,:,None]);v0=v0*(1-a[:,:,None])+expected*a[:,:,None]
 return np.uint8(np.clip(np.rint(v0),0,255))
def robust(j,data,stage):
 v=data[j];z=stage[j].astype('f');k=v['kp'];q=v['pts'];ey=k[:2].mean(0);h=max(60,q[0,1]-ey[1]);sibs=[i for i in range(max(0,j-4),min(66,j+5)) if i!=j];vs=np.stack([align(z,stage[i],v,data[i]).astype('f') for i in sibs]);median=np.median(vs,axis=0);mad=np.median(np.abs(vs-median),axis=0);err=np.maximum(abs(z-median)-1.8*mad,0).max(2);gb=cv.GaussianBlur(err,(0,0),1.28);roi=smoothclip((k[0,0]-24-X)/13)+smoothclip((X-k[1,0]-4)/8);roi=np.clip(roi,0,1)*smoothclip((Y-ey[1]+1.14*h)/11)*smoothclip((ey[1]+.98*h-Y)/10)
 cnt,lab,st,_=cv.connectedComponentsWithStats(((gb>7.0)&(roi>.18)).astype('u1'));mask=np.zeros((512,512),'u1')
 for i,s in enumerate(st[1:],1):
  if s[4]>8:mask[lab==i]=1
 a=cv.GaussianBlur(cv.dilate(mask,np.ones((5,5),'u1')).astype('f'),(0,0),1.3)*roi*smoothclip((gb-2.5)/7.5)
 return np.uint8(np.clip(np.rint(z*(1-a[:,:,None])+median*a[:,:,None]),0,255))
def main(mode):
 data=[dict(np.load(dst/f'{j:03d}.npz')) for j in range(66)];bxs=gaussian_filter1d(np.array([nx(v) for v in data]),1.4);base=[prep(j,v,bxs[j]) for j,v in enumerate(data)];cleaned=[robust(j,data,base) for j in range(66)];pan=[];tiles=[];metrics=[]
 for j,v in enumerate(data):
  if j in [8,9,10,11,16,24,33,45,52,55,56,57,58,59,65]:
   t=j+608;pan.append(np.hstack([tag(fit(g,218,218),t) for g in [v['z'],cleaned[j]]]))
   slices=(np.s_[201:350,53:171],np.s_[148:285,272:367]);b=[]
   for g in [v['z'],cleaned[j]]:
    for sl in slices:b.append(fit(g[sl],130,145))
   tiles.append(tag(np.hstack(b),t))
 put('两耳时序修订',grid(pan,3));put('耳下及发梢细查',grid(tiles,2))
 if mode=='试':return
 c=cap(V);dp=W/'近景补片';dp.mkdir(exist_ok=True);rows=[];H=[]
 for j,v in enumerate(data):
  t=608+j;im=get(c,t);out=pr.restore(im,v['z'],v['A'],cleaned[j]);ys,xs=np.where(np.any(im!=out,axis=2))
  if not len(xs):continue
  x,r=int(xs.min()),int(xs.max()+1);y,b=int(ys.min()),int(ys.max()+1);pat=out[y:b,x:r];p=dp/f'{t}.png';p.write_bytes(cv.imencode('.png',pat,[cv.IMWRITE_PNG_COMPRESSION,3])[1].tobytes());assert np.array_equal(pat,cv.imdecode(np.fromfile(p,'u1'),1));rows.append({'帧':t,'x':x,'y':y,'文件':str(p)})
 c.release();(W/'陈瑶近景定位.json').write_text(json.dumps(rows,ensure_ascii=False),'utf8');print(len(rows),'修后逐帧回读')
main(sys.argv[1])
