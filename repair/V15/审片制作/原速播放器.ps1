param([string]$film,[string]$logDir)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationCore,WindowsBase
$media = [Windows.Media.MediaPlayer]::new()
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
$times=[Collections.Generic.List[object]]::new()
$last=-1
$duration=0
while($timer.Elapsed.TotalSeconds -lt 680){
  $frame=[Windows.Threading.DispatcherFrame]::new()
  [void]$dispatch.BeginInvoke([Windows.Threading.DispatcherPriority]::Background,[Action]{ $frame.Continue=$false })
  [Windows.Threading.Dispatcher]::PushFrame($frame)
  if($media.NaturalDuration.HasTimeSpan){$duration=$media.NaturalDuration.TimeSpan.TotalSeconds}
  $sec=$media.Position.TotalSeconds
  if(($sec -gt 0.1) -and ([int][math]::Floor($sec/15) -gt $last)){
    $last=[int][math]::Floor($sec/15)
    $bitmap=[Windows.Media.Imaging.RenderTargetBitmap]::new(384,216,96,96,[Windows.Media.PixelFormats]::Pbgra32)
    $bitmap.Render($dv)
    $png=[Windows.Media.Imaging.PngBitmapEncoder]::new()
    $png.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($bitmap))
    $path=Join-Path $logDir ("播放{0:000}.png" -f $last)
    $out=[IO.File]::Create($path)
    try{$png.Save($out)}finally{$out.Dispose()}
    $times.Add(@([math]::Round($sec,3),[math]::Round($timer.Elapsed.TotalSeconds,3),$media.NaturalVideoWidth))
  }
  if($duration -gt 0 -and $sec -ge ($duration-0.05)){break}
  if($sec -lt 0.1 -and $timer.Elapsed.TotalSeconds -gt 12){break}
  Start-Sleep -Milliseconds 70
}
$media.Close()
[ordered]@{'影片'=$film;'末位置'=$sec;'时长'=$duration;'播放时钟'=$times} | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $logDir '播放器记录.json')
