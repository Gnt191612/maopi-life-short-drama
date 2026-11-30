# -*- coding: utf-8 -*-
"""生成交给 Gemini 的重拍素材包和任务清单（11-29）。
数据：cloud/gemini_tasks.json（人工写：每镜要改什么、提示词）+ cloud/gemini_shots_auto.json（自动：帧数、台词、前后镜头）。
输出：build/gemini_pack/<优先级>_<序号>_<镜头id>/（当前首尾帧、白模参考、定妆照、成片问题截图、前后镜头衔接帧、任务卡.md）
      build/gemini_pack.zip（整包，方便转给 Gemini）、docs/Gemini任务清单.md
用法：python cloud/gemini_pack.py        （改了 gemini_tasks.json 就重跑）"""
import os, sys, json, shutil, re, zipfile
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'story'))
from lines import LINES
J = lambda *p: os.path.join(ROOT, *p)
T = json.load(open(J('cloud', 'gemini_tasks.json'), encoding='utf-8'))
A = json.load(open(J('cloud', 'gemini_shots_auto.json'), encoding='utf-8'))
LT = {a: (b, c, d) for a, b, c, d in LINES}
OUT = J('build', 'gemini_pack'); REAL = J('build', 'cloud_out', 'final_fun', 'real'); KF = J('build', 'cloud_out', 'final_pull', 'kf'); PACK = J('dist', 'cloud_pack')
REF = {'lin': 'canon_lin.jpg', 'zhou': 'canon_zhou.jpg', 'chen': 'canon_chen.jpg', 'wang': 'canon_wang.jpg', 'mom': 'canon_mom.jpg'}
CH = T['characters']
warn = []

def expand(s):
    return re.sub(r'\{(\w+)\}', lambda m: CH[m.group(1)]['en'] if m.group(1) in CH else m.group(0), s or '')

def chars_of(t):
    s = ' '.join([t.get('image_en', ''), t.get('end_en', ''), t.get('video_en', '')])
    found = [k for k in CH if '{%s}' % k in s]
    for k in A[t['id']].get('chars') or []:
        if k in CH and k not in found: found.append(k)
    return found

def frames_of(p, idx):
    c = cv2.VideoCapture(p); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); out = []
    for f in idx:
        f = min(max(0, f if f >= 0 else n + f), n - 1); c.set(cv2.CAP_PROP_POS_FRAMES, f); ok, im = c.read()
        if ok: out.append((f, im))
    return out, n

def grid(items, w=480):
    tiles = []
    for f, im in items:
        im = cv2.resize(im, (w, int(w * im.shape[0] / im.shape[1]))); cv2.rectangle(im, (0, 0), (150, 30), (0, 0, 0), -1)
        cv2.putText(im, 'frame %d' % f, (6, 22), 0, 0.7, (0, 255, 255), 2); tiles.append(im)
    while len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
    return np.vstack([np.hstack(tiles[k:k + 2]) for k in range(0, len(tiles), 2)])

def save(p, im): cv2.imencode(os.path.splitext(p)[1], im)[1].tofile(p)   # 中文路径

def clip_of(tid):
    p = os.path.join(REAL, tid + '.mp4'); return p if os.path.exists(p) else J('build', 'cloud_out', 'pulled_fun', tid + '.mp4')

def card(i, t):
    a = A[t['id']]; sec = a['n'] / 24
    cues = [(c[0] / 24, LT.get(c[1], ('?', '?', '?'))) + (c[1],) for c in a['cues']]
    for q in re.findall(r'"([^"]*[一-鿿][^"]*)"', t.get('video_en', '')):   # 提示词里引用的台词必须和台词表一字不差
        if not any(q == v[1] or q in v[1] for _, v, _ in cues): warn.append('%s 提示词里的台词「%s」不在本镜台词表里' % (t['id'], q))
    for s, v, cid in cues:
        if v[1] not in t.get('video_en', ''): warn.append('%s 台词 %s「%s」没写进视频提示词' % (t['id'], cid, v[1]))
    L = []
    L.append('### %d. `%s`　%s　（优先级 P%d）\n' % (i, t['id'], t['title'], t['pri']))
    L.append('- **成片位置**：%s 起，**%d 帧 = %.1f 秒**（24fps）%s' % (a['t'], a['n'], sec, '；' + t['split'] if t.get('split') else ''))
    L.append('- **首帧处理**：%s' % ('✅ 沿用当前首帧，只重做视频' if t.get('kf_mode') == '沿用' else '✏️ 先重画首帧，验收后再做视频'))
    L.append('- **用户原话**：「%s」' % t['user'])
    L.append('- **问题**：%s' % t['problem'])
    L.append('- **画面人数**：%s' % t['count'])
    L.append('- **镜头运动**：%s' % t['camera'])
    L.append('- **必须保持**：%s' % t['keep'])
    for k, lab in (('prev_note', '衔接上一镜'), ('next_note', '衔接下一镜'), ('lipsync', '口型'), ('alt', '备选')):
        if t.get(k): L.append('- **%s**：%s' % (lab, t[k]))
    if cues:
        L.append('- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：')
        for s, v, cid in cues: L.append('  - 约第 %.1f 秒起，**%s**（%s）：「%s」' % (s, v[0], v[2], v[1]))
    else: L.append('- **台词**：无（只有环境声；生成的声音会被替换，不用管）')
    if t.get('kf_mode') == '沿用':
        L.append('\n**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：\n')
    else:
        L.append('\n**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：%s\n' % t['image'])
    L.append('```text\n%s\n%s. %s. 16:9, 1344x768 or larger.\n```' % (expand(t['image_en']), T['style_en'], T['negative_en']))
    if t.get('end_en'):
        L.append('\n尾帧图（同一地点、同一光线、同一批人）：\n')
        L.append('```text\n%s\n%s. %s. 16:9.\n```' % (expand(t['end_en']), T['style_en'], T['negative_en']))
    L.append('\n**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图%s）：\n' % ('，尾帧 = 尾帧图' if t.get('end_en') else ''))
    tail = ' The whole action happens within the first %.1f seconds; after that the people hold still naturally.' % sec if sec < 7.5 else ''
    L.append('```text\n%s%s\nCamera: %s. %s. 16:9, 24 fps.\n```' % (expand(t['video_en']), tail, {'固定机位': 'static camera'}.get(t['camera'], t['camera']), T['negative_en']))
    L.append('\n**交付文件名**：`%s_kf.png`%s、`%s%s.mp4`\n' % (t['id'], '、`%s_end.png`' % t['id'] if t.get('end_en') else '', t['id'], '_A / _B' if t.get('split') else ''))
    return '\n'.join(L)

