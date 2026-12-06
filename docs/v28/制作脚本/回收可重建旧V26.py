from pathlib import Path
import sys
w=Path(__file__).resolve().parent;root=w.parents[1];prev=root/'V27/制作';sys.path.insert(0,str(prev))
s=(prev/'回收可逐字节重建的旧V25.py').read_text('utf-8-sig')
s=s.replace('V27','__N28__').replace('V26','__N27__').replace('V25','V26').replace('__N27__','V27').replace('__N28__','V28').replace('合成_6f8d6b37cda8','合成_4ef9f83df5dd')
exec(compile(s,'回收可逐字节重建的旧V26','exec'),{'__file__':str(w/'回收可逐字节重建的旧V26.py'),'__name__':'__main__'})

