from middlepatch import *
orig=ROOT/'早八起床/理发嘴角补片.json';rows=json.loads(orig.read_text('utf-8-sig'))
dest=D/'嘴角补片.json';dest.write_text(json.dumps([dict(zip(['帧','x','y','文件'],r)) for r in rows],ensure_ascii=False),'utf8')
go(dest)