if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    shots = sorted(T['shots'], key=lambda t: (t['pri'], A[t['id']]['t'] if len(A[t['id']]['t']) > 6 else '0' + A[t['id']]['t']))
    cards = []
    for i, t in enumerate(shots, 1):
        tid = t['id']; a = A[tid]; d = os.path.join(OUT, 'P%d_%02d_%s' % (t['pri'], i, tid)); os.makedirs(os.path.join(d, '定妆照'))
        for src, name in ((os.path.join(KF, tid + '.png'), '01_当前首帧.png'), (os.path.join(KF, tid + '@end.png'), '02_当前尾帧.png'),
                          (os.path.join(PACK, tid, 'first.png'), '03_白模首帧(构图和站位参考).png'), (os.path.join(PACK, tid, 'end.png'), '04_白模尾帧.png'),
                          (os.path.join(PACK, tid, 'beauty.mp4'), '05_白模动作参考.mp4')):
            if os.path.exists(src): shutil.copy(src, os.path.join(d, name))
        n = a['n']; items, _ = frames_of(clip_of(tid), [int(n * k) for k in (0.05, 0.35, 0.65, 0.95)]); save(os.path.join(d, '06_当前成片的问题(4帧).jpg'), grid(items))
        if a.get('prev'):
            it, _ = frames_of(clip_of(a['prev']), [-1]); it and save(os.path.join(d, '07_前一镜末帧(%s).jpg' % a['prev']), it[0][1])
        if a.get('next'):
            it, _ = frames_of(clip_of(a['next']), [0]); it and save(os.path.join(d, '08_后一镜首帧(%s).jpg' % a['next']), it[0][1])
        for k in chars_of(t): shutil.copy(J('dist', 'cloud_pack', 'refs', REF[k]), os.path.join(d, '定妆照', '%s_%s.jpg' % (CH[k]['name'], k)))
        c = card(i, t); cards.append(c); open(os.path.join(d, '任务卡.md'), 'w', encoding='utf-8').write(c)
    head = open(J('cloud', 'gemini_brief_head.md'), encoding='utf-8').read()
    cast = '\n'.join('| %s | `%s` |' % (v['name'], v['en']) for v in CH.values())
    cond = '\n'.join('- `%s`：%s' % (c['id'], c['note']) for c in T.get('conditional', []))
    idx = '\n'.join('| %d | P%d | `%s` | %s | %s | %d 帧 / %.1f 秒 |' % (i, t['pri'], t['id'], A[t['id']]['t'], t['title'], A[t['id']]['n'], A[t['id']]['n'] / 24) for i, t in enumerate(shots, 1))
    doc = head.replace('{CAST}', cast).replace('{INDEX}', idx).replace('{COND}', cond).replace('{N}', str(len(shots))) + '\n\n## 逐镜头任务卡\n\n' + '\n\n---\n\n'.join(cards) + '\n'
    open(J('docs', 'Gemini任务清单.md'), 'w', encoding='utf-8').write(doc)
    shutil.copy(J('docs', 'Gemini任务清单.md'), os.path.join(OUT, '00_Gemini任务清单.md'))
    z = J('build', 'gemini_pack.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for r, _, fs in os.walk(OUT):
            for f in fs: zf.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), os.path.dirname(OUT)))
    print('素材包 %d 镜 → %s（%.0f MB）' % (len(shots), OUT, os.path.getsize(z) / 2**20))
    for w in warn: print('⚠', w)
