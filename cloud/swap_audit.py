# -*- coding: utf-8 -*-
"""换脸验收（11-29 用户：「这种换完认不出来是林晓的就不要算换脸成功了吧」——0411 第 36 帧相似度 0.58，按 0.4 算「换上了」，肉眼完全认不出）。
对换过脸的镜头（real/_pre_ff/<id>.mp4 存在）每 6 帧抽一帧，检测宽度 ≥60px 的脸，和本镜出场角色的标准脸比，取最像的角色。
合格：露脸样本里 ≥80% 相似度 ≥0.65。0.65～0.72 之间的进「人工复核」。脸太小/全是背影的镜头标「无可验」。
输出 build/review/swap_audit/报告.md + 每个不合格/待复核镜头的人脸拼图（每张脸标相似度），以及 swap_audit.json（gemini 清单用）。
用法：python cloud/swap_audit.py [结果目录] [镜头id前缀 ...]"""
import os, sys, glob, json
import cv2, numpy as np
from insightface.app import FaceAnalysis
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'cloud_out', 'final_fun'); pre = sys.argv[2:]
real = os.path.join(res, 'real'); OUT = os.path.join(ROOT, 'build', 'review', 'swap_audit'); os.makedirs(OUT, exist_ok=True)
GOOD, SURE, MINW = 0.65, 0.72, 60
app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'], allowed_modules=['detection', 'recognition', 'landmark_3d_68']); app.prepare(ctx_id=-1, det_size=(640, 640))
REF = {}
for p in glob.glob(os.path.join(ROOT, 'dist', 'cloud_pack', 'refs', 'canon_*.jpg')):
    k = os.path.basename(p)[6:-4]; im = cv2.imread(p); h, w = im.shape[:2]
    fs = app.get(cv2.copyMakeBorder(im, h // 2, h // 2, w // 2, w // 2, cv2.BORDER_CONSTANT, value=(128, 128, 128)))   # 脸占满画面的定妆照（陈瑶、同学甲）不补边检测不到（11-29：审查漏了陈瑶，把他的脸全算成林晓）
    if fs: REF[k] = max(fs, key=lambda f: f.bbox[2] - f.bbox[0]).normed_embedding
rows = []; js_p = os.path.join(OUT, 'swap_audit.json'); js = json.load(open(js_p, encoding='utf-8')) if os.path.exists(js_p) else {}
for b in sorted(glob.glob(os.path.join(real, '_pre_ff', 's??_??_????.mp4'))):
    tid = os.path.basename(b)[:-4]
    if pre and not any(tid.startswith(x) for x in pre): continue
    tj = os.path.join(ROOT, 'dist', 'cloud_pack', tid, 'task.json')
    chars = [c for c in (json.load(open(tj, encoding='utf-8')).get('characters') or []) if c in REF] if os.path.exists(tj) else []
    if not chars: continue
    c = cv2.VideoCapture(os.path.join(real, tid + '.mp4')); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); S = []; crops = []; wrong = 0
    co = cv2.VideoCapture(b) if len(chars) > 1 else None   # 多人镜头：和换脸前原片同位置的脸对照，查「换错人」（11-29 s02_01_1021 林晓的脸贴到陈瑶身上）
    for i in range(0, n, 6):
        c.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = c.read()
        if not ok: continue
        orig = []
        if co is not None:
            co.set(cv2.CAP_PROP_POS_FRAMES, i); ok2, fo = co.read()
            if ok2:
                for y in app.get(fo):
                    sc = sorted(((float(np.dot(y.normed_embedding, REF[k])), k) for k in chars), reverse=True)
                    if sc[0][0] - sc[1][0] > 0.08: orig.append(((y.bbox[0] + y.bbox[2]) / 2, (y.bbox[1] + y.bbox[3]) / 2, sc[0][1]))   # 原片上能明确分出是谁的脸
        labels = []
        # 每帧只看最大的 N 张脸（N=本镜主角数）：背景虚化的路人脸不算（11-29 s05_01_0068 误判）；侧脸（|yaw|>45）之后由 profile_restore 还原原脸，不计入
        for x in sorted(app.get(f), key=lambda x: -(x.bbox[2] - x.bbox[0]))[:len(chars)]:
            w = x.bbox[2] - x.bbox[0]
            if w < MINW or (x.pose is not None and abs(float(x.pose[1])) > 45): continue
            k, s = max(((k, float(np.dot(x.normed_embedding, REF[k]))) for k in chars), key=lambda t: t[1]); S.append(s)
            cx, cy = (x.bbox[0] + x.bbox[2]) / 2, (x.bbox[1] + x.bbox[3]) / 2
            near = [o for o in orig if abs(o[0] - cx) < w * 0.5 and abs(o[1] - cy) < w * 0.5]
            if s >= 0.5 and ((near and near[0][2] != k) or k in labels): wrong += 1   # 原片是 A、换完明显像 B（≥0.5）；或同一帧两张脸都明显像同一个人。<0.5 的多是脸框和旁边的人重叠（1021 林晓贴着陈瑶说悄悄话）
            if s >= 0.5: labels.append(k)
            x0, y0, x1, y1 = [int(v) for v in x.bbox]; m = int(w * 0.25)
            cr = f[max(0, y0 - m):y1 + m, max(0, x0 - m):x1 + m]
            if cr.size: crops.append((cv2.resize(cr, (120, 140)), '%d %s %.2f' % (i, k, s), s))
    S = np.array(S)
    if len(S) < 3: verdict = '无可验（露脸样本 %d）' % len(S)
    else:
        ok_r = float((S >= GOOD).mean()); verdict = '合格' if ok_r >= 0.8 and float(np.median(S)) >= SURE else ('待人工复核' if ok_r >= 0.8 else '不合格')
    if wrong >= 2: verdict = '换错人（%d 处）' % wrong
    rows.append((tid, len(S), float(S.mean()) if len(S) else 0, float((S >= GOOD).mean()) if len(S) else 0, verdict))
    js[tid] = dict(samples=len(S), mean=round(rows[-1][2], 3), ok_ratio=round(rows[-1][3], 3), verdict=verdict)
    if crops and verdict != '合格':
        tiles = []
        for im, lab, s in crops[:40]:
            im = im.copy(); cv2.rectangle(im, (0, 0), (120, 18), (0, 0, 0), -1)
            cv2.putText(im, lab, (2, 13), 0, 0.38, (0, 255, 0) if s >= SURE else ((0, 255, 255) if s >= GOOD else (0, 0, 255)), 1); tiles.append(im)
        while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
        cv2.imencode('.jpg', np.vstack([np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]))[1].tofile(os.path.join(OUT, '%s_%s.jpg' % (verdict[:3], tid)))
    print(tid, rows[-1][1:], flush=True)
json.dump(js, open(js_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
L = ['# 换脸验收报告', '', '标准：露脸（≥%dpx）样本中 ≥80%% 相似度 ≥%.2f 且中位数 ≥%.2f 为合格；≥80%% 达标但中位数 <%.2f 为待人工复核。' % (MINW, GOOD, SURE, SURE), '',
     '| 镜头 | 露脸样本 | 平均相似度 | 达标比例 | 结论 |', '|---|---|---|---|---|']
L += ['| %s | %d | %.2f | %.0f%% | %s |' % (r[0], r[1], r[2], r[3] * 100, r[4]) for r in sorted(js.items() and [(k, v['samples'], v['mean'], v['ok_ratio'], v['verdict']) for k, v in js.items()], key=lambda r: (r[4] == '合格', r[2]))]
open(os.path.join(OUT, '报告.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
from collections import Counter; print('结论统计：', dict(Counter(v['verdict'][:3] for v in js.values())))
