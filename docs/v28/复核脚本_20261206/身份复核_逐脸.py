# V29 身份复核：按「每帧每张脸」逐个与角色参考脸比对，纠正原核查在多脸镜头里的误判。
# 原核查按“主轨迹”取一个脸，遇到画面里有多张脸（主角+背景路人）时会把路人的低分算到主角头上。
# 本脚本复用已有人脸框/关键点，只重算特征与相似度。全部只读，结果写 V29/制作/核查/。
from pathlib import Path
import sys, json, csv, subprocess
import numpy as np
import cv2 as cv
import onnxruntime as ort

sys.path.insert(0, 'D:/GitHub/facefusion')
from facefusion.face_helper import warp_face_by_face_landmark_5

E = Path('E:/短剧修复'); W = E / 'V29/制作'
FILM = next((E / 'V28/成片').glob('*V28.mp4'))
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
KNOWN = ['lin', 'chen', 'zhou', 'wang', 'classA', 'classB', 'mom']
CN = {'林晓': 'lin', '陈瑶': 'chen', '周明远': 'zhou', '王老师': 'wang', '同学甲': 'classA', '同学乙': 'classB', '林母': 'mom'}
REF_DIR = Path('D:/v11/characters')
MODELS = Path('D:/GitHub/facefusion/.assets/models')
FF = Path('D:/v11/.tools/ffmpeg/ffmpeg.exe')
N = 14650; SW, SH = 768, 432
THR = 0.36

opt = ort.SessionOptions(); opt.intra_op_num_threads = 4; opt.inter_op_num_threads = 1; opt.log_severity_level = 4
det = ort.InferenceSession(str(MODELS / 'yoloface_8n.onnx'), providers=['CPUExecutionProvider'], sess_options=opt)
rec = ort.InferenceSession(str(MODELS / 'arcface_w600k_r50.onnx'), providers=['CPUExecutionProvider'], sess_options=opt)
DIN = det.get_inputs()[0].name; RIN = rec.get_inputs()[0].name


def detect(frame, size=640, score=0.3):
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
    from facefusion.face_helper import apply_nms
    idx = list(apply_nms(boxes, sc.tolist(), score, 0.4))
    return [boxes[i] for i in idx], [float(sc[i]) for i in idx], [lms[i] for i in idx]


def embed(frame, lm5):
    crop, _ = warp_face_by_face_landmark_5(frame, lm5, 'arcface_112_v2', (112, 112))
    x = (crop / 127.5 - 1)[:, :, ::-1].transpose(2, 0, 1).astype(np.float32)[None]
    v = rec.run(None, {RIN: x})[0].ravel()
    return v / np.linalg.norm(v)


def main():
    refs = []
    for k in KNOWN:
        im = cv.imdecode(np.fromfile(str(REF_DIR / k / (k + '.png')), np.uint8), 1)
        im = cv.copyMakeBorder(im, 96, 96, 96, 96, cv.BORDER_REPLICATE)
        b, s, l = detect(im)
        i = int(np.argmax([(q[2] - q[0]) * (q[3] - q[1]) for q in b]))
        refs.append(embed(im, l[i]))
    REF = np.array(refs)
    print('参考脸就绪', flush=True)

    faces = {}
    for s in range(len(ROWS)):
        p = W / f'核查/逐帧人脸/镜{s:03d}.json'
        if not p.exists():
            continue
        for fr in json.loads(p.read_text('utf-8-sig')):
            if fr[1]:
                faces[fr[0]] = fr[1]
    print('有脸帧数', len(faces), flush=True)

    cmd = [str(FF), '-v', 'error', '-nostdin', '-threads', '3', '-i', str(FILM), '-an',
           '-vf', f'scale={SW}:{SH}:flags=area', '-fps_mode', 'passthrough',
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    per = {}
    for i in range(N):
        bs = proc.stdout.read(SW * SH * 3)
        if len(bs) < SW * SH * 3:
            break
        if i not in faces:
            continue
        g = np.frombuffer(bs, 'u1').reshape(SH, SW, 3)
        res = []
        for f in faces[i]:
            b = f[0]; w = (b[2] - b[0]) * 2.5
            sims = embed(g, np.array(f[2])) @ REF.T
            res.append({'宽': round(float(w), 1), '角色': KNOWN[int(np.argmax(sims))],
                        '相似度': round(float(sims.max()), 3),
                        '各角色': {k: round(float(v), 3) for k, v in zip(KNOWN, sims)}})
        per[i] = res
        if i % 2000 == 0:
            print('帧', i, flush=True)
    proc.stdout.close(); proc.wait()

    out = []
    for s, r in enumerate(ROWS):
        a, b = int(r[2]), int(r[3]); n = b - a + 1
        fr = [per[t] for t in range(a, b + 1) if t in per]
        row = {'镜': s, '素材': r[1], '帧范围': [a, b], '帧数': n, '有脸帧数': len(fr),
               '说话人': r[7] if len(r) > 7 else '', '对白': (r[8] if len(r) > 8 else '')[:18]}
        if not fr:
            row.update({'每帧最高相似度均值': None, '达标率': None, '主要角色': None, '平均脸宽': None})
            out.append(row); continue
        best = [max(x['相似度'] for x in f) for f in fr]
        chars = [max(f, key=lambda x: x['相似度'])['角色'] for f in fr]
        widths = [max(f, key=lambda x: x['相似度'])['宽'] for f in fr]
        want = CN.get(row['说话人'])
        row.update({'每帧最高相似度均值': round(float(np.mean(best)), 3),
                    '达标率': round(float(np.mean([x > THR for x in best])), 3),
                    '主要角色': max(set(chars), key=chars.count),
                    '平均脸宽': round(float(np.mean(widths)), 1),
                    '期望角色': want})
        if want:
            ws = [max(x['各角色'][want] for x in f) for f in fr]
            row['期望角色相似度均值'] = round(float(np.mean(ws)), 3)
            row['期望角色达标率'] = round(float(np.mean([x > THR for x in ws])), 3)
        out.append(row)
    (W / '核查/身份复核_逐脸.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), 'utf8')
    print('完成', flush=True)
    bad = [x for x in out if x['达标率'] is not None and x['达标率'] < 0.5]
    bad.sort(key=lambda x: x['达标率'])
    print('== 达标率<0.5 的镜头 ==', len(bad), flush=True)
    for x in bad:
        print(x['镜'], x['素材'], '帧', x['帧范围'], '有脸', x['有脸帧数'], '/', x['帧数'],
              '最高相似度', x['每帧最高相似度均值'], '达标率', x['达标率'], '主要角色', x['主要角色'],
              '脸宽', x['平均脸宽'], '期望', x.get('期望角色'), x.get('期望角色达标率'), '|', x['对白'])


if __name__ == '__main__':
    main()
