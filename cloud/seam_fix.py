# -*- coding: utf-8 -*-
"""镜头内部跳变的后期修复（11-28 用户：「片段衔接处不流畅是重灾区，本次一定要处理好」；检测见 seam_check.py）
对 <结果>/real/<id>/frame_####.png 原地修改，make_final 在拆帧后、postfix_apply 之前调用（postfix 的备份里就是修好的帧）：
 1. 开头闪一下：H3 首帧模式第 0 帧是首帧原图，第 1 帧起是模型自己画的，常常跳一下 → 用后一帧盖掉（最多前 2 帧）
 2. 结尾亮度突变：被写实尾帧拉过去时亮度跟着变 → 最后 30 帧按 Lab 亮度渐变过去
 3. seam_fix.json 里人工确认过的小幅跳切 → 跳点前后 6 帧叠化（构图差不多时看起来是平滑过渡）
用法：python cloud/seam_fix.py <结果目录>/real [镜头id ...]   给了镜头 id 就只处理这些（刷新过帧的镜头；没刷新的再跑会叠加叠化，11-29）"""
import os, sys, glob, json
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); real = sys.argv[1]; ONLY = set(sys.argv[2:])
CFG = json.load(open(os.path.join(HERE, 'seam_fix.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, 'seam_fix.json')) else {}
small = lambda im: cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (160, 90)).astype(np.float32)
done = []
for d in sorted(glob.glob(os.path.join(real, 's*_*_*'))):
    fs = sorted(glob.glob(os.path.join(d, 'frame_*.png'))); tid = os.path.basename(d)
    if not os.path.isdir(d) or len(fs) < 12 or (ONLY and tid not in ONLY): continue
    ims = {}; get = lambda i: ims.setdefault(i, cv2.imread(fs[i]))
    g = [small(get(i)) for i in range(min(len(fs), 24))]
    dd = [float(np.abs(g[i + 1] - g[i]).mean()) for i in range(len(g) - 1)]; med = float(np.median(dd[2:])); thr = max(4 * med, med + 6)
    # 1 开头
    k = 0
    while k < 2 and dd[k] > thr: k += 1
    if k:
        for i in range(k): cv2.imwrite(fs[i], get(k))
        done.append('%s 开头 %d 帧' % (tid, k))
    # 2 结尾亮度
    n = len(fs); L = [float(cv2.cvtColor(cv2.imread(fs[i]), cv2.COLOR_BGR2LAB)[..., 0].mean()) for i in range(max(0, n - 36), n)]
    if len(L) >= 36:
        delta = np.mean(L[-6:]) - np.mean(L[:24])
        gb = os.path.join(os.path.dirname(HERE), 'dist', 'cloud_pack', tid, 'beauty.mp4')   # 白模同一段也变亮/变暗的部分是剧情要的（开门、转向窗户），不修
        if os.path.exists(gb):
            c = cv2.VideoCapture(gb); m = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); GL = []
            for i in range(max(0, min(m, n) - 36), min(m, n)):
                c.set(cv2.CAP_PROP_POS_FRAMES, i); ok, im = c.read()
                if ok: GL.append(float(cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0].mean()))
            if len(GL) >= 36: delta -= np.mean(GL[-6:]) - np.mean(GL[:24])
        if abs(delta) > 14:   # 0～255 刻度，和 seam_check 的报警线一致
            for j, i in enumerate(range(n - 30, n)):
                w = min(1.0, j / 23.0); im = cv2.imread(fs[i]); lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
                lab[..., 0] = np.clip(lab[..., 0] - delta * w, 0, 255); cv2.imwrite(fs[i], cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR))
            done.append('%s 结尾亮度 %+.0f' % (tid, delta))
    # 3 叠化
    for i in CFG.get(tid, []):   # i = 跳变前最后一帧（seam_check 报的帧号）
        src = {t: cv2.imread(fs[t]).astype(np.float32) for t in range(max(0, i - 3), min(n, i + 5))}
        for o in range(-2, 4):
            t = i + o
            if t not in src: continue
            w = (o + 2.5) / 6.0; A = src[min(t, i)]; B = src[max(t, i + 1)]
            cv2.imwrite(fs[t], (A * (1 - w) + B * w).astype(np.uint8))
        done.append('%s 第 %d 帧叠化' % (tid, i))
print('跳变修复 %d 处：%s' % (len(done), '；'.join(done)))
