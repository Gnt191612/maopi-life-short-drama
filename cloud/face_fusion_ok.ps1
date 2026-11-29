# 审过合格的镜头先在本地统一五官（11-28 用户：「本地也别闲着，人脸可以开始统一了」）
# 把 pulled_fun 里已审过（vid_ok.txt）的原片放进 final_fun\real（原片变了才覆盖），再跑 cloud/face_fusion.py；
# 已换过的镜头 face_fusion 自己会跳过，make_final 也会跳过（_pre_ff 备份和原片一致时）。可反复运行，每审过一批跑一次。
$Root = Split-Path $PSScriptRoot -Parent; Set-Location $Root
$src = 'build\cloud_out\pulled_fun'; $dst = 'build\cloud_out\final_fun\real'
$ok = (Get-Content build\cloud_out\vid_ok.txt -Raw) -split '\s+' | Where-Object { $_ }
$ids = @()
foreach ($t in $ok) {
    $o = Join-Path $src "$t.mp4"; if (-not (Test-Path $o)) { continue }
    $lip = Join-Path $src "${t}_lips.mp4"; if (Test-Path $lip) { $o = $lip }   # 有口型同步版就用它（11-29：原来拿的是无口型版，换完脸口型同步就丢了）
    $b = Join-Path "$dst\_pre_ff" "$t.mp4"
    if ((Test-Path $b) -and (Get-Item $b).Length -eq (Get-Item $o).Length) { continue }   # 已经用这一版原片换过
    Copy-Item $o (Join-Path $dst "$t.mp4") -Force; Remove-Item $b -ErrorAction SilentlyContinue; $ids += $t
}
Write-Host ("要统一五官的镜头 {0} 个" -f $ids.Count)
if ($ids) { & python cloud\face_fusion.py build\cloud_out\final_fun @ids }
