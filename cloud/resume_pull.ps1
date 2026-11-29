# 断点续传拉一个云端大文件（11-29：scp 4GB 包两次断线）。cmd 重定向保证二进制不被 PowerShell 改写。
# 用法：.\cloud\resume_pull.ps1 -SshHost root@<主机> -Port <端口> -Remote /root/x.tgz -Local D:\...\x.tgz -Size <字节数>
param([string]$SshHost, [int]$Port, [string]$Remote, [string]$Local, [long]$Size)
$key = "$env:USERPROFILE\.ssh\xiangongyun_ed25519"; $part = "$Local.part"
for ($try = 0; $try -lt 40; $try++) {
    $n = if (Test-Path $Local) { (Get-Item $Local).Length } else { 0 }
    if ($n -ge $Size) { "DONE $n"; break }
    cmd /c "ssh -i `"$key`" -p $Port -o StrictHostKeyChecking=no -o ServerAliveInterval=15 -o ServerAliveCountMax=4 $SshHost `"tail -c +$($n + 1) $Remote`" > `"$part`""
    if ((Test-Path $part) -and (Get-Item $part).Length -gt 0) { cmd /c "copy /b `"$Local`"+`"$part`" `"$Local.new`" >nul && move /y `"$Local.new`" `"$Local`" >nul" }
    Remove-Item $part -ErrorAction SilentlyContinue
    '{0:N0} / {1:N0} MB' -f ((Get-Item $Local).Length / 1MB), ($Size / 1MB)
}
