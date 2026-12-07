from versionreview import setup
import scan17 as scan, boards17 as boards
import time,subprocess,cv2,numpy as np
_,movie,work,_=setup(18)
while not (work/'全片人物镜头对照_120.jpg').exists() or not (work/'V18全片定妆对照.json').exists():time.sleep(3)
cv2.setNumThreads(1)
scan.V=movie;scan.HERE=work;boards.V=movie;boards.HERE=work
def bounded_stream():
 w,h=768,432
 cmd=[str(scan.F),'-v','error','-threads','1','-i',str(movie),'-an','-vf',f'scale={w}:{h}:flags=area','-pix_fmt','bgr24','-threads','1','-f','rawvideo','pipe:1']
 pipe=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=w*h*3)
 for i in range(scan.N):
  data=pipe.stdout.read(w*h*3);assert len(data)==w*h*3,(i,len(data))
  yield np.frombuffer(data,'u1').reshape(h,w,3)
 assert pipe.wait()==0
scan.stream=bounded_stream;scan.scan();boards.main()
