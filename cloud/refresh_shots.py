# -*- coding: utf-8 -*-
"""只替换结果目录里几个镜头的写实帧（11-29）：不重跑整套 make_final 的拆帧（mp4_frames 会清掉全部 postfix 备份、导致调色重复叠加）。
<新mp4目录>/<id>.mp4 → <结果>/real/<id>.mp4 和 real/<id>/frame_####.png（按 task.json 帧数补齐），并删掉这几个镜头的 _orig_post 备份。
用法：python cloud/refresh_shots.py <结果目录> <新mp4目录> id1 id2 ...   之后再跑正片合成（run_all.py --previs-only --real=...）"""
import os, sys, glob, json, shutil
import cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PACK = os.path.join(ROOT, 'dist', 'cloud_pack')
res, src, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
for tid in ids:
    s = os.path.join(src, tid + '.mp4'); d = os.path.join(res, 'real', tid)
    shutil.copy(s, os.path.join(res, 'real', tid + '.mp4'))
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    n = json.load(open(os.path.join(PACK, tid, 'task.json'), encoding='utf-8'))['n']; f0 = int(tid[-4:])
    c = cv2.VideoCapture(s); i = 0; last = None
    while i < n:
        ok, im = c.read()
        if not ok: break
        cv2.imwrite(os.path.join(d, 'frame_%04d.png' % (f0 + i)), im); last = im; i += 1
    while 0 < i < n: cv2.imwrite(os.path.join(d, 'frame_%04d.png' % (f0 + i)), last); i += 1
    print(tid, i, '帧')
