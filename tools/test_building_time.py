"""Buildings integration against fake Supabase, never the live account."""
import json, os, pathlib
from playwright.sync_api import sync_playwright

ROOT=pathlib.Path(__file__).resolve().parent.parent
OUT=ROOT.parent/'outputs'/'building-time'
OUT.mkdir(exist_ok=True)
PLAN={'version':'2026-10-03','view':'saved','rows':[
 {'id':'furnace','from':35,'to':40},
 {'id':'infantry-camp','from':35,'to':40},
 {'id':'lancer-camp','from':35,'to':40},
 {'id':'marksman-camp','from':35,'to':40},
 {'id':'embassy','from':30,'to':35}]}
mock=(ROOT/'tools/mock-supabase.js').read_text(encoding='utf-8')
mock=mock.replace("user_metadata:{name:'Adrian'}", "user_metadata:{name:'Adrian',fox_building_plan:"+json.dumps(PLAN)+"}")
mock=mock.replace("log.push(['auth','updateUser',p]);", "log.push(['auth','updateUser',p]); Object.assign(user.user_metadata,p.data||{});")
mock+="""
window.__DB.user_items.push(
 {user_id:'u1',sort:9000,grp:'Fire Crystal',name:'Fire Crystals',have:2614,target:2808,free:0},
 {user_id:'u1',sort:9001,grp:'Fire Crystal',name:'Refined Fire Crystals',have:180,target:301,free:0},
 {user_id:'u1',sort:9002,grp:'Speedups',name:'Construction Speedups',have:12.5,target:8,free:0});
"""
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ['FOX_TEST_BROWSER'])
 for width in [1150,400]:
  page=browser.new_page(viewport={'width':width,'height':900}); errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  def route(r):
   if 'supabase-js' in r.request.url: return r.fulfill(body=mock,content_type='application/javascript')
   if r.request.url.startswith('file://'): return r.continue_()
   return r.fulfill(body='',status=200)
  page.route('**/*',route)
  page.goto((ROOT/'index.html').as_uri())
  page.wait_for_timeout(1200)
  page.evaluate("document.querySelector('#news')?.remove()")
  page.locator('#category-nav button[data-category="planner"]').click()
  page.locator('#p-planner button[data-go="buildings"]').click()
  page.locator('#bp-time').wait_for()
  assert page.locator('#bp-recap').is_visible()
  assert page.locator('#bp-time .bp-time-total').inner_text()=='204d 9h 35m'
  assert page.locator('#bp-speed').is_disabled()
  page.locator('#bp-edit-view').click()
  page.locator('#bp-speed').fill('100');page.locator('#bp-speed').press('Tab')
  page.locator('#bp-reduction').fill('20');page.locator('#bp-reduction').press('Tab')
  page.wait_for_function("document.querySelector('#bp-time .bp-time-total').textContent==='81d 18h 14m'")
  page.wait_for_function("!document.querySelector('#bp-save-view').disabled")
  page.locator('#bp-save-view').click()
  page.wait_for_function("document.querySelector('#bp-save-view').getAttribute('aria-pressed')==='true'")
  page.wait_for_function("window.__log.filter(x=>x[0]==='auth'&&x[1]==='updateUser').at(-1)[2].data.fox_building_plan.timing.speed===100")
  assert page.locator('#bp-targets').inner_text().find('81d 18h 14m')>=0
  page.locator('#bp-push').click()
  assert 'Construction Speedups' in page.locator('#bp-changes').inner_text()
  assert '81d 18h 14m' in page.locator('#bp-changes').inner_text()
  page.locator('#bp-cancel').click()
  assert page.evaluate("window.__DB.user_items.find(x=>x.name==='Construction Speedups').target")==8
  page.locator('#bp-push').click();page.locator('#bp-apply').click()
  expected=(81*1440+18*60+14)/1440
  page.wait_for_function("Math.abs(window.__DB.user_items.find(x=>x.name==='Construction Speedups').target-"+str(expected)+")<1e-9",timeout=5000)
  assert page.evaluate("window.__DB.user_items.find(x=>x.name==='Construction Speedups').have")==12.5
  assert page.evaluate("window.__DB.user_items.find(x=>x.name==='Fire Crystals').target")==2808
  assert page.evaluate("window.__DB.user_items.find(x=>x.name==='Refined Fire Crystals').target")==301
  assert page.evaluate("window.__DB.user_items.find(x=>x.name==='Expert Skill Learning Speedups').target")==8
  page.locator('#bp-time').scroll_into_view_if_needed()
  assert page.locator('#p-buildings').evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
  page.screenshot(path=str(OUT/f'buildings-{width}.png'),full_page=True)
  page.locator('#category-nav button[data-category="prep"]').click()
  page.locator('#category-sub button[data-page="stock"]').click()
  assert page.get_by_role('spinbutton',name='Construction Speedups target',exact=True).input_value()=='81.76'
  page.locator('#category-nav button[data-category="planner"]').click()
  if page.locator('#category-sub button[data-page="buildings"]').is_visible():
   page.locator('#category-sub button[data-page="buildings"]').click()
  else:
   page.locator('#p-planner button[data-go="buildings"]').click()
  assert page.locator('#bp-time .bp-time-total').inner_text()=='81d 18h 14m'
  page.locator('#bp-edit-view').click()
  furnace_target=page.locator('#bp-to-0')
  furnace_target.select_option(label='No upgrades')
  assert furnace_target.input_value()=='35'
  assert int(page.locator('#bp-total').inner_text().replace(',',''))<2808
  assert page.locator('#bp-push').is_enabled()
  page.locator('#bp-from-0').select_option('50')
  assert furnace_target.input_value()=='50'
  assert furnace_target.locator('option').count()==1
  for i in range(1,len(PLAN['rows'])):
   page.locator(f'#bp-to-{i}').select_option(label='No upgrades')
  assert page.locator('#bp-total').inner_text()=='0'
  assert page.locator('#bp-time .bp-time-total').inner_text()=='0d 0h 0m'
  assert page.locator('#bp-push').is_disabled()
  page.locator('#bp-save-view').click()
  page.wait_for_function("document.querySelector('#bp-save-view').getAttribute('aria-pressed')==='true'")
  assert page.locator('#bp-recap .bp-recap-level').first.inner_text()=='FC 10 → No upgrades'
  rows=page.evaluate("window.__log.filter(x=>x[0]==='auth'&&x[1]==='updateUser').at(-1)[2].data.fox_building_plan.rows")
  assert len(rows)==len(PLAN['rows']) and all(row['from']==row['to'] for row in rows)
  assert not errors,errors
  print(f'PASS {width}: legacy saved plan, bonuses, save, target preview, cancel, apply, fractional days, Have preserved, no overflow/errors')
  page.close()
 browser.close()
