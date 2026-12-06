from base17 import *
import hashlib,collections
files=[p for p in E.rglob('*') if p.suffix.lower() in {'.mp4','.mov','.mkv'} and p.is_file() and p.stat().st_size>=8*1024**2 and ROOT not in p.parents]
group=collections.defaultdict(list)
for p in files:group[p.stat().st_size].append(p)
out=[]
for size,ps in sorted(group.items(),reverse=True):
 if len(ps)<2:continue
 by_inode=collections.defaultdict(list)
 for p in ps:by_inode[p.stat().st_ino].append(p)
 ids=collections.defaultdict(list)
 for ino,subset in by_inode.items():
  with subset[0].open('rb') as f:d=hashlib.file_digest(f,'sha256').hexdigest()
  ids[d].append({'inode':ino,'links':subset[0].stat().st_nlink,'paths':[str(p) for p in subset]})
 for digest,g in ids.items():
  if sum(len(s['paths']) for s in g)>1:out.append([size,digest,g])
dump(HERE/'空间核对.json',out)
for size,d,g in out:
 if len(g)>1:print(round(size/2**20,1),[(s['links'],s['paths'][0]) for s in g])
print('相同内容独立占用MiB',round(sum((len(g)-1)*size for size,d,g in out)/2**20,1))

