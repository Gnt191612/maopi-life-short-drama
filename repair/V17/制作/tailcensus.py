from base17 import *
def test():
 snd=load(E/'V12/声音/发行对白定位.json');r={};z=cap(MOV);shots=[];guesses=[]
 for i,row in enumerate(ROWS):
  if i<43:continue
  a,hi=map(int,row[2:4]);end=hi+1
  frames=[rd(z,t) for t in range(end-10,end)];thin=[cv.resize(im,(320,180),interpolation=cv.INTER_AREA)[:145] for im in frames];ds=[round(float(cv.absdiff(A,B).mean()),3) for A,B in zip(thin,thin[1:])]
  stops=0
  for d in ds[::-1]:
   if d>.24:break
   stops+=1
  if not 2<=stops<=4:continue
  prev=ds[-stops-3:-stops];av=float(np.median(prev));t=end-stops-1
  sp=[(s['首样本']+s['样本数'])/2000 for s in snd if a*2000<=s['首样本']<end*2000];free=end-(int(np.ceil(max(sp)))+1) if sp else end-a
  entry={'镜':i,'帧':t,'重复数':stops,'此前运动':av,'片末帧差':ds,'无对白尾长':free}
  guesses.append(entry)
  if av>1.9 and min(prev)>1.15 and free>=7:
   r[i]=entry;shots.append(np.hstack([tag(cv.resize(v,(152,86)),f'{i}/{end-10+j}') for j,v in enumerate(frames) if j in [0,3,5,7,8,9]]))
 z.release();d=E/'V18/制作';dump(d/'全片其余剪点停顿.json',{'候选':r,'包括静止':guesses})
 if shots:save(d/'剪点停顿位置.jpg',np.vstack(shots))
 print(r,flush=True)
if __name__=='__main__':test()

