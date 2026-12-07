from master12 import *
import bisect
def main():
    z,it,bd,ed,bx,au=scene_plan(Path(sys.argv[1]));ss=[(a,b,p) for a,b,p in ed if subtitle_edit(p)]
    todo=[k for k,(l,h) in enumerate(zip(bd,bd[1:])) if any(a<h and b>l for a,b,p in ss)]
    def run(k):return k,encode_one(k,bd[k],bd[k+1],ed,bx,it)
    with ThreadPoolExecutor(2) as pool:outputs=dict(pool.map(run,todo))
    errors=[];background=[];prev=None;c=None;orig=cap(MOVIE)
    for a,b,p in ss:
        ref=cap(p)
        for t in range(a,b):
            k=bisect.bisect_right(bd,t)-1
            if k!=prev:
                if c:c.release()
                c=cap(outputs[k]);prev=k
            x=cvframe(orig,t);y=cvframe(ref,t-a);actual=cvframe(c,t-bd[k]);diff=cv2.absdiff(x,y);mask=cv2.inRange(diff,(0,0,0),(0,0,0))
            delta=cv2.absdiff(y,actual);bg=sum(cv2.mean(delta,mask)[:3])/3;background.append(bg)
            mask=cv2.bitwise_not(mask);n=cv2.countNonZero(mask)
            if n:
                val=sum(cv2.mean(delta,mask)[:3])/3
                old=sum(cv2.mean(diff,mask)[:3])/3
                errors.append([t,n,val,old])
        ref.release()
    orig.release()
    if c:c.release()
    count=sum(x[1] for x in errors)
    obj={'整镜字幕与口型帧数':sum(b-a for a,b,p in ss),'实际差分帧数':len(errors),'逐帧修改像素总数':count,'旧版到修改目标的原始差异':sum(x[1]*x[3] for x in errors)/count,'回编后修改范围平均误差':sum(x[1]*x[2] for x in errors)/count,'回编后外部平均误差':sum(background)/len(background),'最差帧平均误差':max(x[2] for x in errors),'所有改动帧更接近新字幕和新口型目标':all(x[2]<x[3] for x in errors)}
    obj['微小淡出误差不足一个灰阶的近似帧']=[r for r in errors if r[2]>=r[3] and max(r[2],r[3])<1];obj['明显改变的帧均更接近修改目标']=all(r[2]<r[3] or max(r[2],r[3])<1 for r in errors)
    print(obj,sorted(errors,key=lambda r:-r[2])[:5],[r for r in errors if r[2]>=r[3]][:7],flush=True)
    assert obj['明显改变的帧均更接近修改目标'] and obj['最差帧平均误差']<6
    (BASE/'整镜字幕接回核验.json').write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':main()




