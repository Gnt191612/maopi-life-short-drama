from pathlib import Path
import subprocess,shutil
w=Path(__file__).resolve().parent;root=w.parents[1];target=root/'V26/制作'
src=root/'V25/制作/按需复原V25.ps1';s=src.read_text('utf-8-sig')
s=s.replace('V26','__NEW__').replace('V25','V26').replace('__NEW__','V27').replace('合成_6f8d6b37cda8','合成_4ef9f83df5dd').replace('-ge 26','-ge 27')
ls=target/'合成_4ef9f83df5dd/工作成片.txt';n=len(ls.read_text('utf-8-sig').splitlines());assert n==276
p=target/'按需复原V26.ps1';p.write_text(s,'utf-8-sig');exe=shutil.which('pwsh');assert exe
subprocess.run([exe,'-NoProfile','-File',str(p),'-只验证'],check=True)

