from render import *
import time
def ready(path):
 for _ in range(240):
  if path.is_file():break
  time.sleep(1)
 else:raise FileNotFoundError(path)
def middle():
 p=ROOT/'早八起床/早八起床_00233-00816.mkv';ready(p);assert native(p)==584
 # 此中间文件已按正式输出规格编码；直接封装以保留其画质。
 dst=blocks/'1.mp4'
 runff('-y','-i',p,'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','12288',dst);assert native(dst)==584
 print(dst,probe(dst,'-show_entries','stream=duration,nb_frames'),flush=True)
def late():
 p=ROOT/'宿舍自拍/宿舍自拍定稿_817至1302.mkv';ready(p);assert native(p)==486
 render(2,[(p,0,486,None)])
if __name__=='__main__':{'1':middle,'2':late}[sys.argv[1]]()

