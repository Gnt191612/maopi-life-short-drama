from pathlib import Path
import asyncio,sys,json,base64
from playwright.async_api import async_playwright
w=Path(__file__).parent
sys.path.insert(0,'E:/短剧修复/V17/制作')
import recheck17 as panels
panels.HERE=w
def put(p,z):
 tmp=p.with_suffix('.part');tmp.write_text(json.dumps(z,ensure_ascii=False,indent=1),'utf8');tmp.replace(p)
async def main():
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True,args=['--allow-file-access-from-files','--mute-audio','--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
  async def screen(mode):
   page=await browser.new_page(viewport={'width':640,'height':420});page.set_default_timeout(100000)
   names={'整片正常速度':'全片','接回前后镜头':'连播'};d=w/('V29'+mode);d.mkdir(exist_ok=True)
   async def capture(group,second,data):
    if mode=='整片正常速度' and int(second)%20:return
    f=d/f'放映{int(group):03}_{int(second):03}.png';await asyncio.to_thread(f.write_bytes,base64.b64decode(data))
   await page.expose_function('storeFrame',capture)
   await page.goto((w.parent/'成片/逐帧审片.html').as_uri(),timeout=120000)
   await page.wait_for_function("film.readyState>=2 && decodeURIComponent(film.currentSrc).endsWith('V29.mp4')",timeout=120000)
   intervals=[(0,14650/24)] if mode=='整片正常速度' else json.loads((w/'已修接镜回放清单.json').read_text('utf8'))
   out=[];detail=[]
   for g,(a,b) in enumerate(intervals):
    info=await page.evaluate(r"""async ([a,b,g])=>{
      let v=document.querySelector('video');v.pause();v.muted=true;v.playbackRate=1;
      if(Math.abs(v.currentTime-a)>.0001 || v.seeking){await new Promise((res,rej)=>{let id=setTimeout(()=>rej(Error('定位超时')),70000);v.addEventListener('seeked',()=>{clearTimeout(id);res()},{once:true});v.currentTime=a+.0001})}
      let cv=document.createElement('canvas');cv.width=384;cv.height=216;let ctx=cv.getContext('2d');let tasks=[],stamps=[],idx=-1,first=null,last=null,token=0;
      let start=performance.now(),q0=v.getVideoPlaybackQuality(),end=false;
      await new Promise((ok,no)=>{let done=false;
        const finish=()=>{if(done)return;done=true;clearTimeout(timer);v.pause();v.cancelVideoFrameCallback(token);v.removeEventListener('ended',ended);ok()};
        const ended=()=>{end=true;finish()};let timer=setTimeout(()=>{v.pause();no(Error('播放未到终点 '+v.currentTime))},(b-a)*1900+90000);
        const cb=(now,meta)=>{let t=meta.mediaTime;if(t>=a-.025&&t<b+.001){if(first===null)first=t;last=t;stamps.push([Math.round(24*t),Math.round(now-start)]);
          let n=Math.max(0,Math.floor(t-a+1e-5));if(n>idx){idx=n;ctx.drawImage(v,0,0,384,216);tasks.push(window.storeFrame(g,n,cv.toDataURL('image/png').split(',')[1]));}}
          if(t>=b-1/24-.0001){finish();return} token=v.requestVideoFrameCallback(cb);};
        v.addEventListener('ended',ended);token=v.requestVideoFrameCallback(cb);v.play().catch(no);
      });
      await Promise.all(tasks);let q1=v.getVideoPlaybackQuality();return {a,b,first,last,wall:(performance.now()-start)/1000,ended:end,count:tasks.length,displayed:stamps.length,dropped:q1.droppedVideoFrames-q0.droppedVideoFrames,stamps};
    }""",[a,b,g])
    assert info['first'] is not None and info['last']>=b-.13 and info['displayed']>=(b-a)*14,info if not info['stamps'] else [info[k] for k in ['a','b','first','last','displayed','dropped']]
    detail.append(info);out.append({'value':[g,a,b,info['last'],info['wall'],info['ended'],info['count']],'Count':7})
   await page.close()
   put(d/'逐帧实播时刻.json',detail)
   put(d/'连续播放记录.json',out[0] if len(out)==1 else out)
   if mode=='接回前后镜头':await asyncio.to_thread(panels.make_panels,d,'V29'+names[mode],intervals)
   print(mode,[i['value'] for i in out],flush=True)
  await asyncio.gather(screen('整片正常速度'),screen('接回前后镜头'));await browser.close()
asyncio.run(main())

