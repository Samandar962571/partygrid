from _helpers import artifact_path
from partygrid.games import table_sports as m
import json, math
def room(mode):
    r={'mode':mode,'phase':'playing','data':{},'players':{str(i):dict(id=str(i),name='P'+str(i),color=['#54d8ff','#ff7a86'][i],x=0,y=0,score=0,dx=0,dy=0,team=i,finished=False,alive=True) for i in range(2)}}
    m.start(r)
    return r
# chess initial move counts and fool's mate
r=room('chess');d=r['data']
assert sum(len(m.legal(d,i)) for i,p in enumerate(d['board']) if m.side(p)=='w')==20
def move(r,a,b):
    d=r['data'];assert b in m.legal(d,a),(a,b,d)
    m.chess_move(r,a,b)
move(r,53,45);move(r,12,28);move(r,54,38);move(r,3,39)
assert r['phase']=='results' and 'checkmate' in r['message'] and r['players']['1']['score']==10
# castling, en passant and promotion
r=room('chess');d=r['data'];d['board']=[' ']*64
for i,p in ((60,'K'),(63,'R'),(4,'k'),(28,'P'),(27,'p')):d['board'][i]=p
d['ep']=19
assert 19 in m.legal(d,28)
assert m.make_board(d,28,19)[27]==' '
assert 62 in m.legal(d,60) and m.make_board(d,60,62)[61]=='R'
d['board'][28]=' ';d['board'][8]='P'
assert m.make_board(d,8,0)[0]=='Q'
# pool break and scratch, group scoring
r=room('pool');d=r['data'];m.action(r,r['players']['0'],{'x':810,'y':270},0)
assert d['moving']
for i in range(4000):
    m.tick(r,.02,i*.02)
    if not d['moving']: break
assert not d['moving'] and all(math.isfinite(b['x']) for b in d['balls'])
r=room('pool');d=r['data'];d['moving']=True;d['scratch']=True;d['sunk']=[1];d['balls'][0]['pocketed']=True
m.pool_resolve(r)
assert d['turn']=='1' and r['players']['0']['score']==1 and not d['balls'][0]['pocketed']
# hockey score and own half restrictions
r=room('hockey');d=r['data'];d['puck'].update(x=880,y=270,vx=300,vy=0)
m.tick(r,.02,1)
assert r['players']['0']['score']==1
r['players']['0']['dx']=1
for i in range(200):m.tick(r,.02,4+i*.02)
assert r['players']['0']['x']<=454
# sample snapshots for JS renderer
for mode in m.MODES:
    r=room(mode);s={**r,'players':list(r['players'].values()),'you':'spectator'}
    open(artifact_path('extra_table_'+mode+'.json'),'w').write(json.dumps(s))
print('table games logic: passed')

# V6 feedback and interaction: server events are time-relative, selection remains
# active on an illegal click, and mallets can prepare while the puck is paused.
import copy,time
r=room('pool');d=r['data'];d['sunk']=[1];d['moving']=True;m.pool_resolve(r,time.monotonic())
q=m.public(r,r['players']['0'],copy.deepcopy(d))
assert q['event']['kind']=='keep' and 'age' in q['event'] and 'time' in d['event']
r=room('chess');d=r['data'];m.chess_tap(r,r['players']['0'],264+4*54+27,54+6*54+27)
assert d['selected']==52 and len(d['legal'])==2
m.chess_tap(r,r['players']['0'],264+5*54+27,54+4*54+27)
assert d['selected']==52 and d['notice'].startswith('Not')
m.chess_tap(r,r['players']['0'],264+4*54+27,54+4*54+27)
assert d['last_text']=='Pawn e2 → e4' and d['move_count']==1
assert 'positions' not in m.public(r,r['players']['0'],copy.deepcopy(d))
r=room('hockey');d=r['data'];t=time.monotonic();d['puck'].update(x=880,y=270,vx=300,vy=0);m.tick(r,.02,t)
pub=m.public(r,r['players']['0'],copy.deepcopy(d))
assert pub['event']['kind']=='goal' and pub['serve_remaining']>0
old=r['players']['0']['x'];r['players']['0']['dx']=1;m.tick(r,.02,t+.2)
assert r['players']['0']['x']>old and d['puck']['x']==480
print('V6 table feedback tests: passed')
