import sys,time,struct,itertools
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,'E:/短剧修复/V17/后段')
from v17 import *
D=Path(__file__).parent;ROOT=D.parent;old=E/'V17/成片/毛坯人生，精装朋友圈_人物连戏复核_V17.mp4'
while not list((ROOT/'成片').glob('*.mp4')):time.sleep(4)
f=next((ROOT/'成片').glob('*.mp4'));print('开始检查',f,flush=True)
qdir=D/'V18正式成片接镜';qdir.mkdir(exist_ok=True);rr=qdir/'区间.csv';rr.write_text('a,b\n'+''.join(f'{a/24},{b/24}\n' for a,b in [(9538,9685),(10052,10187),(11974,12117),(13666,13810),(14001,14118),(14285,14424)]),'utf-8-sig');pl=sp.Popen(['powershell.exe','-NoProfile','-STA','-File',str(E/'V17/制作/连播.ps1'),str(f),str(qdir),str(rr)])
source=defaultdict(list);whole=[];manifests=list(ROOT.glob('*/定稿.json'))
for file in manifests:
 group=rd(file)
 for a,b,p in group['片段']:
  if b>9160:whole.append((a,b,p))
 for p in group['补片']:
  for q in rd(p):
   if q['帧']>=9160:source[q['帧']].append((file.parent.name,q))
bas=getc(old);new=getc(f);samples=rd(D/'角色原位.json');scores=[];matches=[];extra=[];inter=[];extra_rows=[];crop=[];gf=[];target={90:[9600],91:[9648,9700],92:[10108],96:[10940,11230],103:[12039],109:[12747],119:[13717,13767],123:[14041,14088],127:[14325,14332,14356,14384],128:[14409]}
WHO={87:[],128:[]};caps={}
def uy(z,k):
 a=k[1]-k[0];co,si=a/np.linalg.norm(a);g=np.float32([[co,si],[-si,co]])*58/np.linalg.norm(a);m=np.float32(np.column_stack([g,[78,56]-g@k[:2].mean(0)]));return warp(z,m,156,130)[8:128]
for s in range(87,129):
 a,b=map(int,rows[s][2:4]);vis=[]
 for n in range(a,b+1):
  z=get(bas,n);u=get(new,n);baseline=z.copy();boxes=[];recent=[]
  for st,ed,p in whole:
   if st<=n<ed:
    cp=caps.get(p)
    if cp is None:cp=getc(p);caps[p]=cp
    z=get(cp,n-st);break
  for g,q in source[n]:
   x,y=q['x'],q['y'];pa=cv.imdecode(np.fromfile(q['文件'],np.uint8),1);h,w=pa.shape[:2];bv=(x,y,x+w,y+h)
   for g1,ab in boxes:
    if max(ab[0],x)<min(ab[2],x+w) and max(ab[1],y)<min(ab[3],y+h):inter.append([n,g1,g])
   boxes.append((g,bv));recent.append((g,bv));z[y:y+h,x:x+w]=pa
  for g,(x,y,r,b0) in recent:
   expected=z[y:b0,x:r];ref=baseline[y:b0,x:r];act=u[y:b0,x:r];t=cv.absdiff(expected,ref).max(2);mask=t>max(3,np.percentile(t[t>0],50)) if t.max() else np.zeros_like(t,dtype=bool)
   if mask.sum()>=4:scores.append([s,n,g,int(mask.sum()),round(float(cv.absdiff(expected,act).mean(2)[mask].mean()),3),round(float(cv.absdiff(ref,act).mean(2)[mask].mean()),3)])
  uu=cv.resize(u,(320,180),interpolation=cv.INTER_AREA);vv=cv.resize(z,(320,180),interpolation=cv.INTER_AREA);err=cv.absdiff(uu,vv);re=float(err.mean());matches.append([n,round(re,3)]); 
  if re>2.5:extra.append([n,round(re,3)])
  if n in target.get(s,[]):
   faces=[r for r in samples if r[1]==n];ims=[put(cv.resize(u,(208,117)),f'{s}/{n}')]
   for _,_,bb,k,sim in sorted(faces,key=lambda r:r[2][0])[:3]:ims.append(cv.resize(uy(u,np.float32(k)),(142,117)))
   thumb=np.zeros((117,634,3),'u1');x=0
   for gg in ims:thumb[:,x:x+gg.shape[1]]=gg;x+=gg.shape[1]
   crop.append(thumb)
   if len(crop)==4 or n==14409:out=np.vstack(crop);(D/f'V18正式同镜{s}_{n}.jpg').write_bytes(cv.imencode('.jpg',out,[1,94])[1].tobytes());crop=[]
 if s%9==0:print(s,flush=True)
for cp in caps.values():cp.release()
wr(D/'V18后段成片正式量测.json',{'母版':str(f),'总帧':len(matches),'覆盖区':scores,'未解释整帧变化':extra,'矩形重叠':inter,'最大缩小差':max(q[1] for q in matches)});print('正式逐格检验完成',len(matches),len(scores),len(extra),len(inter),flush=True)
assert pl.wait()==0;print('正式原速接镜播放完成',flush=True)
