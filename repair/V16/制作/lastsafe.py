import film,time
film.MOV=film.OUT/'毛坯人生，精装朋友圈_全片连戏精修_V16.mp4'
from film import *
from concurrent.futures import ThreadPoolExecutor
import screen,finalplayer,shortcheck,auditfilm
if __name__=='__main__':
 while not MOV.exists():time.sleep(2)
 with ThreadPoolExecutor(max_workers=2) as jobs:
  play=jobs.submit(finalplayer.run,MOV)
  scan=jobs.submit(screen.scan,MOV,'定稿');scan.result()
  shortcheck.go();auditfilm.scope();play.result()
 auditfilm.panels(MOV,HERE/'成片定稿原速','定稿')

