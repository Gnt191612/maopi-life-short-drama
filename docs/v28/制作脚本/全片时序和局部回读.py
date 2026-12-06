from pathlib import Path
import sys,time,json,importlib.util
from concurrent.futures import ThreadPoolExecutor
import cv2 as cv,numpy as np
w=Path(__file__).parent;prev=w.parent.parent/'V27';read=lambda p:json.loads(Path(p).read_text('utf-8-sig'))
def put(p,z):p.write_text(json.dumps(z,ensure_ascii=False,indent=1),'utf8')
while not (w/'画面复查区段.json').exists():time.sleep(3)
film=next((w.parent/'成片').glob('*.mp4'))
sys.path.insert(0,'E:/短剧修复/V24/制作');from 本地核对 import video,frame,tag,save
A=video(next((prev/'成片').glob('*.mp4')));B=video(film)
d=w/'正式局部复看';d.mkdir(exist_ok=True)
rows=[];clips={}
for manifest in read(w/'画面复查区段.json')['局部清单']:
  for row in read(manifest):
   n,x,y=int(row['帧']),row['x'],row['y'];p=cv.imdecode(np.fromfile(row['文件'],np.uint8),1)
   h,ww=p.shape[:2];a=frame(A,n)[y:y+h,x:x+ww];b=frame(B,n)[y:y+h,x:x+ww]
   delta=np.max(cv.absdiff(a,p),axis=2);level=min(6,int(delta.max()));assert level>0
   mask=delta>=level
   assert mask.any()
   old=float(cv.absdiff(a,p)[mask].mean());new=float(cv.absdiff(b,p)[mask].mean())
   rows.append({'帧':n,'测量阈值':level,'活动像素数':int(mask.sum()),'修补前对目标平均差':round(old,2),'落版对目标平均差':round(new,2),'对照位置':[x,y,ww,h]})
   if n-1 in clips:continue
   clips[n]=(x,y,ww,h)
   ys,xs=np.where(mask);xl,xh=np.quantile(xs,[.02,.98]);yl,yh=np.quantile(ys,[.02,.98])
   side=int(max(90,min(420,max(xh-xl,yh-yl)*1.1)));cx=int(x+(xl+xh)/2);cy=int(y+(yl+yh)/2)
   left=int(np.clip(cx-side/2,0,1920-side));top=int(np.clip(cy-side/2,0,1080-side));r=np.s_[top:top+side,left:left+side]
   imgs=[np.hstack([tag(cv.resize(frame(v,k)[r],(155,155)),f'{k} V{label}') for k in range(n-1,n+3)]) for v,label in [(A,27),(B,28)]]
   save(d/f'{n}.jpg',np.vstack(imgs))
A.release();B.release();put(d/'活动像素回读.json',rows);print('局部实帧',len(rows),max(i['落版对目标平均差'] for i in rows),flush=True)
spec=importlib.util.spec_from_file_location('phase',prev.parent/'V25/混帧筛查/全片同期差分.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q);q.out=film
with ThreadPoolExecutor(2) as pool:scans=list(pool.map(q.evaluate,range(len(q.ROWS))))
prevscan=read(prev/'制作/全片时序复核明细.json')
def index(s):return {(r['镜'],e['帧']):e for r in s for e in r.get('候选',[])}
aa,bb=index(prevscan),index(scans)
strong=lambda e:len(e['格'])>=4 and e['显著度']>=5
status={'分镜数':len(scans),'可直接比对帧数':sum(r.get('帧数',0) for r in scans),'原有强候选':sum(strong(e) for e in aa.values()),'新版强候选':[[*k,e['格']] for k,e in bb.items() if strong(e)],'修过的两帧周围':[[*k,e['格'],bb.get(k,{}).get('格',[])] for k,e in aa.items() if k[1] in clips]}
put(w/'全片时序复核明细.json',scans);put(w/'全片时序复核摘要.json',status);print(status,flush=True)

