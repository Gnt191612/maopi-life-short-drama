from master import *
from collections import OrderedDict
def go():
 original=m.cap
 class Streams:
  opened=OrderedDict()
  def __init__(self,p):self.path=p
  def _get(self):
   current=self.opened.pop(self,None)
   if current is None:
    if len(self.opened)>=3:self.opened.popitem(last=False)[1].release()
    current=original(self.path)
   self.opened[self]=current
   return current
  def release(self):
   c=self.opened.pop(self,None)
   if c:c.release()
  def get(self,*a):return self._get().get(*a)
  def set(self,*a):return self._get().set(*a)
  def grab(self):return self._get().grab()
  def read(self):return self._get().read()
 m.cap=Streams
 # 解码器的复用仅用于逐帧核验；编码阶段的两个线程分别持有自己的流。
def start():
 orig=m.compare
 def audit(*a):
  go()
  return orig(*a)
 m.compare=audit
 build([Path(p) for p in sys.argv[2:]],sys.argv[1])
if __name__=='__main__':start()
