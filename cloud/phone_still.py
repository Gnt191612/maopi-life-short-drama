# -*- coding: utf-8 -*-
"""手机屏幕特写的最终做法（11-29 成片自审：逐帧对齐贴字在 6 个手机镜头里全部出错——ECC 收敛到扭曲透视，
画面里切出白色斜块、留下拇指形的灰影、屏幕外的墙被刷白）。
手机特写的写实首帧是照白模首帧画的，屏幕位置几乎一样，白模的插入机位又挂在手机上（屏幕在画面里不动），所以不需要逐帧对齐：
 1. 白模界面变化的那几帧（评论一条条出现）用 Blender 按 1920×1080 渲出来，切出屏幕（screen_mask 的外接框）
 2. 去掉白模里的手指（肤色像素用屏幕底色补），亮度换算到写实屏幕的亮度，贴进写实首帧的屏幕框
 3. 写实首帧里的手指、拇指（肤色）留在屏幕前面
 4. 每一帧取当时的界面，再做 still_insert 的手持晃动 → <结果>/real/<id>.mp4
用法：python cloud/phone_still.py <结果目录> [镜头id ...]（默认 postfix_text.json 的 phone 清单）"""
import os, sys, json, glob, subprocess, shutil, tempfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import config, still_insert
from phone_screen_fix import screen_mask
PACK = os.path.join(ROOT, 'dist', 'cloud_pack'); W, H = 1344, 768
LINES_ONLY = {'s07_03_0023', 's10_00_0586'}
WIDE_SKIN = {'s05_01_0090'}   # 拇指颜色淡，要用更宽的肤色判定；其他镜头背景有暖色木头，宽判定会把木头当手   # 写实首帧里手大面积压在屏幕上、手机比白模窄：只覆盖文字行

def frames(p):
    c = cv2.VideoCapture(p); out = []
    while True:
        ok, f = c.read()
        if not ok: return out
        out.append(f)

def skin(im, smin=40):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = (((hsv[..., 0] < 25) | (hsv[..., 0] > 165)) & (hsv[..., 1] > smin) & (hsv[..., 2] > 40)).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))

# 朋友圈配图（11-29 用户：「朋友圈中的图片没有加载出来」——白模里配图是灰色/绿色方块）：从片子里取剧情对得上的画面
#   镜头 → (取自哪个视频, 取第几成的帧, 裁剪框 x0,y0,x1,y1 占画面比例)
_PF = os.path.join(ROOT, 'build', 'cloud_out', 'pulled_fun')
_DESK = (os.path.join(_PF, 's02_01_0539.mp4'), 0.6, (0.0, 0.42, 0.34, 1.0))     # 图书馆窗台摆拍：书 + 拉花咖啡 + 眼镜（评论「这拉花太好看了」）
PHOTOS = {'s03_01_0023': _DESK, 's05_01_0090': _DESK,
          's09_01_0707': (os.path.join(_PF, 's09_01_0001.mp4'), 0.85, (0.05, 0.0, 0.85, 1.0)),   # 深夜素颜自拍
          's10_00_0586': (os.path.join(_PF, 's10_00_0502.mp4'), 0.5, (0.30, 0.22, 0.72, 1.0))}   # 「原图，没滤镜」：三人草坪合影

def photo_of(tid):
    if tid not in PHOTOS: return None
    p, k, (a, b, c, d) = PHOTOS[tid]; cap = cv2.VideoCapture(p); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * k))
    ok, f = cap.read()
    if not ok: return None
    h, w = f.shape[:2]; return f[int(h * b):int(h * d), int(w * a):int(w * c)]

