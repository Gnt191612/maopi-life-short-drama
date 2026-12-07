# -*- coding: utf-8 -*-
"""算出「后续修复还要用到」的本地文件（2026-12-07）。慢放逐帧修复是层层叠加的：
- 各版本 制作/合成_*/工作成片.txt 把成片拼成上百段「缓存镜头」，散在很多旧版本里；
- 核心库 V17/制作（base17、master17、versionreview…）又依赖 V16/制作（film.py、合成清单、连播脚本）、V12/合成（compose12、master12）；
- V28～V30 的脚本和清单里写死了大量 E:/短剧修复/… 和 D:/v11/… 的路径。
规则：
  保留 = 所有脚本/清单/表格（.py .ps1 .json .csv .txt .md .html 等小文件，一律不删）
       ∪ 最新几版（--latest 指定，默认 V28 V29 V30）合成清单里引用的全部文件
       ∪ 最新几版的脚本和清单里写到的文件，以及写到的目录下的全部文件
       ∪ 最新几版本身的全部文件
  可删 = 旧版本里其余的大媒体文件（视频、图片、帧序列、npz…）。删之前这些版本必须已整版上传 GitHub（归档到GitHub.py）。
用法：python 后续修复依赖.py [--latest V28 V29 V30] [--out 可删清单.json]"""
import os, re, sys, json
ROOT = r'E:\短剧修复'
SMALL = {'.py', '.ps1', '.json', '.csv', '.txt', '.md', '.html', '.htm', '.bat', '.cfg', '.ini', '.yaml', '.yml', '.srt', '.ass', '.log'}
a = sys.argv[1:]; # 默认：V28 及以后的版本都算「最新」，全部保留（新建的版本自动受保护）
latest = a[a.index('--latest') + 1:] if '--latest' in a else sorted(v for v in os.listdir(ROOT) if re.fullmatch(r'V\d\d', v) and int(v[1:]) >= 28)
latest = [x for x in latest if not x.startswith('--')]
out = a[a.index('--out') + 1] if '--out' in a else os.path.join(ROOT, '工具', '可删清单.json')
norm = lambda p: os.path.normcase(os.path.normpath(p.replace('/', '\\')))
keep_files, keep_dirs = set(), set()
pat = re.compile(r"[A-Za-z]:[\\/]+[^\"'\n\r,;|*?<>]+")
for v in latest:
    for r, ds, fs in os.walk(os.path.join(ROOT, v)):
        for f in fs:
            p = os.path.join(r, f); keep_files.add(norm(p))
            if os.path.splitext(f)[1].lower() in SMALL and os.path.getsize(p) < 20 << 20:
                txt = open(p, encoding='utf-8', errors='ignore').read()
                for m in pat.findall(txt):
                    m = m.strip().rstrip(').]}')
                    for cand in (m, m.split("' ")[0]):
                        q = norm(cand)
                        if os.path.isfile(q): keep_files.add(q)
                        elif os.path.isdir(q): keep_dirs.add(q)
# 核心库依赖链（相对路径 import，不出现在绝对路径里）
for d in (r'V17\制作', r'V16\制作', r'V12\合成', r'V12\GitHub发布', r'V29\制作\核查'): keep_dirs.add(norm(os.path.join(ROOT, d)))
# 依赖追踪.py 从核心库出发静态追踪到的 E/'…' 相对引用（film.py 导入时就要找 V15 成片之类）
tp = os.path.join(ROOT, '工具', '依赖追踪结果.json')
if os.path.exists(tp):
    for x in json.load(open(tp, encoding='utf-8'))['被引用']:
        (keep_dirs if os.path.isdir(x) else keep_files).add(norm(x))
# 记录依赖运行.py 实际运行时打开过的文件
rp = os.path.join(ROOT, '工具', '运行依赖记录.json')
if os.path.exists(rp):
    for lst in json.load(open(rp, encoding='utf-8')).values(): keep_files.update(norm(x) for x in lst)
# 项目根目录、版本根目录只是脚本里拼路径的前缀（root=Path('E:/短剧修复')），不算「整个目录都要用」
keep_dirs = {d for d in keep_dirs if d != norm(ROOT) and not re.fullmatch(re.escape(norm(ROOT)) + r'\\v\d\d', d)}
dirs = sorted(keep_dirs, key=len)
def kept(p):
    q = norm(p)
    return q in keep_files or any(q.startswith(d + os.sep) for d in dirs)
cands, total, kept_big = [], 0, 0
for v in sorted(os.listdir(ROOT)):
    if not re.fullmatch(r'V\d\d', v) or v in latest: continue
    for r, ds, fs in os.walk(os.path.join(ROOT, v)):
        for f in fs:
            p = os.path.join(r, f); ext = os.path.splitext(f)[1].lower(); st = os.stat(p)
            if ext in SMALL: continue
            if kept(p): kept_big += st.st_size; continue
            cands.append({'path': p, 'size': st.st_size, 'ino': st.st_ino})
# 硬链接：同一份数据的所有名字都可删才真正省空间；有一个名字要保留，就全部保留
by_ino = {}
for c in cands: by_ino.setdefault(c['ino'], []).append(c)
final = []
for ino, grp in by_ino.items():
    links = os.stat(grp[0]['path']).st_nlink
    if len(grp) == links: final += grp; total += grp[0]['size']
json.dump({'latest': latest, 'keep_dirs': dirs, 'files': [c['path'] for c in final], 'bytes': total}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
per = {}
for c in final: v = c['path'][len(ROOT) + 1:].split('\\')[0]; per[v] = per.get(v, 0) + c['size'] / max(1, os.stat(c['path']).st_nlink)
print('保留的引用目录 %d 个；旧版本里被引用而保留的大文件 %.2f GB' % (len(dirs), kept_big / 2**30))
print('可删 %d 个文件，实际可释放 %.2f GB → %s' % (len(final), total / 2**30, out))
for v, s in sorted(per.items()): print('  %s %.2f GB' % (v, s / 2**30))
