from pathlib import Path
import sys,os,subprocess,json,csv,hashlib
import cv2 as cv,numpy as np
HERE=Path(__file__).parent;ROOT=HERE.parent;E=ROOT.parent;SHORT=E/'试看片/室友与走位修订';ORIGSHORT=E/'试看片/林晓形象复核'
sys.path.insert(0,str(E/'试看片/前一分钟试修/审片'))
from minute import F,P,cap,rd,runff,probe
V=next((E/'V15/成片').glob('*V15.mp4'));OUT=ROOT/'成片';OUT.mkdir(exist_ok=True)
MOV=OUT/'毛坯人生，精装朋友圈_人物与走位修订_V16.mp4'
ROWS=list(csv.reader((E/'V12/GitHub发布/maopi-life-v12-shotlist.csv').open(encoding='utf-8-sig')))[1:]
OLD=next((ORIGSHORT/'成片').glob('*.mp4'));ACTIVE=SHORT/'成片/毛坯人生，精装朋友圈_前一分钟陈瑶与走位修订.mp4';N=14650
def save(p,im):p.write_bytes(cv.imencode('.jpg',im,[1,93])[1].tobytes())
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
def load(p):return json.loads(Path(p).read_text('utf-8-sig'))
def tag(z,s):
 z=z.copy();cv.putText(z,s,(3,15),0,.43,(0,0,0),3);cv.putText(z,s,(3,15),0,.43,(70,235,246),1);return z
def grid(xs,n):
 xs=list(xs)
 while len(xs)%n:xs.append(np.zeros_like(xs[0]))
 return np.vstack([np.hstack(xs[i:i+n]) for i in range(0,len(xs),n)])
def playback(p,tag):
 d=HERE/tag;d.mkdir(exist_ok=True);csvp=d/'区间.csv';csvp.write_text('a,b\n0,610.37\n','utf-8-sig')
 subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(E/'V15/审片制作/接回播放器.ps1'),str(p),str(d),str(csvp)],check=True)
 print(tag,load(d/'连续播放记录.json'),flush=True)
if __name__=='__main__':playback(V,'底片原速') if sys.argv[1]=='上版' else playback(MOV,'成片原速')
