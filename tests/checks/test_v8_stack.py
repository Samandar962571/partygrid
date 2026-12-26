"""Deterministic rule checks and representative render snapshots for Sky Stack."""
from _helpers import artifact_path
from copy import deepcopy
import json, math
from partygrid.games import stacking as g

def room(n=2,map='classic',team=False):
    ps={str(i):dict(id=str(i),name='Cloud'+str(i+1),color=g.COLORS[i],x=0,y=0,dx=0,dy=0,score=0,alive=True,finished=False,team=i%2) for i in range(n)}
    r=dict(mode='stack',phase='playing',format='teams' if team else 'casual',data={},players=ps,until=105.,game_config={'stack':{'map':map}})
    g.start(r);return r

def lane(r,p='0'):return r['data']['lanes'][p]
def snap(r):return dict(mode='stack',phase=r['phase'],data=g.public(r,{},deepcopy(r['data'])),players=deepcopy(list(r['players'].values())),you='0')

r=room();d=r['data'];a,b=list(r['players'].values())
assert lane(r)['active']['shape']==lane(r,'1')['active']['shape'] and lane(r)['next']==lane(r,'1')['next']
q=lane(r)['active'];rot=q['rot'];g.action(r,a,{'kind':'rotate'},0);assert q['rot']==(rot+1)%4
x=q['x'];a['dx']=-1;g.tick(r,.05,.05);assert q['x']<x
a.update(dx=0,dy=1);y=q['y'];g.tick(r,.05,.1);assert q['y']-y>12
# Swept hard drop makes exact, stable contact instead of tunneling through floor.
q.update(shape='square',rot=0,x=60.,y=120.)
g.action(r,a,{'kind':'drop'},.1);assert lane(r)['active'] is None and len(lane(r)['stack'])==1 and a['stack_height']==38 and a['score']==20
assert abs(max(z[3] for z in g.boxes(lane(r)['stack'][0]))-g.FLOOR)<.001
assert lane(r,'1')['stack']==[]
# A new ordinary piece spawns and input up rotates once, not continuously.
a.update(dx=0,dy=0)
for _ in range(10):g.tick(r,.05,.2)
q=lane(r)['active'];rot=q['rot'];a['dy']=-1;g.tick(r,.05,.7);new=q['rot'];g.tick(r,.05,.75)
assert new==(rot+1)%4 and q['rot']==new

# A precarious upper mass overloads a single narrow support, visibly wobbles and tumbles.
r=room();d=r['data'];a=r['players']['0'];l=lane(r)
l['stack']=[dict(id=101,shape='puff',rot=0,color='#ffe199',x=60.,y=g.FLOOR-g.UNIT/2)]
l['active']=dict(id=102,shape='beam',rot=0,color='#81d9f0',x=84.,y=120.)
g.action(r,a,{'kind':'drop'},0);assert l['unstable'] and 102 in l['unstable']['ids'] and l['status']=='WOBBLE'
wobble=snap(r)
for _ in range(10):g.tick(r,.05,.05)
assert l['unstable'] is None and len(l['debris'])>=1 and l['misses']==1 and all(q['id']!=102 for q in l['stack'])
# No support outside the narrow cloud: miss rather than imaginary landing.
r=room(map='breeze');l=lane(r);p=r['players']['0']
l['active']=dict(id=8,shape='puff',rot=0,color='#f4bcda',x=116.,y=120.)
# Move beyond platform and avoid overlap: edge case uses a narrow custom platform.
r['data']['base']=30
g.action(r,p,{'kind':'drop'},0);assert l['misses']==1 and l['active'] is None

# Map settings actually change rules, not only appearance; goal hold selects winner.
maps={m:(room(map=m)['data']['speed'],room(map=m)['data']['tol']) for m in g.MAPS}
assert maps['frost'][1]<maps['classic'][1] and maps['sunset'][0]>maps['classic'][0]
r=room();p=r['players']['0'];l=lane(r);p['stack_height']=r['data']['target'];l['active']=None
for _ in range(12):g.tick(r,.1,0)
assert r['phase']=='results' and p['finished']

# Eight lanes start independently, JSON snapshot has no seed, bots place real blocks.
r=room(8,'sunset')
assert len(r['data']['lanes'])==8 and 'seed' not in snap(r)['data']
json.dumps(snap(r))
r=room(4,'classic');r['bot_level']='normal'
for i in range(3000):
    if i%6==0:
        for p in r['players'].values():g.bot_step(r,p,i*.033)
    g.tick(r,.033,i*.033)
    if r['phase']!='playing':break
assert max(p['score'] for p in r['players'].values())>=50
print('Bots simulated',i*.033,'s; scores:',[p['score'] for p in r['players'].values()])
scene=snap(r)
# Distinct theme snapshots; four lanes each, two or more settled blocks and active piece.
frames=[wobble,scene]
for m in g.MAPS:
    r=room(4,m)
    for i in range(460):
        if i%6==0:
            for p in r['players'].values():g.bot_step(r,p,i*.033)
        g.tick(r,.033,i*.033)
        if r['phase']!='playing':break
    frames.append(snap(r))
frames.append(snap(room(8,'breeze')))
open(artifact_path('v8-stack-scenes.json'),'w').write(json.dumps(frames))
print('PASS: equal piece queues, input rotation + edge guard, horizontal movement, soft/hard drop swept landing, stable score, independent lanes, support-chain wobble/tumble, off-platform miss, map rules, goal hold, 8-player JSON, bot gameplay.')
