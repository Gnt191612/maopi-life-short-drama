# -*- coding: utf-8 -*-
"""全片逐镜头统一长相（本地 GPU，FaceFusion 版，11-28 起替代自制的 face_unify.py）
用户：「这样一直不统一靠你来审查也不是长久之计」→ 换用成熟开源项目 FaceFusion（github.com/facefusion/facefusion，OpenRAIL-AS）：
256 像素的 hyperswap 换脸、遮挡蒙版（手和头发挡脸时不乱贴）、人脸修复、表情还原。
多人镜头按角色逐个换：在参考帧里检测人脸 → 用白模骨架的头部位置认出每张脸是谁（和 face_unify 同一套）→
FaceFusion「参考脸」模式只换这张脸（整段按相似度跟踪），上一个角色的输出作为下一个角色的输入。
安装：git clone https://github.com/facefusion/facefusion D:/GitHub/facefusion，建 .venv 装 requirements（onnxruntime-gpu[cuda,cudnn]）；
路径可用环境变量 V11_FACEFUSION 指定。模型第一次运行时由 FaceFusion 自己下载（facefusion-assets 公开发布）。
用法：python cloud/face_fusion.py <结果目录（含 real/<任务id>.mp4）> [任务id前缀 ...]  原地替换 mp4，原片备份到 real/_pre_ff/"""
import os, sys, json, glob, shutil, subprocess
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import config
from insightface.app import FaceAnalysis
PACK = os.path.join(ROOT, 'dist', 'cloud_pack')
FF = os.environ.get('V11_FACEFUSION', r'D:\GitHub\facefusion'); FFPY = os.path.join(FF, '.venv', 'Scripts', 'python.exe')
MODEL = os.environ.get('V11_FF_MODEL', 'inswapper_128')
app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'], allowed_modules=['detection', 'landmark_3d_68']); app.prepare(ctx_id=-1, det_size=(640, 640))   # 只在 9 帧里找人脸，CPU 足够；CUDA 版要多占 3G 提交内存，和 FaceFusion 子进程叠加会撑爆

def canon(c):
    for n in ('canonface_%s.jpg' % c, 'canon_%s.jpg' % c):
        p = os.path.join(PACK, 'refs', n)
        if os.path.exists(p): return p

def heads_at(tk, f):
    """白模骨架里第 f 帧（取最近的一份，每 4 帧一份）各角色鼻子的位置（0～1）"""
    from visible_cast import ID2CID
    for d in range(0, 9):
        for g in (f - d, f + d):
            p = os.path.join(config.RENDERS, tk['segment'], 'pose_%04d.json' % g)
            if os.path.exists(p):
                return {ID2CID[q['person_id']]: (q['pose_keypoints_2d'][0] / 960, q['pose_keypoints_2d'][1] / 540)
                        for q in json.load(open(p)).get('people', []) if ID2CID.get(q['person_id']) and q['pose_keypoints_2d'][2] > 0}
    return {}

