from captionfix import *
spec[79]=('然后呢','林晓：然后呢？',32,424)
n=79;s=int(ROWS[n][2]);v=capture(V);v.set(1,s);seq=[];a=layer(n,False);x,y,al,bl=a;h,w=al.shape;L=int(ROWS[n][3])-s+1
for j in range(L):
 ok,im=v.read()
 if j not in [6,8,11,16,21,24,28]:continue
 seq.append(cv.resize(im,(492,277)));print(j,round(float(im[y:y+h,x:x+w][(bl[:,:,1]>220)&(al>.98)].mean()-im[y:y+h,x:x+w][(bl[:,:,1]<22)&(al>.98)].mean()),2))
storeimg(D/'林晓提问落字.jpg',np.vstack(seq))

