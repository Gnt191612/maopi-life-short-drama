# V29 探针：验证本机 yoloface + arcface 能直接跑通，并测速。只读，不改任何旧文件。
from pathlib import Path
import sys, time, csv
import numpy as np, cv2 as cv
import onnxruntime as ort

sys.path.insert(0, 'D:/GitHub/facefusion')
from facefusion.face_helper import warp_face_by_face_landmark_5, apply_nms

MODELS = Path('D:/GitHub/facefusion/.assets/models')
FILM = next(Path('E:/短剧修复/V28/成片').glob('*V28.mp4'))
ROWS = list(csv.reader(open('E:/短剧修复/V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
KNOWN = ['lin', 'chen', 'zhou', 'wang', 'classA', 'classB', 'mom']
REF_DIR = Path('D:/v11/characters')

opt = ort.SessionOptions(); opt.intra_op_num_threads = 1; opt.inter_op_num_threads = 1; opt.log_severity_level = 4
det = ort.InferenceSession(str(MODELS / 'yoloface_8n.onnx'), providers=['CPUExecutionProvider'], sess_options=opt)
rec = ort.InferenceSession(str(MODELS / 'arcface_w600k_r50.onnx'), providers=['CPUExecutionProvider'], sess_options=opt)
print('det in', [(i.name, i.shape) for i in det.get_inputs()], 'out', [(o.name, o.shape) for o in det.get_outputs()])
print('rec in', [(i.name, i.shape) for i in rec.get_inputs()], 'out', [(o.name, o.shape) for o in rec.get_outputs()])
DIN = det.get_inputs()[0].name; RIN = rec.get_inputs()[0].name


def detect(frame, size=640, score=0.4):
    h, w = frame.shape[:2]
    s = min(size / h, size / w)
    tw, th = int(w * s), int(h * s)
    small = cv.resize(frame, (tw, th)) if s < 1 else frame
    blob = np.zeros((size, size, 3), np.float32)
    blob[:small.shape[0], :small.shape[1]] = small
    blob = blob.transpose(2, 0, 1)[None] / 255.0
    out = det.run(None, {DIN: blob})[0]
    out = np.squeeze(out).T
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


# 定妆参考
refs = []
for k in KNOWN:
    im = cv.imdecode(np.fromfile(str(REF_DIR / k / (k + '.png')), np.uint8), 1)
    im = cv.copyMakeBorder(im, 96, 96, 96, 96, cv.BORDER_REPLICATE)
    b, s, l = detect(im, score=0.3)
    assert b, k
    i = int(np.argmax([(q[2] - q[0]) * (q[3] - q[1]) for q in b]))
    refs.append(embed(im, l[i]))
REF = np.array(refs)
print('refs ok', REF.shape)

cap = cv.VideoCapture(str(FILM), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
t0 = time.time(); n = 0; faces = 0
for f in [1920, 2064, 2736, 3408, 3768]:
    cap.set(1, f); ok, z = cap.read(); assert ok
    small = cv.resize(z, (768, 432), interpolation=cv.INTER_AREA)
    b, s, l = detect(small)
    n += 1; faces += len(b)
    info = []
    for bb, ll in zip(b, l):
        e = embed(small, ll); sim = e @ REF.T; o = np.argsort(-sim)
        info.append(f'{KNOWN[o[0]]}:{sim[o[0]]:.3f}(次{KNOWN[o[1]]}:{sim[o[1]]:.3f}) 框{bb.astype(int).tolist()}')
    print(f'帧{f} 脸{len(b)}', ' | '.join(info))
cap.release()
print(f'耗时 {time.time()-t0:.1f}s / {n}帧 {faces}脸')
