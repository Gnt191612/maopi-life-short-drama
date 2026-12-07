from pathlib import Path
D=Path(__file__).resolve().parent
old=D.parent.parent/'V14/复看制作'
# 依本轮合片记录生成原速对照，修复段前后保留原镜或跨镜接点。
p=(old/'preview14.py').read_text('utf-8-sig')
i=p.index('windows=[');j=p.index('def wait_path',i)
p=p[:i]+'''def choose():
    from realtime import ROWS
    import json
    data=json.loads((D/'合片清单.json').read_text('utf8'));times=set()
    for f in data['局部清单']:
        R=json.loads(Path(f).read_text('utf-8-sig'));R=R if isinstance(R,list) else R['补片'];times.update(r['帧'] for r in R)
    for a,f in data['替换']:times.update(range(a,a+c.length(Path(f))))
    return sorted(times)
def windows_for_reel():
    ts=choose();wins=[]
    labels={41:'林晓低头看闭馆通知',51:'同学乙捂嘴后放下手',59:'陈瑶低头时的眼镜与额发',69:'周明远在跑道说起成绩',73:'周明远说话时的唇齿',80:'周明远转头说起家人',86:'周明远笑着收口',105:'林晓垂眼说话',115:'林晓在电话里答应补考',121:'周明远说起录取通知',122:'林晓回答补考结果'}
    for row in ROWS:
        n,lo,hi=int(row[0]),int(row[2]),int(row[3]);got=[t for t in ts if lo<=t<=hi]
        if not got:continue
        if len(got)<30:ctr=got[len(got)//2]
        else:ctr=got[min(len(got)-1,int(len(got)*.52))]
        wins.append((max(0,ctr-25),min(14650,ctr+35),labels.get(n,'人物动作与原声衔接'),n not in (41,51,69,80,105,115,122)))
    return wins
''' +p[j:]
p=p.replace('for a,b,tag,allow in windows:', 'for a,b,tag,allow in windows_for_reel():').replace("V13与V14_重点镜头原速对照","V14与V15_重点镜头原速对照").replace('V13 原片','V14 原片').replace("f'V14　","f'V15　").replace("for x,y,p in boxes.get(t,[]):","for x,y,p in boxes.get(t,[]):")
(D/'preview15.py').write_text(p,'utf8')
p=(old/'finalwatch.py').read_text('utf-8-sig').replace('from preview14','from preview15').replace("V14接回原片","V15接回原片");i=p.index('    return [[max(0,g[0]');j=p.index("if __name__",i)
p=p[:i]+'''    from realtime import ROWS
    ranges=[]
    for row in ROWS:
        lo,hi=int(row[2]),int(row[3]);selected=sorted(t for t in ts if lo<=t<=hi)
        if selected:
            # 一并覆盖上一镜末一秒、本镜全部和下一镜首一秒。
            a,b=max(0,lo-24),min(14650,hi+25)
            if ranges and ranges[-1][1]>=a:ranges[-1][1]=max(b,ranges[-1][1])
            else:ranges.append([a,b])
    return ranges
'''+p[j:];(D/'finalwatch.py').write_text(p,'utf8')

