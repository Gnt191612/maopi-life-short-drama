# -*- coding: utf-8 -*-
"""跟拍/环绕镜头的白模尾帧（本地运行，免费；11-28）：按原机位渲镜头最后一帧 1920×1080 → dist/cloud_pack/<id>/end.png，
并按骨架数据算出最后一帧里入画的人、看得见脸的人，写进 task.json 的 end_cast / face_visible_end。
云端 keyframes.py --end 给它出写实尾帧 kf/<id>@end.png，video_h3.py 把它当 last_frame（首尾帧都钉住）。
原因（踩坑 91）：只有首帧时，跟拍镜头一移出首帧范围模型就自己编——s01_01_0577 白模机位几乎不动，视频却一路推进成望不到头的大通铺，
还复制出三个陈瑶；1174 变大通铺，1244 变满屋人的自习室。深度/姿态强度加到 0.6/1.0 也拉不回来。
不覆盖 first.png（首帧已审过）。用法：python cloud/make_endframes.py [id,id,...]（默认全部 track/arc）"""
import os, sys, json, glob, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'cloud'))
import config
from visible_cast import ID2CID, MIN_KP
PACK = os.path.join(ROOT, 'dist', 'cloud_pack')
END_FIX = {   # 人工核对尾帧后的修正（骨架判断不准的）
    's01_01_0577': {'end_cast': ['chen'], 'face_visible_end': []},   # 陈瑶坐在后排书桌前，人小、被床梯挡住大半，骨架点数不够
}

def end_people(seg, f1):
    """最后一帧（取镜头结尾最近的一份骨架数据）：入画的人 {cid: 看得见脸}；没有数据返回 None"""
    for f in range(f1, f1 - 9, -1):
        p = os.path.join(config.RENDERS, seg, 'pose_%04d.json' % f)
        if not os.path.exists(p): continue
        out = {}
        for q in json.load(open(p)).get('people', []):
            kp = q['pose_keypoints_2d']; un = q.get('unoccluded', [1] * 18)
            ok = lambda i: kp[i * 3 + 2] > 0 and un[i]
            if sum(ok(i) for i in range(18)) < MIN_KP: continue
            c = ID2CID.get(q['person_id'], 'extra%d' % q['person_id'])
            out[c] = bool(q.get('facing', 1) > -0.35 and ok(0) and (ok(14) or ok(15)))
        return out
    return None

MAXF = 262   # 和 video_h3.py 一致
def grid(n): return max(5, n + (5 - n % 17) % 17)
def seg_bounds(n24):
    """video_h3 分段时每段最后一帧的相对帧号（最后一段除外）：分段的长镜头在这些帧也要钉一张写实锚点（11-28 s08_01_0288：
    447 帧分两段，尾帧只管第二段，第一段没有约束、首帧里又没有林晓，结尾就成了三个人、林晓卷发过胖）"""
    s, out = 0, []
    while s < n24 - 1:
        n = grid(min(MAXF, n24 - s))
        if n > MAXF: n = MAXF - 17
        if s + n < n24: out.append(s + n - 1)
        s += n - 1
    return out

def cam_motion(td):
    """白模运镜幅度：深度视频首尾两帧的平均差（0～255）。<15 是机位几乎不动的跟拍（video_h3 用 Pika，20 步的运镜优势用不上，11-28 省预算）"""
    import cv2, numpy as np
    c = cv2.VideoCapture(os.path.join(td, 'depth.mp4')); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); fr = []
    for i in (0, n - 1):
        c.set(cv2.CAP_PROP_POS_FRAMES, i); ok, im = c.read(); fr.append(cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (320, 180)).astype(np.float32))
    return round(float(np.abs(fr[1] - fr[0]).mean()), 1)

def main():
    ids = [x for x in sys.argv[1].split(',') if x] if len(sys.argv) > 1 else None
    by_seg = {}
    for tj in sorted(glob.glob(os.path.join(PACK, 's*_*_*', 'task.json'))):
        t = json.load(open(tj, encoding='utf-8'))
        if (ids and t['id'] not in ids) or (not ids and t.get('move') not in ('track', 'arc')): continue
        by_seg.setdefault(t['segment'], []).append((tj, t))
    for seg, jobs in by_seg.items():
        blend = os.path.join(config.SHOTS, seg + '.blend')
        if not os.path.exists(blend): print('没有片段工程', seg); continue
        tmp = os.path.join(PACK, '_end_' + seg)
        mids = {t['id']: [t['frames'][0] + b for b in seg_bounds(t['n'])] if (t.get('cam_motion', 99) >= 15 or t.get('end_frame')) else [] for _, t in jobs}
        subprocess.run([config.BLENDER, '-b', blend, '--factory-startup', '-P', os.path.join(ROOT, 'cloud', 'render_first.py'), '--', tmp] +
                       sorted({str(f) for _, t in jobs for f in [t['frames'][1]] + mids[t['id']]}), env=config.blender_env(), capture_output=True)
        for tj, t in jobs:
            t['mids'] = []   # 分段接缝锚点：白模 mid_####.png + 那一帧入画/看得见脸的人
            for f in mids[t['id']]:
                src = os.path.join(tmp, 'first_%04d.png' % f)
                if not os.path.exists(src): print('锚点没渲出来', t['id'], f); continue
                shutil.copy(src, os.path.join(os.path.dirname(tj), 'mid_%04d.png' % f)); mp = end_people(seg, f) or {}
                t['mids'].append({'frame': f, 'cast': sorted(c for c in mp if not c.startswith('extra')), 'extras': sum(1 for c in mp if c.startswith('extra')),
                                  'face': sorted(c for c, v in mp.items() if v and not c.startswith('extra'))})
            if not t['mids']: t.pop('mids')
            src = os.path.join(tmp, 'first_%04d.png' % t['frames'][1])
            if not os.path.exists(src): print('尾帧没渲出来', t['id']); continue
            shutil.copy(src, os.path.join(os.path.dirname(tj), 'end.png'))
            ep = end_people(seg, t['frames'][1])
            if ep is not None:
                t['end_cast'] = sorted(c for c in ep if not c.startswith('extra'))
                t['end_extras'] = sum(1 for c in ep if c.startswith('extra'))
                t['face_visible_end'] = sorted(c for c, v in ep.items() if v and not c.startswith('extra'))
            t.update(END_FIX.get(t['id'], {})); t['cam_motion'] = cam_motion(os.path.dirname(tj))
            if True:
                json.dump(t, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('END', t['id'], t.get('end_cast'), '脸', t.get('face_visible_end'), '接缝锚点', [(m['frame'], m['cast']) for m in t.get('mids', [])], flush=True)
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    main()
