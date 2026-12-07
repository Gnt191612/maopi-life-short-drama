# V31 逐帧审核：把候选补片（V29 定稿 镜049/057/118）贴到原帧上，裁出补片周围放大，做「原帧 | 贴补片后 | 差异」逐帧对照图。
# 用法：python 补片逐帧对照.py 镜057 [每隔几帧取一张，默认 1]
from pathlib import Path
import sys, json
import cv2 as cv, numpy as np
E = Path('E:/短剧修复'); W = Path(__file__).resolve().parent / '补片审核'; W.mkdir(exist_ok=True)
FILM = E / 'V28/成片/毛坯人生，精装朋友圈_人物连戏复核_V28.mp4'
grp = sys.argv[1]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 1
rows = json.loads((E / f'V29/制作/定稿/{grp}/补片_{grp}.json').read_text('utf-8-sig'))[::step]
cap = cv.VideoCapture(str(FILM)); tiles = []
for r in rows:
    t, x, y = int(r['帧']), int(r['x']), int(r['y'])
    cap.set(cv.CAP_PROP_POS_FRAMES, t); ok, im = cap.read(); assert ok, t
    p = cv.imdecode(np.fromfile(r['文件'], np.uint8), cv.IMREAD_UNCHANGED); h, w = p.shape[:2]
    after = im.copy()
    if p.shape[2] == 4:
        a = p[:, :, 3:4].astype('f4') / 255; after[y:y + h, x:x + w] = (p[:, :, :3] * a + after[y:y + h, x:x + w] * (1 - a)).astype('uint8')
    else: after[y:y + h, x:x + w] = p
    m = int(max(w, h) * 0.35); x0, y0, x1, y1 = max(0, x - m), max(0, y - m), min(1920, x + w + m), min(1080, y + h + m)
    a0, a1 = im[y0:y1, x0:x1], after[y0:y1, x0:x1]
    diff = cv.applyColorMap(np.clip(cv.absdiff(a0, a1).max(2) * 4, 0, 255).astype('uint8'), cv.COLORMAP_INFERNO)
    s = 260 / (y1 - y0); row = np.hstack([cv.resize(z, (int((x1 - x0) * s), 260)) for z in (a0, a1, diff)])
    cv.putText(row, '%d' % t, (6, 24), 0, 0.8, (0, 255, 255), 2); tiles.append(row)
W2 = max(t.shape[1] for t in tiles); tiles = [cv.copyMakeBorder(t, 0, 4, 0, W2 - t.shape[1], cv.BORDER_CONSTANT) for t in tiles]
for k in range(0, len(tiles), 6):
    out = W / f'{grp}_{k // 6:02d}.jpg'; cv.imencode('.jpg', np.vstack(tiles[k:k + 6]), [cv.IMWRITE_JPEG_QUALITY, 85])[1].tofile(str(out))
print(grp, '对照图', (len(tiles) + 5) // 6, '张 →', W)
