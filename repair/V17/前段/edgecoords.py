from cleanedge import *
def run():
 rows=[]
 for j in [7,8,9,10,11,12,16,24,33,45,52,56,57,58,59,60,65]:
  v=dict(np.load(dst/f'{j:03d}.npz'));z=v['z'];im=z.copy();q=v['pts'];k=v['kp'];al=v['al']
  ct=cv.findContours((al>128).astype('u1'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0];cv.drawContours(im,ct,-1,(30,238,39),1)
  for x in range(30,391,25):
   cv.line(im,(x,132),(x,386),(68,70,80),1);cv.putText(im,str(x),(x-6,153),0,.3,(66,235,255),1)
  for y in range(150,386,25):
   cv.line(im,(30,y),(391,y),(68,70,80),1);cv.putText(im,str(y),(30,y+6),0,.31,(66,235,255),1)
  pair=np.hstack([tag(a[133:386,30:391].copy(),j+608) for a in [z,im]])
  rows.append(pair)
  if j in [11,24,52,58,65]:
   put('缘坐标'+str(j),grid(rows,2));rows=[]
run()
