from master import *
dest=D/'原声校验.m4a'
c.ff('-y','-threads','2','-i',V,'-map','0:a:0','-c:a','copy',dest)
a,b=(c.packets(p,'a') for p in [V,dest]);assert a==b;print(len(a),dest.stat().st_size)
