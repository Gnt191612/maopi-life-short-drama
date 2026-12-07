from master12 import *
def main():
    items,bounds=timeline()
    bed=ROOT/'床上候选/床上看手机_120帧.mov';walk=ROOT/'宿舍行走/宿舍下床与行走_470-601.mkv';aud=ROOT/'声音/林晓润色_其余原包保留.m4a'
    assert length(bed)==120 and length(walk)==132 and aud.is_file()
    edits=[(113,233,bed),(470,602,walk)];stop=735
    use=[k for k,(a,b) in enumerate(zip(bounds,bounds[1:])) if any(s<b and e>a for s,e,p in edits)]
    def go(k):return k,encode_one(k,bounds[k],bounds[k+1],edits,{},items)
    with ThreadPoolExecutor(2) as pool:mapping=dict(pool.map(go,use))
    dest=BASE/'开场与宿舍预览';dest.mkdir(exist_ok=True)
    out=join(dest,items,bounds,mapping,aud,stop)
    assert length(out)==stop
    errs=[];clip=cap(out)
    for a,b,p in edits:
        source=cap(p)
        for t in range(a,b):
            expected=cvframe(source,t-a);actual=cvframe(clip,t);errs.append(sum(cv2.mean(cv2.absdiff(expected,actual))[:3])/3)
        source.release()
    clip.release()
    ss=stream(out);verification={'路径':str(out),'帧数':stop,'秒':stop/24,'替换':[{'首帧':a,'尾帧':b-1,'来源':str(p)} for a,b,p in edits],'原速':ss[0]['avg_frame_rate'],'分辨率':[1920,1080],'换镜后到候选帧最大RGB平均误差':max(errs),'音轨':str(aud),'音轨采样率':ss[1]['sample_rate'],'SHA256':digest(out)}
    assert max(errs)<6
    (dest/'开场小样核对.json').write_text(json.dumps(verification,ensure_ascii=False,indent=1),'utf8');print(verification,flush=True)
if __name__=='__main__':main()
