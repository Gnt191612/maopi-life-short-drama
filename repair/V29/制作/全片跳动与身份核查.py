# V29 全片跳动与身份核查：只读 V28 成片，输出到 V29/制作/核查/，不碰任何旧文件。
# 量化三类问题：① 身份跳变（换脸时有时无）② 五官/脸框抖动 ③ 整镜身份不符（疑似未换脸）
from pathlib import Path
import sys, json, csv, time, os
import numpy as np, cv2 as cv
import onnxruntime as ort
from multiprocessing import Pool

sys.path.insert(0, 'D:/GitHub/facefusion')
from facefusion.face_helper import warp_face_by_face_landmark_5, apply_nms

E = Path('E:/短剧修复'); W = E / 'V29/制作'; OUT = W / '核查'
FILM = next((E / 'V28/成片').glob('*V28.mp4'))
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
KNOWN = ['lin', 'chen', 'zhou', 'wang', 'classA', 'classB', 'mom']
REF_DIR = Path('D:/v11/characters')
MODELS = Path('D:/GitHub/facefusion/.assets/models')
FF = Path('D:/v11/.tools/ffmpeg/ffmpeg.exe')
SW, SH = 768, 432
MINW = 24            # 与历史核查一致：768 尺度下小于 24 像素的脸不计入
SMALL = 40           # 小于 40 像素的脸，嵌入噪声大，不参与身份跳变判定

det = rec = None; DIN = RIN = None; REF = None


def init():
    global det, rec, DIN, RIN, REF
    opt = ort.SessionOptions(); opt.intra_op_num_threads = 1; opt.inter_op_num_threads = 1; opt.log_severity_level = 4
    det = ort.InferenceSession(str(MODELS / 'yoloface_8n.onnx'), providers=['CPUExecutionProvider'], sess_options=opt)
    rec = ort.InferenceSession(str(MODELS / 'arcface_w600k_r50.onnx'), providers=['CPUExecutionProvider'], sess_options=opt)
    DIN = det.get_inputs()[0].name; RIN = rec.get_inputs()[0].name
    refs = []
    for k in KNOWN:
        im = cv.imdecode(np.fromfile(str(REF_DIR / k / (k + '.png')), np.uint8), 1)
        im = cv.copyMakeBorder(im, 96, 96, 96, 96, cv.BORDER_REPLICATE)
        b, s, l = detect(im, score=0.3)
        i = int(np.argmax([(q[2] - q[0]) * (q[3] - q[1]) for q in b]))
        refs.append(embed(im, l[i]))
    REF = np.array(refs)


def detect(frame, size=640, score=0.4):
    h, w = frame.shape[:2]
    s = min(size / h, size / w)
    if s >= 1:
        tw, th = w, h; small = frame
    else:
        tw, th = int(w * s), int(h * s); small = cv.resize(frame, (tw, th))
    blob = np.zeros((size, size, 3), np.float32); blob[:small.shape[0], :small.shape[1]] = small
    out = np.squeeze(det.run(None, {DIN: blob.transpose(2, 0, 1)[None] / 255.0})[0]).T
    box, sc, lm = np.split(out, [4, 5], axis=1)
    keep = np.where(sc.ravel() > score)[0]
    if not len(keep):
        return [], [], []
    box, sc, lm = box[keep], sc[keep].ravel(), lm[keep]
    rw, rh = w / tw, h / th
    boxes = [np.array([(b[0] - b[2] / 2) * rw, (b[1] - b[3] / 2) * rh, (b[0] + b[2] / 2) * rw, (b[1] + b[3] / 2) * rh]) for b in box]
    lms = []
    for l in lm:
        l = l.copy(); l[0::3] *= rw; l[1::3] *= rh
        lms.append(np.array(l.reshape(-1, 3)[:, :2]))
    idx = list(apply_nms(boxes, sc.tolist(), score, 0.4))
    return [boxes[i] for i in idx], [float(sc[i]) for i in idx], [lms[i] for i in idx]


