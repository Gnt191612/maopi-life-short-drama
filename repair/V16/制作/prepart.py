from master import *
def go(p):
 s=load(p);blocks=set()
 for a,b,_ in s['片段']:blocks.update(range(a-1,b+1))
 for f in s['补片']:
  for q in load(f):blocks.update(range(q['帧']-1,q['帧']+2))
 _,bound=c.timeline();sel={t for j,(a,b) in enumerate(zip(bound,bound[1:])) if any(x in blocks for x in range(a,b)) for t in range(a,b)}
 clean=[r for r in load(HERE/'帧间候选清单.json') if r['帧'] in sel and r['帧'] not in blocks]
 q=HERE/('预先_'+p.stem+'.json');dump(q,clean);s['补片']=[*s['补片'],str(q)]
 # 预先编码仅使用当前工作区的时间线，避免改写其他任务的合成记录。
 path=HERE/('预先时间线_'+p.stem+'.json');dump(path,{'替换':[[a,f] for a,b,f in s['片段']],'局部清单':s['补片'],'音轨':str(V)})
 z,items,bounds,ws,boxes,_=m.scene_plan(path)
 for k,(a,b) in enumerate(zip(bounds,bounds[1:])):
  if a in sel:m.encode_one(k,a,b,ws,boxes,items)
if __name__=='__main__':go(Path(sys.argv[1]))
