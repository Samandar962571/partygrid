from _helpers import artifact_path
import json,sys
from partygrid import engine as g
out={};phones={};individuals={}
for m in g.MODES:
    r=dict(code='TEST',host='x',phase='lobby',players={},mode=m,data={},until=0,message='',game_config={},layout='shared',format='casual',round_count=3)
    for i in range(min(g.MODES[m][3],max(2,g.MODES[m][2]))):
        p=g.player(['Miku','Nova','Pixel'][i],g.COLORS[i],['cat','frog','robot'][i]);r['players'][p['id']]=p
    tv=g.player('TV','#fff',display=True);r['display']=tv
    g.start(r,m);g.tick(r,.033,g.now())
    if m in ('draw','relay'):
        artist=r['players'].get(r['data'].get('drawer'))
        if artist:g.action(r,artist,{'line':[110,150,390,240,'#397fe8',8]})
    out[m]=g.snapshot(r,tv);phones[m]=g.snapshot(r,next(iter(r['players'].values())));r['layout']='devices';individuals[m]=g.snapshot(r,next(iter(r['players'].values())))
open(artifact_path('pg_v7_states.json'),'w').write(json.dumps(out))

open(artifact_path('pg_v7_phones.json'),'w').write(json.dumps(phones))
open(artifact_path('pg_v7_individuals.json'),'w').write(json.dumps(individuals))
