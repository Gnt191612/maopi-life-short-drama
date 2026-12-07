# V32：把 V30 本轮直修里裁坏的两个「远景重构图」镜头退回 V29 原画（2026-12-07 逐帧复核发现）。
#   镜21（2007–2104）：裁切窗口跟丢人物，后半段画面只剩窗户和桌子，林晓出画。
#   镜39（3739–3909）：前半段只裁到教学楼（林晓不在画面里），后半段只裁到腿和身体（没有头），3910 帧又跳回远景。
# 从 V29 成片逐帧取原画编码成替换片段（crf 12），接点位置与本轮直修完全相同。
from pathlib import Path
import subprocess, json
import cv2 as cv
E = Path('E:/短剧修复'); W = Path(__file__).resolve().parent; FF = 'D:/v11/.tools/ffmpeg/ffmpeg.exe'
SRC = E / 'V29/成片/毛坯人生，精装朋友圈_人物连戏复核_V29.mp4'
segs = []
for shot, a, b in [(21, 2007, 2105), (39, 3739, 3910)]:
    out = W / f'退回镜{shot:03}.mkv'
    if not out.exists():
        p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
        cap = cv.VideoCapture(str(SRC)); cap.set(cv.CAP_PROP_POS_FRAMES, a)
        for t in range(a, b):
            ok, im = cap.read(); assert ok, t; p.stdin.write(im.tobytes())
        p.stdin.close(); assert p.wait() == 0
    segs.append([a, b, str(out)]); print('镜', shot, a, b, '→', out.name, flush=True)
(W / '定稿' / '退回镜021与039.json').write_text(json.dumps({'片段': segs, '补片': [], '核查': [
    '镜21、镜39：V30 本轮直修的远景重构图裁切坐标错误（人物出画/只剩躯干），退回 V29 原画；远景认不出人的问题以后用人物跟踪重做放大。']}, ensure_ascii=False, indent=1), 'utf8')
