from realtime import *
import argparse
def observe(path,ranges,tag):
    folder=D/'定速核验';folder.mkdir(exist_ok=True);report=[]
    vid=cv2.VideoCapture(str(path),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3])
    for seg,(begin,end) in enumerate(ranges):
        # 先读完这个片段，在审片循环内只对内存帧按时钟呈现，磁盘读写不参与计时。
        begin=int(begin);end=int(end);vid.set(1,begin);frames=[]
        for i in range(begin,end):
            ok,frame=vid.read();assert ok,i;z=cv2.resize(frame,(576,324),interpolation=cv2.INTER_AREA);frames.append(cv2.imencode('.jpg',z,[1,87])[1])
        buf=subprocess.check_output([str(FF),'-nostdin','-v','error','-ss',f'{begin/24:.9f}','-i',str(path),'-map','0:a','-t',f'{(end-begin)/24:.9f}','-f','s16le','-ac','1','-ar','48000','pipe:1'])
        assert abs(len(buf)-len(frames)*4000)<=4
        start=time.perf_counter();next_frame=start;periods=[];samples=[];Vprev=None;last=start
        for ix,b in enumerate(frames):
            z=cv2.imdecode(b,cv2.IMREAD_COLOR)
            while True:
                till=next_frame-time.perf_counter()
                if till<=0:break
                time.sleep(max(.0002,min(till,.02)))
            now=time.perf_counter();periods.append(now-last);last=now;next_frame=now+1/24
            rms=np.mean(np.abs(np.frombuffer(buf[4000*ix:4000*(ix+1)],dtype='<i2').astype('f')))
            if ix%12==0 or ix==len(frames)-1:
                v=cv2.resize(z,(240,135));ss=f'{(ix+begin)//1440:02d}:{(ix+begin)//24%60:02d}+{(ix+begin)%24:02d}';cv2.putText(v,ss,(3,14),0,.45,(25,255,240),1);samples.append(v)
        time.sleep(max(0,next_frame-time.perf_counter()));elapsed=time.perf_counter()-start;assert min(periods[1:])>=.0415
        while len(samples)%5:samples.append(np.zeros_like(samples[0]))
        for a in range(0,len(samples),30):storeimg(folder/f'{tag}_{seg:02}_{a:03}.jpg',np.vstack([np.hstack(samples[j:j+5]) for j in range(a,min(a+30,len(samples)),5)]))
        report.append({'首帧':begin,'结束不含':end,'帧数':len(frames),'实际秒':round(elapsed,3),'最短帧间隔毫秒':round(min(periods[1:])*1000,2),'中位帧间隔毫秒':round(float(np.median(periods[1:]))*1000,2)})
    vid.release();(folder/(tag+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8');print(tag,len(report),flush=True)
if __name__=='__main__':observe(V,[[11520,12960]],'V13后段复放')
