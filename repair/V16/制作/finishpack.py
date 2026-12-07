from package import *
from cadfix import midpair
sys.path.insert(0,str(E/'V12/合成'));import master12 as master
def cadence():
 out=HERE/'全片修订安排.json';spec=load(out);generic=Path(spec['补片'][-1]);done=load(generic);skip={q['帧'] for q in done};masks={Path(p):load(p) for p in spec['补片'][:-1]};rows={}
 for z in masks.values():
  for q in z:rows.setdefault(q['帧'],[]).append((q['x'],q['y'],Path(q['文件'])))
 found=sorted({6827} | {q['帧'] for q in load(HERE/'帧间候选清单.json') if q['帧'] not in skip and any(i in rows for i in (q['帧']-1,q['帧'],q['帧']+1)) and not any(a-1<=q['帧']<=b for a,b,p in spec['片段'])})
 c=cap(V);flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);flow.setFinestScale(1);cv.setNumThreads(3);fixed={};checks=[];cards=[]
 def corrected(t):
  im=rd(c,t);return master.regions(t,im,rows[t])[0] if t in rows else im
 def motion(a,b):return cv.absdiff(cv.resize(a,(480,270),interpolation=cv.INTER_AREA),cv.resize(b,(480,270),interpolation=cv.INTER_AREA)).mean()
 for t in found:
  a,cur,b=map(corrected,[t-1,t,t+1]);z=midpair(a,b,cur,flow)
  pre,full,p,q=motion(a,cur),motion(a,b),motion(a,z),motion(z,b)
  if p<=pre*1.6 or not .18<p/max(full,.01)<.74 or q>.89*full:continue
  raw=rd(c,t);yy,xx=np.where(np.max(cv.absdiff(z,raw),axis=2)>0);x,y,u,v=int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1
  target=HERE/'帧间补片'/f'人物合成后_{t}.png';target.write_bytes(cv.imencode('.png',z[y:v,x:u],[16,2])[1].tobytes());fixed[t]={'帧':t,'x':x,'y':y,'文件':str(target)}
  checks.append([t,*[round(float(n),3) for n in (pre,full,p,q)]])
  cards.append(np.hstack([tag(cv.resize(im,(232,130)),str(t)+' '+desc) for im,desc in [(a,'A'),(cur,'old'),(z,'new'),(b,'B')]]))
 for f,z in masks.items():
  if any(v['帧'] in fixed for v in z):dump(f,[v for v in z if v['帧'] not in fixed])
 dump(generic,done+list(fixed.values()));dump(HERE/'人物合成后停帧复查.json',checks)
 if cards:save(HERE/'人物合成后运动复核.jpg',np.vstack(cards))
 c.release();print('人物合成后再修停帧',checks,flush=True)
if __name__=='__main__':combine([Path(p) for p in sys.argv[1:]]);cadence()

