from review import *
import subprocess
p=W/'原速复看';p.mkdir(exist_ok=True);csvp=p/'范围.csv';csvp.write_text('a,b\n0,175.7917\n','utf-8-sig');rec=E/'V16/制作/成片最终连播.ps1';subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(rec),str(V),str(p),str(csvp)],check=True);print((p/'连续播放记录.json').read_text('utf-8-sig'))

