from realtime import *
import sys
from PIL import Image
cv2.setNumThreads(2)
cv=cv2
OLD=PROJECT/'V14/人物前段'
sys.path.insert(0,str(OLD))
from chencaption import repair
from donor import full
folder=D/'下颌还原';folder.mkdir(exist_ok=True)
spec={
51:('沉浸式摆拍','同学乙：人家那叫|沉浸式摆拍。',610,414),
69:('国家线都没过','周明远：结果呢？|成绩出来那天，|我连国家线都没过。',23,345),
80:('没有嘲笑','周明远：然后……出乎意料。|没有嘲笑，没有看戏。|我妈给我发了句，|儿子，回家吃饭。',23,334)
}
def layer(n,text):
 raw=Path('build/v8_full/masks/states.ass').read_text('utf-8-sig').splitlines();ev=next(l for l in raw if l.startswith('Dialogue:') and spec[n][0] in l.replace(r'\N',''))
 source=ev.split(',',4)[4]
 if text:
  val=r'{\an7\pos('+str(spec[n][2])+','+str(spec[n][3])+')}' + spec[n][1].replace('|',r'\N')
  assert val.split('}',1)[1].replace(r'\N','')==source.replace(r'\N',''),(source,val)
 else:val=source
 fp=f'字{n}_{int(text)}.ass';(folder/fp).write_text('\n'.join([l for l in raw if not l.startswith('Dialogue:')]+['Dialogue: 0,0:00:00.00,0:00:02.00,D,'+val]),'utf-8-sig')
 vf="format=rgba,subtitles="+fp+":fontsdir='D\\:/v11/.tools/fonts',format=bgr24"
 p=subprocess.run([str(FF),'-v','error','-f','rawvideo','-pixel_format','bgr24','-video_size','1920x1080','-framerate','2','-i','pipe:0','-vf',vf,'-frames:v','2','-f','rawvideo','-pix_fmt','bgr24','pipe:1'],input=bytes(1920*1080*3)+bytes([255])*(1920*1080*3),cwd=folder,capture_output=True,check=True)
 bl,wh=np.frombuffer(p.stdout,'u1').reshape(2,1080,1920,3).astype('f');a=np.clip(1-(wh-bl)/255,0,1).mean(2);y,x=np.where(a>.006);xx,yy=max(0,x.min()-11),max(0,y.min()-11);sl=np.s_[yy:y.max()+12,xx:x.max()+12];return xx,yy,a[sl],bl[sl]