def plan(mp4, tk, chars):
    """选一帧人脸最多的当参考帧，返回 (相对帧号, [(左起第几张脸, 角色)])"""
    cap = cv2.VideoCapture(mp4); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); best = (-1, None, None)
    for i in np.linspace(n * 0.05, n * 0.95, 19).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, im = cap.read()
        if not ok: continue
        fs = sorted([f for f in app.get(im) if f.det_score >= 0.4 and f.bbox[2] - f.bbox[0] >= 24], key=lambda f: f.bbox[0])   # FaceFusion 的 left-right 也按框的左边排
        if len(fs) > best[0]: best = (len(fs), int(i), (fs, im.shape))
    if best[0] <= 0: return None, []
    k, (fs, shp) = best[1], best[2]; h, w = shp[:2]
    if len(chars) == 1:   # 单人镜头：最大的脸是主角
        return k, [(max(range(len(fs)), key=lambda j: fs[j].bbox[2] - fs[j].bbox[0]), chars[0])]
    hd = heads_at(tk, tk['frames'][0] + k); pairs = []
    for j, f in enumerate(fs):
        cx, cy = (f.bbox[0] + f.bbox[2]) / 2 / w, (f.bbox[1] + f.bbox[3]) / 2 / h
        for c, (x, y) in hd.items():
            if c in chars: pairs.append((((cx - x) ** 2 + (cy - y) ** 2) ** 0.5, j, c))
    pairs.sort(); used_j, used_c, out = set(), set(), []
    for d, j, c in pairs:
        if j in used_j or c in used_c or d > 0.22: continue   # 离白模位置超过画面 22% 的不认
        out.append((j, c)); used_j.add(j); used_c.add(c)
    # 11-29 s02_01_1021：林晓凑在陈瑶耳边，两张脸框重叠一大半，换林晓时贴上去的脸把旁边陈瑶的脸也盖成了林晓。
    # 两张脸重叠（中心距 < 较宽者的 0.9 倍）时只换更正面的那张（|yaw| 小的），侧脸那张保留原样（之后 profile_restore 也会还原侧脸）
    yaw = lambda j: abs(float(fs[j].pose[1])) if fs[j].pose is not None else 0.0
    cen = lambda j: ((fs[j].bbox[0] + fs[j].bbox[2]) / 2, (fs[j].bbox[1] + fs[j].bbox[3]) / 2, fs[j].bbox[2] - fs[j].bbox[0])
    drop = set()
    for a in range(len(out)):
        for b in range(a + 1, len(out)):
            (xa, ya, wa), (xb, yb, wb) = cen(out[a][0]), cen(out[b][0])
            if ((xa - xb) ** 2 + (ya - yb) ** 2) ** 0.5 < 0.9 * max(wa, wb): drop.add(out[a][0] if yaw(out[a][0]) > yaw(out[b][0]) else out[b][0])
    if drop: print('  重叠的脸只换正面那张，跳过：%s' % ', '.join(c for j, c in out if j in drop), flush=True); OVERLAP.add(tk['id'])
    return k, [(j, c) for j, c in out if j not in drop]

def free_commit_gb():
    """本机还能提交的内存（物理内存 + 页面文件余量），GB"""
    import ctypes
    class MS(ctypes.Structure):
        _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                    ('ullTotalPhys', 'ullAvailPhys', 'ullTotalPageFile', 'ullAvailPageFile', 'ullTotalVirtual', 'ullAvailVirtual', 'ullAvailExtendedVirtual')]
    m = MS(); m.dwLength = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ullAvailPageFile / 2 ** 30

