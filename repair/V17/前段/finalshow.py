from review import *
import subprocess as sp, time
p=W/'定稿原速复看';p.mkdir(exist_ok=True);vid=W/'修订核定剪点原速.mp4';v=cap(vid);n=round(v.get(7));v.release();assert n>230;f=p/'范围.csv';f.write_text('a,b\n0,'+str((n-1)/24)+'\n','utf-8-sig');rec=E/'V16/制作/成片最终连播.ps1';sp.run(['powershell.exe','-NoProfile','-STA','-File',str(rec),str(vid),str(p),str(f)],check=True);print((p/'连续播放记录.json').read_text('utf-8-sig'))
