import sys
from pathlib import Path
sys.path.insert(0,'E:/短剧修复/V17/后段')
from v17 import *
D=Path(__file__).parent;f=next((D.parent/'成片').glob('*.mp4'));c=getc(f);v=getc(E/'V17/成片/毛坯人生，精装朋友圈_人物连戏复核_V17.mp4');rows0=[]
for s,frames in [(123,[14035,14036,14051,14059,14060,14088]),(127,[14320,14321,14332,14356,14392,14393,14394])]:
 m={r[0]:np.float32(r[4]) for r in rd(D/f'眼部坐标{s}.json')}
 n0=min(m);ax=max(m)
 for t in frames:
  a=get(c,t);old=get(v,t);xx=m[np.clip(t,n0,ax)];out=np.hstack([put(cv.resize(warp(u,xx,182,138)[27:119,9:170],(172,101)),t) for u in [old,a]]) if t in m else put(cv.resize(a,(344,101)),t);rows0.append(out)
(D/'正式交付123与127接点.jpg').write_bytes(cv.imencode('.jpg',np.vstack(rows0),[1,95])[1].tobytes())
