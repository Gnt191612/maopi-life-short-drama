from pathlib import Path
import json,sys,os,hashlib
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
ROOT=D.parent;P13=ROOT.parent/'V14';BASE=ROOT/'合成';BASE.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT.parent/'V12/合成'))
import compose12 as c
import master12 as m
V=next((P13/'成片').glob('*V14.mp4'))
SHA='9253cd7538784850a59a98bfbc720f62effde406c01738b0efd6daafde6ee594'
for mod in (c,m):
    mod.BASE=BASE;mod.MOVIE=V;mod.SHA=SHA;mod.LIST=P13/'合成/定稿_9c7fc1c2afbb261/工作成片.txt'
def front(*args):
    args=list(args);i=args.index('-movflags') if '-movflags' in args else -1
    if i>=0 and args[i+1]=='+faststart':args[i:i+2]=['-moov_size','2097152']
    c.ff(*args)
m.ff=front
# 无损 BGR 候选与 V13 的像素差写回该镜头原有的 YUV 色值。
m.subtitle_edit=lambda file:file.suffix.lower()=='.mkv'
def compile_plan():
    data={'局部清单':[],'替换':[],'说明':[]}
    for f in sorted(D.glob('交片*.json')):
        row=json.loads(f.read_text('utf-8-sig'))
        for key in data:data[key].extend(row.get(key,[]))
    plan=D/'合片清单.json';plan.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    return plan
def run():
    plan=compile_plan();data,items,bounds,edits,boxes,audio=m.scene_plan(plan)
    assert audio==V and c.digest(V)==SHA
    targets=set(boxes)|{t for a,b,p in edits for t in range(a,b)};assert targets
    use=[i for i,(a,b) in enumerate(zip(bounds,bounds[1:])) if any(a<=t<b for t in targets)]
    def encode(k):return k,m.encode_one(k,bounds[k],bounds[k+1],edits,boxes,items)
    with ThreadPoolExecutor(2) as pool:files=dict(pool.map(encode,use))
    if '--pre' in sys.argv:return
    sig=hashlib.sha256((SHA+''.join(v.stem for k,v in sorted(files.items()))).encode()).hexdigest()[:15]
    folder=BASE/('定稿_'+sig);folder.mkdir(exist_ok=True);work=m.join(folder,items,bounds,files,V,c.FRAMES)
    print('封装完成',work,flush=True);(D/'待核验影片.txt').write_text(str(work),'utf8')
    touched={t for k in files for t in range(bounds[k],bounds[k+1])};report=m.compare(work,edits,boxes,touched,V)
    report['V15文件校验']=report.pop('V12文件校验');report['V14文件校验']=report.pop('V11文件校验')
    for old,new in [('按实改像素加权的口型目标改变量','局部补片目标平均改变量'),('按实改像素加权的口型落盘误差','局部补片的平均落盘误差')]:report[new]=report.pop(old)
    report['说明']=data['说明'];report['交付文件字节']=work.stat().st_size;report['改动分段']=use
    dest=ROOT/'成片'/'毛坯人生，精装朋友圈_人物动作复修_V15.mp4';dest.parent.mkdir(exist_ok=True)
    if not dest.exists():os.link(work,dest)
    assert c.digest(dest)==report['V15文件校验'] and c.digest(V)==SHA
    report['成片路径']=str(dest);(folder/'核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8');print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':run()
