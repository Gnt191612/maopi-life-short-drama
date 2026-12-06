from base17 import *
import hashlib
sys.path.insert(0,str(E/'V17/前段'));from motiontails import pixel
D=E/'V18/其余镜尾';D.mkdir(exist_ok=True)
def run():
 track=load(HERE/'V17全片定妆对照.json')['逐次'];data=load(E/'V18/制作/全片其余剪点停顿.json')['包括静止'];cmp=[];whole=[];notes=[];c=cap(MOV)
 for q in data:
  i=q['镜'];st,en=map(int,ROWS[i][2:4]);end=en+1;free=q['无对白尾长']
  if i in (89,90) or free<8:continue
  s=end-min(14,free);base=[rd(c,t) for t in range(s,end)];N0=end-s;stop=q['重复数']
  small=[cv.resize(z,(384,216),interpolation=cv.INTER_AREA) for z in base];g=np.float32([cv.absdiff(a,b)[:175].mean() for a,b in zip(small,small[1:])])
  faces=[row[-1] for row in track if row[0]==i and abs(row[1]-(end-5))<=12 and row[-1]];facevel=0
  if faces:
   for bb,key,score,mar in faces[-1]:
    x,y,u,v=np.int32(np.array(bb)*.4);x,y=max(0,x),max(0,y);u,v=min(384,u),min(216,v)
    arr=[cv.absdiff(a[y:v,x:u],b[y:v,x:u]).mean() for a,b in zip(small,small[1:]) if u>x and v>y]
    if arr:facevel=max(facevel,float(np.median(arr[-stop-3:-stop])))
  if not(q['此前运动']>=1.4 or facevel>=3.0):continue
  raw=Path('D:/v11/build/cloud_out/final_fun/real')/(ROWS[i][1]+'.mp4');rc=cap(raw);rn=int(rc.get(7));rc.release()
  assert rn==end-st-stop,(i,rn,end-st)
  # 只重新分配无声尾部已有的实画格。镜内已有的单张重复按原源时长保留证据。
  real=[0]
  for j in range(1,N0-stop):
   if g[j-1]>.25 or j==N0-stop-1:real.append(j)
  fn=D/f'剪点_{i}_{s}-{end}.mkv';pr=subprocess.Popen([str(F),'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0','-an','-c:v','ffv1','-threads','2','-level','3','-pix_fmt','bgr0',str(fn)],stdin=subprocess.PIPE)
  hashes=[];mini=[]
  for j in range(N0):
   k=j*(len(real)-1)/(N0-1);ix=min(len(real)-2,int(k));f=k-ix
   if j==0 or j==N0-1:v=base[j]
   else:v=pixel(base[real[ix]],base[real[ix+1]],f)
   hashes.append(hashlib.sha256(v).digest());pr.stdin.write(v.tobytes());mini.append(cv.resize(v,(384,216),interpolation=cv.INTER_AREA))
  pr.stdin.close();assert pr.wait()==0
  test=cap(fn);assert int(test.get(7))==N0 and test.get(5)==24
  for j,hsh in enumerate(hashes):assert hashlib.sha256(rd(test,j)).digest()==hsh
  test.release();ds=[round(float(cv.absdiff(a,b)[:175].mean()),3) for a,b in zip(mini,mini[1:])];assert min(ds[-2:])>.20,(i,ds)
  whole.append([s,end,str(fn)]);notes.append({'镜':i,'无声尾长':free,'实际区间':[s,end],'同场底片帧数':rn,'原来末五对':q['片末帧差'][-5:],'接回后末五对':ds[-5:],'修前脸部运动':round(facevel,3),'首尾原画相同':True});cmp.append(np.vstack([np.hstack([tag(cv.resize(z,(144,81)),f'{i}/{j+s}') for j,z in enumerate(row) if j>=N0-5]) for row in [small,mini]]));print(i,s,end,ds[-3:],flush=True)
 c.release();dump(D/'镜尾逐帧核对.json',notes);dump(D/'待验候选.json',{'片段':whole,'补片':[],'核查':notes})
 for n in range(0,len(cmp),6):save(D/f'镜尾原画与修后{n:02}.jpg',np.vstack(cmp[n:n+6]))
if __name__=='__main__':run()

