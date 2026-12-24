"""按镜头建立短轨迹，缺失、冲突和异常保留原时点。"""
from 镜头 import cuts,expected,roles,spatial,here
import numpy as np
import csv,sys,json
from pathlib import Path
from scipy.optimize import linear_sum_assignment

def timecode(n):
    return f'{n//1440:02}:{n//24%60:02}:{n%24:02}'

def link(memory,boxes,n,gap):
    # 位置和宽度共同匹配，短时遮挡保留编号，禁止同帧重复占用
    keys=[k for k,(t,_) in memory.items() if n-t<=gap]
    result={}
    if keys and boxes:
        prev=np.array([memory[k][1] for k in keys])
        curr=np.array(boxes)
        dist=np.linalg.norm(prev[:,None,:2]-curr[None,:,:2],axis=2)
        scale=curr[None,:,2]/np.maximum(prev[:,None,2],1)
        cost=dist/np.maximum(36,prev[:,None,2])+abs(np.log(np.maximum(scale,.01)))
        for u,v in zip(*linear_sum_assignment(cost)):
            if cost[u,v]<.94:result[v]=keys[u]
    for j,b in enumerate(boxes):
        key=result.setdefault(j,len(memory))
        memory[key]=(n,b)
    return [result[j] for j in range(len(boxes))]

def runs(ids):
    if not ids:return []
    ids=sorted(set(ids))
    out=[];a=b=ids[0]
    for n in ids[1:]:
        if n>b+1:out.append((a,b));a=n
        b=n
    return out+[(a,b)]

