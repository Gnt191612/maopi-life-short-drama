# -*- coding: utf-8 -*-
"""从 GitHub Release 恢复归档的旧版本（和 归档到GitHub.py 配套）。
下载 <名字>_manifest.json 和全部分包（curl 直连，断点续传、自动重试；直连实测约 130 KB/s，比代理快），逐个核对 SHA256，
解压到 E:\\短剧修复\\<目录>，再按清单 links 把硬链接关系恢复（同盘建硬链接，不多占空间）。
用法：python 从GitHub恢复.py V19 V26 历史归档\\预演=history-preview"""
import os, sys, json, zipfile, hashlib, subprocess, time
ROOT = r'E:\短剧修复'; TMP = r'D:\短剧归档临时\恢复'; REPO = 'Gnt191612/maopi-life-short-drama'

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''): h.update(b)
    return h.hexdigest()

def fetch(tag, name, out, size=None):
    url = 'https://github.com/%s/releases/download/%s/%s' % (REPO, tag, name)
    for i in range(30):
        if size and os.path.exists(out) and os.path.getsize(out) >= size: return
        # 卡住（30 秒低于 20 KB/s）就断开重连，靠 -C - 续传
        args = ['curl.exe', '-sL', '--noproxy', '*', '-C', '-', '--retry', '3', '--connect-timeout', '20', '--speed-limit', '20000', '--speed-time', '30', '-o', out, url]
        if i % 3 == 2: args[2:4] = ['-x', 'http://127.0.0.1:7897']   # 直连不通时隔几次换代理试
        subprocess.run(args)
        if not size and os.path.exists(out) and os.path.getsize(out) > 0: return
        time.sleep(5)
    raise RuntimeError('下载失败 %s' % name)

def restore(spec):
    d, _, name = spec.partition('='); name = name or d; tag = 'archive-' + name
    tmp = os.path.join(TMP, name); os.makedirs(tmp, exist_ok=True); dst = os.path.join(ROOT, d)
    mp = os.path.join(tmp, name + '_manifest.json'); fetch(tag, os.path.basename(mp), mp)
    man = json.load(open(mp, encoding='utf-8')); t0 = time.time()
    for p in man['parts']:
        z = os.path.join(tmp, p['name']); fetch(tag, p['name'], z, p['size'])
        if sha256(z) != p['sha256']: os.remove(z); raise RuntimeError('%s 校验不符，已删除，请重跑' % p['name'])
        zipfile.ZipFile(z).extractall(dst); os.remove(z)
        print('  %s 已校验并解压（%.0f MB，累计 %.0f 分钟）' % (p['name'], p['size'] / 2**20, (time.time() - t0) / 60), flush=True)
    for l in man['links']:
        a, b = os.path.join(dst, l['same_as']), os.path.join(dst, l['path'])
        if not os.path.exists(b): os.makedirs(os.path.dirname(b), exist_ok=True); os.link(a, b)
    n = sum(len(fs) for _, _, fs in os.walk(dst))
    print('%s 恢复完成：%d 个文件（清单 %d）' % (d, n, len(man['files']) + len(man['links'])), flush=True)

if __name__ == '__main__':
    for s in sys.argv[1:]: restore(s)
    print('RESTORE DONE', flush=True)
