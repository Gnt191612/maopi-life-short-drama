from review import *
from base import engine,detect,points
from insightface.utils.face_align import norm_crop
def emb(r,im,k):a=r.get_feat(norm_crop(im,k)).flatten();return a/np.linalg.norm(a)
def run():
 de,lm,rec=engine();refs={};cards=[]
 for n in ('lin','chen','mom','zhou','classA','classB','wang'):
  im=cv.copyMakeBorder(cv.imdecode(np.fromfile(B/f'characters/{n}/{n}.png','u1'),1),128,128,128,128,cv.BORDER_REPLICATE);b,k=de.detect(im);i=np.argmax(b[:,4]);refs[n]=emb(rec,im,k[i]);cards.append(tag(fit(crop(im,b[i,:4],1.65),150,150),n))
 put('角色定妆',np.hstack(cards));c=cap(V);recs={};tiles=[]
 for n in range(43):
  lo,hi=map(int,R[n][2:4]);r=[];prev=[];sheet=[]
  times=sorted(set(np.linspace(lo,hi,7).round().astype(int).tolist()+([609,615,617,619,625,631] if n==6 else [])+([641,647,659,673,675,684,710,732] if n==7 else [])))
  for t in times:
   z=get(c,t);found=detect(z,de)
   if not found and (n in [1,2,33]):
    rot=cv.rotate(z,cv.ROTATE_90_CLOCKWISE);lk=detect(rot,de)
    for b,k in lk:
     s=np.array([[p[1],1079-p[0]] for p in k],'f');left,top,right,bottom=b;found.append((np.float32([top,1079-right,bottom,1079-left]),s))
   for b,k in found:
    if b[2]-b[0]<35:continue
    e=emb(rec,z,k);scores={a:round(float(v@e),3) for a,v in refs.items()};match=max(scores,key=scores.get);img=tag(fit(crop(z,b,1.5),159,155),f'{t} {match} {scores[match]:.2f}');r.append([int(t),b.tolist(),k.tolist(),scores]);sheet.append(img)
   if len(found)>0 and len(sheet)>0 and t==times[len(times)//2]:tiles.append(tag(sheet[-1],str(n)))
  if sheet:put('人物'+str(n),grid(sheet,6))
  recs[n]=r;print(n,end=' ',flush=True)
 (W/'脸部对应.json').write_text(json.dumps(recs,ensure_ascii=False),'utf8');c.release()
if __name__=='__main__':run()
