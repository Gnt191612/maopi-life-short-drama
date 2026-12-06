from base17 import *
work=E/'V18/制作'
points=load(HERE/'V17全片定妆对照.json')['逐次']
stream=cv.VideoCapture(str(next((E/'V18/成片').glob('*V18.mp4'))),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1]);tiles=[]
photo=cv.imdecode(np.fromfile('D:/v11/characters/lin/lin.png','u1'),1);tiles.append(tag(cv.resize(photo,(200,200)),'reference'))
for i in [16,34,89,92,97,100,117,118,119,120,121,122,123,124,126,127]:
 found=[(t,b) for s,t,fs in points if s==i for b in fs if b[1]=='lin' and b[2]>.3]
 if not found:continue
 for ix in ([.17,.5,.78] if i in (118,127) else [.5]):
  t,box=found[min(len(found)-1,int(ix*len(found)))];x,y,u,v=np.array(box[0])*2
  h=v-y;w=u-x;p=rd(stream,t);src=p[max(0,int(y-.65*h)):min(1080,int(v+.05*h)),max(0,int(x-.37*w)):min(1920,int(u+.37*w))]
  tiles.append(tag(cv.resize(src,(200,200)),f'{i}/{t}'))
save(work/'校园额发同场复核.jpg',grid(tiles,5));stream.release()
