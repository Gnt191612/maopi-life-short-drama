from minute import *
series=[]
for s in [V,RAW/'s01_00_0001.mp4',SWAP/'s01_00_0001.mp4',RAW.parent/'old_trial/s01_00_0001.mp4']:
 if s.exists():
  size=60 if s==V else native(s);imgs,d=nums(s,size);print(str(s),size,np.round(d[1:12,0],2).tolist(),np.round(d[-8:,0],2).tolist())
  z=np.hstack([cv.resize(imgs[t],(210,119)) for t in [0,size//2,size-1]]);series.append(z)
if series:writeim(D/'校园原底对照.jpg',np.vstack(series))

