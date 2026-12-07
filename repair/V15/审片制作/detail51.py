from captionfix import *
sources=[Path('build/cloud_out')/p/(ROWS[51][1]+'.mp4') for p in ['final_fun/real','final_fun/real/_pre_ff','pulled_fun','final_pull/lips']]
v=capture(V);s=int(ROWS[51][2]);x,y,a,bl=layer(51,False);rows=[]
for j in [27,29,31,32,33,34]:
 v.set(1,s+j);ok,im=v.read();out=im.copy();p=folder/'51'/f'{j}_0.png';reg=cv.imdecode(np.fromfile(p,'u1'),1);out[y:y+reg.shape[0],x:x+reg.shape[1]]=reg
 x1=611;y1=957;x2=862;y2=1035;li=[im[y1:y2,x1:x2],out[y1:y2,x1:x2]]
 for p in sources:
  if p.exists():
   d=capture(p);d.set(1,j);k,fr=d.read();assert k;d.release();li.append(full(fr)[y1:y2,x1:x2])
 rows.append(np.hstack(li))
storeimg(folder/'手指来源.jpg',np.vstack(rows))
