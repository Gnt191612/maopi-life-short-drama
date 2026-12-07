from versionreview import setup,b
import time,subprocess,numpy as np,cv2,sys
import scan17 as scan, boards17 as board
previous,movie,work,prior=setup(19)
while not movie.exists() or not (work/'画面复查区段.json').exists() or not (prior/'制作/往返重点.json').exists():time.sleep(3)
shots=b.load(work/'画面复查区段.json')['镜']
cvs=b.ROWS;old=b.load(prior/'制作/局部往返筛查.json');assert len(old)==len(cvs)
import inspect
scan_source=inspect.getsource(scan.scan).replace('if i%12==11 or i==128:', 'if True:')
for s in shots:
 lo,hi=map(int,cvs[s][2:4])
 def stream():
  w,h=768,432
  cmd=[str(b.F),'-v','error','-threads','1','-ss',str(lo/24),'-i',str(movie),'-frames:v',str(hi-lo+1),'-an','-vf',f'scale={w}:{h}:flags=area','-threads','1','-pix_fmt','bgr24','-f','rawvideo','pipe:1']
  proc=subprocess.Popen(cmd,stdout=subprocess.PIPE)
  try:
   for t in range(lo,hi+1):
    data=proc.stdout.read(w*h*3);assert len(data)==w*h*3,t
    yield np.frombuffer(data,'u1').reshape(h,w,3)
  finally:proc.stdout.close();proc.wait()
 stage=work/f'剪点复测{s}';stage.mkdir(exist_ok=True)
 scan.ROWS=[cvs[s]];scan.HERE=stage;scan.V=movie;scan.stream=stream
 writes=scan.dump;rawresult=[]
 def save_rows(p,j):rawresult.append(j)
 scan.dump=save_rows
 # 通用程序按每十二镜落盘，单镜需要在返回边界取回结果。
 import inspect
 source=scan_source
 exec(source,scan.__dict__);scan.scan()
 rows=rawresult[-1][0][1];old[s]=[s,rows];scan.dump=writes;b.dump(stage/'往返数值.json',rows)
cv2.setNumThreads(1);b.dump(work/'局部往返筛查.json',old);board.V=movie;board.HERE=work;board.main()
print('重新核查的镜头',shots,flush=True)
