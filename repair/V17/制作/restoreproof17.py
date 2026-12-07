from base17 import *
import hashlib
def digest(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
ls=PRE/'合成_cf3c14b2a0ce/工作成片.txt';old=ls.with_suffix('.mp4');v15=next((E/'V15/成片').glob('*V15.mp4'));copy=HERE/'核验暂存_淘汰样片.mp4';lst=[Path(t[6:-1]) for t in ls.read_text('utf-8-sig').splitlines() if t.startswith("file '")]
assert all(q.is_file() and (q.resolve().is_relative_to(E.resolve()) or q.resolve().is_relative_to(Path('D:/v11').resolve())) for q in lst) and len(lst)>100
if not copy.exists():subprocess.run([str(F),'-nostdin','-hide_banner','-loglevel','error','-xerror','-n','-f','concat','-safe','0','-i',str(ls),'-i',str(v15),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy','-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512','-moov_size','2097152',str(copy)],check=True)
sig=digest(old);clone=digest(copy);assert sig==clone and sig=='326332eed497d4aca5c1d50979f794a240a31417d6dbaf8a41574e468dc0b2d5'
dump(HERE/'淘汰样片可重建核验.json',{'原样片':str(old),'拼接清单':str(ls),'组件数':len(lst),'声音源':str(v15),'原哈希':sig,'重建哈希':clone,'文件字节':old.stat().st_size,'剩余组件均存在':True})
print('淘汰样片已从保留的组件逐字节还原',clone,len(lst))


