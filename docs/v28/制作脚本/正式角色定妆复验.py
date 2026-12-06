from pathlib import Path
import cv2 as cv,numpy as np,time,sys,json
from PIL import Image,ImageDraw,ImageFont
w=Path(__file__).resolve().parent;root=w.parents[1]
while not (w/'画面复查区段.json').exists():time.sleep(3)
sys.path.insert(0,'E:/短剧修复/V25/教室续查');from 逐镜动作核验 import people,cap,frame
V=cap(next((w.parent/'成片').glob('*.mp4')));refdir=Path('D:/v11/characters')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
rows=[];notes=[]
for s,n,actor,title in [(23,2247,'lin','林晓 · 图书馆放书'),(95,10642,'classB','同学乙 · 低头说话'),(96,10931,'chen','陈瑶 · 课堂陈述'),(98,11506,'chen','陈瑶 · 说话抬眼'),(108,12592,'lin','林晓 · 转头'),(113,13203,'lin','林晓 · 接电话')]:
 ls=people(s)[n];choice=[f for f in ls if f[2]==actor] or ls
 if not choice:continue
 face=max(choice,key=lambda f:f[3]);coords=np.array(face[0])*2.5;x,y,X,Y=coords;ww=X-x;hh=Y-y
 l=max(0,int(x-.48*ww));r=min(1920,int(X+.48*ww));u=max(0,int(y-.58*hh));b=min(1080,int(Y+.40*hh))
 portrait=Image.open(refdir/actor/(actor+'.png')).convert('RGB');portrait.thumbnail((156,160))
 line=Image.new('RGB',(860,195),(21,22,23));line.paste(portrait,(int((160-portrait.width)/2),0));draw=ImageDraw.Draw(line)
 draw.text((4,166),'定妆 · '+actor,fill='white',font=font);draw.text((174,166),title+'　'+str(n),fill='white',font=font)
 for j,k in enumerate([n-1,n,n+1,n+2]):
  pic=frame(V,k)[u:b,l:r];im=Image.fromarray(cv.cvtColor(pic,cv.COLOR_BGR2RGB));im.thumbnail((166,157));line.paste(im,(165+j*172+(168-im.width)//2,(160-im.height)//2))
 rows.append(line);notes.append({'帧':n,'镜':s,'定妆':str(refdir/actor/(actor+'.png')),'图示范围':[l,u,r,b],'显示的原帧':[n-1,n,n+1,n+2]})
V.release();board=Image.new('RGB',(860,195*len(rows)))
for i,line in enumerate(rows):board.paste(line,(0,i*195))
board.save(w/'正式修订处定妆和相邻原帧.jpg',quality=93);(w/'正式定妆回读.json').write_text(json.dumps(notes,ensure_ascii=False,indent=1),'utf8');print([r['帧'] for r in notes])

