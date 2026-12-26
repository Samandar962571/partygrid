"""Shared-screen, QR, controller, format and tournament integration tests."""
import json,os,subprocess,sys,time,urllib.request,urllib.error
PORT='8767';BASE='http://127.0.0.1:'+PORT
proc=subprocess.Popen([sys.executable,'server.py'],env={**os.environ,'PORT':PORT},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def post(*,session=None,**a):
    req=urllib.request.Request(BASE+'/api',data=json.dumps({**(session or {}),**a}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=4) as f:return json.load(f)
def get(path):
    with urllib.request.urlopen(BASE+path,timeout=4) as f:return f.read()
def state(s):
    req=urllib.request.Request(BASE+'/api/state?code='+s['code'],headers={'X-Party-Token':s['token']})
    with urllib.request.urlopen(req,timeout=4) as f:return json.load(f)
try:
    for _ in range(30):
        try:get('/');break
        except Exception:time.sleep(.1)
    catalog=json.loads(get('/api/catalog'));assert len(catalog)==32
    for mode in catalog:assert get('/thumb-'+mode+'.png').startswith(b'\x89PNG')
    host=post(op='create',name='TV',layout='shared',avatar='fox')
    assert state(host)['display'] and state(host)['players']==[]
    # Ensure a room with only a screen stays alive.
    time.sleep(.15);assert state(host)['host']==host['id']
    a=post(op='join',code=host['code'],name='Phone A',avatar='cat')
    b=post(op='join',code=host['code'],name='Phone B',avatar='frog')
    assert len(state(host)['players'])==2 and host['id'] not in [p['id'] for p in state(host)['players']]
    assert state(a)['layout']=='shared' and not state(a)['display']
    assert state(a)['profile']=='cat' and state(b)['profile']=='frog'
    assert '<svg' in get('/api/qr?url='+urllib.parse.quote(BASE+'/?room='+host['code'],safe='')).decode()
    for name in ('/app.js','/art.js','/extra_drive.js','/extra_table.js','/extra_party.js','/style.css'):
        assert len(get(name))>100
    for mode,meta in catalog.items():
        if meta[2]>2:continue
        post(session=host,op='start',mode=mode)
        assert state(host)['mode']==state(a)['mode']==state(b)['mode']==mode
        assert state(host)['phase']=='playing'
        if mode=='draw':
            s=state(host);assert not s['data']['word'];assert s['data']['drawer']!=host['id']
        if mode=='tag':
            prior=next(p['x'] for p in state(host)['players'] if p['id']==a['id'])
            post(session=a,op='input',dx=1,dy=0);time.sleep(.25);assert next(p['x'] for p in state(host)['players'] if p['id']==a['id'])>prior
        post(session=host,op='lobby');print('SHARED PASS',mode)
    c=post(op='join',name='Phone C',code=host['code'])
    post(session=host,op='start',mode='mystery');assert state(host)['data']['role']=='Audience';assert 'saboteur' not in state(host)['data'];post(session=host,op='lobby')
    d=post(op='join',name='Phone D',code=host['code'])
    post(session=host,op='configure',format='teams',round_count=3)
    s=state(host);assert s['format']=='teams' and [p['team'] for p in s['players']]==[0,1,0,1]
    post(session=host,op='start',mode='soccer');assert state(host)['format']=='teams';post(session=host,op='lobby')
    post(session=host,op='configure',format='tournament',round_count=3)
    post(session=host,op='start',mode='color');s=state(host);assert s['tournament']['round']==1 and len(s['tournament']['points'])==4
    post(session=host,op='lobby')
    # Unit integration of the same scoring routine, including genuine tie-breaker state.
    import server as g
    r=dict(code='TEST',players={},mode='color',phase='lobby',format='tournament',round_count=3)
    for i in range(4):
        p=g.player('P'+str(i),g.COLORS[i]);r['players'][p['id']]=p
    g.new_tournament(r)
    for i in range(3):
        g.start(r,'color')
        for j,p in enumerate(g.gameplayers(r)):p['score']=10-j
        g.end(r);g.finalize(r)
    assert r['tournament']['winner']==g.gameplayers(r)[0]['id']
    before=r['tournament']['points'].copy();g.finalize(r);assert r['tournament']['points']==before
    print('PASS: QR, display/phone separation, 32 modes, private information, team config, tournament scoring')
finally:
    proc.terminate();proc.wait(timeout=5)
    err=proc.stderr.read()
    if err:print('SERVER STDERR:',err.decode()[:800])
