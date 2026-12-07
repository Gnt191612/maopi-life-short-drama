from base17 import *
import time
work=E/'V18/制作'
groups=['前段','中段','多人同镜','王老师','教室群像','后段','其余镜尾']
paths=[work.parent/g/'定稿.json' for g in groups]
while not all(p.is_file() for p in paths):time.sleep(2)
assert set(paths)==set(work.parent.glob('*/定稿.json'))
original=load(HERE/'V17整片正常速度/连续播放记录.json')['value']
assert original[3]>(N-2)/24 and original[4]>=N/24-1
for path in paths:
 data=load(path);assert (data['片段'] or data['补片']) and data['核查'],path
 for a,b,f in data['片段']:assert a<b and Path(f).is_file()
 for f in data['补片']:assert Path(f).is_file()
seal=work/'全片复看已确认.json';temp=seal.with_suffix('.待写');dump(temp,{'定稿':[str(p) for p in paths]});temp.replace(seal)
print('完成七组合并核对',flush=True)
