# -*- coding: utf-8 -*-
"""把旧版本目录打包上传到 GitHub Release，核对无误后删除本地（2026-12-07 用户：「先去重，然后将剩下的旧版本和重要文件上传到 GitHub，本地省出空间」）。
每个版本 → Release `archive-<版本名>`（仓库 Gnt191612/maopi-life-short-drama），附件：
  <版本>_partNN.zip（每个 ≤1.9GB，视频图片不压缩、文本压缩；版本内部的硬链接只存一份）+ <版本>_清单.json（全部文件、硬链接关系、每个分包的 SHA256）
上传后用 GitHub API 逐个核对附件大小和 SHA256，全部一致才删除本地目录（删除前确认目录里没有目录链接/符号链接，删除用 rd 不跟随链接）。
记录写进 E:\\短剧修复\\历史归档\\GitHub归档记录\\（每版的清单 + 汇总 json），以后要用旧版本就按清单下载解压。
用法：python 归档到GitHub.py V11 V12 历史归档\\预演=history-preview ...    （加 --keep 只上传不删除；中文目录要给英文名）
还原：下载该 Release 的全部 zip 解压到同一个目录；清单里 links 记录的硬链接文件按 "path ← same_as" 复制一份即可。"""
import os, sys, json, zipfile, hashlib, subprocess, time, shutil, datetime
ROOT = r'E:\短剧修复'; TMP = r'D:\短剧归档临时'; REC = os.path.join(ROOT, '历史归档', 'GitHub归档记录')
REPO = 'Gnt191612/maopi-life-short-drama'; PART = 1_900_000_000
G = os.path.join(os.environ['USERPROFILE'], '.claude', 'skills', 'github-opensource', 'scripts', 'gh_token_run.py')
STORE = {'.mp4', '.mkv', '.mov', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.wav', '.mp3', '.aac', '.zip', '.7z', '.npz', '.npy'}
os.makedirs(TMP, exist_ok=True); os.makedirs(REC, exist_ok=True)
env = {k: v for k, v in os.environ.items() if k.upper() not in ('HTTPS_PROXY', 'HTTP_PROXY')}   # 实测直连 1.17 MB/s，走代理 0.63 MB/s；失败重试时再改走代理
env_proxy = dict(env, HTTPS_PROXY='http://127.0.0.1:7897')

def gh(*a, check=True, timeout=600):
    for i in range(4):
        try:   # 超时（卡住）按失败处理，下一次换代理/直连重试
            r = subprocess.run([sys.executable, G, *a], capture_output=True, text=True, encoding='utf-8', errors='replace', env=env if i % 2 == 0 else env_proxy, timeout=timeout)
        except subprocess.TimeoutExpired:
            print('  gh 超时（%d 秒），重试 %d' % (timeout, i + 1), flush=True); continue
        if r.returncode == 0 or not check: return r
        print('  gh 失败重试 %d：%s' % (i + 1, (r.stderr or r.stdout)[-300:]), flush=True); time.sleep(10 * (i + 1))
    raise RuntimeError('gh %s 失败' % ' '.join(a[:3]))

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''): h.update(b)
    return h.hexdigest()

def is_link(p):   # 目录链接（junction）或符号链接
    return os.path.islink(p) or (hasattr(os.path, 'isjunction') and os.path.isjunction(p))

