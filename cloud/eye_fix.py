# -*- coding: utf-8 -*-
"""眼白发红过头的后期修正（11-29 成片自审：s08_01_1997 描述「eyes slowly turning red」，整个眼白被画成鲜红色，像特效不像哭）。
每帧用人脸关键点找两只眼睛，只在眼睛周围一小圈里，把饱和度高的红色降到淡粉（保留一点泛红的感觉）。
同时改 frame_*.png 和 postfix 的备份 _orig_post（之后重跑调色不会丢掉修正）。
用法：python cloud/eye_fix.py <结果目录>/real id1 id2 ...（默认 postfix_text.json 的 eye_desat）"""
import os, sys, glob, json
import cv2, numpy as np
from insightface.app import FaceAnalysis
HERE = os.path.dirname(os.path.abspath(__file__)); real = sys.argv[1]
ids = sys.argv[2:] or json.load(open(os.path.join(HERE, 'postfix_text.json'), encoding='utf-8')).get('eye_desat', [])
app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'], allowed_modules=['detection']); app.prepare(ctx_id=-1, det_size=(640, 640))

def fix(im, kps_list):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32); h, w = im.shape[:2]; m = np.zeros((h, w), np.float32)
    for kps, fw in kps_list:
        for (x, y) in kps[:2]: cv2.ellipse(m, (int(x), int(y)), (int(fw * 0.085), int(fw * 0.04)), 0, 0, 360, 1, -1)   # 只盖眼睛本身（第一版圈太大、还提亮，眼皮一圈发白）
    m = cv2.GaussianBlur(m, (0, 0), 1.5)
    red = (((hsv[..., 0] < 12) | (hsv[..., 0] > 168)) & (hsv[..., 1] > 110)).astype(np.float32)
    k = m * cv2.GaussianBlur(red, (0, 0), 1.0)
    hsv[..., 1] = hsv[..., 1] * (1 - 0.6 * k)                        # 鲜红 → 淡红，不提亮
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

for tid in ids:
    fs = sorted(glob.glob(os.path.join(real, tid, 'frame_*.png'))); last = []
    for i, f in enumerate(fs):
        im = cv2.imread(f); faces = app.get(im)
        if faces: last = [(fc.kps, fc.bbox[2] - fc.bbox[0]) for fc in faces if fc.bbox[2] - fc.bbox[0] > 60] or last
        if not last: continue
        cv2.imwrite(f, fix(im, last))   # 在 postfix_apply 之后跑，只改最终帧（make_final 里每次都会重跑）
    print(tid, '眼睛修正', len(fs), '帧')
