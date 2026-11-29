# 本地成片（云端 final 阶段结果下载后运行，不花钱）：
#   1) 写实视频拆回逐帧（帧号与白模一致）
#   2) 片头：竖屏高清 Claude 娘（intro_hd*.gif → 按真实时长换算）→ 重新合成片头
#   3) 正片：run_all --previs-only --real=（写实画面 + 配音 + 字幕 + 配乐，缺的帧用白模补）
#   4) 片头 + 正片 → build\final\毛坯人生，精装朋友圈_成片.mp4
# 用法：powershell -ExecutionPolicy Bypass -File cloud\make_final.ps1 -Result build\cloud_out\final_<时间> [-IntroPick 1]
param([Parameter(Mandatory = $true)][string[]]$Result, [int]$IntroPick = 1, [switch]$WithIntro)   # 11-29 用户：Claude 娘讲解片头先不要合入成片，默认不接；要接时加 -WithIntro
# 多实例并行时 -Result 传多个目录（逗号隔开），先合并成一个
$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent; Push-Location $Root
try {
    $FF = & python -c "import config; print(config.FFMPEG)"
    if ($Result.Count -gt 1) {   # 多台实例的结果合并（real/ 与 kf/ 按镜头互不重叠；片头在第 1 台）
        $merged = Join-Path $Root ('build\cloud_out\final_merged_{0:MMdd_HHmm}' -f (Get-Date))
        New-Item -ItemType Directory -Force "$merged\real", "$merged\kf" | Out-Null
        foreach ($r in $Result) {
            $r = (Resolve-Path $r).Path
            if (Test-Path "$r\real") { Copy-Item "$r\real\*" "$merged\real" -Recurse -Force }
            if (Test-Path "$r\kf") { Copy-Item "$r\kf\*" "$merged\kf" -Force }
            Get-ChildItem $r -Filter 'intro_hd*.gif' | Copy-Item -Destination $merged -Force
        }
        Write-Host ("合并 {0} 台结果 → {1}（{2} 个镜头视频）" -f $Result.Count, $merged, (Get-ChildItem "$merged\real" -Filter *.mp4).Count)
        $Result = [string]$merged   # 参数是 string[]，直接赋值还是数组，后面 Copy-Item -Destination 会报错（11-25）
    } else { $Result = [string](Resolve-Path $Result[0]).Path }
    if (-not (Get-ChildItem $Result -Filter 'intro_hd*.gif' -ErrorAction SilentlyContinue)) { Get-ChildItem (Join-Path $Root 'build\cloud_out\intro_hd') -Filter 'intro_hd*.gif' | Copy-Item -Destination ([string]($Result -join "")) -Force; Write-Host '    云端没做片头：用本地已有的片头' }
    Write-Host '[1/4] 写实视频拆帧'
    # 统一五官（本地 GPU，FaceFusion，11-28 用户：「这几个镜头里的林晓不是我认识的那个林晓」「靠你审查不是长久之计」）：
    # 先用 pulled_fun 里的原片覆盖结果目录（以前取回时跑过自制 face_unify，再换会叠两层），再逐镜头换脸，最后拆帧
    $orig = Join-Path $Root 'build\cloud_out\pulled_fun'
    if (Test-Path $orig) {
        # 已换过脸且原片没变的镜头跳过（_pre_ff 里的备份 = 当时的原片；11-28 起审过一批就先在本地换一批，cloud/face_fusion_ok.ps1）
        Get-ChildItem "$Result\real" -Filter 's*_*_*.mp4' | ForEach-Object {
            $o = Join-Path $orig $_.Name; $b = Join-Path "$Result\real\_pre_ff" $_.Name
            $lip = Join-Path $orig ($_.BaseName + '_lips.mp4'); if (Test-Path $lip) { $o = $lip }   # 口型同步版优先（11-29：原来拿无口型版，口型同步被丢掉）
            if ((Test-Path $o) -and -not ((Test-Path $b) -and (Get-Item $b).Length -eq (Get-Item $o).Length)) { Copy-Item $o $_.FullName -Force; Remove-Item $b -ErrorAction SilentlyContinue }
        }
    }
    & python cloud\face_fusion.py "$Result"
    & python cloud\phone_still.py "$Result"   # 手机屏幕特写：写实首帧 + 白模界面合成（11-29，代替逐帧对齐贴字）
    & python cloud\mp4_frames.py "$Result\real"   # 会清掉 postfix 的旧备份 _orig_post（帧已更新）
    & python cloud\seam_fix.py "$Result\real"   # 镜头内跳变修复：开头闪帧、结尾亮度突变、小幅跳切叠化（11-28）
    & python cloud\postfix_apply.py "$Result\real"
    & python cloud\eye_fix.py "$Result\real"   # 眼白画得过红的镜头降饱和（postfix_text.json 的 eye_desat，11-29）   # 手机屏幕/通知文字贴回、回忆镜头调色（cloud/postfix_text.json，11-27）
    if ($WithIntro) {
    Write-Host '[2/4] 片头'
    $gif = Join-Path $Result ("intro_hd{0}.gif" -f $IntroPick)
    if (Test-Path $gif) {
        $mp4 = Join-Path $Result 'intro_hd.mp4'
        # 81 帧（16fps，5 秒）插帧后存 GIF，GIF 里记的帧率不对：按「总帧数 / 5 秒」重算
        $n = [int](& python -c "import cv2,sys; print(int(cv2.VideoCapture(sys.argv[1]).get(7)))" $gif)
        & $FF -v error -y -i $gif -vf ("setpts=N/({0}/5.0)/TB,fps=24" -f ($n - 1)) -c:v libx264 -crf 14 -pix_fmt yuv420p $mp4
        $env:V11_INTRO_GIRL = $mp4
    } else { Write-Host '    没有高清片头素材，沿用 intro_talk2' }
    Remove-Item build\intro\frames -Recurse -Force -ErrorAction SilentlyContinue
    & python blender\intro_compose.py
    } else { Write-Host '[2/4] 片头：跳过（用户要求先不合入，-WithIntro 才接）' }
    Write-Host '[3/4] 正片（写实画面 + 配音字幕配乐）'
    $env:V11_PREVIEW = '1'      # 白模补位帧来自预览画质渲染目录（与打包时一致）
& python cloud\realign.py "$Result"   # 节奏调整过的片段按最新时间轴重对齐（第一次只建快照）
        & python run_all.py --previs-only "--real=$Result\real"
    Write-Host '[4/4] 片头 + 正片'
    $film = 'build\final\v11_previs_full.mp4'; $out = 'build\final\毛坯人生，精装朋友圈_成片.mp4'
    if (-not $WithIntro) { & $FF -v error -y -i $film -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $out; Write-Host "成片（不含片头）：$out"; return }
    & $FF -v error -y -i build\intro\intro.mp4 -i $film -filter_complex "[0:v]scale=1920:1080,setsar=1,fps=24[v0];[1:v]scale=1920:1080,setsar=1,fps=24[v1];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $out
    Write-Host "成片：$out"
} finally { Pop-Location }
