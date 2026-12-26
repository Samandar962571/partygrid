"""Run python test_smoke.py from the project folder for game logic smoke tests."""
from partygrid import engine as g
import time
for mode,meta in g.MODES.items():
    r=dict(code='TEST',host='a',phase='lobby',players={},mode=mode,data={},until=0,message='')
    for i in range(min(meta[3],max(3,meta[2]))):
        p=g.player('P'+str(i),g.COLORS[i]);r['players'][p['id']]=p
    ps=g.gameplayers(r)
    g.start(r,mode)
    g.tick(r,.05,g.now())
    for p in ps:g.snapshot(r,p)
    assert r['phase']=='playing',mode
    if mode=='tag':
        h=next(p for p in ps if p['id']==r['data']['holder']);other=next(p for p in ps if p is not h)
        other.update(x=h['x'],y=h['y']);r['data']['immune']=0;g.tick(r,.05,g.now());assert r['data']['holder']==other['id'];g.action(r,other,{});assert other['dash_until']>g.now() and other['dash_ready']>g.now();first=other['dash_ready'];g.action(r,other,{});assert other['dash_ready']==first
        r['data']['boom']=g.now()-1;g.tick(r,.05,g.now());assert not other['alive']
    elif mode=='color':
        assert sum(p['score'] for p in ps)>0
    elif mode=='kitchen':
        d=r['data'];food=next(f for f in d['items'] if f['kind']==d['recipe'][0]);ps[0].update(x=food['x'],y=food['y']);g.tick(r,.05,g.now());assert ps[0]['carry']==food['kind'];ps[0].update(x=480,y=270);g.tick(r,.05,g.now());assert d['progress']==1
    elif mode=='golf':
        g.action(r,ps[0],{'x':300,'y':100});assert ps[0]['strokes']==1 and abs(ps[0]['vx'])>0
    elif mode=='party':
        g.party_stage(r,2);r['data']['show_until']=0
        for b in r['data']['memory']:g.action(r,ps[0],{'button':b})
        assert ps[0]['finished'] and ps[0]['score']==5
    elif mode=='mystery':
        d=r['data'];assert all('saboteur' not in g.snapshot(r,p)['data'] for p in ps);d['voting']=True
        for p in ps:g.action(r,p,{'vote':d['saboteur']})
        g.tick(r,.05,g.now());assert r['phase']=='results'
    elif mode=='draw':
        d=r['data'];drawer=next(p for p in ps if p['id']==d['drawer'])
        g.action(r,drawer,{'line':[0,0,30,30]});assert len(d['lines'])==1
        for p in ps:
            if p is not drawer:assert g.snapshot(r,p)['data']['word']=='';g.action(r,p,{'guess':d['word']})
        assert r['phase']=='results'
    elif mode=='gravity':
        before=ps[0]['g'];g.action(r,ps[0],{});assert ps[0]['g']==-before
    print('PASS',mode)
print('All mode startup checks passed.')
