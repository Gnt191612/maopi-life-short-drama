from pathlib import Path
import os,time,subprocess,json,cv2,numpy as np,csv
from queue import Queue
from threading import Thread
D=Path(__file__).resolve().parent;PROJECT=D.parent.parent;V=next((PROJECT/'V14/成片').glob('*V14.mp4'));FF=Path('D:/v11/.tools/ffmpeg/ffmpeg.exe')
ROWS=list(csv.reader(next((PROJECT/'V12/GitHub发布').glob('*shotlist.csv')).open(encoding='utf-8-sig')))[1:]
def storeimg(p,img):p.write_bytes(cv2.imencode('.jpg',img,[1,90])[1].tobytes())
def run():
    folder=D/'全片原速';folder.mkdir(exist_ok=True);cv2.setNumThreads(1)
    # 音频按原始采样率同步解码，同时以24格的时钟逐一接收画面。前置读取防止硬盘寻道导致漏帧。
    audio=subprocess.Popen([str(FF),'-v','error','-threads','2','-i',str(V),'-vn','-ac','1','-ar','48000','-f','s16le','pipe:1'],stdout=subprocess.PIPE)
    movie=cv2.VideoCapture(str(V),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3]);assert movie.isOpened();buf=Queue(96)
    def read():
        try:
            for t in range(14650):
                ok,f=movie.read();assert ok,t
                mono=audio.stdout.read(4000);assert len(mono)==4000,t
                small=cv2.resize(f,(576,324),interpolation=cv2.INTER_AREA);buf.put((small,float(np.sqrt(np.mean(np.frombuffer(mono,'<i2').astype('f')**2)))))
        finally:buf.put(None)
    worker=Thread(target=read,daemon=True);worker.start()
    shot=0;tiles=[];seq=[];stats=[];pts=[];prev=None;start=None
    for j in range(14650):
        step=buf.get();assert step is not None,j
        f,rms=step
        if start is None:start=time.perf_counter()
        deadline=start if not pts else start+pts[-1]+1/24;time.sleep(max(0,deadline-time.perf_counter()));pts.append(time.perf_counter()-start)
        if j>int(ROWS[shot][3]):shot+=1;prev=None
        rel=j-int(ROWS[shot][2]);n=int(ROWS[shot][3])-int(ROWS[shot][2])+1
        if rel==0:stats=[];seq=[]
        gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);stats.append([round(float(np.mean(cv2.absdiff(gray,prev))),2) if prev is not None else 0,round(rms,1)]);prev=gray
        if rel in set(np.linspace(0,n-1,5,dtype=int)):
            im=cv2.resize(f,(214,120));cv2.putText(im,f'{shot}  {j//1440:02d}:{j//24%60:02d}+{j%24:02d}',(3,12),0,.35,(20,245,255),1,cv2.LINE_AA);seq.append(im)
        if rel==n-1:
            tiles.append(np.hstack(seq));(folder/f'分镜{shot:03}.json').write_text(json.dumps(stats),'utf8')
            if len(tiles)==6 or shot==len(ROWS)-1:storeimg(folder/f'复看至{shot:03}.jpg',np.vstack(tiles));tiles=[]
        if j%48==0:storeimg(folder/'当前画面.jpg',f)
        if j%720==0:print(j,round(pts[-1],1),flush=True)
    np.save(folder/'实际帧时刻秒.npy',np.array(pts));assert buf.get() is None;worker.join();movie.release();audio.stdout.read();audio.stdout.close();assert audio.wait()==0
    elapsed=time.perf_counter()-start
    assert len(pts)==14650 and elapsed>=609.9
    (folder/'全程记录.json').write_text(json.dumps({'源文件':str(V),'连续画面帧数':len(pts),'分镜数':len(ROWS),'速率':1,'用时秒':round(elapsed,3),'解码采样率':48000,'最短帧间隔毫秒':round(float(np.min(np.diff(pts))*1000),2),'中位帧间隔毫秒':round(float(np.median(np.diff(pts))*1000),2)},ensure_ascii=False,indent=1),'utf8');print('原速通读结束',elapsed,flush=True)
if __name__=='__main__':run()
