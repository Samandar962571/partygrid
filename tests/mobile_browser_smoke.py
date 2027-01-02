import os,time,subprocess,json,sys,urllib.request,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];os.chdir(root);env=dict(os.environ,PORT='18765',PARTYGRID_WEB_ROOT=str(root/'web'))
shots=Path(os.environ.get('PARTYGRID_TEST_SCREENSHOTS',str(Path(tempfile.gettempdir())/'partygrid-mobile-shots')));shots.mkdir(parents=True,exist_ok=True)
proc=subprocess.Popen([sys.executable,'online_server.py'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
url='http://127.0.0.1:18765'
try:
 for _ in range(100):
  try:
   urllib.request.urlopen(url+'/health',timeout=.3);break
  except Exception:time.sleep(.1)
 else:raise RuntimeError('server unavailable')
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('PARTYGRID_CHROMIUM') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
  c=browser.new_context(viewport={'width':804,'height':360},screen={'width':804,'height':360},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block')
  c2=browser.new_context(viewport={'width':804,'height':360},screen={'width':804,'height':360},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block')
  page=c.new_page();guest=c2.new_page();errors=[]
  for pg in (page,guest):
   pg.on('pageerror',lambda e:errors.append(str(e)))
   pg.goto(url+'/?online=1',wait_until='domcontentloaded')
  assert page.evaluate('Object.keys(PGVisualRenderers).length')==32
  page.locator('#name').fill('Miku');page.locator('#create').click();page.locator('#lobby').wait_for(state='visible');code=page.locator('#roomcode').inner_text()
  guest.locator('#name').fill('Chiku');guest.locator('#code').fill(code);guest.locator('#join').click();guest.locator('#lobby').wait_for(state='visible')
  page.wait_for_function("document.getElementById('count').textContent.includes('2/8')")
  req=page.evaluate("JSON.parse(sessionStorage.getItem('pg-session'))")
  def action(op,**kw):
   resp=page.request.post(url+'/api',data={**req,'op':op,**kw})
   assert resp.ok,(resp.status,resp.text())
  def state_mode(mode, board_mode='fit'):
   page.wait_for_function("(m)=>document.body.classList.contains('playing')&&document.getElementById('game').dataset.mode===m",arg=mode,timeout=15000)
   page.wait_for_timeout(220)
   size=page.evaluate("""()=>{let b=document.getElementById('board').getBoundingClientRect(),g=document.getElementById('game').getBoundingClientRect(),st=document.getElementById('stage').getBoundingClientRect();return {mode:document.getElementById('game').dataset.mode,board:[Math.round(b.width),Math.round(b.height)],stage:[Math.round(st.width),Math.round(st.height)],viewport:[Math.round(g.width),Math.round(g.height)],movement:!document.getElementById('movement').hidden,action:!document.getElementById('action').hidden,interactive:document.getElementById('interactive').children.length,objectFit:getComputedStyle(document.getElementById('board')).objectFit,fullscreen:!!document.fullscreenElement,delta:document.getElementById('connection').textContent}}""")
   print(size,flush=True)
   # Fit preserves the 960x540 arena; fill is an explicit preference.
   bw,bh=size['board'];sw,sh=size['stage']
   if board_mode=='fit':
    scale=min(sw/960,sh/540)
    assert abs(bw-960*scale)<=5 and abs(bh-540*scale)<=5,(mode,size)
    assert abs(bw/bh-960/540)<.04,(mode,size)
   else:
    assert abs(bw-sw)<=5 and abs(bh-sh)<=5,(mode,size)
   assert bw>0 and bh>0,(mode,size)
   return size
  # V13: open a real host Advanced panel, apply a rule, and play the new variant.
  page.locator('#rule-game').select_option('pulse')
  page.locator('#v13-advanced summary').click()
  page.locator('[data-rule-key="lanes"]').select_option('4')
  page.locator('[data-rule-key="tempo"]').select_option('fast')
  page.locator('#save-rules').click()
  page.wait_for_function("S.game_config?.pulse?.lanes===4 && S.game_config?.pulse?.tempo==='fast'")
  action('start',mode='pulse');size=state_mode('pulse')
  assert not page.locator('#joystick').is_visible();assert page.evaluate('S.data.pulse_lanes')==4
  page.screenshot(path=str(shots/'pulse-4lane.png'))
  action('lobby');page.locator('#lobby').wait_for(state='visible')
  page.locator('#modes button[data-mode="tag"]').click();size=state_mode('tag');assert size['movement'] and size['action']
  page.screenshot(path=str(shots/'tag.png'))
  # Original-aspect mode and back to full-width, from the real in-game settings.
  page.locator('#game-settings').click();page.locator('#arena-fit').select_option('fit');page.locator('#settings-close').click();page.wait_for_timeout(180)
  bounds=page.locator('#board').bounding_box();assert abs(bounds['width']/bounds['height']-960/540)<.04,bounds
  page.locator('#game-settings').click();page.locator('#arena-fit').select_option('fill');page.locator('#settings-close').click();state_mode('tag','fill')
  page.locator('#game-settings').click();page.locator('#arena-fit').select_option('fit');page.locator('#settings-close').click();state_mode('tag')
  # joystick and action buttons are reachable and within screen.
  j=page.locator('#joystick').bounding_box();assert j and j['x']>=0 and j['y']+j['height']<=size['viewport'][1]+2
  page.touchscreen.tap(j['x']+j['width']*.75,j['y']+j['height']*.5)
  action('lobby');page.locator('#lobby').wait_for(state='visible')
  # Android can retain a stale visual viewport height after entering fullscreen.
  # Verify the entire Sky Stack joystick, Drop and Rotate controls still fit.
  action('start',mode='stack');state_mode('stack')
  page.evaluate("document.documentElement.style.setProperty('--pg-vh','440px')")
  page.wait_for_timeout(160)
  for selector in ('#joystick','#stack-drop','#action'):
   box=page.locator(selector).bounding_box()
   assert box and box['x']>=0 and box['y']>=0 and box['x']+box['width']<=804 and box['y']+box['height']<=360,(selector,box)
  page.screenshot(path=str(shots/'stack-controls.png'))
  page.evaluate('syncViewport()')
  action('lobby');page.locator('#lobby').wait_for(state='visible')
  for mode in ['bingo','hockey','chess','cards','trivia','mines','draw']:
   action('start',mode=mode);size=state_mode(mode)
   assert not size['movement'],mode
   assert not page.locator('#joystick').is_visible(),(mode,'hidden movement control visibly rendered')
   assert not page.locator('#action').is_visible(),(mode,'hidden action visibly rendered')
   if mode in ['bingo','hockey','mines','chess']:page.screenshot(path=str(shots/(mode+'.png')))
   def live_state():
    return page.request.get(url+'/api/state?code='+req['code'],headers={'X-Party-Token':req['token']}).json()
   def board_point(x,y):
    b=page.locator('#board').bounding_box();return b['x']+b['width']*x/960,b['y']+b['height']*y/540
   if mode=='hockey':
    data=live_state();me=next(v for v in data['players'] if v['id']==data['you'])
    x0=me['x'];target=x0+95 if x0<480 else x0-95
    x,y=board_point(target,me['y']);page.mouse.move(x,y);page.mouse.down();page.wait_for_timeout(420);page.mouse.up()
    data=live_state();assert abs(next(v for v in data['players'] if v['id']==data['you'])['x']-x0)>5
   if mode=='trivia':
    page.get_by_role('button',name='REMOVE ONE WRONG').click()
    page.wait_for_function("Number.isInteger(S.data.trivia_eliminated)")
    eliminated=page.evaluate('S.data.trivia_eliminated');assert not page.get_by_role('button',name='REMOVE ONE WRONG').count()
    i=0 if eliminated!=0 else 1
    x,y=board_point(200 if i==0 else 700,280);page.touchscreen.tap(x,y);page.wait_for_timeout(220);assert live_state()['data']['answer_locked']
   if mode=='mines':
    x,y=board_point(96,116);page.mouse.move(x,y);page.mouse.down();page.wait_for_timeout(490);page.mouse.up();page.wait_for_timeout(160);assert live_state()['data']['cells'][0]['state']=='flag'
   if mode=='draw':
    # V14 paper is deliberately inset; actual pointer coordinates must be inverse-mapped.
    drawer=page if page.evaluate('S.data.drawer===S.you') else guest
    drawer.wait_for_function("S.mode==='draw' && S.data.drawer===S.you")
    if drawer.evaluate('!!S.data.word_options?.length'):
     drawer.locator('#interactive button').first.click();drawer.wait_for_function('!S.data.word_options?.length')
    def paper_point(x,y):
     raw=drawer.evaluate('(v)=>PGDrawFrame.toCanvas(v[0],v[1])',[x,y]);b=drawer.locator('#board').bounding_box();return b['x']+b['width']*raw[0]/960,b['y']+b['height']*raw[1]/540
    x,y=paper_point(105,110);xx,yy=paper_point(810,390);drawer.mouse.move(x,y);drawer.mouse.down();drawer.mouse.move(xx,yy,steps=12);drawer.mouse.up();drawer.wait_for_function('S.data.lines.length>0')
    ss=drawer.evaluate('S.data.lines');assert abs(ss[0][0]-105)<5 and abs(ss[0][1]-110)<5,(ss[0], 'paper mapping')
    drawer.screenshot(path=str(shots/'framed-drawing.png'))
   action('lobby');page.locator('#lobby').wait_for(state='visible')
  # Party Night: current active guests see the same authoritative ballot.
  action('configure',format='party_night')
  page.locator('#party-night-lobby button[data-night-vote]').first.wait_for(state='visible')
  guest.locator('#party-night-lobby button[data-night-vote]').first.wait_for(state='visible')
  mode=guest.locator('#party-night-lobby button[data-night-vote]').first.get_attribute('data-night-vote')
  guest.locator('#party-night-lobby button[data-night-vote]').first.click()
  page.wait_for_function("document.querySelector('#party-night-lobby .night-options').innerText.includes('1 vote')")
  page.locator('#night-start').click();page.wait_for_function("(m)=>document.getElementById('game').dataset.mode===m && document.body.classList.contains('playing')",arg=mode)
  action('lobby');page.locator('#lobby').wait_for(state='visible');guest.locator('#lobby').wait_for(state='visible')
  page.locator('#leave').click();guest.locator('#leave').click();page.locator('#home').wait_for(state='visible');guest.locator('#home').wait_for(state='visible')
  # Shared screen: host has game board, controller has only private controls.
  page.locator('button[data-layout="shared"]').click();page.locator('#create').click();page.locator('#lobby').wait_for(state='visible');code=page.locator('#roomcode').inner_text()
  guest.locator('#code').fill(code);guest.locator('#join').click();guest.locator('#controllerLobby').wait_for(state='visible')
  resp=page.request.post(url+'/api',data={'op':'join','name':'Local test guest','code':code});assert resp.ok
  page.wait_for_function("document.getElementById('count').textContent.includes('2/8')")
  req=page.evaluate("JSON.parse(sessionStorage.getItem('pg-session'))")
  action('start',mode='bingo');page.wait_for_function("document.getElementById('game').dataset.mode==='bingo'&&!document.getElementById('game').hidden")
  guest.locator('#interactive .v8-grid button').first.wait_for(state='visible')
  assert page.locator('#board').is_visible() and not guest.locator('#board').is_visible()
  assert guest.locator('#interactive .v8-grid button').count()==25
  guest.screenshot(path=str(shots/'bingo-controller.png'))
  print('Shared controller hides board and shows all 25 private Bingo numbers.')
  print('PAGE ERRORS:',errors,flush=True)
  assert not errors,errors
  browser.close()
finally:
 proc.terminate()
 try:out=proc.communicate(timeout=5)[0]
 except subprocess.TimeoutExpired:proc.kill();out=proc.communicate()[0]
 if out: print('SERVER TAIL:',out[-1600:])
