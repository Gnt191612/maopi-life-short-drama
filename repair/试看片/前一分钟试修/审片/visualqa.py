from deliver import *
from render import loadboxes,edit
from PIL import Image
def board(p,requests,target,w=240):
 c=cap(p);rows=[]
 for ts in requests:
  ims=[]
  for t in ts:
   im=cv.resize(rd(c,t),(w,w*9//16),interpolation=cv.INTER_AREA)
   cv.putText(im,f'{t/24:.2f}s',(5,17),0,.43,(0,0,0),3);cv.putText(im,f'{t/24:.2f}s',(5,17),0,.43,(235,243,252),1);ims.append(im)
  rows.append(np.hstack(ims))
 c.release();writeim(D/(target+'.jpg'),np.vstack(rows))
def opening():
 p=D/'分段/0.mp4';out=cap(p);faces=loadboxes(sorted((ROOT/'卧床').glob('镜*/清单.json')));err=[]
 spans=[(59,53,60,60,V),(112,20,113,0,B),(154,27,133,20,B)]
 for st,n,canon,off,source in spans:
  c=cap(source);target=[];initial=[];outside=[]
  for j in range(n):
   before=rd(c,off+j);after=rd(out,st+j);goal,mask,_=edit.regions(canon+j,before,faces[canon+j]);d=cv.absdiff(goal,before).max(axis=2);m=d>=9
   if m.sum()>20:
    target.append(cv.absdiff(after,goal)[m].mean());initial.append(cv.absdiff(before,goal)[m].mean());outside.append(cv.absdiff(after,before)[::12,::12][~mask[::12,::12]].mean())
  c.release();assert np.median(target)<.8*np.median(initial);err.append([st,round(float(np.median(initial)),2),round(float(np.median(target)),2),round(float(np.median(outside)),2)])
 out.release();print(err);(D/'额发合成误差.json').write_text(json.dumps(err),'utf8')
 board(p,[[57,59,72,88,110,111],[112,117,126,131,132,153],[154,159,165,173,179,180],[181,192,193,204,205,232]],'开场合成核查')
def summary():
 rows=[]
 for row in ROWS:
  a,b=int(row[2]),min(int(row[3]),1439)
  rows.append(np.linspace(a,b,5,dtype=int).tolist())
 for st in range(0,15,5):board(MAIN,rows[st:st+5],f'试片逐镜{st}')
 board(HAND,[[1435,1438,1439,1440,1441,1444],[1454,1455,1456,1457,1458,1464]],'一分钟接回前后')
 orig=cap(V);new=cap(HAND);dist=[]
 for i in [1434,1438,1439,1440,1441,1443,1457,1458]:
  im=rd(orig,i);ot=rd(new,i);dist.append([i,round(float(cv.absdiff(im,ot).mean()),3)])
 assert max(v for k,v in dist if k>=1440)<2
 orig.release();new.release();print('接回误差',dist)
def playback():
 for n in ['新版原速','V15原速']:
  fol=D/(n+'放映');files=sorted(fol.glob('放映*.png'));assert len(files)>=60
  pics=[]
  for f in files:
   im=cv.imdecode(np.fromfile(f,'u1'),1);im=cv.resize(im,(160,90));cv.putText(im,f.stem[-3:],(4,13),0,.4,(0,220,255),1);pics.append(im)
  while len(pics)%8:pics.append(np.zeros_like(pics[-1]))
  writeim(D/(n+'实播.jpg'),np.vstack([np.hstack(pics[i:i+8]) for i in range(0,len(pics),8)]))
if __name__=='__main__':{'open':opening,'final':summary,'play':playback}[sys.argv[1]]()

