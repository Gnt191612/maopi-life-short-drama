from base17 import *
from functools import lru_cache
D=HERE/'门外唇线';D.mkdir(exist_ok=True)
class Inspect:
 def __init__(self):
  self.capture=cap(V);self.data={int(s[0]):s[1:] for s in load(HERE/'门外位置.json')};self.flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM);self.flow.setFinestScale(0)
 @lru_cache(maxsize=5)
 def read(self,t):return rd(self.capture,t)
 def view(self,t):
  x,y,u,v,ey,cx=self.data[t];w=u-x;h=v-y
  bw=int(.53*w);bh=int(.25*h);sx=int(cx)-bw;sy=int(ey)-bh
  wid=bw*2;hei=bh*2
  def affine(fr):
   img=self.read(t);nei=self.read(fr);cur,oth=[cv.resize(cv.cvtColor(z,cv.COLOR_BGR2GRAY),None,fx=.5,fy=.5,interpolation=cv.INTER_AREA) for z in (img,nei)]
   mask=np.zeros(cur.shape,'u1');cv.ellipse(mask,tuple(np.int32([(x+w*.45)/2,(y+h*.44)/2])),tuple(np.int32([w*.38/2,h*.50/2])),0,0,360,255,-1)
   cv.rectangle(mask,(round((cx-w*.26)/2),round((ey-h*.11)/2)),(round((cx+w*.4)/2),round((ey+h*.18)/2)),0,-1)
   pt=cv.goodFeaturesToTrack(cur,150,.001,4,mask=mask);st,p1,_=cv.calcOpticalFlowPyrLK(cur,oth,pt,None,winSize=(27,27),maxLevel=3);rev,p2,_=cv.calcOpticalFlowPyrLK(oth,cur,st,None,winSize=(27,27),maxLevel=3)
   valid=(p1.ravel()>0)&(p2.ravel()>0)&(np.linalg.norm((pt-rev).reshape(-1,2),axis=1)<1.5)
   A,ok=cv.estimateAffinePartial2D(st[valid],pt[valid],method=cv.RANSAC,ransacReprojThreshold=1.6);assert A is not None and ok.sum()>=5
   A[:,2]=A[:,2]*2-[sx,sy];return cv.warpAffine(nei,A,(wid,hei),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  a=affine(t-1);b=affine(t+1);curr=self.read(t)[sy:sy+hei,sx:sx+wid];g1,g2=[cv.cvtColor(z,cv.COLOR_BGR2GRAY) for z in (a,b)]
  f=self.flow.calc(g1,g2,None);g=self.flow.calc(g2,g1,None);X,Y=np.meshgrid(np.arange(wid,dtype='f'),np.arange(hei,dtype='f'));uv=np.dstack([X,Y])
  def mid(im,fl):
   q=uv-.5*fl;q=uv-.5*cv.remap(fl,q,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE);return cv.remap(im,q,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  aa=mid(a,f);bb=mid(b,g);inter=cv.addWeighted(aa,.5,bb,.5,0);err=cv.absdiff(aa,bb).max(2);weight=cv.GaussianBlur(np.clip((err.astype('f')-9)/17,0,1),(5,5),0)
  inter=np.rint(inter*(1-weight[:,:,None])+aa*weight[:,:,None]).astype('u1')
  # 唇角及外轮廓以相邻真实呼吸动作投影衔接，鼻尖和脸部表情保留。
  ellipse=((X-(cx-sx+w*.04))/(w*.33))**2+((Y-(ey-sy+h*.02))/(h*.15))**2
  wall_gate=cv.GaussianBlur(np.clip((185-curr[:,:,0].astype('f'))/26,0,1),(5,5),1.1);alp=np.clip((1.02-ellipse)/.47,0,1)*wall_gate;res=np.rint(curr*(1-alp[:,:,None])+inter*alp[:,:,None]).astype('u1')
  return sx,sy,(a,curr,b,res,aa,bb),alp
def run():
 it=Inspect();cards=[];stats=[];rows=[];work=set(int(i) for i in sys.argv[2:])
 for t in range(4156,4172):
  sx,sy,ims,mask=it.view(t);a,cur,b,res,aa,bb=ims
  def product(z):
   h,w=z.shape[:2];return cv.resize(z[round(h*.15):round(h*.88),round(w*.15):round(w*.92)],(165,100))
  cards.append(np.hstack([tag(product(z),str(t)+' '+k) for z,k in zip(ims[:4],['A','current','B','proposed'])]))
  def dist(z,u):return round(float(cv.absdiff(z,u).mean(2)[mask>.6].mean()),2)
  stats.append([t,dist(cur,res),dist(aa,bb),dist(a,b)])
  if t in work:
   path=D/f'{t}.png';path.write_bytes(cv.imencode('.png',res)[1].tobytes());rows.append({'帧':t,'x':sx,'y':sy,'文件':str(path)})
 save(HERE/'窗外唇线逐帧四列.jpg',np.vstack(cards));dump(HERE/'唇线动作测量.json',stats);print(stats)
 if rows:
  f=HERE/'门外唇颌局部.json';dump(f,rows);dump(HERE/'门外定稿.json',{'片段':[],'补片':[str(f)],'核查':[{'镜':42,'修订帧':[r['帧'] for r in rows],'理由':'转身坐下时下唇极短往返，沿同镜两侧原帧修复。'}]})
if __name__=='__main__':run()

