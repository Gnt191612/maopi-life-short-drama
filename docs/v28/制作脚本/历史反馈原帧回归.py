from pathlib import Path
import cv2 as cv,numpy as np,time,json,hashlib
w=Path(__file__).parent;root=w.parents[1]
while not (w/'画面复查区段.json').is_file():time.sleep(3)
ref=next((root/'V27/成片').glob('*.mp4'));out=next((w.parent/'成片').glob('*.mp4'))
def cap(p):return cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
a,b=cap(ref),cap(out);checks=[]
for lab,c,k in [('开头眉头与在床上看手机',120,24),('二十秒起身',480,24),('白衬衫抬眼',613,24),('宿舍通道转身',702,24),('抬手与脸颊遮挡',799,27),('片头末段穿过床架',1272,30),('图书馆窗边侧转',2055,35),('林晓图书馆近景',2544,40),('图书馆两人耳语',2736,30),('林母拿手机说话',3264,32),('林母第一次闭唇',3312,9),('林母第二次闭唇',3462,9),('同学甲鼻翼和牙齿重影',10498,4),('片尾鼻底',12226,5)]:
 first=c-k;end=c+k;a.set(1,first);b.set(1,first);ident=[];diff=[];sha=hashlib.sha256()
 for n in range(first,end+1):
  ok,u=a.read();ok2,v=b.read();assert ok and ok2
  if np.array_equal(u,v):ident.append(n)
  else:diff.append([n,round(float(cv.absdiff(u,v).mean()),4)])
  sha.update(v.data)
 checks.append({'反馈部位':lab,'区间':[first,end],'实读原帧':end-first+1,'与上一版逐像素完全相同帧':len(ident),'实际有差异':diff,'新版解码像素校验':sha.hexdigest()})
a.release();b.release();(w/'旧反馈镜头正式回归.json').write_text(json.dumps(checks,ensure_ascii=False,indent=1),'utf8')
print([(r['反馈部位'],r['实读原帧'],len(r['实际有差异'])) for r in checks],flush=True)

