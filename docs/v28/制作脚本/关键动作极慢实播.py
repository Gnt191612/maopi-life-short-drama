from pathlib import Path
import json
w=Path('E:/短剧修复/V28/制作')
out=w.parent/'成片/毛坯人生，精装朋友圈_人物连戏复核_V28.mp4'
def dump(p,z):p.write_text(json.dumps(z,ensure_ascii=False,indent=1),'utf8')
from playwright.async_api import async_playwright
import asyncio,time
async def main():
 while not out.is_file() or not (w/'画面复查区段.json').exists():await asyncio.sleep(3)
 async with async_playwright() as m:
  b=await m.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True,args=['--mute-audio','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
  async def check(n):
   p=await b.new_page(viewport={'width':860,'height':650})
   await p.goto((out.parent/'逐帧审片.html').as_uri())
   await p.wait_for_function("document.querySelector('video').readyState>=2")
   await p.select_option('#speed','.005');await p.fill('#frameNum',str(n));await p.click('#go')
   await p.wait_for_function("n=>!film.seeking&&Math.abs(film.currentTime*24-n)<.8",arg=n)
   await p.evaluate("""()=>{window.steps=[];window.started=performance.now();window.sampler=setInterval(()=>{let n=+document.querySelector('#frameNum').value;let v=document.querySelector('video');if(!v.seeking&&(!steps.length||steps[steps.length-1][0]!==n))steps.push([n,v.currentTime,Math.round(performance.now()-started)])},100)}""")
   await p.click('#play');await p.wait_for_function("n=>+document.querySelector('#frameNum').value>=n+4",arg=n,timeout=95000)
   await p.click('#play');await p.wait_for_timeout(200)
   data=await p.evaluate("()=>{clearInterval(sampler);return steps}");await p.close()
   assert [i[0] for i in data][:5]==list(range(n,n+5)),data
   return data
  data=await asyncio.gather(*(check(n) for n in [2246, 2257, 10641, 10929, 11193, 11433, 11505, 12591, 13202]))
  dump(w/'正式成片极慢播放记录.json',{'速度':0.005,'每组记录_帧号_素材秒数_实际毫秒':data});await b.close();print('修订组连续原帧，通过')
asyncio.run(main())
