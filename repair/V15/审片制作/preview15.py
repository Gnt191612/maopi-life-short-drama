from master import *
from realtime import ROWS
import cv2,numpy as np,subprocess,time
from PIL import Image,ImageDraw,ImageFont
from cadence import observe
def choose():
    from realtime import ROWS
    import json
    data=json.loads((D/'合片清单.json').read_text('utf8'));times=set()
    for f in data['局部清单']:
        R=json.loads(Path(f).read_text('utf-8-sig'));R=R if isinstance(R,list) else R['补片'];times.update(r['帧'] for r in R)
    for a,f in data['替换']:times.update(range(a,a+c.length(Path(f))))
    return sorted(times)
def windows_for_reel():
    ts=choose();wins=[]
    labels={3:'陈瑶侧脸与床架',4:'林晓转身时的衣领',27:'林晓抬头时的肩边',35:'林晓侧脸的唇缘、下颌与床架',36:'林母开口时的发卷',67:'周明远提问时的下唇阴影',79:'林晓追问时的下颌',113:'林晓低头接电话',114:'林母回应后收口',41:'林晓低头看闭馆通知',51:'同学乙捂嘴后放下手',59:'陈瑶低头时的眼镜与额发',69:'周明远在跑道说起成绩',73:'周明远说话时的唇齿',80:'周明远转头说起家人',86:'周明远笑着收口',105:'林晓垂眼说话',115:'林晓在电话里答应补考',121:'周明远说起录取通知',122:'林晓回答补考结果'}
    for row in ROWS:
        n,lo,hi=int(row[0]),int(row[2]),int(row[3]);got=[t for t in ts if lo<=t<=hi]
        if not got:continue
        if len(got)<30:ctr=got[len(got)//2]
        else:ctr=got[min(len(got)-1,int(len(got)*.52))]
        wins.append((max(0,ctr-25),min(14650,ctr+35),labels.get(n,'人物动作与原声衔接'),n not in (41,51,69,80,105,115,122)))
    return wins
def wait_path():
    p=D/'待核验影片.txt'
    for i in range(360):
        if p.exists():return Path(p.read_text('utf8'))
        time.sleep(2)
    raise FileNotFoundError(p)
def roi(boxes,a,b,allow):
    sizes=[]
    if allow:
        for t in range(a,b):
            for x,y,p in boxes.get(t,[]):
                with p.open('rb') as file:hdr=file.read(24)
                w=int.from_bytes(hdr[16:20],'big');h=int.from_bytes(hdr[20:24],'big');sizes.append((x,y,x+w,y+h))
    if not sizes:return (0,0,1920,1080)
    rect=np.array(sizes);x,y=rect[:,:2].min(0);u,v=rect[:,2:].max(0);width=max(750,int((u-x)*1.48),int((v-y)*1.45*16/9))
    if width>=1730:return (0,0,1920,1080)
    height=round(width*9/16);left=int(np.clip((x+u)/2-width/2,0,1920-width));top=int(np.clip((y+v)/2-height*.53,0,1080-height));return left,top,width,height
def preview():
    movie=wait_path();data,items,bounds,edits,boxes,aud=m.scene_plan(D/'合片清单.json')
    out=ROOT/'复核';out.mkdir(exist_ok=True);work=D/'对照制作';work.mkdir(exist_ok=True)
    video=work/'原速画面.mp4';sound=work/'原声.pcm';finished=out/'V14与V15_重点镜头原速对照.mp4'
    ca=m.cap(V);cb=m.cap(movie);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
    pipe=subprocess.Popen([str(c.F),'-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1536x480','-r','24','-i','pipe:0','-c:v','libx264','-preset','veryfast','-crf','16','-threads','3','-pix_fmt','yuv420p','-video_track_timescale','12288',str(video)],stdin=subprocess.PIPE)
    report=[];total=0
    with sound.open('wb') as au:
        for a,b,tag,allow in windows_for_reel():
            x,y,w,h=roi(boxes,a,b,allow);kind='局部放大' if w<1920 else '全景'
            label=Image.new('RGB',(1536,48),(25,24,24));dr=ImageDraw.Draw(label)
            dr.text((14,7),f'V14 原片　{kind}',font=font,fill='white');dr.text((781,7),f'V15　{a//1440:02d}:{a//24%60:02d}　{tag}',font=font,fill='white');title=np.array(label)[:,:,::-1]
            ca.set(1,a);cb.set(1,a)
            for i in range(a,b):
                ok,A=ca.read();ok2,B=cb.read();assert ok and ok2
                pair=np.hstack([cv2.resize(v[y:y+h,x:x+w],(768,432),interpolation=cv2.INTER_AREA if w>768 else cv2.INTER_CUBIC) for v in [A,B]])
                pipe.stdin.write(np.vstack([title,pair]).tobytes())
            # 从成片原声按每帧2000个单声道样本切出，保持声画时间一致。
            buf=subprocess.check_output([str(c.F),'-v','error','-ss',f'{a/24:.9f}','-i',str(movie),'-map','0:a','-af',f'atrim=end_sample={(b-a)*2000}','-f','s16le','-ar','48000','-ac','1','pipe:1'])
            assert len(buf)==(b-a)*4000;au.write(buf);total+=b-a;report.append([a,b,tag,kind])
    pipe.stdin.close();assert pipe.wait()==0;ca.release();cb.release()
    c.ff('-y','-i',video,'-f','s16le','-ar','48000','-ac','1','-i',sound,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',finished)
    streams=c.stream(finished);assert int(streams[0]['nb_frames'])==total and streams[0]['avg_frame_rate']=='24/1' and abs(float(streams[1]['duration'])-total/24)<.03
    c.ff('-i',finished,'-f','null','NUL');(work/'预览时段.json').write_text(json.dumps(report,ensure_ascii=False),'utf8');print(total/24,finished,flush=True)
if __name__=='__main__':preview()
