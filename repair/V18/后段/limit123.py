from pathlib import Path
import sys
sys.path.insert(0,'E:/短剧修复/V17/后段')
from v17 import *
D=Path(__file__).parent;V=E/'V17/成片/毛坯人生，精装朋友圈_人物连戏复核_V17.mp4';c=getc(V);pp=rd(D/'陈瑶镜框身份123.json');out=[];dest=D/'白衫陈瑶123切回';dest.mkdir(exist_ok=True)
for q in pp:
 t=q['帧']
 if t>14059:continue
 if t<=14052:out.append(q);continue
 z=get(c,t);x,y=q['x'],q['y'];pa=cv.imdecode(np.fromfile(q['文件'],np.uint8),1);h,w=pa.shape[:2];orig=z[y:y+h,x:x+w];a=np.clip((14060-t)/8,0,1);a=a*a*(3-2*a);new=np.uint8(np.rint(orig.astype('f')+(pa.astype('f')-orig)*a));fn=dest/f'{t}.png';fn.write_bytes(cv.imencode('.png',new)[1].tobytes());out.append(dict(q,文件=str(fn)))
wr(D/'陈瑶镜框123接回原框.json',out);print(len(out))
