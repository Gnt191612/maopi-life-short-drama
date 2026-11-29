# 安装 FaceFusion（合成阶段统一五官用，cloud/face_fusion.py 调用；11-28 起替代自制的 face_unify.py）
# 项目：https://github.com/facefusion/facefusion （OpenRAIL-AS 许可：禁止冒充、欺骗等滥用；本片用于统一虚构角色的长相）
# 装到 D:\GitHub\facefusion（或用参数 -Dir 指定，并设环境变量 V11_FACEFUSION），独立虚拟环境，不影响项目自己的 Python 环境。
# 显卡驱动需支持 CUDA 12（onnxruntime-gpu 1.24.4，CUDA/cuDNN 运行库随 pip 包一起装，不用另装 CUDA）。
# 模型（换脸 hyperswap_1b_256、修复 gfpgan_1.4、遮挡 xseg 等约 1.5G）第一次运行时由 FaceFusion 自动下载到 <Dir>\.assets。
param([string]$Dir = 'D:\GitHub\facefusion', [string]$Python = '')
$ErrorActionPreference = 'Stop'
if (-not $env:HTTPS_PROXY -and (Test-NetConnection 127.0.0.1 -Port 7897 -InformationLevel Quiet -WarningAction SilentlyContinue)) { $env:HTTPS_PROXY = 'http://127.0.0.1:7897'; $env:HTTP_PROXY = $env:HTTPS_PROXY }
if (-not (Test-Path "$Dir\facefusion.py")) { git clone --depth 1 https://github.com/facefusion/facefusion.git $Dir }
if (-not $Python) { $Python = (py -3.12 -c "import sys;print(sys.executable)") }   # 3.12（requirements 里的 numpy 2.5 等需要）
if (-not (Test-Path "$Dir\.venv\Scripts\python.exe")) { & $Python -m venv "$Dir\.venv" }
$py = "$Dir\.venv\Scripts\python.exe"
& $py -m pip install -q --upgrade pip
$req = Get-Content "$Dir\requirements.txt" | Where-Object { $_ -notmatch '^onnxruntime' }
& $py -m pip install $req 'onnxruntime-gpu[cuda,cudnn]==1.24.4'
& $py -c "import onnxruntime as o; o.preload_dlls(); print('onnxruntime', o.__version__, o.get_available_providers())"
Write-Host "FaceFusion 安装完成：$Dir（第一次运行 cloud/face_fusion.py 时会下载模型）"