def pack(ver, name, only=None):
    src = os.path.join(ROOT, ver); files, links, seen, bad = [], [], {}, []
    for r, ds, fs in os.walk(src):
        for d in list(ds):
            if is_link(os.path.join(r, d)): bad.append(os.path.join(r, d)); ds.remove(d)
        for f in fs:
            p = os.path.join(r, f); rel = os.path.relpath(p, src)
            if only is not None and os.path.normcase(p) not in only: continue   # --only：只处理「后续修复用不到」的文件
            if is_link(p): bad.append(p); continue
            st = os.stat(p); key = (st.st_dev, st.st_ino)
            if key in seen: links.append({'path': rel, 'same_as': seen[key]}); continue
            seen[key] = rel; files.append((rel, st.st_size, st.st_mtime))
    if bad: raise RuntimeError('%s 里有目录链接/符号链接，停止（不能随目录一起删）：%s' % (ver, bad[:3]))
    files.sort(key=lambda x: x[0]); parts, cur, size = [], [], 0
    for f in files:
        if cur and size + f[1] > PART: parts.append(cur); cur, size = [], 0
        cur.append(f); size += f[1]
    if cur: parts.append(cur)
    out = []
    for k, grp in enumerate(parts, 1):
        z = os.path.join(TMP, '%s_part%02d.zip' % (name, k))
        with zipfile.ZipFile(z, 'w', allowZip64=True) as zf:
            for rel, sz, mt in grp:
                ct = zipfile.ZIP_STORED if os.path.splitext(rel)[1].lower() in STORE else zipfile.ZIP_DEFLATED
                zf.write(os.path.join(src, rel), rel, compress_type=ct)
        out.append({'name': os.path.basename(z), 'path': z, 'size': os.path.getsize(z), 'sha256': sha256(z), 'files': len(grp)})
        print('  打包 %s：%d 个文件，%.2f GB' % (out[-1]['name'], len(grp), out[-1]['size'] / 2**30), flush=True)
    man = {'version': ver, 'source': src, 'created': datetime.datetime.now().isoformat(timespec='seconds'),
           'files': [{'path': r, 'size': s, 'mtime': m} for r, s, m in files], 'links': links,
           'parts': [{k: v for k, v in p.items() if k != 'path'} for p in out]}
    mp = os.path.join(TMP, '%s_manifest.json' % name); json.dump(man, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out, mp, man

def verify(tag, expect):
    r = gh('api', 'repos/%s/releases/tags/%s' % (REPO, tag))
    assets = {a['name']: a for a in json.loads(r.stdout)['assets']}
    for name, (size, digest) in expect.items():
        a = assets.get(name)
        if not a or a['size'] != size or a.get('state') != 'uploaded': return '附件 %s 缺失或大小不符' % name
        if digest and a.get('digest') and a['digest'] != 'sha256:' + digest: return '附件 %s SHA256 不符' % name
    return None

def run(ver, keep=False, name=None, only=None):
    name = name or ((('media-' if only is not None else '') + ver)); t0 = time.time(); tag = 'archive-' + name; src = os.path.join(ROOT, ver)   # GitHub 会改掉附件里的中文名 → 附件和标签只用英文 name
    if not os.path.isdir(src): print(ver, '不存在，跳过'); return
    print('== %s' % ver, flush=True)
    parts, mp, man = pack(ver, name, only)
    if not man['files']: print('  没有要处理的文件，跳过', flush=True); os.remove(mp); return
    total = sum(p['size'] for p in parts)
    notes = ('旧版本归档：E:\\短剧修复\\%s（%d 个文件，%d 个硬链接，共 %.2f GB）。\n下载全部 %s_partNN.zip 解压到同一目录即可还原；硬链接关系见 %s_manifest.json。'
             % (ver, len(man['files']), len(man['links']), total / 2**30, name, name))
    if gh('release', 'view', tag, '--repo', REPO, check=False).returncode != 0:
        gh('release', 'create', tag, '--repo', REPO, '--title', '旧版本归档 %s' % ver, '--notes', notes, '--latest=false')
    for p in parts + [{'path': mp, 'name': os.path.basename(mp)}]:
        t1 = time.time(); gh('release', 'upload', tag, p['path'], '--repo', REPO, '--clobber', timeout=300 + os.path.getsize(p['path']) // (100 * 1024))   # 按最低 100 KB/s 估超时
        sz = os.path.getsize(p['path']); print('  上传 %s %.2f GB，%.1f 分钟（%.2f MB/s）' % (p['name'], sz / 2**30, (time.time() - t1) / 60, sz / 2**20 / max(1, time.time() - t1)), flush=True)
    expect = {p['name']: (p['size'], p['sha256']) for p in parts}; expect[os.path.basename(mp)] = (os.path.getsize(mp), sha256(mp))
    err = verify(tag, expect)
    shutil.copy(mp, os.path.join(REC, os.path.basename(mp)))
    sp = os.path.join(REC, '归档汇总.json'); S = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
    S[name] = {'release': 'https://github.com/%s/releases/tag/%s' % (REPO, tag), 'parts': [{k: v for k, v in p.items() if k != 'path'} for p in parts],
              'files': len(man['files']), 'links': len(man['links']), 'verified': err is None, 'error': err, 'local_deleted': False,
              'time': datetime.datetime.now().isoformat(timespec='seconds')}
    if err: print('  ⚠ 核对失败，本地保留：%s' % err, flush=True)
    elif not keep:
        if only is None:
            subprocess.run(['cmd', '/c', 'rd', '/s', '/q', src], check=False)   # rd 不跟随目录链接；前面已确认里面没有链接
            S[name]['local_deleted'] = not os.path.exists(src)
        else:   # 只删上传核对过的这些文件（含它们的硬链接名），其余（脚本、清单、被引用的缓存镜头）都留着
            for x in man['files'] + man['links']: os.remove(os.path.join(src, x['path']))
            for r, ds, fs in os.walk(src, topdown=False):
                if not ds and not fs and not os.listdir(r): os.rmdir(r)
            S[name]['local_deleted'] = 'only-listed'
        print('  核对通过，本地已删除：%s' % S[name]['local_deleted'], flush=True)
    json.dump(S, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for p in parts: os.remove(p['path'])
    os.remove(mp)
    print('  %s 完成，用时 %.0f 分钟' % (ver, (time.time() - t0) / 60), flush=True)

if __name__ == '__main__':
    keep = '--keep' in sys.argv; only = None
    if '--only' in sys.argv:   # --only 可删清单.json（后续修复依赖.py 生成）
        only = {os.path.normcase(x) for x in json.load(open(sys.argv[sys.argv.index('--only') + 1], encoding='utf-8'))['files']}
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] != '--only']
    for v in args:   # 参数可写「目录=英文名」，如 历史归档\\预演=history-preview
        d, _, n = v.partition('='); run(d, keep, n or None, only)
    print('ARCHIVE DONE', flush=True)
