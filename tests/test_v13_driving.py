"""V13 authoritative arcade sports and map rules; no browser input trust."""
import json
import math
import unittest
from partygrid.games import driving as drive, volleyball as volley


def room(mode, module, settings=None, n=4, fmt='casual'):
    r={'mode':mode,'phase':'playing','until':100,'data':{},'format':fmt,
       'game_config':{mode:settings or {}},
       'players':{str(i):dict(id=str(i),name=f'Player {i+1}',color='#65aaff',
       x=0,y=0,dx=0.,dy=0.,score=0,alive=True,finished=False,team=i%2) for i in range(n)}}
    module.start(r)
    return r


def test_shaped_tracks_gate_geometry_and_one_lap():
    for name in ('city','desert','snow','neon'):
        r=room('race',drive,{'map':name,'laps':1,'powerups':False})
        d=r['data'];p=r['players']['0'];tr=d['track']
        assert d['map']==name and d['laps']==1 and d['totalGates']==4 and tr['shape']>0
        assert not d['items'] and not d['boostPads']
        for i in range(360):
            a=math.tau*i/360
            for lane in (tr['inner'],tr['outer']):
                x,y=drive._track_point(tr,a,lane)
                assert 30<x<930 and 40<y<515,(name,x,y)
                ox,oy=drive._track_bound(x,y,tr)
                assert abs(x-ox)+abs(y-oy)<1e-6
            g=d['gates'][i%4]
            assert abs(drive.point_angle(g['x'],g['y'],tr)-drive.GATES[i%4])<1e-6
        for g in d['gates']:
            p.update(x=g['x'],y=g['y'],dx=0,dy=0,vx=0,vy=0)
            drive.tick(r,.03,0)
        assert r['phase']=='results' and p['finished']
        json.dumps(r)


def test_race_items_draft_and_shield():
    r=room('race',drive,{'map':'city','steeringAssist':True});d=r['data'];p=r['players']['0'];q=r['players']['1']
    assert d['steeringAssist'] and len(d['items'])==3
    item=next(z for z in d['items'] if z['kind']=='shield')
    p.update(x=item['x'],y=item['y'],dx=0,dy=0,vx=0,vy=0)
    drive.tick(r,.03,0)
    assert p['itemShield']>0 and item['wait']>0
    d['slicks']=[dict(x=p['x'],y=p['y'],owner=q['id'],time=2.)]
    drive.tick(r,.03,.03)
    assert p['itemShield']==0 and p['feedback']=='SHIELD SAVED!' and p['slickTime']==0
    d['slicks']=[dict(x=p['x'],y=p['y'],owner=q['id'],time=2.)]
    drive.tick(r,.03,.06)
    assert p['slickTime']>0 and p['feedback']=='SLIPPED!'
    # Follow a racer in the same direction near the top rail.
    tr=d['track'];p.update(x=420,y=105,vx=130,vy=0,dx=1,dy=0,slickTime=0.,heading=0)
    q.update(x=490,y=105,vx=130,vy=0,dx=1,dy=0,heading=0)
    drive.tick(r,.03,.09)
    assert p['drafting']
    assert len(d['slicks'])<=12


def test_turbo_bank_and_target_team_score():
    r=room('turbo',drive,{'map':'stadium','bankSpark':True,'turboTarget':15},fmt='teams');d=r['data']
    p=r['players'][d['holder']]
    ally=next(q for q in r['players'].values() if q is not p and q['team']==p['team'])
    other=next(q for q in r['players'].values() if q['team']!=p['team'])
    for q in r['players'].values():q.update(x=830,y=390)
    z=d['bankZone'];p.update(x=z['x'],y=z['y'],sparkCarry=1.46);ally.update(x=z['x'],y=z['y'])
    d['lockTime']=0
    drive.tick(r,.08,0)
    assert d['holder']==p['id'] and p['score']>=15 and p['sparkCarry']==0
    assert d['teamTotal'][p['team']]==p['score']
    p.update(itemShield=1.,x=430,y=110);other.update(x=430,y=110)
    drive.tick(r,.03,1)
    assert d['holder']==p['id'] and p['itemShield']==0 and p['feedback']=='SHIELD SAVED!'
    d['lockTime']=0;p.update(x=430,y=110,sparkCarry=3.);other.update(x=430,y=110)
    for q in r['players'].values():
        if q is not p and q is not other:q.update(x=840,y=400)
    drive.tick(r,.03,1)
    assert d['holder']==other['id'] and p['sparkCarry']==0
    other.update(banked=14.7,sparkCarry=1.47,x=z['x'],y=z['y'])
    drive.tick(r,.05,2)
    assert r['phase']=='results' and other['score']>=150


def test_turbo_map_spawns_and_powerup_toggle():
    for name in ('stadium','ice','construction'):
        r=room('turbo',drive,{'map':name,'powerups':False},n=8)
        d=r['data']
        assert not d['chargePads'] and not d['portals'] and d['map']==name
        for p in r['players'].values():
            # Spawns are inside the playable arena rather than clipped.
            assert 34<=p['x']<=926 and 66<=p['y']<=506


def test_soccer_ice_curve_goalie_and_ball_speed():
    r=room('soccer',drive,{'map':'ice','ballSpeed':'fast'},n=2)
    d=r['data'];p=r['players']['0'];q=r['players']['1'];d['pause']=0
    assert d['map']=='ice' and d['friction']>.9 and d['ballSpeed']>1
    p.update(x=150,y=240,dx=1,dy=0);q.update(x=800,y=400)
    drive.action(r,p,{},0);assert p['goalieDive']>0 and p['goalieCooldown']>0
    drive.tick(r,.03,0);assert p['x']>150
    p.update(x=450,y=270,dx=0,dy=1,shotCharge=.95,kickCooldown=0,goalieDive=0)
    d['ball'].update(x=480,y=270,vx=0,vy=0)
    drive.action(r,p,{},0)
    assert d['ball']['vx']>750 and d['ball']['bend']>1 and p['feedback']=='CURVE SHOT!'
    drive.tick(r,.04,.04)
    assert d['ball']['vy']>0 and 0<d['ball']['bend']<1.4


def test_volley_map_gravity_ball_size_and_super_spike():
    r=room('volley',volley,{'map':'rooftop','gravity':'low','ballSize':'large','goalLimit':11});d=r['data'];p=r['players']['0']
    assert d['gravity']<volley.COURTS['rooftop']['gravity'] and d['wind']!=0
    assert d['ballRadius']==20 and d['goalLimit']==11 and p['role']=='BACK'
    d['pause']=0;p.update(x=400,y=210,grounded=False,vy=0,vx=0,skillCooldown=0,spikeMeter=1.)
    volley.action(r,p,{},0)
    b=d['ball'];b.update(x=410,y=170,vx=0,vy=200)
    volley._bounce(p,b,d)
    assert p['spikeMeter']==0 and p['feedback']=='SUPER SPIKE!' and b['vx']>590
    d['windClock']=7.999;old=d['wind'];volley._step(r,.01)
    assert d['wind']==-old and d['windClock']<.1
    # Ground hit must use the configured radius, not hardcoded 16.
    b.update(x=180,y=d['floor']-19,vy=60,vx=0);d['pause']=0
    old=d['goals'][1];volley._step(r,.001)
    assert d['goals'][1]==old+1


if __name__=='__main__':
    suite=unittest.TestSuite(unittest.FunctionTestCase(v) for k,v in globals().copy().items() if k.startswith('test_'))
    raise SystemExit(0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1)
