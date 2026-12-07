param([string]$film,[string]$logDir,[string]$ranges)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationCore,WindowsBase
$media = [Windows.Media.MediaPlayer]::new()
$script:ended=$false
$media.add_MediaEnded({ $script:ended=$true })
$media.Volume = 0
$media.SpeedRatio = 1
$dv = [Windows.Media.DrawingVisual]::new()
$draw=$dv.RenderOpen()
$draw.DrawVideo($media,[Windows.Rect]::new(0,0,384,216))
$draw.Close()
$media.Open([uri]::new($film))
$media.Play()
$timer=[Diagnostics.Stopwatch]::StartNew()
$dispatch=[Windows.Threading.Dispatcher]::CurrentDispatcher
function Pump {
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
  $script:ended=$false;$timer.Restart();$last=-1;$started=$false
  while($timer.Elapsed.TotalSeconds -lt (($b-$a)*1.7+24)){
    Pump
    $sec=$media.Position.TotalSeconds
    if($started -and $script:ended -and $last -ge [math]::Floor($b-$a)-1){break}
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
    Start-Sleep -Milliseconds 28
  }
  if((-not $started) -or ((-not $script:ended) -and $sec -lt $b-.12)){throw "未能播完第 $seg 段"}
  $times.Add(@($seg,$a,$b,$sec,$timer.Elapsed.TotalSeconds,$script:ended,$last))
  $seg++
}
$media.Close();$times | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $logDir '连续播放记录.json') -Encoding UTF8