def paste_photo(scr, bgc, photo):
    """在白模屏幕截图里找配图占位方块（和底色不同、颜色均匀、接近矩形的最大一块），把照片按「铺满裁切」贴进去；返回 (新图, 方块框) 或 (原图, None)"""
    diff = (np.abs(scr.astype(np.int16) - bgc.astype(np.int16)).max(2) > 10).astype(np.uint8)
    blur = cv2.blur(scr.astype(np.float32), (9, 9)); uni = (np.abs(scr.astype(np.float32) - blur).max(2) < 6).astype(np.uint8)
    m = cv2.morphologyEx(diff & uni, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); best = None
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a > 0.03 * scr.shape[0] * scr.shape[1] and a > 0.8 * w * h and (best is None or a > best[4]): best = (x, y, w, h, a)
    if best is None: return scr, None
    x, y, w, h, _ = best; ph, pw = photo.shape[:2]; s = max(w / pw, h / ph)
    big = cv2.resize(photo, (int(pw * s) + 1, int(ph * s) + 1), interpolation=cv2.INTER_AREA); oy, ox = (big.shape[0] - h) // 2, (big.shape[1] - w) // 2
    out = scr.copy(); out[y:y + h, x:x + w] = big[oy:oy + h, ox:ox + w]; return out, (x, y, w, h)

def states(G):
    """白模界面变化的帧（评论出现）：只看屏幕左边 70%（白模拇指在右边晃，会被误当成界面变化），变化后要稳定 6 帧才算"""
    sigs = []
    for g in G:
        s = screen_mask(g, False); h, w = g.shape[:2]
        if s is None: sigs.append(None); continue
        x0, y0, x1, y1 = bbox(s); x1 = x0 + int((x1 - x0) * 0.7)
        crop = g[y0:y1, x0:x1]; sk = cv2.dilate(skin(crop), np.ones((15, 15), np.uint8)) > 0
        sigs.append(cv2.resize(((cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY) < 120) & ~sk).astype(np.float32), (48, 64)))
    out, cur = [0], sigs[0]
    for i in range(1, len(sigs)):
        if sigs[i] is None or cur is None: continue
        if np.abs(sigs[i] - cur).mean() > 0.005 and all(sigs[j] is not None and np.abs(sigs[j] - sigs[i]).mean() < 0.006 for j in range(i, min(len(sigs), i + 6))):
            out.append(i); cur = sigs[i]
    return out

def render(seg, absframes, tmp):
    subprocess.run([config.BLENDER, '-b', os.path.join(config.SHOTS, seg + '.blend'), '--factory-startup', '-P', os.path.join(HERE, 'render_first.py'), '--', tmp] +
                   [str(f) for f in absframes], env=config.blender_env(), capture_output=True)
    return {f: cv2.imread(os.path.join(tmp, 'first_%04d.png' % f)) for f in absframes}

