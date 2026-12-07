from edges import *
from scipy.ndimage import distance_transform_edt,median_filter
from collections import Counter
Y,X=np.mgrid[:512,:512].astype('f')
def oldlabels():
 import head
 head.PS=pr.session(pr.MROOT/'bisenet_resnet_34.onnx')
 for j in range(66):
  a=np.load(dst/f'{j:03d}.npz');b=pr.seg(a['org']);(dst/f'旧人{j:03d}.png').write_bytes(cv.imencode('.png',b)[1].tobytes())
def wall(z,l,x,y):
 occ=np.isin(l,list(range(1,19))).astype('u1');occ=cv.morphologyEx(occ,cv.MORPH_CLOSE,np.ones((13,13),'u1'));occ=cv.dilate(occ,np.ones((17,17),'u1'));bg=z.astype('f');soft=cv.GaussianBlur(bg,(0,0),3.)
 # 各行采用同侧、离脸最近的真实墙面，以保留墙面透视和灯带的明暗走向。
 keep=(occ==0);YY=np.arange(512)[:,None];xx=np.broadcast_to(np.arange(512)[None],(512,512))
 left=np.maximum.accumulate(np.where(keep,xx,-1),axis=1);right=np.minimum.accumulate(np.where(keep,xx,512)[:,::-1],axis=1)[:,::-1];lx=np.clip(left-4,0,511);rx=np.clip(right+4,0,511);a=soft[YY,lx];b=soft[YY,rx];outside=np.where((X<x)[:,:,None],a,b);miss=(left==-1)&(X<x)|(right==512)&(X>=x);outside[miss]=soft[miss];out=np.where(occ[:,:,None]>0,outside,bg);return cv.GaussianBlur(out,(0,0),1.2),occ
def clean(j,v,base):
 z=v['z'];old=v['org'];alpha=v['al'].astype('f')/255;kp=v['kp'];q=v['pts'];eye=kp[:2].mean(0);x,y=eye;hd=max(55,q[0,1]-y);tl=cv.imdecode(np.fromfile(dst/f'旧人{j:03d}.png','u1'),0);bk,oc=wall(old,tl,x,y);bdry=cv.dilate((alpha>.18).astype('u1'),np.ones((7,7),'u1'));dist=distance_transform_edt(1-bdry);core=cv.GaussianBlur(np.clip((dist-1.0)/4.0,0,1).astype('f'),(0,0),1.0)
 spread=np.clip(1-(dist-35)/24,0,1);top=np.clip((Y-(y-.65*hd))/8,0,1);bottom=np.clip(((y+.93*hd)-Y)/10,0,1)
 # 头发、镜片、耳垂和正转侧的脸型均由同期演员轮廓保护；只清理露在其外的旧光线与色块。
 score=np.max(abs(bk-z),axis=2);hit=np.clip((cv.GaussianBlur(score,(0,0),1.5)-4)/8,0,1);mask=core*spread*top*bottom*hit;mask=cv.GaussianBlur(mask,(0,0),.65)
 out=np.uint8(np.rint(z*(1-mask[:,:,None])+bk*mask[:,:,None]));return out,mask
def align(z,old,v,vref):
 M=pr.sim(vref['pts'],v['pts']);return cv.warpAffine(old,M,(512,512),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT101)
def temporal(j,data,first):
 v=data[j];z=first[j].astype('f');eye=v['kp'][:2].mean(0);h=max(52,v['pts'][0,1]-eye[1]);face=np.zeros((512,512),'u1');cv.fillConvexPoly(face,cv.convexHull(np.rint(v['pts']).astype('i')),1);fac=cv.erode(face,np.ones((9,9),'u1'));ab=(v['al']>100).astype('u1');near0=cv.dilate(ab,np.ones((49,49),'u1'))-cv.erode(ab,np.ones((45,45),'u1'))
 if j<1 or j>64:return first[j],np.zeros_like(z[:,:,0])
 p=align(z,first[j-1],v,data[j-1]).astype('f');n=align(z,first[j+1],v,data[j+1]).astype('f');target=(p+n)*.5
 ep=z-p;en=z-n;same=np.maximum(np.sign(ep)*np.sign(en),0);bias=np.maximum(abs(z-target)-abs(p-n)*.66,0)*same;hot=np.max(cv.GaussianBlur(bias,(0,0),1.12),axis=2);tag=(hot>8.8).astype('u1');tag*=near0*(1-fac);tag[(Y<eye[1]-1.7*h)|(Y>eye[1]+.98*h)]=0
 cnt,ls,stat,_=cv.connectedComponentsWithStats(tag);ok=np.zeros_like(tag)
 for k,st in enumerate(stat[1:],1):
  if st[4]>=9:ok[ls==k]=1
 a=cv.GaussianBlur(cv.dilate(ok,np.ones((3,3),'u1')).astype('f'),(0,0),1.1);a*=np.clip((hot-3)/8,0,1);return np.uint8(np.clip(np.rint(z*(1-a[:,:,None])+target*a[:,:,None]),0,255)),a
def run(mode):
 if not (dst/'旧人065.png').exists():oldlabels()
 data=[dict(np.load(dst/f'{j:03d}.npz')) for j in range(66)];ab=[clean(j,v,None) for j,v in enumerate(data)];first=[a for a,_ in ab];v2=[temporal(j,data,first)[0] for j in range(66)];gr=[];maskgr=[]
 for j in (3,6,8,10,12,16,19,24,35,45,53,58,62,65):
  v=data[j];z=v['z'];gr.append(np.hstack([tag(fit(c,192,193),j+608) for c in [z,v2[j]]]));maskgr.append(np.hstack([tag(fit(g,192,193),j+608) for g in [z,np.uint8(np.repeat(ab[j][1][:,:,None],3,2)*255)]]))
 put('两耳局部试修',grid(gr,3));put('实际修订软遮罩',grid(maskgr,3))
 if mode=='试':return
 c=cap(V);dp=W/'近景补片';dp.mkdir(exist_ok=True);rows=[]
 for j,v in enumerate(data):
  t=608+j;im=get(c,t);out=pr.restore(im,v['z'],v['A'],v2[j]);diff=np.any(im!=out,axis=2);ys,xs=np.where(diff)
  if len(xs)==0:continue
  l,x=xs.min(),xs.max()+1;u,y=ys.min(),ys.max()+1;pat=out[u:y,l:x];f=dp/f'{t}.png';f.write_bytes(cv.imencode('.png',pat,[cv.IMWRITE_PNG_COMPRESSION,3])[1].tobytes());rr=cv.imdecode(np.fromfile(f,'u1'),1);assert np.array_equal(pat,rr);rows.append({'帧':t,'x':int(l),'y':int(u),'文件':str(f)})
 c.release();(W/'陈瑶近景定位.json').write_text(json.dumps(rows,ensure_ascii=False),'utf8')
if __name__=='__main__':run(sys.argv[1])
