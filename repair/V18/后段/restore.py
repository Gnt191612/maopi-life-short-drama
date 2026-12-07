from a18 import *
from scipy.ndimage import gaussian_filter1d
from insightface.utils.face_align import estimate_norm
sw=None
photo=im(R/'characters/chen/chen.png');box,point=det.detect(photo);ident=Face(bbox=box[0,:4],kps=point[0]);rec.get(photo,ident);Y,X=np.mgrid[:204,:182].astype('f')
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def rim_band(s):
 # 原机位金属镜圈、镜架鼻桥和镜腿的可见位置。遮罩避开眼珠及眨眼处，像素全部来自实拍原底。
 out=np.zeros_like(Y);cy=69 if s==127 else 70;ry=26 if s!=127 else 25
 for cx in (61,121):
  r=np.sqrt(((X-cx)/27.5)**2+((Y-cy)/ry)**2);r0=ease((r-.48)/.25)*ease((1.44-r)/.29);eyes=ease((np.sqrt(((X-cx)/18)**2+((Y-68)/7.6)**2)-.72)/.42);out=np.maximum(out,r0*eyes)
 bridge=np.exp(-.5*(((X-90)/9.5)**4+((Y-63)/5.5)**4));sl=65-.14*(X-35);tem=np.exp(-.5*(((X-32)/12.)**4+((Y-sl)/4.9)**4))+np.exp(-.5*(((X-149)/9.2)**4+((Y-64)/5.)**4))
 return np.maximum.reduce([out,bridge,tem.clip(0,1)])
def adapt(src,target):
 origin=src.astype('f');dst=target.astype('f');base=origin+cv.GaussianBlur(dst-origin,(0,0),9);hi=origin-cv.GaussianBlur(origin,(0,0),2.3);return np.clip(base+.25*hi,0,255)
def calculate(s,t,z,d,data,adjM,canonical_fallback=None):
 _,bbox,kold,ds,M0,O0,G=data;p=np.float32(kold);m=np.float32(adjM[0]);om=np.float32(adjM[1]);b=np.float32(bbox);q=trans(p,m);proj=warp(z,m,182,204);so=warp(d,om,182,204) if canonical_fallback is None else canonical_fallback
 xa,ya,xb,yb=b;native=z;change=np.zeros_like(proj,dtype='f');classroom=s in (90,91,92,103)
 if classroom:
  global sw
  if sw is None:sw=get_model(str(R/'.tools/models/faceswap/inswapper_128.onnx'),providers=['CPUExecutionProvider'],sess_options=Q)
  # 只处理由白衬衫与固定座次辨认的陈瑶，保护他原来的视线、笑和其他人的发言。
  l=max(0,int(xa-(xb-xa)*.65));r=min(1920,int(xb+(xb-xa)*.65));u=max(0,int(ya-(yb-ya)*.60));v=min(1080,int(yb+(yb-ya)*.6));roi=z[u:v,l:r].copy();fc=Face(bbox=b-[l,u,l,u],kps=p[[38,92,86,52,61]]-[l,u]);res=sw.get(roi,fc,ident,paste_back=True);dm=m.copy();dm[:,2]+=dm[:,:2]@np.float32([l,u]);cd=warp(res,dm,182,204).astype('f')-warp(roi,dm,182,204).astype('f');cd-=.12*cv.GaussianBlur(cd,(0,0),13)
  lip=q[[52,61]].mean(0);mth=np.exp(-.5*(((X-lip[0])/19)**4+((Y-lip[1])/7.4)**4));asp=ease((1-((X-90)/70)**2-((Y-87)/83)**2)*5);skin=ease((Y-26)/13);identity=asp*skin*(1-.42*mth);change=cd*identity[:,:,None]*1.12
 target=proj.astype('f')+change;real=adapt(so,target);rim=rim_band(s)
 if s==91 and canonical_fallback is not None:real=cv.GaussianBlur(real,(0,0),1.8)
 if s==123:rim*=.82
 if s==127:
  # 沿用成片的两只眼和眉毛，仅回贴同一格旧素材保留下来的镜框。
  pass
 native=so.astype('f');sf=native-cv.GaussianBlur(native,(0,0),4.4);tf=target-cv.GaussianBlur(target,(0,0),4.4);protect=np.minimum(*[ease((np.sqrt(((X-v)/21)**2+((Y-68)/8.5)**2)-.76)/.52) for v in (61,121)]);rim*=protect;blend=np.clip(1.55*sf-.70*tf,-36,36);change+=(blend if s in (127,123) else .68*(real-target)+.32*blend)*rim[:,:,None]
 # 使用小补片并保留原图边缘，右、左边界刚越过画面时照常裁切。
 inv=cv.invertAffineTransform(m);co=trans([[5,11],[176,11],[5,180],[176,180]],inv);x0,y0=np.maximum([0,0],np.floor(co.min(0)).astype(int)-7);x1,y1=np.minimum([1920,1080],np.ceil(co.max(0)).astype(int)+8);loc=m.copy();loc[:,2]+=loc[:,:2]@np.float32([x0,y0]);dr=cv.warpAffine(change,cv.invertAffineTransform(loc),(x1-x0,y1-y0),flags=cv.INTER_CUBIC);orig=z[y0:y1,x0:x1];new=np.uint8(np.clip(np.rint(orig.astype('f')+dr),0,255));test=z.copy();test[y0:y1,x0:x1]=new
 return [int(x0),int(y0),new],test,proj,warp(test,m,182,204),so
