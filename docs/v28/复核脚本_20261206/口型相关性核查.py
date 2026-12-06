# V29 口型核查：逐镜测量「嘴部运动」与「音量包络」的相关性与最佳时延。
# 判定三类情况：
#   1) 最佳时延显著非 0 且相关性高  -> 音画错位，可通过平移音轨修复（不必重拍）
#   2) 相关性在所有时延都接近 0     -> 口型与声音完全对不上，只能重生成
#   3) 有声音但嘴几乎不动            -> 说话镜头没开口型
# 只读 V28 成片与已有核查数据，结果写到 V29/制作/核查/。
from pathlib import Path
import sys, json, csv, subprocess
import numpy as np
import cv2 as cv

E = Path('E:/短剧修复')
W = E / 'V29/制作'
FF = Path('D:/v11/.tools/ffmpeg/ffmpeg.exe')
FILM = next((E / 'V28/成片').glob('*V28.mp4'))
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
N = 14650
SW, SH = 768, 432


def audio_env(p, sr=16000):
    cmd = [str(FF), '-v', 'error', '-nostdin', '-threads', '2', '-i', str(p), '-vn', '-ac', '1',
           '-ar', str(sr), '-f', 's16le', '-']
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(raw, 'i2').astype('f4') / 32768.0
    spf = sr / 24.0
    env = np.zeros(N, 'f4')
    for i in range(N):
        s = int(round(i * spf)); e = int(round((i + 1) * spf))
        seg = x[s:e]
        env[i] = float(np.sqrt(np.mean(seg ** 2))) if seg.size else 0.0
    return env


def mouth_roi(lm):
    m1 = np.array(lm[3]); m2 = np.array(lm[4])
    c = (m1 + m2) / 2; w = max(8.0, float(np.linalg.norm(m2 - m1)))
    x0 = int(round(c[0] - 0.75 * w)); x1 = int(round(c[0] + 0.75 * w))
    y0 = int(round(c[1] - 0.35 * w)); y1 = int(round(c[1] + 0.75 * w))
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(SW, x1); y1 = min(SH, y1)
    if x1 - x0 < 6 or y1 - y0 < 6:
        return None
    return x0, y0, x1, y1


def main():
    print('解码音轨 …', flush=True)
    env = audio_env(FILM)
    # 目标镜头：有对白且有脸
    targets = {}
    for i, r in enumerate(ROWS):
        say = r[8] if len(r) > 8 else ''
        if not say.strip():
            continue
        p = W / f'核查/逐帧人脸/镜{i:03d}.json'
        if not p.exists():
            continue
        d = json.loads(p.read_text('utf-8-sig'))
        faces = {}
        for fr in d:
            if not fr[1]:
                continue
            f = max(fr[1], key=lambda q: (q[0][2] - q[0][0]) * (q[0][3] - q[0][1]))
            if (f[0][2] - f[0][0]) < 16:      # 768 空间下脸宽 <16px（约 40px@1080p）不测嘴
                continue
            roi = mouth_roi(f[2])
            if roi:
                faces[fr[0]] = roi
        if len(faces) >= 12:
            targets[i] = faces
    print('待测镜头', len(targets), flush=True)

    # 单遍流式解码
    cmd = [str(FF), '-v', 'error', '-nostdin', '-threads', '3', '-i', str(FILM), '-an',
           '-vf', f'scale={SW}:{SH}:flags=area,format=gray', '-fps_mode', 'passthrough',
           '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    need = {}
    for s, faces in targets.items():
        for t in faces:
            need[t] = faces[t]
    motion = {}
    prev = {}; prev_t = None
    for i in range(N):
        bs = proc.stdout.read(SW * SH)
        if len(bs) < SW * SH:
            break
        if i in need:
            g = np.frombuffer(bs, 'u1').reshape(SH, SW)
            x0, y0, x1, y1 = need[i]
            roi = cv.resize(g[y0:y1, x0:x1], (48, 32), interpolation=cv.INTER_AREA).astype('f4')
            if prev_t == i - 1:
                motion[i] = float(np.abs(roi - prev).mean())
            prev = roi; prev_t = i
        else:
            prev_t = None
        if i % 2000 == 0:
            print('帧', i, flush=True)
    proc.stdout.close(); proc.wait()

    out = []
    for s, faces in sorted(targets.items()):
        a, b = int(ROWS[s][2]), int(ROWS[s][3])
        idx = [t for t in range(a, b + 1) if t in motion]
        if len(idx) < 12:
            continue
        m = np.zeros(N, 'f4')
        for t in idx:
            m[t] = motion[t]
        r = {'镜': s, '素材': ROWS[s][1], '帧范围': [a, b], '说话人': ROWS[s][7] if len(ROWS[s]) > 7 else '',
             '对白': (ROWS[s][8] if len(ROWS[s]) > 8 else '')[:18], '可测帧': len(idx)}
        best = (0, 0.0)
        curve = {}
        for lag in range(-12, 13):
            xa = m[a:b + 1]
            xb = env[a + lag:b + 1 + lag]
            n = min(len(xa), len(xb))
            xa2 = xa[:n] - xa[:n].mean(); xb2 = xb[:n] - xb[:n].mean()
            den = float(np.sqrt((xa2 ** 2).sum() * (xb2 ** 2).sum()))
            c = float((xa2 * xb2).sum() / den) if den > 1e-9 else 0.0
            curve[lag] = round(c, 3)
            if c > best[1]:
                best = (lag, c)
        r['零时延相关'] = curve[0]
        r['最佳时延帧'] = best[0]
        r['最佳相关'] = round(best[1], 3)
        voiced = env[a:b + 1] > max(0.02, float(np.percentile(env, 60)))
        mv = m[a:b + 1] > (np.percentile([motion[t] for t in idx], 40) if idx else 0)
        r['有声帧占比'] = round(float(voiced.mean()), 3)
        r['嘴动帧占比'] = round(float(mv.mean()), 3)
        r['相关曲线'] = curve
        out.append(r)
    (W / '核查/口型相关性核查.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), 'utf8')
    print('完成，镜头数', len(out), flush=True)
    for r in out:
        print(r['镜'], r['素材'], r['说话人'], '零时延', r['零时延相关'], '最佳时延', r['最佳时延帧'],
              '最佳', r['最佳相关'], '有声', r['有声帧占比'], '嘴动', r['嘴动帧占比'], r['对白'])


if __name__ == '__main__':
    main()
