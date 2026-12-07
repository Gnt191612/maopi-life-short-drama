import sys
from pathlib import Path
sys.path.insert(0,'E:/短剧修复/V17/后段')
from v17 import *
from lip95 import reg,lm,Q
from insightface.model_zoo import get_model
from insightface.app.common import Face
D=Path(__file__).parent;V=E/'V17/成片/毛坯人生，精装朋友圈_人物连戏复核_V17.mp4'
def mod(n):return get_model(str(Path.home()/'.insightface/models/buffalo_l'/n),providers=['CPUExecutionProvider'],sess_options=Q)
det=mod('det_10g.onnx');det.prepare(ctx_id=-1,input_size=(640,640),det_thresh=.30);rec=mod('w600k_r50.onnx')
def im(p):return cv.imdecode(np.fromfile(p,np.uint8),1)
def face(z):
 b,q=det.detect(z)
 out=[]
 for box,p in zip(b,q):
  if box[2]-box[0]<15:continue
  f=Face(bbox=box[:4],kps=p);rec.get(z,f);out.append([box[:4],p,f.normed_embedding])
 return out
def pp(z,p,scale=1):
 a=p[1]-p[0];d=np.linalg.norm(a);angle=np.arctan2(a[1],a[0]);co,si=np.cos(angle),np.sin(angle);rr=np.float32([[co,si],[-si,co]])*61/max(2,d);return np.float32(np.column_stack([rr,[91,68]-rr@p[:2].mean(0)]))
def write(n,z): (D/n).write_bytes(cv.imencode('.jpg',z,[1,94])[1].tobytes())
def run():
 char=['chen','zhou','lin','wang'];refs=[face(im(R/f'characters/{nm}/{nm}.png'))[0][2] for nm in char];c=getc(V);rowsout=[];sheets=[];info={}
 frames={89:[9366,9490],90:[9600],91:[9648,9700],92:[10108],96:[10817,10940,11230],98:[11428,11542],103:[12039],107:[12553],109:[12747],116:[13557],117:[13601],118:[13641,13668,13689],119:[13717,13767],123:[14041,14088],125:[14170],127:[14325,14332,14356,14384],128:[14399,14409,14463]}
 for s,ts in frames.items():
  for t in ts:
   z=get(c,t);f=face(z);pick=[]
   for box,p,emb in sorted(f,key=lambda v:v[0][0]):
    sim=np.array(refs)@emb;who=char[np.argmax(sim)];m=pp(z,p);u=warp(z,m,182,138)[18:118,4:177];pick.append(put(cv.resize(u,(143,86)),f'{who} {sim.max():.2f}'));rowsout.append([s,t,box.tolist(),p.tolist(),sim.round(3).tolist()])
   thumb=put(cv.resize(z,(200,112)),f'{s}/{t}');grid=np.zeros((112,615,3),np.uint8);grid[:,:200]=thumb
   for i,g in enumerate(pick[:3]):grid[15:101,200+i*138:200+(i+1)*138]=g[:,:138]
   sheets.append(grid)
   if len(sheets)==5 or t==14463:write(f'角色排查{s}_{t}.jpg',np.vstack(sheets));sheets=[]
 wr(D/'角色原位.json',rowsout);print('抽查定位完成',flush=True)
if __name__=='__main__':run()
