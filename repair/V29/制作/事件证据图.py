# V29 证据图：把核查出的事件帧前后各 2 帧的脸部裁出来拼成条带，供目视确认真假。只读 V28 成片。
from pathlib import Path
import json, sys
import numpy as np, cv2 as cv

E = Path('E:/短剧修复'); OUT = E / 'V29/制作/核查'
FILM = next((E / 'V28/成片').glob('*V28.mp4'))
KNOWN = ['lin', 'chen', 'zhou', 'wang', 'classA', 'classB', 'mom']


def strip(cap, t, box, half=2, size=180):
    """取 t-half..t+half 帧，按 box 裁剪并统一缩放，返回横向条带与标注。"""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = max(x1 - x0, y1 - y0) * 1.9
    x0, y0 = int(max(0, cx - w / 2)), int(max(0, cy - w / 2))
    x1, y1 = int(min(768, cx + w / 2)), int(min(432, cy + w / 2))
    tiles = []
    for n in range(t - half, t + half + 1):
        cap.set(1, n); ok, z = cap.read()
        if not ok:
            continue
        im = cv.resize(z, (768, 432), interpolation=cv.INTER_AREA)[y0:y1, x0:x1]
        im = cv.resize(im, (size, size), interpolation=cv.INTER_CUBIC)
        col = (0, 255, 255) if n == t else (200, 200, 200)
        cv.putText(im, str(n), (4, 18), cv.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv.putText(im, str(n), (4, 18), cv.FONT_HERSHEY_SIMPLEX, 0.5, col, 1)
        if n == t:
            cv.rectangle(im, (0, 0), (size - 1, size - 1), (0, 255, 255), 2)
        tiles.append(im)
    return np.hstack(tiles) if tiles else None


def main():
    data = json.loads((OUT / '逐镜跳动核查.json').read_text('utf8'))
    kinds = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    outdir = OUT / '证据'; outdir.mkdir(parents=True, exist_ok=True)
    cap = cv.VideoCapture(str(FILM), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    rows = []
    for r in data:
        for ev in r['事件']:
            if kinds and ev['类型'] not in kinds:
                continue
            rows.append((r['镜'], r['素材'], ev))
    rows.sort(key=lambda z: (z[0], z[2]['帧']))
    print('事件总数', len(rows))
    made = 0
    for s, key, ev in rows[:limit]:
        st = strip(cap, ev['帧'], ev['框'])
        if st is None:
            continue
        head = np.zeros((26, st.shape[1], 3), np.uint8)
        txt = f"镜{s} {key} 帧{ev['帧']} {ev['类型']} " + ' '.join(
            f"{k}={v}" for k, v in ev.items() if k not in ('帧', '类型', '轨迹', '框'))
        cv.putText(head, txt[:110], (4, 18), cv.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
        p = outdir / f"镜{s:03}_{ev['帧']}_{ev['类型']}.jpg"
        p.write_bytes(cv.imencode('.jpg', np.vstack([head, st]), [1, 90])[1].tobytes())
        made += 1
    cap.release()
    print('已生成证据图', made, '张 ->', outdir)


if __name__ == '__main__':
    main()
