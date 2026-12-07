from deliver import *
folder=D/'整理头发接回原速';folder.mkdir(exist_ok=True)
idx=folder/'时段.csv';idx.write_text('a,b\n25.5,34.5\n','utf-8-sig');subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(E/'V15/审片制作/接回播放器.ps1'),str(MAIN),str(folder),str(idx)],check=True)
pics=[]
for p in sorted(folder.glob('放映*.png')):
 im=cv.imdecode(np.fromfile(p,'u1'),1);pics.append(cv.resize(im,(240,135)))
assert len(pics)>=9
writeim(D/'整理头发实播.jpg',np.vstack([np.hstack(pics[j:j+3]) for j in [0,3,6]]))

