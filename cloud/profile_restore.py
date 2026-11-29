# -*- coding: utf-8 -*-
"""侧脸帧还原原脸（11-29 用户：「脸部侧脸完全不对劲」「脸部出现严重意外」——换脸模型只擅长正脸，侧脸硬换会歪鼻子、五官错位）
对已换脸的镜头（<结果>/real/<id>.mp4，原片在 real/_pre_ff/<id>.mp4）逐帧在原片里检测人脸朝向（insightface 3D 关键点的 yaw），
|yaw| > 45° 的脸：把原片里这张脸的区域（外扩、羽化）贴回换脸后的画面。正脸保留换脸结果。
用法：python cloud/profile_restore.py <结果目录> [镜头id前缀 ...]  已处理的记在 real/_pre_ff/<id>.profile（重跑跳过）"""
import os, sys, glob, subprocess
import cv2, numpy as np
from insightface.app import FaceAnalysis
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import config
YAW = 45
app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'], allowed_modules=['detection', 'landmark_3d_68']); app.prepare(ctx_id=-1, det_size=(640, 640))

def run(real, tid):
    sw, org = os.path.join(real, tid + '.mp4'), os.path.join(real, '_pre_ff', tid + '.mp4'); mark = os.path.join(real, '_pre_ff', tid + '.profile')
    if not os.path.exists(org) or os.path.exists(mark): return None
    a, b = cv2.VideoCapture(org), cv2.VideoCapture(sw); fps = b.get(cv2.CAP_PROP_FPS) or 24
    w, h = int(b.get(3)), int(b.get(4)); tmp = sw + '.tmp.mp4'; n = fixed = 0
    ff = subprocess.Popen([config.FFMPEG, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (w, h), '-r', str(fps), '-i', '-',
                           '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    while True:
        ok1, x = a.read(); ok2, y = b.read()
        if not (ok1 and ok2): break
        n += 1; x = cv2.resize(x, (w, h)) if x.shape[:2] != (h, w) else x
        for f in app.get(x):
            if f.pose is None or abs(float(f.pose[1])) <= YAW or f.bbox[2] - f.bbox[0] < 30: continue
            x0, y0, x1, y1 = f.bbox; cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) * 0.75
            m = np.zeros((h, w), np.float32); cv2.ellipse(m, (int(cx), int(cy)), (int(r), int(r * 1.15)), 0, 0, 360, 1, -1)
            m = cv2.GaussianBlur(m, (0, 0), r * 0.15 + 1)[..., None]
            y = (y * (1 - m) + x * m).astype(np.uint8); fixed += 1
        ff.stdin.write(y.tobytes())
    ff.stdin.close(); ff.wait()
    if fixed: os.replace(tmp, sw)
    else: os.remove(tmp)
    open(mark, 'w').write(str(fixed)); return n, fixed

if __name__ == '__main__':
    real = os.path.abspath(os.path.join(sys.argv[1], 'real')); pre = sys.argv[2:]
    for p in sorted(glob.glob(os.path.join(real, '_pre_ff', 's*_*_*.mp4'))):
        tid = os.path.basename(p)[:-4]
        if '_' in tid[12:] or (pre and not any(tid.startswith(x) for x in pre)): continue
        r = run(real, tid)
        if r: print(tid, '%d 帧里 %d 张侧脸还原' % r, flush=True)
    print('PROFILE RESTORE DONE', flush=True)
