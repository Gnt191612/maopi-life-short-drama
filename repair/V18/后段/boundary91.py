from a18 import *
trs=rd(D/'眼部坐标91.json');c=getc(V);cells=[]
for t in range(9658,9672):
 z=get(c,t);cells.append(put(cv.resize(z[714:865,:200],(151,111)),t))
while len(cells)%4:cells.append(np.zeros_like(cells[0]))
write('91背景出画.jpg',np.vstack([np.hstack(cells[i:i+4]) for i in range(0,len(cells),4)]));print('末帧',trs[-1][0],trs[-1][1])
