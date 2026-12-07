from a18 import *
for s in map(int,sys.argv[1:]):
 trs=rd(D/f'眼部坐标{s}.json');aa=int(rows[s][2]);o=getc(raw/'pulled_fun'/f'{rows[s][1]}.mp4');boxes=[]
 for k in [int(len(trs)*.15),int(len(trs)*.53),int(len(trs)*.8)]:
  n,b,p,d,dst,M,G=trs[k];im0=warp(get(o,n-aa),np.float32(M),182,138)[26:113,:];u=cv.resize(im0,(364,174),interpolation=cv.INTER_CUBIC)
  for i in range(20,180,10):cv.line(u,(i*2,0),(i*2,len(u)-1),(155,200,153),1,cv.LINE_AA);cv.putText(u,str(i),(2*i-6,11),0,.32,(50,220,250),1)
  for i in range(40,115,10):cv.line(u,(0,(i-26)*2),(u.shape[1],(i-26)*2),(155,190,153),1);cv.putText(u,str(i),(1,(i-26)*2-1),0,.32,(50,220,250),1)
  boxes.append(np.hstack([cv.resize(im0,(364,174),interpolation=cv.INTER_CUBIC),u]))
 write(f'原镜框线位置{s}.jpg',np.vstack(boxes))
