from render import *
from deliver import *
def go(manifest):
 bb=loadboxes([manifest]);assert bb and min(bb)>=737 and max(bb)<=816
 base=ROOT/'早八起床/早八起床_00233-00816.mkv';n=737-233;tail=584-n
 lead=blocks/'1原剪前段.mp4';runff('-y','-i',base,'-map','0:v:0','-an','-frames:v',n,'-c:v','copy','-video_track_timescale','12288',lead)
 assert native(lead)==n
 render(11,[(base,n,tail,737)],bb)
 assert native(blocks/'11.mp4')==tail
 lst=D/'早八补片.txt';lst.write_text(''.join("file '"+p.as_posix()+"'\nduration "+f'{count/24:.12f}\n' for p,count in [(lead,n),(blocks/'11.mp4',tail)]),'utf8')
 tmp=blocks/'1最终.mp4';runff('-y','-f','concat','-safe','0','-i',lst,'-map','0:v:0','-c:v','copy','-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512','-video_track_timescale','12288',tmp);assert native(tmp)==584
 tmp.replace(blocks/'1.mp4')
if __name__=='__main__':go(Path(sys.argv[1]))

