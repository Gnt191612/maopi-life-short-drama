from film import *
def run():
 out={}
 for sk,candidates in load(HERE/'冻结镜头原底.json').items():
  ix=int(sk);lo,hi=map(int,ROWS[ix][2:4]);out[sk]=[];rows=[]
  for p,a,n in [(str(V),lo,hi-lo+1)]+[(p,0,n) for p,n,_ in candidates]:
   c=cap(p);u=[]
   for i in range(n):
    zz=cv.resize(rd(c,a+i),(240,135),interpolation=cv.INTER_AREA);u.append(zz[2:112].astype('i2'))
   ds=[round(float(abs(v-w).mean()),2) for v,w in zip(u,u[1:])];rows.append(ds);c.release()
  out[sk]=rows
  print(ix,[(len(d),sum(x>.32 for x in d),d[-10:]) for d in rows],flush=True)
 dump(HERE/'旧素材帧运动.json',out)
if __name__=='__main__':run()
