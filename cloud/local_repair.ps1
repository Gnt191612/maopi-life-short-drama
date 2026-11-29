# 本机全片修复（11-29 用户：「先在本机对全片进行优化修复」）：等全片重新换脸跑完 → 侧脸还原 → 跳变段时间重映射 →
# 刷新变过的镜头帧 → 跳变修复/调色/眼睛（只处理刷新过的镜头，避免重复叠加）→ 合成正片 → 编码成片 → 审查
# 用法：powershell -ExecutionPolicy Bypass -File cloud\local_repair.ps1 [-Result build\cloud_out\final_fun] [-NoWait]
param([string]$Result = 'build\cloud_out\final_fun', [switch]$NoWait)
$ErrorActionPreference = 'Continue'
$Root = Split-Path $PSScriptRoot -Parent; Push-Location $Root
$env:PYTHONIOENCODING = 'utf-8'
function Step($s) { Write-Host ('[{0:HH:mm}] {1}' -f (Get-Date), $s) }
try {
    $Result = (Resolve-Path $Result).Path; $real = Join-Path $Result 'real'
    if (-not $NoWait) {
        Step '等待全片换脸（face_fusion）跑完'
        while (Get-CimInstance Win32_Process -Filter "Name='python.exe' or Name='powershell.exe'" | Where-Object { $_.CommandLine -match 'face_fusion' -and $_.ProcessId -ne $PID }) { Start-Sleep 60 }
    }
    Step '侧脸还原（profile_restore）'
    & python cloud\profile_restore.py $Result
    Step '跳变段时间重映射（retime_fix）'
    & python cloud\retime_fix.py $Result
    # 视频比帧目录新的镜头 = 这次变过（换脸/侧脸/重映射/手机重合成），刷新帧
    $changed = @(Get-ChildItem $real -Filter 's??_??_????.mp4' | Where-Object {
        $f = Get-ChildItem (Join-Path $real $_.BaseName) -Filter 'frame_*.png' -ErrorAction SilentlyContinue | Select-Object -First 1
        (-not $f) -or ($_.LastWriteTime -gt $f.LastWriteTime.AddSeconds(5)) } | ForEach-Object { $_.BaseName })
    Step ("刷新帧：{0} 个镜头" -f $changed.Count)
    if ($changed.Count) {
        $tmp = Join-Path $env:TEMP 'v11_refresh'; Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue; New-Item -ItemType Directory $tmp | Out-Null
        foreach ($i in $changed) { Copy-Item (Join-Path $real "$i.mp4") $tmp }
        for ($k = 0; $k -lt $changed.Count; $k += 40) { & python cloud\refresh_shots.py $Result $tmp @($changed[$k..([Math]::Min($k + 39, $changed.Count - 1))]) | Select-Object -Last 1 }
        Step '跳变修复（只处理刷新过的镜头）'
        & python cloud\seam_fix.py $real @changed
    }
    Step '调色/贴字（postfix_apply，可重复跑）'
    & python cloud\postfix_apply.py $real
    $eye = @(& python -c "import json;print(' '.join(json.load(open(r'cloud\postfix_text.json',encoding='utf-8')).get('eye_desat',[])))" ).Split(' ') | Where-Object { $_ -and ($changed -contains $_) }
    if ($eye.Count) { Step "眼睛降饱和：$($eye -join ',')"; & python cloud\eye_fix.py $real @eye }
    Step '合成正片（run_all --previs-only）'
    $env:V11_PREVIEW = '1'
    & python cloud\realign.py $Result
    & python run_all.py --previs-only "--real=$real"
    $FF = & python -c "import config; print(config.FFMPEG)"
    $out = 'build\final\毛坯人生，精装朋友圈_成片.mp4'
    if (Test-Path $out) { Copy-Item $out ('build\final\毛坯人生，精装朋友圈_成片_旧_{0:MMdd_HHmm}.mp4' -f (Get-Item $out).LastWriteTime) }
    & $FF -v error -y -i build\final\v11_previs_full.mp4 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $out
    Step "成片：$out"
    Step '审查（final_audit）'
    & python cloud\final_audit.py $Result $out
    Step 'LOCAL REPAIR DONE'
} finally { Pop-Location }