def evaluate(rows):
    start,end=rows[0][0],rows[-1][0]+1
    wanted=expected[start]
    events=[]
    def add(level,kind,n,detail,last=None):
        events.append([level,kind,int(n),int(n if last is None else last),detail,start])
    def periods(ids,kind,text,minimum=4,level=2):
        for x,y in runs(ids):
            if y-x+1>=minimum:add(level,kind,x,text,y)
    face_mem={};body_mem={};tracks={};figures={}
    overlap=[];missing=[];small=[];incomplete=[];retry=[];unscored=[];background=[]
    for i,db,bg,people,faces in rows:
        if bg is not None:background.append((bg,i))
        if i%3==0 or i==start:
            boxes=[(x+w/2,y+h/2,w) for x,y,w,h,*_ in people]
            for k,z in zip(link(body_mem,boxes,i,10),people):
                if z[3]>90:figures.setdefault(k,[]).append((i,z))
        boxes=[((l+r)/2,(t+b)/2,r-l) for (l,t,r,b,_),*_ in faces]
        for k,d in zip(link(face_mem,boxes,i,6),faces):
            tracks.setdefault(k,[]).append((i,db,*d))
        if not wanted:continue
        if len(wanted)>1:
            for j,(box,*_) in enumerate(faces):
                l,t,r,b=box[:4]
                for other,*_ in faces[:j]:
                    x,y,u,v=other[:4]
                    area=max(0,min(r,u)-max(l,x))*max(0,min(b,v)-max(t,y))
                    if area>.08*min((r-l)*(b-t),(v-y)*(u-x)):overlap.append(i)
        if not faces:
            missing.append(i)
        elif len(faces)<len(wanted):incomplete.append(i)
        if faces and (max(box[2] for box in boxes)<60 or (len(wanted)>1 and sum(box[2]>=60 for box in boxes)<len(wanted))):small.append(i)
        if any(d[3] for d in faces):retry.append(i)
        if (i%4==0 or i==start) and sum(bool(d[2]) for d in faces)<max(1,len(wanted)):unscored.append(i)
    periods([i for i,_,_,b,f in rows if i in missing and b],'有身体无脸','存在人体前景但身份不可见，复核背身、转身、遮挡',5,1)
    periods(overlap,'双人遮挡','人脸框相交，检查前后人物的五官、眼镜、手指和轮廓',2,1)
    periods(missing,'人脸缺失','背身、遮挡或未检出，身份未判定',1,1)
    periods(incomplete,'人数不足','检出人脸少于预期，检查被挡住的人物',1,1)
    periods(small,'远景','脸宽不足60像素，分数不作为通过依据',1)
    if retry:add(2,'局部补检',retry[0],f'全图检测遗漏，人体区域补检获得人脸共{len(retry)}帧',retry[-1])
    if unscored:add(2,'身份覆盖不足',unscored[0],f'{len(unscored)}个抽测点未得到足够身份分数',unscored[-1])
    if start in spatial:add(1,'空间待核',start,spatial[start],end-1)
    if len(background)>6:
        peak,n=max(background);base=np.median([x for x,_ in background])
        if peak>max(13,base*3.8):add(1,'背景突变',n,f'背景亮度帧差 {peak:.1f}，镜内中位 {base:.1f}，检查运镜和物体跳变')
        if len(background)<.5*len(rows):add(3,'背景覆盖不足',start,'人物遮挡背景过多',end-1)
    else:add(3,'背景覆盖不足',start,'可比背景不足',end-1)
    # 同镜头重新出现也要复检，不能沿用遮挡前的身份分数
    if wanted:
        for a,b in runs(missing):
            if b-a>=4 and b+1<end and a>start:
                add(2,'遮挡后重现',b+1,'核对重现后的五官、发型和衣着是否连续',min(end-1,b+12))
    for key,seq in figures.items():
        if len(seq)<4:continue
        # 采用短时基线，限制视角和景别自然变化带来的误报
        shifts=[]
        for (a,x),(b,y) in zip(seq,seq[1:]):
            if b-a>4:continue
            size=abs(np.log(y[3]/x[3]))
            shape=max(abs(y[4]-x[4]),abs(y[5]-x[5]))
            color=np.mean(np.abs(np.subtract(y[6:],x[6:])))
            shifts.append((max(size/.21,shape/.18,color/39),b,size,shape,color))
        if shifts and max(shifts)[0]>1:
            _,n,h,s,c=max(shifts)
            add(2,'轮廓变化',n,f'人体轨迹{key+1} 高度对数差{h:.2f}，肩腰宽高比变化{s:.2f}，颜色差{c:.0f}，注意遮挡或多人合并')
    found=set();lip_total=0
    for key,seq in tracks.items():
        if not wanted:continue
        label=f'人脸轨迹{key+1}'
        samples=[(i,score) for i,_,box,pts,score,_,_ in seq if score and box[2]-box[0]>=60 and box[-1]>=.55]
        if samples and wanted:
            med=np.median([s for _,s in samples],axis=0)
            role=max(wanted,key=lambda r:med[r])
            tag=roles[role]
            if med[role]>=.36 and med[role]>=max(med)-.05:found.add(role)
            worst,n=min((s[role],i) for i,s in samples)
            if worst<.35 or med[role]-worst>.17 or max(med)-med[role]>.05:
                add(1,'身份疑点',n,f'{label} 对照{tag} 最低{worst:.2f}，中位{med[role]:.2f}，最高匹配{roles[int(np.argmax(med))]}')
        diffs=[];speech=[]
        for i,db,box,pts,s,_,lip in seq:
            if not lip:continue
            p=np.frombuffer(bytes.fromhex(lip),'uint8').reshape(13,21).astype(float)
            speech.append((i,db,p))
        for (a,_,p),(b,db,q),(c,_,r) in zip(speech,speech[1:],speech[2:]):
            if c-a!=2:continue
            lip_total+=1
            def change(z):
                d=abs(q-z)
                return max(0,d[3:11,3:18].mean()-.7*d[:3].mean())
            jump=min(change(p),change(r))
            rev=jump-.5*abs(p-r)[3:11,3:18].mean()
            diffs.append((b,db,change(p),rev))
        if len(diffs)>=4:
            vals=np.array(diffs)
            med=np.median(vals[:,2])
            for col,limit,kind in [(3,6,'嘴部反跳'),(2,max(13,med*3.6),'嘴部突变')]:
                n,db,d,r=vals[vals[:,col].argmax()]
                if (r if col==3 else d)>limit:
                    add(1,kind,n,f'{label} 嘴部变化{d:.1f}，反跳{r:.1f}，同期音量{db:.0f} dBFS')
            if len(wanted)==1:
                periods([int(n) for n,db,d,_ in diffs if db>-30 and d<1.5],'声画待核',label+' 同期有声但口部运动弱，可能是配乐或旁白',10,2)
    for r in set(wanted)-found:add(1,'角色未确认',start,roles[r]+' 缺少可靠匹配，不能判定一致',end-1)
    if wanted and lip_total==0:add(3,'口型不可测',start,'没有连续三帧满足口部测量条件',end-1)
    return events,[start,end,timecode(start),'、'.join(roles[r] for r in wanted),len(missing),len(incomplete),len(small),len(retry),len(unscored),lip_total,len(events)]

