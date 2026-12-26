import json,os,subprocess,sys,time,urllib.request
PORT='8766';BASE='http://127.0.0.1:'+PORT
proc=subprocess.Popen([sys.executable,'server.py'],env={**os.environ,'PORT':PORT},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def post(*,session=None,**a):
    data={**(session or {}),**a}
    r=urllib.request.Request(BASE+'/api',data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=3) as resp:return json.load(resp)
def state(s):
    r=urllib.request.Request(BASE+'/api/state?code='+s['code'],headers={'X-Party-Token':s['token']})
    with urllib.request.urlopen(r,timeout=3) as f:return json.load(f)
try:
    for i in range(30):
        try:urllib.request.urlopen(BASE,timeout=1).close();break
        except Exception:time.sleep(.1)
    
    for name in ('/art.js','/app.js','/style.css','/thumb-tag.png','/thumb-mystery.png'):
        with urllib.request.urlopen(BASE+name,timeout=3) as f:assert f.status==200 and len(f.read())>100
    a=post(op='create',name='Host')
    b=post(op='join',name='Phone',code=a['code'])
    c=post(op='join',name='PC2',code=a['code'])
    assert len(state(a)['players'])==3 and state(b)['you']==b['id']
    assert all('token' not in p for p in state(a)['players'])
    for mode in ('tag','color','kitchen','golf','party','mystery','draw','gravity'):
        post(session=a,op='start',mode=mode)
        x,y=state(a),state(b)
        assert x['mode']==y['mode']==mode and x['phase']==y['phase']=='playing'
        post(session=b,op='input',dx=1,dy=0);time.sleep(.15)
        if mode=='tag':
            p0=next(p for p in y['players'] if p['id']==b['id']);p1=next(p for p in state(a)['players'] if p['id']==b['id'])
            assert p1['x']>p0['x']
        post(session=b,op='input',dx=0,dy=0)
        post(session=a,op='lobby')
        print('HTTP PASS:',mode)
    post(session=a,op='leave');time.sleep(.1)
    assert state(b)['host']==b['id']
    print('PASS: 3 clients, all modes, synced movement, host migration')
finally:
    proc.terminate();proc.wait(timeout=5)
