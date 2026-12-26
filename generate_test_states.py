import json,sys
sys.path.insert(0,'.')
import server as g
out={};phones={};individuals={}
for m in g.MODES:
    r=dict(code='TEST',host='x',phase='lobby',players={},mode=m,data={},until=0,message='',game_config={},layout='shared',format='casual',round_count=3)
    for i in range(max(2,g.MODES[m][2])):
        p=g.player(['Miku','Nova','Pixel'][i],g.COLORS[i],['cat','frog','robot'][i]);r['players'][p['id']]=p
    tv=g.player('TV','#fff',display=True);r['display']=tv
    g.start(r,m);g.tick(r,.033,g.now())
    out[m]=g.snapshot(r,tv);phones[m]=g.snapshot(r,next(iter(r['players'].values())));r['layout']='devices';individuals[m]=g.snapshot(r,next(iter(r['players'].values())))
open('/tmp/pg_v7_states.json','w').write(json.dumps(out))

open('/tmp/pg_v7_phones.json','w').write(json.dumps(phones))
open('/tmp/pg_v7_individuals.json','w').write(json.dumps(individuals))
