from base17 import *
import time
f=HERE/'V17全片定妆对照.json'
while not f.is_file():time.sleep(2)
rows=load(f)['逐次'];groups={};c=cap(MOV)
for s,t,fs in rows:
 for bb,key,score,m in fs:
  if key=='chen' and score>.33 and m>.035 and bb[2]-bb[0]>33:groups.setdefault(s,[]).append([t,bb,score])
blocks=[]
for s,vs in groups.items():
 picks=sorted(set(np.linspace(0,len(vs)-1,min(len(vs),4)).astype(int)));ims=[]
 for idx in picks:
  t,bb,score=vs[idx];x,y,u,v=np.float32(bb)*2;w=u-x;h=v-y;im=rd(c,t);crop=im[max(0,int(y-h*.12)):min(1080,int(v+.05*h)),max(0,int(x-.12*w)):min(1920,int(u+.12*w))];ims.append(tag(cv.resize(crop,(140,145)),f'{s}/{t}'))
 while len(ims)<4:ims.append(np.zeros_like(ims[0]))
 blocks.append(np.hstack(ims))
for j in range(0,len(blocks),10):save(HERE/f'V17白衫室友眼镜逐镜{j:02}.jpg',grid(blocks[j:j+10],2))
print('有可辨候选的镜头数',len(groups));c.release()

