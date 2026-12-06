# V29 补片生成与验证：把 FaceFusion 换脸结果中「脸部变化区域」做成贴片，并逐帧验证身份是否改善。
# 只读成片与换脸输出，全部写到 V29/制作/定稿/<组名>/，不碰任何旧文件。
from pathlib import Path
import sys, json, csv, subprocess
import numpy as np, cv2 as cv
import onnxruntime as ort

sys.path.insert(0, 'D:/GitHub/facefusion')
from facefusion.face_helper import warp_face_by_face_landmark_5, apply_nms

E = Path('E:/短剧修复'); W = E / 'V29/制作'
FILM = next((E / 'V28/成片').glob('*V28.mp4'))
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
KNOWN = ['lin', 'chen', 'zhou', 'wang', 'classA', 'classB', 'mom']
REF_DIR = Path('D:/v11/characters')
MODELS = Path('D:/GitHub/facefusion/.assets/models')
FF = Path('D:/v11/.tools/ffmpeg/ffmpeg.exe')

det = rec = None; DIN = RIN = None; REF = None


def init():
    global det, rec, DIN, RIN, REF
    opt = ort.SessionOptions(); opt.intra_op_num_threads = 2; opt.inter_op_num_threads = 1; opt.log_severity_level = 4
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


def film_frames(a, L):
    """按帧号精确取成片帧（ffmpeg 精确 seek，已验证与成片帧号一致）"""
    cmd = [str(FF), '-v', 'error', '-nostdin', '-threads', '2', '-ss', f'{a/24:.6f}', '-i', str(FILM),
           '-frames:v', str(L), '-map', '0:v:0', '-an', '-filter_threads', '1',
           '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    for _ in range(L):
        bs = p.stdout.read(1920 * 1080 * 3)
        if len(bs) < 1920 * 1080 * 3:
            break
        yield np.frombuffer(bs, 'u1').reshape(1080, 1920, 3).copy()
    p.stdout.close(); p.wait()


def identity(frame, want):
    """返回 (该角色相似度, 最高角色, 最高相似度, 脸数)"""
    small = cv.resize(frame, (768, 432), interpolation=cv.INTER_AREA)
    b, s, l = detect(small)
    if not b:
        return None
    best = None
    for bb, ll in zip(b, l):
        if bb[2] - bb[0] < 24:
            continue
        sims = embed(small, ll) @ REF.T
        if best is None or sims[KNOWN.index(want)] > best[0]:
            best = (float(sims[KNOWN.index(want)]), KNOWN[int(np.argmax(sims))], float(sims.max()))
    return best


def build(shot, swapped, group, want, thr=10):
    """生成贴片并验证。want=期望角色。返回 (清单路径, 统计)"""
    a, b = map(int, ROWS[shot][2:4]); L = b - a + 1
    outdir = W / '定稿' / group; outdir.mkdir(parents=True, exist_ok=True)
    cap = cv.VideoCapture(str(swapped), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    rows = []; before = []; after = []; nswapped = 0
    for i, base in enumerate(film_frames(a, L)):
        ok, sw = cap.read()
        if not ok:
            break
        d = np.abs(sw.astype('i2') - base.astype('i2')).max(2)
        m = (d > thr).astype('u1')
        if m.sum() < 400:
            continue
        m = cv.morphologyEx(m, cv.MORPH_CLOSE, np.ones((15, 15), 'u1'))
        num, lab, stats, _ = cv.connectedComponentsWithStats(m, 8)
        keep = np.zeros_like(m)
        for k in range(1, num):
            if stats[k, cv.CC_STAT_AREA] >= 400:
                keep[lab == k] = 1
        if keep.sum() < 400:
            continue
        keep = cv.dilate(keep, np.ones((9, 9), 'u1'))
        ys, xs = np.where(keep > 0)
        x0, x1 = max(0, xs.min() - 8), min(1920, xs.max() + 9)
        y0, y1 = max(0, ys.min() - 8), min(1080, ys.max() + 9)
        x0, y0 = x0 // 2 * 2, y0 // 2 * 2; x1, y1 = (x1 + 1) // 2 * 2, (y1 + 1) // 2 * 2
        w = cv.GaussianBlur(keep.astype('f'), (0, 0), 3)[y0:y1, x0:x1, None]
        tile = np.uint8(np.clip(np.rint(base[y0:y1, x0:x1].astype('f') * (1 - w) + sw[y0:y1, x0:x1].astype('f') * w), 0, 255))
        if np.array_equal(tile, base[y0:y1, x0:x1]):
            continue
        p = outdir / f'{a+i}.png'
        p.write_bytes(cv.imencode('.png', tile, [cv.IMWRITE_PNG_COMPRESSION, 2])[1].tobytes())
        rows.append({'帧': a + i, 'x': int(x0), 'y': int(y0), '文件': str(p)})
        nswapped += 1
        full = base.copy(); full[y0:y1, x0:x1] = tile
        ib = identity(base, want); ia = identity(full, want)
        if ib and ia:
            before.append(ib); after.append(ia)
    cap.release()
    lst = outdir / f'补片_{group}.json'
    lst.write_text(json.dumps(rows, ensure_ascii=False, indent=1), 'utf8')
    stats = {'镜': shot, '素材': ROWS[shot][1], '期望角色': want, '贴片帧数': len(rows), '换脸帧数': nswapped,
             '改前平均相似度': round(float(np.mean([x[0] for x in before])), 3) if before else None,
             '改后平均相似度': round(float(np.mean([x[0] for x in after])), 3) if after else None,
             '改前达标率': round(float(np.mean([x[0] > 0.36 for x in before])), 3) if before else None,
             '改后达标率': round(float(np.mean([x[0] > 0.36 for x in after])), 3) if after else None}
    return lst, stats


if __name__ == '__main__':
    shot = int(sys.argv[1]); swapped = Path(sys.argv[2]); group = sys.argv[3]; want = sys.argv[4]
    init()
    lst, st = build(shot, swapped, group, want)
    print(json.dumps(st, ensure_ascii=False))
    print('清单', lst)
