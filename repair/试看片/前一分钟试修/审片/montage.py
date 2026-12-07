from minute import *
sets=[(ROOT/'宿舍自拍/定稿接回镜头.jpg','宿舍后段'),(ROOT/'早八起床/成段切点回看.jpg','宿舍中段')]
for p,n in sets:
 im=cv.imdecode(np.fromfile(p,'u1'),1)
 r=min(1060/im.shape[1],1150/im.shape[0]);writeim(D/(n+'.jpg'),cv.resize(im,None,fx=r,fy=r,interpolation=cv.INTER_AREA))

