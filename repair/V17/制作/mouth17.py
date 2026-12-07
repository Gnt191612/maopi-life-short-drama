from base17 import *
def inspect(a,b):
 d=load(HERE/'局部往返筛查.json');c=cap(V);cards=[];qa=[]
 for i,rs in d[a:b]:
  marks=[]
  for r in rs:
   t=r[0];x,y,u,v=np.array(r[5:9])*2.5;l,m=r[3:5]
   if v-y<115 or l<4.3 or r[1]>42:continue
   neigh=[rec[3] for rec in rs if 2<=abs(t-rec[0])<=12 and abs(r[5]-rec[5])<40]
   marks.append((l*min(3,l/max(2.2,np.median(neigh) if neigh else 2.2))+min(l,m)*.2,r))
  if not marks:continue
  size=min(2,len(marks));used=[]
  for score,r in sorted(marks,key=lambda z:-z[0]):
   t=r[0]
   if any(abs(t-p)<12 for p in used):continue
   used.append(t);x,y,u,v=np.array(r[5:9])*2.5;w=u-x;h=v-y;x1=int(max(0,x-.08*w));x2=int(min(1920,u+.08*w));y1=int(max(0,y+.42*h));y2=int(min(1080,v+.15*h))
   imgs=[tag(cv.resize(rd(c,j)[y1:y2,x1:x2],(132,96)),f'{i} {j}') for j in range(t-2,t+3)];imgs.append(tag(cv.resize(rd(c,t),(171,96)),str(round(score,1))))
   cards.append(np.hstack(imgs));qa.append((int(i),int(t),float(score)))
   if len(used)>=size:break
 for k in range(0,len(cards),8):save(HERE/f'对白细查_{a}_{k}.jpg',np.vstack(cards[k:k+8]))
 dump(HERE/f'对白细查_{a}.json',qa);c.release();print(len(qa),flush=True)
if __name__=='__main__':inspect(int(sys.argv[1]),int(sys.argv[2]))
