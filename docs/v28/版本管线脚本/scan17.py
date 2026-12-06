from base17 import *
from collections import deque
import onnxruntime as ort
from insightface.model_zoo import get_model
from scipy.ndimage import maximum_filter1d
def detector():
 opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;opts.log_severity_level=3
 net=get_model(str(Path.home()/'.insightface/models/buffalo_l/det_10g.onnx'),providers=['CPUExecutionProvider'],sess_options=opts);net.prepare(ctx_id=-1,input_size=(512,512),det_thresh=.53);return net
def stream():
 w,h=768,432;p=subprocess.Popen([str(F),'-v','error','-threads','2','-i',str(V),'-an','-vf',f'scale={w}:{h}:flags=area','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
 for t in range(N):
  buf=p.stdout.read(w*h*3);assert len(buf)==w*h*3,t
  yield np.frombuffer(buf,'u1').reshape(h,w,3)
 assert p.wait()==0
def scan():
 net=detector();prev=[];rows=[];g=stream();flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);flow.setFinestScale(0);xx,yy=np.meshgrid(np.arange(144,dtype='f'),np.arange(144,dtype='f'));xy=np.dstack((xx,yy));quad=[(17,73,32,112),(62,92,26,116),(89,118,41,103),(102,132,32,112)]
 for i,rr in enumerate(ROWS):
  a,b=map(int,rr[2:4]);clips=deque(maxlen=3);faces=[];rec=[]
  for t in range(a,b+1):
   im=next(g);gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY);clips.append(gray)
   if (t-a)%8==0:
    bb,k=net.detect(im)
    faces=[] if k is None else [(r[:4],p) for r,p in zip(bb,k) if r[3]-r[1]>=30]
   if len(clips)<3:continue
   for box,k in faces:
    x,y,u,v=box;h=v-y;w=u-x;c=(u+x)/2
    # 对当前画面配准前后实帧，测发缘、眉镜、嘴和下颌的局部往返变化。
    sc=100/max(15,h);M=np.float32([[sc,0,72-sc*c],[0,sc,30-sc*y]])
    gs=[cv.warpAffine(z,M,(144,144),borderMode=cv.BORDER_REPLICATE) for z in clips]
    if min(cv.absdiff(gs[0],gs[1]).mean(),cv.absdiff(gs[1],gs[2]).mean())<.24:continue
    warped=[]
    for z in [gs[0],gs[2]]:
     f=flow.calc(gs[1],z,None);warped.append(cv.remap(z,xy+f,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE).astype('f'))
    p,n=warped;cur=gs[1].astype('f');edge=np.minimum(np.abs(cur-p),np.abs(cur-n))*(np.sign(cur-p)==np.sign(cur-n));edge=np.minimum(80,edge)
    raw=np.float32([cv.resize(edge[lo:hi,le:ri],(6,4),interpolation=cv.INTER_AREA).max() for lo,hi,le,ri in quad])
    if raw.max()>3.5:rec.append([int(t-1),*[round(float(z),2) for z in raw],*[round(float(q),1) for q in box]])
  rows.append([i,rec])
  if i%12==11 or i==128:dump(HERE/'局部往返筛查.json',rows);print(i,flush=True)
if __name__=='__main__':scan()
