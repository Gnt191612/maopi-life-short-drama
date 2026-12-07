from captionfix import *
s=int(ROWS[68][2]);n=68;ps=[V]+[Path('build/cloud_out')/sub/(ROWS[68][1]+'.mp4') for sub in ['final_fun/real','pulled_fun']];cc=[capture(p) for p in ps];rows=[]
for j in [10,24,34,35,37,65,91,221,247]:
 imgs=[]
 for i,k in enumerate(cc):
  k.set(1,(s if i==0 else 0)+j);o,z=k.read();assert o
  imgs.append(cv.resize(z,(274,154)))
 rows.append(np.hstack(imgs))
storeimg(D/'跑道机位.jpg',np.vstack(rows));[k.release() for k in cc]

