from base17 import *
from scan17 import detector
from insightface.model_zoo import get_model
from insightface.utils.face_align import norm_crop
import onnxruntime as ort,time
def go():
 while not (HERE/'画面复查区段.json').exists() or not MOV.exists():time.sleep(2)
 opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1;opt.log_severity_level=3;opt.enable_cpu_mem_arena=False
 det=detector();rec=get_model(str(Path.home()/'.insightface/models/buffalo_l/w600k_r50.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
 def feat(z,k):
  v=rec.get_feat(norm_crop(z,k)).ravel();return v/max(1e-8,float(np.linalg.norm(v)))
 names=['lin','chen','zhou','wang','classA','classB','mom'];refs=[]
 for name in names:
  z=cv.imdecode(np.fromfile(Path('D:/v11/characters')/name/(name+'.png'),'u1'),1);z=cv.copyMakeBorder(z,96,96,96,96,cv.BORDER_REPLICATE);b,k=det.detect(z);refs.append(feat(z,k[np.argmax(b[:,4])]))
 emb=np.array(refs);all_rows=[];watch=[];prev=[];last=None;i=0
 cmd=[str(F),'-v','error','-threads','2','-i',str(MOV),'-an','-vf',"select=not(mod(n\\,12)),scale=960:540:flags=area",'-fps_mode','vfr','-f','rawvideo','-pix_fmt','bgr24','-']
 pipe=subprocess.Popen(cmd,stdout=subprocess.PIPE)
 for t in range(0,N,12):
  buf=pipe.stdout.read(960*540*3);assert len(buf)==960*540*3,t
  im=np.frombuffer(buf,dtype='u1').reshape(540,960,3)
  while t>int(ROWS[i][3]):i+=1
  z=im;tilted=59<=t<=140
  if tilted:z=cv.rotate(z,cv.ROTATE_90_CLOCKWISE)
  bb,kk=det.detect(z);cur=[]
  for box,k in zip(bb,[] if kk is None else kk):
   x,y,u,v=map(float,box[:4]);wid=u-x
   if wid<30:continue
   s=emb@feat(z,k);idx=np.argsort(-s);q=int(idx[0]);score=float(s[q]);margin=float(s[q]-s[idx[1]])
   a=max(0,int(x-.18*wid));c=min(z.shape[1],int(u+.18*wid));d=max(0,int(y-.30*(v-y)));e=min(z.shape[0],int(v+.13*(v-y)))
   tile=tag(cv.resize(z[d:e,a:c],(115,125)),f'{t} {names[q]}')
   cur.append((np.array([x,y,u,v]),q,score,margin,tile))
   if i!=last:continue
   for b,old,ss,mg,ot in prev:
    inter=np.maximum(0,np.minimum(b[2:],[u,v])-np.maximum(b[:2],[x,y])).prod()
    area=(u-x)*(v-y)+(b[2]-b[0])*(b[3]-b[1])-inter
    if inter/max(1,area)>.46 and old!=q and min(ss,score)>.34 and min(mg,margin)>.055:
     watch.append([i,t,names[old],names[q],round(ss,3),round(score,3),np.hstack([ot,tile])])
  all_rows.append([i,t,[[a.round(1).tolist(),names[q],round(s,3),round(m,3)] for a,q,s,m,_ in cur]])
  prev=cur;last=i
 assert pipe.wait()==0
 dump(HERE/(MOV.parent.parent.name+'全片定妆对照.json'),{'定妆':names,'逐次':all_rows,'同镜变动待辨':[w[:-1] for w in watch]})
 if watch:save(HERE/(MOV.parent.parent.name+'定妆变动细看.jpg'),grid([w[-1] for w in watch],3))
 print('全片半秒采样',len(all_rows),'筛选出的同镜变动',len(watch))
if __name__=='__main__':go()


