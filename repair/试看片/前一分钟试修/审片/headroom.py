from render import *
def go(p):
 src=blocks/'1.mp4';assert native(p)==10
 first=blocks/'原剪295.mp4';last=blocks/'原剪279.mp4';k=13
 runff('-y','-i',src,'-map','0:v:0','-frames:v','295','-c:v','copy',first)
 # 下一个镜头的首帧是独立编码帧，直接拷贝原片段。
 runff('-y','-ss','12.708333','-i',src,'-map','0:v:0','-frames:v','279','-c:v','copy',last)
 assert native(first)==295 and native(last)==279
 c=cap(src);z=cap(last);assert np.array_equal(rd(c,305),rd(z,0));c.release();z.release()
 render(k,[(p,0,10,None)])
 ls=D/'头顶余量.txt';ls.write_text(''.join("file '"+f.as_posix()+"'\nduration "+f'{n/24:.12f}\n' for f,n in [(first,295),(blocks/'13.mp4',10),(last,279)]),'utf8')
 dst=blocks/'1含头顶修补.mp4';runff('-y','-f','concat','-safe','0','-i',ls,'-map','0:v:0','-c','copy','-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512',dst);assert native(dst)==584;dst.replace(src)
 print('已校正头部构图',p)
if __name__=='__main__':go(Path(sys.argv[1]))

