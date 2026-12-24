"""只读扫描同一剪辑时间线的最终成片，逐帧保留原始测量。"""
from pathlib import Path
import sys,json,subprocess,hashlib
import cv2 as cv
import numpy as np
import insightface as ins
import onnxruntime as ort

root=Path(__file__).resolve().parents[3]
from 镜头 import cuts
def models():
    ort.set_default_logger_severity(3)
    if hasattr(ort,'preload_dlls'):ort.preload_dlls()
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    providers=['CUDAExecutionProvider','CPUExecutionProvider']
    folder=Path.home()/'.insightface/models/buffalo_l'
    def load(name):
        path=folder/name
        if not path.exists():raise FileNotFoundError(path)
        return ins.model_zoo.get_model(str(path),providers=providers,sess_options=opt)
    det=load('det_10g.onnx')
    det.prepare(ctx_id=0,input_size=(512,512),det_thresh=.32)
    net=load('w600k_r50.onnx')
    mat=ort.InferenceSession(str(root/'build/continuity_1203_v2/rvm_mobilenetv3_fp32.onnx'),sess_options=opt,providers=providers)
    def embed(f,k):
        z=net.get_feat(ins.utils.face_align.norm_crop(f,k)).flatten()
        return z/np.linalg.norm(z)
    refs=[]
    for name in ['lin','chen','zhou','wang','mom','classA','classB']:
        f=cv.imread(str(root/f'dist/cloud_pack/refs/canon_{name}.jpg'))
        boxes,points=det.detect(f)
        refs.append(embed(f,points[boxes[:,4].argmax()]))
    print('运行设备',det.session.get_providers(),net.session.get_providers(),mat.get_providers())
    return det,mat,lambda f,k:np.round(np.stack(refs)@embed(f,k),4).tolist()

