from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as sw:
 browser=sw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required','--allow-file-access-from-files'])
 page=browser.new_page()
 page.on('pageerror',lambda e:print(e))
 page.goto((Path(sys.argv[1])/'审片.html').as_uri(),timeout=12000)
 page.wait_for_function('document.querySelector("video").readyState>=2',timeout=8000)
 for name in ['按镜头合并','自动候选','用户标记','全片镜头','远景']:
  page.select_option('#filter',name)
  print(name,page.inner_text('#count'))
 page.fill('#search','02:23')
 print('定位',page.inner_text('#count'))
 page.locator('#list button').first.click(timeout=3000)
 page.wait_for_timeout(1300)
 print(page.evaluate('''() => [v.duration,v.currentTime,v.paused,v.muted,v.playbackRate,v.videoWidth]'''))
 assert page.evaluate('!v.paused && !v.muted && v.currentTime>137 && v.currentTime<146')
 page.click('#after')
 page.wait_for_timeout(300)
 assert page.evaluate('v.paused')
 page.click('#whole')
 page.wait_for_timeout(500)
 assert page.evaluate('!v.paused && v.currentTime<3')
 browser.close()
