from base17 import *
def main():
 data=load(HERE/'局部往返筛查.json');c=cap(V);qs=[]
 for scene,rs in data:
  if not rs:continue
  scored=[]
  for r in rs:
   t=r[0];vals=np.array(r[1:5]);local=[f[1:5] for f in rs if 2<=abs(t-f[0])<=9 and abs(r[5]-f[5])<40]
   med=np.median(local,axis=0) if local else np.zeros(4);score=np.max(vals*vals/(3+np.maximum(3,med)))
   scored.append((score,r,int(np.argmax(vals*vals/(3+np.maximum(3,med))))))
  used=[]
  for s,r,z in sorted(scored,key=lambda k:-k[0]):
   if all(abs(r[0]-u)>8 for u in used):qs.append((s,scene,r,z));used.append(r[0])
   if len(used)>=3:break
 qs.sort(key=lambda j:-j[0]);blocks=[];picked=[];seen=set()
 for sc,j,r,z in qs:
  if len(picked)>=40:break
  if j in seen and sc<130:continue
  seen.add(j);t=r[0];x,y,u,v=np.array(r[5:9])*2.5;h=v-y;w=u-x;cuts=[]
  for f in range(t-2,t+3):
   im=rd(c,f);sl=im[max(0,int(y-h*.35)):min(1080,int(v+.10*h)),max(0,int(x-.22*w)):min(1920,int(u+w*.22))]
   if not sl.size:continue
   cuts.append(tag(cv.resize(sl,(140,145)),f'{j}/{f}'))
  if len(cuts)==5:picked.append([j,*r[:5],round(float(sc),2)]);blocks.append(np.hstack(cuts))
  if len(blocks)==8:save(HERE/f'往返细查{len(picked):02}.jpg',np.vstack(blocks));blocks=[]
 if blocks:save(HERE/f'往返细查{len(picked):02}.jpg',np.vstack(blocks))
 dump(HERE/'往返重点.json',picked);print(picked,flush=True);c.release()
if __name__=='__main__':main()