def bbox(m):
    ys, xs = np.nonzero(m); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def make(res, tid):
    t = json.load(open(os.path.join(PACK, tid, 'task.json'), encoding='utf-8')); n = t['n']; f0 = t['frames'][0]
    kf = cv2.resize(cv2.imread(os.path.join(ROOT, 'build', 'cloud_out', 'kf_review', tid + '.png')), (W, H), interpolation=cv2.INTER_AREA)
    G = frames(os.path.join(PACK, tid, 'beauty.mp4')); st = states(G)
    tmp = tempfile.mkdtemp(); hi = render(t['segment'], [f0 + s for s in st], tmp); shutil.rmtree(tmp, ignore_errors=True)
    shots = {}; box0 = None; pboxes = {}; photo = photo_of(tid)
    for s in st:
        g = hi.get(f0 + s)
        if g is None: continue
        g = cv2.resize(g, (1920, 1080))
        if box0 is None:   # 屏幕框只用第一个状态的（插入机位挂在手机上，屏幕在画面里不动；后面的帧被拇指挡住会把框算小）
            m = screen_mask(g, False)
            if m is None: continue
            box0 = bbox(m)
        x0, y0, x1, y1 = box0; scr = g[y0:y1, x0:x1].copy()
        sk = cv2.dilate(skin(scr), np.ones((21, 21), np.uint8)) > 0   # 白模拇指连指甲、阴影一起去掉
        bgc = np.median(scr[~sk].reshape(-1, 3), axis=0); scr[sk] = bgc          # 白模手指 → 屏幕底色
        dark = (cv2.cvtColor(scr, cv2.COLOR_BGR2GRAY) < 150).astype(np.uint8)       # 文字以外的暗色块（手指阴影、指甲）也抹掉：文字是细笔画，块大的不是字
        nd, ld, sd, _ = cv2.connectedComponentsWithStats(cv2.dilate(dark, np.ones((3, 3), np.uint8)))
        near = cv2.dilate(sk.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0   # 只抹挨着白模手指的暗块（阴影、指甲），文字不动（11-29：抹掉了「静一静」「精装朋友圈」里的字）
        for k in range(1, nd):
            if sd[k, cv2.CC_STAT_AREA] > 1500 and (near & (ld == k)).any(): scr[ld == k] = bgc
        shots[s] = (scr, (x0 * W / 1920, y0 * H / 1080, x1 * W / 1920, y1 * H / 1080), bgc)
        if photo is not None: pboxes[s] = paste_photo(scr, bgc, photo)[1]   # 配图占位方块的位置（屏幕截图坐标）
    if not shots: return '没有界面帧'
    _, (X0, Y0, X1, Y1), _ = shots[min(shots)]
    X0, Y0, X1, Y1 = int(round(X0)) + 2, int(round(Y0)), int(round(X1)) - 2, int(round(Y1))   # 往里收 2 像素，留住写实屏幕的黑边
    region = np.zeros((H, W), bool); region[max(0, Y0):min(H, Y1), max(0, X0):min(W, X1)] = True
    ksk0 = skin(kf, 22 if tid in WIDE_SKIN else 40); nn, lab, stt, _ = cv2.connectedComponentsWithStats(ksk0)   # 首帧手指用更宽的肤色判定（淡色的指腹、指节也算，11-29 拇指被切出直边）
    ksk0 = np.isin(lab, [k for k in range(1, nn) if stt[k, cv2.CC_STAT_AREA] > 3000]).astype(np.uint8)   # 只留手指这种大块肤色，屏幕上偏暖的乱码笔画不算
    ksk = ksk0 > 0   # 界面一直贴到手指边（外扩时手指外面留一圈首帧的阴影，像贴纸描边，11-29）（贴回的屏幕不能紧贴手指边缘，否则留白边）
    region &= ~ksk
    hsv = cv2.cvtColor(kf, cv2.COLOR_BGR2HSV)
    real_bg = np.median(kf[region & (hsv[..., 1] < 60)].reshape(-1, 3), axis=0) if tid in LINES_ONLY else np.median(kf[region].reshape(-1, 3), axis=0)
    # 只贴在写实首帧真正的屏幕上：和屏幕底色相近、而且不鲜艳（草地、手、袖子饱和度高）的连通块，补上文字留下的洞
    # （11-29：写实首帧里手机比白模窄，按白模框硬贴会盖住手和草地；用四角重新定位试过，找错位置更糟）
    klab = cv2.cvtColor(kf, cv2.COLOR_BGR2LAB).astype(np.float32); blab = cv2.cvtColor(np.uint8([[real_bg]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
    lines_mode = tid in LINES_ONLY
    cand =((np.linalg.norm(klab - blab, axis=2) < 28) & ((hsv[..., 1] < 60) if lines_mode else True) & region).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    nc, lc, sc, _ = cv2.connectedComponentsWithStats(cand)
    if nc > 1:
        scrm = (lc == 1 + int(np.argmax(sc[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        ff = scrm.copy(); cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 1)   # 补洞
        scrm = scrm | (1 - ff)
        region &= cv2.erode(scrm, np.ones((5, 5), np.uint8)).astype(bool)
    if lines_mode:   # 只覆盖有字的那几行（所有界面状态的文字行合起来），手、袖子、草地完全不碰
        band = np.zeros((H, W), np.uint8)
        for scr, _, bgc in shots.values():
            dk = (np.abs(scr.astype(np.int16) - bgc.astype(np.int16)).max(2) > 60).astype(np.uint8)
            dk[:int(0.04 * dk.shape[0])] = 0; dk[:, int(0.8 * dk.shape[1]):] = 0   # 顶部状态栏、右侧 20%（图标、拇指位置）不算文字
            dk = cv2.resize(dk, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_NEAREST)
            sub = band[max(0, Y0):min(H, Y1), max(0, X0):min(W, X1)]; sub |= dk[:sub.shape[0], :sub.shape[1]]
        band = cv2.dilate(band, cv2.getStructuringElement(cv2.MORPH_RECT, (41, 21)))
        region[:, X0 + int(0.8 * (X1 - X0)):] = False   # 文字都在屏幕左侧，右侧不碰（0586 右上角是草地）
        for pb in pboxes.values():   # 配图位置也要覆盖
            if pb:
                sx, sy = (X1 - X0) / shots[min(shots)][0].shape[1], (Y1 - Y0) / shots[min(shots)][0].shape[0]
                band[max(0, Y0 + int(pb[1] * sy)):Y0 + int((pb[1] + pb[3]) * sy), max(0, X0 + int(pb[0] * sx)):X0 + int((pb[0] + pb[2]) * sx)] = 1
        region &= band.astype(bool)
    gray = cv2.cvtColor(kf, cv2.COLOR_BGR2GRAY).astype(np.float32)   # 写实手机右侧黑边框（最暗的竖条）：贴图不越过它（所有镜头，11-29 0707 盖到了手腕）
    xs_ = np.arange(X0 + (X1 - X0) // 2, min(W, X1 + 40)); colm = gray[max(0, Y0):min(H, Y1), xs_].mean(0)
    region[:, int(xs_[int(np.argmin(colm))]) - 4:] = False
    a = cv2.GaussianBlur(region.astype(np.float32), (0, 0), 1.5)
    a = a * (1 - cv2.GaussianBlur(ksk0.astype(np.float32), (0, 0), 2.5))   # 手指边缘柔和过渡，手指本身保留首帧
    a = a[..., None]
    bases = {}
    for s, (scr, _, bgc) in shots.items():
        tile = cv2.resize(scr, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA).astype(np.float32)
        tile = tile * ((real_bg + 1) / (bgc.astype(np.float32) + 1))                       # 亮度、色温换算到写实屏幕
        pb = pboxes.get(s)
        if pb:   # 配图：照片铺进占位方块（屏幕亮度换算之后再贴，照片保持本来的颜色，只略降对比，像屏幕上的图）
            sx, sy = tile.shape[1] / scr.shape[1], tile.shape[0] / scr.shape[0]
            x, y, w, h = int(pb[0] * sx), int(pb[1] * sy), max(1, int(pb[2] * sx)), max(1, int(pb[3] * sy))
            ph, pw = photo.shape[:2]; k = max(w / pw, h / ph); big = cv2.resize(photo, (int(pw * k) + 1, int(ph * k) + 1), interpolation=cv2.INTER_AREA).astype(np.float32)
            oy, ox = (big.shape[0] - h) // 2, (big.shape[1] - w) // 2
            tile[y:y + h, x:x + w] = big[oy:oy + h, ox:ox + w][:tile.shape[0] - y, :tile.shape[1] - x] * 0.92 + 12
        tile = cv2.GaussianBlur(tile, (0, 0), 0.6) + np.random.default_rng(1).normal(0, 1.5, tile.shape)   # 轻微柔化 + 颗粒，像拍出来的屏幕
        full = kf.astype(np.float32).copy(); full[max(0, Y0):min(H, Y1), max(0, X0):min(W, X1)] = tile[max(0, -Y0):(min(H, Y1) - Y0), max(0, -X0):(min(W, X1) - X0)]
        bases[s] = np.clip(kf * (1 - a) + full * a, 0, 255).astype(np.uint8)
    keys = sorted(bases)
    out = os.path.join(res, 'real', tid + '.mp4'); d = tempfile.mkdtemp()
    for s in keys: cv2.imwrite(os.path.join(d, 'state_%04d.png' % s), bases[s])
    still_insert.make_seq(lambda i: bases[max(k for k in keys if k <= i)], out, n, (W, H), float(t.get('tremor', 2)))
    shutil.rmtree(d, ignore_errors=True)
    return '界面 %d 个状态（第 %s 帧变化）' % (len(keys), ','.join(map(str, keys)))

if __name__ == '__main__':
    res = sys.argv[1]; ids = sys.argv[2:] or json.load(open(os.path.join(HERE, 'postfix_text.json'), encoding='utf-8'))['phone']
    for tid in ids: print(tid, make(res, tid), flush=True)
