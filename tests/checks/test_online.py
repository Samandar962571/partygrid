"""Local integration test for V8.1 async HTTP + persistent WebSocket."""
from _helpers import free_port
import asyncio, os, sys, subprocess, time, json
import aiohttp
PORT=free_port();BASE='http://127.0.0.1:'+PORT
proc=subprocess.Popen([sys.executable,'online_server.py'],env={**os.environ,'PORT':PORT},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
async def main():
 async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as c:
  for i in range(60):
   try:
    async with c.get(BASE+'/health') as res:assert (await res.json())['transport'].startswith('websocket');break
   except Exception:await asyncio.sleep(.1)
  async def post(op,session=None,**payload):
   async with c.post(BASE+'/api',json={**(session or {}),'op':op,**payload}) as r:
    data=await r.json();assert r.status==200,data;return data
  async def http_state(s):
   async with c.get(BASE+'/api/state?code='+s['code'],headers={'X-Party-Token':s['token']}) as res:return await res.json()
  async def socket(s,view=''):
   w=await c.ws_connect(BASE+'/ws')
   await w.send_json({'type':'auth','token':s['token'],'code':s['code'],'view':view})
   m=await w.receive_json(timeout=3);assert m['type']=='state' and m['state']['code']==s['code'];return w,m['state']
  async def read_until(w,cond,timeout=4):
   end=asyncio.get_running_loop().time()+timeout
   while asyncio.get_running_loop().time()<end:
    m=await w.receive_json(timeout=timeout)
    if cond(m):return m
   raise AssertionError('timeout')
  for path in ['/', '/tv','/app.js','/tv.js','/api/catalog','/thumb-tag.png','/bundles/modern-games.js','/bundles/tv-games.js','/manifest.webmanifest']:
   async with c.get(BASE+path) as r:assert r.status==200,(path,r.status)
  h=await post('create',name='TV',layout='shared');a=await post('join',code=h['code'],name='A');b=await post('join',code=h['code'],name='B');d=await post('join',code=h['code'],name='C')
  wh,sh=await socket(h,'tv');wa,sa=await socket(a);wb,sb=await socket(b)
  assert 'catalog' in sh and sa['controller']
  # Authenticated socket operations: host can use start; phone movement is immediate.
  await wh.send_json({'type':'op','rid':1,'action':{'op':'start','mode':'tag'}})
  await read_until(wh,lambda m:m.get('type')=='ack' and m.get('rid')==1)
  sm=(await read_until(wh,lambda m:m.get('type')=='state' and m['state']['phase']=='playing'))['state']
  assert 40<=sm['data']['countdown']<=60
  p0=next(p['x'] for p in sm['players'] if p['id']==a['id'])
  await wa.send_json({'type':'op','action':{'op':'input','dx':1,'dy':0,'seq':1}})
  sm=(await read_until(wh,lambda m:m.get('type')=='state' and next(p['x'] for p in m['state']['players'] if p['id']==a['id'])>p0+8))['state']
  await wa.send_json({'type':'op','action':{'op':'input','dx':0,'dy':0,'seq':2}})
  cs=(await read_until(wa,lambda m:m.get('type')=='state' and m['state']['phase']=='playing'))['state'];assert 'platforms' not in cs['data'] and 'x' not in next(p for p in cs['players'] if p['id']==b['id'])
  await wa.send_json({'type':'ping','stamp':42});assert (await read_until(wa,lambda m:m.get('type')=='pong'))['stamp']==42
  await wa.send_json({'type':'op','rid':3,'action':{'op':'lobby'}});assert (await read_until(wa,lambda m:m.get('rid')==3)).get('error')=='Host only'
  await post('lobby',h)
  cat=sh['catalog'];assert len(cat)==32
  for mode,meta in cat.items():
   if not meta[2]<=3<=meta[3]:continue
   await post('start',h,mode=mode)
   ss=await http_state(h);aa=await http_state(a);bb=await http_state(b)
   assert ss['mode']==mode and aa['controller']
   if mode=='cards':
    assert ss['data']['hand']==[] and 'hands' not in aa['data'];assert not set(x['id'] for x in aa['data']['hand'])&set(x['id'] for x in bb['data']['hand'])
   if mode=='bingo':assert ss['data']['bingo_board']==[] and len(aa['data']['bingo_board'])==25
   if mode=='stack':assert 'lanes' not in aa['data']
   await post('lobby',h);assert (await http_state(h))['phase']=='lobby'
  await post('leave',d)
  for mode in ('pool','chess','hockey'):
   await post('start',h,mode=mode);assert (await http_state(h))['mode']==mode;assert (await http_state(a))['controller'];await post('lobby',h)
  # One socket can reconnect with the same session; no new room required.
  await wa.close();wa,sa=await socket(a);assert sa['you']==a['id']
  for w in [wh,wa,wb]:await w.close()
  print('PASS: online health, local assets, WebSocket auth, movement, ping, host permissions, privacy, reconnect and HTTP compatibility')
  # Local Wi-Fi room signaling is tested with dummy negotiation messages only.
  # This exercises the actual relay endpoint, not a physical WebRTC connection.
  try:
   await c.ws_connect(BASE+'/local-signal',headers={'Origin':'https://example.invalid'})
  except aiohttp.WSServerHandshakeError as exc:assert exc.status==403
  else:raise AssertionError('Cross-origin signal upgraded')
  shost=await c.ws_connect(BASE+'/local-signal');await shost.send_json({'type':'host','code':'ABC234'})
  assert (await shost.receive_json(timeout=2))['type']=='registered'
  duplicate=await c.ws_connect(BASE+'/local-signal');await duplicate.send_json({'type':'host','code':'ABC234'})
  assert (await duplicate.receive_json(timeout=2))['type']=='error';await duplicate.close()
  guest=await c.ws_connect(BASE+'/local-signal');await guest.send_json({'type':'join','code':'ABC234'})
  joined=await guest.receive_json(timeout=2);assert joined['type']=='joined';peer=joined['peer']
  assert (await shost.receive_json(timeout=2))=={'type':'peer_join','peer':peer}
  # Non-signaling state messages and extra payload fields cannot be relayed.
  await shost.send_json({'type':'state','peer':peer,'password':'sentinel','gameplay':{'x':42}})
  await shost.send_json({'type':'offer','peer':peer,'description':{'type':'offer','sdp':'test offer','extra':'sentinel'},'password':'sentinel'})
  offer=await guest.receive_json(timeout=2)
  assert offer=={'type':'offer','description':{'type':'offer','sdp':'test offer'},'peer':peer},offer
  await guest.send_json({'type':'answer','description':{'type':'answer','sdp':'test answer'},'gameplay':'sentinel'})
  answer=await shost.receive_json(timeout=2)
  assert answer=={'type':'answer','description':{'type':'answer','sdp':'test answer'},'peer':peer},answer
  await guest.send_json({'type':'ice','candidate':{'candidate':'test candidate','sdpMid':'0','other':'sentinel'}})
  assert (await shost.receive_json(timeout=2))=={'type':'ice','candidate':{'candidate':'test candidate','sdpMid':'0'},'peer':peer}
  await guest.close();assert (await shost.receive_json(timeout=2))['type']=='peer_signal_closed'
  await shost.close()
  print('PASS: local signaling registration, duplicate/origin denial, offer/answer/ICE relay, payload filtering and peer cleanup')
try:asyncio.run(main())
finally:
 proc.terminate();proc.wait(timeout=5)
 err=proc.stderr.read().decode()
 if err:print(err)
