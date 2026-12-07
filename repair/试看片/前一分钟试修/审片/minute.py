from pathlib import Path
import sys,json,csv,subprocess
import cv2 as cv,numpy as np
cv.setNumThreads(2)
D=Path(__file__).resolve().parent;ROOT=D.parent;E=Path('E:/短剧修复')
V=next((E/'V15/成片').glob('*V15.mp4'));RAW=Path('D:/v11/build/cloud_out/pulled_fun');SWAP=RAW.parent/'final_fun/real'
B=E/'试看片/开场节奏核对/工作/试剪人物及屏幕.mp4'
F=Path('D:/v11/.tools/ffmpeg/ffmpeg.exe');P=F.with_name('ffprobe.exe')
ROWS=list(csv.reader((E/'V12/GitHub发布/maopi-life-v12-shotlist.csv').open(encoding='utf-8-sig')))[1:16]
def cap(p):return cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
def rd(c,j):
 if round(c.get(1))!=j:c.set(1,j)
 ok,z=c.read();assert ok,j;return z
def writeim(p,im):p.write_bytes(cv.imencode('.jpg',im,[1,90])[1].tobytes())
def probe(p,*args):return json.loads(subprocess.check_output([str(P),'-v','error',*args,'-of','json',str(p)]))
def runff(*args):subprocess.run([str(F),'-nostdin','-hide_banner','-v','error','-xerror',*map(str,args)],check=True)
def native(p):c=cap(p);v=round(c.get(7));c.release();return v
def nums(p,limit):
 c=cap(p);ims=[];ds=[]
 for i in range(limit):
  f=rd(c,i);g=cv.resize(cv.cvtColor(f,cv.COLOR_BGR2GRAY),(480,270),interpolation=cv.INTER_AREA);ims.append(g)
  if i:
   d=cv.absdiff(ims[-2],g).astype('f');blocks=np.array([a.mean() for v in np.array_split(d,6,axis=0) for a in np.array_split(v,10,axis=1)]);ds.append([float(d.mean()),float(np.quantile(blocks,.9)),float(blocks.max())])
  else:ds.append([0,0,0])
 c.release();return ims,np.array(ds)
def audit():
 ims,ds=nums(V,1468);res=[];pics=[]
 for row in ROWS:
  n,key,a,b=int(row[0]),row[1],int(row[2]),min(1439,int(row[3]));oo=RAW/(key+'.mp4');ll=native(oo) if oo.exists() else 0
  sub=ds[a+1:b+1,0];med=np.median(sub);weak=[]
  for i in range(a+1,b+1):
   prior=ds[max(a+1,i-6):max(a+2,i),0];base=max(.01,np.median(prior))
   if ds[i,0]<min(.52,max(med*.39,base*.35)) and ds[i,2]<max(3.0, np.median(ds[max(a+1,i-6):max(a+2,i),2])*.45):weak.append(i)
  cuts=[i for i in range(a+1,b+1) if ds[i,0]>max(12,4.5*med) and ds[i,1]>18]
  res.append([n,a,b,ll,round(float(med),2),np.round(sub[-7:],2).tolist(),weak,cuts]);cur=[]
  o=cap(V)
  for t in np.linspace(a,b,6,dtype=int):
   f=cv.resize(rd(o,int(t)),(210,118));cv.putText(f,f'{n} / {t}',(3,13),0,.43,(0,255,255),1);cur.append(f)
  o.release();pics.append(np.hstack(cur))
 for off in range(0,len(pics),5):writeim(D/f'原片逐镜{off}.jpg',np.vstack(pics[off:off+5]))
 np.save(D/'全片头帧差.npy',ds);(D/'初筛.json').write_text(json.dumps(res,ensure_ascii=False),'utf8');print(res,flush=True)
def nativeplay(p,tag,sec):
 fol=D/(tag+'放映');fol.mkdir(exist_ok=True);idx=fol/'时段.csv';idx.write_text(f'a,b\n0,{sec}\n','utf-8-sig')
 ps=E/'V15/审片制作/接回播放器.ps1'
 subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(ps),str(p),str(fol),str(idx)],check=True)
if __name__=='__main__':
 if sys.argv[1]=='audit':audit()
 elif sys.argv[1]=='orig':nativeplay(V,'V15原速',61.5)

