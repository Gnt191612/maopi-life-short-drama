# 接点逐帧复核：对新版成片里每个替换片段的进出接点，量「前一帧→后一帧」的画面变化，和底版同一位置比较；
# 并输出接点前后各 3 帧的对照图（上行底版、下行新版），供逐帧目视。
# 用法：python 接点逐帧复核.py <新版成片> <底版成片> <采用.json 或 画面复查区段.json>
from pathlib import Path
import sys, json
import cv2 as cv, numpy as np
new, old, plan = map(Path, sys.argv[1:4])
out = Path(__file__).resolve().parent / '接点复核'; out.mkdir(exist_ok=True)
z = json.loads(plan.read_text('utf-8-sig'))
segs = [(a, b) for a, b, _ in z['片段']] if z['片段'] and len(z['片段'][0]) == 3 else []
cuts = sorted({a for a, b in segs} | {b for a, b in segs})
cn, co = cv.VideoCapture(str(new)), cv.VideoCapture(str(old))
def grab(cap, t):
    cap.set(cv.CAP_PROP_POS_FRAMES, t); ok, im = cap.read(); return im
small = lambda im: cv.resize(cv.cvtColor(im, cv.COLOR_BGR2GRAY), (240, 135)).astype('f4')
report = []
for c in cuts:
    fn = [grab(cn, t) for t in range(c - 3, c + 3)]; fo = [grab(co, t) for t in range(c - 3, c + 3)]
    jn = float(np.abs(small(fn[3]) - small(fn[2])).mean()); jo = float(np.abs(small(fo[3]) - small(fo[2])).mean())
    nb = [float(np.abs(small(fn[i + 1]) - small(fn[i])).mean()) for i in range(5) if i != 2]   # 接点附近其他相邻帧的变化，作参照
    flag = jn > max(2.5 * np.median(nb), jo * 1.8, 6)
    report.append({'接点帧': c, '新版跳变': round(jn, 2), '底版同位置': round(jo, 2), '邻近帧变化中位': round(float(np.median(nb)), 2), '可疑': bool(flag)})
    tile = lambda ims: np.hstack([cv.resize(im, (320, 180)) for im in ims])
    sheet = np.vstack([tile(fo), tile(fn)])
    for i, t in enumerate(range(c - 3, c + 3)): cv.putText(sheet, str(t), (i * 320 + 6, 22), 0, 0.7, (0, 255, 255), 2)
    cv.imencode('.jpg', sheet, [cv.IMWRITE_JPEG_QUALITY, 85])[1].tofile(str(out / f'接点_{c}.jpg'))
(out / '接点复核.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), 'utf8')
for r in report: print(r)
