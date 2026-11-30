# -*- coding: utf-8 -*-
"""给 Gemini 任务清单生成自动数据 cloud/gemini_shots_auto.json（11-30）：每镜帧数、成片时间、出场角色、台词（镜头内帧号）、前后镜头、白模首尾帧左右站位。
镜头列表取 gemini_tasks.json 的 shots + conditional + 命令行额外给的 id。
用法：python cloud/gemini_auto.py [镜头id ...]"""
import os, sys, json, glob, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'story'))
from lines import LINES
J = lambda *p: os.path.join(ROOT, *p)
L = {a: (b, c, d) for a, b, c, d in LINES}
T = json.load(open(J('cloud', 'gemini_tasks.json'), encoding='utf-8'))
ids = list(dict.fromkeys([s['id'] for s in T['shots']] + [c['id'] for c in T.get('conditional', [])] + sys.argv[1:]))
# 站位：复用 face_fusion.heads_at（只取它和依赖，不启动换脸模型）
src = open(J('cloud', 'face_fusion.py'), encoding='utf-8').read().split('def plan(')[0]
ns = {'__file__': J('cloud', 'face_fusion.py'), '__name__': 'ff_heads'}
exec(compile(re.sub(r'^app = FaceAnalysis\(.*$', 'app = None', src, flags=re.M), 'face_fusion', 'exec'), ns)
t = 0; scene0 = {}; TL = {}
for p in sorted(glob.glob(J('build', 'shots', 's*_timeline.json'))):
    sc = os.path.basename(p)[:6]; tl = json.load(open(p, encoding='utf-8')); scene0[sc] = t; TL[sc] = tl; t += max(s['f1'] for s in tl) / 24
packs = sorted(os.path.basename(d) for d in glob.glob(J('dist', 'cloud_pack', 's*_*_*')) if os.path.exists(os.path.join(d, 'task.json')))
out = {}
for i in ids:
    tk = json.load(open(J('dist', 'cloud_pack', i, 'task.json'), encoding='utf-8')); f0, f1 = tk['frames']; sc = i[:6]
    cues = [[fr - f0, cid] + list(L.get(cid, ('?', '?', '?'))) for s in TL[sc] for fr, cid in s['audio'] if f0 <= fr <= f1]
    order = lambda fr: [c for c, (x, y) in sorted(ns['heads_at'](tk, fr).items(), key=lambda kv: kv[1][0])]
    k = packs.index(i); m, s_ = divmod(scene0[sc] + (f0 - 1) / 24, 60)
    out[i] = dict(n=tk['n'], sec=round(tk['n'] / 24, 2), t='%d:%04.1f' % (m, s_), chars=tk.get('characters'), move=tk.get('move'), cam=tk.get('cam_motion'),
                  end=os.path.exists(J('dist', 'cloud_pack', i, 'end.png')), cues=cues, prompt=tk.get('prompt'),
                  prev=packs[k - 1] if k else None, next=packs[k + 1] if k + 1 < len(packs) else None,
                  order_first=order(f0), order_end=order(f1))
json.dump(out, open(J('cloud', 'gemini_shots_auto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('%d 镜' % len(out))
for i in sys.argv[1:]:
    v = out[i]; print(i, v['t'], v['n'], v['chars'], v['move'], v['cam'], '左→右 首:', v['order_first'], '尾:', v['order_end'], [c[1] for c in v['cues']], '\n   ', (v['prompt'] or '')[:300])
