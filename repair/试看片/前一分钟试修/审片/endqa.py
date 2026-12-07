from deliver import *
import visualqa
import time
def run():
 visualqa.summary()
 c=cap(MAIN);original=cap(ROOT/'早八起床/下床续镜头顶_00528-00537.mkv');dist=[]
 for j in range(10):
  x=rd(c,j+528);y=rd(original,j);dist.append(round(float(cv.absdiff(x,y).mean()),3))
 assert max(dist)<3,dist
 c.release();original.release()
 visualqa.board(MAIN,[[525,526,527,528,529],[533,534,535,536,537],[538,539,540,541,542],[747,748,749,750,751]],'下床与嘴角交片核查')
 orig=json.loads((E/'V15/合成/定稿_7425b1be4cdc16b/核验.json').read_text('utf-8-sig'))['V15文件校验']
 with V.open('rb') as v:h=hashlib.file_digest(v,'sha256').hexdigest()
 assert h==orig
 print('原底片未改；构图修正全10帧到成片误差',dist)
if __name__=='__main__':run()

