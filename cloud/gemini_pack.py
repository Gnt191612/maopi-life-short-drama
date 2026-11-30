# -*- coding: utf-8 -*-
"""生成交给 Gemini 的重拍素材包和任务清单（11-29 建，11-30 重写：逐镜对照白模、按片段校验台词时长）。
数据：cloud/gemini_tasks.json（人工写）+ cloud/gemini_shots_auto.json（自动：帧数、台词、前后镜头）+ assets/audio/meta.json（台词真实时长）。
输出：build/gemini_pack/<优先级>_<序号>_<镜头id>/（当前首尾帧、白模参考、定妆照、成片问题截图、前后镜头衔接帧、任务卡.md）
      build/gemini_pack.zip、docs/Gemini任务清单.md
校验（有问题打印 ⚠，必须清零再交给 Gemini）：提示词里的台词与台词表一字不差且分进了正确的片段；按配音时长每句能在片段内、8 秒内说完；
      {角色} 占位符都有定妆照；片段帧范围首尾相接、覆盖整个镜头。
用法：python cloud/gemini_pack.py"""
import os, sys, json, shutil, re, zipfile
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'story'))
from lines import LINES
J = lambda *p: os.path.join(ROOT, *p)
T = json.load(open(J('cloud', 'gemini_tasks.json'), encoding='utf-8'))
A = json.load(open(J('cloud', 'gemini_shots_auto.json'), encoding='utf-8'))
META = json.load(open(J('assets', 'audio', 'meta.json'), encoding='utf-8'))
LT = {a: (b, c, d) for a, b, c, d in LINES}
OUT = J('build', 'gemini_pack'); REAL = J('build', 'cloud_out', 'final_fun', 'real'); KF = J('build', 'cloud_out', 'final_pull', 'kf'); PACK = J('dist', 'cloud_pack')
CH = T['characters']; warn = []
clean = lambda s: re.sub(r'\[[a-z]+\]', '', s)   # 配音里的 [laughter] 之类标记不进提示词

def chars_in(*ss):
    s = ' '.join(x or '' for x in ss); found = []
    for m in re.finditer(r'\{(\w+)\}', s):
        k = m.group(1)
        if k not in CH: warn.append('未知角色占位符 {%s}' % k)
        elif CH[k]['ref'] not in [CH[f]['ref'] for f in found]: found.append(k)
    return found

def _desc(k):   # 「Name (描述)」：描述放括号里，嵌进句子主语也清楚（11-30）
    en = CH[k]['en']; head, _, rest = en.partition(', ')
    return '%s (%s)' % (head, rest) if rest and head[:1].isupper() else en
expand = lambda s: re.sub(r'\{(\w+)\}', lambda m: _desc(m.group(1)) if m.group(1) in CH else m.group(0), s or '')

def frames_of(p, idx):
    c = cv2.VideoCapture(p); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); out = []
    for f in idx:
        f = min(max(0, f if f >= 0 else n + f), n - 1); c.set(cv2.CAP_PROP_POS_FRAMES, f); ok, im = c.read()
        if ok: out.append((f, im))
    return out

def grid(items, w=480):
    tiles = []
    for f, im in items:
        im = cv2.resize(im, (w, int(w * im.shape[0] / im.shape[1]))); cv2.rectangle(im, (0, 0), (150, 30), (0, 0, 0), -1)
        cv2.putText(im, 'frame %d' % f, (6, 22), 0, 0.7, (0, 255, 255), 2); tiles.append(im)
    while len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
    return np.vstack([np.hstack(tiles[k:k + 2]) for k in range(0, len(tiles), 2)])

save = lambda p, im: cv2.imencode(os.path.splitext(p)[1], im)[1].tofile(p)   # 中文路径
clip_of = lambda tid: next((p for p in (os.path.join(REAL, tid + '.mp4'), J('build', 'cloud_out', 'pulled_fun', tid + '.mp4')) if os.path.exists(p)), None)
BASE = {'kf': '01_当前首帧.png', 'grey': '03_白模首帧(构图和站位参考).png', 'prev': None, 'none': None}

