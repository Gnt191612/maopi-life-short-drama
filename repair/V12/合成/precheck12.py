from master12 import *
import bisect,sys
def main():
    selected={int(i) for i in sys.argv[2:]}
    z,it,bd,ed,boxes,au=scene_plan(Path(sys.argv[1]))
    cache={};missing=set();orig=cap(MOVIE);clips={};stats=[]
    for t,rows in sorted(boxes.items()):
        k=bisect.bisect_right(bd,t)-1
        if k in missing or (selected and k not in selected):continue
        if k not in cache:
            for old in list(cache):
                if cache[old] is not None:cache[old].release();cache[old]=None
            p=BASE/'缓存镜头'/f'{k:03}_{plansig(k,bd[k],bd[k+1],ed,boxes)}.mp4'
            if not p.with_suffix('.json').exists():missing.add(k);continue
            cache[k]=cap(p)
        ref=next(((p,t-s) for s,e,p in ed if s<=t<e),None)
        if ref:
            f,off=ref
            if f not in clips:clips[f]=cap(f)
            v=cvframe(clips[f],off)
        else:v=cvframe(orig,t)
        a=cvframe(cache[k],t-bd[k]);g,m,rect=regions(t,v,rows)
        if not m.any():continue
        ys,xs=np.where(m);area=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1];mask=m[area].view('u1');old=sum(cv2.mean(cv2.absdiff(g[area],v[area]),mask)[:3])/3;actual=sum(cv2.mean(cv2.absdiff(g[area],a[area]),mask)[:3])/3
        stats.append((t,int(mask.sum()),round(old,3),round(actual,3)))
    for c in [orig,*clips.values(),*cache.values()]:
        if c is not None:c.release()
    if not stats:print('待缓存');return
    counts=sum(s[1] for s in stats);avg=lambda idx:round(sum(s[1]*s[idx] for s in stats)/counts,3)
    report={'已核对的修复帧':len(stats),'涉及镜数':len(cache),'修复像素样本累积':counts,'旧版到目标':avg(2),'已编码到目标':avg(3),'目标更接近的帧':sum(s[3]<s[2] for s in stats),'误差较大的帧':sorted(stats,key=lambda s:-s[3])[:8]}
    print(report,flush=True);assert all(s[3]<11 or s[1]<16 for s in stats),report
if __name__=='__main__':main()




