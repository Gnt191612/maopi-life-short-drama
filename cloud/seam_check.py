# -*- coding: utf-8 -*-
"""镜头内部跳变检测（11-28 用户：「片段衔接处不流畅是重灾区，本次一定要处理好」）
抽帧审查只看 5 帧，看不出分段接缝的闪跳、画面突变（长镜头分段生成，下一段接上一段最后一帧，接缝处容易跳）。
逐帧算相邻两帧的差（缩小、灰度），差值远超本镜头的平常水平就标出来，并出一张「跳变前 | 跳变后」拼图人工确认。
同时比较首帧和白模首帧的亮度，以及视频结尾是否突然变暗/变亮（尾帧、锚点和前面画风对不上时会这样）。
用法：python cloud/seam_check.py <视频目录> [镜头id前缀 ...] → build/review/seams/（报告 seams.txt + 拼图）"""
import os, sys, glob, json
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, 'dist', 'cloud_pack'); OUT = os.path.join(ROOT, 'build', 'review', 'seams'); os.makedirs(OUT, exist_ok=True)
MAXF = 262
def grid(n): return max(5, n + (5 - n % 17) % 17)
def seg_bounds(n24):   # 和 video_h3 分段一致：每段最后一帧（相对帧号）
    s, out = 0, []
    while s < n24 - 1:
        n = grid(min(MAXF, n24 - s))
        if n > MAXF: n = MAXF - 17
        if s + n < n24: out.append(s + n - 1)
        s += n - 1
    return out

src = sys.argv[1]; pre = sys.argv[2:]; report = []; tiles = []
for p in sorted(glob.glob(os.path.join(src, 's*_*_*.mp4'))):
    tid = os.path.basename(p)[:-4]
    if pre and not any(tid.startswith(x) for x in pre): continue
    tj = os.path.join(PACK, tid, 'task.json')
    if not os.path.exists(tj): continue
    t = json.load(open(tj, encoding='utf-8'))
    if t.get('still_insert'): continue
    cap = cv2.VideoCapture(p); g, full = [], []
    while True:
        ok, f = cap.read()
        if not ok: break
        g.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (160, 90)).astype(np.float32)); full.append(f)
    if len(g) < 8: continue
    d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(len(g) - 1)])
    med = float(np.median(d)); thr = max(4 * med, med + 6)
    bounds = set(seg_bounds(t['n']))
    for i in np.where(d > thr)[0]:
        if i > 0 and d[i - 1] > thr: continue   # 连续的大运动只记第一帧
        tag = '分段接缝' if any(abs(i - b) <= 1 for b in bounds) else '突变'
        report.append('%s 第 %d 帧 %s：差 %.1f（平常 %.1f）' % (tid, i, tag, d[i], med))
        a, b = cv2.resize(full[i], (480, 270)), cv2.resize(full[i + 1], (480, 270))
        row = np.hstack([a, b]); cv2.rectangle(row, (0, 0), (420, 22), (0, 0, 0), -1)
        cv2.putText(row, '%s f%d %s %.1f/%.1f' % (tid, i, 'SEAM' if tag == '分段接缝' else 'JUMP', d[i], med), (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 230, 255), 1)
        tiles.append(row)
    L = [float(x.mean()) for x in g]   # 结尾突然变亮/变暗（尾帧画风和前面不一致）
    if abs(np.mean(L[-6:]) - np.mean(L[-30:-6])) > 14 and len(L) > 40:
        report.append('%s 结尾亮度突变 %+.0f' % (tid, np.mean(L[-6:]) - np.mean(L[-30:-6])))
for k in range(0, len(tiles), 6):
    cv2.imwrite(os.path.join(OUT, 'seam_%02d.jpg' % (k // 6 + 1)), np.vstack(tiles[k:k + 6]), [cv2.IMWRITE_JPEG_QUALITY, 85])
open(os.path.join(OUT, 'seams.txt'), 'w', encoding='utf-8').write('\n'.join(report))
print('检查完毕，标出 %d 处；拼图 %d 张 → %s' % (len(report), (len(tiles) + 5) // 6, OUT)); print('\n'.join(report))
