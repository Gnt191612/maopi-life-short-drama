# V32 合成：把 V32/制作/定稿/*.json 里的补片贴到 V31 成片上，音轨完全不动，输出 V32 成片。
# 用法：python 合成V32.py 预编 | 正式 [定稿.json ...]
from pathlib import Path
import sys, json, os, hashlib
import cv2 as cv, numpy as np

work = Path(__file__).resolve().parent
root = work.parent
project = root.parent
sys.path.insert(0, str(project / 'V17/制作'))
import versionreview as version, master17 as master


def read(p):
    return json.loads(Path(p).read_text('utf-8-sig'))


def write(p, data):
    p = Path(p); payload = json.dumps(data, ensure_ascii=False, indent=1)
    tmp = p.with_suffix(p.suffix + '.暂存'); tmp.write_text(payload, 'utf8'); os.replace(tmp, p)


def digest(p):
    return hashlib.file_digest(open(p, 'rb'), 'sha256').hexdigest()


def run():
    mode = sys.argv[1] if len(sys.argv) > 1 else '预编'
    assert mode in ('预编', '正式')
    old, mov, _, prior = version.setup(32)
    version.config(32, old, work, prior)
    paths = [Path(p) for p in sys.argv[2:]] or sorted((work / '定稿').glob('*.json'))
    assert paths, '没有定稿清单'
    total = set()
    for f in paths:
        z = read(f)
        for start, stop, path in z['片段']:
            assert 0 <= start < stop <= 14650 and master.c.length(Path(path)) == stop - start, path
            frames = range(start, stop)
            assert total.isdisjoint(frames), f'片段区间交叠 {start}–{stop}'
            total.update(frames)
        for group in z['补片']:
            g = Path(group); items = read(g)
            items = items if isinstance(items, list) else items['补片']
            for row in items:
                t = int(row['帧']); png = Path(row['文件'])
                if not png.is_absolute():
                    png = (g.parent / png).resolve()
                im = cv.imdecode(np.fromfile(png, np.uint8), cv.IMREAD_COLOR); assert im is not None, png
                h, w = im.shape[:2]; x, y = int(row['x']), int(row['y'])
                assert 0 <= x < x + w <= 1920 and 0 <= y < y + h <= 1080 and 0 <= t < 14650, (t, x, y, w, h)
                assert t not in total, f'帧号交叠 {t}'
                total.add(t)
    plan = {'模式': mode, '定稿': [str(p) for p in paths], 'V31': str(old), 'V31校验': master.sha,
            '去重后实改帧数': len(total)}
    write(work / ('预编清单.json' if mode == '预编' else '正式采用清单.json'), plan)
    print('补片帧数', len(total), flush=True)
    master.build(paths, mode == '预编')
    if mode == '正式':
        report = work / '成片核验.json'; res = read(report)
        if 'V16校验' in res:
            res['V31校验'] = res.pop('V16校验'); res['V32校验'] = res.pop('V17校验')
        assert res['全片帧数'] == 14650 and res['实改画面帧数'] == len(total), (res['全片帧数'], res['实改画面帧数'], len(total))
        assert res['发行音轨时间戳和包哈希全部一致'] == 28615 and res['全片画面时间戳逐帧一致'] and res['完整音画解码通过']
        assert res['V31校验'] == master.sha and digest(mov) == res['V32校验']
        write(report, res)
        (work / 'V32成片.sha256').write_text(res['V32校验'] + '  ' + mov.name + '\n', 'utf8')
        print('正式音画通过', mov, res['V32校验'], flush=True)


if __name__ == '__main__':
    run()
