from teacher18 import *
def show():
 rows=load(D/'王老师局部.json');c=cap(MOV);ks=np.load(D/'主讲老师轨迹.npz')['k'];buf=[]
 for t in range(9890,9905):
  j=t-start;z=rd(c,t);r=rows[j];patch=cv.imdecode(np.fromfile(r['文件'],'u1'),1);x,y=r['x'],r['y'];new=z.copy();new[y:y+patch.shape[0],x:x+patch.shape[1]]=patch;k=ks[j];mat=estimate_norm(k,image_size=128)*1.75
  sm=[tag(cv.resize(z,(215,123)),str(t)),*[tag(cv.warpAffine(a,mat,(224,224)),l) for a,l in [(z,'V17'),(new,'V18')]]];buf.append(np.hstack([cv.resize(s,(156,140)) for s in sm]))
 save(D/'讲台中途切换逐帧.jpg',grid(buf,2));c.release()
if __name__=='__main__':show()