def embed(frame, lm5):
    crop, _ = warp_face_by_face_landmark_5(frame, lm5, 'arcface_112_v2', (112, 112))
    x = (crop / 127.5 - 1)[:, :, ::-1].transpose(2, 0, 1).astype(np.float32)[None]
    v = rec.run(None, {RIN: x})[0].ravel()
    return v / np.linalg.norm(v)


def iou(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1]); x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def scan_shot(s):
    key = ROWS[s][1]; a, b = map(int, ROWS[s][2:4]); L = b - a + 1
    cmd = [str(FF), '-v', 'error', '-nostdin', '-threads', '2', '-ss', f'{a/24:.6f}', '-i', str(FILM),
           '-frames:v', str(L), '-map', '0:v:0', '-an', '-filter_threads', '1',
           '-vf', f'scale={SW}:{SH}:flags=area', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    proc = __import__('subprocess').Popen(cmd, stdout=__import__('subprocess').PIPE)
    frames = []            # 每帧：[t, [[box, score, lm5, sims7, emb], ...]]
    tracks = []            # 每条轨迹：{'帧':[], 'box':[], 'lm':[], 'sims':[], 'emb':[]}
    for k in range(L):
        t = a + k
        bs = proc.stdout.read(SW * SH * 3)
        if len(bs) < SW * SH * 3:
            break
        im = np.frombuffer(bs, 'u1').reshape(SH, SW, 3)
        tilted = 58 <= t <= 232
        z = cv.rotate(im, cv.ROTATE_90_CLOCKWISE) if tilted else im
        bx, sc, lm = detect(z)
        cur = []
        for bb, ss, ll in zip(bx, sc, lm):
            if tilted:   # 旋转图坐标 → 原帧坐标（与历史核查同一换算）
                x, y, X, Y = bb
                bb = np.array([y, SH - 1 - X, Y, SH - 1 - x])
                ll = np.column_stack((ll[:, 1], SH - 1 - ll[:, 0]))
            if bb[2] - bb[0] < MINW or bb[3] - bb[1] < MINW:
                continue
            e = embed(z if not tilted else cv.rotate(im, cv.ROTATE_90_CLOCKWISE), ll if not tilted else
                      np.column_stack((SH - 1 - ll[:, 1], ll[:, 0])))
            cur.append((bb, ss, ll, e))
        row = []
        for bb, ss, ll, e in cur:
            sims = (e @ REF.T)
            row.append([np.round(bb, 1).tolist(), round(ss, 3), np.round(ll, 1).tolist(), np.round(sims, 3).tolist()])
            # 轨迹匹配
            best = None; bi = 0.0
            for tr in tracks:
                if tr['帧'] and t - tr['帧'][-1] <= 3:
                    v = iou(bb, tr['box'][-1])
                    if v > bi:
                        bi, best = v, tr
            if best is not None and bi >= 0.25:
                best['帧'].append(t); best['box'].append(bb); best['lm'].append(ll); best['sims'].append(sims); best['emb'].append(e)
            else:
                tracks.append({'帧': [t], 'box': [bb], 'lm': [ll], 'sims': [sims], 'emb': [e]})
        frames.append([t, row])
    proc.stdout.close(); proc.wait()

    # ---- 轨迹级事件 ----
    events = []
    for ti, tr in enumerate(tracks):
        n = len(tr['帧'])
        if n < 3:
            continue
        cx = np.array([(q[0] + q[2]) / 2 for q in tr['box']]); cy = np.array([(q[1] + q[3]) / 2 for q in tr['box']])
        wd = np.array([q[2] - q[0] for q in tr['box']]); ht = np.array([q[3] - q[1] for q in tr['box']])
        sz = (wd + ht) / 2
        step = np.array([tr['帧'][i] - tr['帧'][i - 1] for i in range(1, n)])
        dx = np.diff(cx); dy = np.diff(cy)
        spd = np.hypot(dx, dy) / np.maximum(sz[1:], 1)          # 每帧位移 / 脸尺寸
        ds = np.abs(np.diff(np.log(np.maximum(sz, 1))))        # 尺寸相对变化
        med_spd = float(np.median(spd)) if len(spd) else 0.0
        med_ds = float(np.median(ds)) if len(ds) else 0.0
        dom = int(np.argmax(np.mean([q for q in tr['sims']], axis=0)))   # 该轨迹主角色
        pr = np.array([q[dom] for q in tr['sims']])
        for i in range(1, n):
            if step[i - 1] != 1:
                continue
            t = tr['帧'][i]
            small = sz[i] < SMALL or sz[i - 1] < SMALL
            cos = float(tr['emb'][i] @ tr['emb'][i - 1])
            r0 = KNOWN[int(np.argmax(tr['sims'][i - 1]))]; r1 = KNOWN[int(np.argmax(tr['sims'][i]))]
            if not small and cos < 0.45:
                events.append({'帧': t, '类型': '身份跳变', '轨迹': ti, '相邻余弦': round(cos, 3),
                               '前角色': r0, '后角色': r1, '脸宽': round(float(wd[i]), 1),
                               '框': np.round(tr['box'][i], 1).tolist()})
            if spd[i - 1] > 0.10 and spd[i - 1] > 3 * max(med_spd, 0.01):
                events.append({'帧': t, '类型': '位置抖动', '轨迹': ti, '位移占脸比': round(float(spd[i - 1]), 3),
                               '轨迹中位': round(med_spd, 3), '脸宽': round(float(wd[i]), 1),
                               '框': np.round(tr['box'][i], 1).tolist()})
            if ds[i - 1] > 0.12 and ds[i - 1] > 3 * max(med_ds, 0.01):
                events.append({'帧': t, '类型': '尺寸跳变', '轨迹': ti, '尺寸变化': round(float(ds[i - 1]), 3),
                               '轨迹中位': round(med_ds, 3), '脸宽': round(float(wd[i]), 1),
                               '框': np.round(tr['box'][i], 1).tolist()})
            if not small and pr[i] < pr[i - 1] - 0.22 and pr[i - 1] > 0.36:
                events.append({'帧': t, '类型': '相似度骤降', '轨迹': ti, '前': round(float(pr[i - 1]), 3),
                               '后': round(float(pr[i]), 3), '角色': KNOWN[dom], '脸宽': round(float(wd[i]), 1),
                               '框': np.round(tr['box'][i], 1).tolist()})
    # ---- 镜级汇总 ----
    allsims = [q for tr in tracks for q in tr['sims']]
    if allsims:
        mean = np.mean(allsims, axis=0); dom = int(np.argmax(mean))
        prs = np.array([q[dom] for q in allsims])
        main_role = KNOWN[dom]; mean_pr = float(prs.mean()); ok = float((prs > 0.36).mean())
    else:
        main_role = None; mean_pr = 0.0; ok = 0.0
    cnt = {}
    for ev in events:
        cnt[ev['类型']] = cnt.get(ev['类型'], 0) + 1
    summary = {'镜': s, '素材': key, '帧范围': [a, b], '帧数': L, '有脸帧数': sum(1 for f in frames if f[1]),
               '轨迹数': len(tracks), '主角色': main_role, '主角色平均相似度': round(mean_pr, 3),
               '达标率': round(ok, 3), '事件计数': cnt, '事件': events}
    (OUT / '逐帧人脸').mkdir(parents=True, exist_ok=True)
    (OUT / '逐帧人脸' / f'镜{s:03}.json').write_text(json.dumps(frames, ensure_ascii=False, separators=(',', ':')), 'utf8')
    return summary


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shots = list(range(len(ROWS)))
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    t0 = time.time(); res = []
    with Pool(nproc, initializer=init) as pool:
        for i, r in enumerate(pool.imap_unordered(scan_shot, shots)):
            res.append(r)
            if i % 10 == 0:
                print(f'{i}/{len(shots)} 镜  {time.time()-t0:.0f}s', flush=True)
    res.sort(key=lambda z: z['镜'])
    (OUT / '逐镜跳动核查.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), 'utf8')
    tot = {}
    for r in res:
        for k, v in r['事件计数'].items():
            tot[k] = tot.get(k, 0) + v
    print('完成', len(res), '镜', f'{time.time()-t0:.0f}s', '事件合计', tot, flush=True)


if __name__ == '__main__':
    main()
