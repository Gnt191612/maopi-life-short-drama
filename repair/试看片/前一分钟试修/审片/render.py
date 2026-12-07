from minute import *
sys.path.insert(0,str(E/'V12/合成'))
import master12 as edit
import itertools
from collections import defaultdict
blocks=D/'分段'
blocks.mkdir(exist_ok=True)
def loadboxes(paths):
 out=defaultdict(list)
 for p in paths:
  rows=json.loads(p.read_text('utf-8-sig'))
  if isinstance(rows,dict):rows=rows['补片']
  for r in rows:out[int(r['帧'])].append((int(r['x']),int(r['y']),p.parent/Path(r['文件'])))
 return out
def render(k,spans,boxes=None):
 dst=blocks/f'{k}.mp4'
 cmd=[str(F),'-y','-nostdin','-v','error','-f','rawvideo','-pixel_format','yuv420p','-video_size','1920x1080','-framerate','24','-i','pipe:0','-an','-vf','setsar=1','-c:v','libx264','-preset','veryfast','-crf','12','-threads','4','-bf','0','-g','48','-sc_threshold','0','-pix_fmt','yuv420p','-video_track_timescale','12288',str(dst)]
 enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 used=0
 try:
  for path,offset,n,first in spans:
   c=cap(path) if first is not None and boxes else None
   try:
    for j,yuv in enumerate(edit.raw(path,offset,n)):
     if c is not None and first+j in boxes:
      base=rd(c,offset+j);goal,mask,r=edit.regions(first+j,base,boxes[first+j]);yuv=edit.blend(yuv,base,goal,mask);used+=1
     enc.stdin.write(yuv)
   finally:
    if c is not None:c.release()
 finally:enc.stdin.close()
 assert enc.wait()==0
 assert native(dst)==sum(z[2] for z in spans)
 print(k,native(dst),used,dst,flush=True)
if __name__=='__main__':
 k=int(sys.argv[1]);screen=D/'开场正反打.mkv'
 if k==0:
  b=loadboxes(sorted((ROOT/'卧床').glob('镜*/清单.json')));assert len(b)==100
  render(k,[(V,0,59,None),(V,60,53,60),(B,0,20,113),(screen,0,22,None),(B,20,27,133),(screen,49,52,None)],b)
 elif k==4:render(k,[(V,1440,48,None)])
 else:
  p=Path(sys.argv[2]);a,n=(233,584) if k==1 else ((817,486) if k==2 else (1303,137))
  assert native(p)>=n
  b=loadboxes([Path(s) for s in sys.argv[3:]]) if len(sys.argv)>3 else {}
  render(k,[(p,a if p==V else 0,n,a)],b)

