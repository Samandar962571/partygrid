"""V8 exact map, countdown, private tabletop, and lobby regression checks."""
from partygrid import engine as g
from partygrid.games import platformer as p
import json,time,subprocess,sys,os,urllib.request
def make(mode,n=3,conf=None,shared=True):
 r=dict(code='TEST',host='host',phase='lobby',players={},mode=mode,data={},until=0,message='',layout='shared' if shared else 'devices',format='casual',game_config={mode:conf or {}})
 for i in range(n):
  q=g.player('P'+str(i),g.COLORS[i]);r['players'][q['id']]=q
 r['display']=g.player('TV','#fff',display=True);g.start(r,mode);return r
for name in p.TAG_MAPS:
 r=make('tag',4,{'map':name});d=r['data'];assert d['map']==name and 40<=d['countdown']<=60
 assert all(0<=q['x']<=960 and 0<=q['y']<=540 for q in r['players'].values())
 t=g.now()
 for j in range(90):
  for q in r['players'].values():q['dx']=(-1 if j%40<20 else 1);q['last_input']=t+j*.033
  if j%20==0:g.action(r,next(iter(r['players'].values())),{'kind':'jump'})
  g.tick(r,.033,t+j*.033)
  json.dumps(g.snapshot(r,r['display']))
 assert r['phase']=='playing'
 print('TAG ARENA PASS',name,len(d['platforms']))
r=make('tag',4,{'map':'rotation'});d=r['data'];t=g.now();first=d['map'];holder=r['players'][d['holder']];receiver=next(q for q in r['players'].values() if q is not holder)
receiver.update(x=holder['x'],y=holder['y']);d['immune']=t-1;deadline=d['boom'];p.tick_tag(r,0,t);assert d['holder']==receiver['id'] and d['boom']==deadline
d['boom']=t-.01;p.tick_tag(r,0,t);assert r['data']['map']!=first and not receiver['alive'] and 40<=d['countdown']<=60
survivor=next(q for q in r['players'].values() if q['alive']);d['pickups']=[dict(x=survivor['x'],y=survivor['y'],kind='speed',expires=t+10)];p.update_tag_pickups(r,t);assert survivor['speed_until']>t and not d['pickups']
r=make('tag',2,{'powerups':False});p.update_tag_pickups(r,g.now()+30);assert not r['data']['pickups']
print('PASS map rotation, timer unchanged on transfer, pickup, optional powerups')
for mode,opts in g.CORE_MAPS.items():
 for name in opts:
  r=make(mode,2,{'map':name});assert r['data']['map']==name;g.tick(r,.05,g.now());json.dumps(g.snapshot(r,r['display']))
for mode in ('cards','bingo','ludo','stack','bump'):
 r=make(mode,2);ps=g.gameplayers(r);tv=g.snapshot(r,r['display']);a=g.snapshot(r,ps[0]);b=g.snapshot(r,ps[1]);assert a['controller'] and tv['display']
 if mode=='cards':
  assert tv['data']['hand']==[] and 'hands' not in a['data'] and 'deck' not in tv['data']
  assert set(c['id'] for c in a['data']['hand']).isdisjoint(c['id'] for c in b['data']['hand'])
  assert len(a['data']['hand'])==len(b['data']['hand'])
 if mode=='bingo':assert tv['data']['bingo_board']==[] and 'boards' not in a['data'] and len(a['data']['bingo_board'])==25
 if mode=='stack':assert 'lanes' in tv['data'] and 'lanes' not in a['data']
 if mode=='bump':assert 'tiles' not in a['data']
 r.update(phase='lobby',data={});assert g.snapshot(r,ps[0])['phase']=='lobby'
 print('V8 MODE / PRIVACY / RETURN LOBBY PASS',mode)
print('V8 map and privacy suite complete')