def lines_for(t, a, c):
    """本片段要说的台词：[(片段内起始秒, 说话人, 文本, 预计时长)]"""
    out = []; f0, f1 = c['frames']
    for fr, cid, spk, txt, emo in a['cues']:
        if cid in t.get('offscreen', []): continue   # 画外的人说的（如画外笑声），不用画面里的人对口型
        dur = META[cid]['dur']; split = (t.get('line_split') or {}).get(cid)
        if split:   # 一句长台词按停顿拆到两个片段：时长按字数比例分
            pieces = [(split[0], split[1]), (split[2], split[3])]; total = sum(len(p[1]) for p in pieces)
            assert clean(txt).replace(' ', '') == ''.join(p[1] for p in pieces), '%s %s 拆分后拼不回原句' % (t['id'], cid)
            for name, piece in pieces:
                if name == c['name']: out.append((0.3, spk, piece, dur * len(piece) / total))
        elif f0 <= fr <= f1: out.append(((fr - f0) / 24, spk, clean(txt), dur))
    return out

def card(i, t, folder):
    a = A[t['id']]; n = a['n']; L = []
    clips = t['clips']; cov = [c['frames'] for c in clips]
    if cov[0][0] != 0 or cov[-1][1] != n - 1 or any(cov[k][1] + 1 != cov[k + 1][0] for k in range(len(cov) - 1)): warn.append('%s 片段帧范围没有首尾相接覆盖 0～%d' % (t['id'], n - 1))
    L.append('### %d. `%s`　%s　（优先级 P%d）\n' % (i, t['id'], t['title'], t['pri']))
    L.append('- **首帧处理**：%s' % ('✅ 沿用当前首帧（错误出在视频阶段），直接做第 2 步' if t['kf_mode'] == '沿用' else '✏️ 先做第 1 步改图，交 Claude 验收后再做视频'))
    L.append('- **成片位置**：%s 起，**%d 帧 = %.1f 秒**（24fps）；生成 %d 条视频%s' % (a['t'], n, n / 24, len(clips), '（%s）' % '、'.join(c['name'] for c in clips) if len(clips) > 1 else ''))
    L.append('- **用户原话**：「%s」' % t['user'])
    L.append('- **问题**：%s' % t['problem'])
    L.append('- **画面人数**：%s' % t['count'])
    L.append('- **镜头运动**：%s' % t['camera'])
    L.append('- **必须保持**：%s' % t['keep'])
    for k, lab in (('prev_note', '衔接上一镜'), ('next_note', '衔接下一镜'), ('split_note', '分段衔接'), ('lipsync', '口型'), ('attach_note', '上传说明'), ('alt', '备选')):
        if t.get(k): L.append('- **%s**：%s' % (lab, t[k]))
    # 第 1 步（避坑 71：参考图编辑常常「加人」而不是「换人」→ 每张图写死人数）
    BASES = {'kf': '01_当前首帧.png', 'grey': '03_白模首帧(构图和站位参考).png', 'prev': '07_前一镜末帧(%s).jpg' % a.get('prev'), 'end': '02_当前尾帧.png'}
    parts = t.get('image_parts') or ([{'label': '', 'base': t.get('image_base', 'kf'), 'people': t.get('people'), 'en': t['image_en']}] if t.get('image_en') else [])
    if t.get('end_en'): parts.append({'label': 'END', 'base': 'kf', 'people': t.get('people'), 'en': t['end_en']})
    if t.get('people') is None: warn.append('%s 没写画面人数 people' % t['id'])
    if t['kf_mode'] == '重画' and parts:
        L.append('\n**第 1 步　改首帧图**：%s\n' % t['image'])
        for pt in parts:
            refs = chars_in(pt['en']); ups = ([BASES[pt['base']]] if pt['base'] != 'none' else []) + ['定妆照/%s_%s.jpg' % (CH[k]['name'], CH[k]['ref'][6:-4]) for k in refs]
            for u in ups:
                if not os.path.exists(os.path.join(folder, u)): warn.append('%s 第 1 步要上传的 %s 不在素材包里' % (t['id'], u))
            title = {'': '首帧', 'A': 'A 段首帧', 'B': 'B 段首帧', 'END': '尾帧（另出一张）'}[pt['label']]
            L.append('%s — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：%s\n' % (title, '；'.join('image %d = `%s`' % (k + 1, u) for k, u in enumerate(ups))))
            cnt = '\nPeople: exactly %d %s in the image; do not add anyone - only edit or replace the existing people.' % (pt['people'], 'person' if pt['people'] == 1 else 'people') if pt.get('people') else ''
            L.append('```text\n%s%s\nStyle: %s 16:9, at least 1344x768.\nAvoid: %s.\n```' % (expand(pt['en']), cnt, T['style_en'], T['avoid_en']))
        names = ['`%s_kf.png`' % t['id']] if any(p['label'] in ('', 'A') for p in parts) else []
        names += ['`%s_kf_B.png`' % t['id']] if any(p['label'] == 'B' for p in parts) else []
        names += ['`%s_end.png`' % t['id']] if t.get('end_en') else []
        L.append('交回：%s%s\n' % ('、'.join(names), '（首帧沿用 `01_当前首帧.png`，只交尾帧）' if not any(p['label'] in ('', 'A') for p in parts) else ''))
    else:
        L.append('\n**第 1 步**：跳过，首帧直接用素材包里的 `01_当前首帧.png`。\n')
    has_kf = any(p['label'] in ('', 'A') for p in parts) and t['kf_mode'] == '重画'
    # 第 2 步（避坑 59：背景以首帧为准；避坑 74：移动镜头配尾帧）
    for c in clips:
        f0, f1 = c['frames']; sec = (f1 - f0 + 1) / 24; nm = c['name']
        for s, spk, txt, dur in lines_for(t, a, c):
            if txt not in c['video_en']: warn.append('%s%s 台词「%s」没写进这一段的视频提示词' % (t['id'], nm, txt))
            if s + dur > min(sec, 8) + 0.05: warn.append('%s%s 台词「%s…」约 %.1f～%.1f 秒，超出片段 %.1f 秒/8 秒' % (t['id'], nm, txt[:8], s, s + dur, sec))
        for q in re.findall(r'"([^"]*[一-鿿][^"]*)"', c['video_en']):
            if not any(q == x[2] for x in lines_for(t, a, c)): warn.append('%s%s 提示词里的「%s」不是这一段该说的台词' % (t['id'], nm, q))
        if re.search(r'face (clearly|fully) visible|eyes? (turn )?red', c['video_en']): warn.append('%s%s 视频提示词含禁用写法（避坑 121）' % (t['id'], nm))
        first = ('第 1 步验收通过的图（`%s_kf.png`）' % t['id'] if has_kf else '`01_当前首帧.png`') if c is clips[0] else '上一段视频的最后一帧'
        if nm == 'B1': first = '第 1 步的 B 段首帧（`%s_kf_B.png`）' % t['id']
        end = ''
        if len(clips) == 1 and t.get('end_en'): end = '；尾帧 = `%s_end.png`（工具支持首尾帧时上传；不支持就只用首帧，提示词已写明结尾画面）' % t['id']
        if len(clips) == 1 and t.get('end_use') == 'current': end = '；尾帧 = `02_当前尾帧.png`（已核对可用；工具支持首尾帧时上传）'
        hold = '\nTiming: everything above happens within the first %.1f seconds; after that the people stay natural and still until the end.' % sec if sec < 7.6 else ''
        cnt = '\nPeople: exactly %d %s throughout; nobody enters or leaves the frame.' % (t['people'], 'person' if t['people'] == 1 else 'people') if t.get('people') and nm not in ('A1',) else ''
        keep = '\nConsistency: the location, lighting and everyone\'s hair, glasses and clothes stay exactly as in the first frame%s.' % (' and the end frame' if end else '')
        L.append('\n**第 2 步　图生视频%s**（%.1f 秒有效，生成 8 秒即可）：首帧 = %s%s\n' % (' · ' + nm + ' 段' if nm else '', sec, first, end))
        L.append('```text\n%s%s%s%s\nStyle: %s 16:9, 24 fps.\nAvoid: %s.\n```' % (c['video_en'], hold, cnt, keep, T['style_en'], T['avoid_en']))
        L.append('交回：`%s%s.mp4`' % (t['id'], '_' + nm if nm else ''))
    return '\n'.join(L)

