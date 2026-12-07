from review import *
import subprocess as sp,hashlib
F=B/'.tools/ffmpeg/ffmpeg.exe';size=(832,468);sg=np.dstack(np.meshgrid(np.arange(size[0],dtype='f'),np.arange(size[1],dtype='f')));fg=np.dstack(np.meshgrid(np.arange(1920,dtype='f'),np.arange(1080,dtype='f')))
def warp(z,pos):return cv.remap(z,pos,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def pixel(a,b,f):
 if f<.0001:return a
 if 1-f<.0001:return b
 g=[cv.resize(cv.cvtColor(im,cv.COLOR_BGR2GRAY),size,interpolation=cv.INTER_AREA) for im in [a,b]];od=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);od.setFinestScale(0);p=od.calc(g[0],g[1],None);q=od.calc(g[1],g[0],None)
 def inv(v,dt):
  v1=warp(v,sg-v*dt);return sg-dt*v1
 x,y=inv(p,f),inv(q,1-f);dq=np.array([1920/size[0],1080/size[1]],'f');A=warp(a,fg+cv.resize(x-sg,(1920,1080))*dq);B1=warp(b,fg+cv.resize(y-sg,(1920,1080))*dq);err=cv.absdiff(A,B1).max(2).astype('f');phot=cv.GaussianBlur(np.clip((err-16)/28,0,1),(5,5),1.0)
 # 遮挡优先使用实际靠近的一端，防止袖口、纸边和手指之间出现重影。
 wt=f*(1-phot)+(f>.5)*phot;return np.uint8(np.clip(np.rint(A*(1-wt[:,:,None])+B1*wt[:,:,None]),0,255))
def main():
 c=cap(V);logs=[];cuts=[];imgs=[]
 for n,first in [(16,1581),(18,1656),(26,2490),(31,2910),(34,3136),(38,3720)]:
  lo,origend=map(int,R[n][2:4]);e=origend+1;last=e-3;src=[get(c,t) for t in range(first,e)];N=len(src);fn=W/f'尾帧修订_{n}_{first}-{e}.mkv';p=sp.Popen([str(F),'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0','-an','-c:v','ffv1','-threads','3','-level','3','-pix_fmt','bgr0',str(fn)],stdin=sp.PIPE)
  h=[];tail=[];orig=[];lastj=-1
  for j in range(N):
   k=(j*20/22 if j<=22 else j-2) if n==18 else j*(N-3)/(N-1);ix=int(np.floor(k+1e-8));f=k-ix;b=pixel(src[ix],src[min(N-3,ix+1)],f);p.stdin.write(b.tobytes());h.append(hashlib.sha256(b.tobytes()).digest())
   if j>=N-6:
    tail.append(cv.resize(b,(358,202),interpolation=cv.INTER_AREA));orig.append(cv.resize(src[j],(358,202),interpolation=cv.INTER_AREA))
  p.stdin.close();assert p.wait()==0;r=cap(fn);assert (int(r.get(7)),r.get(5),r.get(3),r.get(4))==(N,24.,1920.,1080.)
  for i,d in enumerate(h):assert hashlib.sha256(get(r,i).tobytes()).digest()==d
  r.release();src.clear();A=[round(float(cv.absdiff(a,b).mean()),3) for a,b in zip(orig,orig[1:])];B1=[round(float(cv.absdiff(a,b).mean()),3) for a,b in zip(tail,tail[1:])];logs.append({'镜':n,'范围':[first,e],'旧底实际运动截止帧':last,'改前末五对':A,'改后末五对':B1});cuts.append([first,e,str(fn)]);imgs.append(np.vstack([np.hstack([tag(fit(z,195,110),e-6+i) for i,z in enumerate(row)]) for row in [orig,tail]]));print(n,A,B1,flush=True)
 c.release();put('剪点动作尾部对照',np.vstack(imgs));(W/'尾帧核查.json').write_text(json.dumps(logs,ensure_ascii=False,indent=2),'utf8');(W/'运动修订片段.json').write_text(json.dumps(cuts,ensure_ascii=False),'utf8')
if __name__=='__main__':main()
