# -*- coding: utf-8 -*-
"""说台词时脸转开的镜头（11-29 用户：「你仔细看他的嘴」——s06_01_0260 陈瑶整段在说话，中间侧身/背对镜头走过时，
模型为了画「嘴在动」把嘴画到了脸颊上）。
按 lines.json 每句台词的时间段，查白模骨架（每 4 帧一份，facing = 脸朝向和相机方向的点积，1 正对、0 正侧、负数背对）
说话人在这段里有多少比例脸是侧过去/背过去的（facing < 0.35）。比例高的镜头：提示词要分段写（脸转开时只听得到声音），
口型同步也要避开这段。用法：python cloud/speak_facing.py [阈值比例，默认 0.2]"""
import os, sys, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'cloud'))
import config
from visible_cast import ID2CID
CID = {v: k for k, v in ID2CID.items()}
TH = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2
rows = []
for tj in sorted(glob.glob(os.path.join(ROOT, 'dist', 'cloud_pack', 's*_*_*', 'task.json'))):
    td = os.path.dirname(tj); lp = os.path.join(td, 'lines.json')
    if not os.path.exists(lp): continue
    t = json.load(open(tj, encoding='utf-8')); f0 = t['frames'][0]
    for ln in json.load(open(lp, encoding='utf-8')):
        c = ln.get('cid')
        if not ln.get('onscreen') or c not in CID or c in t.get('face_hidden', []): continue
        a, b = f0 + int(ln['start'] * 24), f0 + int((ln['start'] + ln['dur']) * 24)
        tot = away = 0; spans = []
        for f in range(a, min(b, t['frames'][1]) + 1):
            p = os.path.join(config.RENDERS, t['segment'], 'pose_%04d.json' % f)
            if not os.path.exists(p): continue
            q = [x for x in json.load(open(p)).get('people', []) if x.get('person_id') == CID[c]]
            if not q or 'facing' not in q[0]: continue
            tot += 1
            if q[0]['facing'] < 0.35: away += 1; spans.append(f - f0)
        if tot and away / tot >= TH:
            rows.append((t['id'], c, away / tot, '%.1f~%.1f 秒' % (spans[0] / 24, spans[-1] / 24)))
for r in rows: print('%s %s 说话时 %.0f%% 脸转开（%s）' % (r[0], r[1], r[2] * 100, r[3]))
print('共 %d 处' % len(rows))
