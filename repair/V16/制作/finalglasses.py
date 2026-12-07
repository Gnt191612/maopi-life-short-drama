from pathlib import Path
import film
film.MOV=film.OUT/'毛坯人生，精装朋友圈_全片连戏精修_V16.mp4'
from finishpack import *
import lowslots,time
def run():
 mid=ROOT/'中段/中段镜框定稿.json';assert mid.exists()
 paths=[HERE/'一分钟安排.json',HERE/'看手机安排.json',HERE/'跑道告别安排.json',HERE/'并肩安排.json',ROOT/'前段/交付.json',mid,ROOT/'后段/后段合成清单.json']
 combine(paths);cadence()
 sys.argv=['合成','final',str(HERE/'全片修订安排.json')];lowslots.start()
if __name__=='__main__':run()
