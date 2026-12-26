from _helpers import artifact_path
import copy,json,time,random
from unittest.mock import patch
from partygrid.games import board_cards as m

def room(mode,n=2,layout='devices'):
 t=time.monotonic();r={'mode':mode,'phase':'playing','layout':layout,'data':{},'started':t,'players':{str(i):dict(id=str(i),name='Player '+str(i+1),score=0,color=['#5de1ea','#ff927c','#b39ff2','#d7d67b'][i%4],alive=True) for i in range(n)}};m.start(r);return r
def p(r,i):return r['players'][str(i)]
def pub(r,i):return m.public(r,p(r,i),copy.deepcopy(r['data']))
def tv(r):return m.public(r,{'id':'display','display':True},copy.deepcopy(r['data']))

# Card secrecy, invalid move rejection and draw turn skipping.
r=room('cards',4);d=r['data'];t=r['started'];pid=d['turn'];assert len(d['hands'][pid])==7
assert len(pub(r,int(pid))['hand'])==7 and tv(r)['hand']==[]
for q in [pub(r,int(pid)),tv(r)]:assert 'deck' not in q and 'hands' not in q and 'discard' not in q
other=next(i for i in r['players'] if i!=pid);n=len(d['hands'][other]);m.action(r,r['players'][other],{'kind':'draw'},t+.1);assert len(d['hands'][other])==n
n=len(d['hands'][pid]);m.action(r,r['players'][pid],{'kind':'draw'},t+.2);assert len(d['hands'][pid])==n+1 and d['turn']!=pid
# Deterministic special and exact finish.
r=room('cards',2);d=r['data'];t=r['started'];pid=d['turn'];other=next(i for i in r['players'] if i!=pid)
d['hands'][pid]=[{'id':'x','color':'red','rank':'plus2'},{'id':'y','color':'blue','rank':4}];d['active_color']='red';n=len(d['hands'][other])
m.action(r,r['players'][pid],{'kind':'play','card':'x'},t+.1);assert len(d['hands'][other])==n+2 and d['turn']==pid
d['hands'][pid]=[{'id':'z','color':'wild','rank':'wild'}];m.action(r,r['players'][pid],{'kind':'play','card':'z','color':'green'},t+.3);assert r['phase']=='results' and d['active_color']=='green'
# deck reshuffle preserves top.
r=room('cards');d=r['data'];pid=d['turn'];top=d['discard'][-1];d['deck']=[];d['discard']=[{'id':'z','rank':1,'color':'blue'},top];m.card_take(d,pid);assert d['discard']==[top] and d['hands'][pid][-1]['id']=='z'

# Bingo: each board a permutation, hidden TV board; invalid and repeated calls ignored.
r=room('bingo',3);d=r['data'];t=r['started'];pid=d['turn'];assert all(sorted(board)==list(range(1,26)) for board in d['boards'].values())
assert len(pub(r,int(pid))['bingo_board'])==25 and tv(r)['bingo_board']==[] and 'boards' not in tv(r)
m.action(r,r['players'][pid],{'kind':'call','number':1},t+.1);new=d['turn'];assert d['called']==[1] and new!=pid
m.action(r,r['players'][new],{'kind':'call','number':1},t+.2);assert d['turn']==new and d['called']==[1]
# Force textbook first five row completions; central diagonal might also count.
r=room('bingo');d=r['data'];t=r['started'];pid=d['turn'];d['boards']={i:list(range(1,26)) for i in r['players']};d['called']=list(range(1,21))
m.action(r,r['players'][pid],{'kind':'call','number':21},t+.1);assert r['phase']=='results' and d['bingo_winners']

# Ludo: six out, extra turn, exact finish, capture, safe square.
r=room('ludo',4);d=r['data'];t=r['started'];pid=d['turn'];p0=r['players'][pid]
with patch('partygrid.games.board_cards.random.randint',return_value=6):m.action(r,p0,{'kind':'roll'},t+.1)
assert d['ludo_roll']==6 and m.ludo_legal(d,pid)==[0,1,2,3]
m.action(r,p0,{'kind':'pawn','pawn':0},t+.2);assert d['ludo_pawns'][pid][0]==0 and d['turn']==pid and d['ludo_phase']=='roll'
# Capture on a non-safe track square: construct absolute position match.
seat=d['ludo_seats'][pid];other=next(k for k in r['players'] if k!=pid);otherseat=d['ludo_seats'][other];absolute=(seat*13+3)%52;otherprogress=(absolute-otherseat*13)%52
assert absolute not in m.SAFE and otherprogress<=50
d['ludo_pawns'][other][0]=otherprogress;d['ludo_roll']=3;d['ludo_phase']='move';m.action(r,p0,{'kind':'pawn','pawn':0},t+.3)
assert d['ludo_pawns'][other][0]==-1
# Safe tile does not capture.
d['turn']=pid;d['ludo_phase']='move';d['ludo_roll']=5;safe_abs=(seat*13+8)%52;otherprogress=(safe_abs-otherseat*13)%52;d['ludo_pawns'][other][0]=otherprogress;assert safe_abs in m.SAFE
m.action(r,p0,{'kind':'pawn','pawn':0},t+.4);assert d['ludo_pawns'][other][0]==otherprogress
# Exact finish rule.
d['turn']=pid;d['ludo_phase']='move';d['ludo_roll']=6;d['ludo_pawns'][pid]=[55,56,56,56];assert not m.ludo_legal(d,pid)
d['ludo_roll']=1;m.action(r,p0,{'kind':'pawn','pawn':0},t+.5);assert r['phase']=='results' and d['ludo_home'][pid]==4
# Render public samples for each mode; test TV private projection.
for mode in m.MODES:
 r=room(mode,4);s={'mode':mode,'phase':'playing','you':'0','players':list(r['players'].values()),'data':pub(r,0)}
 open(artifact_path('v8_table_'+mode+'.json'),'w').write(json.dumps(s))
 s.update(display=True,you='display',data=tv(r));open(artifact_path('v8_table_'+mode+'_tv.json'),'w').write(json.dumps(s))
print('V8 tabletop rules/privacy tests: PASS')
