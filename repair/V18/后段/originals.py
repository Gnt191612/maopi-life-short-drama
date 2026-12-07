from a18 import *
samples=rd(D/'角色原位.json');keys=[(90,9600,1),(91,9648,0),(92,10108,1),(103,12039,1),(116,13557,0),(118,13668,0),(119,13767,0),(123,14041,0),(125,14170,0),(127,14332,0),(127,14356,0),(127,14384,0),(128,14399,1)]
def candidates(s):
 key=rows[s][1];opts=[raw/'pulled_fun'/f'{key}.mp4',raw/'final_fun/real'/f'{key}.mp4',R/'build/continuity_1203_v2/定妆重修'/f'{key}.mp4',R/'dist/cloud_pack'/key/'beauty.mp4'];return opts
c=getc(V);gr=[]
for s,t,idx in keys:
 aa=int(rows[s][2]);j=t-aa;f=sorted([i for i in samples if i[1]==t],key=lambda w:w[2][0]);z=get(c,t);box,kp=f[idx][2:4];kp=np.array(kp);ms=pp(z,kp);vec=[put(warp(z,ms,182,138)[21:109,2:179],f'{s} /{t}')]
 for p in candidates(s):
  if not p.exists():vec.append(np.zeros_like(vec[0]));continue
  cp=getc(p);o=get(cp,min(round(cp.get(7))-1,j));cp.release();H,W=o.shape[:2];G=np.array([[1890/W,0,15],[0,1080/H,0],[0,0,1]])
  mm=ms@G;calc=warp(o,mm,182,138)[21:109,2:179];vec.append(calc)
 gr.append(np.hstack(vec))
 if len(gr)==5 or t==14399:write(f'镜框各代比对{s}_{t}.jpg',np.vstack(gr));gr=[]
print('已导出同期原底',flush=True)
