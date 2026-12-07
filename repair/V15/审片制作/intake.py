from master import *
import sys
tag,info=sys.argv[1:3];paths=[str((ROOT/p).resolve()) for p in sys.argv[3:]];assert all(Path(p).is_file() for p in paths)
(D/f'交片{tag}.json').write_text(json.dumps({'局部清单':paths,'说明':[info]},ensure_ascii=False),'utf8')

