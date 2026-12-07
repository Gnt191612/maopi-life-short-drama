from base17 import *
import importlib.util
sp=importlib.util.spec_from_file_location('lateglasses',str(E/'V18/后段/a18.py'));o=importlib.util.module_from_spec(sp);sp.loader.exec_module(o)
d=Path('D:/v11/build');zdir=E/'V18/制作'
def run():
 refs={};tiles=[]
 for nm in ['wang','lin','chen','zhou']:
  im=o.im(Path('D:/v11/characters')/nm/(nm+'.png'));fs=o.face(im);b,p,e=max(fs,key=lambda z:np.prod(z[0][2:]-z[0][:2]));refs[nm]=e;tiles.append(tag(cv.resize(norm(im,p),(145,145)),nm))
 panels=[np.hstack(tiles)];ans=[]
 for i,s in enumerate([91,89,102]):
  st=int(ROWS[s][2]);nm=ROWS[s][1];cand=[('V17',MOV,st)]
  for k,pp in [('real',d/'cloud_out/final_fun/real'),('pre',d/'cloud_out/final_fun/real/_pre_ff'),('pull',d/'cloud_out/pulled_fun'),('fun',d/'cloud_retrieved/v11_out/fun'),('trial1',d/'cloud_retrieved/v11_out/old_trial'),('trial2',d/'cloud_retrieved/v11_out/old_trial')]:
   suf='_v1' if k=='trial1' else '_v2' if k=='trial2' else '';q=pp/f'{nm}{suf}.mp4'
   if s==91 and q.exists() and q.stat().st_size>10000:cand.append((k,q,0))
  for k,path,base in cand:
   c=cap(path);n=int(c.get(7));end=min(int(ROWS[s][3])-st,n-1-base);tiles=[]
   if not c.isOpened() or end<1:continue
   for off in [int(end*q) for q in [.12,.37,.68,.88]]:
    z=rd(c,base+off);fs=o.face(z);fs=sorted(fs,key=lambda v:(v[0][2]-v[0][0])*(v[0][3]-v[0][1]),reverse=True)
    if not fs:tiles.append(tag(cv.resize(z,(145,145)),k));continue
    b,p,e=fs[0];scores={l:round(float(f@e),3) for l,f in refs.items()};x=tag(cv.resize(norm(z,p),(145,145)),f'{s} {k} {scores["wang"]:.2f}');tiles.append(x);ans.append([s,k,off,b.tolist(),scores])
   c.release();panels.append(np.hstack(tiles));save(zdir/'老师定妆与不同实拍底片.jpg',np.vstack(panels));dump(zdir/'老师定妆与底片.json',ans);print(k,s,flush=True)
 save(zdir/'老师定妆与不同实拍底片.jpg',np.vstack(panels));dump(zdir/'老师定妆与底片.json',ans);print('校核',len(ans))
def norm(z,p):
 from insightface.utils.face_align import norm_crop
 return norm_crop(z,p,image_size=112)
if __name__=='__main__':run()


