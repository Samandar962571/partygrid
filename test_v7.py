"""Feature and compatibility regression: password, spectators, bots, room settings, marathon."""
import json,os,subprocess,sys,time,urllib.request,urllib.error
import server as g
from copy import deepcopy
BASE='http://127.0.0.1:8783'
proc=subprocess.Popen([sys.executable,'server.py'],env={**os.environ,'PORT':'8783'},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def get(path,token=None):
    request=urllib.request.Request(BASE+path,headers={'X-Party-Token':token} if token else {})
    with urllib.request.urlopen(request,timeout=3) as f:return f.read()
def post(s=None,**a):
    request=urllib.request.Request(BASE+'/api',data=json.dumps({**(s or {}),**a}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=3) as f:return json.load(f)
def state(s):return json.loads(get('/api/state?code='+s['code'],s['token']))
def denied(fn):
    try:fn()
    except urllib.error.HTTPError as e:assert e.code==400;return
    raise AssertionError('Expected rejection')
try:
    for i in range(40):
        try:get('/health');break
        except Exception:time.sleep(.1)
    assert len(json.loads(get('/api/catalog')))==32
    for f in ['v8_table.js','v8_stack.js','v8_bump.js','v7_ui.js','v7_party.js','v7_table.js','v7_sports.js','manifest.webmanifest','sw.js','icon.svg']:assert get('/'+f)
    host=post(op='create',name='Host',layout='devices',password='party')
    denied(lambda:post(op='join',code=host['code'],name='Bad'))
    a=post(op='join',code=host['code'],name='A',password='party')
    post(host,op='room_settings',ready_required=True,team_shuffle=True,game='tag',settings={'map':'moon'})
    post(a,op='ready',ready=False);denied(lambda:post(host,op='start',mode='tag'))
    post(a,op='ready',ready=True)
    post(a,op='chat',text='Hello');assert state(host)['chat'][-1]['text']=='Hello'
    post(a,op='vote_game',mode='tag');assert state(host)['votes'][a['id']]=='tag'
    denied(lambda:post(a,op='add_bot'))
    post(host,op='add_bot');s=state(host);assert len(s['players'])==3
    bot=next(p for p in s['players'] if p.get('bot'))
    post(host,op='kick',player=bot['id']);assert len(state(host)['players'])==2
    post(host,op='transfer',player=a['id']);assert state(host)['host']==a['id']
    post(a,op='start',mode='tag');s=state(a);assert s['data']['map']=='moon' and 40<=s['data']['countdown']<=60
    viewer=post(op='spectate',code=host['code'],name='Watch',password='party')
    assert state(viewer)['spectator'] and len(state(viewer)['players'])==2
    denied(lambda:post(viewer,op='lobby'))
    post(viewer,op='leave');assert state(host)['phase']=='playing'
    post(a,op='lobby');post(a,op='configure',format='tournament',round_count=10);post(a,op='start',mode='random')
    assert state(a)['tournament']['target']==10
    print('PASS: password, ready gating, chat, vote, bots, host transfer, tag maps, spectator, random and marathon')
    # All supported practice games accelerate a server simulation of 2 players.
    for m in sorted(g.v7_room.BOT_MODES):
        if m not in g.MODES:continue
        r=dict(code='TEST',host='x',phase='lobby',players={},mode=m,data={},until=0,message='',game_config={})
        for i in range(2):
            p=g.player('P'+str(i),g.COLORS[i]);p['bot']=i==1;r['players'][p['id']]=p
        g.start(r,m);t=g.now()
        for i in range(100):
            g.tick(r,.033,t+i*.033);g.snapshot(r,next(iter(r['players'].values())))
            if r['phase']!='playing':break
        print('BOT PASS',m)
finally:
    proc.terminate();proc.wait(timeout=5)
    err=proc.stderr.read().decode()
    if err:print(err)
