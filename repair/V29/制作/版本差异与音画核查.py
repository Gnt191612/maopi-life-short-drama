# V29 音画核查：比对 V11（最早整片）与 V28（当前基线）逐镜画面与音轨差异。
# 目的：找出「画面被替换、音轨没动」的镜头 —— 这些是口型与声音不吻合的首要嫌疑。
# 只读旧版本，全部结果写到 V29/制作/核查/。
from pathlib import Path
import sys, json, csv, subprocess
import numpy as np

E = Path('E:/短剧修复')
W = E / 'V29/制作'
FF = Path('D:/v11/.tools/ffmpeg/ffmpeg.exe')
V11 = E / 'V11/成片/毛坯人生，精装朋友圈_全片额发跳动修复_V11.mp4'
V28 = next((E / 'V28/成片').glob('*V28.mp4'))
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
N = 14650
W_, H_ = 320, 180


def video_small(p):
    cmd = [str(FF), '-v', 'error', '-nostdin', '-threads', '2', '-i', str(p), '-an',
           '-vf', f'scale={W_}:{H_}:flags=area,format=gray', '-fps_mode', 'passthrough',
           '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    a = np.frombuffer(raw, 'u1')
    assert a.size == N * W_ * H_, (a.size, N * W_ * H_)
    return a.reshape(N, H_, W_)


def audio_env(p, sr=16000):
    cmd = [str(FF), '-v', 'error', '-nostdin', '-threads', '2', '-i', str(p), '-vn', '-ac', '1',
           '-ar', str(sr), '-f', 's16le', '-']
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(raw, 'i2').astype('f4') / 32768.0
    spf = sr / 24.0
    env = np.zeros(N, 'f4')
    for i in range(N):
        s = int(round(i * spf)); e = int(round((i + 1) * spf))
        seg = x[s:e]
        env[i] = float(np.sqrt(np.mean(seg ** 2))) if seg.size else 0.0
    return env


def main():
    print('解码 V11 …', flush=True)
    a11 = video_small(V11)
    print('解码 V28 …', flush=True)
    a28 = video_small(V28)
    print('解码音轨 …', flush=True)
    e11 = audio_env(V11); e28 = audio_env(V28)
    diff = np.abs(a11.astype('i2') - a28.astype('i2')).reshape(N, -1).mean(1)
    rows = []
    for i, r in enumerate(ROWS):
        s, e = int(r[2]), int(r[3])
        dv = float(diff[s:e + 1].mean())
        da = float(np.abs(e11[s:e + 1] - e28[s:e + 1]).mean())
        ea = float(e28[s:e + 1].mean())
        rows.append({'镜': i, '素材': r[1], '帧范围': [s, e], '帧数': e - s + 1,
                     '画面差异': round(dv, 2), '音轨差异': round(da, 5), 'V28音量': round(ea, 4),
                     '说话人': r[7] if len(r) > 7 else '', '对白': r[8] if len(r) > 8 else ''})
    out = {'V11': str(V11), 'V28': str(V28), '逐镜': rows}
    (W / '核查/版本差异V11对V28.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), 'utf8')
    vchg = [x for x in rows if x['画面差异'] > 3.0]
    achg = [x for x in rows if x['音轨差异'] > 0.005]
    print('画面明显变化镜头', len(vchg), '音轨明显变化镜头', len(achg), flush=True)
    sus = [x for x in vchg if x['音轨差异'] <= 0.005]
    print('画面换了但音轨没动（口型嫌疑）', len(sus), flush=True)
    for x in sus:
        print(x['镜'], x['素材'], x['帧范围'], '画面差', x['画面差异'], '音轨差', x['音轨差异'], '说话人', x['说话人'])


if __name__ == '__main__':
    main()
