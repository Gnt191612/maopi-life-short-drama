from captionfix import *
n=68;s=int(ROWS[n][2]);data=np.load(PROJECT/f'V12/对白画面/轨迹{n}.npz')
paths=[V]+[p for seg in ['final_fun/real','final_fun/real/_pre_ff','pulled_fun'] if (p:=Path('build/cloud_out')/seg/(ROWS[n][1]+'.mp4')).exists()]
ims=[]
for t in [16,23,24,25,38,65,91,138]:
 qt=[(k,data[k][list(data['t'+k[1:]]).index(t)]) for k in data.files if k.startswith('q') and t in data['t'+k[1:]]];q=qt[0][1];cx,cy=np.int32((q[52]+q[61])/2);w=np.linalg.norm(q[52]-q[61]);x=max(0,int(cx-w*1.3));y=max(0,int(cy-w*.9));x1=int(cx+1.3*w);y1=int(cy+1.75*w);row=[]
 for i,p in enumerate(paths):
  c=capture(p);c.set(1,t+(s if i==0 else 0));ok,z=c.read();assert ok;c.release()
  if i:z=full(z)
  z=cv.resize(z[y:y1,x:x1],(220,175));cv.putText(z,f'{t}/{i}',(3,13),0,.44,(60,255,255),1);row.append(z)
 ims.append(np.hstack(row))
storeimg(D/'周明远下颌旧源.jpg',np.vstack(ims));print([(p.name) for p in paths]);print([(k,data[k][:1,61,:]) for k in data.files if k.startswith('q')])

