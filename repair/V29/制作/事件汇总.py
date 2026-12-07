# V29 事件汇总：读逐镜跳动核查.json，输出分级清单与统计（只读，输出到 V29/制作/核查/）
from pathlib import Path
import json, csv

E = Path('E:/短剧修复'); OUT = E / 'V29/制作/核查'
ROWS = list(csv.reader(open(E / 'V12/GitHub发布/maopi-life-v12-shotlist.csv', encoding='utf-8-sig')))[1:]
# 已被新换脸处理过的镜头（有 _pre_ff 备份）
BK = {p.stem for p in Path('D:/v11/build/cloud_out/final_fun/real/_pre_ff').glob('*.mp4')}


def main():
    data = json.loads((OUT / '逐镜跳动核查.json').read_text('utf8'))
    tot = {}
    for r in data:
        for k, v in r['事件计数'].items():
            tot[k] = tot.get(k, 0) + v
    print('=== 全片事件合计 ===')
    for k, v in sorted(tot.items(), key=lambda z: -z[1]):
        print(f'  {k}: {v}')
    print('  合计', sum(tot.values()))

    shots = [r for r in data if r['事件']]
    shots.sort(key=lambda r: -sum(r['事件计数'].values()))
    print(f'\n=== 有事件的镜头 {len(shots)} / {len(data)} ===')
    print('镜号  素材              帧数  有脸  主角色  相似  达标   身份跳变 位置抖动 尺寸跳变 相似骤降  已换脸')
    for r in shots[:45]:
        c = r['事件计数']
        print(f"{r['镜']:4d}  {r['素材']:<16}  {r['帧数']:4d}  {r['有脸帧数']:4d}  {str(r['主角色']):<7} "
              f"{r['主角色平均相似度']:.2f}  {r['达标率']:.2f}   {c.get('身份跳变',0):6d} {c.get('位置抖动',0):6d} "
              f"{c.get('尺寸跳变',0):6d} {c.get('相似度骤降',0):6d}   {'是' if r['素材'] in BK else '否'}")

    print('\n=== 身份不符镜头（主角色平均相似度<0.36 或达标率<0.25）===')
    bad = [r for r in data if r['有脸帧数'] > 0 and (r['主角色平均相似度'] < 0.36 or r['达标率'] < 0.25)]
    bad.sort(key=lambda r: r['主角色平均相似度'])
    for r in bad:
        print(f"  镜{r['镜']:3d} {r['素材']:<16} 帧{r['帧范围'][0]}-{r['帧范围'][1]} 有脸{r['有脸帧数']:4d} "
              f"主角色{str(r['主角色']):<7} 相似{r['主角色平均相似度']:.3f} 达标{r['达标率']:.2f} "
              f"{'已换脸' if r['素材'] in BK else '未换脸'}")

    print('\n=== 未换脸镜头在成片里的身份表现 ===')
    for r in data:
        if r['素材'] not in BK:
            print(f"  镜{r['镜']:3d} {r['素材']:<16} 有脸帧{r['有脸帧数']:4d}/{r['帧数']:4d} "
                  f"主角色{str(r['主角色']):<7} 相似{r['主角色平均相似度']:.3f} 达标{r['达标率']:.2f} 事件{sum(r['事件计数'].values())}")
    (OUT / '事件分级清单.json').write_text(json.dumps(
        {'合计': tot, '有事件镜头': [{'镜': r['镜'], '素材': r['素材'], '事件计数': r['事件计数'],
                                 '已换脸': r['素材'] in BK} for r in shots],
         '身份不符镜头': [{'镜': r['镜'], '素材': r['素材'], '主角色': r['主角色'],
                      '相似度': r['主角色平均相似度'], '达标率': r['达标率'],
                      '已换脸': r['素材'] in BK} for r in bad]}, ensure_ascii=False, indent=1), 'utf8')
    print('\n已写 事件分级清单.json')


if __name__ == '__main__':
    main()
