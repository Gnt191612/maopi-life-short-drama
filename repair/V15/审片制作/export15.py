from master import *
import time,os
src=ROOT/'人物前段/前段最终补充.json'
for trial in range(120):
 if src.is_file():
  try:
   rr=json.loads(src.read_text('utf8'));assert len(rr)>10 and all((src.parent/r['文件']).is_file() for r in rr);break
  except (ValueError,AssertionError):pass
 time.sleep(1)
else:raise RuntimeError('缺少前段最终补片')
(D/'交片轮廓.json').write_text(json.dumps({'局部清单':[str(src)],'说明':['用本地原拍恢复转头时受下颌带动的床架外缘，以及林母说话时断开的发卷。']},ensure_ascii=False),'utf8')
run()

