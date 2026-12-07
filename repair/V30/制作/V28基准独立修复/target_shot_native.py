import csv,sys,cv2 as cv,numpy as np,json
from pathlib import Path
src,out=map(Path,sys.argv[1:]); rows=list(csv.reader(open('E:/短剧修复/V12/GitHub发布/maopi-life-v12-shotlist.csv',encoding='utf-8-sig')))[1:]
matches=[(i,r) for i,r in enumerate(rows) if int(r[2])<=3744<=int(r[3])]
print('shot',matches,flush=True)
assert len(matches)==1
i,r=matches[0];a,b=map(int,r[2:4]);c=cv.VideoCapture(str(src));assert c.isOpened();c.set(cv.CAP_PROP_POS_FRAMES,a)
d=out/'target_shot_native';d.mkdir(exist_ok=False); panels=[]
for n in range(a,b+1):
    ok,im=c.read();assert ok,n
    (d/f'{n:05}.png').write_bytes(cv.imencode('.png',im,[cv.IMWRITE_PNG_COMPRESSION,1])[1].tobytes())
    z=cv.resize(im,(320,180));cv.putText(z,f'{n}',(6,18),0,.55,(0,255,255),1,cv.LINE_AA);panels.append(z)
    if len(panels)==24 or n==b:
        while len(panels)%4:panels.append(np.zeros_like(z))
        m=np.vstack([np.hstack(panels[j:j+4]) for j in range(0,len(panels),4)])
        (d/f'sheet_end_{n:05}.jpg').write_bytes(cv.imencode('.jpg',m,[cv.IMWRITE_JPEG_QUALITY,90])[1].tobytes());panels=[]
c.release()
(out/'target_shot_range.json').write_text(json.dumps({'shot_index':i,'shot_row':r,'first':a,'last':b,'decoded_native_frames':b-a+1},ensure_ascii=False,indent=2),'utf8')
print('Native shot extracted',a,b,b-a+1,flush=True)