"""Server-authoritative rules, privacy, and representative native canvas render data."""
from _helpers import artifact_path
from copy import deepcopy
from math import hypot
import json
from partygrid.games import party_minis as v

def room(mode,n=4):
    ps={str(i):dict(id=str(i),name='P'+str(i),color=['#52cbe5','#ef82a1','#94d39b','#ffca7e'][i%4],x=10,y=10,dx=0,dy=0,score=0,team=i%2,alive=True,finished=False) for i in range(n)}
    r=dict(mode=mode,phase='playing',format='casual',data={},until=100,players=ps)
    v.start(r);return r

def snap(r,uid='display'):
    p=r['players'].get(uid,{'id':uid,'display':True})
    return dict(mode=r['mode'],data=v.public(r,p,deepcopy(r['data'])),players=deepcopy(list(r['players'].values())),phase=r['phase'],you=uid)

r=room('prop');d=r['data'];hunter=r['players'][d['holder']]
assert len(d['hiders'])==3 and len(set(d['hiders'].values()))==3
hider=r['players'][next(iter(d['hiders']))];s=snap(r,hider['id']);assert 'hiders' not in s['data'] and s['data']['own_prop']==d['hiders'][hider['id']]
assert 'hiders' not in snap(r,hunter['id'])['data'] and 'own_prop' not in snap(r,hunter['id'])['data']
assert 'own_prop' not in snap(r)['data'] and hider['x']==0 and hider['y']==0
old=d['hiders'][hider['id']];v.action(r,hider,{},0);assert d['hiders'][hider['id']]!=old
d['stage']=1;slot=d['props'][d['hiders'][hider['id']]];hunter.update(x=slot['x'],y=slot['y'])
v.action(r,hunter,{},0);assert hunter['score']==4 and hider['finished'] and hider['id'] not in d['hiders']
prop=snap(r);assert prop['data']['remaining']==2

r=room('freeze');d=r['data'];tag=r['players'][d['tagger']];runner,rescuer=[p for p in r['players'].values() if p is not tag][:2]
tag.update(x=450,y=270);runner.update(x=470,y=270,freeze_grace=0)
rescuer.update(x=100,y=100);v.tick(r,.03,.03);assert runner['frozen'] and tag['score']==3
freeze=snap(r)
tag.update(x=710,y=300);rescuer.update(x=475,y=272);v.tick(r,.03,.06);assert not runner['frozen'] and rescuer['score']==1 and runner['freeze_grace']>0
v.action(r,runner,{},.07);assert runner['v7_dash']>.4 and runner['dash_timer']>3

r=room('delivery');d=r['data'];p=r['players']['0'];depot=d['depots'][p['delivery_target']];p.update(x=depot['x'],y=depot['y'])
v.tick(r,.03,.03);assert p['delivery_has'];delivery=snap(r,'0')
shop=d['destinations'][p['delivery_target']];p.update(x=shop['x'],y=shop['y'])
v.tick(r,.03,.06);assert not p['delivery_has'] and p['score']==1 and d['delivered']==1
v.action(r,p,{},.07);assert p['v7_cd']>2 and p['v7_dash']>.4

r=room('musical');d=r['data'];d['timer']=.01;v.tick(r,.02,.02);assert d['stage']==1 and len(d['safe'])==3
p,q=list(r['players'].values())[:2];tile=d['tiles'][d['safe'][0]];p.update(x=tile['x'],y=tile['y']);q.update(x=tile['x']+12,y=tile['y'])
musical=snap(r)
d['timer']=.01;v.tick(r,.02,.04);assert d['stage']==2 and p['score']>=2 and q['score']==0

r=room('memory');d=r['data'];p=r['players'][d['turn']];other=next(q for q in r['players'].values() if q is not p)
assert all(c==-1 for c in snap(r)['data']['cards'])
a,b=next((i,j) for i in range(16) for j in range(i+1,16) if d['cards'][i]==d['cards'][j])
def click(i):return dict(x=248+(i%4)*116+50,y=69+(i//4)*113+50)
v.action(r,other,click(a),0);assert not d['open']
v.action(r,p,click(a),0);assert d['open']==[a] and snap(r)['data']['cards'][a]>=0
assert all(c==-1 for i,c in enumerate(snap(r)['data']['cards']) if i!=a)
v.action(r,p,click(b),0);assert p['score']==2 and d['pairs']==1 and len(d['matched'])==2
memory=snap(r)
v.tick(r,1.,1.);assert not d['open'] and d['turn']==p['id']
c,e=next((i,j) for i in range(16) for j in range(i+1,16) if i not in (a,b) and j not in (a,b) and d['cards'][i]!=d['cards'][j])
v.action(r,p,click(c),1.);v.action(r,p,click(e),1.);v.tick(r,1.,2.);assert d['turn']!=p['id'] and not d['open']
assert all(val==-1 for i,val in enumerate(snap(r)['data']['cards']) if i not in (a,b))

# Optional bot hook is callable/finite for all games without reading concealed public state.
for mode in v.MODES:
    r=room(mode)
    for p in r['players'].values():
        v.bot_step(r,p,3.1);assert hypot(p['dx'],p['dy'])<=1.01
    v.tick(r,.03,3.13)
    json.dumps(snap(r))
open(artifact_path('v7-party-scenes.json'),'w').write(json.dumps([prop,freeze,delivery,musical,memory]))
print('PASS: Prop private disguise and scanner transitions; Freeze contact, rescue, grace and sprint; Delivery pickup/drop/dash; Musical contested tile and score; Memory turn fairness, matched/mismatched flips and privacy; bot hook and JSON snapshots.')
