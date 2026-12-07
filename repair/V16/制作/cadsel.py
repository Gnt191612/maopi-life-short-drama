from film import *
def choose():
 v=np.load(HERE/'上版运动.npy');listc=[]
 for ix,row in enumerate(ROWS):
  lo,hi=map(int,row[2:4])
  if lo<1596:continue
  for t in range(lo+3,hi-3):
   l,du,r=v[t-1,0],v[t,0],v[t+1,0];pre=float(np.median(v[t-3:t,0]));post=float(np.median(v[t+2:t+5,0]))
   if du>min(.25,.16*r,.20*l) or min(pre,post,l,r)<.65 or max(l,r)>26 or max(l/r,r/l)>4:continue
   listc.append([ix,t,*np.round([du,l,r,pre,post],2).tolist()])
 dump(HERE/'单帧停顿候选.json',listc)
 print('按镜筛查的运动中单重复帧',len(listc),sorted(set(r[0] for r in listc)))
if __name__=='__main__':choose()
