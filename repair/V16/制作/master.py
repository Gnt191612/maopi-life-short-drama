from film import *
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(E/'V12/合成'));import compose12 as c,master12 as m
oldlist=E/'V15/合成/定稿_7425b1be4cdc16b/工作成片.txt'
refsha=load(oldlist.with_name('核验.json'))['V15文件校验']
for mod in (c,m):mod.BASE=HERE;mod.MOVIE=V;mod.SHA=refsha;mod.LIST=oldlist
def inputs(paths):
 whole=[];partial=[];checked=[]
 for file in paths:
  spec=load(file)
  for s,e,p in spec['片段']:
   assert int(e)-int(s)==c.length(Path(p)),(s,e,p)
   whole.append([s,p])
  partial+=spec['补片'];checked+=spec.get('核查',[])
 dup=[(str(v),p) for v,p in whole]
 dump(HERE/'时间线.json',{'替换':whole,'局部清单':partial,'音轨':str(V)});dump(HERE/'检查记录.json',checked)
 return m.scene_plan(HERE/'时间线.json')
def build(files,mode):
 z,items,bounds,ws,boxes,audio=inputs(files)
 ranges=set(boxes)|{t for a,b,p in ws for t in range(a,b)};use=[i for i,(a,b) in enumerate(zip(bounds,bounds[1:])) if any(t in ranges for t in range(a,b))]
 def encode(k):return k,m.encode_one(k,bounds[k],bounds[k+1],ws,boxes,items)
 with ThreadPoolExecutor(2) as tp:rendered=dict(tp.map(encode,use))
 if mode=='prep':return
 assert ws[0][0]==0 and ws[0][1]==1440 and Path(ws[0][2])==ACTIVE and c.digest(V)==refsha
 folder=HERE/('合成_'+hashlib.sha256(''.join(str(p) for p in rendered.values()).encode()).hexdigest()[:12]);folder.mkdir(exist_ok=True)
 def ff(*args):
  a=list(args);i=a.index('-movflags') if '-movflags' in a else -1
  if i>=0 and a[i+1]=='+faststart':a[i:i+2]=['-moov_size','2097152']
  c.ff(*a)
 m.ff=ff
 temp=m.join(folder,items,bounds,rendered,audio,N)
 if MOV.exists():
  assert c.digest(MOV)==c.digest(temp)
 else:os.link(temp,MOV)
 print('导出',MOV,flush=True)
 touched=set(t for k in use for t in range(bounds[k],bounds[k+1]))
 verified=m.compare(MOV,ws,boxes,touched,V);verified['新片校验']=verified.pop('V12文件校验');verified['原片校验']=verified.pop('V11文件校验')
 dump(HERE/'最终核验.json',verified);print(verified,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='inventory':
  items,bounds=c.timeline();print(len(items)//2,bounds[:24],bounds[-1],refsha)
 else:build([Path(p) for p in sys.argv[2:]],sys.argv[1])
