from pathlib import Path
import json,subprocess,hashlib,sys,shutil,os,time
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
cv2.setNumThreads(1)
BASE=Path(__file__).resolve().parent;ROOT=BASE.parent;PREV=ROOT.parent/'V11';MOVIE=next((PREV/'成片').glob('*_V11.mp4'))
LIST=PREV/'合成/全片_5523162d3ab8c0/拼接清单.txt'
F=Path('D:/v11/.tools/ffmpeg/ffmpeg.exe');P=F.with_name('ffprobe.exe');SHA='642dd1c49c10fd62241aba46d00d05b59da45c290f82981d92768544d3abeeea'
FRAMES=14650
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ff(*a):
    subprocess.run([str(F),'-nostdin','-hide_banner','-loglevel','error','-xerror',*map(str,a)],check=True)
def probe(path,*a):
    return json.loads(subprocess.check_output([str(P),'-v','error',*a,'-of','json',str(path)]))
def stream(path):return probe(path,'-show_streams')['streams']
def packets(path,which):
    q=probe(path,'-select_streams',which,'-show_entries','packet=pts,dts,duration,flags,data_hash:packet_side_data','-show_data_hash','SHA256')['packets']
    return sorted(q,key=lambda p:p['pts'])
def timeline():
    items=LIST.read_text('utf8').splitlines()
    assert len(items)%2==0 and all(Path(s[6:-1]).exists() for s in items[::2])
    bounds=[0]
    for s in items[1::2]:bounds.append(bounds[-1]+round(float(s.split()[1])*24))
    assert bounds[-1]==FRAMES
    return items,bounds
def length(path):
    s=stream(path)[0]
    assert (int(s['width']),int(s['height']))==(1920,1080) and s['avg_frame_rate']=='24/1',s
    if 'nb_frames' in s:return int(s['nb_frames'])
    if s['codec_name']=='ffv1':
        return int(probe(path,'-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets')['streams'][0]['nb_read_packets'])
    return int(probe(path,'-select_streams','v:0','-count_frames','-show_entries','stream=nb_read_frames')['streams'][0]['nb_read_frames'])