NO_OCCLUSION = {'s01_01_0676'}
OVERLAP = set()   # 有重叠人脸的镜头：蒙版加 region（只换这张脸的皮肤和五官），方框里挨着的别人的脸不被盖（11-29 s02_01_1021 陈瑶的脸渗到林晓脸上）
def run_ff(src, tgt, out, k, pos, single=False, tid=''):
    import time
    for i in range(60):   # 提交内存不足 5G 就等（11-28：耗尽后整个系统起不来新进程）；等 30 分钟还不够就报失败，留给云端做
        if free_commit_gb() >= 5: break
        if i == 0: print('  可用提交内存 %.1fG，等其他程序释放……' % free_commit_gb(), flush=True)
        time.sleep(30)
    else:
        print('  内存一直不够，跳过', flush=True); return False
    nv = glob.glob(os.path.join(FF, '.venv', 'Lib', 'site-packages', 'nvidia', '*', 'bin'))   # pip 装的 CUDA/cuDNN 运行库（onnxruntime-gpu[cuda,cudnn]）
    env = dict(os.environ); env['PATH'] = os.pathsep.join([os.path.dirname(config.FFMPEG)] + nv + [env.get('PATH', '')])
    # 11-29 用户：换脸不像、脸在飘/抽动。对比（s01_01_0348 和标准脸相似度）：hyperswap_1b 0.55 → inswapper_128 + 512 像素 + 修复 80 为 0.81
    # 飘/抽动：参考脸模式在转头时判断「不是同一人」就跳过，同一镜头里换上/没换上来回跳 → 单人镜头改 one（每帧都换最大的脸），多人镜头放宽参考距离
    sel = ['--face-selector-mode', 'one'] if single else ['--face-selector-mode', 'reference', '--face-selector-order', 'left-right',
           '--reference-frame-number', str(k), '--reference-face-position', str(pos), '--reference-face-distance', '0.6']
    # 11-29：多人镜头参考距离曾放宽到 0.85，几乎任何脸都算「同一人」——s02_01_1021 先把陈瑶换成陈瑶，换林晓时陈瑶的脸也被当成林晓又盖了一层。
    # 不同人之间距离一般 >0.8，同一人转头 0.4～0.6 → 收紧到 0.6
    mask = ['box'] if tid in NO_OCCLUSION else (['box', 'occlusion', 'region'] if tid in OVERLAP else ['box', 'occlusion'])   # 嘴上糊了东西的镜头：不保护遮挡物，干净的脸盖过去（s01_01_0676 牙膏）
    cmd = [FFPY, os.path.join(FF, 'facefusion.py'), 'headless-run', '--source-paths', src, '--target-path', tgt, '--output-path', out,
           '--processors', 'face_swapper', 'face_enhancer', '--face-swapper-model', MODEL, '--face-swapper-pixel-boost', '512x512', '--face-enhancer-blend', '80',
           '--face-detector-score', '0.35'] + sel + ['--face-mask-types'] + mask + ['--face-occluder-model', 'many'] + ['--execution-providers', 'cuda', '--output-video-quality', '92',
           '--execution-thread-count', '2', '--video-memory-strategy', 'moderate']   # 省内存：11-28 默认设置跑全片时把本机提交内存耗尽（「页面文件太小」，连 PowerShell 都起不来）
    r = subprocess.run(cmd, cwd=FF, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0 or not os.path.exists(out): print('  FaceFusion 失败', r.stdout[-600:], r.stderr[-600:], flush=True); return False
    return True

def process(real, tid):
    mp4 = os.path.join(real, tid + '.mp4'); tj = os.path.join(PACK, tid, 'task.json')
    if not os.path.exists(tj): return '没有任务'
    tk = json.load(open(tj, encoding='utf-8'))
    if tk.get('still_insert'): return '静物特写，跳过'
    bk = os.path.join(real, '_pre_ff', tid + '.mp4')
    if os.path.exists(bk): return '已处理'
    chars = [c for c in dict.fromkeys(tk.get('characters', []) + tk.get('others', []) + tk.get('end_cast', [])) if canon(c)]
    if not chars: return '没有角色'
    k, todo = plan(mp4, tk, chars)
    if not todo: return '没找到能认的脸'
    os.makedirs(os.path.dirname(bk), exist_ok=True); shutil.copy(mp4, bk); cur = bk; done, fail = [], []
    for j, (pos, c) in enumerate(todo):
        out = os.path.join(real, '_pre_ff', '%s_%d_%s.mp4' % (tid, j, c))
        if run_ff(canon(c), cur, out, k, pos, single=len(todo) == 1 and len(chars) == 1, tid=tid): cur = out; done.append('%s(左起第%d张)' % (c, pos + 1))
        else: fail.append(c)
    if not done: os.remove(bk); return '失败，原片不动：%s' % ', '.join(fail)   # 失败不留备份，下次重跑
    shutil.copy(cur, mp4)
    for f in glob.glob(os.path.join(real, '_pre_ff', tid + '_*.mp4')): os.remove(f)
    return '参考帧 %d，换了 %s%s' % (k, ', '.join(done), ('；失败：' + ', '.join(fail)) if fail else '')

if __name__ == '__main__':
    real = os.path.abspath(os.path.join(sys.argv[1], 'real')); pre = sys.argv[2:]   # 绝对路径：FaceFusion 以它自己的目录为工作目录运行，相对路径会找不到（11-28 试跑三次全失败）
    for mp4 in sorted(glob.glob(os.path.join(real, 's*_*_*.mp4'))):
        tid = os.path.basename(mp4)[:-4]
        if pre and not any(tid.startswith(x) for x in pre): continue
        print(tid, process(real, tid), flush=True)
    print('FACE FUSION DONE', flush=True)
