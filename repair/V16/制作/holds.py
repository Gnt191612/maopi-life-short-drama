from film import *
def check():
 raw=np.load(HERE/'上版运动.npy');c=cap(V);issues=[];arr=[]
 for idx,row in enumerate(ROWS):
  lo,hi=map(int,row[2:4])
  if hi<1596:continue
  if np.median(raw[lo+1:hi+1,0])<.55:continue
  bo=raw[lo+1:hi+1,0]<.32;edges=np.flatnonzero(np.diff(np.r_[False,bo,False]))
  for a,b in zip(edges[::2],edges[1::2]):
   if b-a<5:continue
   a=int(a+lo+1);b=int(b+lo+1)
   ss=[max(lo,a-5),a,int((a+b)/2),b-1,min(hi,b+4)]
   line=np.hstack([tag(cv.resize(rd(c,i),(188,106)),f'{idx} / {i}') for i in ss])
   issues.append([idx,a,b,float(np.median(raw[lo+1:hi+1,0]))]);arr.append(line)
 for i in range(0,len(arr),10):save(HERE/f'长停顿候选{i}.jpg',np.vstack(arr[i:i+10]))
 c.release();dump(HERE/'停帧候选.json',issues);print(issues,flush=True)
if __name__=='__main__':check()
