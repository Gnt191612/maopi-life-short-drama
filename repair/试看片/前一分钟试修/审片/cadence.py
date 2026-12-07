from deliver import *
def measure():
 v=cap(MAIN);vals=[];last=None
 for i in range(1440):
  f=rd(v,i);g=cv.resize(cv.cvtColor(f,cv.COLOR_BGR2GRAY),(480,270),interpolation=cv.INTER_AREA);vals.append(round(float(cv.absdiff(g,last).mean()),3) if i else 0);last=g
 v.release()
 old=np.load(D/'全片头帧差.npy')[:,0];out={}
 for i in [59,405,406,468,469,600,601,634,635,733,734,815,816,953,954,1030,1031,1073,1074,1231,1232,1301,1302]:
  out[i]=[round(float(old[i]),3),vals[i]]
 vals=np.array(vals);drop=[]
 # 记录动镜渐停候选，明确区分片头淡入和手机固定机位。
 for i in range(9,1439):
  if vals[i]<min(.45,.27*np.median(vals[i-7:i])) and vals[i+1]<.50:drop.append([i,round(float(vals[i]),3),round(float(vals[i+1]),3)])
 rpt={'原版镜尾与新版同时间的帧差':out,'需复核的突停':drop};(D/'镜尾核验.json').write_text(json.dumps(rpt,ensure_ascii=False,indent=1),'utf8');print(rpt)
if __name__=='__main__':measure()

