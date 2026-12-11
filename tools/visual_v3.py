"""Offline visual template checks using Chromium. This is NOT a live HTTP E2E test."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];preview=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(preview.read_text(),wait_until='load',timeout=20000);names=page.locator('#screens option').all_text_contents();report=[]
 for w,h in [(1440,1000),(390,844)]:
  page.set_viewport_size({'width':w,'height':h})
  for n in names:
   page.select_option('#screens',n);page.wait_for_timeout(40);result=page.evaluate('''() => ({heading: !!document.querySelector('#preview h1, #preview h2'), overflow:document.documentElement.scrollWidth>innerWidth+2, failedImages:[...document.querySelectorAll('#preview img')].filter(x=>x.complete&&x.naturalWidth===0).length})''');report.append((w,n,result));print(w,n,result)
 for n,w,h,name,full in [('Accueil',1440,1000,'MINGLE_V3_DESKTOP.png',True),('Application mobile',390,844,'MINGLE_V3_MOBILE.png',False),('Studio · dashboard',1440,1000,'MINGLE_V3_STUDIO.png',False)]:
  page.set_viewport_size({'width':w,'height':h});page.select_option('#screens',n);page.wait_for_timeout(150);page.screenshot(path=str(out/name),full_page=full)
 # Test replay intro in normal motion without making server claims.
 page.emulate_media(reduced_motion='no-preference');page.click('#intro');page.wait_for_selector('.splash');page.wait_for_timeout(400);page.screenshot(path=str(out/'MINGLE_V3_SPLASH.png'));page.locator('.splash-skip').click();page.wait_for_timeout(500);assert page.locator('.splash').count()==0
 fails=[(w,n,r) for w,n,r in report if not r['heading'] or r['overflow'] or r['failedImages']];print('SUMMARY:',len(report),'render checks;',len(fails),'layout flags;',len(errors),'JS errors; intro replay and skip passed.');print('FLAGS:',fails);print('ERRORS:',errors);browser.close()
