from film import *
def go():
 old=cap(OLD);v=cap(MOV);points=[634,723,1265,1290,1296,1310,1409,1439,1440,1457,1458,1472];allrows=[];s=cap(ACTIVE)
 for t in points:
  a=rd(old,t) if t<1440 else None;b=rd(v,t);comp=rd(s,t) if t<1440 else None
  if t in [634,723]:
   if t==634:crop=(750,170,1190,633)
   else:crop=(316,550,742,954)
   x,y,xx,yy=crop;allrows.append(np.hstack([tag(cv.resize(im[y:yy,x:xx],(216,216)),f'{t} / {text}') for im,text in [(a,'prior'),(b,'final')]]))
  else:
   allrows.append(np.hstack([tag(cv.resize(q,(216,121)),f'{t} / {k}') for q,k in [(a if a is not None else b,'prior' if a is not None else 'join'),(b,'final')]]))
  if comp is not None:assert cv.absdiff(b,comp).mean()<4
 save(HERE/'用户标注镜头复查.jpg',np.vstack(allrows));old.release();v.release();s.release()
if __name__=='__main__':go()
