"""Mechanics, state serialization and representative render snapshots for new arenas."""
from _helpers import artifact_path
import json, math
from partygrid.games.arcade_arenas import MODES,start,tick,action,_gem_wall

def room(mode, n=4, team=False):
    return dict(mode=mode, phase='playing', format='teams' if team else 'casual', data={}, until=100,
                players={str(i):dict(id=str(i),name='P'+str(i),color=['#39f4fc','#ee7b95','#a5dc72','#ffcc6e'][i%4],x=0,y=0,dx=0,dy=0,score=0,alive=True,finished=False,team=i%2) for i in range(n)})

r=room('clash');start(r)
a,b=list(r['players'].values())[:2]
a.update(x=550,y=270);b.update(x=610,y=270)
action(r,a,{},0)
assert a['party_cd']>0 and a['score']==1 and b['party_vx']>0
x=b['x'];tick(r,.05,0);assert b['x']>x
# Nearby teammate is not bumped.
rt=room('clash',4,True);start(rt)
a,c=list(rt['players'].values())[0],list(rt['players'].values())[2]
a.update(x=500,y=270);c.update(x=540,y=270)
action(rt,a,{},0);assert c['party_vx']==0
r=room('clash',2);start(r)
r['players']['1'].update(x=900,y=270);tick(r,.05,.05);assert r['phase']=='results' and r['players']['0']['score']>r['players']['1']['score']

r=room('trails',4);start(r)
p=r['players']['0'];x=p['x'];tick(r,.20,0);assert p['x']>x
p.update(dx=-1,dy=0);x=p['x'];tick(r,.20,.2);assert p['x']>x # no direct reverse
p.update(dx=0,dy=1);y=p['y'];tick(r,.20,.4);assert p['y']>y
assert p['score']>=3
p.update(gx=47,gy=15,trail_dx=1,trail_dy=0,dx=0,dy=0);tick(r,.2,.6);assert not p['alive']

r=room('gems',4);start(r);assert len(r['data']['gems'])==18
p=r['players']['0'];g=r['data']['gems'][0];p.update(x=g['x'],y=g['y']);tick(r,.05,0);assert p['score']==g['value'] and g not in r['data']['gems']
action(r,p,{},.1);assert p['party_cd']>2 and p['party_dash_left']>0
assert all(not _gem_wall(r['data'],g['x'],g['y'],23) for g in r['data']['gems'])
# Move towards a wall but don't penetrate its radius, including dash.
p.update(x=153,y=140,dx=1,dy=0);tick(r,.1,.2);assert p['x']<170 and not _gem_wall(r['data'],p['x'],p['y'])

states=[]
for mode in MODES:
    r=room(mode,4);start(r)
    if mode=='trails':tick(r,.65,.65)
    if mode=='clash':r['players']['0'].update(x=460,y=270);r['players']['1'].update(x=520,y=275);action(r,r['players']['0'],{},0)
    if mode=='gems':r['players']['0'].update(x=r['data']['gems'][0]['x'],y=r['data']['gems'][0]['y']);tick(r,.05,.05)
    states.append(dict(mode=mode,data=r['data'],phase=r['phase'],players=list(r['players'].values()),you='0'))
open(artifact_path('party-extra-scenes.json'),'w').write(json.dumps(states))
print('PASS: clash pulse, team friendship, ring elimination; trails turns, reversal guard, wall crash; gem pickup, dash, collision; 3 JSON snapshots')

# V6 charge stars, a one-tile trail hop and timeout score consistency.
from partygrid.games.arcade_arenas import timeout
r=room('clash');start(r)
p=r['players']['0'];star=r['data']['charges'][0]
p.update(x=star['x'],y=star['y']);tick(r,.05,.05);assert p['party_boost'] and star not in r['data']['charges']
q=r['players']['1'];q.update(x=p['x']+96,y=p['y'],party_vx=0,party_vy=0)
action(r,p,{},.05);assert not p['party_boost'] and q['party_vx']>0 and p['party_cd']>0

r=room('clash',2,True);start(r)
r['players']['1'].update(x=900,y=270,score=50)
tick(r,.05,.05);assert r['phase']=='results' and r['players']['0']['score']>r['players']['1']['score']

r=room('trails');start(r);p=r['players']['0'];d=r['data'];old=p['gx']
# A blocked next cell is crossed by hopping two cells, leaving that cell unchanged.
d['grid'][p['gy']*d['cols']+old+1]='#ffaaaa'
action(r,p,{},0);tick(r,.17,.17)
assert p['alive'] and p['gx']==old+2 and p['party_cd']>0 and not p['trail_hop']
assert d['grid'][p['gy']*d['cols']+old+1]=='#ffaaaa'
assert d['grid'][p['gy']*d['cols']+old+2]==p['color']

r=room('gems',4);start(r);d=r['data'];d['jackpot_clock']=0;tick(r,.05,.05)
jackpot=next(g for g in d['gems'] if g['value']==7)
p=r['players']['0'];p.update(x=jackpot['x'],y=jackpot['y']);old=p['score'];tick(r,.05,.10)
assert p['score']==old+7
d['jackpot_clock']=0;tick(r,.05,.15);jackpot=next(g for g in d['gems'] if g['value']==7);jackpot['ttl']=.01;tick(r,.05,.20);assert jackpot not in d['gems']
old=r['data']['walls'][0].copy();r['data']={};start(r)
assert r['data']['variant']==1 and r['data']['walls'][0]['x']==960-old['x']-old['w']
assert all(not _gem_wall(r['data'],p['x'],p['y']) for p in r['players'].values())
assert all(not _gem_wall(r['data'],g['x'],g['y'],23) for g in r['data']['gems'])

# Timeout promotes surviving player over an eliminated player with earlier hit points.
r=room('clash');start(r);r['players']['1'].update(alive=False,score=100);timeout(r)
assert r['phase']=='results' and all(p['score']>100 for p in r['players'].values() if p['alive'])
print('PASS V6: charge star super pulse and winner scoring, single-tile hop collision and cooldown, timed jackpot collection and expiration, mirror maze, timeout survival rank')
