from compose12 import *
import argparse
from collections import defaultdict
def scene_plan(planfile):
    z=json.loads(planfile.read_text('utf-8-sig'));items,bounds=timeline()
    edits=sorted((int(s),int(s)+length(Path(p)),Path(p)) for s,p in z.get('替换',[]))
    assert all(0<=s<e<=FRAMES for s,e,p in edits) and all(e<=s1 for (s,e,p),(s1,e1,p1) in zip(edits,edits[1:]))
    boxes=defaultdict(list)
    for path in z.get('局部清单',[]):
        p=Path(path);parts=json.loads(p.read_text('utf-8-sig'))
        if isinstance(parts,dict):parts=parts['补片']
        for row in parts:
            t=int(row['帧']);file=(p.parent/Path(row['文件'])).resolve()
            assert 0<=t<FRAMES and file.is_file(),(t,file)
            bas=row.get('参考','V11');assert (bas=='候选')==any(a<=t<b for a,b,_ in edits),(t,bas)
            boxes[t].append((int(row['x']),int(row['y']),file))
    audio=Path(z['音轨']) if z.get('音轨') else MOVIE
    assert audio.is_file()
    return z,items,bounds,edits,boxes,audio
def regions(t,base,rows):
    goal=base.copy();used=np.zeros(base.shape[:2],bool);rect=[]
    for x,y,p in rows:
        im=cv2.imdecode(np.fromfile(p,dtype=np.uint8),cv2.IMREAD_COLOR);assert im is not None,p
        h,w=im.shape[:2];assert 0<=x<x+w<=1920 and 0<=y<y+h<=1080,(t,x,y,w,h)
        sh=np.s_[y:y+h,x:x+w];v=np.any(base[sh]!=im,axis=2)
        if np.any(used[sh]&v):assert not np.any(used[sh]&v&np.any(goal[sh]!=im,axis=2)),(t,p)
        goal[sh][v]=im[v];used[sh]|=v;rect.append((x,y,x+w,y+h))
    return goal,used,rect
