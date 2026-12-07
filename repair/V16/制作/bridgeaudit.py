from film import *
sys.path.insert(0,str(ORIGSHORT/'制作'))
from cast import engine,candidates,faces,crop
def run():
 det,rec=engine();c=cap(V);refdir=Path('D:/v11/characters');assets=load(HERE/'宿舍衔接素材.json')
 ce=[(V,t, t,'chen') for t in (1434,1456,1473,1486,1502,1512,1530,1540)]+[(V,t,t,'lin') for t in (1543,1559,1573,1592)]+[(Path(assets[9][1]),t,9000+t,'chen') for t in (22,39,56,72)]+[(Path(assets[7][1]),t,7000+t,'lin') for t in (20,41)]
 samples=[]
 for p,t,k,n in ce:
  coc=cap(p);z=rd(coc,t);coc.release();q=faces(z,det,rec);bw,_,_=candidates(cv.imdecode(np.fromfile(refdir/n/(n+'.png'),'u1'),1),det,rec);ref=cv.imdecode(np.fromfile(refdir/n/(n+'.png'),'u1'),1);rf=candidates(ref,det,rec)
  qq=max(q,key=lambda r:np.prod(r[0][2:]-r[0][:2])) if q else None
  pix=tag(crop(z,qq[0],154),f'{k} {float(rf[1]@qq[1]):.2f}') if qq else tag(cv.resize(z,(154,154)),str(k))
  samples.append(np.hstack([crop(ref,bw,154),pix]))
 save(HERE/'接点与两人定妆.jpg',grid(samples,3));c.release()
if __name__=='__main__':run()
