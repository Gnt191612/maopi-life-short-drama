from film import *
def run(path):
 d=HERE/'成片定稿原速';d.mkdir(exist_ok=True)
 script=(HERE/'放映.ps1').read_text('utf-8-sig')
 script=script.replace('$media.Volume = 0',"$script:ended=$false\n$media.add_MediaEnded({ $script:ended=$true })\n$media.Volume = 0")
 script=script.replace('$sec=$media.Position.TotalSeconds',"""$sec=$media.Position.TotalSeconds
    if($started -and $script:ended -and $last -ge [math]::Floor($b-$a)-1){break}""")
 script=script.replace("if((-not $started) -or $sec -lt $b-.12)","if((-not $started) -or ((-not $script:ended) -and $sec -lt $b-.12))")
 script=script.replace('$times.Add(@($seg,$a,$b,$sec,$timer.Elapsed.TotalSeconds))','$times.Add(@($seg,$a,$b,$sec,$timer.Elapsed.TotalSeconds,$script:ended,$last))')
 ps=HERE/'成片最终连播.ps1';ps.write_text(script,'utf-8-sig');rr=d/'时段.csv';rr.write_text('a,b\n0,610.34\n','utf-8-sig')
 subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(ps),str(path),str(d),str(rr)],check=True)
 print('原速成片记录',load(d/'连续播放记录.json'),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