def blend(raw_image,base,goal,mask):
    if not mask.any():return raw_image
    yy,xx=np.where(mask);x=int(xx.min())//2*2;y=int(yy.min())//2*2;u=(int(xx.max())//2+1)*2;v=(int(yy.max())//2+1)*2
    delta=goal[y:v,x:u].astype(np.float32)-base[y:v,x:u]
    dy=cv2.transform(delta,np.float32([[.098,.504,.257]]))
    chroma=cv2.transform(cv2.resize(delta,((u-x)//2,(v-y)//2),interpolation=cv2.INTER_AREA),np.float32([[.439,-.291,-.148],[-.071,-.368,.439]]))
    buf=np.frombuffer(raw_image,np.uint8).copy();sz=1920*1080
    for arr,step,change in [(buf[:sz].reshape(1080,1920),1,dy),(buf[sz:sz*5//4].reshape(540,960),2,chroma[:,:,0]),(buf[sz*5//4:].reshape(540,960),2,chroma[:,:,1])]:
        roi=arr[y//step:v//step,x//step:u//step];roi[:]=np.uint8(np.clip(np.rint(roi.astype('f')+change),0,255))
    return buf
def precise_fade(raw_image,base,goal,mask):
    # 极浅淡出在4:2:0下接近单级量化。用发行版同一色彩变换选择最接近目标的亮度。
    shape=(1080,1920);buf=np.frombuffer(raw_image,'u1');yn=1920*1080
    offsets=[-1,1,-2,2,-3,3];frames=[]
    for v in offsets:
        part=buf.copy();plane=part[:yn].reshape(shape)
        plane[mask]=np.clip(plane[mask].astype('i2')+v,0,255).astype('u1');frames.append(part)
    cmd=[str(F),'-v','error','-threads','1','-f','rawvideo','-pixel_format','yuv420p','-video_size','1920x1080','-i','pipe:0','-f','rawvideo','-pix_fmt','bgr24','pipe:1']
    data=subprocess.check_output(cmd,input=b''.join(f.tobytes() for f in frames));sims=np.frombuffer(data,'u1').reshape(len(offsets),1080,1920,3)
    best=np.abs(base[mask].astype('i2')-goal[mask]).sum(1);ybase=buf[:yn].reshape(shape)[mask].copy();local=ybase.copy()
    for v,frame in zip(offsets,sims):
        err=np.abs(frame[mask].astype('i2')-goal[mask]).sum(1);chosen=err<best
        local[chosen]=np.clip(ybase[chosen].astype('i2')+v,0,255);best[chosen]=err[chosen]
    out=buf.copy();out[:yn].reshape(shape)[mask]=local;return out
def cap(p):return cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
def cvframe(stream,off):
    current=round(stream.get(1));gap=off-current
    if 0<gap<=35:
        for _ in range(gap):assert stream.grab()
    elif gap:assert stream.set(1,off)
    ok,z=stream.read();assert ok and round(stream.get(1))==off+1;return z
def roi_filter(lo,hi,boxes):
    if os.environ.get('V12_ROI','1')!='1':return ''
    rect=[]
    for t in range(lo,hi):
        for x,y,p in boxes.get(t,[]):
            with p.open('rb') as f:
                hdr=f.read(24)
            assert hdr[:8]==bytes.fromhex('89504e470d0a1a0a')
            w=int.from_bytes(hdr[16:20],'big');h=int.from_bytes(hdr[20:24],'big');rect.append((x,y,x+w,y+h))
    if not rect:return ''
    x=max(0,min(r[0] for r in rect)-16);y=max(0,min(r[1] for r in rect)-16)
    u=min(1920,max(r[2] for r in rect)+16);v=min(1080,max(r[3] for r in rect)+16)
    return f',addroi=x={x}:y={y}:w={u-x}:h={v-y}:qoffset=-1/3'
def subtitle_edit(file):
    return file.suffix.lower()=='.mkv' and '字幕' in file.name
def plansig(k,lo,hi,edits,boxes):
    sig=hashlib.sha256(('原生差分2-'+SHA+str(k)+roi_filter(lo,hi,boxes)).encode())
    for s,e,p in edits:
        if s<hi and e>lo:
            sig.update(str((s,e)).encode()+digest(p).encode())
            if subtitle_edit(p):sig.update(b'native-yuv-subtitle-v3-qp1' if '口形' in p.name else b'native-yuv-subtitle-v1-crf6')
    for t in range(lo,hi):
        for x,y,p in boxes.get(t,[]):sig.update(str((t,x,y)).encode()+digest(p).encode())
    return sig.hexdigest()
def encode_one(k,lo,hi,edits,boxes,items):
    cache=BASE/'缓存镜头';cache.mkdir(exist_ok=True);sig=plansig(k,lo,hi,edits,boxes)
    dst=cache/f'{k:03}_{sig}.mp4';note=dst.with_suffix('.json')
    if note.exists() and dst.exists():
        assert digest(dst)==json.loads(note.read_text('utf8'))['SHA256'] and length(dst)==hi-lo
        return dst
    old=Path(items[k*2][6:-1]);tmp=dst.with_name(dst.stem+f'.{os.getpid()}.mp4');assert not tmp.exists()
    orig_keys=probe(old,'-select_streams','v','-show_entries','packet=pts_time,flags')['packets']
    keys=','.join(p['pts_time'] for p in orig_keys if 'K' in p['flags'])
    special=[p for s,e,p in edits if s<hi and e>lo and subtitle_edit(p)]
    control=['-qp','1'] if any('口形' in p.name for p in special) else ['-crf','6' if special else '12']
    extra=':ipratio=1:pbratio=1:qpmin=1:qpmax=1:psy=0:trellis=0:deadzone-inter=0:deadzone-intra=0:no-dct-decimate=1' if control[0]=='-qp' else ''
    cmd=[str(F),'-nostdin','-loglevel','error','-n','-f','rawvideo','-pixel_format','yuv420p','-video_size','1920x1080','-framerate','24','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast',*control,'-threads','3','-force_key_frames',keys,'-x264-params','scenecut=0'+extra,'-vf','setsar=1'+roi_filter(lo,hi,boxes),'-video_track_timescale','12288','-pix_fmt','yuv420p',str(tmp)]
    writer=subprocess.Popen(cmd,stdin=subprocess.PIPE);cvstreams={}
    def actual(file,off):
        if file not in cvstreams:cvstreams[file]=cap(file)
        return cvframe(cvstreams[file],off)
    seq=[];pos=lo
    for s,e,p in edits:
        a=max(s,lo);b=min(e,hi)
        if b<=a:continue
        if pos<a:seq.append((pos,a,old,pos-lo,MOVIE,pos))
        seq.append((a,b,p,a-s,p,a-s));pos=b
    if pos<hi:seq.append((pos,hi,old,pos-lo,MOVIE,pos))
    try:
        for a,b,p,j,cvpath,cvoff in seq:
            native=subtitle_edit(p)
            for i,buf in enumerate(raw(old if native else p,a-lo if native else j,b-a)):
                t=a+i
                if native:
                    baseline=actual(MOVIE,t);target=actual(cvpath,cvoff+i)
                    if t in boxes:target,_,_=regions(t,target,boxes[t])
                    diff=cv2.absdiff(target,baseline);mask=cv2.inRange(diff,(0,0,0),(0,0,0))==0
                    if mask.any() and '口形' in p.name and sum(cv2.mean(diff,mask.view('u1'))[:3])/3<1.05:
                        buf=precise_fade(buf,baseline,target,mask)
                    else:buf=blend(buf,baseline,target,mask)
                elif t in boxes:
                    v=actual(cvpath,cvoff+i);g,m,_=regions(t,v,boxes[t]);buf=blend(buf,v,g,m)
                writer.stdin.write(buf)
    finally:
        writer.stdin.close()
        for c in cvstreams.values():c.release()
    assert writer.wait()==0 and length(tmp)==hi-lo
    tmp.replace(dst);note.write_text(json.dumps({'SHA256':digest(dst),'帧数':hi-lo}),'utf8')
    print('完成镜',k,flush=True);return dst
def join(folder,items,bounds,replaced,audio,ending):
    ls=items.copy()
    for k,p in replaced.items():ls[k*2]=f"file '{p.resolve().as_posix()}'"
    dst=folder/('工作成片.mp4' if ending==FRAMES else '开场原速复核.mp4')
    if dst.exists():
        try:
            if length(dst)==ending:return dst
        except (subprocess.SubprocessError,ValueError,KeyError,AssertionError):pass
        dst.rename(dst.with_name(dst.stem+f'_未完成_{time.time_ns()}.mp4'))
    staging=dst.with_name(dst.stem+f'.{os.getpid()}.mp4')
    listing=dst.with_suffix('.txt');listing.write_text('\n'.join(ls[:2*bounds.index(ending)])+'\n','utf8')
    if ending==FRAMES:astream=['-c:a','copy']
    else:astream=['-af',f'atrim=end_sample={ending*2000},asetpts=PTS-STARTPTS','-c:a','aac','-b:a','192k']
    ff('-n','-f','concat','-safe','0','-i',listing,'-i',audio,'-map','0:v:0','-map','1:a:0','-c:v','copy',*astream,'-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512','-movflags','+faststart',staging)
    assert length(staging)==ending;staging.replace(dst);return dst
def compare(dst,edits,boxes,touched,audio):
    s0,s1=stream(MOVIE),stream(dst)
    attrs='codec_name profile width height pix_fmt color_range color_transfer color_primaries color_space r_frame_rate avg_frame_rate time_base nb_frames duration_ts start_pts channels channel_layout sample_rate sample_aspect_ratio'.split()
    assert len(s0)==len(s1)==2 and all(x.get(k)==y.get(k) for x,y in zip(s0,s1) for k in attrs)
    with ThreadPoolExecutor(3) as pool:
        a,b=pool.map(lambda f:packets(f,'v'),[MOVIE,dst]);new,saved=pool.map(lambda f:packets(f,'a'),[audio,dst])
    assert len(a)==len(b)==FRAMES and new==saved
    assert all(x['pts']==y['pts']==t*512 and x['duration']==y['duration']==512 for t,(x,y) in enumerate(zip(a,b)))
    assert all(a[t]==b[t] for t in range(FRAMES) if t not in touched)
    errs=[];rois=[];streammap={}
    def get(p,t):
        if p not in streammap:streammap[p]=cap(p)
        return cvframe(streammap[p],t)
    events=set(boxes)|{t for a,b,p in edits for t in range(a,b)}
    for t in sorted(events):
        orig=next(((p,t-s) for s,e,p in edits if s<=t<e),None);v=get(*(orig or (MOVIE,t)));act=get(dst,t)
        mask=None
        if t in boxes:target,mask,rect=regions(t,v,boxes[t])
        else:target=v
        diff=cv2.absdiff(target,act);errs.append(sum(cv2.mean(diff)[:3])/3)
        if mask is not None and mask.any():
            x=min(r[0] for r in rect);y=min(r[1] for r in rect);xx=max(r[2] for r in rect);yy=max(r[3] for r in rect);area=np.s_[y:yy,x:xx];m=mask[area].view(np.uint8)
            expected=cv2.absdiff(target[area],v[area]);n=int(cv2.countNonZero(m))
            rois.append([t,sum(cv2.mean(diff[area],m)[:3])/3,n,sum(cv2.mean(expected,m)[:3])/3])
    for z in streammap.values():z.release()
    assert not errs or max(errs)<6.5;assert all(x[1]<11 or x[2]<16 for x in rois),sorted(rois,key=lambda x:-x[1])[:3]
    ff('-threads','4','-i',dst,'-map','0:v','-map','0:a','-f','null','NUL')
    return {'全片帧数':FRAMES,'成片时长秒':FRAMES/24,'实改画面帧数':len(events),'重新编码涉及帧数':len(touched),'原封保留视频包数':FRAMES-len(touched),'全片画面时间戳逐帧一致':True,'发行音轨时间戳和包哈希全部一致':len(saved),'V11文件校验':digest(MOVIE),'V12文件校验':digest(dst),'目标帧到正式MP4平均画面绝对误差':round(float(np.mean(errs)),3) if errs else 0,'按实改像素加权的口型目标改变量':round(sum(z[2]*z[3] for z in rois)/max(1,sum(z[2] for z in rois)),3),'按实改像素加权的口型落盘误差':round(sum(z[2]*z[1] for z in rois)/max(1,sum(z[2] for z in rois)),3),'最大工作区误差（含边界）':max(rois,key=lambda v:v[1]) if rois else [],'完整音画解码通过':True}
def go(planfile,pre):
    assert digest(MOVIE)==SHA
    z,items,bounds,edits,boxes,aud=scene_plan(planfile)
    targets=set(boxes)|{t for s,e,p in edits for t in range(s,e)};use=[k for k,(a,b) in enumerate(zip(bounds,bounds[1:])) if any(a<=t<b for t in targets)]
    def do(k):return k,encode_one(k,bounds[k],bounds[k+1],edits,boxes,items)
    with ThreadPoolExecutor(2) as pool:files=dict(pool.map(do,use))
    if pre:return
    sig=hashlib.sha256(''.join([digest(aud),*[p.stem for _,p in sorted(files.items())]]).encode()).hexdigest()[:14]
    folder=BASE/f'合片_{sig}';folder.mkdir(exist_ok=True);report=folder/'发行核验.json'
    if report.exists():
        assert json.loads(report.read_text('utf8'))['V12文件校验']==digest(folder/'工作成片.mp4');print('已验证成片',folder);return
    dst=join(folder,items,bounds,files,aud,FRAMES);print('工作成片可回看',dst.resolve(),flush=True)
    involved={t for k in files for t in range(bounds[k],bounds[k+1])}
    out=compare(dst,edits,boxes,involved,aud);out['发行音轨']=str(aud);out['编码分段']=use
    stop=next(t for t in bounds if t>=int(z.get('预览至少到帧',500)));prev=join(folder,items,bounds,files,aud,stop)
    old=packets(dst,'v');prevpk=packets(prev,'v');assert old[:stop]==prevpk
    tm=time.perf_counter();ff('-readrate','1','-i',prev,'-f','null','NUL')
    out['开场回看帧数']=stop;out['开场与正式画面逐包等同']=True;out['开场原速回读记录秒']=round(time.perf_counter()-tm,3);out['成片字节']=dst.stat().st_size
    report.write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8');print(report.resolve(),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('plan');ap.add_argument('--pre',action='store_true');args=ap.parse_args();go(Path(args.plan),args.pre)





















