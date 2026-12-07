# -*- coding: utf-8 -*-
"""带文件访问记录地运行一个修复脚本（2026-12-07）：用审计钩子记下 Python 打开过的每个 E:\\短剧修复 / D:\\v11 下的文件，
结束后追加到 工具\\运行依赖记录.json。ffmpeg 子进程读的缓存镜头由合成生成的 工作成片.txt 补上（后续修复依赖.py 会读最新版本的合成清单）。
用法：python 记录依赖运行.py <脚本.py> [脚本参数 ...]"""
import sys, os, json, runpy, atexit
LOG = r'E:\短剧修复\工具\运行依赖记录.json'
roots = (os.path.normcase(r'E:\短剧修复'), os.path.normcase(r'D:\v11'))
seen = set()

def hook(event, args):
    if event == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):
        try: p = os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
        except Exception: return
        if p.startswith(roots): seen.add(p)

def save():
    old = json.load(open(LOG, encoding='utf-8')) if os.path.exists(LOG) else {}
    old[' '.join(sys.argv[1:])] = sorted(seen)
    json.dump(old, open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('记录到 %d 个被打开的文件 → %s' % (len(seen), LOG), flush=True)

sys.addaudithook(hook); atexit.register(save)
script = os.path.abspath(sys.argv[1]); sys.argv = sys.argv[1:]
sys.path.insert(0, os.path.dirname(script)); os.chdir(os.path.dirname(script))
runpy.run_path(script, run_name='__main__')
