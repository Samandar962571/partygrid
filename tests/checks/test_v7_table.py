from _helpers import artifact_path
import copy,json,math,time
from partygrid.games import quiz_drawing as m
def room(mode,n=3):
 t=time.monotonic();r={'mode':mode,'phase':'playing','data':{},'started':t,'players':{str(i):dict(id=str(i),name='P'+str(i),score=0,color=['#64d9ed','#f2b76e','#b399ef','#9de6a1'][i%4]) for i in range(n)}};m.start(r);return r
def p(r,i):return r['players'][str(i)]
def pub(r,i):return m.public(r,p(r,i),copy.deepcopy(r['data']))
# quiz: answer hidden until reveal, points deferred; duplicate ignored.
r=room('trivia');d=r['data'];t=r['started'];correct=d['correct']
q=pub(r,0);assert 'deck' not in q and 'correct' not in q and q['question']
m.action(r,p(r,0),{'choice':correct},t+1);m.action(r,p(r,0),{'choice':(correct+1)%4},t+2)
assert p(r,0)['score']==0 and len(d['answered'])==1 and pub(r,0)['answer_locked']
m.action(r,p(r,1),{'choice':correct},t+3);m.action(r,p(r,2),{'choice':(correct+1)%4},t+4)
assert d['stage']=='reveal' and p(r,0)['score']>p(r,1)['score']>0 and p(r,2)['score']==0 and pub(r,2)['correct']==correct
m.tick(r,.1,d['deadline']+1);assert d['trivia_round']==2
# hidden mine state and first reveal safe, shared grid flood and no duplicates.
r=room('mines');d=r['data'];t=r['started'];m.action(r,p(r,0),{'cell':5},t)
assert 5 not in d['mines'] and not set(m.mine_neighbours(5))&set(d['mines']) and p(r,0)['score']>0
q=pub(r,0);assert 'mines' not in q and 'counts' not in q and all('count' not in c for c in q['cells'] if c['state']=='hidden')
n=p(r,0)['score'];m.action(r,p(r,0),{'cell':5},t);assert p(r,0)['score']==n
i=next(i for i in d['mines'] if str(i) not in d['revealed']);m.action(r,p(r,1),{'kind':'flag_mode'},t);m.action(r,p(r,1),{'cell':i},t);assert d['flags'][str(i)]=='1'
m.action(r,p(r,1),{'kind':'flag','cell':i},t);assert str(i) not in d['flags']
m.action(r,p(r,0),{'cell':i},t);assert p(r,0)['score']==max(0,n-4)
m.timeout(r);assert r['phase']=='results' and r['data']['complete']
# Pictionary rotating secret ownership, draw validation, guessing awards.
r=room('relay');d=r['data'];t=r['started'];artist=r['players'][d['drawer']];others=[p for p in r['players'].values() if p!=artist];assert pub(r,int(artist['id']))['word'] and pub(r,int(others[0]['id']))['word']==''
m.action(r,others[0],{'line':[0,0,7,7]},t);assert not d['lines']
m.action(r,artist,{'line':[10,20,30,40,'#397fe8',6]},t);assert len(d['lines'])==1
for player in others:m.action(r,player,{'guess':d['word']},t+2)
assert d['stage']=='reveal' and artist['score']==10 and pub(r,int(others[0]['id']))['word']==d['word']
m.tick(r,.1,d['deadline']+.1);assert d['stage']=='draw' and d['drawer']!=artist['id'] and not d['lines']
# Pulse: exact timing, repeated button cannot farm, bad attempt locks beat.
r=room('pulse');d=r['data'];t=d['schedule'][0]
m.action(r,p(r,0),{'kind':'tap'},t);m.action(r,p(r,0),{'kind':'tap'},t+.1);assert p(r,0)['score']==10
m.action(r,p(r,1),{'kind':'tap'},t-.5);m.action(r,p(r,1),{'kind':'tap'},t);assert p(r,1)['score']==0
m.action(r,p(r,2),{'x':480,'y':273},t+.2);assert p(r,2)['score']==6
assert 'schedule' not in pub(r,0);m.tick(r,.1,d['schedule'][-1]+1);assert r['phase']=='results'
# Sample public renderer scenes.
for mode in m.MODES:
 r=room(mode);d=pub(r,0)
 s={'mode':mode,'phase':'playing','you':'0','players':list(r['players'].values()),'data':d}
 open(artifact_path('v7_table_'+mode+'.json'),'w').write(json.dumps(s))
print('V7 table game logic: PASS')
