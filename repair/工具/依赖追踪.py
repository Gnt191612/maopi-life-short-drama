# -*- coding: utf-8 -*-
"""从修复核心库出发，静态追踪 E/'…'、root/'…'、project/'…' 这类相对路径引用（2026-12-07：film.py 导入时就要找 V15 成片，
只搜绝对路径会漏掉）。输出被引用的文件/目录，追加到 后续修复依赖.py 的保留集合（写进 依赖追踪结果.json）。
用法：python 依赖追踪.py"""
import os, re, json
ROOT = r'E:\短剧修复'
START = [r'V17\制作', r'V16\制作', r'V12\合成', r'V29\制作', r'V30\制作', r'V31\制作', r'试看片\前一分钟试修\审片']
pat = re.compile(r"""\b(?:E|root|project|ROOT_E)\s*/\s*['"]([^'"]+)['"]((?:\s*/\s*['"][^'"]+['"])*)""")
seen_dirs, found, queue = set(), set(), [os.path.join(ROOT, d) for d in START]
while queue:
    d = queue.pop()
    if d in seen_dirs or not os.path.isdir(d): continue
    seen_dirs.add(d)
    for f in os.listdir(d):
        if not f.endswith(('.py', '.ps1')): continue
        txt = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
        for m in pat.finditer(txt):
            parts = [m.group(1)] + re.findall(r"""['"]([^'"]+)['"]""", m.group(2) or '')
            rel = '\\'.join(p.strip('/\\') for p in parts).replace('/', '\\')
            full = os.path.join(ROOT, rel)
            if '*' in rel or '{' in rel: full = os.path.dirname(full)   # glob 模式：保留所在目录
            if os.path.isdir(full):
                found.add(full)
                if any(full.lower().endswith(x) for x in ('\\制作', '\\合成', '\\审片', '\\审片制作')): queue.append(full)
            elif os.path.isfile(full): found.add(full)
            elif os.path.isdir(os.path.dirname(full)): found.add(os.path.dirname(full))
res = sorted(found)
json.dump({'起点': START, '追踪过的代码目录': sorted(seen_dirs), '被引用': res}, open(os.path.join(ROOT, '工具', '依赖追踪结果.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in res: print(r.replace(ROOT + '\\', ''))
