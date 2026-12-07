from compose12 import *
def title_crop():
    args=[F,'-nostdin','-v','error','-f','lavfi','-i','color=c=gray:s=1920x1080:r=24','-vf','setpts=PTS+192,subtitles=build/final/tmp/sub.ass:fontsdir=.tools/fonts,setpts=PTS-STARTPTS','-frames:v','1','-pix_fmt','gray','-f','rawvideo','pipe:1']
    data=subprocess.check_output(list(map(str,args)))
    g=np.frombuffer(data,np.uint8).reshape(1080,1920)
    return g
def inspect():
    g=title_crop();ys,xs=np.where(g>220);y,x=ys.min(),xs.min();h=ys.max()-y+1;w=xs.max()-x+1
    tpl=g[y:y+h,x:x+w];lap=cv2.Laplacian(tpl,cv2.CV_32F,ksize=3);box=(x,y,w,h);ds=[]
    cap=cv2.VideoCapture(str(MOVIE),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);cap.set(1,174)
    for j in range(174,230):
        ok,z=cap.read();assert ok;gray=cv2.cvtColor(z,cv2.COLOR_BGR2GRAY)
        z=gray[y-15:y+h+15,x-15:x+w+15].copy()
        edge=cv2.Laplacian(z,cv2.CV_32F,ksize=3)
        metric=cv2.matchTemplate(edge,lap,cv2.TM_CCOEFF_NORMED);v,idx=cv2.minMaxLoc(metric)[1],cv2.minMaxLoc(metric)[3]
        ds.append([j,round(float(v),3),idx]); 
    cap.release()
    (BASE/'原字幕逐帧核验.json').write_text(json.dumps({'实际字模范围':[int(a) for a in box],'连续帧':ds},ensure_ascii=False),'utf8')
    print('字模边框',box,'强匹配帧',[(x[0],x[1],x[2]) for x in ds if x[1]>.45][:3],[(x[0],x[1]) for x in ds if x[1]>.45][-3:],'起止临界',[x for x in ds if x[0] in [180,181,182,219,220,221,222]])
if __name__=='__main__':inspect()

