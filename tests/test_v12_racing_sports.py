"""Server-authoritative arcade improvements through the engine registry."""
import math
import unittest
from partygrid import engine
from partygrid.games import driving, stacking, cosmic_bumpers, volleyball

def make_room():
    engine.rooms.clear()
    def make(mode,n=2):
        a=engine.api({'op':'create','name':'One'})
        for i in range(n-1):engine.api({'op':'join','code':a['code'],'name':f'Other {i}'})
        engine.api(dict(a,op='start',mode=mode))
        return engine.rooms[a['code']]
    return make

def test_drift_boost_and_lap_time():
    room=make_room()
    r=room('race');p=next(iter(r['players'].values()))
    p.update(x=480,y=100,vx=185,vy=0,dx=0,dy=1,drift=.99)
    driving.tick(r,.04,0)
    assert p['boostTime']>0 and p['drift']==0
    for i in range(4):
        g=r['data']['gates'][i]
        p.update(x=g['x'],y=g['y'],vx=0,vy=0,dx=0,dy=0,boostTime=0)
        driving.tick(r,.05,i)
    assert p['lap']==1 and p['bestLap']>0

def test_portal_and_cooldown():
    room=make_room()
    r=room('turbo');p=next(iter(r['players'].values()))
    a,b=r['data']['portals'];p.update(x=a['x'],y=a['y'])
    driving.tick(r,.03,0)
    assert (p['x'],p['y'])==(b['x'],b['y'])
    driving.tick(r,.03,0)
    assert p['x']==b['x'] and p['portalCooldown']>0

def test_pass_and_golden_goal():
    room=make_room()
    r=room('soccer',4);d=r['data'];p,q=[p for p in r['players'].values() if p['team']==0]
    p.update(x=448,y=270,dx=1,dy=0)
    q.update(x=630,y=270)
    d['pause']=0
    engine.action(r,p,{})
    assert p['feedback']=='PASS!' and d['ball']['vx']==430
    p.update(kickCooldown=0,shotCharge=.9,x=448,y=270);d['ball'].update(x=480,y=270)
    engine.action(r,p,{})
    assert p['feedback']=='POWER SHOT!' and d['ball']['vx']>650
    deadline=r['until'];engine.tick(r,.03,deadline)
    assert r['phase']=='playing' and d['goldenGoal'] and r['until']==deadline+25
    d['pause']=0;d['ball'].update(x=942,y=270,vx=250,vy=0)
    driving.tick(r,.03,deadline+1)
    assert r['phase']=='results' and d['goals']==[1,0]

def test_volley_spike_and_dive():
    room=make_room()
    r=room('volley');d=r['data'];p=next(iter(r['players'].values()))
    d['pause']=0
    p.update(grounded=True,dy=1)
    engine.action(r,p,{})
    assert p['dive']>0
    p.update(grounded=False,y=210,x=400,skillCooldown=0,dy=0)
    engine.action(r,p,{})
    assert p['spike']>0
    b=d['ball'];b.update(x=410,y=170,vx=0,vy=200)
    volleyball._bounce(p,b,d)
    assert p['feedback']=='SPIKE!' and p['spike']==0 and b['vx']>500

def test_paint_zone_bonus_and_ghost():
    room=make_room()
    r=room('bump');d=r['data'];p=next(iter(r['players'].values()))
    z=d['zones'][0];d['bumpers']=[];p.update(x=z['x'],y=z['y'])
    for i in range(16):cosmic_bumpers.tick(r,.10,i*.10)
    assert p['zonePoints']==4 and z['cooldown']>0
    assert p['score']>=4
    engine.rooms.clear()
    r=room('stack');p=next(iter(r['players'].values()))
    lane=r['data']['lanes'][p['id']]
    assert lane['ghost_y']>lane['active']['y']
    for i in range(7):
        if lane['active']:
            lane['active'].update(shape='beam',rot=0,x=60.)
            stacking._drop(lane,p,r['data'])
        for j in range(8):stacking.tick(r,.1,j*.1)
        if p['finished']:break
    assert p['stack_milestone']>=1

if __name__=='__main__':
    suite=unittest.TestSuite(unittest.FunctionTestCase(v) for k,v in globals().copy().items() if k.startswith('test_'))
    raise SystemExit(0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1)
