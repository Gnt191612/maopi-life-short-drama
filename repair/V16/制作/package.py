from film import *
def combine(specfiles):
 shared=[];masks=[];whole=[];entry=[];blocked=set();art65=[]
 for f in specfiles:
  source=load(f);entry+=source.get('核查',[])
  for st,en,p in source['片段']:whole.append([int(st),int(en),p]);blocked.update(range(st-1,en+1))
  for ps in source['补片']:
   manifest=Path(ps);m=load(manifest);m=m if isinstance(m,list) else m['补片'];sub=[]
   for rec in m:
    t=rec['帧']
    if 6502<=t<6619:
     r={**rec,'文件':str((manifest.parent/Path(rec['文件'])).resolve())};art65.append(r);continue
    sub.append({**rec,'文件':str((manifest.parent/Path(rec['文件'])).resolve())})
    if '参考' in rec:sub[-1]['参考']=rec['参考']
    blocked.update([t-1,t,t+1])
   if sub:
    out=HERE/f'已合并局部{len(masks):02}.json';dump(out,sub);masks.append(str(out))
 if art65:dump(HERE/'并肩上色之前的人物.json',art65)
 rows=load(HERE/'帧间候选清单.json')
 kept=[r for r in rows if r['帧'] not in blocked and not 6355<=r['帧']<6619 and not 9217<=r['帧']<9298]
 clean=HERE/'全片单帧停顿修补.json';dump(clean,kept);masks.append(str(clean))
 out=HERE/'全片修订安排.json';dump(out,{'片段':sorted(whole),'补片':masks,'核查':entry});print('运动中单帧停顿修补',len(kept),'合入双人走位的身份帧',len(art65),'整段',len(whole),'局部组',len(masks))
if __name__=='__main__':combine([Path(p) for p in sys.argv[1:]])