if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    key = lambda t: (t['pri'], A[t['id']]['t'].zfill(7))
    shots = sorted(T['shots'], key=key); cards = []; nclip = 0
    for i, t in enumerate(shots, 1):
        tid = t['id']; a = A[tid]; d = os.path.join(OUT, 'P%d_%02d_%s' % (t['pri'], i, tid)); os.makedirs(os.path.join(d, '定妆照'))
        for src, name in ((os.path.join(KF, tid + '.png'), '01_当前首帧.png'), (os.path.join(KF, tid + '@end.png'), '02_当前尾帧.png'),
                          (os.path.join(PACK, tid, 'first.png'), '03_白模首帧(构图和站位参考).png'), (os.path.join(PACK, tid, 'end.png'), '04_白模尾帧.png'),
                          (os.path.join(PACK, tid, 'beauty.mp4'), '05_白模动作参考.mp4')):
            if os.path.exists(src): shutil.copy(src, os.path.join(d, name))
        save(os.path.join(d, '06_当前成片的问题(4帧).jpg'), grid(frames_of(clip_of(tid), [int(a['n'] * k) for k in (0.05, 0.35, 0.65, 0.95)])))
        for k, idx, lab in (('prev', -1, '07_前一镜末帧'), ('next', 0, '08_后一镜首帧')):
            if a.get(k) and clip_of(a[k]):
                it = frames_of(clip_of(a[k]), [idx]); it and save(os.path.join(d, '%s(%s).jpg' % (lab, a[k])), it[0][1])
        for k in chars_in(t.get('image_en'), t.get('end_en'), *[p['en'] for p in t.get('image_parts') or []], *[c['video_en'] for c in t['clips']]) or [c for c in a.get('chars') or [] if c in CH]:
            shutil.copy(J('dist', 'cloud_pack', 'refs', CH[k]['ref']), os.path.join(d, '定妆照', '%s_%s.jpg' % (CH[k]['name'], CH[k]['ref'][6:-4])))
        for k in a.get('chars') or []:   # 本镜出场角色的定妆照都放进去（视频阶段也可当参考）
            if k in CH: shutil.copy(J('dist', 'cloud_pack', 'refs', CH[k]['ref']), os.path.join(d, '定妆照', '%s_%s.jpg' % (CH[k]['name'], CH[k]['ref'][6:-4])))
        c = card(i, t, d); cards.append(c); nclip += len(t['clips']); open(os.path.join(d, '任务卡.md'), 'w', encoding='utf-8').write(c)
    head = open(J('cloud', 'gemini_brief_head.md'), encoding='utf-8').read()
    cast = '\n'.join('| %s | `%s` |' % (v['name'] + ('（睡觉）' if k == 'lin_bed' else ''), v['en']) for k, v in CH.items())
    cond = '\n'.join('- `%s`：%s' % (c['id'], c['note']) for c in T.get('conditional', []))
    idx = '\n'.join('| %d | P%d | %s | `%s` | %s | %s | %.1f 秒 / %d 条 |' % (i, t['pri'], '✅沿用' if t['kf_mode'] == '沿用' else '✏️重画', t['id'], A[t['id']]['t'], t['title'], A[t['id']]['n'] / 24, len(t['clips'])) for i, t in enumerate(shots, 1))
    nre = sum(t['kf_mode'] == '重画' for t in shots)
    doc = (head.replace('{CAST}', cast).replace('{INDEX}', idx).replace('{COND}', cond).replace('{N}', str(len(shots)))
           .replace('{NCLIP}', str(nclip)).replace('{NREDRAW}', str(nre)).replace('{NREUSE}', str(len(shots) - nre)))
    doc += '\n\n## 逐镜头任务卡\n\n' + '\n\n---\n\n'.join(cards) + '\n'
    open(J('docs', 'Gemini任务清单.md'), 'w', encoding='utf-8').write(doc); shutil.copy(J('docs', 'Gemini任务清单.md'), os.path.join(OUT, '00_Gemini任务清单.md'))
    z = J('build', 'gemini_pack.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for r, _, fs in os.walk(OUT):
            for f in fs: zf.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), os.path.dirname(OUT)))
    print('素材包 %d 镜 / %d 条视频（重画首帧 %d 镜）→ %s（%.0f MB）' % (len(shots), nclip, nre, OUT, os.path.getsize(z) / 2**20))
    print('校验：%s' % ('全部通过' if not warn else '%d 个问题' % len(warn)))
    for w in warn: print('⚠', w)
