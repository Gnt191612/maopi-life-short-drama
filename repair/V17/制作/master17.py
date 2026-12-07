from base17 import *
from concurrent.futures import ThreadPoolExecutor
import hashlib
sys.path.insert(0,str(E/'V12/合成'));import compose12 as c,master12 as m
sha=load(PRE/'最终核验.json')['新片校验'];old=PRE/'合成_3da1753d8490/工作成片.txt'
for lib in [c,m]:lib.SHA=sha;lib.BASE=HERE;lib.MOVIE=V;lib.LIST=old
def build(paths,preview=False):
 whole=[];groups=[];notes=[]
 for f in paths:
  z=load(f);notes+=z.get('核查',[])
  for a,b,p in z['片段']:
   assert b-a==c.length(Path(p)),(a,b,p);whole.append([a,p])
  groups+=z['补片']
 sig=hashlib.sha256(str([str(p) for p in paths]).encode()).hexdigest()[:12];pf=HERE/('接片_'+sig+'.json');dump(pf,{'替换':whole,'局部清单':groups,'音轨':str(V)})
 z,items,b,es,bs,audio=m.scene_plan(pf);ts=set(bs)|{t for s,e,p in es for t in range(s,e)};assert ts
 use=[k for k,(lo,hi) in enumerate(zip(b,b[1:])) if any(t in ts for t in range(lo,hi))]
 if not preview:assert sha==c.digest(V)
 with ThreadPoolExecutor(2) as pool:
  pics=dict(pool.map(lambda k:(k,m.encode_one(k,b[k],b[k+1],es,bs,items)),use))
 if preview:return
 folder=HERE/('合成_'+hashlib.sha256(str(sorted((k,p.stem) for k,p in pics.items())).encode()).hexdigest()[:12]);folder.mkdir(exist_ok=True)
 def ff(*args):
  opts=list(args)
  if '-movflags' in opts:
   i=opts.index('-movflags');opts[i:i+2]=['-moov_size','2097152']
  c.ff(*opts)
 m.ff=ff;temp=m.join(folder,items,b,pics,V,N)
 if MOV.exists():assert c.digest(MOV)==c.digest(temp)
 else:os.link(temp,MOV)
 involved={t for k in use for t in range(b[k],b[k+1])}
 touched=sorted({n for n,row in enumerate(ROWS) if any(t in ts for t in range(int(row[2]),int(row[3])+1))});dump(HERE/'画面复查区段.json',{'镜':touched,'实际改帧数':len(ts),'片段':whole,'局部清单':groups})
 print('正式文件已落盘',MOV,flush=True);dump(HERE/'逐镜复查.json',notes)
 # 复用既有逐帧与音轨校验。只保留三个解码器，便于同时播放精修段。
 from collections import OrderedDict
 pool=OrderedDict();oldcap=m.cap
 class Stream:
  def __init__(self,p):self.p=p
  def release(self):
   s=pool.pop(self,None)
   if s:s.release()
  def __getattr__(self,k):
   s=pool.pop(self,None)
   if s is None:
    if len(pool)>=3:pool.popitem(last=False)[1].release()
    s=oldcap(self.p)
   pool[self]=s;return getattr(s,k)
 m.cap=Stream
 check=m.compare(MOV,es,bs,involved,V);check['V16校验']=check.pop('V11文件校验');check['V17校验']=check.pop('V12文件校验');check['修订分镜']=touched;dump(HERE/'成片核验.json',check);print(check,flush=True)
if __name__=='__main__':build([Path(p) for p in sys.argv[2:]],sys.argv[1]=='预编')
