from preview15 import wait_path
from cadence import observe,D,PROJECT,storeimg
from pathlib import Path
import json,cv2,numpy as np,sys
def windows():
    d=json.loads((D/'合片清单.json').read_text('utf8'));ts=set()
    import master as mm
    for s,p in d['替换']:ts.update(range(s,s+mm.c.length(Path(p))))
    for p in d['局部清单']:
        r=json.loads(Path(p).read_text('utf-8-sig'));r=r if isinstance(r,list) else r['补片'];ts.update(x['帧'] for x in r)
    groups=[]
    for t in sorted(ts):
        if not groups or t-groups[-1][-1]>26:groups.append([])
        groups[-1].append(t)
    from realtime import ROWS
    ranges=[]
    for row in ROWS:
        lo,hi=int(row[2]),int(row[3]);selected=sorted(t for t in ts if lo<=t<=hi)
        if selected:
            # 一并覆盖上一镜末一秒、本镜全部和下一镜首一秒。
            a,b=max(0,lo-24),min(14650,hi+25)
            if ranges and ranges[-1][1]>=a:ranges[-1][1]=max(b,ranges[-1][1])
            else:ranges.append([a,b])
    return ranges
if __name__=='__main__':
    p=wait_path();ws=windows();print('原速复看修复前后区间',len(ws),sum(b-a for a,b in ws)/24,flush=True);observe(p,ws,'V15接回原片')
