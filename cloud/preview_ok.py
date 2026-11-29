# -*- coding: utf-8 -*-
"""把审过合格的镜头按剧情顺序接成一个低清预览（11-28 用户：「本地你认为合格不需要重拍的片段让我看看效果」）
左上角标镜头号。是生成原片（还没做统一五官、贴字、调色和配音），只看画面效果。
用法：python cloud/preview_ok.py <取回目录> <已审清单.txt> <输出.mp4>"""
import os, sys, glob, subprocess
import cv2
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
src, okf, out = sys.argv[1:4]
OK = set(open(okf, encoding='utf-8').read().split())
clips = [p for p in sorted(glob.glob(os.path.join(src, 's*_*_*.mp4'))) if os.path.basename(p)[:-4] in OK]
W, H = 768, 432
ff = subprocess.Popen([config.FFMPEG, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', '24', '-i', '-',
                       '-c:v', 'libx264', '-crf', '26', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
n = 0
for p in clips:
    tid = os.path.basename(p)[:-4]; cap = cv2.VideoCapture(p)
    while True:
        ok, f = cap.read()
        if not ok: break
        f = cv2.resize(f, (W, H)); cv2.rectangle(f, (0, 0), (150, 24), (0, 0, 0), -1)
        cv2.putText(f, tid, (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 230, 255), 1, cv2.LINE_AA)
        ff.stdin.write(f.tobytes()); n += 1
ff.stdin.close(); ff.wait()
print('预览 %d 个镜头，%d 帧（%.1f 分钟）→ %s' % (len(clips), n, n / 24 / 60, out))
