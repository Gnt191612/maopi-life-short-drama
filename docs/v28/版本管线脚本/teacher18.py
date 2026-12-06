from base17 import *
from scan17 import detector
from insightface.utils.face_align import norm_crop,estimate_norm
from insightface.model_zoo import get_model
from insightface.app.common import Face
from scipy.ndimage import gaussian_filter1d
import onnxruntime as ort, time
D=E/'V18/王老师';D.mkdir(exist_ok=True);out=D/'老师同镜局部';out.mkdir(exist_ok=True);start,end=9638,10085
def opts():
 q=ort.SessionOptions();q.intra_op_num_threads=2;q.inter_op_num_threads=1;q.enable_cpu_mem_arena=False;q.log_severity_level=3
 return dict(providers=['CPUExecutionProvider'],sess_options=q)
def track():
 net=detector();c=cap(MOV);ts=[];ks=[];br=[];cut=[];last=None
 for t in range(start,end):
  z=rd(c,t);sm=cv.resize(z,(768,432),interpolation=cv.INTER_AREA);bb,keys=net.detect(sm)
  assert keys is not None,t
  which=np.argmax(np.prod(bb[:,2:4]-bb[:,:2],axis=1));b=bb[which,:4]*2.5;k=keys[which]*2.5
  assert b[2]-b[0]>130,t
  if last is not None:
   gh=cv.absdiff(sm,last).mean()
   if gh>19 or np.linalg.norm(k-ks[-1],axis=1).mean()>.12*(b[2]-b[0]):cut.append(t-start)
  ks.append(k);br.append(b);last=sm
 c.release();kk=np.array(ks)
 for ind in np.split(np.arange(end-start),cut):
  if not len(ind):continue
  # 平滑检测误差，保留头部整体移动与各镜切点。
  kk[ind]=gaussian_filter1d(kk[ind],.72,axis=0,mode='nearest')
 np.savez(D/'主讲老师轨迹.npz',k=kk,b=np.array(br),cut=np.array(cut));print('轨迹',len(kk),cut,flush=True)
def load_models():
 op=opts();refdir=Path.home()/'.insightface/models/buffalo_l';reg=get_model(str(refdir/'w600k_r50.onnx'),**op);fac=detector();refs={};swopts=op.copy()
 if os.environ.get('WANG_RENDER_GPU')=='1':
  lib=Path(ort.__file__).parent.parent/'torch/lib'
  if lib.exists():
   handle=os.add_dll_directory(str(lib));os.environ['PATH']=str(lib)+os.pathsep+os.environ['PATH']
   if hasattr(ort,'preload_dlls'):ort.preload_dlls(directory=str(lib))
  swopts['providers']=[('CUDAExecutionProvider',{'gpu_mem_limit':1500*1024**2,'arena_extend_strategy':'kSameAsRequested','cudnn_conv_algo_search':'HEURISTIC','do_copy_in_default_stream':1}),'CPUExecutionProvider']
 sw=get_model(str(Path('D:/v11/.tools/models/faceswap/inswapper_128.onnx')),**swopts);print('模型运行后端',sw.session.get_providers(),flush=True)
 for name in ['wang','lin']:
  im=cv.imdecode(np.fromfile(Path('D:/v11/characters')/name/(name+'.png'),'u1'),1);pad=cv.copyMakeBorder(im,96,96,96,96,cv.BORDER_REPLICATE)
  b,k=fac.detect(pad);j=np.argmax(b[:,4]);ef=reg.get_feat(norm_crop(pad,k[j])).ravel();refs[name]=ef/np.linalg.norm(ef)
 return reg,sw,refs
def ease(a):
 a=np.clip(a,0,1);return a*a*(3-2*a)
