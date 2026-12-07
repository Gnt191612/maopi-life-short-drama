from pathlib import Path
import time,runpy
D=Path(__file__).resolve().parent;file=D/'待核验影片.txt'
for j in range(720):
 if file.exists():
  movie=Path(file.read_text('utf8'))
  if movie.parent.name not in ('定稿_59acdb43040ca30','定稿_b5abe66421eee9e','定稿_14c7aca472210c2') and movie.stat().st_size>900000000:break
 time.sleep(1)
else:raise RuntimeError('补入侧脸后的成片尚未封装')
p=D/'preview15.py';s=p.read_text('utf8').replace('林晓转身经过床架','林晓侧脸的唇缘、下颌与床架');p.write_text(s,'utf8')
runpy.run_path(str(D/'aftercut.py'),run_name='__main__')
