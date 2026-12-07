from prepart import *
import time
p=SHORT/'制作/终选接片.txt'
while not p.exists() or not ACTIVE.exists() or ACTIVE.stat().st_mtime<p.stat().st_mtime:time.sleep(2)
f=HERE/'一分钟安排.json';dump(f,{'片段':[[0,1440,str(ACTIVE)]],'补片':[],'核查':[]})
go(f);print('一分钟缓存完成',flush=True)
