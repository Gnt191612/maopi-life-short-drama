# V29 身份问题镜头证据图：把达标率<0.5 的镜头各取 3 帧脸部放大，带镜号/识别角色/相似度标注。
# 只读 V28 成片，输出 V29/制作/诊断/身份问题镜头证据.jpg
from pathlib import Path
import json, subprocess
import numpy as np
import cv2 as cv

E = Path('E:/短剧修复'); W = E / 'V29/制作'
FILM = next((E / 'V28/成片').glob('*V28.mp4'))
FF = Path('D:/v11/.tools/ffmpeg/ffmpeg.exe')
SHOTS = [5, 33, 38, 56, 21, 62, 57, 54, 14]
TILE = 220


def grab(t):
    cmd = [str(FF), '-v', 'error', '-nostdin', '-ss', f'{t / 24:.6f}', '-i', str(FILM),
           '-frames:v', '1', '-map', '0:v:0', '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, 'u1').reshape(1080, 1920, 3).copy()


rows = []
for s in SHOTS:
    faces = {fr[0]: fr[1] for fr in json.loads((W / f'核查/逐帧人脸/镜{s:03d}.json').read_text('utf-8-sig')) if fr[1]}
    ts = sorted(faces)
    pick = [ts[int(len(ts) * k)] for k in (0.15, 0.5, 0.85)] if len(ts) >= 3 else ts
    tiles = []
    for t in pick:
        f = max(faces[t], key=lambda q: (q[0][2] - q[0][0]) * (q[0][3] - q[0][1]))
        b = [v * 2.5 for v in f[0]]
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        half = max(b[2] - b[0], b[3] - b[1]) * 0.75 + 10
        x0, y0 = int(max(0, cx - half)), int(max(0, cy - half))
        x1, y1 = int(min(1920, cx + half)), int(min(1080, cy + half))
        im = grab(t)[y0:y1, x0:x1]
        tile = cv.resize(im, (TILE, TILE), interpolation=cv.INTER_CUBIC)
        cv.putText(tile, f'#{s} f{t}', (6, 22), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cv.putText(tile, f'w{int(b[2] - b[0])}px', (6, TILE - 10), cv.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
        tiles.append(tile)
    while len(tiles) < 3:
        tiles.append(np.zeros((TILE, TILE, 3), 'u1'))
    rows.append(np.hstack(tiles))
img = np.vstack(rows)
(W / '诊断').mkdir(parents=True, exist_ok=True)
(W / '诊断/身份问题镜头证据.jpg').write_bytes(cv.imencode('.jpg', img, [cv.IMWRITE_JPEG_QUALITY, 90])[1].tobytes())
print('ok', img.shape)
