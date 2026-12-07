import sys
from pathlib import Path
sys.path.insert(0,'E:/短剧修复/V17/后段')
from v17 import *
import wave
D=Path(__file__).parent;film=E/'V17/成片/毛坯人生，精装朋友圈_人物连戏复核_V17.mp4';NAMES={90:'陈瑶镜框身份90.json',91:'陈瑶镜框身份91含出画.json',92:'陈瑶镜框身份92.json',103:'陈瑶镜框身份103.json',123:'陈瑶镜框123接回原框.json',127:'陈瑶镜框身份127.json'}
def run():
 data={};rows0=[];used={};proof=[]
 for s,n in NAMES.items():
  t=rd(D/n);assert len({r['帧'] for r in t})==len(t);rows0.append([s,len(t)])
  for p in t:data[p['帧']]=(s,p)
 ranges=[(9571,9671),(10079,10163),(12001,12089),(14030,14103),(14316,14402)]
 aud=D/'核验伴音.wav'
 with wave.open(str(aud),'wb') as wa:
  wa.setparams((2,2,48000,0,'NONE','not compressed'))
  for l,h in ranges:
   n=(h-l)*2000*4;sig=sp.check_output([str(F),'-v','error','-ss',str(l/24),'-i',str(film),'-t',str((h-l)/24),'-vn','-ac','2','-ar','48000','-f','s16le','-']);wa.writeframes((sig+bytes(max(0,n-len(sig))))[:n])
 out=D/'白衫镜框原速接镜.mp4';pro=sp.Popen([str(F),'-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','960x540','-r','24','-i','pipe:0','-i',str(aud),'-map','0:v','-map','1:a','-c:v','libx264','-threads','2','-crf','15','-preset','veryfast','-c:a','aac','-pix_fmt','yuv420p',str(out)],stdin=sp.PIPE)
 c=getc(film);counter=0;tops=[]
 for a,b in ranges:
  for t in range(a,b):
   z=get(c,t)
   if t in data:
    s,p=data[t];x=p['x'];y=p['y'];pa=cv.imdecode(np.fromfile(p['文件'],np.uint8),1);h,w=pa.shape[:2];old=z[y:y+h,x:x+w];diff=cv.absdiff(pa,old);qy,qx=np.where(diff.max(2)>0)
    assert len(qx)>0,(s,t,x,y,w,h)
    if s==91:assert y>600 and x+w<600
    if s==123:assert x>500 and x+w<1000
    if s==127:assert x>280 and x+w<570
    border=max(int(diff[0].max()) if y>0 else 0,int(diff[-1].max()) if y+h<1080 else 0,int(diff[:,0].max()) if x>0 else 0,int(diff[:,-1].max()) if x+w<1920 else 0)
    assert border==0,(s,t,border)
    old[:]=pa;proof.append([s,t,x,y,w,h,len(qx),int(diff.max()),border]);used[t]=1
   pro.stdin.write(cv.resize(z,(960,540),interpolation=cv.INTER_AREA).tobytes());counter+=1
 pro.stdin.close();assert pro.wait()==0 and set(used)==set(data);wr(D/'像素范围与原速核查.json',{'逐帧':proof,'分镜帧数':rows0,'核验片24fps总帧':counter});print(len(data),counter,flush=True)
if __name__=='__main__':run()

