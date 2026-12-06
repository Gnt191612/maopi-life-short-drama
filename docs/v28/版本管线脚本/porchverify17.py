from mouthporch import *
it=Inspect();boards=[]
for t in [4162,4164]:
 sx,sy,(a,cur,b,res,aa,bb),mask=it.view(t);y,x=np.where(mask>.7)
 sm=np.s_[y.min():y.max()+1,x.min():x.max()+1];diff=cv.absdiff(cur,res);ims=[z[sm] for z in (a,cur,b,res,cv.applyColorMap(np.minimum(255,diff.max(2).astype(int)*4).astype('u1'),cv.COLORMAP_TURBO))]
 boards.append(np.hstack([tag(cv.resize(z,(204,155)),k) for k,z in zip(('A','V16','B','V17','DIFF'),ims)]))
save(HERE/'门外唇角像素复核.jpg',np.vstack(boards))

