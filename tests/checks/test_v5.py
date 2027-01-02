"""V5 controller-only contract and network integration tests."""
from _helpers import free_port
import json,os,subprocess,sys,time,urllib.request,urllib.parse,urllib.error
PORT=free_port();BASE='http://127.0.0.1:'+PORT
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
        try:get('/health');break
        except Exception:time.sleep(.1)
    catalog=json.loads(get('/api/catalog'));assert len(catalog)==32
    host=post(op='create',name='TV',layout='shared',avatar='fox')
    a=post(op='join',name='Phone A',code=host['code'],avatar='cat')
    b=post(op='join',name='Phone B',code=host['code'],avatar='frog')
    assert state(host)['display'] and not state(host)['controller']
    assert state(a)['controller'] and state(b)['controller']
    qr=BASE+'/?room='+host['code']+'&controller=1'
    assert b'<svg' in get('/api/qr?url='+urllib.parse.quote(qr,safe=''))
    board_keys={'tiles','items','walls','hazards','blocks','falling','obstacles','ball','balls','puck','board','grid','clues','lines','memory','gems','crystals'}
    for mode,meta in catalog.items():
        if meta[2]>2:continue
        post(session=host,op='start',mode=mode)
        big,ca,cb=state(host),state(a),state(b)
        assert big['display'] and ca['controller'] and cb['controller'] and big['mode']==ca['mode']==cb['mode']==mode
        assert not board_keys.intersection(ca['data']),mode
        if mode=='golf':
            post(session=a,op='cursor',x=500,y=250)
            q=next(p for p in state(host)['players'] if p['id']==a['id'])
            assert q['cursor_visible'] and q['cursor_x']==500 and q['cursor_y']==250
            post(session=a,op='action',x=500,y=250)
            assert next(p for p in state(host)['players'] if p['id']==a['id'])['strokes']==1
        if mode=='pool':
            shooter=a if big['data']['turn']==a['id'] else b
            post(session=shooter,op='cursor',x=650,y=270)
            post(session=shooter,op='action',x=650,y=270)
            assert state(host)['data']['moving']
        if mode=='chess':
            white=a if big['data']['white']==a['id'] else b
            # e2 then e4 through the two-click TV cursor controller.
            post(session=white,op='cursor',x=507,y=405)
            post(session=white,op='action',x=507,y=405)
            assert state(host)['data']['selected']==52
            post(session=white,op='cursor',x=507,y=297)
            post(session=white,op='action',x=507,y=297)
            assert state(host)['data']['board'][36]=='P'
            assert 'board' not in state(white)['data']
        if mode=='draw':
            artist=a if big['data']['drawer']==a['id'] else b;guesser=b if artist==a else a
            word=state(artist)['data']['word'];assert word
            assert state(guesser)['data']['word']=='' and state(host)['data']['word']==''
            post(session=artist,op='cursor',x=200,y=170)
            post(session=artist,op='draw_batch',segments=[[200,170,250,200,'#397fe8',6],[250,200,300,170,'#397fe8',6]])
            assert len(state(host)['data']['lines'])==2 and 'lines' not in state(artist)['data']
            post(session=guesser,op='action',guess=word);assert state(host)['phase']=='results'
        if mode=='tag':
            p0=next(p for p in state(host)['players'] if p['id']==a['id'])['x']
            post(session=a,op='input',dx=1,dy=0,seq=1);time.sleep(.18)
            p1=next(p for p in state(host)['players'] if p['id']==a['id'])['x'];assert p1>p0
            post(session=a,op='input',dx=0,dy=0,seq=2)
            post(session=a,op='input',dx=-1,dy=0,seq=1);time.sleep(.16)
            p2=next(p for p in state(host)['players'] if p['id']==a['id'])['x'];assert abs(p2-p1)<20
        post(session=host,op='lobby');print('CONTROLLER ONLY PASS',mode)
    c=post(op='join',name='Phone C',code=host['code'])
    post(session=host,op='start',mode='mystery')
    assert 'clues' not in state(c)['data'];assert state(host)['data']['role']=='Audience';assert state(c)['data']['role'] in ('Saboteur','Detective')
    post(session=host,op='leave')
    try:state(a)
    except urllib.error.HTTPError as e:assert e.code==404
    else:raise AssertionError('Shared room must close when its display leaves')
    print('PASS: controller-only payloads, cursor, precision games, drawing batches, ordered movement, display disconnect')
finally:
    proc.terminate();proc.wait(timeout=5)
    err=proc.stderr.read()
    if err:print('SERVER STDERR:',err.decode()[:1200])
