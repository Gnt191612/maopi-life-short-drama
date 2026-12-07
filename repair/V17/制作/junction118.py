from base17 import *
work=E/'V19/制作';stream=cv.VideoCapture(str(next((E/'V18/成片').glob('*V18.mp4'))),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
slices=[]
for i in range(13662,13678):
 z=rd(stream,i);slices.append(tag(cv.resize(z,(278,156)),str(i)))
save(work/'旧片抬手机切点.jpg',grid(slices,4));stream.release()
