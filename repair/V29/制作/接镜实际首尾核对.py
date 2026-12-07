from pathlib import Path
import json,sys
sys.path.insert(0,'E:/短剧修复/V24/制作');from 本地核对 import video,frame,save,tag,cv,np
w=Path('E:/短剧修复/V29/制作');src=next((w.parent/'成片').glob('*.mp4'));intervals=json.loads((w/'已修接镜回放清单.json').read_text('utf8'));cap=video(src);rows=[];info=[]
for j,(a,b) in enumerate(intervals):
 first=round(a*24);end=round(b*24)-1;numbers=[first,first+2,first+12,first+35,end-35,end-12,end-2,end];frames=[]
 for n in numbers:frames.append(tag(cv.resize(frame(cap,n),(150,85),interpolation=cv.INTER_AREA),str(n)))
 rows.append(np.hstack(frames));scr=next((w/'V29接回前后镜头').glob(f'放映{j:03}_000.png'));im=cv.imdecode(np.fromfile(scr,np.uint8),1);sample=cv.resize(im,(188,108),interpolation=cv.INTER_AREA)
 startscan=[]
 for n in range(first,min(first+24,end)):
    z=cv.resize(frame(cap,n),(188,108),interpolation=cv.INTER_AREA);startscan.append(float(cv.absdiff(sample,z).mean()))
 i=int(np.argmin(startscan));info.append({'复看区间':j,'首帧':first,'尾帧':end,'播放器首张截图与实际第一秒最相近偏移':i,'仍有的像素均差':round(startscan[i],2)})
cap.release();save(w/'接镜实际首尾帧.jpg',np.vstack(rows));(w/'接镜实际首尾帧.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8');print([i['仍有的像素均差'] for i in info])
