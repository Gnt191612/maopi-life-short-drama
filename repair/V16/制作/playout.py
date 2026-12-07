from film import *
def watch(path,tag,start=0):
 root=HERE/tag;root.mkdir(exist_ok=True);ps=HERE/'放映.ps1'
 source=(E/'V15/审片制作/接回播放器.ps1').read_text('utf-8-sig')
 updated=source.replace('($b-$a+12)','(($b-$a)*1.7+24)').replace('($b-.04)','($b-.08)').replace('Start-Sleep -Milliseconds 35','Start-Sleep -Milliseconds 28')
 ps.write_text(updated,'utf-8-sig');rr=root/'时段.csv';rr.write_text(f'a,b\n{start},610.34\n','utf-8-sig')
 subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(ps),str(path),str(root),str(rr)],check=True)
 print(load(root/'连续播放记录.json'),flush=True)
if __name__=='__main__':watch(V,'底片最后43秒',567) if sys.argv[1]=='底' else watch(MOV,'成片原速')
