from review import *
import subprocess
def loadjson(p):return json.loads(p.read_text('utf8'))
def main():
 cols=loadjson(W/'陈瑶人脸核定定位.json');by={z['帧']:z for z in cols};slots=loadjson(W/'运动修订片段.json');caps={a:cap(path) for a,b,path in slots};orig=cap(V);diagn=[]
 def one(t):
  z=get(orig,t);b=z.copy();row=by.get(t)
  if row:
   p=cv.imdecode(np.fromfile(row['文件'],'u1'),1);x=row['x'];y=row['y'];assert 0<=x<x+p.shape[1]<=1920 and 0<=y<y+p.shape[0]<=1080;b[y:y+p.shape[0],x:x+p.shape[1]]=p
   d=np.max(cv.absdiff(z,b),axis=2);diagn.append({'帧':t,'改动像素':int(np.sum(d>1)),'位置':[x,y,p.shape[1],p.shape[0]]})
  for a,c,path in slots:
   if a<=t<c:b=get(caps[a],t-a);break
  return z,b
 selected=[616,617,618,619,623,624,625,663,664,665,666,667,672,673];select=set(selected);imgs=[];joint=[];vid=W/'修订核定剪点原速.mp4';ff=B/'.tools/ffmpeg/ffmpeg.exe';prc=subprocess.Popen([str(ff),'-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','960x540','-r','24','-i','pipe:0','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-pix_fmt','yuv420p',str(vid)],stdin=subprocess.PIPE)
 tr=gaussian_filter1d(np.load(E/'试看片/室友与走位修订/近景/观测.npy'),.77,axis=0);ranges=[(602,683)]+[(max(a-4,c-32),c+5) for a,c,k in slots]
 for a,c in ranges:
  arow=[]
  for t in range(a,c):
   p,q=one(t);prc.stdin.write(cv.resize(q,(960,540),interpolation=cv.INTER_AREA).tobytes())
   if t in select:imgs.append(np.hstack([tag(fit(crop(x,tr[t-608,:4],1.5),200,200),t) for x in [p,q]]))
   if t in {a,a+3,c-6,c-5,c-1}:arow.append(tag(fit(q,232,131),t))
  joint.append(np.hstack(arow))
 prc.stdin.close();assert prc.wait()==0;orig.release();[a.release() for a in caps.values()];expected=sum(c-a for a,c in ranges);v=cap(vid);assert int(v.get(7))==expected and v.get(5)==24;v.release();put('核定近景逐帧对照',grid(imgs,3));put('核定修订前后剪点',np.vstack(joint));(W/'定稿回读核查.json').write_text(json.dumps({'近景':diagn,'剪点范围':ranges,'检查时长帧数':expected},ensure_ascii=False),'utf8');print(len(diagn),expected)
if __name__=='__main__':main()


