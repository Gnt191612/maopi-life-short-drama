from pathlib import Path
import json,sys,subprocess,os,csv
import numpy as np,cv2 as cv
HERE=Path(__file__).parent;ROOT=HERE.parent;E=ROOT.parent;PRE=E/'V16/制作'
V=E/'V16/成片/毛坯人生，精装朋友圈_全片连戏精修_V16.mp4'
OUT=ROOT/'成片';OUT.mkdir(exist_ok=True);MOV=OUT/'毛坯人生，精装朋友圈_人物连戏复核_V17.mp4'
sys.path.insert(0,str(PRE));from film import F,P,load,dump,cap,rd,probe,save,tag,grid,ROWS,N
cv.setNumThreads(2)
def play(path,label,ranges=None):
 d=HERE/label;d.mkdir(exist_ok=True)
 s=PRE/'成片最终连播.ps1';ss=s.read_text('utf-8-sig').replace('srcbad','srcbad')
 # 逐区间重新记录末尾事件；保留系统播放器的1倍速。
 s2=HERE/'连播.ps1';s2.write_text(ss.replace('$timer.Restart();$last=-1;', '$script:ended=$false;$timer.Restart();$last=-1;'),'utf-8-sig')
 rr=d/'区间.csv';rr.write_text('a,b\n'+''.join(f'{a},{b}\n' for a,b in (ranges or [(0,610.37)])),'utf-8-sig')
 subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(s2),str(path),str(d),str(rr)],check=True);print(label,load(d/'连续播放记录.json'),flush=True)
if __name__=='__main__':play(V,'V16原速看片')