def capture(p):return cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
def run(n,pre):
 s=int(ROWS[n][2]);L=int(ROWS[n][3])-s+1
 native=Path('build/cloud_out/final_fun/real')/(ROWS[n][1]+'.mp4')
 assert native.exists(),native
 a=layer(n,False);b=layer(n,True);x,y,alpha,bl=a;nx,ny,new,ink=b;h,w=alpha.shape;nh,nw=new.shape
 mask=alpha>.014;core=cv.dilate(mask.astype('u1'),np.ones((7,7),'u1')).astype(bool);blend=cv.GaussianBlur(cv.dilate(mask.astype('u1'),np.ones((5,5),'u1')).astype('f'),(0,0),1.1)[:,:,None]
 ww=(bl[:,:,1]>220)&(alpha>.98);dk=(bl[:,:,1]<22)&(alpha>.98)
 flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST);flow.setFinestScale(0)
 cap=capture(V);cap.set(1,s);don=capture(native)
 track=np.load(PROJECT/f'V12/对白画面/轨迹{n}.npz');tabs=[dict(zip(track['t'+k[1:]],track[k])) for k in track.files if k.startswith('q')]
 rows=[];snap=[]; stats=[];control=[];sample=set(map(int,np.linspace(9,L-12,8)));samples=[];bank=folder/str(n)
 if not pre:bank.mkdir(exist_ok=True)
 for t in range(L):
  ok,im=cap.read();ok2,src=don.read();assert ok
  if ok2:last=src
  else:src=last
  col=im[y:y+h,x:x+w];contrast=float(col[ww].mean()-col[dk].mean())
  if contrast<135:
   if t in [2,5,L-3]:
    donor=full(src)[y:y+h,x:x+w];fix=repair(col,donor,core,flow);rr=np.abs(fix.astype('f')-col)[mask];control.append([t,round(float(rr.mean()),2),round(float(np.percentile(rr,90)),1)])
   continue
  if pre and t not in sample:continue
  donor=full(src)[y:y+h,x:x+w];back=repair(col,donor,core,flow)
  reg=np.uint8(np.clip(np.rint(col*(1-blend)+back*blend),0,255));white=np.median(col[ww],axis=0);black=np.median(col[dk],axis=0); ar=new[:,:,None];fg=np.clip((ink-16*ar)/219,0,1)*(white-black)+ar*black
  # 在同一帧内去掉原字后重新落字，两块范围可能交叠。
  after=im.copy();after[y:y+h,x:x+w]=reg;tmp=after[ny:ny+nh,nx:nx+nw];tmp[:]=np.uint8(np.clip(np.rint(tmp*(1-ar)+fg),0,255))
  face=np.zeros((1080,1920),'u1')
  for tb in tabs:
   if t in tb:cv.fillConvexPoly(face,cv.convexHull(np.int32(tb[t])),1)
  ov0=int((face[y:y+h,x:x+w]*mask).sum());ov1=int((face[ny:ny+nh,nx:nx+nw]*(new>.2)).sum())
  stats.append([t,round(contrast,2),round(float(reg[ww].mean()-reg[dk].mean()),2),ov0,ov1])
  if not pre:
   # 分开截两块已合成的画面，以便重复的覆盖区域始终一致。
   for k,(xx,yy,W,H) in enumerate([(x,y,w,h),(nx,ny,nw,nh)]):
    dest=bank/f'{t}_{k}.png';dest.write_bytes(cv.imencode('.png',after[yy:yy+H,xx:xx+W],[16,2])[1].tobytes())
    rows.append({'帧':s+t,'x':int(xx),'y':int(yy),'文件':str(dest),'参考':'V14'})
  if t in sample:
   beforemini=cv.resize(im,(392,220));aftermini=cv.resize(after,(392,220));snap.append(np.hstack([beforemini,aftermini]));qq=next(tb[t] for tb in tabs if t in tb);cen=(qq[52]+qq[61])/2;cx,cy=np.int32(cen);sub=np.s_[max(0,cy-70):min(1080,cy+165),max(0,cx-240):min(1920,cx+240)];samples.append(np.hstack([cv.resize(z[sub],(280,139)) for z in [im,after]]))
 cap.release();don.release();assert stats
 if snap:storeimg(folder/f'{n}全景.jpg',np.vstack(snap));storeimg(folder/f'{n}下颌.jpg',np.vstack(samples))
 print(n,'丢字模拟',control,'覆盖',max(t[3] for t in stats),max(t[4] for t in stats),'残留',max(abs(t[2]) for t in stats),'帧数',len(stats),flush=True)
 assert max(t[4] for t in stats)==0 and max(abs(t[2]) for t in stats)<42
 if not pre:
  fp=folder/f'字幕补片{n}.json';fp.write_text(json.dumps(rows,ensure_ascii=False),'utf8');(folder/f'{n}核对.json').write_text(json.dumps({'控制组':control,'原位和新位覆盖':stats},ensure_ascii=False),'utf8')
  (D/f'交片字幕{n}.json').write_text(json.dumps({'局部清单':[str(fp)],'说明':[f'镜{n}以同镜无字旧素材还原移动下颌附近的字形遮挡，原句移到人物旁边。']},ensure_ascii=False),'utf8')
if __name__=='__main__':
 for n in map(int,sys.argv[2:]):run(n,sys.argv[1]=='pre')