def run(s,final):
 a,bb=map(int,rows[s][2:4]);c=getc(V);o=getc(raw/'pulled_fun'/f'{rows[s][1]}.mp4');records=rd(D/f'眼部坐标{s}.json');M=np.float32([[r[4],r[5]] for r in records]);sm=.34*gaussian_filter1d(M,.72,axis=0)+.66*M;parts=[];meas=[];ex=[];dest=D/f'白衫陈瑶{s}';dest.mkdir(exist_ok=True);sample=np.unique(np.linspace(1,len(records)-2,min(5,len(records)-2)).astype(int))
 targetn=range(len(records)) if final else sample
 fallback=None
 if s==91:
  sr=rd(D/'眼部坐标90.json')[20];c0=getc(raw/'pulled_fun'/f'{rows[90][1]}.mp4');fallback=warp(get(c0,20),np.float32(sr[5]),182,204);c0.release()
 for j in targetn:
  item=records[j];t,bo=item[:2];z=get(c,t);d=get(o,min(t-a,int(o.get(7))-1));pa,vis,be,af,so=calculate(s,t,z,d,item,sm[j],fallback)
  x,y,im1=pa;h,w=im1.shape[:2];orig=z[y:y+h,x:x+w];dif=cv.absdiff(im1,orig).max(2);ys,xs=np.where(dif>0)
  if len(xs) and final:
   ax=max(0,int(xs.min())-5);bx=min(w,int(xs.max())+6);ay=max(0,int(ys.min())-5);by=min(h,int(ys.max())+6);f=dest/f'{t}.png';f.write_bytes(cv.imencode('.png',im1[ay:by,ax:bx],[16,2])[1].tobytes());parts.append({'帧':t,'x':x+ax,'y':y+ay,'文件':str(f)})
  if j in sample:
   q=np.float32(item[2])[[38,92,86,52,61]];scores=[]
   for v in (z,vis):
    ff=Face(bbox=np.float32(bo),kps=q);rec.get(v,ff);scores.append(round(float(ident.normed_embedding@ff.normed_embedding),3))
   ex.append(np.hstack([put(cv.resize(gg[24:159,12:170],(146,125)),f'{t}') for gg in (be,so,af)]));meas.append([t,scores])
 if final:wr(D/f'陈瑶镜框身份{s}.json',parts)
 write(f'白衫新旧与原框{s}.jpg',np.vstack(ex));wr(D/f'改前后身份{s}.json',meas);print(s,'实做' if final else '样本',len(parts),meas,flush=True)
if __name__=='__main__':
 for x in sys.argv[2:]:run(int(x),sys.argv[1]=='final')


