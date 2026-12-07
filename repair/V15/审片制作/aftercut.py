from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,sys
D=Path(__file__).resolve().parent
def work(name):
 p=subprocess.run([sys.executable,'-u',str(D/(name+'.py'))],capture_output=True,encoding='utf8',errors='replace');(D/(name+'.log')).write_text(p.stdout+p.stderr,'utf8');print(name,p.returncode,flush=True);assert p.returncode==0,(name,p.stderr[-500:])
with ThreadPoolExecutor(3) as ex:
 fut=[ex.submit(work,k) for k in ['playercontexts','finalwatch','preview15']]
 work('releasecheck')
 for f in fut:f.result()

