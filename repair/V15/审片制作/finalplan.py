from pathlib import Path
import psutil,json
D=Path(__file__).resolve().parent
for pid,name in [(27228,'export15.py'),(38080,'aftercut.py')]:
 if not psutil.pid_exists(pid):continue
 p=psutil.Process(pid);assert any(Path(arg).as_posix().replace(chr(92),'/').casefold()==(D/name).as_posix().casefold() for arg in p.cmdline())
 children=p.children(recursive=True)
 for child in children:
  if child.is_running():child.terminate()
 if p.is_running():p.terminate()
 psutil.wait_procs([p]+children,timeout=8)
fn=D/'交片轮廓.json';z=json.loads(fn.read_text('utf8'));old=Path(z['局部清单'][0]);new=old.with_name('前段确认合成.json');r=json.loads(new.read_text('utf8'));assert len({v['帧'] for v in r})==145
z['局部清单']=[str(new)];fn.write_text(json.dumps(z,ensure_ascii=False),'utf8')
# 前次试合尚未形成最终交付。只把本次试合的状态归入该试合目录。
pending=D/'待核验影片.txt'
if pending.exists():
 path=Path(pending.read_text('utf8'));assert path.parent.name=='定稿_b5abe66421eee9e';pending.rename(D/'前段收窄前候选位置.txt')
dest=D.parent/'成片/毛坯人生，精装朋友圈_人物动作复修_V15.mp4'
if dest.exists():
 import hashlib
 other=D.parent/'合成/定稿_b5abe66421eee9e/工作成片.mp4';assert other.exists() and dest.samefile(other);dest.rename(D/'前段收窄前试合.mp4')
import master
master.run()