def raw(path,offset,count):
    args=[str(F),'-nostdin','-v','error','-xerror','-threads','2']
    if offset:args+=['-ss',f'{offset/24:.9f}']
    p=subprocess.Popen([*args,'-i',str(path),'-map','0:v:0','-frames:v',str(count),'-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
    try:
        for i in range(count):
            buf=p.stdout.read(3110400)
            assert len(buf)==3110400,(path,offset,i)
            yield buf
        assert not p.stdout.read(1)
    finally:p.stdout.close();assert p.wait()==0
def make_segment(folder,k,lo,hi,edits,items):
    dst=folder/f'镜{k:03}.mp4';old=Path(items[2*k][6:-1])
    cmd=[str(F),'-nostdin','-loglevel','error','-n','-f','rawvideo','-pixel_format','yuv420p','-video_size','1920x1080','-framerate','24','-i','pipe:0','-an','-c:v','libx264','-preset','medium','-crf','12','-threads','3','-x264-params','scenecut=0','-vf','setsar=1','-video_track_timescale','12288','-pix_fmt','yuv420p',str(dst)]
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    sections=[];ptr=lo
    for a,b,p in edits:
        start=max(a,lo);end=min(b,hi)
        if end<=start:continue
        if ptr<start:sections.append((old,ptr-lo,start-ptr))
        sections.append((p,start-a,end-start));ptr=end
    if ptr<hi:sections.append((old,ptr-lo,hi-ptr))
    try:
        for p,off,n in sections:
            for z in raw(p,off,n):enc.stdin.write(z)
    finally:enc.stdin.close()
    assert enc.wait()==0 and length(dst)==hi-lo
    return dst
def remux(folder,items,bounds,active,stop=None):
    use=items[:];stop=FRAMES if stop is None else stop
    last=bounds.index(stop)
    for k,p in active.items():use[k*2]=f"file '{p.resolve().as_posix()}'"
    name='收片' if stop==FRAMES else '开场原速复核';lst=folder/(name+'清单.txt');lst.write_text('\n'.join(use[:last*2])+'\n','utf8')
    dst=folder/(name+'.mp4')
    ar=['-c:a','copy'] if stop==FRAMES else ['-af',f'atrim=end_sample={stop*2000},asetpts=PTS-STARTPTS','-c:a','aac','-b:a','160k']
    ff('-n','-f','concat','-safe','0','-i',lst,'-i',MOVIE,'-map','0:v:0','-map','1:a:0','-c:v','copy',*ar,'-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512','-movflags','+faststart',dst)
    assert length(dst)==stop
    return dst
def verify(dst,edits,touched):
    ss,st=stream(MOVIE),stream(dst);attrs='codec_name profile width height pix_fmt color_space color_range color_transfer color_primaries chroma_location sample_aspect_ratio r_frame_rate avg_frame_rate time_base start_pts duration_ts nb_frames sample_rate channels channel_layout'.split()
    assert len(ss)==len(st)==2 and all(a.get(k)==b.get(k) for a,b in zip(ss,st) for k in attrs)
    with ThreadPoolExecutor(3) as pool:
        old,new=pool.map(lambda f:packets(f,'v:0'),[MOVIE,dst]);a,b=pool.map(lambda f:packets(f,'a:0'),[MOVIE,dst])
    assert len(old)==len(new)==FRAMES and a==b
    assert all(x['pts']==y['pts']==t*512 and x['duration']==y['duration']==512 for t,(x,y) in enumerate(zip(old,new)))
    changed=[t for t,(x,y) in enumerate(zip(old,new)) if x!=y]
    assert set(changed)<=touched
    errors=[]
    for t,u,p in edits:
        for real,wanted in zip(raw(dst,t,u-t),raw(p,0,u-t)):
            x=np.frombuffer(real,'u1')[:2073600].reshape((1080,1920));y=np.frombuffer(wanted,'u1')[:2073600].reshape((1080,1920));e=cv2.absdiff(x,y)
            errors.append(float(cv2.mean(e)[0]))
    assert errors and max(errors)<3.5
    ff('-threads','4','-i',dst,'-map','0:v:0','-map','0:a:0','-f','null','NUL')
    return {'V11校验':digest(MOVIE),'V12校验':digest(dst),'总帧数':FRAMES,'实际换画面帧数':sum(b-a for a,b,_ in edits),'重新编码涉及帧数':len(touched),'未涉及区间完全相同视频包':FRAMES-len(touched),'全片逐包相同原声音频包':len(a),'时间戳逐帧一致':True,'候选到正式MP4逐帧亮度误差均值':round(float(np.mean(errors)),4),'候选到正式MP4最差帧亮度误差':round(max(errors),4),'完整双轨解码通过':True}
def go(planfile):
    plan=json.loads(planfile.read_text('utf-8-sig'));items,bounds=timeline()
    assert digest(MOVIE)==SHA
    edits=sorted([(int(e[0]),int(e[0])+length(Path(e[1])),Path(e[1])) for e in plan['替换']])
    assert edits and edits[0][0]>=0 and edits[-1][1]<=FRAMES and all(edits[j][1]<=edits[j+1][0] for j in range(len(edits)-1))
    key=hashlib.sha256(''.join(f'{a}|{b}|{digest(p)}|' for a,b,p in edits).encode()).hexdigest()[:12]
    folder=BASE/f'版本_{key}';folder.mkdir(exist_ok=True)
    receipt=folder/'核验.json'
    if receipt.exists():
        assert json.loads(receipt.read_text('utf8'))['V12校验']==digest(folder/'收片.mp4')
        print(folder.resolve(),flush=True);return
    active={};touched=set()
    for k,(lo,hi) in enumerate(zip(bounds,bounds[1:])):
        if any(a<hi and b>lo for a,b,_ in edits):
            active[k]=make_segment(folder,k,lo,hi,edits,items);touched.update(range(lo,hi))
    dst=remux(folder,items,bounds,active);print('工作成片',dst.resolve(),flush=True)
    report=verify(dst,edits,touched)
    assert report['V11校验']==SHA
    stop=next(t for t in bounds if t>=max(edits[-1][1]+48,int(plan.get('预览至少到帧',0))))
    prev=remux(folder,items,bounds,active,stop)
    with ThreadPoolExecutor(2) as pool:
        master,sample=pool.map(lambda f:packets(f,'v:0'),[dst,prev])
    assert sample==master[:stop],stop
    start=time.perf_counter();ff('-readrate','1','-threads','3','-i',prev,'-f','null','NUL')
    report.update({'替换范围左闭右开':[[a,b] for a,b,_ in edits],'复核视频帧数':stop,'复核视频画面逐包等于正式片':True,'复核视频原速回读实际秒':round(time.perf_counter()-start,2),'复核视频SHA256':digest(prev),'工作片字节':dst.stat().st_size})
    receipt.write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8');print(receipt,report,flush=True)
if __name__=='__main__':go(Path(sys.argv[1]))



