from mouthporch import *
np.set_printoptions(precision=1,suppress=True)
it=Inspect()
for t in [4162,4164]:
 sx,sy,(a,cur,b,res,aa,bb),mask=it.view(t);h,w=mask.shape
 print(t,w,h)
 for y in [round(h*.51),round(h*.55),round(h*.63),round(h*.68)]:
  print(y,[(x,cur[y,x].tolist(),res[y,x].tolist()) for x in range(w//2+8,w//2+58,5)])

