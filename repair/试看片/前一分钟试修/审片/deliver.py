from minute import *
from PIL import Image,ImageDraw,ImageFont
import hashlib
OUT=ROOT/'成片';CMP=ROOT/'对照';OUT.mkdir(exist_ok=True);CMP.mkdir(exist_ok=True)
MAIN=OUT/'毛坯人生，精装朋友圈_前一分钟试修.mp4'
COMPARE=CMP/'V15与试修版_前一分钟原速对照.mp4'
HAND=D/'试修接回原片_62秒核验.mp4'
AUDIO=D/'原声60.m4a'
def join(handles):
 seq=[233,584,486,137]+([48] if handles else [])
 lst=D/('接回清单.txt' if handles else '试片清单.txt')
 lst.write_text(''.join("file '"+(D/'分段'/f'{i}.mp4').as_posix()+"'\nduration "+f'{n/24:.12f}\n' for i,n in enumerate(seq)),'utf8')
 assert all(native(D/'分段'/f'{i}.mp4')==n for i,n in enumerate(seq))
 dest=HAND if handles else MAIN
 aud=V if handles else AUDIO
 runff('-y','-f','concat','-safe','0','-i',lst,'-i',aud,'-map','0:v:0','-map','1:a:0','-c','copy','-t',str(sum(seq)/24),'-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512','-movflags','+faststart',dest)
 print(dest,probe(dest,'-show_entries','stream=codec_type,nb_frames,time_base,duration_ts'),flush=True)
def compare():
 im=Image.new('RGB',(1536,48),'#151619');draw=ImageDraw.Draw(im)
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
 for mid,s in [(384,'V15 原片'),(1152,'前一分钟试修')]:draw.text((mid,23),s,anchor='mm',font=font,fill='#eeeeee')
 bar=D/'对照片标题.png';im.save(bar)
 runff('-y','-threads','2','-t','60','-i',V,'-threads','2','-i',MAIN,'-i',bar,'-filter_complex_threads','3','-filter_complex','[0:v]scale=768:432:flags=lanczos,setsar=1[a];[1:v]scale=768:432:flags=lanczos,setsar=1[b];[a][b]hstack[v];[v]pad=1536:480:0:48[p];[p][2:v]overlay=0:0:format=yuv420[out]','-map','[out]','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','16','-threads','4','-c:a','copy','-t','60','-movflags','+faststart',COMPARE)
 assert native(COMPARE)==1440
def audio_hash(p):
 args=[str(F),'-v','error','-i',str(p),'-map','0:a:0']
 if p==V:args+=['-af','atrim=end_sample=2880000']
 data=subprocess.check_output([*args,'-c:a','pcm_f32le','-f','f32le','pipe:1'])
 assert len(data)==2880000*4,(p,len(data));return hashlib.sha256(data).hexdigest()
def verify(p):
 q=probe(p,'-show_streams','-show_format');v,a=q['streams']
 assert v['r_frame_rate']==v['avg_frame_rate']=='24/1'
 assert int(v['nb_frames'])==1440 and int(a['duration_ts'])==2880000 and float(q['format']['duration'])==60.0
 packets=probe(p,'-select_streams','v:0','-show_entries','packet=pts,duration')['packets'];delta=round(1/(24*eval(v['time_base'])))
 assert sorted((int(z['pts']),int(z['duration'])) for z in packets)==[(i*delta,delta) for i in range(1440)]
 runff('-threads','2','-i',p,'-map','0:v:0','-map','0:a:0','-f','null','-')
 return {'时长秒':60,'总帧数':1440,'逐帧时间戳':'连续','解码':'通过','音频采样数':2880000,'音频校验':audio_hash(p),'大小':p.stat().st_size}
def play():nativeplay(HAND,'新版原速',61.55)
if __name__=='__main__':
 if sys.argv[1]=='join':join(False);join(True)
 elif sys.argv[1]=='compare':compare()
 elif sys.argv[1]=='play':play()
 elif sys.argv[1]=='check':
  base=audio_hash(V);checks={p.name:verify(p) for p in [MAIN,COMPARE]};assert all(i['音频校验']==base for i in checks.values())
  with V.open('rb') as fs:s=hashlib.file_digest(fs,'sha256').hexdigest()
  checks['V15文件SHA256']=s;checks['音轨与V15逐样本一致']=True;(D/'成片核验.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),'utf8');print(checks)

