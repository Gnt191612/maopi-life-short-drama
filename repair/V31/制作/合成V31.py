# V31：把三条修改线合到一起（2026-12-07）。
#   V29 = V28 + 镜23（16 帧，图书馆放书接点）            —— 作为底片
#   镜127 两帧同期局部（14332–14333，林晓嘴颌滞后）      —— V30/制作/镜127正式定稿.json（基于 V29 定稿，未曾合成出片）
#   V30 本轮直修 9 镜（21 22 27 28 36 39 41 60 102）    —— V30/制作/本轮直修/采用.json（当时以 V28 为底，缺了镜23、镜127）
# 三者改动帧互不重叠。音轨完全不动（发行音轨包哈希逐包核对）。
# 用法：python 合成V31.py 预编 | 正式
from pathlib import Path
import sys, json, os, hashlib

work = Path(__file__).resolve().parent
root = work.parent
project = root.parent
sys.path.insert(0, str(project / 'V17/制作'))
import versionreview as version, master17 as master

BASE = project / 'V29/成片/毛坯人生，精装朋友圈_人物连戏复核_V29.mp4'
OUT = root / '成片' / '毛坯人生，精装朋友圈_三线合并复核_V31.mp4'
PLANS = [project / 'V30/制作/镜127正式定稿.json', project / 'V30/制作/本轮直修/采用.json']


def read(p):
    return json.loads(Path(p).read_text('utf-8-sig'))


def write(p, data):
    p = Path(p); tmp = p.with_suffix(p.suffix + '.暂存')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), 'utf8'); os.replace(tmp, p)


def digest(p):
    return hashlib.file_digest(open(p, 'rb'), 'sha256').hexdigest()


def run():
    mode = sys.argv[1] if len(sys.argv) > 1 else '预编'
    assert mode in ('预编', '正式')
    (root / '成片').mkdir(parents=True, exist_ok=True)
    for lib in (version.b, version.m, version.r):
        lib.HERE = work; lib.ROOT = root; lib.V = BASE; lib.MOV = OUT
    version.config(30, BASE, work, project / 'V29')   # 校验 V29 成片哈希，并定位 V29 的合成清单（缓存镜头）
    total = set()
    for f in PLANS:
        z = read(f)
        for start, stop, path in z['片段']:
            assert 0 <= start < stop <= 14650 and master.c.length(Path(path)) == stop - start, path
            frames = set(range(start, stop)); assert total.isdisjoint(frames), f'片段区间交叠 {start}–{stop}'; total |= frames
        for group in z['补片']:
            for row in read(group):
                t = int(row['帧']); assert t not in total, f'帧号交叠 {t}'; assert Path(row['文件']).is_file(), row['文件']; total.add(t)
    write(work / ('预编清单.json' if mode == '预编' else '正式采用清单.json'),
          {'模式': mode, '定稿': [str(p) for p in PLANS], 'V29': str(BASE), 'V29校验': master.sha, '去重后实改帧数': len(total)})
    print('合并后实改帧数', len(total), flush=True)
    master.build(PLANS, mode == '预编')
    if mode == '正式':
        report = work / '成片核验.json'; res = read(report)
        res['V29校验'] = res.pop('V16校验'); res['V31校验'] = res.pop('V17校验')
        assert res['全片帧数'] == 14650 and res['实改画面帧数'] == len(total), (res['全片帧数'], res['实改画面帧数'], len(total))
        assert res['发行音轨时间戳和包哈希全部一致'] == 28615 and res['全片画面时间戳逐帧一致'] and res['完整音画解码通过']
        assert res['V29校验'] == master.sha and digest(OUT) == res['V31校验']
        write(report, res); (work / 'V31成片.sha256').write_text(res['V31校验'] + '  ' + OUT.name + '\n', 'utf8')
        print('正式音画通过', OUT, res['V31校验'], flush=True)


if __name__ == '__main__':
    run()
