from pathlib import Path
import sys, json, csv, subprocess
import numpy as np, cv2 as cv
cv.setNumThreads(2)
root=Path('E:/短剧修复'); work=root/'V30/制作/本轮直修'; work.mkdir(exist_ok=True)
src=next((root/'V28/成片').glob('*V28.mp4'))
ff='D:/v11/.tools/ffmpeg/ffmpeg.exe'
rows=list(csv.reader(open(root/'V12/GitHub发布/maopi-life-v12-shotlist.csv',encoding='utf-8-sig')))[1:]
rawdir=Path('D:/v11/build/cloud_out/final_fun/real')
manifest=[]
def frames(path,a,count):
 cap=cv.VideoCapture(str(path));cap.set(1,a)
 try:
  for i in range(count):
   ok,im=cap.read()
   if ok:previous=im
   elif path.parent!=rawdir:raise RuntimeError((path,i))
   yield previous
 finally:cap.release()
def gradient(im):
 g=cv.cvtColor(im,cv.COLOR_BGR2GRAY);return cv.subtract(g,cv.GaussianBlur(g,(0,0),2))
def ellipse(X,Y,cx,cy,rx,ry):
 z=np.clip((1-((X-cx)/rx)**2-((Y-cy)/ry)**2)*3,0,1);return z*z*(3-2*z)
def mix(target,donor,alpha):
 return np.clip(target+(donor.astype('f4')-target)*alpha[:,:,None],0,255).astype('uint8')
def face(s):
 d=json.loads((root/f'V29/制作/核查/逐帧人脸/镜{s:03}.json').read_text('utf-8-sig'))
 return {t:max(fs,key=lambda f:f[0][2] if s==28 else (f[0][2]-f[0][0])*(f[0][3]-f[0][1])) for t,fs in d if fs}
def fix(t,im,s,f,other=None,don=None):
 b=np.array(f[0])*2.5; pts=np.array(f[2],np.float32)*2.5
 w,h=b[2:]-b[:2]; left,top=np.maximum(0,np.floor(b[:2]-[w*.15,h*.15])).astype(int)
 right,bottom=np.minimum([1920,1080],np.ceil(b[2:]+[w*.15,h*.12])).astype(int)
 crop=im[top:bottom,left:right]; Y,X=np.ogrid[top:bottom,left:right]; mx,my=pts[3:].mean(axis=0)
 mask=ellipse(X,Y,(b[0]+b[2])/2,(b[1]+b[3])/2,w*.51,h*.53)
 if s==27:
  yuv=cv.cvtColor(crop,cv.COLOR_BGR2YCrCb); y=yuv[:,:,0].astype('f4')
  yuv[:,:,0]=np.clip(y+5+.80*np.clip(y-cv.GaussianBlur(y,(0,0),1.8),-14,14)+.28*np.clip(y-cv.GaussianBlur(y,(0,0),9),-20,20),0,255)
  crop[:]=mix(crop,cv.cvtColor(yuv,cv.COLOR_YCrCb2BGR),mask);return
 if s in (28,36):
  # 用眼眉上方的稳定纹理寻找同期原画，保留嘴唇开合与邻近的手。
  ref=cv.copyMakeBorder(cv.resize(other,(1890,1080)),0,0,15,15,cv.BORDER_REPLICATE)
  cx,cy=pts[:2].mean(axis=0);xx=int(cx-w*.40);yy=int(cy-h*.24);ww=int(w*.80);hh=int(h*.31)
  margin=int(max(18,w*.18)); x=max(xx-margin,0);y=max(yy-margin,0)
  search=gradient(ref[y:yy+hh+margin,x:xx+ww+margin]);template=gradient(im[yy:yy+hh,xx:xx+ww])
  _,quality,_,where=cv.minMaxLoc(cv.matchTemplate(search,template,cv.TM_CCOEFF_NORMED))
  dx=x+where[0]-xx;dy=y+where[1]-yy
  if quality<.30:return
  region=ref[top+dy:bottom+dy,left+dx:right+dx]
  if region.shape!=crop.shape:return
  lips=ellipse(X,Y,mx,my,w*.28,h*.115)
  mask*=1-lips
  if s==28:mask*=np.clip((X-(b[0]+w*.12))/(w*.12),0,1)
  crop[:]=mix(crop,region,mask*.92);return
 if don is None:return
 donor,df=don;dp=np.array(df[2],np.float32)*2.5
 mat,_=cv.estimateAffinePartial2D(dp[:3],pts[:3],method=cv.LMEDS)
 if mat is None or not .86<np.linalg.norm(mat[0,:2])<1.17:return
 mat[:,2]-=[left,top]; aligned=cv.warpAffine(donor,mat,(right-left,bottom-top),borderMode=cv.BORDER_REPLICATE)
 strength=min(1,(t-int(rows[s][2]))/5,(int(rows[s][3])-t)/5)
 crop[:]=mix(crop,aligned,ellipse(X,Y,mx,my+h*.025,w*.29,h*.16)*strength)
def writeclip(s,a,b):
 out=work/f'修订镜{s:03}.mkv'
 if out.exists():return [a,b,str(out)]
 tmp=out.with_suffix('.待验.mkv'); proc=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','12','-pix_fmt','yuv420p',str(tmp)],stdin=subprocess.PIPE)
 faces=face(s) if s not in (21,39) else {}
 extra=frames(rawdir/(rows[s][1]+'.mp4'),0,b-a) if s in (28,36) else None
 offset={22:3,41:3,52:-9,60:8,102:10}.get(s,0)
 # 同镜连续读取第二路画面，按精确帧号索引。
 donors=frames(src,max(a,a+offset),b-max(a,a+offset)) if offset else None
 for t,im in zip(range(a,b),frames(src,a,b-a)):
  donor=None;dt=t+offset
  if donors and a<=dt<b:
   other=next(donors)
   if dt in faces:donor=(other,faces[dt])
  if s in (21,39):
   if s==21 and t<2044:
    x=int(np.interp(t,[2007,2043],[910,1148]));y=510;w=752
   elif s==21:
    x=16;y=484;w=704
   elif t<3813:
    x=26;y=105;w=1056
    # 将校园建立镜保持在建筑、树冠和入口上。
    y=12;w=864
   else:
    x=int(np.interp(t,[3813,3909],[530,605]));y=int(np.interp(t,[3813,3909],[690,590]));w=672
   im=cv.resize(im[y:y+w*9//16,x:x+w],(1920,1080),interpolation=cv.INTER_CUBIC)
  elif t in faces:fix(t,im,s,faces[t],next(extra) if extra else None,donor)
  elif extra:next(extra)
  proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0;tmp.replace(out);print('镜头完成',s,flush=True)
 return [a,b,str(out)]
for s in [21,22,27,28,36,39,41,60,102]:
 a,b=map(int,rows[s][2:4]);a,b={21:(2007,2105),39:(3739,3910)}.get(s,(a,b+1));manifest.append(writeclip(s,a,b))
plan=work/'采用.json';plan.write_text(json.dumps({'片段':manifest,'补片':[]},ensure_ascii=False),'utf8')
sys.path.insert(0,str(root/'V17/制作'));import versionreview as v
out=root/'V30/成片/毛坯人生，精装朋友圈_远景与对白修订_V30.mp4'
for lib in (v.b,v.m,v.r):lib.HERE=work;lib.ROOT=root/'V30';lib.V=src;lib.MOV=out
v.config(29,src,work,root/'V28')
v.m.build([plan],False)


