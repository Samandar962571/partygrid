"""Game-over buttons and new platform controls through the actual HTTP API."""
from _helpers import free_port
import json,os,subprocess,sys,time,urllib.request
PORT=free_port();BASE='http://127.0.0.1:'+PORT
proc=subprocess.Popen([sys.executable,'server.py'],env={**os.environ,'PORT':PORT},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def post(*,session=None,**a):
    q=urllib.request.Request(BASE+'/api',data=json.dumps({**(session or {}),**a}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(q,timeout=4) as f:return json.load(f)
def state(s):
    q=urllib.request.Request(BASE+'/api/state?code='+s['code'],headers={'X-Party-Token':s['token']})
    with urllib.request.urlopen(q,timeout=4) as f:return json.load(f)
try:
    for _ in range(30):
        try:urllib.request.urlopen(BASE+'/health',timeout=1).close();break
        except Exception:time.sleep(.1)
    with urllib.request.urlopen(BASE+'/bundles/modern-games.js') as f:assert len(f.read())>1000
    h=post(op='create',name='TV',layout='shared')
    a=post(op='join',name='A',code=h['code']);b=post(op='join',name='B',code=h['code'])
    post(session=h,op='start',mode='tag')
    s=state(h);p=state(a);assert 40<=s['data']['countdown']<=60 and 'platforms' in s['data'] and 'platforms' not in p['data']
    post(session=a,op='action',kind='jump');time.sleep(.1);q=next(q for q in state(h)['players'] if q['id']==a['id']);assert q['jumps_left']==1 and q['vy']<0
    post(session=a,op='action',kind='jump');assert next(q for q in state(h)['players'] if q['id']==a['id'])['jumps_left']==0
    post(session=a,op='action',kind='dash');assert next(q for q in state(h)['players'] if q['id']==a['id'])['dash_cooldown']>2
    post(session=h,op='lobby')
    # End an actual game, restart it in the same room, then navigate to another.
    post(session=h,op='start',mode='draw');s=state(h);first=s['round_id'];artist=a if s['data']['drawer']==a['id'] else b;guess=b if artist==a else a
    word=state(artist)['data']['word'];post(session=guess,op='action',guess=word);assert state(h)['phase']=='results'
    post(session=h,op='restart');s=state(h);assert s['phase']=='playing' and s['mode']=='draw' and s['round_id']!=first and s['data']['drawer']!=artist['id']
    guess=a if s['data']['drawer']==b['id'] else b;artist=b if guess==a else a
    post(session=guess,op='action',guess=state(artist)['data']['word']);assert state(h)['phase']=='results'
    post(session=h,op='lobby');assert state(h)['phase']=='lobby';post(session=h,op='start',mode='soccer');assert state(h)['mode']=='soccer'
    print('PASS: platform controls, random countdown, controller-only geometry, actual game over/restart and another game')
finally:
    proc.terminate();proc.wait(timeout=5)
