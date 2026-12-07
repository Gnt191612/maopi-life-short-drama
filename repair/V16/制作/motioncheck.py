from film import *
def qa():
 v=cap(V);done=[];cards=[]
 for nm,k0,k1 in [('看手机',6421,6449),('跑道告别',9268,9298),('并肩',6608,6619)]:
  spec=HERE/(nm+'安排.json')
  if not spec.exists():continue
  lo,hi,p=load(spec)['片段'][0];c=cap(p);assert round(c.get(7))==hi-lo;ds=[];prev=None;err=[];words=[]
  for t in range(lo,hi):
   old=rd(v,t);new=rd(c,t-lo);im=cv.resize(new,(288,162),interpolation=cv.INTER_AREA)[3:-18]
   if prev is not None:ds.append(float(cv.absdiff(im,prev).mean()))
   prev=im
   if nm=='跑道告别':
    g,h=[cv.cvtColor(q,cv.COLOR_BGR2GRAY)[942:1060,390:1550] for q in (old,new)];mb=g>227;mc=h>227
    # 跑道画面字幕的白字芯与底部保持同一坐标与出点。
    a,b=np.count_nonzero(mb),np.count_nonzero(mc);words.append((t,int(a),int(b),round(np.count_nonzero(mb&mc)/max(1,np.count_nonzero(mb|mc)),2)))
  ts=sorted(set([lo,k0-1,k0,(k0+k1)//2,k1-1,hi-1]));cards.extend([np.hstack([tag(cv.resize(rd(v,t),(220,124)),str(t)),tag(cv.resize(rd(c,t-lo),(220,124)),str(t))]) for t in ts])
  measured=np.asarray(ds)[k0-lo-1:k1-lo-1];oldmag=np.load(HERE/'上版运动.npy')[k0:k1,0];done.append([nm,lo,hi,round(float(np.median(oldmag)),3),round(float(np.median(measured)),3),min(ds),words[::12]])
  c.release()
 v.release();dump(HERE/'长停顿修复检查.json',done);save(HERE/'长停顿新旧检查.jpg',grid(cards,2));print(done)
if __name__=='__main__':qa()
