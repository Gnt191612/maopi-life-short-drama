from pathlib import Path
import sys,re,json,time,subprocess,html,os
w=Path(__file__).resolve().parent;v=w.parent;root=w.parents[1];prev=root/'V27';orig=prev/'制作'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def put(p,z):p.write_text(json.dumps(z,ensure_ascii=False,indent=1),'utf8')
def reuse(name,method=lambda s:s):
 s=(orig/(name+'.py')).read_text('utf-8-sig');(w/(name+'.py')).write_text(method(s),'utf-8-sig')
def incr(s):return s.replace('V27','__BUMP__').replace('V26','V27').replace('__BUMP__','V28')
def run(name,*args):return subprocess.Popen([sys.executable,'-B','-u',str(w/(name+'.py')),*args],env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1'))
while not (w/'画面复查区段.json').exists() or not list((v/'成片').glob('*V28.mp4')):time.sleep(2)
for _ in range(10):
 try:meta=read(w/'画面复查区段.json');break
 except (PermissionError,json.JSONDecodeError):time.sleep(1)
import csv
table=list(csv.reader((root/'V12/GitHub发布/maopi-life-v12-shotlist.csv').open(encoding='utf-8-sig')))[1:]
shots=meta['镜'];intervals=[];framegroups=[]
for s in shots:
 a,b=map(int,table[s][2:4]);le,ri=max(0,(a-36)/24),min(14650/24,(b+37)/24)
 if intervals and le<intervals[-1][1]+1:intervals[-1][1]=max(ri,intervals[-1][1])
 else:intervals.append([le,ri])
for group in meta['局部清单']:
 p=Path(group);rows=read(p);frames=sorted(int(r['帧']) for r in rows)
 if frames:framegroups.append((p.parent.name,[n for n in frames if n-1 not in frames]))
for a,b,p in meta['片段']:framegroups.append((Path(p).parent.name,[a]))
put(w/'已修接镜回放清单.json',intervals)
slow=sorted({max(0,n-1) for _,frames in framegroups for n in [frames[0],frames[-1]]})
marks=[(0,'开场')]+[(n,label) for label,frames in framegroups for n in frames]
p=prev/'成片/逐帧审片.html';s=p.read_text('utf-8-sig').replace('value="27">V27 修后','value="28">V28 修后').replace('value="26">V26 修前','value="27">V27 修前').replace("v==='27'?'':'../../V26/成片/'","v==='28'?'':'../../V27/成片/'").replace("get('v')==='26')version.value='26'","get('v')==='27')version.value='27'")
options=''.join(f'<option value="{n}">{n//1440:02d}:{n//24%60:02d} · {html.escape(label)}</option>' for n,label in sorted(marks));s=re.sub(r'(<select id="jump"><option value="">选择镜头</option>).*?(</select>)',lambda m:m[1]+options+m[2],s,count=1,flags=re.S)
assert "v==='28'" in s and 'V28 修后' in s;(v/'成片/逐帧审片.html').write_text(s,'utf8')
for name in ['正式成片原速复看','全片分段极慢复核','接镜实际首尾核对','补看播放器跳过的原帧']:reuse(name,incr)
reuse('关键动作极慢实播',lambda s:re.sub(r'for n in \[[0-9, ]+\]\)\)',lambda m:'for n in '+repr(slow)+'))',incr(s)))
s=incr((orig/'全片时序和局部回读.py').read_text('utf-8-sig'));st=s.index('for g in ');en=s.index('  for row in read(manifest):',st);s=s[:st]+"for manifest in read(w/'画面复查区段.json')['局部清单']:\n"+s[en:]
s=s.replace('[(A,26),(B,27)]','[(A,27),(B,28)]');(w/'全片时序和局部回读.py').write_text(s,'utf-8-sig')
print('回接区间',intervals,'极慢原帧',slow,flush=True)
play=run('正式成片原速复看');wide=run('全片分段极慢复核');time.sleep(8);slowp=run('关键动作极慢实播');time.sleep(15);scan=run('全片时序和局部回读')
for name,p in [('慢放重点',slowp),('逐帧筛查',scan),('完整正常播放',play),('全片分段0.08倍速',wide)]:
 rc=p.wait();print(name,rc,flush=True);assert rc==0
time.sleep(2);assert run('补看播放器跳过的原帧').wait()==0;assert run('接镜实际首尾核对').wait()==0
print('整片原速、全部慢放、接镜、真实帧补看完成',flush=True)

