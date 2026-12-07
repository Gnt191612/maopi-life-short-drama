from a18 import *
d=rd(D/'眼部坐标123.json');pa={a['帧']:a for a in rd(D/'陈瑶镜框身份123.json')};c=getc(V);o=getc(raw/'pulled_fun'/f'{rows[123][1]}.mp4');out=[]
for j in range(0,62,4):
 t,box,p,dd,m,mm,g=d[j];z=get(c,t);don=get(o,min(j,int(o.get(7))-1));r=pa[t];x,y=r['x'],r['y'];f=im(Path(r['文件']));h,w=f.shape[:2];after=z.copy();after[y:y+h,x:x+w]=f;ims=[warp(u,np.float32(mx),182,138)[52:114,27:152] for u,mx in [(z,m),(don,mm),(after,m)]];out.append(np.hstack([put(cv.resize(v,(134,68)),t) for v in ims]))
write('123镜圈残迹逐四帧.jpg',np.vstack(out));
