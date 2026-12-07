from film import *
import functools
from align import native
from scipy.ndimage import gaussian_filter1d
class Retimer:
 def __init__(self,read,ids):
  self.read=functools.lru_cache(maxsize=5)(read);self.ids=list(ids);self.last=None
  self.gx=np.dstack(np.meshgrid(np.arange(672,dtype='f'),np.arange(384,dtype='f')))
  self.flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);self.flow.setFinestScale(0)
 def frame(self,k,n):
  t=k*(len(self.ids)-1)/max(n-1,1);i=int(t);dt=t-i;a=self.read(self.ids[i])
  if dt<.001:return a
  b=self.read(self.ids[i+1])
  if (self.last is None) or self.last[0]!=i:
   s=[cv.resize(cv.cvtColor(v,cv.COLOR_BGR2GRAY),(672,384),interpolation=cv.INTER_AREA) for v in [a,b]]
   self.last=(i,self.flow.calc(s[0],s[1],None),self.flow.calc(s[1],s[0],None))
  f,g=self.last[1:];h,w=a.shape[:2];uv=np.dstack(np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f')))
  def rem(im,q):return cv.remap(im,q,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  def warp(img,flow,d):
   q=self.gx-d*flow;q=self.gx-d*rem(flow,q);delta=cv.resize(q-self.gx,(w,h))*np.float32([w/672,h/384])
   return rem(img,uv+delta)
  u,v=warp(a,f,dt),warp(b,g,1-dt);err=cv.absdiff(u,v).max(2).astype('f');dis=cv.GaussianBlur(np.clip((err-25)/30,0,1),(5,5),1)
  # 遮挡位置优先用最近一侧的实帧投影，避免人物轮廓引出第二条边。
  wv=dt*(1-dis)+(dt>.5)*dis
  return np.rint(u*(1-wv[:,:,None])+v*wv[:,:,None]).astype('u1')
def write(path,frames,offset=None):
 args=[str(F),'-nostdin','-y','-v','error','-f','rawvideo','-pixel_format','bgr24','-video_size','1920x1080','-framerate','24','-i','pipe:0']
 if offset is not None:args+=['-vf',f'setpts=PTS+{offset},subtitles=build/final/tmp/sub.ass:fontsdir=.tools/fonts,setpts=PTS-STARTPTS']
 p=subprocess.Popen([*args,'-an','-c:v','ffv1','-threads','3','-level','3','-pix_fmt','bgr0',str(path)],stdin=subprocess.PIPE,cwd='D:/v11')
 try:
  for z in frames:p.stdin.write(z.tobytes())
 finally:p.stdin.close()
 assert p.wait()==0
def active_ids(read,lo,hi,minimum):
 seq=[];prev=None
 for i in range(lo,hi+1):
  z=cv.resize(read(i),(230,130),interpolation=cv.INTER_AREA)[4:116]
  if prev is None or cv.absdiff(prev,z).mean()>minimum:seq.append(i);prev=z
 return seq
def make63():
 c=cap(V);getter=lambda t:rd(c,t);a=Retimer(getter,active_ids(getter,6355,6420,.25));b=Retimer(getter,active_ids(getter,6449,6501,.075))
 p=HERE/'看完手机转入跑道.mkv';write(p,(a.frame(t,78) if t<78 else b.frame(t-78,69) for t in range(147)));c.release()
 return [6355,6502,str(p)]
def make87():
 p=Path(load(HERE/'冻结镜头原底.json')['87'][0][0]);c=cap(p);orig=cap(V)
 # 对同一画面的两种发行色彩求逐色通道的映射，匹配相邻镜头的暮色。
 xa=[];yb=[]
 for t in [18,21,25,60,64,86,95,102]:
  a=native(rd(c,t));b=rd(orig,t+9160);xa.append(a[50:900:8,50:1870:8].reshape(-1,3));yb.append(b[50:900:8,50:1870:8].reshape(-1,3))
 xa=np.vstack(xa);yb=np.vstack(yb);lut=[]
 for j in range(3):
  xp=[0];yp=[0]
  for k in range(3,252,4):
   mask=(abs(xa[:,j].astype('i')-k)<=2)
   if mask.sum()>12:xp.append(k);yp.append(np.median(yb[mask,j]))
  lut.append(np.rint(np.interp(np.arange(256),xp+[255],np.maximum.accumulate(yp+[255]))).astype('u1'))
 table=np.array(lut).T[None,:,:]
 def get(t):return cv.LUT(rd(c,t),table)
 ids=active_ids(get,38,107,.24);r=Retimer(get,ids);dest=HERE/'周明远告别后走远.mkv'
 write(dest,(native(r.frame(t,81)) for t in range(81)),9217);orig.release();c.release();return [9217,9298,str(dest)]
def make65(m):
 import master12 as src
 c=cap(V);rows={}
 for f in m:
  manifest=load(f)
  for q in manifest:
   t=q['帧']
   if 6502<=t<=6618:rows.setdefault(t,[]).append((q['x'],q['y'],Path(f).parent/q['文件']))
 def get(t):
  z=rd(c,t)
  return src.regions(t,z,rows[t])[0] if t in rows else z
 # 在向镜头行走的同一素材中使用真正迈步的帧次序，补足结尾冻结造成的时差。
 ids=active_ids(get,6502,6605,.40);rr=Retimer(get,ids);p=HERE/'并肩走上跑道.mkv';write(p,(rr.frame(t,117) for t in range(117)));c.release();return [6502,6619,str(p)]
if __name__=='__main__':
 if sys.argv[1]=='初':
  for name,fn in [('看手机',make63),('跑道告别',make87)]:
   row=fn();dump(HERE/(name+'安排.json'),{'片段':[row],'补片':[],'核查':[]});print(row,flush=True)
 else:
  sys.path.insert(0,str(E/'V12/合成'));row=make65(sys.argv[2:]);dump(HERE/'并肩安排.json',{'片段':[row],'补片':[],'核查':[]});print(row)
