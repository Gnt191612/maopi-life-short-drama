"""验证固定样例与时间线。传入续修23版完整路径，另测同目录的续修22版。"""
from pathlib import Path
import sys,json,csv,tempfile
from 复核 import evaluate,cuts
from 扫描 import scan,fingerprint

def check(path):
    folder=path.parent/(path.stem+'_巡检')
    assert (folder/'来源.sha256').read_text('ascii')==fingerprint(path)
    with (folder/'自动复核.csv').open(encoding='utf-8-sig') as f:
        events=list(csv.DictReader(f))
    def hit(name,n):
        return any(e['项目']==name and int(e['起帧'])<=n<=int(e['末帧']) for e in events)
    assert hit('远景',3436)
    assert hit('有身体无脸',3590)
    assert hit('双人遮挡',2450)
    assert not any(e['项目']=='空间待核' for e in events)
    with (folder/'镜头覆盖.csv').open(encoding='utf-8-sig') as f:
        assert [(int(r['入帧']),int(r['出帧不含'])) for r in csv.DictReader(f)]==list(zip(cuts,cuts[1:]))
    # 全部缺测也必须产生复核记录，空镜不用报身份
    for a,required in [(3400,True),(0,False)]:
        results,_=evaluate([[a+i,-45,0,[],[]] for i in range(12)])
        assert any(r[1]=='人脸缺失' for r in results)==required
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/'复测.jsonl'
        scan(path.with_name(path.name.replace('续修23','续修22')),dest,3400,3632)
        old,_=evaluate([json.loads(x) for x in dest.read_text().splitlines()])
        assert any(k in ('远景','人脸缺失') and a<=3436<=b for _,k,a,b,*_ in old)
    print('回归通过，续修22和23的校园远景均有独立提示，双人遮挡、背身、缺测和空镜检查通过。')

if __name__=='__main__':check(Path(sys.argv[1]))

