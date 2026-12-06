from base17 import *
import time
import master17
files=[ROOT/s/'定稿.json' for s in ['前段','中段','后段']]+[HERE/'门外定稿.json']
# 仅使用三个分段均交付的最终清单。每个分段冻结后可在等待其他分段期间预编。
pending=set(files[:-1]);deadline=time.monotonic()+7200
while pending:
 if time.monotonic()>deadline:raise RuntimeError('等待分段冻结清单超时')
 for f in files[:-1]:
  if f in pending and f.is_file():
   time.sleep(.25);z=load(f);assert '片段' in z and '补片' in z
   if z['片段'] or z['补片']:master17.build([f],True)
   pending.remove(f)
 if pending:time.sleep(2)
master17.build(files,False)

