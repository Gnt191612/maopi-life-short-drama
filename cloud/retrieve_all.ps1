# 销毁云端实例前取回有用的东西（11-29）。用法：.\cloud\retrieve_all.ps1 -SshHost root@<主机> -Port <端口>
# 云端跑 cloud/retrieve_all.sh 打包 → 下载到 build/cloud_retrieved/ → 解包；再列出云端 v11_out 里本地没有的大文件（>50MB）。
param([Parameter(Mandatory)][string]$SshHost, [Parameter(Mandatory)][int]$Port)
$ErrorActionPreference = 'Continue'
$key = "$env:USERPROFILE\.ssh\xiangongyun_ed25519"
$o = @('-i', $key, '-P', $Port, '-o', 'StrictHostKeyChecking=no', '-o', 'ServerAliveInterval=30')
$so = @('-i', $key, '-p', $Port, '-o', 'StrictHostKeyChecking=no', '-o', 'ServerAliveInterval=30')
$dst = Join-Path $PSScriptRoot '..\build\cloud_retrieved'; New-Item -ItemType Directory -Force $dst | Out-Null
& scp @o (Join-Path $PSScriptRoot 'retrieve_all.sh') "${SshHost}:/root/retrieve_all.sh"
& ssh @so $SshHost 'bash /root/retrieve_all.sh'
& scp @o -r "${SshHost}:/root/retrieve/manifest" $dst
& scp @o "${SshHost}:/root/retrieve/small.tgz" $dst
Push-Location $dst; tar xzf small.tgz; Pop-Location
# 大文件对比：本地 pulled_fun / final_fun 里同名的算已有
$local = @{}; Get-ChildItem (Join-Path $PSScriptRoot '..\build\cloud_out') -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object { $local[$_.Name] = $_.Length }
$missing = Get-Content (Join-Path $dst 'manifest\v11_out_files.tsv') | ForEach-Object { $s, $p = $_ -split "`t"; [pscustomobject]@{Size = [long]$s; Path = $p} } |
  Where-Object { $_.Size -ge 50MB -and -not $local.ContainsKey((Split-Path $_.Path -Leaf)) }
$missing | Export-Csv (Join-Path $dst 'manifest\big_missing_locally.csv') -NoTypeInformation -Encoding UTF8
'本地没有的大文件 {0} 个，共 {1:N1} GB（清单 manifest\big_missing_locally.csv）' -f @($missing).Count, ((@($missing) | Measure-Object Size -Sum).Sum / 1GB)