def export(folder,name,cols,rows):
    with (folder/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)

def frame(t):
    m,s,f=map(int,t.split(':'))
    return (m*60+s)*24+f

def report(path):
    import hashlib
    folder=path.parent/(path.stem+'_巡检')
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=(folder/'来源.sha256').read_text('ascii'):
            raise ValueError('影片内容已变，请重新扫描')
    events=[];shots=[]
    edge=folder/'下沿重复.json'
    repeated=set(json.loads(edge.read_text('utf8'))) if edge.exists() else set()
    with (folder/'测量.jsonl').open(encoding='utf8') as f:
        for a,b in zip(cuts,cuts[1:]):
            rows=[json.loads(next(f)) for _ in range(a,b)]
            if [r[0] for r in rows]!=list(range(a,b)):raise ValueError('扫描帧序错误')
            items,stats=evaluate(rows)
            hits=[n for n in range(a,b) if n in repeated]
            if len(hits)>=4:
                items.append([1,'下沿重复',hits[0],hits[-1],f'{len(hits)} 帧下沿疑似重复填充，检查取景越界',a])
                stats[-1]+=1
            events.extend(items);shots.append(stats)
        if f.readline():raise ValueError('扫描长度不一致')
    events.sort(key=lambda e:(e[0],e[2]))
    export(folder,'镜头覆盖.csv','入帧 出帧不含 时间 预期角色 无脸帧 人数不足帧 远景帧 补检帧 身份缺测点 嘴部可比人次 待核项',shots)
    export(folder,'自动复核.csv','优先级 项目 起帧 末帧 说明 镜头入帧 时间', [e+[timecode(e[2])] for e in events if e[1]!="空间待核"])
    export(folder,'空间待核.csv','起帧 末帧 时间 逐项检查',[[a,b,timecode(a),msg] for _,k,a,b,msg,_ in events if k=='空间待核'])
    marked=[]
    with (here/'原定位.csv').open(encoding='utf-8-sig') as f:
        for old,name,t,left,right,*_ in list(csv.reader(f))[1:]:
            a,b=frame(left),frame(right)
            marked.append([0,name,a,b,old+' 原定位，当前中心 '+t,frame(t)])
    for n in [31,97,99,102,143,147]:
        marked.append([0,'近期反馈',24*(n-4),24*(n+4),'当前版本 '+timecode(24*n),24*n])
    # 每个镜头都可按原速复看；候选数为零也不签发合格结论
    overview=[[4,'全片镜头',a,b-1,('预期 '+tag if tag else '无指定角色')+f' · {count} 项待核',a] for a,b,t,tag,*_,count in shots]
    merged=[]
    for a,b in zip(cuts,cuts[1:]):
        group=[e for e in events if e[-1]==a]
        if group:
            kinds='、'.join(dict.fromkeys(e[1] for e in group))
            merged.append([min(e[0] for e in group),'按镜头合并',a,b-1,kinds,a])
    export(folder,'合并复核.csv','优先级 起帧 末帧 时间 待核内容',[[p,a,b,timecode(a),k] for p,_,a,b,k,_ in merged])
    print('纯自动候选',sum(e[1]!='空间待核' for e in events),'涉及镜头',len({e[-1] for e in events if e[1]!='空间待核'}))
    print('合并镜头',len(merged))
    data=json.dumps(events+marked+overview+merged,ensure_ascii=False).replace('<','\\u003c')
    import html
    from urllib.parse import quote
    template=(here/'审片.html').read_text('utf8')
    (folder/'审片.html').write_text(template.replace('@@片名@@',html.escape(path.stem)).replace('@@视频@@','../'+quote(path.name)).replace('@@数据@@',data),'utf8')
    from collections import Counter
    print('镜头',len(shots),'历史与近期标记',len(marked),'待核',len(events),Counter(e[1] for e in events))
    print('校园',next(s for s in shots if s[0]==3400))

if __name__=='__main__':report(Path(sys.argv[1]).resolve())

