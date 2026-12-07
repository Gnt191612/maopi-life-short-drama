from base17 import *
import wave
folder=E/'V18/其余镜尾';plan=load(folder/'待验候选.json');summary=load(folder/'镜尾逐帧核对.json')
assert len(summary)==len(plan['片段'])==13 and all(x['首尾原画相同'] for x in summary)
movie=cap(MOV);audio=subprocess.check_output([str(F),'-v','error','-i',str(MOV),'-vn','-ac','1','-ar','48000','-f','s16le','pipe:1'])
wav=folder/'接镜原声.wav';out=folder/'逐镜接回复查.mp4';bounds=[]
with wave.open(str(wav),'wb') as stream:
 stream.setparams((1,2,48000,0,'NONE',''))
 for a,b,p in plan['片段']:
  lo=a-14;hi=b+18;bounds.append((a,b,p,lo,hi));stream.writeframes(audio[lo*4000:hi*4000])
process=subprocess.Popen([str(F),'-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','960x540','-r','24','-i','pipe:0','-i',str(wav),'-c:v','libx264','-threads','3','-crf','15','-pix_fmt','yuv420p','-c:a','aac',str(out)],stdin=subprocess.PIPE)
for a,b,p,lo,hi in bounds:
 patch=cap(Path(p));movie.set(cv.CAP_PROP_POS_FRAMES,lo)
 for n in range(lo,hi):
  ok,im=movie.read();assert ok
  if a<=n<b:
   ok,im=patch.read();assert ok
  process.stdin.write(cv.resize(im,(960,540),interpolation=cv.INTER_AREA).tobytes())
 patch.release()
process.stdin.close();assert process.wait()==0;movie.release()
playfile=E/'V18/制作';import base17 as module
module.HERE=playfile
duration=sum(z[4]-z[3] for z in bounds)/24
module.play(out,'其余镜尾试剪原速',[(0,duration)])
dump(folder/'定稿.json',plan)
print('通过',duration,flush=True)
