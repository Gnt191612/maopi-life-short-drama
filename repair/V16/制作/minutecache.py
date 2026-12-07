from master import *
before=HERE/'书包复查前一分钟.mp4'
def copy():
 if not before.exists():os.link(ACTIVE,before)
 else:assert c.digest(before)==c.digest(ACTIVE)
def prime():
 z,items,bounds,w,boxes,_=m.scene_plan(HERE/'预先时间线_一分钟安排.json')
 old=m.packets(before,'v');new=m.packets(ACTIVE,'v')
 assert all(i==j for i,j in zip(old[:1235],new[:1235]))
 cache=HERE/'缓存镜头';ws=[(0,1440,before)];ns=[(0,1440,ACTIVE)];count=0
 for k,(a,b) in enumerate(zip(bounds,bounds[1:])):
  if b>1235:break
  src=cache/f'{k:03}_{m.plansig(k,a,b,ws,boxes)}.mp4';dst=cache/f'{k:03}_{m.plansig(k,a,b,ns,boxes)}.mp4'
  if not src.is_file() or dst.exists():continue
  proof=src.with_suffix('.json');assert proof.is_file() and load(proof)['SHA256']==c.digest(src) and c.length(src)==b-a
  os.link(src,dst);os.link(proof,dst.with_suffix('.json'));count+=1
 print('逐包相同的开头编码段复用',count,flush=True)
if __name__=='__main__':copy() if sys.argv[1]=='存' else prime()
