"""Offline visual checks. Not a live browser/API E2E test."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
preview=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(preview.read_text(),wait_until='load',timeout=20000);names=page.locator('#screens option').all_text_contents();report=[]
 for w,h in [(1440,1000),(390,844)]:
  page.set_viewport_size({'width':w,'height':h})
  for n in names:
   page.select_option('#screens',n);page.wait_for_timeout(35);result=page.evaluate('''() => ({heading: !!document.querySelector('#preview h1, #preview h2'), overflow:document.documentElement.scrollWidth>innerWidth+2, failedImages:[...document.querySelectorAll('#preview img')].filter(x=>x.complete&&x.naturalWidth===0).length})''');report.append((w,n,result));print(w,n,result)
 for n,w,h,name,full in [('Accueil',1440,1000,'MINGLE_V4_DESKTOP.png',True),('Application mobile',390,844,'MINGLE_V4_MOBILE.png',False),('Studio · dashboard',1440,1000,'MINGLE_V4_STUDIO.png',False),('Concept',1440,1000,'MINGLE_V4_CONCEPT.png',True)]:
  page.set_viewport_size({'width':w,'height':h});page.select_option('#screens',n);page.wait_for_timeout(150);page.screenshot(path=str(out/name),full_page=full)
 # Actual V4 motion script in an offline preview; user activation and reduced motion handled.
 page.set_viewport_size({'width':1440,'height':1000});page.select_option('#screens','Accueil');page.emulate_media(reduced_motion='no-preference');page.click('#intro');page.wait_for_selector('.signature-splash');page.wait_for_timeout(950);page.screenshot(path=str(out/'MINGLE_V4_SPLASH.png'));page.locator('.signature-splash .splash-skip').click();page.wait_for_timeout(400);assert page.locator('.signature-splash').count()==0
 assert page.locator('.cat[data-theme]').count()==9
 for i in range(9):
  page.locator('.cat[data-theme]').nth(i).hover();assert 'theme-playing' in (page.locator('.cat[data-theme]').nth(i).get_attribute('class') or '')
 page.locator('.cat[data-theme]').first.click();assert page.locator('#screens').input_value()=='Catalogue'
 page.select_option('#screens','Démonstrations');page.locator('[data-motion-demo=pass]').click();assert page.locator('.feedback-pass').count()==1;page.locator('.feedback-pass button').click();page.locator('[data-motion-demo=match]').click();assert page.locator('.feedback-match').count()==1;page.locator('.feedback-match button').click()
 page.select_option('#screens','Studio · sorties');search=page.locator('.studio-filterbar input').first;search.fill('soirée découverte');assert page.locator('.studio-filterbar .studio-filter-count').first.inner_text().startswith('1 /');search.fill('aucune-correspondance-xyz');assert page.locator('.studio-filterbar .studio-filter-count').first.inner_text().startswith('0 /');page.locator('.studio-filterbar button').first.click();assert not search.input_value()
 page.select_option('#screens','Studio · finance');page.locator('[name=sim-price]').fill('50');assert '1\u202f600' in page.locator('.sim-results').inner_text() or '1 600' in page.locator('.sim-results').inner_text()
 page.select_option('#screens','Accueil');page.select_option('[name=district]','11e');assert page.locator('[name=district]').input_value()=='11e'
 fails=[(w,n,r) for w,n,r in report if not r['heading'] or r['overflow'] or r['failedImages']];print('SUMMARY:',len(report),'render checks;',len(fails),'layout flags;',len(errors),'JS errors; intro replay, skip, nine theme hovers, category routing, feedback demos, studio filters and calculator checked.');print('FLAGS:',fails);print('ERRORS:',errors);browser.close()
 assert not fails and not errors
