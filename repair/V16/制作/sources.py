from film import *
import itertools
B=Path('D:/v11/build')
def find(tagname,keys):
 ps=[]
 for folder in [B/'cloud_out',B/'cloud_retrieved']:
  for key in keys:ps.extend(folder.rglob('s01_01_'+key+'*.mp4'))
 groups={};rows=[];manifest=[]
 for p in sorted(ps):
  h=hashlib.sha256(p.read_bytes()).hexdigest()
  if h in groups:continue
  cvv=cap(p);n=round(cvv.get(7));i=len(rows);ts=np.linspace(0,n-1,7,dtype=int);pics=[tag(cv.resize(rd(cvv,int(t)),(165,93)),f'{i}/{t}') for t in ts];rows.append(np.hstack(pics));manifest.append([i,str(p),n,h]);groups[h]=p;cvv.release()
 for i in range(0,len(rows),8):save(HERE/f'{tagname}素材{i}.jpg',np.vstack(rows[i:i+8]))
 dump(HERE/f'{tagname}素材.json',manifest);print([(r[0],Path(r[1]).name,r[2]) for r in manifest])
if __name__=='__main__':
 find('宿舍衔接',['1399','1484','0896','1016'])
