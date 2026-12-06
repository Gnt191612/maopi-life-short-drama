from pathlib import Path
import sys,time,json,cv2 as cv,numpy as np
sys.path.insert(0,'E:/短剧修复/V24/制作');from 本地核对 import video,frame,save,tag
w=Path(__file__).parent;v=w.parent;fil=next((v/'成片').glob('*.mp4'));prev=next((v.parent/'V27/成片').glob('*.mp4'));d=w/'播放回调漏帧补看';d.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text('utf8'));done={};wanted=set()
for label in ('接回前后镜头','整片正常速度'):
 trace=w/('V28'+label)/'逐帧实播时刻.json'
 while not trace.exists():time.sleep(4)
 for r in read(trace):
    a=round(24*r['a']);b=round(24*r['b']);seen={k for k,t in r['stamps'] if a<=k<b};lost=sorted(set(range(a,b))-seen)
    done[f"{label} {a}-{b-1}"]={'播放器真实帧号数':len(seen),'应有原帧数':b-a,'独立回读的遗漏帧':lost,'播放器报告掉帧数':r['dropped']};wanted.update(lost)
A=video(prev);B=video(fil);meta=[];panels=[]
for n in sorted(wanted):
 orig=frame(A,n);im=frame(B,n);mean=float(cv.absdiff(orig,im).mean())
 imgs=[cv.resize(frame(B,t),(180,101),interpolation=cv.INTER_AREA) for t in [max(0,n-1),n,min(n+1,14649)]]
 line=np.hstack([tag(z,str(k)) for z,k in zip(imgs,[max(0,n-1),n,min(n+1,14649)])])
 panels.append(line);meta.append([n,round(mean,4)])
 if len(panels)==14:
    save(d/f'原帧对照_{n:05}.jpg',np.vstack(panels));panels=[]
if panels:save(d/f'原帧对照_{max(wanted):05}.jpg',np.vstack(panels))
A.release();B.release()
(d/'补看汇总.json').write_text(json.dumps({'播放区间':done,'独立跳帧原画复读数':len(wanted),'逐帧回读对上版全幅差':meta},ensure_ascii=False,indent=1),'utf8')
print('补看实际源帧',len(wanted),flush=True)

