from pathlib import Path
import runpy,sys
D=Path(__file__).resolve().parent
old=D.parent.parent/'V14/复看制作'
def copy(source,name,changes):
    text=(old/source).read_text('utf-8-sig')
    for a,b in changes:
        assert a in text,a;text=text.replace(a,b)
    (D/name).write_text(text,'utf8')
copy('realtime.py','realtime.py',[
    ("'V13/成片'","'V14/成片'"),("*V13.mp4","*V14.mp4"),("Queue(32)","Queue(96)"),
    ("deadline=start+j/24;time.sleep(max(0,deadline-time.perf_counter()));pts.append(time.perf_counter()-start)","deadline=start if not pts else start+pts[-1]+1/24;time.sleep(max(0,deadline-time.perf_counter()));pts.append(time.perf_counter()-start)"),
    ("'最大时钟滞后秒':round(float(np.max(np.array(pts)-np.arange(len(pts))/24)),3)","'最短帧间隔毫秒':round(float(np.min(np.diff(pts))*1000),2),'中位帧间隔毫秒':round(float(np.median(np.diff(pts))*1000),2)"),
    ("assert buf.get() is None","np.save(folder/'实际帧时刻秒.npy',np.array(pts));assert buf.get() is None")])
copy('master.py','master.py',[
    ("P13=ROOT.parent/'V13'","P13=ROOT.parent/'V14'"),("*V13.mp4","*V14.mp4"),("1f38a0851e600d4467eeaa2faf71d3d8b1437586306d09b1ae1a3e5baf28bbc4","9253cd7538784850a59a98bfbc720f62effde406c01738b0efd6daafde6ee594"),
    ("合片_a6a50c8204d8ddc5","定稿_9c7fc1c2afbb261"),("V14文件校验","V15文件校验"),("V13文件校验","V14文件校验"),
    ("人物动作与图书馆连戏修复_V14","人物动作复修_V15")])
copy('cadence.py','cadence.py',[])
copy('overview.py','overview.py',[])
runpy.run_path(str(D/'realtime.py'),run_name='__main__')
