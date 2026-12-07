from review import *
import os
os.environ['ROOM_LITE']='1'
OR=E/'试看片/室友与走位修订/近景';sys.path.insert(0,str(OR));import production as pr
import onnxruntime as ort
from scipy.interpolate import PchipInterpolator
OLDF=next((E/'试看片/林晓形象复核/成片').glob('*.mp4'));G=gaussian_filter1d(np.load(OR/'观测.npy'),.77,axis=0);S=gaussian_filter1d(np.load(OR/'同期陈瑶.npy'),.78,axis=0);T=PchipInterpolator([0,5,12,21,35,50,65],[24.,26.,31.,39.,51.,65.,84.]);src=Path(json.loads((OR/'素材.json').read_text('utf8'))[12]);dst=W/'陈瑶边缘';dst.mkdir(exist_ok=True);cv.setNumThreads(1)
def cp():o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1;o.log_severity_level=4;return ort.InferenceSession(str(B/'build/continuity_1203_v2/rvm_mobilenetv3_fp32.onnx'),sess_options=o,providers=['CPUExecutionProvider'])
def mattes():
 mod=cp();state=[np.zeros((1,1,1,1),'f')]*4;c=cap(src);ms=[]
 for i in range(85):
  z=get(c,i);h,w=z.shape[:2];sm=cv.resize(z,(832,476),interpolation=cv.INTER_AREA);ten=np.ascontiguousarray(sm[:,:,::-1].transpose(2,0,1)[None]/255,'f');vals=mod.run(['pha','r1o','r2o','r3o','r4o'],{'src':ten,'downsample_ratio':np.float32([.63]),**dict(zip(['r1i','r2i','r3i','r4i'],state))});state=vals[1:];ms.append(np.uint8(np.rint(np.clip(cv.resize(vals[0][0,0],(w,h)),0,1)*255)))
 c.release();return ms
def mks():
 ms=mattes();r=cap(src);c=cap(V);p=cap(OLDF);rows=[]
 for j in range(66):
  a=G[j];t=j+608;full=get(c,t);z,A=pr.normalized(full,a[:4],a[4:14].reshape(5,2));org=cv.warpAffine(get(p,t),A,(512,512),flags=cv.INTER_LANCZOS4);k=pr.af(a[4:14].reshape(5,2),A);q=pr.af(a[14:].reshape(106,2),A);f=float(T(j));base,sq,sk=pr.srcframe(r,f,S);M=pr.rigid(sq,q,sk,k);raw=cv.warpAffine(base,M,(512,512),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE);i=int(round(f));key=S[i-19];xa=pr.normalized(get(r,i),key[:4],key[4:14].reshape(5,2))[1];alpha=cv.warpAffine(cv.warpAffine(ms[i],xa,(512,512)),M,(512,512));actual=pr.af(sq,M);np.savez_compressed(dst/f'{j:03d}.npz',A=A,z=z,org=org,raw=raw,al=alpha,pts=actual,kp=pr.af(sk,M))
  if j in [0,5,8,10,15,20,26,40,52,64]:
   outlined=z.copy();out=cv.findContours((alpha>128).astype('u1'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0];cv.drawContours(outlined,out,-1,(60,220,30),1)
   rows.append(np.hstack([tag(fit(img,183,185),j) for img in [org,z,raw,outlined]]))
 c.release();r.release();p.release();put('陈瑶原底与真实头缘',grid(rows,2))
if __name__=='__main__':mks()
