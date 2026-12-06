# V29 精细抖动复核：离线读已存的逐帧人脸数据，用「去掉平滑运动后的单帧残差」找真实抽动。
# 判据：位置/尺寸残差（相对脸尺寸）超过阈值，且前后帧轨迹平滑 → 单帧跳变。快速转头不会误判。
from pathlib import Path
import json, csv
import numpy as np

E = Path('E:/短剧修复'); OUT = E / 'V29/制作/核查'
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
KNOWN = ['lin', 'chen', 'zhou', 'wang', 'classA', 'classB', 'mom']
POS_T = 0.06      # 位置残差 / 脸尺寸
SIZE_T = 0.07     # 尺寸残差（对数）
SIM_T = 0.25      # 主角色相似度单帧跌落


def iou(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1]); x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def tracks_of(frames):
    tracks = []
    for t, row in frames:
        for face in row:
            bb = face[0]
            best, bi = None, 0.0
            for tr in tracks:
                if tr['帧'] and t - tr['帧'][-1] <= 3:
                    v = iou(bb, tr['box'][-1])
                    if v > bi:
                        bi, best = v, tr
            if best is not None and bi >= 0.25:
                best['帧'].append(t); best['box'].append(bb); best['lm'].append(face[2]); best['sims'].append(face[3])
            else:
                tracks.append({'帧': [t], 'box': [bb], 'lm': [face[2]], 'sims': [face[3]]})
    return tracks


def main():
    events = []; per_shot = {}
    for s in range(len(ROWS)):
        p = OUT / '逐帧人脸' / f'镜{s:03}.json'
        if not p.is_file():
            continue
        frames = json.loads(p.read_text('utf8'))
        if not any(f[1] for f in frames):
            continue
        trs = tracks_of(frames)
        evs = []
        for ti, tr in enumerate(trs):
            n = len(tr['帧'])
            if n < 7:
                continue
            fr = np.array(tr['帧']); bx = np.array(tr['box'], float)
            cx = (bx[:, 0] + bx[:, 2]) / 2; cy = (bx[:, 1] + bx[:, 3]) / 2
            wd = bx[:, 2] - bx[:, 0]; ht = bx[:, 3] - bx[:, 1]; sz = (wd + ht) / 2
            lsz = np.log(np.maximum(sz, 1))
            sims = np.array(tr['sims'], float)
            dom = int(np.argmax(sims.mean(0))); pr = sims[:, dom]
            for i in range(2, n - 2):
                if not (fr[i] - fr[i - 1] == 1 and fr[i + 1] - fr[i] == 1):
                    continue
                if sz[i] < 40:
                    continue
                # 5 帧中值滤波后的残差（去掉平滑运动）
                w = slice(i - 2, i + 3)
                rx = cx[i] - np.median(cx[w]); ry = cy[i] - np.median(cy[w])
                rs = lsz[i] - np.median(lsz[w])
                # 前后帧自身也要平滑，否则是持续运动
                rxp = abs(cx[i - 1] - np.median(cx[i - 3:i + 2])) if i >= 3 else 0
                rxn = abs(cx[i + 1] - np.median(cx[i - 1:i + 4])) if i <= n - 4 else 0
                pos = float(np.hypot(rx, ry) / sz[i])
                if pos > POS_T and pos > 2.5 * max(rxp, rxn) / sz[i]:
                    evs.append({'帧': int(fr[i]), '类型': '位置突变', '残差占脸比': round(pos, 3),
                                '框': bx[i].round(1).tolist(), '轨迹': ti})
                if abs(rs) > SIZE_T:
                    evs.append({'帧': int(fr[i]), '类型': '尺寸突变', '对数残差': round(float(rs), 3),
                                '框': bx[i].round(1).tolist(), '轨迹': ti})
                if pr[i - 1] > 0.36 and pr[i] < pr[i - 1] - SIM_T:
                    evs.append({'帧': int(fr[i]), '类型': '相似度跌落', '前': round(float(pr[i - 1]), 3),
                                '后': round(float(pr[i]), 3), '角色': KNOWN[dom],
                                '框': bx[i].round(1).tolist(), '轨迹': ti})
                # 相邻帧主角色翻转
                r0 = int(np.argmax(sims[i - 1])); r1 = int(np.argmax(sims[i]))
                if r0 != r1 and min(sims[i - 1][r0], sims[i][r1]) > 0.30:
                    evs.append({'帧': int(fr[i]), '类型': '角色翻转', '前': KNOWN[r0], '后': KNOWN[r1],
                                '框': bx[i].round(1).tolist(), '轨迹': ti})
        per_shot[s] = evs
        events += [{'镜': s, '素材': ROWS[s][1], **e} for e in evs]
    tot = {}
    for e in events:
        tot[e['类型']] = tot.get(e['类型'], 0) + 1
    print('=== 精细复核事件合计 ===')
    for k, v in sorted(tot.items(), key=lambda z: -z[1]):
        print(f'  {k}: {v}')
    print('  合计', len(events), ' 涉及镜头', len(per_shot))
    print('\n=== 按镜头 ===')
    for s, evs in sorted(per_shot.items(), key=lambda z: -len(z[1])):
        c = {}
        for e in evs:
            c[e['类型']] = c.get(e['类型'], 0) + 1
        print(f"  镜{s:3d} {ROWS[s][1]:<16} {len(evs):3d}  {c}")
    (OUT / '精细抖动复核.json').write_text(json.dumps({'合计': tot, '事件': events}, ensure_ascii=False, indent=1), 'utf8')
    print('\n已写 精细抖动复核.json')


if __name__ == '__main__':
    main()
