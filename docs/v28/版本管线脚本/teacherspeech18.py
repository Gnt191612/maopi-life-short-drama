from teacher18 import D,out,start,end,ease
from base17 import *
from insightface.utils.face_align import estimate_norm
import time
def go():
 src=D/'王老师接镜修订.json'
 while not src.is_file():time.sleep(2)
 rows=load(src);assert len(rows)==end-start and [r['帧'] for r in rows]==list(range(start,end))
 c=cap(MOV);track=np.load(D/'主讲老师轨迹.npz');ks=track['k'];cuts=set(int(i)+start for i in track['cut']);stats=[];keep=[];crops=[];orig=[];masks=[];Y,X=np.mgrid[:192,:192].astype('f')
 check_temp=D/'讲台接镜_临时.mp4';check=D/'讲台接镜复查.mp4'
 ff=subprocess.Popen([str(F),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','960x540','-framerate','24','-i','pipe:0','-ss',str((start-24)/24),'-i',str(MOV),'-map','0:v','-map','1:a','-t',str((end-start+48)/24),'-c:v','libx264','-crf','14','-threads','2','-c:a','aac','-b:a','160k',str(check_temp)],stdin=subprocess.PIPE)
 for t in range(start-24,end+24):
  im=rd(c,t)
  if start<=t<end:
   j=t-start;r=rows[j];x,y=r['x'],r['y'];p=cv.imdecode(np.fromfile(r['文件'],'u1'),1);h,w=p.shape[:2];k=ks[j];m=estimate_norm(k,image_size=128)*1.5
   a=cv.warpAffine(im,m,(192,192));im=im.copy();im[y:y+h,x:x+w]=p;b=cv.warpAffine(im,m,(192,192));kp=cv.transform(k[None],m)[0];width=np.linalg.norm(kp[3]-kp[4]);cx,cy=(kp[3]+kp[4])/2;core=(((X-cx)/(.38*width))**2+((Y-cy-1)/(.13*width+1))**2)<1;dif=cv.absdiff(a,b);keep.append([t,float(dif.mean(2)[core].mean()),float(np.percentile(dif.mean(2)[core],95))]);crops.append(b);orig.append(a);masks.append(core)
  ff.stdin.write(cv.resize(im,(960,540),interpolation=cv.INTER_AREA).tobytes())
 ff.stdin.close();assert ff.wait()==0;check_temp.replace(check);c.release()
 assert np.mean([v[1] for v in keep])<4, max(keep,key=lambda a:a[1])
 flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);flow.setFinestScale(0);xy=np.dstack((X,Y))
 for i in range(1,len(crops)-1):
  if start+i in cuts or start+i+1 in cuts:continue
  gray=cv.cvtColor(orig[i],cv.COLOR_BGR2GRAY);diff=crops[i].astype('f')-orig[i];rs=[]
  for j in (i-1,i+1):
   ff=flow.calc(gray,cv.cvtColor(orig[j],cv.COLOR_BGR2GRAY),None);ne=cv.remap(crops[j].astype('f')-orig[j],xy+ff,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
   rs.append(diff-ne)
  wa,wb=rs;rev=np.minimum(np.abs(wa),np.abs(wb))*(wa*wb>0);rev=cv.blur(rev.mean(2),(7,7));stats.append([start+i,round(float(np.quantile(rev[41:155,36:159],.988)),2)])
 top=[];pics=[]
 for t,s in sorted(stats,key=lambda a:-a[1]):
  if any(abs(t-k)<8 for k in top):continue
  top.append(t);i=t-start;pics.append(np.hstack([tag(cv.resize(crops[i+j],(135,135)),f'{t+j}') for j in (-2,-1,0,1,2) if 0<=i+j<len(crops)]))
  if len(top)>=10:break
 for j,im in enumerate(pics):
  if im.shape[1]<675:pics[j]=cv.copyMakeBorder(im,0,0,0,675-im.shape[1],cv.BORDER_CONSTANT)
 save(D/'老师修后动态最高处.jpg',np.vstack(pics));dump(D/'眼眉时序与口型保护.json',{'帧数':len(rows),'唇线核心平均差':round(float(np.mean([v[1] for v in keep])),3),'最强瞬态':sorted(stats,key=lambda a:-a[1])[:10],'重点':top,'人为切点':sorted(cuts)})
 t0=time.monotonic();subprocess.run([str(F),'-v','error','-readrate','1','-i',str(check),'-map','0:v','-map','0:a','-f','null','NUL'],check=True);print('讲台前后接镜原速实际秒',round(time.monotonic()-t0,2),flush=True)
if __name__=='__main__':
 go()
 d=load(D/'眼眉时序与口型保护.json');assert d['帧数']==447 and d['唇线核心平均差']<4
 ev=load(D/'讲台王老师输出验收.json');assert len(ev)==12 and all(s[2][0][1][0]>s[2][0][1][1] for s in ev)
 dump(D/'定稿.json',{'片段':[],'补片':[str(D/'王老师接镜修订.json')],'核查':[{'镜':91,'范围':[9638,10085],'修正':'按定妆恢复主讲的王老师，保留各帧视线、台词口型和眼神光，处理中间叠化重嘴。','连续帧':447,'抽验':12,'同声节奏复看':True}]})


