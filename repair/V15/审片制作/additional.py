from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent;root=D.parent
pfile=Path(sys.argv[1]);assert pfile.is_file() and root in pfile.parents
(D/'交片侧脸外缘.json').write_text(json.dumps({'局部清单':[str(pfile)],'说明':['林晓侧脸在墙前移动时，只清除剪影外的叠边，保留 V14 嘴唇内侧与同期张合。']},ensure_ascii=False),'utf8')
src=(D/'master.py').read_text('utf8')
src=src.replace('work=m.join(folder,items,bounds,files,V,c.FRAMES)',"work=m.join(folder,items,bounds,files,D/'原声校验.m4a',c.FRAMES)")
src=src.replace("if not dest.exists():os.link(work,dest)", """if dest.exists() and not dest.samefile(work):
        old=BASE/'定稿_59acdb43040ca30/工作成片.mp4';assert old.exists() and dest.samefile(old)
        temp=dest.with_name('局部复核通过.mp4');assert not temp.exists();os.link(work,temp);os.replace(temp,dest)
    if not dest.exists():os.link(work,dest)""")
exec(compile(src,str(D/'master.py'),'exec'),{'__file__':str(D/'master.py'),'__name__':'__main__'})
