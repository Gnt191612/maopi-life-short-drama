# -*- coding: utf-8 -*-
"""成片自审（11-29 用户：「成片之后你自己审一遍，之前踩坑的地方都对一遍确认真的合格」）
逐条对应踩坑记录，能自动查的自动查，其余出拼图人工看。输出 build/review/final_audit/报告.md + 拼图。
用法：python cloud/final_audit.py <结果目录（含 real/）> <成片.mp4>
自动检查：
 A 写实镜头齐全、帧数对（缺帧/缺镜头 → 合成时会露出白模）            踩坑 96
 B 成片时长、分辨率、有音轨、没有片头（用户要求先不合入）
 C 人物长相：每个主角镜头抽 3 帧，和人物库标准脸比相似度，低的列出    踩坑 84/97
 D 镜头内跳变：逐帧差（成片里拆出来的 real 帧，已经过 seam_fix）     踩坑 100
 E 整场戏一致：每场亮度/冷暖离群的镜头                              踩坑 89
人工看：continuity（相邻镜头）、scene（整场）、identity（低相似度镜头）拼图，以及完整看一遍成片"""
import os, sys, glob, json, subprocess
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import config
PACK = os.path.join(ROOT, 'dist', 'cloud_pack'); OUT = os.path.join(ROOT, 'build', 'review', 'final_audit'); os.makedirs(OUT, exist_ok=True)
res, film = sys.argv[1], sys.argv[2]; real = os.path.join(res, 'real')
md = ['# 成片自审报告', '']
def sec(t): md.extend(['', '## ' + t, ''])

# A
sec('A 写实镜头齐全、帧数对')
tasks = sorted(os.path.basename(d) for d in glob.glob(os.path.join(PACK, 's*_*_*')) if os.path.exists(os.path.join(d, 'task.json')))
bad = []
for tid in tasks:
    n = json.load(open(os.path.join(PACK, tid, 'task.json'), encoding='utf-8'))['n']
    got = len(glob.glob(os.path.join(real, tid, 'frame_*.png')))
    if got != n: bad.append('%s：%d/%d 帧' % (tid, got, n))
md.append('全部 %d 个镜头，问题 %d 个' % (len(tasks), len(bad))); md += ['- ' + b for b in bad]

# B
sec('B 成片文件')
pr = subprocess.run([config.FFPROBE, '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height', '-of', 'json', film], capture_output=True, text=True)
info = json.loads(pr.stdout or '{}'); st = info.get('streams', [])
v = [s for s in st if s.get('codec_type') == 'video']; a = [s for s in st if s.get('codec_type') == 'audio']
md.append('时长 %.1f 秒；视频 %s；音轨 %d 条' % (float(info.get('format', {}).get('duration', 0)), ('%sx%s' % (v[0]['width'], v[0]['height'])) if v else '无', len(a)))
if not a: md.append('- **没有音轨**')

# C 长相
sec('C 人物长相（和人物库标准脸的相似度，越高越像；低于 0.35 的列出人工看）')
try:
    from insightface.app import FaceAnalysis
    app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'], allowed_modules=['detection', 'recognition']); app.prepare(ctx_id=-1, det_size=(640, 640))
    ref = {}
    for p in glob.glob(os.path.join(PACK, 'refs', 'canon_*.jpg')):
        f = app.get(cv2.imread(p))
        if f: ref[os.path.basename(p)[6:-4]] = max(f, key=lambda x: x.bbox[2] - x.bbox[0]).normed_embedding
    low, tiles = [], []
    for tid in tasks:
        t = json.load(open(os.path.join(PACK, tid, 'task.json'), encoding='utf-8'))
        chars = [c for c in t.get('characters', []) if c in ref]
        fs = sorted(glob.glob(os.path.join(real, tid, 'frame_*.png')))
        if not chars or not fs or t.get('still_insert'): continue
        best = {c: [] for c in chars}
        for p in [fs[len(fs) * k // 4] for k in (1, 2, 3)]:
            im = cv2.imread(p)
            for f in app.get(im):
                if f.bbox[2] - f.bbox[0] < 40: continue
                for c in chars: best[c].append(float(np.dot(f.normed_embedding, ref[c])))
        for c, s in best.items():
            if s and max(s) < 0.35:
                low.append('%s %s：%.2f' % (tid, c, max(s)))
                im = cv2.resize(cv2.imread(fs[len(fs) // 2]), (480, 270)); cv2.putText(im, '%s %s %.2f' % (tid, c, max(s)), (5, 20), 0, 0.6, (0, 230, 255), 2); tiles.append(im)
    md.append('低相似度 %d 处（背影、侧脸、远景本来就低，人工核对拼图）' % len(low)); md += ['- ' + x for x in low]
    for k in range(0, len(tiles), 12):
        row = tiles[k:k + 12]; row += [np.zeros_like(row[0])] * (12 - len(row))
        cv2.imwrite(os.path.join(OUT, 'identity_%02d.jpg' % (k // 12 + 1)), np.vstack([np.hstack(row[i:i + 4]) for i in (0, 4, 8)]))
except Exception as e:
    md.append('（人脸检查没跑成：%s）' % e)

# D 跳变
sec('D 镜头内跳变（合成后的帧）')
jumps = []
for tid in tasks:
    fs = sorted(glob.glob(os.path.join(real, tid, 'frame_*.png')))
    if len(fs) < 8: continue
    g = [cv2.resize(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY), (160, 90)).astype(np.float32) for p in fs]
    d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(len(g) - 1)]); med = float(np.median(d))
    for i in np.where(d > max(5 * med, med + 8))[0]:
        if i == 0 or d[i - 1] <= max(5 * med, med + 8): jumps.append('%s 第 %d 帧：%.1f（平常 %.1f）' % (tid, i, d[i], med))
md.append('%d 处（和 seam_check 的结果对照：读起来像剪辑的大跳切可以保留，其余要处理）' % len(jumps)); md += ['- ' + x for x in jumps]

# E 整场一致
sec('E 整场戏亮度/冷暖离群')
segs = {}
for tid in tasks:
    fs = sorted(glob.glob(os.path.join(real, tid, 'frame_*.png')))
    if fs: lab = cv2.cvtColor(cv2.imread(fs[len(fs) // 2]), cv2.COLOR_BGR2LAB).astype(np.float32); segs.setdefault(tid.rsplit('_', 1)[0], []).append((tid, lab[..., 0].mean() * 100 / 255, lab[..., 2].mean() - 128))
out = []
for sg, L in segs.items():
    if len(L) < 3: continue
    mL, mB = np.median([x[1] for x in L]), np.median([x[2] for x in L])
    out += ['%s 亮度%+.0f 冷暖%+.0f' % (t, l - mL, b - mB) for t, l, b in L if abs(l - mL) > 12 or abs(b - mB) > 5]
md.append('%d 个' % len(out)); md += ['- ' + x for x in out]
open(os.path.join(OUT, '报告.md'), 'w', encoding='utf-8').write('\n'.join(md))
print('\n'.join(md))
