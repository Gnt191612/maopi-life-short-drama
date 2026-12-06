from base17 import *
import time
target=E/'V19';last=E/'V18/制作'
prior=load(last/'成片核验.json');assert prior['完整音画解码通过'] and prior['全片帧数']==N
previous=load(last/'V18整片正常速度/连续播放记录.json')['value'];assert previous[3]>(N-2)/24 and previous[4]>N/24-1
assert len(load(last/'往返重点.json'))==40
paths=[target/z/'定稿.json' for z in ['后段','侧身遮挡','教室单帧']]
while not all(p.exists() for p in paths):time.sleep(2)
assert set(paths)==set(target.glob('*/定稿.json'))
for p in paths:
 data=load(p);assert (data['补片'] or data['片段']) and data['核查'],p
 for path in data['补片']:assert Path(path).is_file()
 for a,c,file in data['片段']:assert Path(file).is_file() and a<c
out=target/'制作/全片复看已确认.json';tmp=out.with_suffix('.临时');dump(tmp,{'定稿':[str(p) for p in paths]});tmp.replace(out)
print('V19三个核准项目已交给合成',flush=True)
