from film import *
def native(z):
 return cv.copyMakeBorder(cv.resize(z,(1890,1080),interpolation=cv.INTER_CUBIC),0,0,14,16,cv.BORDER_CONSTANT)
def small(z):return cv.resize(z,(160,90),interpolation=cv.INTER_AREA)[4:75,3:-3].astype('f')
def main():
 src=Path(load(HERE/'冻结镜头原底.json')['87'][0][0]);c=cap(src);v=cap(V);raw=[small(native(rd(c,t))) for t in range(138)]
 tab={}
 for t in range(9160,9298):
  z=small(rd(v,t));err=[np.abs(z-q).mean() for q in raw];s=int(np.argmin(err));tab[t]=[s,round(float(err[s]),2),round(float(err[t-9160]),2)]
 print('相邻镜映射',[(k,tab[k]) for k in [9160,9186,9190,9195,9214,9218,9219,9220,9221,9224,9230,9255,9268,9280]])
 d=np.load(HERE/'上版运动.npy');print('切点',[(t,round(float(d[t,0]),1)) for t in range(9163,9242) if d[t,0]>12])
 ts=[35,40,45,50,55,60,66,75,95,104];save(HERE/'恢复回望同镜.jpg',grid([tag(cv.resize(rd(c,t),(287,162)),str(t)) for t in ts],5))
 c.release();v.release();dump(HERE/'87镜对应.json',tab)
if __name__=='__main__':main()
