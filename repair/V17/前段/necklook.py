from cleanedge import *
rows=[]
for j in [7,9,10,15,28,45,52,56,58,65]:
 v=dict(np.load(dst/f'{j:03d}.npz'));c=[]
 for a in [v['z'],v['raw'],v['org']]:c.append(tag(a[205:385,20:210].copy(),j+608))
 rows.append(np.hstack(c))
put('耳颈原始表演',grid(rows,2))