def generate(t,z,k,bb,reg,sw,refs,amt):
 model,mat=sw.get(z,Face(kps=k),Face(embedding=refs['wang']),paste_back=False)
 M=mat*2;inv=cv.invertAffineTransform(M);old=cv.warpAffine(z,M,(256,256),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE).astype('f')
 new=cv.resize(model,(256,256),interpolation=cv.INTER_CUBIC).astype('f')
 Y,X=np.indices((256,256),dtype='f');kz=cv.transform(k[None],M)[0]
 cen=float((kz[0,0]+kz[1,0])/2+.12*(kz[2,0]-(kz[0,0]+kz[1,0])/2))
 dx=(X-cen)/90;dy=(Y-146)/111
 mask=ease((1-dx*dx-dy*dy)/.34)*ease((Y-39)/18)*ease((244-Y)/15)
 # 保留原始肤色、眼神光和嘴内明暗变化，只调整角色面部结构。
 diff=new-cv.GaussianBlur(old,(0,0),1.15)
 low=cv.GaussianBlur(diff,(0,0),19)
 delta=diff-.35*low
 delta=cv.GaussianBlur(delta,(0,0),.58)
 mouthcenter=(kz[3]+kz[4])*.5;wide=max(18,float(np.linalg.norm(kz[4]-kz[3])))
 # 从这一格的原嘴唇留回开合、齿缘和唇线，周围的法令纹及下颌用王老师的形象。
 lipdist=((X-mouthcenter[0])/(wide*.69))**2+((Y-mouthcenter[1]-1)/(wide*.30+2))**2
 native_lip=ease((1.13-lipdist)/.80)
 change=delta*(mask*amt*(1-.97*native_lip))[:,:,None]
 invcorn=cv.transform(np.float32([[[0,0],[255,0],[0,255],[255,255]]]),inv)[0]
 x,y=np.maximum(0,np.floor(np.min(invcorn,0)-1)).astype(int);u,v=np.minimum([1920,1080],np.ceil(np.max(invcorn,0)+2)).astype(int)
 inv[:,2]-=[x,y];region=z[y:v,x:u];ch=cv.warpAffine(change,inv,(u-x,v-y),flags=cv.INTER_LINEAR)
 edited=np.uint8(np.clip(np.rint(region.astype('f')+ch),0,255))
 # 精确裁到有效混合区域，避免覆盖同镜其他人或服装。
 ys,xs=np.where(cv.absdiff(edited,region).max(2)>0);assert len(xs)
 l,r=xs.min(),xs.max()+1;a,b=ys.min(),ys.max()+1
 return x+l,y+a,edited[a:b,l:r],M,old
def make(mode):
 reg,sw,refs=load_models();c=cap(MOV);data=np.load(D/'主讲老师轨迹.npz');kr=data['k'];boxes=data['b'];samples=[0,6,12,23,53,105,165,275,303,360,392,446];cards=[];notes=[];rows=[];shapes=[]
 for j in (range(end-start) if mode=='输出' else samples):
  t=start+j;z=rd(c,t);k=kr[j];bb=boxes[j]
  def crop(pic):
   return norm_crop(pic,k,image_size=112)
  def calc(pic):
   f=reg.get_feat(crop(pic)).ravel();f/=np.linalg.norm(f);return [round(float(f@refs[n]),3) for n in ['wang','lin']]
  samplescores=[];ims=[tag(cv.resize(crop(z),(140,140)),f'{t} V17')]
  for amt in ([.97] if mode=='输出' else [.76,.97]):
   x,y,patch,mat,old=generate(t,z,k,bb,reg,sw,refs,amt);f=z.copy();f[y:y+patch.shape[0],x:x+patch.shape[1]]=patch
   if j in samples:
    sc=calc(f);samplescores.append([amt,sc]);ims.append(tag(cv.resize(crop(f),(140,140)),f'{sc[0]} W {sc[1]} L'))
   if mode=='输出':
    p=out/f'{t}.png';p.write_bytes(cv.imencode('.png',patch,[cv.IMWRITE_PNG_COMPRESSION,2])[1].tobytes());rows.append({'帧':t,'x':int(x),'y':int(y),'文件':str(p)});shapes.append(list(patch.shape[:2]))
  if j in samples:cards.append(np.hstack(ims));notes.append([t,calc(z),samplescores])
  if j%60==0:print(mode,t,flush=True)
 c.release();save(D/f'讲台王老师{mode}对照.jpg',grid(cards,3));dump(D/f'讲台王老师{mode}验收.json',notes)
 if mode=='输出':dump(D/'王老师局部.json',rows);print('候验',len(rows),flush=True)
if __name__=='__main__':
 if not (D/'主讲老师轨迹.npz').exists():track()
 make(sys.argv[1])



