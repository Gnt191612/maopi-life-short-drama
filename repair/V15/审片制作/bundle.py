from master import D,ROOT
import json,sys
entries={'侧颊':('林晓在图书馆外低头时，用同镜原拍恢复下颌与衣领间的轮廓。',['人物前段/林晓右颊残影.json']),
'中段':('还原陈瑶低头时的眼镜和额发，以及周明远说话和微笑时的唇齿动作。',['人物中段/交付/补片.json']),
'尾段一':('将林晓的台词移至下脸外，修复周明远说起录取通知时牙列缩入嘴角。',['人物后段/完稿105/清单.json','人物后段/完稿121/清单.json'])}
for name,(note,paths) in entries.items():
 out=[str(ROOT/p) for p in paths];assert all(Path(p).is_file() for p in out) if False else all((ROOT/p).is_file() for p in paths)
 (D/f'交片{name}.json').write_text(json.dumps({'局部清单':out,'说明':[note]},ensure_ascii=False),'utf8')

