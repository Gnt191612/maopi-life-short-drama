from film import *
def scan(path,tagname):
 w,h=288,162;opt=[str(F),'-v','error','-threads','3','-i',str(path),'-an','-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','bgr24','pipe:1']
 pr=subprocess.Popen(opt,stdout=subprocess.PIPE);start=0;summary=[];raw=np.zeros((N,4),np.float32);sheets=[];last=None
 for idx,row in enumerate(ROWS):
  lo,hi=map(int,row[2:4]);assert lo==start;ss=list(np.linspace(lo+min(2,(hi-lo)//4),hi-min(2,(hi-lo)//4),3,dtype=int));ts=set(ss);pics={};prev=None;prev2=None
  for t in range(lo,hi+1):
   dat=pr.stdout.read(w*h*3);assert len(dat)==w*h*3,t
   im=np.frombuffer(dat,'u1').reshape(h,w,3);g=cv.cvtColor(im,cv.COLOR_BGR2GRAY).astype('i2')[2:-15,2:-2]
   if prev is not None:
    df=np.abs(g-prev);dm=np.percentile(df,90);raw[t,:2]=[df.mean(),dm]
   if prev2 is not None:
    center=np.abs(2*prev-g-prev2);skip=np.abs(prev2-g);raw[t-1,2:]=[center.mean(),skip.mean()]
   if t in ts:pics[t]=tag(cv.resize(im,(176,99)),str(t))
   prev2=prev;prev=g
  start=hi+1;tile=np.hstack([pics[t] for t in ss]);sheets.append(tile);v=raw[lo+1:hi+1,0];med=float(np.median(v));rep=list((np.where((v<.2)&(med>1))[0]+lo+1).astype(int));events=[]
  for t in range(lo+2,hi-1):
   a,j=raw[t,2:];local=float(np.median(raw[max(lo+1,t-6):min(hi,t+7),0]))
   if a>max(6,local*3) and j<.65*min(raw[t,0],raw[t+1,0]):
    events.append(t)
  summary.append([idx,lo,hi,round(med,2),[int(t) for t in rep],events])
  if idx%12==11 or idx==len(ROWS)-1:
   save(HERE/f'{tagname}分镜{idx//12:02}.jpg',grid(sheets,2));sheets=[]
 assert pr.stdout.read(1)==b'' and pr.wait()==0 and start==N
 np.save(HERE/f'{tagname}运动.npy',raw);dump(HERE/f'{tagname}运动.json',summary);print('总帧',start,'剪内反跳',[(q[0],q[-1]) for q in summary if q[-1]],flush=True)
def junction():
 c=cap(V);o=cap(OLD);ts=[1424,1435,1439,1440,1444,1450,1456,1458,1462,1472,1488,1510,1528,1540,1543,1548,1563,1579,1595,1596];cs=[]
 for t in ts:cs.append(tag(cv.resize(rd(c,t),(244,137)),f'{t} / {t/24:.2f}'))
 save(HERE/'一分钟至教室接点.jpg',grid(cs,4));c.release();o.release()
if __name__=='__main__':
 if sys.argv[1]=='上版':junction();scan(V,'上版')
 else:scan(MOV,'新版')
