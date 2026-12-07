import sys,cv2 as cv,numpy as np,json
from pathlib import Path
p=Path(sys.argv[1]); out=Path(sys.argv[2]); c=cv.VideoCapture(str(p)); assert c.isOpened()
ns=list(range(3720,3769,6)); panels=[]
for n in ns:
    c.set(cv.CAP_PROP_POS_FRAMES,n);ok,im=c.read();assert ok,n
    if n==3744:
        (out/'target_3744.png').write_bytes(cv.imencode('.png',im)[1].tobytes())
    x=cv.resize(im,(480,270));cv.putText(x,f'frame {n}  {n/24:.3f}s',(8,24),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),1,cv.LINE_AA);panels.append(x)
c.release()
sheet=np.vstack([np.hstack(panels[i:i+3]) for i in range(0,len(panels),3)])
(out/'target_3720_3768.jpg').write_bytes(cv.imencode('.jpg',sheet,[cv.IMWRITE_JPEG_QUALITY,94])[1].tobytes())
(out/'target_frames.json').write_text(json.dumps({'frames':ns,'source':str(p),'status':'extracted, pending visual review'},ensure_ascii=False,indent=2),'utf8')
print('Target evidence written:',ns,flush=True)