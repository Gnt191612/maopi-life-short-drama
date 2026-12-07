from minutecache import *
import time
while not ACTIVE.exists() or ACTIVE.samefile(before):time.sleep(2)
assert c.digest(ACTIVE)!=c.digest(before)
prime()
from prepart import go
go(HERE/'一分钟安排.json')
