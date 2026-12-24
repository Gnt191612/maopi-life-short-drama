# -*- coding: utf-8 -*-
"""镜头内跳变/猛推的时间重映射（11-29 用户：4:41「衔接发生了严重的画面扭曲与快进」、9:18「这一帧前后出现场景人物的突然变动」）。
不能直接剪短（台词和配乐按原帧数对齐），所以去掉坏帧段后，把留下的段落用运动补偿插帧（ffmpeg minterpolate）平滑慢放补回原帧数。
配置 retime_fix.json：{镜头id: [[起帧, 止帧(含), 输出帧数], ...]}，帧号是镜头内的序号（从 0 起）；各段输出帧数之和必须等于镜头原帧数。
在 face_fusion / profile_restore 之后跑：python cloud/retime_fix.py <结果目录>
原视频备份到 real/_pre_retime/<id>.mp4；结果目录的视频比备份新（被重新换脸覆盖过）就以它为新原片，否则从备份重算（可重复跑）。
跑完要用 refresh_shots.py 刷新这些镜头的帧，并把 seam_fix.json 里这些镜头的跳点删掉（跳变段已经不存在）。"""
import os, sys, json, shutil, subprocess, tempfile, hashlib
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); import config

def frames(p):
    c = cv2.VideoCapture(p); return int(c.get(cv2.CAP_PROP_FRAME_COUNT))

def digest(path):
    with open(path, 'rb') as source:
        return hashlib.sha256(source.read()).hexdigest()

def seg(src, a, b, m, out):
    k = m / (b - a + 1)   # 慢放倍数（>1 变慢）
    vf = 'trim=start_frame=%d:end_frame=%d,setpts=(PTS-STARTPTS)*%.6f,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,trim=end_frame=%d,setpts=PTS-STARTPTS' % (a, b + 1, k, m)
    subprocess.run([config.FFMPEG, '-v', 'error', '-y', '-i', src, '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], check=True)
    n = frames(out)
    if n < m:   # minterpolate 末尾偶尔少一两帧：补最后一帧
        subprocess.run([config.FFMPEG, '-v', 'error', '-y', '-i', out, '-vf', 'tpad=stop_mode=clone:stop=%d' % (m - n), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out + '.pad.mp4'], check=True)
        os.replace(out + '.pad.mp4', out)

def run(res, tid, plan, source_hash=None):
    real = os.path.join(res, 'real'); cur = os.path.join(real, tid + '.mp4'); bak_d = os.path.join(real, '_pre_retime'); os.makedirs(bak_d, exist_ok=True)
    bak = os.path.join(bak_d, tid + '.mp4')
    new_source = not os.path.exists(bak) or os.path.getmtime(cur) > os.path.getmtime(bak) + 1
    if source_hash:
        current_hash = digest(cur)
        new_source = current_hash == source_hash
        stamp = bak + '.output.sha256'
        if not new_source:
            if not os.path.isfile(stamp) or not os.path.isfile(bak): return None
            with open(stamp, encoding='ascii') as f:
                if f.read().strip() != current_hash or digest(bak) != source_hash: return None
    if new_source: shutil.copy2(cur, bak)
    n = frames(bak); assert sum(p[2] for p in plan) == n, '%s 各段输出帧数之和 %d ≠ 原帧数 %d' % (tid, sum(p[2] for p in plan), n)
    tmp = tempfile.mkdtemp(); parts = []
    for i, (a, b, m) in enumerate(plan):
        o = os.path.join(tmp, '%d.mp4' % i); seg(bak, a, b, m, o); parts.append(o)
    lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join("file '%s'\n" % p.replace('\\', '/') for p in parts))
    out = os.path.join(tmp, 'out.mp4')
    subprocess.run([config.FFMPEG, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], check=True)
    count = frames(out)
    if count != n: raise ValueError('%s 输出帧数 %d，应为 %d' % (tid, count, n))
    shutil.copy2(out, cur); os.utime(bak, None)   # 备份时间戳刷新，下次不会把结果误当新原片
    if source_hash:
        with open(stamp, 'w', encoding='ascii') as f: f.write(digest(cur))
    shutil.rmtree(tmp); return n, count

if __name__ == '__main__':
    res = sys.argv[1]; cfg = json.load(open(os.path.join(HERE, 'retime_fix.json'), encoding='utf-8'))
    for tid, plan in cfg.items():
        if tid.startswith('_'): continue
        if sys.argv[2:] and tid not in sys.argv[2:]: continue
        counts = run(res, tid, plan, cfg.get('_原片哈希', {}).get(tid))
        print(tid, '原 %d 帧 → %d 帧' % counts if counts else '素材已换版，跳过旧剪点', flush=True)
