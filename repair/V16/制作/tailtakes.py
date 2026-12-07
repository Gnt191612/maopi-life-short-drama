from film import *
def main():
 charts=[];spec={}
 for ix in [63,65,87]:
  row=ROWS[ix];lo,hi=map(int,row[2:4]);key=row[1];paths=[];seen=set();c=cap(V);v=[tag(cv.resize(rd(c,i),(176,99)),f'V {i}') for i in np.linspace(lo,hi,6,dtype='i')];c.release();v=np.hstack(v);charts.append(v)
  for parent in [Path('D:/v11/build/cloud_out'),Path('D:/v11/build/cloud_retrieved')]:
   for q in parent.rglob(key+'*.mp4'):
    h=hashlib.sha256(q.read_bytes()).hexdigest()
    if h in seen:continue
    seen.add(h);c=cap(q);n=round(c.get(7));fps=c.get(5);ind=len(paths);paths.append([str(q),n,fps])
    ts=np.linspace(0,n-1,6,dtype='i');rowpic=[tag(cv.resize(rd(c,t),(176,99)),f'{ix}.{ind} {t}') for t in ts];charts.append(np.hstack(rowpic));c.release()
  spec[str(ix)]=paths
 save(HERE/'冻结镜头可用原底.jpg',np.vstack(charts));dump(HERE/'冻结镜头原底.json',spec);print(spec)
if __name__=='__main__':main()
