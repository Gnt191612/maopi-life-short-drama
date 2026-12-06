from pathlib import Path
import sys,time,os
import base17 as b
import master17 as m
import recheck17 as r
def setup(n):
 movie_root=b.E/f'V{n}';prior=b.E/f'V{n-1}';work=movie_root/'制作';target=movie_root/'成片'
 for p in [work,target]:p.mkdir(exist_ok=True,parents=True)
 previous=next((prior/'成片').glob(f'*V{n-1}.mp4'))
 output=target/f'毛坯人生，精装朋友圈_人物连戏复核_V{n}.mp4'
 for lib in [b,m,r]:
  lib.HERE=work;lib.ROOT=movie_root;lib.V=previous;lib.MOV=output
 return previous,output,work,prior
def config(n,v,work,prior):
 payload=b.load(prior/'制作/成片核验.json')
 check=payload[f'V{n-1}校验']
 lists=[p for p in (prior/'制作').glob('合成_*/工作成片.txt') if p.with_suffix('.mp4').is_file() and os.path.samefile(v,p.with_suffix('.mp4'))]
 assert len(lists)==1 and m.c.digest(v)==check
 for lib in [m.c,m.m]:lib.SHA=check;lib.BASE=work;lib.MOVIE=v;lib.LIST=lists[0]
 m.sha=check
def main():
 n=int(sys.argv[1]);mode=sys.argv[2];v,out,work,prior=setup(n)
 if mode=='导出':
  while not (prior/'制作/成片核验.json').exists():time.sleep(2)
  config(n,v,work,prior);seen=set()
  while True:
   frozen=sorted(work.parent.glob('*/定稿.json'))
   for f in frozen:
    if f not in seen:
     time.sleep(.5);z=b.load(f)
     if z['片段'] or z['补片']:m.build([f],True)
     seen.add(f)
   seal=work/'全片复看已确认.json'
   if seal.exists() and (prior/'制作'/f'V{n-1}整片正常速度/连续播放记录.json').exists():
    approved=[Path(p) for p in b.load(seal)['定稿']]
    if set(approved)==seen and seen:break
   time.sleep(2)
  m.build(approved,False)
  p=work/'成片核验.json';z=b.load(p);older=z.pop('V16校验');new=z.pop('V17校验');z[f'V{n-1}校验']=older;z[f'V{n}校验']=new;b.dump(p,z)
 elif mode=='全片':
  while not (work/'画面复查区段.json').exists() or not out.is_file():time.sleep(2)
  name=f'V{n}整片正常速度';intervals=[(0,b.N/24)];b.play(out,name,intervals);r.make_panels(work/name,f'V{n}全片',intervals)
 elif mode=='剪点':
  while not (work/'画面复查区段.json').exists() or not out.is_file():time.sleep(2)
  shots=b.load(work/'画面复查区段.json')['镜'];intervals=[]
  for s in shots:
   a,c=map(int,b.ROWS[s][2:4]);left=max(0,(a-36)/24);right=min(b.N/24,(c+37)/24)
   if intervals and left<intervals[-1][1]+1:intervals[-1]=(intervals[-1][0],max(right,intervals[-1][1]))
   else:intervals.append((left,right))
  b.dump(work/'已修接镜回放清单.json',intervals);name=f'V{n}接回前后镜头';b.play(out,name,intervals);r.make_panels(work/name,f'V{n}连播',intervals)
if __name__=='__main__':main()

