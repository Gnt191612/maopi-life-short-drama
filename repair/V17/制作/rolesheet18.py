from base17 import *
import time, collections
source=E/'V18';work=source/'制作'
while not list((source/'成片').glob('*V18.mp4')) or not (work/'画面复查区段.json').exists():time.sleep(3)
movie=next((source/'成片').glob('*V18.mp4'));stream=cap(movie)
records=load(HERE/'V17全片定妆对照.json')['逐次']
samples=collections.defaultdict(list)
for s,t,lst in records:samples[s].append((t,lst))
panels=[]
for s,row in enumerate(ROWS):
 lo,hi=map(int,row[2:4]);available=samples[s]
 panels_row=[]
 for f in [.2,.50,.8]:
  target=lo+(hi-lo)*f;t,faces=min(available,key=lambda v:abs(v[0]-target))
  pic=rd(stream,t)
  if f==.50:context=tag(cv.resize(pic,(160,90)),f'{s} {t//1440}:{t//24%60:02}')
  if 59<=t<=140:pic=cv.rotate(pic,cv.ROTATE_90_CLOCKWISE)
  items=[]
  for box,who,score,margin in sorted(faces,key=lambda a:a[0][0]):
   x,y,u,v=[2*q for q in box];h=v-y;w=u-x
   x0=max(0,int(x-.22*w));x1=min(pic.shape[1],int(u+.22*w));y0=max(0,int(y-.4*h));y1=min(pic.shape[0],int(v+.2*h))
   if x1<=x0 or y1<=y0:continue
   items.append(cv.resize(pic[y0:y1,x0:x1],(73,90),interpolation=cv.INTER_AREA))
   if len(items)==3:break
  while len(items)<3:items.append(np.zeros((90,73,3),'u1'))
  panels_row.append(np.hstack(items))
 panels.append(np.hstack([context,*panels_row]))
 if len(panels)==12 or s==len(ROWS)-1:
  save(work/f'全片人物镜头对照_{s-len(panels)+1:03d}.jpg',np.vstack(panels));panels=[]
stream.release()
