from film import *
def go():
 v=cap(V);spec=load(HERE/'冻结镜头原底.json');rows=[]
 for t in (9160,9195,9205,9214,9221,9230,9245,9263,9267,9271,9285,9297,9298,9310):
  rows.append(tag(cv.resize(rd(v,t),(280,158)),str(t)))
 save(HERE/'跑道收尾剪点.jpg',grid(rows,4));rows=[]
 for ix in [64,65,83,85,87,88]:
  lo,hi=map(int,ROWS[ix][2:4]);sel=np.linspace(lo,hi,6,dtype='i');rows.append(np.hstack([tag(cv.resize(rd(v,t),(182,103)),f'{ix}/{t}') for t in sel]))
 save(HERE/'跑道反应与空镜.jpg',np.vstack(rows));v.release()
if __name__=='__main__':go()