def people(mat,f,state):
    src=cv.resize(f,(384,216),interpolation=3)
    rgb=src[:,:,::-1].transpose(2,0,1)[None].astype('f4')/255
    args=[rgb,*state,np.array([1.],dtype='f4')]
    _,a,*state=mat.run(None,dict(zip([t.name for t in mat.get_inputs()],args)))
    mask=(a[0,0]>.46).astype('uint8')
    _,labels,stats,_=cv.connectedComponentsWithStats(mask)
    out=[]
    for j,(x,y,w,h,area) in enumerate(stats[1:],1):
        if area<52 or h<14 or w<5:continue
        rows=(labels[y:y+h,x:x+w]==j).sum(1)
        rgb=src[labels==j]
        out.append([int(x)*5,int(y)*5,int(w)*5,int(h)*5,
                    round(float(np.median(rows[h//5:2*h//5])/h),3),
                    round(float(np.median(rows[h//2:2*h//3])/h),3),
                    *np.median(rgb,axis=0).astype(int).tolist()])
    return sorted(out,key=lambda z:-z[2]*z[3])[:8],state

def detect(f,bodies,det):
    boxes,points=det.detect(f)
    hits=[(b,k,False) for b,k in zip(boxes,points)]
    for x,y,w,h,*_ in bodies[:4]:
        if h>900 or w>780 or any(x-30<k[2,0]<x+w+30 and y-40<k[2,1]<y+h*.55 for b,k,_ in hits):continue
        r=max(96,int(.52*h))
        l,t=max(0,x+w//2-r),max(0,y-int(.24*r))
        crop=f[t:t+2*r,l:l+2*r]
        bb,pp=det.detect(crop)
        for b,k in zip(bb,pp):
            if b[4]<.44 or not (x-15<k[2,0]+l<x+w+15 and y-24<k[2,1]+t<y+.5*h):continue
            hits.append((b+[l,t,l,t,0],k+np.float32([l,t]),True))
            break
    return hits

def bottom_repeat(f):
    # 下沿横向仍有纹理，但多行几乎完全相同，且上方仍有纵向变化。
    strip=f[-96:,32:-32:3,1].astype('f')
    return (strip[-1].std()>2 and np.mean(abs(strip[-1]-strip[-14]))<.32
            and np.mean(abs(strip[-1]-strip[-80]))>2)

def scan(path,out,first=0,stop=cuts[-1]):
    cv.setNumThreads(3)
    cap=cv.VideoCapture(str(path))
    if [cap.get(i) for i in [3,4,5,7]]!=[1920,1080,24,cuts[-1]]:raise ValueError('时间线不匹配，请先更新切点和人物表')
    det,mat,score=models()
    ff=root/'.tools/ffmpeg/ffmpeg.exe'
    sound=np.frombuffer(subprocess.check_output([str(ff),'-v','error','-i',str(path),'-vn','-ac','1','-ar','12000','-f','s16le','-']),'<i2')
    if abs(len(sound)-cuts[-1]*500)>1200:raise ValueError('音轨时长异常')
    prev=None
    repeated=[]
    if first:cap.set(cv.CAP_PROP_POS_FRAMES,first)
    with out.open('w',encoding='utf8') as log:
        for i in range(first,stop):
            ok,f=cap.read()
            if not ok:raise ValueError(f'解码失败 {i}')
            if bottom_repeat(f):repeated.append(i)
            if i in cuts:
                print('镜头',i,flush=True)
                state=[np.zeros((1,1,1,1),'f4')]*4
                prev=None
            if i%3==0 or i in cuts:bodies,state=people(mat,f,state)
            display=cv.rotate(f,cv.ROTATE_90_CLOCKWISE) if 59<=i<112 else f
            faces=[]
            for b,k,retry in detect(display,[] if display is not f else bodies,det):
                w=np.linalg.norm(k[1]-k[0])
                scores=score(display,k) if w>=10 and (i%4==0 or i in cuts) else []
                # 用双眼方向校正头部倾斜，测量嘴部与相邻皮肤的相对变化
                lip=''
                if w>=16:
                    m=k[3:5].mean(0)
                    u=(k[1]-k[0])/w
                    a=np.array([[u[0],u[1]],[-u[1],u[0]]])*28/w
                    patch=cv.warpAffine(display,np.c_[a,[21,13]-a@m],(42,26))
                    lip=cv.resize(cv.cvtColor(patch,cv.COLOR_BGR2GRAY),(21,13),interpolation=3).tobytes().hex()
                faces.append([np.round(b,2).tolist(),np.round(k,2).tolist(),scores,retry,lip])
            small=cv.resize(cv.cvtColor(f,cv.COLOR_BGR2GRAY),(160,90),interpolation=3)
            mask=np.ones_like(small,dtype=bool)
            mask[71:]=False
            for x,y,w,h,*_ in bodies:mask[max(0,y//12-1):(y+h)//12+2,max(0,x//12-1):(x+w)//12+2]=False
            bg=None
            if prev is not None and mask.sum()>1500:
                bg=round(float(cv.absdiff(prev,small)[mask].mean()),3)
            prev=small
            samples=sound[i*500:(i+1)*500].astype('f4')
            db=round(float(10*np.log10(1+np.mean(samples*samples))-90.31),2) if samples.size else -90
            log.write(json.dumps([i,db,bg,bodies,faces],separators=(',',':'))+'\n')
        if stop==cuts[-1] and cap.read()[0]:raise ValueError('额外帧')
    cap.release()
    return repeated
def fingerprint(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(path):
    from 复核 import report
    folder=path.parent/(path.stem+'_巡检')
    folder.mkdir(exist_ok=True)
    tmp=folder/'测量.tmp'
    before=fingerprint(path)
    repeated=scan(path,tmp)
    if fingerprint(path)!=before:raise ValueError('扫描期间影片发生改变')
    tmp.replace(folder/'测量.jsonl')
    (folder/'下沿重复.json').write_text(json.dumps(repeated),'utf8')
    (folder/'来源.sha256').write_text(before,'ascii')
    report(path)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())

