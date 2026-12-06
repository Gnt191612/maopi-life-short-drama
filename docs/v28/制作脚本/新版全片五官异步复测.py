from pathlib import Path
import time,subprocess,sys,json
w=Path(__file__).parent;prior=w.parents[1]/'V27/制作'
(w/'全片五官与前后原帧对照.py').write_text((prior/'全片五官与前后原帧对照.py').read_text('utf-8-sig'),'utf-8-sig')
while not (w/'画面复查区段.json').exists():time.sleep(4)
subprocess.run([sys.executable,'-B','-u',str(w/'全片五官与前后原帧对照.py'),'28'],check=True)
read=lambda p:json.loads(p.read_text('utf8'))
a=read(prior/'V27全片五官提前滞后候选.json');b=read(w/'V28全片五官提前滞后候选.json')
def index(rows):return {(s['镜'],p['帧'],p['部位']) for s in rows for p in s['候选']}
old=index(a);new=index(b);out={'检视全画幅帧数':sum(s['本镜正式帧'] for s in b),'可见人脸且可比较的五帧中心':sum(s['可检人脸中心帧'] for s in b),'查看镜数':len(b),'上版筛查标记数':len(old),'新版筛查标记数':len(new),'退出筛查':sorted(old-new),'新触发':sorted(new-old),'说明':'小范围像素匹配标记需要结合原机位、配音和既有剪辑解读。'}
(w/'全片五官时序对照摘要.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8');print(out,flush=True)

