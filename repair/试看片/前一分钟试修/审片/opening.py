from minute import *
sys.path.insert(0,str(E/'V12/床上候选'))
import phoneclip as ph
def make():
 ph.cards={k:ph.card(k) for k in [99,100,101]};v11=cap(ph.v);bed=cap(B)
 path=D/'开场正反打.mkv'
 p=subprocess.Popen([str(F),'-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0','-vf','setpts=PTS+132,subtitles=build/final/tmp/sub.ass:fontsdir=.tools/fonts,setpts=PTS-STARTPTS','-pix_fmt','bgr0','-c:v','ffv1','-level','3','-g','1','-threads','3',str(path)],stdin=subprocess.PIPE)
 for t in range(132,233):
  if t<=153 or t>=181:
   z=ph.render(rd(v11,2932+t-132),t-176)
   if t<=153:
    z=cv.resize(z[130:1057,145:1793],(1920,1080),interpolation=cv.INTER_CUBIC)
  else:z=rd(bed,t-154+20)
  p.stdin.write(z.tobytes())
 p.stdin.close();assert p.wait()==0;v11.release();bed.release()
 v=cap(path);assert round(v.get(7))==101;pics=[]
 for t in [132,143,153,154,167,180,181,192,193,204,205,232]:
  z=cv.resize(rd(v,t-132),(320,180));cv.putText(z,str(t),(4,16),0,.5,(0,255,255),1);pics.append(z)
 v.release();writeim(D/'开场反打核对.jpg',np.vstack([np.hstack(pics[k:k+3]) for k in range(0,len(pics),3)]));print(path,flush=True)
if __name__=='__main__':make()

