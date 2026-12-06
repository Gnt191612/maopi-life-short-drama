from pathlib import Path
import cv2 as cv,numpy as np,hashlib,json,os,sys
work=Path(__file__).parent;root=work.parent;project=root.parent;trial=project/'试看片'
sys.path.insert(0,str(project/'V17/制作'));import versionreview as version,master17 as master
basehash='4a20301928919aa12630f9672fbfa577e561eb98a39eecbeead2d1003f9e0bd5'
basegroups=['教室陈述次轮复查','教室同学乙口部复查','宿舍侧转口型复查','片尾109至118同期复查']
def read(p):return json.loads(p.read_text('utf-8-sig'))
def write(p,data):
 payload=json.dumps(data,ensure_ascii=False,indent=1)
 tmp=p.with_suffix(p.suffix+'.暂存');tmp.write_text(payload,'utf8');os.replace(tmp,p)
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def index(folder,old):
 upstream=(trial/folder/'定稿.json').resolve();assert upstream.is_relative_to(trial.resolve()),upstream
 z=read(upstream);assert not z['片段'];collector=[];proof=[];seen=set()
 for group in z['补片']:
  f=(upstream.parent/group).resolve();assert f.is_relative_to(project.resolve()) and f.is_file()
  items=read(f);items=items if isinstance(items,list) else items['补片'];lines=[]
  for row in items:
   t=int(row['帧']);x,y=int(row['x']),int(row['y']);png=(f.parent/row['文件']).resolve();assert png.is_relative_to(project.resolve()) and png.suffix.lower()=='.png'
   im=cv.imdecode(np.fromfile(png,dtype=np.uint8),cv.IMREAD_COLOR);assert im is not None;h,w=im.shape[:2];assert 0<=x<x+w<=1920 and 0<=y<y+h<=1080 and 0<=t<14650
   if t in seen:raise ValueError(f'同组补片帧号交叠，须核对 {t}')
   seen.add(t);lines.append({'帧':t,'矩形':[x,y,w,h],'材料':str(png),'SHA256':digest(png)})
  collector.append(str(f));proof.append({'清单':str(f),'SHA256':digest(f),'实帧':lines})
 dest=root/folder;dest.mkdir(exist_ok=True);out=dest/'定稿.json';doc={'片段':[],'补片':collector,'核查':z.get('核查',[])+[{'来源试修':str(upstream),'来源清单SHA256':digest(upstream),'V27正式底片':str(old),'V27正式SHA256':basehash,'涉及帧':sorted(seen)}],'来源逐项':proof}
 if out.is_file():assert doc==read(out),(out,'索引锁定后来源发生变化')
 else:write(out,doc)
 return out,seen
def run():
 mode=sys.argv[1] if len(sys.argv)>1 else '预编';assert mode in ['预编','正式']
 names=basegroups+sys.argv[2:];assert len(set(names))==len(names) and all('/' not in n and chr(92) not in n for n in names)
 old,mov,_,prior=version.setup(28);version.config(28,old,work,prior);assert master.sha==basehash
 paths=[];total=set();groups={}
 for name in names:
  path,seen=index(name,old);assert not seen&total,(name,seen&total);total|=seen;groups[name]=sorted(seen);paths.append(path)
 assert [len(groups[q]) for q in basegroups]==[14,1,1,1] and {10642,12592,13203}<=total
 if mode=='正式':assert set(groups['图书馆入场同期复查'])=={2247,2251,2252,2253,2254,2255,2258,2259} and len(total)==25
 plan={'模式':mode,'定稿':[str(f) for f in paths],'V27':str(old),'V27校验':master.sha,'各组帧':groups,'去重后实改帧数':len(total)}
 write(work/('预编清单.json' if mode=='预编' else '正式采用清单.json'),plan)
 print('使用已核实 V27。导演剪辑补片：',groups,flush=True);master.build(paths,mode=='预编')
 if mode=='正式':
  report=work/'成片核验.json';res=read(report)
  if 'V16校验' in res:res['V27校验']=res.pop('V16校验');res['V28校验']=res.pop('V17校验')
  assert res['全片帧数']==14650 and res['实改画面帧数']==len(total) and res['发行音轨时间戳和包哈希全部一致']==28615 and res['全片画面时间戳逐帧一致'] and res['完整音画解码通过'] and res['V27校验']==basehash
  assert digest(mov)==res['V28校验'];write(report,res);(work/'V28成片.sha256').write_text(res['V28校验']+'  '+mov.name+'\n','utf8')
  print('正式音画通过',mov,res['V28校验'],flush=True)
if __name__=='__main__':run()


