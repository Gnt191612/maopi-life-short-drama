from pathlib import Path
import json,time,asyncio,base64,io
from PIL import Image,ImageDraw
from playwright.async_api import async_playwright
w=Path(__file__).resolve().parent;d=w/'全片慢放';d.mkdir(exist_ok=True)
N=14650;speed=.08;count=12;bounds=[round(N*i/count) for i in range(count+1)]
async def main():
 film=w.parents[2]/'V28/成片/逐帧审片.html'
 while not film.exists():await asyncio.sleep(2)
 async with async_playwright() as api:
  br=await api.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True,args=['--autoplay-policy=no-user-gesture-required','--mute-audio','--allow-file-access-from-files','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
  pg=await br.new_page(viewport={'width':1440,'height':980});await pg.goto(film.as_uri(),wait_until='domcontentloaded',timeout=120000)
  await pg.wait_for_function("film.readyState>=2 && decodeURIComponent(film.currentSrc).endsWith('V28.mp4')",timeout=120000)
  async def keep(i,data):
   (d/f'分段实播{i:02}.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
  await pg.expose_function('saveWatch',keep)
  await pg.evaluate("""([bounds,speed])=>{
   const src=document.querySelector('video').currentSrc;let prev=document.querySelector('video');prev.pause();prev.removeAttribute('src');prev.load();
   document.body.innerHTML='';let board=document.createElement('div');board.style='display:grid;grid-template-columns:repeat(4,1fr);gap:2px';document.body.append(board);
   window.reports=[];window.err=null;
   const one=async(i)=>{let a=bounds[i],b=bounds[i+1];let v=document.createElement('video');v.muted=true;v.style='width:100%';board.append(v);v.src=src;
    await new Promise((r,j)=>{v.onloadedmetadata=r;v.onerror=()=>j(Error('加载'));});
    await new Promise((r,j)=>{v.onseeked=r;v.currentTime=(a+.05)/24});v.onseeked=null;v.playbackRate=speed;
    let stamps=[],start=performance.now(),ended=false;const finish=()=>{v.pause();ended=true};
    await new Promise((done,fail)=>{let timer=setTimeout(()=>fail(Error('未完成慢放 '+i+' '+v.currentTime)),(b-a)/24/speed*1600+90000);
     let ticker=(now,m)=>{let n=Math.round(m.mediaTime*24);if(n>=a&&n<b)stamps.push([n,Math.round(now-start)]);if(n>=b-1){finish();clearTimeout(timer);done()}else v.requestVideoFrameCallback(ticker)};
     v.onended=()=>{finish();clearTimeout(timer);done()};v.requestVideoFrameCallback(ticker);v.play().catch(fail)});
    let seen=[...new Set(stamps.map(x=>x[0]))];const z={a,b,playbackRate:v.playbackRate,first:seen[0],last:seen.at(-1),count:seen.length,wall:(performance.now()-start)/1000,stamps};
    await window.saveWatch(i,z);return z};
   Promise.all(bounds.slice(1).map((_,i)=>one(i))).then(v=>window.reports=v).catch(e=>window.err=String(e))
  }""",[bounds,speed])
  print('V28 source playback initiated: 12 segments, 0.08x',flush=True)
  images=[]
  for k in range(30):
   await pg.wait_for_timeout(28000)
   err=await pg.evaluate('window.err');assert not err,err
   print('Playback check',k,await pg.evaluate("Array.from(document.querySelectorAll('video')).map(v=>[v.currentTime,v.playbackRate,v.paused])"),flush=True)
   if k%3==0:
    im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB');im.thumbnail((960,680));im.save(d/f'十二段慢放实屏{k:02}.jpg',quality=85)
   if await pg.evaluate('window.reports.length===12'):break
  reports=await pg.evaluate("window.reports.map(({stamps,...r})=>r)")
  assert len(reports)==12 and all(r['playbackRate']==speed and r['last']>=r['b']-2 and r['count']>=(r['b']-r['a'])*.95 for r in reports),reports
  miss=set(range(N))
  for i in range(12):miss.difference_update(n for n,ms in json.loads((d/f'分段实播{i:02}.json').read_text('utf8'))['stamps'])
  if miss:
   import cv2 as cv,numpy as np
   sysv=next((w.parents[2]/'V28/成片').glob('*V28.mp4'));cap=cv.VideoCapture(str(sysv),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1]);thumb=[]
   for j,n in enumerate(sorted(miss)):
    cap.set(1,n);ok,z=cap.read();assert ok
    a=cv.resize(z,(200,112));cv.putText(a,str(n),(4,18),0,.46,(0,255,255),1);thumb.append(a)
    if len(thumb)==12 or j==len(miss)-1:
     while len(thumb)%3:thumb.append(np.zeros_like(a))
     im=np.vstack([np.hstack(thumb[t:t+3]) for t in range(0,len(thumb),3)])
     (d/f'慢放漏回调原帧补看{j:03}.jpg').write_bytes(cv.imencode('.jpg',im)[1].tobytes());thumb=[]
   cap.release()
  (d/'全片慢放实测.json').write_text(json.dumps({'分段并行':True,'速度':speed,'每原帧理论展示秒':1/24/speed,'十二段':reports,'原生帧':N,'回调记录覆盖':N-len(miss),'独立解码补看':sorted(miss)},ensure_ascii=False,indent=1),'utf8')
  await br.close();print('全片慢放完成',N-len(miss),'另补',len(miss),flush=True)
asyncio.run(main())

