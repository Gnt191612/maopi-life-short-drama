from finalwatch import windows
from preview15 import wait_path
from pathlib import Path
import json,subprocess
D=Path(__file__).resolve().parent
p=wait_path();ws=windows();folder=D/'接回放映';folder.mkdir(exist_ok=True)
csv=folder/'片段.csv';csv.write_text('a,b\n'+'\n'.join(f'{a/24:.6f},{b/24:.6f}' for a,b in ws),'utf-8-sig')
src=(D/'原速播放器.ps1').read_text('utf-8-sig')
src=src.replace('param([string]$film,[string]$logDir)','param([string]$film,[string]$logDir,[string]$ranges)')
i=src.index('$times=')
src=src[:i]+'''function Pump {
  $frame=[Windows.Threading.DispatcherFrame]::new()
  [void]$dispatch.BeginInvoke([Windows.Threading.DispatcherPriority]::Background,[Action]{ $frame.Continue=$false })
  [Windows.Threading.Dispatcher]::PushFrame($frame)
}
while((-not $media.NaturalDuration.HasTimeSpan) -and ($timer.Elapsed.TotalSeconds -lt 15)){Pump;Start-Sleep -Milliseconds 50}
if(-not $media.NaturalDuration.HasTimeSpan){throw '媒体未能打开'}
$times=[Collections.Generic.List[object]]::new()
$seg=0
foreach($r in (Import-Csv -LiteralPath $ranges)){
  $a=[double]::Parse($r.a,[Globalization.CultureInfo]::InvariantCulture);$b=[double]::Parse($r.b,[Globalization.CultureInfo]::InvariantCulture)
  $media.Position=[TimeSpan]::FromSeconds($a);$media.Play()
  $timer.Restart();$last=-1;$started=$false
  while($timer.Elapsed.TotalSeconds -lt ($b-$a+12)){
    Pump
    $sec=$media.Position.TotalSeconds
    if($sec -ge $a-.1 -and $sec -lt $a+.9){$started=$true}
    if($started -and $sec -ge $b-.04){break}
    if($started -and ($sec -ge $a) -and ([int][math]::Floor($sec-$a) -gt $last)){
      $last=[int][math]::Floor($sec-$a)
      $bitmap=[Windows.Media.Imaging.RenderTargetBitmap]::new(384,216,96,96,[Windows.Media.PixelFormats]::Pbgra32)
      $bitmap.Render($dv)
      $png=[Windows.Media.Imaging.PngBitmapEncoder]::new()
      $png.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($bitmap))
      $out=[IO.File]::Create((Join-Path $logDir ("放映{0:000}_{1:000}.png" -f $seg,$last)))
      try{$png.Save($out)}finally{$out.Dispose()}
    }
    Start-Sleep -Milliseconds 35
  }
  if((-not $started) -or $sec -lt $b-.12){throw "未能播完第 $seg 段"}
  $times.Add(@($seg,$a,$b,$sec,$timer.Elapsed.TotalSeconds))
  $seg++
}
$media.Close();$times | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $logDir '连续播放记录.json') -Encoding UTF8
'''
f=D/'接回播放器.ps1';f.write_text(src,'utf-8-sig')
subprocess.run(['powershell.exe','-NoProfile','-STA','-File',str(f),str(p),str(folder),str(csv)],check=True);print('连续放映',len(ws),sum(b-a for a,b in ws)/24)

