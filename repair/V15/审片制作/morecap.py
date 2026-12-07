from captionfix import *
spec.update({
 50:('厉害厉害','同学甲：哟，晓哥，|今天图书馆学得咋样啊？|八个小时，厉害厉害。',24,370),
 86:('考上了再说','周明远：二战。|这次不打卡了，|考上了再说。',23,370)})
for n in [50,86]:
 a=layer(n,False);x,y,al,bl=a;h,w=al.shape;t=np.load(PROJECT/f'V12/对白画面/轨迹{n}.npz');s=int(ROWS[n][2]);v=capture(V);v.set(1,s);clips=[]
 for j in range(int(ROWS[n][3])-s+1):
  k,im=v.read()
  if j%8:continue
  h0=np.zeros(im.shape[:2],'u1');scores=[]
  for key in [z for z in t.files if z.startswith('q')]:
   tm=t['t'+key[1:]];idx=np.flatnonzero(tm==j)
   if not len(idx):continue
   q=t[key][idx[0]];h0[:]=0;cv.fillConvexPoly(h0,cv.convexHull(q[:33].astype('i')),1)
   y0=int(max(min(q[52,1],q[61,1])-20,0));h0[:y0]=0
   ov=(al>.16)&(h0[y:y+h,x:x+w]>0)
   if ov.sum():scores.append((int(ov.sum()),q))
  if scores:
   num,q=max(scores,key=lambda e:e[0]);ch=q[np.argmax(q[:33,1])];cx,cy=np.int32(ch);u=im[max(0,cy-150):min(1080,cy+115),max(0,cx-260):min(1920,cx+260)]
   tile=cv.resize(u,(310,142));cv.putText(tile,str((j,num)),(1,14),0,.45,(40,255,255),1);clips.append((num,tile))
 v.release()
 if clips:storeimg(folder/f'边缘确认{n}.jpg',np.vstack([z[1] for z in sorted(clips,key=lambda z:-z[0])[:5]]))
 print(n,sorted([z[0] for z in clips],reverse=True)[:4])
