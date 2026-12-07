from film import *
def panels(path,folder,tagname):
   fs=sorted(folder.glob('放映*.png'));points=[]
   for q in fs:
    t=int(q.stem.split('_')[-1]);z=cv.imdecode(np.fromfile(q,'u1'),1)
    if t%5==0:points.append(tag(cv.resize(z,(180,101)),f'{t//60}:{t%60:02}'))
   for i in range(0,len(points),40):save(HERE/f'{tagname}连播{i}.jpg',grid(points[i:i+40],5))
def scope():
 issues=load(HERE/'全片修订安排.json');scan=load(HERE/'全片单帧停顿修补.json')
 def idx(t):return next(int(r[0]) for r in ROWS if int(r[2])<=t<=int(r[3]))
 parts=set();frames=set()
 for lo,hi,p in issues['片段']:
  if lo:
   for t in range(lo,hi):parts.add(idx(t));frames.add(t)
 curr={}
 for f in issues['补片']:
  zz=load(f)
  for z in zz:parts.add(idx(z['帧']));frames.add(z['帧']);curr[z['帧']]=1
 s=probe(MOV,'-show_entries','stream=width,height,avg_frame_rate,nb_frames,duration:format=size,duration')
 print({'全片镜数':len(ROWS),'后续及跨镜实改':sorted(parts),'单帧修复数':len(scan),'单帧修复涉及镜数':len(set(idx(r['帧']) for r in scan)),'大小':s},flush=True)
 dump(HERE/'交付摘要.json',{'全片镜数':len(ROWS),'一分钟后实际修改分镜':sorted(parts),'晚于一分钟的目标帧':len(frames),'单帧停顿实改数':len(scan),'单帧停顿涉及镜数':len(set(idx(r['帧']) for r in scan))})
if __name__=='__main__':
 if sys.argv[1]=='连播':panels(MOV,HERE/'成片原速','成片')
 else:scope()
