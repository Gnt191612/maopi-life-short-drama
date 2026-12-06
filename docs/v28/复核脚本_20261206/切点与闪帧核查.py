# V29 全片切点与闪帧核查：只读 V28 成片。找 ① 实际硬切 ② 镜头表之外的额外切点 ③ 单帧闪帧 ④ 重复帧卡顿
from pathlib import Path
import csv, json
import numpy as np, cv2 as cv

E = Path('E:/短剧修复'); OUT = E / 'V29/制作/核查'
FILM = next((E / 'V28/成片').glob('*V28.mp4'))
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
N = 14650


def main():
    cap = cv.VideoCapture(str(FILM), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    frames = []
    for n in range(N):
        ok, z = cap.read()
        if not ok:
            break
        frames.append(cv.resize(cv.cvtColor(z, cv.COLOR_BGR2GRAY), (320, 180), interpolation=cv.INTER_AREA).astype('f'))
    cap.release()
    print('解码帧数', len(frames))
    d = [0.0] + [float(np.abs(frames[i] - frames[i - 1]).mean()) for i in range(1, len(frames))]
    # 隔一帧差异：用于识别单帧闪帧
    g = [0.0, 0.0] + [float(np.abs(frames[i] - frames[i - 2]).mean()) for i in range(2, len(frames))]
    cuts = [i for i in range(1, len(frames)) if d[i] > 25]
    shot_bounds = {int(r[2]) for r in ROWS}
    extra = [c for c in cuts if c not in shot_bounds]
    missing = sorted(b for b in shot_bounds if b not in cuts and b > 0)
    # 单帧闪帧：与前后都差很大，但前后两帧彼此相似
    flash = [i for i in range(2, len(frames) - 1) if d[i] > 12 and d[i + 1] > 12 and g[i + 1] < 0.45 * min(d[i], d[i + 1])]
    # 重复帧：与前一帧几乎相同，但前后都在动
    dup = [i for i in range(2, len(frames) - 1) if d[i] < 0.15 and d[i + 1] > 0.8 and d[i - 1] > 0.8]
    shot_of = {}
    for s, r in enumerate(ROWS):
        a, b = int(r[2]), int(r[3])
        for n in range(a, b + 1):
            shot_of[n] = s
    res = {'解码帧数': len(frames), '硬切总数': len(cuts), '镜头表边界数': len(shot_bounds),
           '镜头表外的额外切点': [{'帧': c, '镜': shot_of.get(c), '差异': round(d[c], 1)} for c in extra],
           '镜头表有但无硬切': [{'帧': b, '镜': shot_of.get(b), '差异': round(d[b], 1)} for b in missing],
           '单帧闪帧': [{'帧': f, '镜': shot_of.get(f), '前差': round(d[f], 1), '后差': round(d[f + 1], 1),
                     '隔帧差': round(g[f + 1], 1)} for f in flash],
           '重复帧': [{'帧': f, '镜': shot_of.get(f)} for f in dup]}
    (OUT / '切点与闪帧核查.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), 'utf8')
    print('硬切', len(cuts), '| 镜头表边界', len(shot_bounds))
    print('镜头表外的额外切点', len(extra))
    for c in extra:
        print(f"   帧{c} 镜{shot_of.get(c)} 差异{d[c]:.1f}")
    print('镜头表有但无硬切', len(missing))
    for b in missing[:20]:
        print(f"   帧{b} 镜{shot_of.get(b)} 差异{d[b]:.1f}")
    print('单帧闪帧', len(flash))
    for f in flash[:20]:
        print(f"   帧{f} 镜{shot_of.get(f)} 前{d[f]:.1f} 后{d[f+1]:.1f} 隔帧{g[f+1]:.1f}")
    print('重复帧', len(dup))
    for f in dup[:20]:
        print(f"   帧{f} 镜{shot_of.get(f)}")


if __name__ == '__main__':
    main()
