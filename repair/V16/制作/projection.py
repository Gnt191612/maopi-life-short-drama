from film import *
import time
from concurrent.futures import ThreadPoolExecutor
import screen,playout,shortcheck,auditfilm
def main():
 while not MOV.is_file():time.sleep(2)
 with ThreadPoolExecutor(max_workers=2) as jobs:
  projection=jobs.submit(playout.watch,MOV,'成片原速')
  print('开始成片放映',flush=True)
  scan=jobs.submit(screen.scan,MOV,'新版');scan.result()
  print('全片129镜扫描完成',flush=True)
  shortcheck.go();auditfilm.scope();projection.result()
 auditfilm.panels(MOV,HERE/'成片原速','成片')
if __name__=='__main__':main()
