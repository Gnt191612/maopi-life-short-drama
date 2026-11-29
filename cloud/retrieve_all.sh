#!/bin/bash
# 销毁仙宫云实例前把有用的东西打包（11-29）：清单 + 工作流 + 脚本日志 + v11_out 里的小文件。
# 模型权重不打包（几十 GB，网上可重新下载），只记名字和大小，方便以后在别的平台复现。
set +e
M=/root/retrieve; rm -rf $M; mkdir -p $M/manifest
cd /root
du -sh /root/* /root/ComfyUI/models/* 2>/dev/null > $M/manifest/disk_usage.txt
find /root/ComfyUI/models /root/models /root/latentsync/checkpoints /root/TRELLIS.2/models -type f -size +1M -printf '%s\t%p\n' 2>/dev/null | sort -k2 > $M/manifest/model_files.tsv
for d in /root/ComfyUI/custom_nodes/*/; do echo -e "$(basename $d)\t$(git -C $d remote get-url origin 2>/dev/null)\t$(git -C $d rev-parse --short HEAD 2>/dev/null)"; done > $M/manifest/custom_nodes.tsv
for py in /root/ComfyUI/.venv/bin/python /root/ComfyUI/venv/bin/python /root/miniconda3/envs/comfyui/bin/python; do [ -x $py ] && $py -m pip freeze > $M/manifest/pip_comfyui.txt 2>/dev/null && echo $py > $M/manifest/comfyui_python.txt && break; done
[ -x /root/moss/venv/bin/python ] && /root/moss/venv/bin/python -m pip freeze > $M/manifest/pip_moss.txt 2>/dev/null
git -C /root/ComfyUI rev-parse HEAD > $M/manifest/comfyui_commit.txt 2>/dev/null
git -C /root/latentsync remote get-url origin > $M/manifest/latentsync_repo.txt 2>/dev/null; git -C /root/latentsync rev-parse HEAD >> $M/manifest/latentsync_repo.txt 2>/dev/null
nvidia-smi > $M/manifest/nvidia_smi.txt 2>/dev/null; cat /etc/os-release > $M/manifest/os.txt
find /root/v11_out -type f -printf '%s\t%p\n' | sort -k2 > $M/manifest/v11_out_files.tsv
find /root/ComfyUI/output -type f -printf '%s\t%p\n' | sort -k2 > $M/manifest/comfy_output_files.tsv
# 小文件：工作流、根目录脚本/日志、v11_out 里 50MB 以下的所有文件（关键帧、候选图、日志、标记）
{ echo ComfyUI/user/default/workflows; ls /root/*.sh /root/*.log /root/*.txt /root/*.py 2>/dev/null | sed 's#^/root/##'; find v11_out -type f -size -50M; } > $M/manifest/small_list.txt
tar czf $M/small.tgz --ignore-failed-read -T $M/manifest/small_list.txt 2>/dev/null
ls -la $M; echo RETRIEVE_READY
