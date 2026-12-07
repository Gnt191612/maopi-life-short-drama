from base17 import *
from PIL import Image,ImageDraw,ImageFont
import time
def make_panels(d,lab,intervals):
 tiles=[]
 for i,(a,b) in enumerate(intervals):
  fs=sorted(d.glob(f'放映{i:03}_*.png'))
  stride=max(1,min(5,len(fs)//3))
  for p in fs[::stride]:
   t=a+int(p.stem.split('_')[1]);im=cv.imdecode(np.fromfile(p,'u1'),1);tiles.append(tag(cv.resize(im,(184,104)),f'{int(t)//60}:{int(t)%60:02}'))
 for i in range(0,len(tiles),35):save(HERE/f'{lab}连播画面_{i:03}.jpg',grid(tiles[i:i+35],5))
def go():
 if sys.argv[1]=='原片':
  make_panels(HERE/'V16原速看片','V16',[(0,610.37)]);return
 while not MOV.exists() or not (HERE/'画面复查区段.json').exists():time.sleep(2)
 seen=load(HERE/'画面复查区段.json')['镜'];intervals=[]
 for n in seen:
  a,b=map(int,ROWS[n][2:4]);lo=max(0,(a-36)/24);hi=min(610.37,(b+37)/24)
  if intervals and lo<intervals[-1][1]+1:intervals[-1]=(intervals[-1][0],hi)
  else:intervals.append((lo,hi))
 dump(HERE/'已修接镜回放清单.json',intervals)
 play(MOV,'V17接回前后镜头',intervals);make_panels(HERE/'V17接回前后镜头','V17',intervals)
if __name__=='__main__':go()
